#!/usr/bin/env python3
"""Compare the adopted redshifts with the CatSouth photometric redshifts (Fu et al. 2025, VizieR J/ApJS/279/54/table3).

Every host of Tables 1 and 2 is matched within 2 arcsec. For the Table 2 hosts the projected size is recomputed at the
CatSouth redshift by scaling the published 5-sigma size (Planck 2018). Redshifts are written as published and sizes
unrounded to 5 digits; rounding happens once, where a number is printed. The Table 1 hosts show how well CatSouth does
for objects with a spectroscopic redshift; some of these may have been in its training set.

usage: catsouth_redshifts.py            (reads and writes in catalog/; needs internet access)
"""
import csv, re, statistics, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from astropy.cosmology import Planck18

C = Path(__file__).resolve().parents[1]
C = C / "catalog" if (C / "catalog").is_dir() else C
COLS = ["_r", "GaiaDR3", "pQSO", "zph", "zphXGB", "zphTabN", "zphFTT", "zGaia"]


def ask(r):
    ra, de = r["host_ra_deg"] or r["radio_ra_deg"], float(r["host_dec_deg"] or r["radio_dec_deg"])
    c = ["curl", "-s", "--max-time", "30", "-G", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"]
    for q in ("-source=J/ApJS/279/54/table3", f"-c={ra} {de:+}", "-c.rs=2", "-out.max=5", "-out=" + ",".join(COLS)):
        c += ["--data-urlencode", q]
    for _ in range(3):
        s = subprocess.run(c, capture_output=True).stdout.decode("latin1")
        if "#INFO" in s and "rror" not in "".join(l for l in s.splitlines() if "QUERY_STATUS" in l):
            L = [l.split("\t") for l in s.splitlines() if l and l[0] != "#"][3:]
            assert len(L) < 2, "more than one match: " + r["name"]
            return dict(zip(COLS, map(str.strip, L[0]))) if L else None
    raise RuntimeError("no answer: " + r["name"])


T = [r for f in ("table1_zspec_grgs.csv", "table2_zphot_candidates.csv") for r in csv.DictReader(open(C / f, encoding="utf-8-sig"))]
with ThreadPoolExecutor(4) as ex:
    M = list(ex.map(ask, T))
out = []
for r, m in zip(T, M):
    z = float(re.match(r"[\d.]+", r["z"])[0])
    d5 = float(re.match(r"[\d.]+", r["d_mpc"])[0])
    o = dict(name=r["name"], z_type=r["z_type"], z_adopted=r["z"], matched=int(bool(m)))
    if m:
        zc, k = float(m["zph"]), lambda q: Planck18.kpc_proper_per_arcmin(q).value
        if r["d_5s_mpc"] and float(r["z_used_for_D"]) != z:  # B4_5: the catalogue size is given at another redshift
            d5 = float(r["las_5s_arcsec"]) * k(z) / 6e4
        o.update(gaia_dr3=m["GaiaDR3"], sep_arcsec=float(m["_r"]), p_qso=float(m["pQSO"]), z_catsouth=m["zph"], z_catsouth_min=min(float(m[c]) for c in COLS[4:7]), z_catsouth_max=max(float(m[c]) for c in COLS[4:7]),
                 z_gaia=m["zGaia"], dz_norm=round((zc - z) / (1 + z), 5), d5_adopted_mpc=round(d5, 5), d5_catsouth_mpc=round(d5 * k(zc) / k(z), 5))
    out.append(o)
keys = list(max(out, key=len))
with open(C / "catsouth_redshifts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, keys, lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for t in ("z_spec", "z_phot"):
    q = [o for o in out if o["z_type"] == t]
    m = [o for o in q if o["matched"]]
    print(t, len(m), "of", len(q), "; max |dz|/(1+z):", max(abs(o["dz_norm"]) for o in m), "; median:", statistics.median(abs(o["dz_norm"]) for o in m), "; D5 at CatSouth z:", min(o["d5_catsouth_mpc"] for o in m), "-", max(o["d5_catsouth_mpc"] for o in m))
    for o in m:
        print("  ", *[o[k] for k in ("name", "z_adopted", "z_catsouth", "z_catsouth_min", "z_catsouth_max", "z_gaia", "dz_norm", "d5_adopted_mpc", "d5_catsouth_mpc")])
