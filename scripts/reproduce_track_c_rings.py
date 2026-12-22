#!/usr/bin/env python3
"""Track C shifted-core ring null test, leave-one-SBID-out and SBID block bootstrap.

Writes m_trackc_null_stress.json (paper Section 5.1 and Figure 3). Requires
emu79_dedup.npz and zcat_master.npz inside --cache-dir (or GRG_CACHE_DIR).

--edge-rule strict (published): the shifted position lies inside the core's own SBID
    with a 5' edge margin and within 120" of an EMU component. "Inside the SBID" is the
    RA/Dec bounding box of that SBID's components: the script behind the archived 100x
    run (track_c_shifted_core_audit.json) is no longer available, so this only
    approximates its rule. The 10'-30' ring is the calibration against that run.
--edge-rule loose: only an EMU component within 180" is required. This lets cores fall
    in sparsely covered edges and biases the null low; kept for comparison only.
--edge-rule area: same bounding box and margin, but the footprint is at least half the
    median component count within 10', a scale much larger than the 260" lobe search. The
    120" condition of the strict rule rejects empty patches of sky and so raises the lobe
    density around shifted positions; this rule keeps them. Written to
    m_trackc_null_area_footprint.json.
Cores with no valid shift after 20 tries are excluded. A shifted core stays assigned to
its original SBID.
"""
import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

BINS = ["60-120", "120-180", "180-300", "300-480"]
RINGS = [(10, 30), (5, 10), (10, 20), (20, 30)]
SEED = 20261224
G = {}


def xyz(ra, dec):
    r, d = np.deg2rad(ra), np.deg2rad(dec)
    return np.column_stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])


def chord(arcsec):
    return 2 * np.sin(np.deg2rad(arcsec / 3600) / 2)


def dra(a, b):
    return (a - b + 180) % 360 - 180


def init(cache):
    e = np.load(Path(cache) / "emu79_dedup.npz")
    ra, dec, fp, fi, rms, sb = (e[k] for k in ("ra", "dec", "fp", "fi", "rms", "sbid"))
    z = np.load(Path(cache) / "zcat_master.npz", allow_pickle=True)
    zm = (z["is_spec"] == 1) & (z["z"] >= 0.05) & (z["z"] <= 6.0)
    X = xyz(ra, dec)
    with np.errstate(divide="ignore", invalid="ignore"):
        q = fi / fp
    cand = np.flatnonzero((fi >= 0.3) & (fp > 0) & (q <= 1.8) & (rms <= 0.15))
    d, _ = cKDTree(xyz(z["ra"][zm], z["dec"][zm])).query(X[cand], distance_upper_bound=chord(3))
    cores = cand[np.isfinite(d)]
    lobes = np.flatnonzero((fi >= 1.5) & (rms <= 0.20))
    u, k = np.unique(sb[cores], return_inverse=True)
    box = np.zeros((len(u), 5))  # ra0, dra_min, dra_max, dec_min, dec_max
    for i, s in enumerate(u):
        m = sb == s
        r0 = np.rad2deg(np.angle(np.exp(1j * np.deg2rad(ra[m])).mean()))
        w = dra(ra[m], r0)
        box[i] = r0, w.min(), w.max(), dec[m].min(), dec[m].max()
    G.update(ra=ra, dec=dec, cores=cores, lobes=lobes, lra=ra[lobes], ldec=dec[lobes],
             lfi=fi[lobes].astype(float), sb=k, sbids=u, ltree=cKDTree(X[lobes]), tree=cKDTree(X), box=box[k])
    pick = np.random.default_rng(1).choice(len(X), min(4000, len(X)), replace=False)
    G["n600"] = np.median(G["tree"].query_ball_point(X[pick], chord(600), return_length=True))


def evaluate(cra, cdec, self_idx=None):
    """Bin index of the best pair per core (-1 = none) and number of lobes."""
    P = xyz(cra, cdec)
    nb = G["ltree"].query_ball_point(P, chord(260))
    out, n = np.full(len(cra), -1), np.zeros(len(cra), int)
    for i, l in enumerate(nb):
        if not l:
            continue
        l = np.asarray(l)
        if self_idx is not None:
            l = l[G["lobes"][l] != self_idx[i]]
        dx = dra(G["lra"][l], cra[i]) * np.cos(np.deg2rad(cdec[i])) * 3600
        dy = (G["ldec"][l] - cdec[i]) * 3600
        k = np.hypot(dx, dy) > 6
        l, dx, dy = l[k], dx[k], dy[k]
        f = G["lfi"][l]
        if len(l) > 80:
            t = np.argsort(f)[-80:]
            dx, dy, f = dx[t], dy[t], f[t]
        n[i] = len(f)
        if len(f) < 2:
            continue
        a, b = np.triu_indices(len(f), 1)
        vx, vy = dx[b] - dx[a], dy[b] - dy[a]
        L = np.hypot(vx, vy)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = -(dx[a] * vx + dy[a] * vy) / L**2
            p = np.abs(dx[a] * vy - dy[a] * vx) / L
        lim = np.minimum(16, np.maximum(6, 0.065 * L))
        ok = ((L >= 60) & (L <= 480) & (np.abs(np.log10(f[a] / f[b])) <= 1)
              & (t >= 0.25) & (t <= 0.75) & (p <= lim))
        if ok.any():
            s = p[ok] / lim[ok] + 0.5 * np.abs(t[ok] - 0.5)
            out[i] = np.searchsorted([120, 180, 300], L[ok][np.argmin(s)], side="right")
    return out, n


def shift(rng, r0, r1, rule):
    c = G["cores"]
    ra0, dec0 = G["ra"][c], G["dec"][c]
    ra, dec, bad = ra0.copy(), dec0.copy(), np.arange(len(c))
    for _ in range(20):
        m = len(bad)
        r = np.sqrt(rng.uniform(r0**2, r1**2, m)) / 60
        a = rng.uniform(0, 2 * np.pi, m)
        x = ra0[bad] + r * np.cos(a) / np.cos(np.deg2rad(dec0[bad]))
        y = dec0[bad] + r * np.sin(a)
        if rule == "area":
            ok = G["tree"].query_ball_point(xyz(x, y), chord(600), return_length=True) >= 0.5 * G["n600"]
        else:
            d, _ = G["tree"].query(xyz(x, y), distance_upper_bound=chord(120 if rule == "strict" else 180))
            ok = np.isfinite(d)
        if rule != "loose":
            B = G["box"][bad]
            w, mr = dra(x, B[:, 0]), 5 / 60 / np.cos(np.deg2rad(y))
            ok &= (w >= B[:, 1] + mr) & (w <= B[:, 2] - mr)
            ok &= (y >= B[:, 3] + 5 / 60) & (y <= B[:, 4] - 5 / 60)
        ra[bad[ok]], dec[bad[ok]] = x[ok], y[ok]
        bad = bad[~ok]
        if not len(bad):
            break
    keep = np.ones(len(c), bool)
    keep[bad] = False
    return ra[keep] % 360, dec[keep], len(bad), keep


def job(a):
    rule, r, seed = a
    ra, dec, nbad, keep = shift(np.random.default_rng(seed), *r, rule)
    b, n = evaluate(ra, dec)
    return rule, r, [int((b == i).sum()) for i in range(4)], int((n >= 2).sum()), float(n.mean()), nbad, \
        np.bincount(G["sb"][keep][b == 0], minlength=len(G["sbids"]))


def ring_summary(ring, rows, real):
    C = np.array([x[2] for x in rows])
    n, bins = len(C), {}
    for i, b in enumerate(BINS):
        m, sd = float(C[:, i].mean()), float(C[:, i].std(ddof=1))
        bins[b] = {"real": real[i], "null_mean": round(m, 2), "null_std": round(sd, 2), "ratio": round(real[i] / m, 3),
                   "p_emp_one_sided": round((1 + int((C[:, i] >= real[i]).sum())) / (n + 1), 5),
                   "z_score": round((real[i] - m) / sd, 2)}
    return {"ring_arcmin": list(ring), "n_mc": n,
            "mean_unshifted_excluded": round(float(np.mean([x[5] for x in rows])), 2),
            "max_unshifted_excluded": max(x[5] for x in rows),
            "mean_n_groups": round(float(np.mean([x[3] for x in rows])), 1),
            "mean_lobes_per_core": round(float(np.mean([x[4] for x in rows])), 4),
            "total_null_mean": round(float(C.sum(1).mean()), 2),
            "total_null_std": round(float(C.sum(1).std(ddof=1)), 2), "bins": bins}


def by_sbid(null, real, sbids, rng, n_boot=2000):
    """Leave-one-SBID-out range and SBID block bootstrap of real/null, 60"-120"."""
    loo = (real.sum() - real) / (null.sum() - null)
    i = rng.integers(0, len(real), (n_boot, len(real)))
    R, N = real[i].sum(1), null[i].sum(1)
    q = lambda v: [round(float(x), 3) for x in np.percentile(v, [2.5, 97.5])]
    top = np.argsort(-real, kind="stable")[:5]
    return {"n_sbids": len(real), "n_sbids_with_ge1_real_60_120": int((real > 0).sum()),
            "max_real_60_120_in_single_sbid": int(real.max()),
            "min_leave_one_out_ratio": round(float(loo.min()), 3), "min_leave_one_out_sbid": int(sbids[loo.argmin()]),
            "max_leave_one_out_ratio": round(float(loo.max()), 3), "max_leave_one_out_sbid": int(sbids[loo.argmax()]),
            "top5_contributing_sbids_columns": ["sbid", "real", "null_mean", "ratio_without_sbid"],
            "top5_contributing_sbids": [[int(sbids[t]), int(real[t]), round(float(null[t]), 3), round(float(loo[t]), 3)] for t in top],
            "bootstrap_n": n_boot, "bootstrap_ratio_median": round(float(np.median(R / N)), 3),
            "bootstrap_ratio_ci95": q(R / N), "bootstrap_diff_median": round(float(np.median(R - N)), 2),
            "bootstrap_diff_ci95": q(R - N), "bootstrap_p_ratio_le_1": float(np.mean(R <= N))}


def figure(out, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x, w = np.arange(4), 0.19
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    ax.bar(x - 1.5 * w, list(out["real_counts"].values()), w, color="#1f4e79", ec="black", lw=0.4, label="Real EMU-79 (N=1,300)")
    for j, (r, c) in enumerate(zip(("5-10", "10-20", "20-30"), ("#6baed6", "#fd8d3c", "#74c476"))):
        v = out["rings"][r]
        b = [v["bins"][k] for k in BINS]
        ax.bar(x + (j - 0.5) * w, [k["null_mean"] for k in b], w, yerr=[k["null_std"] for k in b], capsize=2, color=c,
               ec="black", lw=0.4, label=f"Shifted {r.replace('-', '–')}′ ({v['n_mc']} MC)")
    ax.set_xticks(x, [f"{b.replace('-', '–')}″" for b in BINS])
    ax.set_ylabel("Selected Pairs (1 best / core)")
    ax.set_yscale("log")
    ax.set_ylim(5, 1600)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=7.2, loc="upper left", framealpha=0.92)
    ax.set_title("Track C Null Sensitivity Across Three Shifted-Core Rings", fontsize=9.2)
    fig.tight_layout()
    fig.savefig(path, dpi=200)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache-dir", default=os.environ.get("GRG_CACHE_DIR", "."), help="Directory with the two .npz inputs")
    ap.add_argument("--edge-rule", choices=("strict", "area", "loose"), default="strict")
    ap.add_argument("--n-mc", type=int, default=300, help="Realizations per ring")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out-json", default="", help="Optional path for the result JSON")
    ap.add_argument("--out-fig", default="", help="Optional path for the Figure 3 PNG")
    a = ap.parse_args()
    t0 = time.time()
    init(a.cache_dir)
    c = G["cores"]
    b, n = evaluate(G["ra"][c], G["dec"][c], c)
    real = [int((b == i).sum()) for i in range(4)]
    assert real == [93, 60, 343, 804], f"observed counts not reproduced: {real}"
    sbids = G["sbids"]
    real_sb = np.bincount(G["sb"][b == 0], minlength=len(sbids))
    G.clear()
    rule = {"strict": "inside RA/Dec bounding box of the core's SBID components with 5 arcmin margin, and EMU component within 120 arcsec",
            "area": "inside the same bounding box and margin, and at least half the median EMU component count within 10 arcmin",
            "loose": "EMU component within 180 arcsec"}[a.edge_rule]
    out = {"script": "scripts/reproduce_track_c_rings.py", "seed": SEED, "edge_rule": a.edge_rule, "edge_rule_definition": rule,
           "real_counts": dict(zip(BINS, real)), "real_n_cores": len(c), "real_n_groups_ge2_lobes": int((n >= 2).sum()),
           "real_mean_lobes_per_core": round(float(n.mean()), 4), "rings": {}}
    plan = [(a.edge_rule, r) for r in RINGS for _ in range(a.n_mc)]
    seeds = np.random.SeedSequence(SEED).spawn(len(plan))
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.cache_dir,)) as ex:
        res = list(ex.map(job, [(*p, s) for p, s in zip(plan, seeds)], chunksize=4))
    for i, r in enumerate(RINGS):
        rows, k = res[i * a.n_mc:(i + 1) * a.n_mc], f"{r[0]}-{r[1]}"
        v = ring_summary(r, rows, real)
        if r == (10, 30):
            out["calibration_ring_10-30"] = v
        else:
            out["rings"][k] = v
        if r == (10, 20):
            sb = by_sbid(np.mean([x[6] for x in rows], axis=0), real_sb, sbids, np.random.default_rng([SEED, i]))
    out["leave_one_sbid_out_and_bootstrap_60_120"] = {"null_ring": "10-20", **sb}
    out["runtime_sec"] = round(time.time() - t0, 1)
    text = json.dumps(out, indent=2) + "\n"
    print(text)
    if a.out_json:
        Path(a.out_json).write_text(text, encoding="utf-8", newline="\n")
    if a.out_fig:
        figure(out, a.out_fig)


if __name__ == "__main__":
    main()
