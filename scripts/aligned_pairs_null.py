#!/usr/bin/env python3
"""Chance-pair control for EMU pairs whose two lobes both point along the source axis.

The pairs are those of the main EMU search (best pair per core). A pair is aligned if both lobe components have a
deconvolved major axis >= 8 arcsec and a position angle within 20 degrees of the line joining them. These are the
limits of the supplementary search; they were applied to the main search only after its results were known.
Null: shifted cores, position accepted inside the bounding box of the core's SBID (5 arcmin margin) if the EMU
component count within 10 arcmin is at least half the median ("area" rule of reproduce_track_c_rings.py). The same
function pairs the real and the shifted cores.

Requires emu79_dedup.npz and zcat_master.npz in --cache-dir. Writes m_aligned_pairs_null.json.
usage: aligned_pairs_null.py --cache-dir DIR [--n 500] [--workers 4]
"""
import argparse, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import reproduce_track_c_rings as R

EDGES = (60, 120, 180, 300, 480.01)
CUTS = [(8, 20), (5, 20), (12, 20), (8, 10), (8, 30)]  # (minimum axis in arcsec, maximum angle in degrees); first is adopted
RINGS = [(10, 30), (5, 10), (20, 30)]
SEED = 20261225
S = {}


def setup(cache):
    if S:
        return
    R.init(cache)
    G, e = R.G, np.load(Path(cache) / "emu79_dedup.npz")
    S.update(pa=e["pa"][G["lobes"]].astype(float), dc=e["dcmaj"][G["lobes"]].astype(float))


def pairs(ra, dec, own=None):
    """Best pair of each core: core number, separation, smaller deconvolved axis, larger angle to the pair axis."""
    G, out = R.G, []
    nb = G["ltree"].query_ball_point(R.xyz(ra, dec), R.chord(260))
    for i, n in enumerate(nb):
        n = np.array(n, int)
        if own is not None and len(n):
            n = n[G["lobes"][n] != own[i]]
        if len(n) < 2:
            continue
        x, y = R.dra(G["lra"][n], ra[i]) * np.cos(np.radians(dec[i])) * 3600, (G["ldec"][n] - dec[i]) * 3600
        k = np.hypot(x, y) > 6
        n, x, y = n[k], x[k], y[k]
        if len(n) < 2:
            continue
        p, q = np.triu_indices(len(n), 1)
        vx, vy = x[q] - x[p], y[q] - y[p]
        L = np.hypot(vx, vy) + 1e-9
        t, h = -(x[p] * vx + y[p] * vy) / L**2, np.abs(x[p] * vy - y[p] * vx) / L
        lim = np.clip(0.065 * L, 6, 16)
        ok = (L >= 60) & (L <= 480) & (np.abs(np.log10(G["lfi"][n[p]] / G["lfi"][n[q]])) <= 1) & (np.abs(t - 0.5) <= 0.25) & (h <= lim)
        if not ok.any():
            continue
        j = np.where(ok, h / lim + 0.5 * np.abs(t - 0.5), 9).argmin()
        a, two = np.degrees(np.arctan2(vx[j], vy[j])), n[[p[j], q[j]]]
        out.append((i, L[j], S["dc"][two].min(), np.abs((S["pa"][two] - a + 90) % 180 - 90).max()))
    return np.array(out).reshape(-1, 4)


def count(P):
    h = lambda m: np.histogram(P[m, 1], EDGES)[0]
    return np.array([h(slice(None))] + [h((P[:, 2] >= c) & (P[:, 3] < g)) for c, g in CUTS])


def shifted(job):
    cache, ring, seed, n = job
    setup(cache)
    G, rng, res = R.G, np.random.default_rng([SEED, seed, *ring]), []
    c = G["cores"]
    ra, dec, box, m = G["ra"][c], G["dec"][c], G["box"], 5 / 60
    for _ in range(n):
        a, d, bad = np.full(len(c), np.nan), np.full(len(c), np.nan), np.arange(len(c))
        for _ in range(20):
            r, th = np.sqrt(rng.uniform(ring[0] ** 2, ring[1] ** 2, len(bad))) / 60, rng.uniform(0, 2 * np.pi, len(bad))
            y = dec[bad] + r * np.sin(th)
            x = ra[bad] + r * np.cos(th) / np.cos(np.radians(y))
            w = R.dra(x, box[bad, 0])
            ok = (w >= box[bad, 1] + m) & (w <= box[bad, 2] - m) & (y >= box[bad, 3] + m) & (y <= box[bad, 4] - m)
            ok[ok] = G["tree"].query_ball_point(R.xyz(x[ok], y[ok]), R.chord(600), return_length=True) >= 0.5 * G["n600"]
            a[bad[ok]], d[bad[ok]] = x[ok], y[ok]
            bad = bad[~ok]
            if not len(bad):
                break
        g = np.isfinite(a)
        res.append(count(pairs(a[g] % 360, d[g])))
    return ring, np.array(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--workers", type=int, default=4)
    here = Path(__file__).resolve().parents[1]
    ap.add_argument("--out-json", type=Path, default=(here / "catalog" if (here / "catalog").is_dir() else here) / "m_aligned_pairs_null.json")
    a = ap.parse_args()
    setup(a.cache_dir)
    G, c = R.G, R.G["cores"]
    P = pairs(G["ra"][c], G["dec"][c], c)
    real = count(P)
    al = P[(P[:, 2] >= CUTS[0][0]) & (P[:, 3] < CUTS[0][1])]
    # chunks of 25 give the same result for any number of workers
    jobs = [(a.cache_dir, r, s, min(25, n - 25 * s)) for r, n in zip(RINGS, (a.n, a.n // 2, a.n // 2)) for s in range(-(-n // 25))]
    mc = {r: [] for r in RINGS}
    with ProcessPoolExecutor(a.workers) as ex:
        for r, x in ex.map(shifted, jobs):
            mc[r].append(x)
    out = dict(seed=SEED, bins=["60-120", "120-180", "180-300", "300-480"], all_pairs=real[0].tolist(), adopted_cut=dict(min_deconvolved_axis_arcsec=8, max_angle_deg=20), rings={}, cuts={})
    for r, x in mc.items():
        x = np.concatenate(x)
        p = (1 + (x >= real).sum(0)) / (len(x) + 1)
        out["rings"]["%d-%d" % r] = dict(n=len(x), all_mean=x[:, 0].mean(0).round(6).tolist(), aligned=real[1].tolist(), aligned_mean=x[:, 1].mean(0).round(6).tolist(),
                                         aligned_std=x[:, 1].std(0, ddof=1).round(6).tolist(), p_one_sided=p[1].round(6).tolist(), p_bonferroni4=np.minimum(1, 4 * p[1]).round(6).tolist())
        if r == RINGS[0]:
            for k, (ax, g) in enumerate(CUTS, 1):
                out["cuts"][f"axis>={ax}, angle<{g}"] = dict(observed=real[k].tolist(), mean=x[:, k].mean(0).round(6).tolist(), p_one_sided=p[k].round(6).tolist())
    # largest number of aligned pairs from one SBID, i.e. the smallest count after leaving one SBID out
    b, sb = np.digitize(al[:, 1], EDGES) - 1, G["sb"][al[:, 0].astype(int)]
    out["aligned_leave_one_sbid_out_min"] = [int((b == k).sum() - (np.bincount(sb[b == k]).max() if (b == k).any() else 0)) for k in range(4)]
    out["n_sbid_with_aligned_pairs"] = [int(len(set(sb[b == k]))) for k in range(4)]
    out["aligned_pairs"] = [dict(core_ra_deg=round(float(G["ra"][c[int(i)]]), 5), core_dec_deg=round(float(G["dec"][c[int(i)]]), 5), sep_arcsec=round(float(L), 1), min_axis_arcsec=round(float(x), 1), max_angle_deg=round(float(g), 1)) for i, L, x, g in al[al[:, 1].argsort()]]
    a.out_json.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "aligned_pairs"}, indent=1))
