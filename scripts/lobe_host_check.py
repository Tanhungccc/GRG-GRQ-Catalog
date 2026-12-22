#!/usr/bin/env python3
"""Look for a separate host galaxy at each lobe of every candidate.

1. Take radio peaks (>= 7 sigma, 18 arcsec or more from the host) on the ASKAP image, inside 0.85 x the 3-sigma LAS.
2. Mark the peaks in the 5-sigma islands that reproduce the published size to 5 arcsec (blank if none do).
3. Query VLASS (Gordon et al. 2021) and FIRST within 6 arcsec of each peak, and CatWISE2020 and
   Duncan (2022) within 25 arcsec.
4. Flag a peak if an optical/infrared source lies within 1.5 arcsec of a VLASS or FIRST component there.
   The density of sources 10-25 arcsec from the peaks gives the number expected by chance.
5. Where a peak has no VLASS or FIRST component, give the nearest Duncan (2022) object within 1.5 arcsec
   of the ASKAP peak itself (weaker evidence: the beam is about 15 arcsec); these peaks are not flagged.

usage: lobe_host_check.py --pilot-fits DIR [DIR ...] --cache cache.json --out-csv catalog/lobe_host_check.csv
The five pilot-search images are not in the repository; without --pilot-fits those systems are skipped.
"""
import argparse, concurrent.futures, csv, itertools, json, re, subprocess, warnings
from pathlib import Path
import numpy as np
import astropy.units as u
from astropy.cosmology import Planck18
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage
from scipy.spatial import ConvexHull

warnings.simplefilter("ignore")
REPO = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--catalog-dir", type=Path, default=REPO / "catalog")
p.add_argument("--pilot-fits", type=Path, nargs="*", default=[])
p.add_argument("--cache", type=Path, default=Path("lobe_host_cache.json"))
p.add_argument("--out-csv", type=Path, default=REPO / "catalog" / "lobe_host_check.csv")
a = p.parse_args()
PILOT = {"J234258.7-292203": "J234258_FLASH_SB81017.fits", "J023435.8-380015": "J023435_EMU_SB74400.fits",
         "J034021.6-311352": "J034021_EMU_SB75104.fits", "J003132.1-201021": "J003132_SB89519_emu.fits",
         "J000416.7-290235": "SB67830_racs_mid_cutout.fits"}
CATS = {"VLASS": ("J/ApJS/255/30/comp", 6, "RAJ2000,DEJ2000,Ftot,Fpeak,DCMaj"), "FIRST": ("VIII/92", 6, "RAJ2000,DEJ2000,Fpeak,Fint"),
        "D22": ("VII/292", 25, "**"), "CatWISE": ("II/365/catwise", 25, "RA_ICRS,DE_ICRS,W1mproPM,W2mproPM")}
FILES = {f.name: f for d in [REPO / "data/casda_fits", *a.pilot_fits] for f in Path(d).rglob("*.fits")}


def read(name):
    f = a.catalog_dir / name
    return list(csv.DictReader(open(f, encoding="utf-8-sig"))) if f.is_file() else []


def hull(xy):
    try:
        xy = xy[ConvexHull(xy).vertices]
    except Exception:
        pass
    return np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)).max()


def peaks(r, pair):
    name = r["name"]
    fn = PILOT.get(name) or next(v for v in r.values() if v and str(v).startswith("cutout"))
    if fn not in FILES:
        print("no image:", name)
        return []
    hdu = fits.open(FILES[fn])[0]
    w, d = WCS(hdu.header).celestial, np.nan_to_num(np.squeeze(hdu.data).astype(float))
    ra0, de0 = float(r["host_ra_deg"] or r["radio_ra_deg"]), float(r["host_dec_deg"] or r["radio_dec_deg"])
    z = float(re.match(r"[\d.]+", r["z"])[0])
    size = [float(v) for v in re.findall(r"\d+\.\d+", r["d_mpc"])][:2]
    ang = lambda D: D * 60e3 / Planck18.kpc_proper_per_arcmin(z).value
    las5, las3 = float(r["las_5s_arcsec"] or ang(min(size))), float(r["las_3s_arcsec"] or ang(max(size)))
    v = d[d != 0]
    for _ in range(4):
        m = np.median(v)
        v = v[abs(v - m) < 3 * 1.4826 * np.median(abs(v - m))]
    s = v.std(ddof=1)
    iy, ix = np.indices(d.shape)
    ra, de = w.wcs_pix2world(ix, iy, 0)
    x, y = ((ra - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)) * 3600, (de - de0) * 3600
    rad = np.hypot(x, y)
    lab, n = ndimage.label(d > 5 * s, np.ones((3, 3)))
    at = lambda q: lab[tuple(np.round(w.wcs_world2pix(*q, 0)[::-1]).astype(int))]
    isl = {i: np.c_[x[lab == i], y[lab == i]] for i in range(1, n + 1) if (lab == i).sum() > 3 and rad[lab == i].min() < las5}
    must = {at((ra0, de0))} | ({at(q) for q in pair} if pair else set())
    must = {i for i in must if i in isl}
    # islands (at most three, always including the core and the lobes of the EMU search) that give the published size
    combos = [must | set(c) for k in range(0, 3) for c in itertools.combinations([i for i in isl if i not in must], k) if 0 < len(must | set(c)) <= max(3, len(must))]
    best = min(combos, key=lambda c: (abs(hull(np.vstack([isl[i] for i in c])) - las5) > 2, len(c), abs(hull(np.vstack([isl[i] for i in c])) - las5)))
    # (islands within 2 arcsec of the published size are preferred, then the fewest islands)
    diff = hull(np.vstack([isl[i] for i in best])) - las5
    pix = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    k = max(3, int(round(12 / pix)) | 1)
    out = []
    for j in zip(*np.where((d == ndimage.maximum_filter(d, k)) & (d > 7 * s) & (rad > 18) & (rad < 0.85 * las3))):
        out.append(dict(name=name, z=r["z"], peak_ra_deg=round(float(ra[j]), 6), peak_dec_deg=round(float(de[j]), 6), snr=round(float(d[j] / s), 1), sep_host_arcsec=round(float(rad[j]), 1),
                        pa_deg=round(float(np.degrees(np.arctan2(x[j], y[j]))) % 360, 1), in_published_size=int(lab[j] in best) if abs(diff) < 5 else "", las5_diff_arcsec=round(float(diff), 1)))
    return sorted(out, key=lambda o: -o["snr"])[:6]


def ask(job):
    key, t, r, cols = job
    ra, de = key.split("|")[1:]
    for _ in range(3):
        c = ["curl", "-s", "--max-time", "25", "-G", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"]
        for q in (f"-source={t}", f"-c={ra} {float(de):+}", f"-c.rs={r}", "-out.max=300", f"-out={cols}"):
            c += ["--data-urlencode", q]
        s = subprocess.run(c, capture_output=True).stdout.decode("latin1")
        if "#INFO" in s:
            return key, s
    raise RuntimeError("no answer: " + key)


def deg(s, f):
    v = [float(q) for q in s.strip("+-").split()]
    return float(s) if len(v) == 1 else f * (v[0] + v[1] / 60 + v[2] / 3600) * (-1 if s[0] == "-" else 1)


def table(s):
    rows, head, skip = [], None, 0
    for l in s.splitlines():
        if l.startswith("#Table"):
            head = None
        if l.startswith("#") or not l.strip():
            continue
        c = [q.strip() for q in l.split("\t")]
        if head is None:
            head, skip = c, 2
        elif skip:
            skip -= 1
        else:
            q = dict(zip(head, c))
            A, B = q.get("RAJ2000") or q.get("RA_ICRS"), q.get("DEJ2000") or q.get("DE_ICRS")
            if A and B:
                rows.append((deg(A, 15), deg(B, 1), q))
    return rows


sep = lambda q, ra, de: float(np.hypot(((q[0] - ra + 180) % 360 - 180) * np.cos(np.radians(de)), q[1] - de) * 3600)
pairs = {r["name"]: [(float(r[f"lobe_{k}_ra_deg"]), float(r[f"lobe_{k}_dec_deg"])) for k in "ew"] for r in read("trackc_selected_pairs_23.csv") if not r["name"].startswith("B3_11")}
P = [o for t in ("table1_zspec_grgs.csv", "table2_zphot_candidates.csv", "excluded_lobe_hosts.csv") for r in read(t) for o in peaks(r, pairs.get(r["name"]))]
cache = json.loads(a.cache.read_text()) if a.cache.is_file() else {}
jobs = [(f"{k}|{o['peak_ra_deg']}|{o['peak_dec_deg']}", *c) for o in P for k, c in CATS.items()]
with concurrent.futures.ThreadPoolExecutor(16) as ex:
    cache.update(ex.map(ask, [j for j in jobs if j[0] not in cache]))
a.cache.write_text(json.dumps(cache))
dens = {"D22": 0, "CatWISE": 0}
nref = ndir = 0
for o in P:
    g = {k: table(cache[f"{k}|{o['peak_ra_deg']}|{o['peak_dec_deg']}"]) for k in CATS}
    here = (o["peak_ra_deg"], o["peak_dec_deg"])
    for k in dens:
        dens[k] += sum(10 < sep(q, *here) < 25 for q in g[k])
    best, flag = {}, []
    for k in ("VLASS", "FIRST"):
        if g[k]:
            c = min(g[k], key=lambda q: sep(q, *here))
            o[f"{k}_peak_mJy"] = c[2]["Fpeak"]
            nref += o["in_published_size"] != 0
            for m in ("D22", "CatWISE"):
                h = [(sep(q, c[0], c[1]), q[2]) for q in g[m]]
                if h and min(h, key=lambda t: t[0])[0] < 1.5:
                    t = min(h, key=lambda t: t[0])
                    if m not in best or t[0] < best[m][0]:
                        best[m] = (t[0], t[1], k)
    for m, (r, q, k) in best.items():
        o[f"{m}_sep_arcsec"], o[f"{m}_from"] = round(r, 2), k
        if m == "D22":
            o["D22_zphot"], o["D22_e_zphot"] = q.get("zphot"), q.get("e_zphot")
        else:
            o["W1_mag"], o["W2_mag"] = q.get("W1mproPM"), q.get("W2mproPM")
    o["separate_host_at_peak"] = int(bool(best))
    if not g["VLASS"] and not g["FIRST"]:
        ndir += o["in_published_size"] != 0
        h = min(((sep(q, *here), q[2]) for q in g["D22"]), key=lambda t: t[0], default=None)
        if h and h[0] < 1.5:
            o["direct_D22_sep_arcsec"], o["direct_D22_zphot"], o["direct_D22_e_zphot"] = round(h[0], 2), h[1].get("zphot"), h[1].get("e_zphot")
cols = list(dict.fromkeys(k for o in P for k in o))
with open(a.out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols, lineterminator="\n")
    w.writeheader()
    w.writerows(P)
A = len(P) * np.pi * (25**2 - 10**2)
print(len(P), "peaks,", len({o["name"] for o in P}), "systems; peaks in published sizes:", sum(o["in_published_size"] == 1 for o in P), "; largest |LAS difference|:", max(abs(o["las5_diff_arcsec"]) for o in P))
print("VLASS/FIRST components at peaks not outside the published size:", nref, "; expected by chance within 1.5 arcsec:", {k: round(v / A * np.pi * 1.5**2 * nref, 2) for k, v in dens.items()})
dm = [o for o in P if "direct_D22_sep_arcsec" in o and o["in_published_size"] != 0]
print("peaks without a VLASS/FIRST component, not outside the published size:", ndir, "; D22 within 1.5 arcsec of the ASKAP peak:", len(dm),
      "; expected by chance:", round(dens["D22"] / A * np.pi * 1.5**2 * ndir, 2), [(o["name"], o["sep_host_arcsec"], o["direct_D22_sep_arcsec"], o["direct_D22_zphot"]) for o in dm])
for o in P:
    if o["separate_host_at_peak"] and o["in_published_size"] != 0:
        print({k: v for k, v in o.items() if v not in ("", None)})
for n in {o["name"]: 0 for o in P}:
    d = next(o["las5_diff_arcsec"] for o in P if o["name"] == n)
    if abs(d) > 5: print("check islands:", n, d)
