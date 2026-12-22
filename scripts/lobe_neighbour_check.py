#!/usr/bin/env python3
"""Look for a neighbouring radio source that a lobe may belong to, for each of the 38 systems.

Rule, fixed before it was applied: a lobe is doubtful if (a) it is not joined to the core at 3 sigma and (b) a radio
source outside the measured source, at least half as bright as the lobe (integrated flux density), lies within 90
arcsec of the lobe peak. A system with a doubtful lobe goes to Tier C. The rule is used only to lower a tier.
The lobes are the pair selected by the EMU search where there is one, and otherwise the brightest peak of
lobe_host_check.csv on either side of the host. Neighbours come from the ASKAP
image itself and, outside the image, from the RACS-mid catalogue (Duchesne et al. 2024, VizieR J/other/PASA/41.3).

usage: lobe_neighbour_check.py [--pilot-fits DIR ...]     (writes lobe_neighbour_check.csv; needs internet access)
"""
import argparse, csv, re, subprocess, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage

warnings.simplefilter("ignore")
REPO = Path(__file__).resolve().parents[1]
RADIUS, RATIO, ALPHA = 90, 0.5, -0.8
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--pilot-fits", type=Path, nargs="*", default=[])
p.add_argument("--catalog-dir", type=Path, default=REPO / "catalog")
a = p.parse_args()
PILOT = {"J234258.7-292203": "J234258_FLASH_SB81017.fits", "J023435.8-380015": "J023435_EMU_SB74400.fits",
         "J034021.6-311352": "J034021_EMU_SB75104.fits", "J003132.1-201021": "J003132_SB89519_emu.fits",
         "J000416.7-290235": "SB67830_racs_mid_cutout.fits"}
FILES = {f.name: f for d in [REPO / "data/casda_fits", *a.pilot_fits] for f in Path(d).rglob("*.fits")}
read = lambda n: list(csv.DictReader(open(a.catalog_dir / n, encoding="utf-8-sig")))
PEAKS = read("lobe_host_check.csv")
# B3_11: the adopted inner pair is used, not the outer pair selected by the search
PAIRS = {q["name"]: q for q in read("trackc_selected_pairs_23.csv") if not q["name"].startswith("B3_11")}
# J000416.7-290235: the diffuse eastern lobe is below the 7 sigma limit of the peak list; the compact peak 64 arcsec
# south of the host is not opposite the western lobe and is not part of the source
PAIRS["J000416.7-290235"] = dict(lobe_e_ra_deg="1.08242", lobe_e_dec_deg="-29.04529", lobe_w_ra_deg="1.043738", lobe_w_dec_deg="-29.039755")
# peaks outside the measured source (as in tier_criteria.py)
OUTSIDE = {("J023435.8-380015", "149.3"), ("M1 J004059-0651", "107.3"), ("B4_2 J011012-0310", "191.2"), ("J000416.7-290235", "64.1")}
FREQ = {}
for r in read("measurements_by_fits.csv"):
    if r["freq_mhz"]:
        FREQ.setdefault(r["source_name"], float(r["freq_mhz"]))


def racs(ra, de):
    c = ["curl", "-s", "--max-time", "30", "-G", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"]
    for q in ("-source=J/other/PASA/41.3", f"-c={ra} {de:+}", "-c.rs=420", "-out.max=500", "-out=RAJ2000,DEJ2000,Ftot,Fpeak"):
        c += ["--data-urlencode", q]
    for _ in range(3):
        s = subprocess.run(c, capture_output=True).stdout.decode("latin1")
        if "#INFO" in s:
            out = []
            for l in s.splitlines():
                v = l.split("\t")
                if len(v) == 4 and re.match(r"\s*\d", v[0]):
                    out.append([float(x) for x in v])
            return out
    raise RuntimeError("no answer from VizieR")


def check(r):
    n = r["name"]
    fn = PILOT.get(n) or next(v for v in r.values() if v and str(v).startswith("cutout"))
    hdu = fits.open(FILES[fn])[0]
    h, w, d = hdu.header, WCS(hdu.header).celestial, np.squeeze(hdu.data).astype(float)
    seen = np.isfinite(d) & (d != 0)
    d = np.nan_to_num(d)
    v = d[seen]
    for _ in range(4):
        m = np.median(v)
        v = v[abs(v - m) < 3 * 1.4826 * np.median(abs(v - m))]
    s = v.std(ddof=1)
    ra0, de0 = float(r["host_ra_deg"] or r["radio_ra_deg"]), float(r["host_dec_deg"] or r["radio_dec_deg"])
    iy, ix = np.indices(d.shape)
    ra, de = w.wcs_pix2world(ix, iy, 0)
    off = lambda q, e: (((np.asarray(q) - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)) * 3600, (np.asarray(e) - de0) * 3600)
    x, y = off(ra, de)
    lab, k = ndimage.label(d > 3 * s, np.ones((3, 3)))
    pix = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    beam = np.pi / (4 * np.log(2)) * h["BMAJ"] * h["BMIN"] * 3600**2 / pix**2
    flux = lambda i: d[lab == i].sum() / beam * 1e3
    near = lambda X, Y, rad: lab[np.hypot(x - X, y - Y) < rad]
    core = set(near(0, 0, 6)) - {0}
    ps = [q for q in PEAKS if q["name"] == n and q["in_published_size"] != "0" and (n, q["sep_host_arcsec"]) not in OUTSIDE]
    ps = [dict(sep=float(q["sep_host_arcsec"]), pa=float(q["pa_deg"]), snr=float(q["snr"]), xy=[float(t) for t in off(float(q["peak_ra_deg"]), float(q["peak_dec_deg"]))]) for q in ps]
    lobes = []
    if n in PAIRS:
        for t in "ew":
            X, Y = (float(v) for v in off(float(PAIRS[n][f"lobe_{t}_ra_deg"]), float(PAIRS[n][f"lobe_{t}_dec_deg"])))
            lobes.append(dict(sep=round(float(np.hypot(X, Y)), 1), pa=round(float(np.degrees(np.arctan2(X, Y))) % 360, 1), xy=[X, Y]))
    for q in ps + lobes:
        q["isl"] = int(near(*q["xy"], 6).max())
    own = core | {q["isl"] for q in ps + lobes}
    if not lobes:
        side = lambda q, t: abs((q["pa"] - t["pa"] + 180) % 360 - 180) < 90
        top = max(ps, key=lambda q: q["snr"])
        lobes = [top] + sorted((q for q in ps if not side(q, top)), key=lambda q: -q["snr"])[:1]
    cat = racs(ra0, de0)
    scale = (1367.5 / FREQ.get(n, 943.5)) ** ALPHA
    rows = []
    for q in lobes:
        X, Y = q["xy"]
        joined = q["isl"] in core
        assert q["isl"], n + ": no emission at a lobe"
        f = flux(q["isl"])
        inside = np.hypot(x - X, y - Y) < RADIUS
        area = np.pi * RADIUS**2 / pix**2
        found = []
        for i in set(lab[inside & (d > 5 * s)]) - own - {0}:
            j = np.argmax(np.where(lab == i, d, -1))
            if np.hypot(x.flat[j] - X, y.flat[j] - Y) < RADIUS and flux(i) >= RATIO * f:
                found.append((round(float(np.hypot(x.flat[j] - X, y.flat[j] - Y)), 1), round(float(flux(i) / f), 2), "image", round(float(ra.flat[j]), 5), round(float(de.flat[j]), 5)))
        for cr, cd, ft, fp in cat:
            cx, cy = off(cr, cd)
            px, py = (int(round(float(t))) for t in w.wcs_world2pix(cr, cd, 0))
            covered = 4 <= px < d.shape[1] - 4 and 4 <= py < d.shape[0] - 4 and seen[py - 4:py + 5, px - 4:px + 5].all()
            if not covered and np.hypot(cx - X, cy - Y) < RADIUS and not any(np.hypot(*(np.subtract(off(t[3], t[4]), (cx, cy)))) < 8 for t in found) and ft >= RATIO * f * scale:
                found.append((round(float(np.hypot(cx - X, cy - Y)), 1), round(ft / (f * scale), 2), "RACS-mid", cr, cd))
        found.sort()
        rows.append(dict(name=n, evidence_tier=r["evidence_tier"], lobe_sep_arcsec=q["sep"], lobe_pa_deg=q["pa"], lobe_flux_mjy="" if joined else round(float(f), 2), joined_to_core_3s=int(joined),
                         image_coverage=round(float((inside & seen).sum() / area), 2), n_neighbours=len(found), doubtful=int(bool(found) and not joined),
                         neighbours="; ".join(f"{t[0]} arcsec, flux ratio {t[1]}, {t[2]} ({t[3]}, {t[4]})" for t in found)))
    return rows


T = read("table1_zspec_grgs.csv") + read("table2_zphot_candidates.csv")
with ThreadPoolExecutor(4) as ex:
    out = [q for z in ex.map(check, T) for q in z]
with open(a.catalog_dir / "lobe_neighbour_check.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0], lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for q in out:
    print(*q.values(), sep=" | ")
bad = sorted({q["name"] for q in out if q["doubtful"]})
print(len(T), "systems,", len(out), "lobes;", sum(q["joined_to_core_3s"] for q in out), "joined to the core; systems with a doubtful lobe:", len(bad), bad)
