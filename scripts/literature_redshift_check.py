#!/usr/bin/env python3
"""Compare the host redshifts of published giant radio sources with DESI DR1.

Catalogues (VizieR): Dabhade+2020 LoTSS and SAGAN, Oei+2023, Simonte+2024 (sizes >= 0.7 Mpc), Mostert+2024 (only the
sources first listed there). For each host the nearest DESI DR1 primary galaxy or quasar spectrum within 1.5 arcsec
(ZWARN=0, delta chi2 >= 25) is used, and the size is recomputed from the published angular size at the DESI redshift.
A source listed in several catalogues (within 5 arcsec) is counted once. Mostert+2024 give no redshift type; a quoted
redshift error of 0 < e_z < 0.002 is taken to mean a spectroscopic redshift.

Output: literature_redshift_check.csv (one row per compared source) and a summary on screen.
Usage: python literature_redshift_check.py --cache DIR [--catalog-dir DIR]
The VizieR tables and DESI query results are kept in --cache and reused.
"""
import argparse
import concurrent.futures as cf
import csv
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from astropy.cosmology import Planck18

ap = argparse.ArgumentParser()
ap.add_argument("--cache", type=Path, required=True)
ap.add_argument("--catalog-dir", type=Path, default=Path(__file__).resolve().parents[1] / "catalog")
A = ap.parse_args()
A.cache.mkdir(parents=True, exist_ok=True)
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={}&-out.all&-out.max=unlimited"
TAP = "https://datalab.noirlab.edu/tap/sync"


def table(name):
    f = A.cache / (name.replace("/", "_") + ".tsv")
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(VIZ.format(name), timeout=300).read())
    lines = [x.split("\t") for x in f.read_text(encoding="utf8", errors="replace").splitlines() if x.strip() and x[0] != "#"]
    return [dict(zip([c.strip() for c in lines[0]], [c.strip() for c in x])) for x in lines[3:]]


def num(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


def pos(r):
    a, d = r["RAJ2000"], r["DEJ2000"]
    if " " not in a:
        return float(a), float(d)
    h, k = [float(x) for x in a.split()], [abs(float(x)) for x in d.split()]
    return 15 * (h[0] + h[1] / 60 + h[2] / 3600), (-1 if d[0] == "-" else 1) * (k[0] + k[1] / 60 + k[2] / 3600)


SRC = []  # catalogue, ra, dec, z, spectroscopic, angular size (arcsec), size (Mpc)
for r in table("J/A+A/635/A5/tablea1"):
    SRC.append(("Dabhade2020_LoTSS", *pos(r), num(r["z"]), r["n_z"].startswith("spz"), num(r["Size"]), num(r["SizeP"])))
for r in table("J/A+A/642/A153/tablea1"):
    SRC.append(("Dabhade2020_SAGAN", *pos(r), num(r["z"]), r["f_z"] == "spz", num(r["asize"]) * 60, num(r["size"])))
for r in table("J/A+A/672/A163/tablef1"):
    SRC.append(("Oei2023", *pos(r), num(r["z"]), r["zsp?"] == "1", num(r["LengthAng"]) * 60, num(r["LengthMpc"])))
for r in table("J/A+A/686/A21/tablea1"):
    if num(r["LLS"]) >= 0.7:
        SRC.append(("Simonte2024", *pos(r), num(r["z"]), r["ztype"] == "s", num(r["LAS"]) * 60, num(r["LLS"])))
for r in table("J/A+A/691/A185/catalog"):
    if r["FistDisc"].startswith(("RGZ", "ML")):
        SRC.append(("Mostert2024", *pos(r), num(r["z"]), 0 < num(r["e_z"]) < 0.002, num(r["LengthAng"]) * 60, num(r["LengthMpc"])))


def query(i):
    f = A.cache / f"desi_{i:05d}.csv"
    if f.exists():
        return
    box = " OR ".join(f"(mean_fiber_ra BETWEEN {a - 5e-4 / np.cos(np.radians(d)):.6f} AND {a + 5e-4 / np.cos(np.radians(d)):.6f} "
                      f"AND mean_fiber_dec BETWEEN {d - 5e-4:.6f} AND {d + 5e-4:.6f})" for _, a, d, *_ in SRC[i:i + 60])
    q = ("SELECT targetid,mean_fiber_ra,mean_fiber_dec,z,zwarn,spectype,deltachi2 FROM desi_dr1.zpix "
         f"WHERE zcat_primary='t' AND ({box})")
    for k in range(6):
        try:
            t = urllib.request.urlopen(TAP, urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode(), timeout=120).read().decode()
            if t.startswith("targetid"):
                f.write_text(t)
                return
        except OSError:
            pass
        time.sleep(5 * (k + 1))
    raise SystemExit(f"DESI query {i} failed; run again to resume")


with cf.ThreadPoolExecutor(4) as ex:
    list(ex.map(query, range(0, len(SRC), 60)))
D = {}
for f in A.cache.glob("desi_*.csv"):
    for r in csv.DictReader(open(f)):
        if r["zwarn"] == "0" and float(r["deltachi2"]) >= 25 and r["spectype"] != "STAR":
            D[r["targetid"]] = (float(r["mean_fiber_ra"]), float(r["mean_fiber_dec"]), float(r["z"]))
ID, X = list(D), np.array(list(D.values()))


def sep(P, a, d):
    return np.hypot(((P[:, 0] - a + 180) % 360 - 180) * np.cos(np.radians(d)), P[:, 1] - d) * 3600


out = []
for cat, a, d, z, sp, las, size in SRC:
    s = sep(X, a, d)
    j = int(s.argmin())
    if s[j] >= 1.5 or (out and sep(np.array([(o["ra_deg"], o["dec_deg"]) for o in out]), a, d).min() < 5):
        continue
    zd = X[j, 2]
    out.append(dict(catalogue=cat, ra_deg=round(a, 6), dec_deg=round(d, 6), z_type="z_spec" if sp else "z_phot", z_published=z,
                    las_arcsec=round(las, 2), size_published_mpc=size, desi_targetid=ID[j], desi_sep_arcsec=round(float(s[j]), 3), z_desi=round(zd, 6),
                    dz_norm=round(abs(z - zd) / (1 + zd), 6), size_at_z_desi_mpc=round(float(Planck18.kpc_proper_per_arcmin(zd).value) * las / 6e4, 5)))
with open(A.catalog_dir / "literature_redshift_check.csv", "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
print("sources", len(SRC), "compared", len(out))
for t in ("z_spec", "z_phot"):
    L = [o for o in out if o["z_type"] == t]
    # published sizes are rounded to 0.01 Mpc, so a size below 0.695 counts as below 0.7
    print(t, len(L), "| dz/(1+z) > 0.15:", sum(o["dz_norm"] > 0.15 for o in L), "| > 0.05:", sum(o["dz_norm"] > 0.05 for o in L),
          "| below 0.7 Mpc:", sum(o["size_at_z_desi_mpc"] < 0.695 for o in L),
          "| of these published at >= 1 Mpc:", sum(o["size_at_z_desi_mpc"] < 0.695 and o["size_published_mpc"] >= 1 for o in L), "of", sum(o["size_published_mpc"] >= 1 for o in L),
          "| published below 0.8 Mpc:", sum(o["size_at_z_desi_mpc"] < 0.695 and o["size_published_mpc"] < 0.8 for o in L), "of", sum(o["size_published_mpc"] < 0.8 for o in L))
