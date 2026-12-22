#!/usr/bin/env python3
"""Reproduce Track C core/group/pair counts, the perp90 control, and pre- vs post-zcat filter differences.

Requires local emu79_dedup.npz and zcat_master.npz inside --cache-dir (or GRG_CACHE_DIR).
"""
import argparse
import json
import os
import time
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord, search_around_sky
from scipy.spatial import cKDTree

SEP_BINS = [(60.0, 120.0), (120.0, 180.0), (180.0, 300.0), (300.0, 480.0)]


def radec_to_xyz(ra, dec):
    r, d = np.deg2rad(ra), np.deg2rad(dec)
    cd = np.cos(d)
    return np.column_stack([cd * np.cos(r), cd * np.sin(r), np.sin(d)])


def bin_counts(hits):
    c = np.zeros(len(SEP_BINS), dtype=np.int64)
    for length in hits:
        for bi, (s0, s1) in enumerate(SEP_BINS):
            if s0 <= length < s1:
                c[bi] += 1
                break
    return c


def eval_perp90_pairs(groups):
    """Rotate each lobe pair by 90 deg about its midpoint (core fixed) and reapply every pair cut.

    The rotated lobes must also satisfy 6" < r <= 260" from the core. Without that limit the
    control accepts wide pairs (L > 347") that the real search cannot, and gives 1207 instead
    of 790 pairs in 300"-480".
    """
    hits = []
    for dx, dy, fl in groups:
        if len(dx) < 2:
            continue
        a, b = np.triu_indices(len(dx), k=1)
        mx, my = (dx[a] + dx[b]) / 2, (dy[a] + dy[b]) / 2
        hx, hy = (dx[b] - dx[a]) / 2, (dy[b] - dy[a]) / 2
        ax, ay, bx, by = mx + hy, my - hx, mx - hy, my + hx
        ra, rb = np.hypot(ax, ay), np.hypot(bx, by)
        L = 2 * np.hypot(hx, hy)
        ok = (L >= 60.0) & (L <= 480.0) & (np.minimum(ra, rb) > 6.0) & (np.maximum(ra, rb) <= 260.0)
        ok &= np.abs(np.log10(np.maximum(fl[a], 1e-6) / np.maximum(fl[b], 1e-6))) <= 1.0
        a, b, ax, ay, bx, by, L = (v[ok] for v in (a, b, ax, ay, bx, by, L))
        ux, uy = (bx - ax) / L, (by - ay) / L
        t = (-ax * ux - ay * uy) / L
        perp = np.abs(ax * uy - ay * ux)
        plim = np.minimum(16.0, np.maximum(6.0, 0.065 * L))
        ok = (t >= 0.25) & (t <= 0.75) & (perp <= plim)
        if np.any(ok):
            score = perp[ok] / plim[ok] + 0.5 * np.abs(t[ok] - 0.5)
            hits.append(float(L[ok][int(np.argmin(score))]))
    return hits


def eval_real_pairs(groups):
    hits = []
    for dx, dy, fl in groups:
        n = len(dx)
        if n < 2:
            continue
        a, b = np.triu_indices(n, k=1)
        dxl, dyl = dx[b] - dx[a], dy[b] - dy[a]
        L = np.hypot(dxl, dyl)
        m = (L >= 60.0) & (L <= 480.0)
        if not np.any(m):
            continue
        a, b, dxl, dyl, L = a[m], b[m], dxl[m], dyl[m], L[m]
        lfr = np.abs(np.log10(np.maximum(fl[a], 1e-6) / np.maximum(fl[b], 1e-6)))
        m2 = lfr <= 1.0
        if not np.any(m2):
            continue
        a, b, dxl, dyl, L = a[m2], b[m2], dxl[m2], dyl[m2], L[m2]
        ux, uy = dxl / L, dyl / L
        t = (-dx[a] * ux - dy[a] * uy) / L
        perp = np.abs(-dx[a] * (-uy) + (-dy[a]) * ux)
        plim = np.minimum(16.0, np.maximum(6.0, 0.065 * L))
        m3 = (t >= 0.25) & (t <= 0.75) & (perp <= plim)
        if not np.any(m3):
            continue
        score = perp[m3] / plim[m3] + 0.5 * np.abs(t[m3] - 0.5)
        hits.append(float(L[m3][int(np.argmin(score))]))
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        default=os.environ.get("GRG_CACHE_DIR", r"D:\tmp\grg_cache"),
        help="Directory holding emu79_dedup.npz and zcat_master.npz",
    )
    parser.add_argument("--out-json", default="", help="Optional path to save reproduction report JSON")
    args = parser.parse_args()

    cache = Path(args.cache_dir)
    t0 = time.time()
    emu = np.load(cache / "emu79_dedup.npz", allow_pickle=False)
    zc = np.load(cache / "zcat_master.npz", allow_pickle=True)

    e_ra, e_dec, e_fp, e_fi, e_rms, e_sbid = (
        emu["ra"], emu["dec"], emu["fp"], emu["fi"], emu["rms"], emu["sbid"]
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = e_fi / e_fp
    cm = (
        (e_fi >= 0.3) & (e_fp > 0) & (ratio <= 1.8) & (e_rms <= 0.15)
        & np.isfinite(ratio) & np.isfinite(e_rms)
    )
    c_cand = np.flatnonzero(cm)

    # Pre-filtered redshift index (fix_track_c_perp90 convention -> 23,060 cores)
    zsp_pre = (zc["is_spec"] == 1) & (zc["z"] >= 0.05) & (zc["z"] <= 6.0)
    _, d_pre, _ = SkyCoord(e_ra[c_cand] * u.deg, e_dec[c_cand] * u.deg).match_to_catalog_sky(
        SkyCoord(zc["ra"][zsp_pre] * u.deg, zc["dec"][zsp_pre] * u.deg)
    )
    cores_pre = c_cand[d_pre.to_value(u.arcsec) <= 3.0]

    # Post-filtered nearest spectroscopic index (test_m_trackc_null_stress convention -> 23,049 cores)
    z_sp = zc["is_spec"].astype(bool)
    z_ra, z_dec, z_val = zc["ra"][z_sp], zc["dec"][z_sp], zc["z"][z_sp]
    z_tree = cKDTree(radec_to_xyz(z_ra, z_dec))
    e_xyz = radec_to_xyz(e_ra, e_dec)
    z_r = 2.0 * np.sin(np.deg2rad(3.0 / 3600.0) / 2.0)
    dz, zi = z_tree.query(e_xyz[c_cand], distance_upper_bound=z_r)
    z_ok = np.isfinite(dz) & (z_val[np.minimum(zi, len(z_val) - 1)] >= 0.05) & (z_val[np.minimum(zi, len(z_val) - 1)] <= 6.0)
    cores_post = c_cand[z_ok]

    # Lobe pool and group building
    lmask = (e_fi >= 1.5) & (e_rms <= 0.20) & np.isfinite(e_fi) & np.isfinite(e_rms)
    l_idx = np.flatnonzero(lmask)
    l_ra, l_dec, l_fi = e_ra[l_idx], e_dec[l_idx], e_fi[l_idx]
    l_sc = SkyCoord(l_ra * u.deg, l_dec * u.deg)

    cc = SkyCoord(e_ra[cores_pre] * u.deg, e_dec[cores_pre] * u.deg)
    ic, il, sep, _ = search_around_sky(cc, l_sc, seplimit=260.0 * u.arcsec)
    ok = sep.to_value(u.arcsec) > 6.0
    ic, il = ic[ok], il[ok]
    order = np.argsort(ic)
    ic, il = ic[order], il[order]
    splits = np.flatnonzero(np.diff(ic)) + 1
    starts, ends = np.concatenate(([0], splits)), np.concatenate((splits, [len(ic)]))

    groups = []
    grp_pre_cids = set()
    for st, en in zip(starts, ends):
        if en - st < 2:
            continue
        ci = int(ic[st])
        grp_pre_cids.add(int(cores_pre[ci]))
        li = il[st:en]
        r_c, d_c = float(e_ra[cores_pre[ci]]), float(e_dec[cores_pre[ci]])
        cosd = max(np.cos(np.deg2rad(d_c)), 0.1)
        dx = (l_ra[li] - r_c) * cosd * 3600.0
        dy = (l_dec[li] - d_c) * 3600.0
        fl = l_fi[li]
        if len(li) > 80:
            top = np.argsort(fl)[-80:]
            dx, dy, fl = dx[top], dy[top], fl[top]
        groups.append((dx, dy, fl))

    real_counts = bin_counts(eval_real_pairs(groups))
    perp90_counts = bin_counts(eval_perp90_pairs(groups))

    # Post-filter groups
    l_tree = cKDTree(e_xyz[l_idx])
    nb_max_r = 2.0 * np.sin(np.deg2rad(260.0 / 3600.0) / 2.0)
    dists, locs = l_tree.query(radec_to_xyz(e_ra[cores_post], e_dec[cores_post]), k=81, distance_upper_bound=nb_max_r)
    grp_post_cids = set()
    for i, cid in enumerate(cores_post):
        ds, ls = dists[i], locs[i]
        v = np.isfinite(ds)
        if not np.any(v):
            continue
        ds, ls = ds[v], ls[v]
        keep = l_idx[ls] != cid
        seps = 2.0 * np.rad2deg(np.arcsin(np.clip(ds[keep] * 0.5, 0.0, 1.0))) * 3600.0
        if int(np.sum((seps >= 6.0) & (seps <= 260.0))) >= 2:
            grp_post_cids.add(int(cid))

    diff_cores = sorted(set(map(int, cores_pre)) - set(map(int, cores_post)))
    diff_groups = sorted(grp_pre_cids - grp_post_cids)

    report = {
        "n_emu_components": int(len(e_ra)),
        "n_zcat_rows": int(len(zc["ra"])),
        "n_zcat_spec": int(np.sum(zc["is_spec"] == 1)),
        "n_cores_prefilter": int(len(cores_pre)),
        "n_cores_postfilter": int(len(cores_post)),
        "diff_core_emu_indices": diff_cores,
        "n_groups_prefilter": int(len(grp_pre_cids)),
        "n_groups_postfilter": int(len(grp_post_cids)),
        "diff_group_emu_indices": diff_groups,
        "real_pair_counts_60_120_180_300_480": [int(x) for x in real_counts],
        "real_pair_total": int(real_counts.sum()),
        "perp90_pair_counts_60_120_180_300_480": [int(x) for x in perp90_counts],
        "perp90_pair_total": int(perp90_counts.sum()),
        "elapsed_sec": round(time.time() - t0, 2),
    }
    print(json.dumps(report, indent=2))
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
