#!/usr/bin/env python3
"""Tabulate the numerical Tier A criteria and the beam-corrected sizes of the 38 systems.

A Tier A system needs all of: (1) a spectroscopic host redshift; (2) a 5-sigma size of at least 0.7 Mpc after
subtracting one beam major axis, for every mask definition tested; (3) a VLASS or FIRST component within 6 arcsec
of at least one ASKAP peak of the measured source (18 arcsec or more from the host); (4) no such component within
1.5 arcsec of a Duncan (2022) or CatWISE2020 object at a peak that sets the size; (5) no doubtful lobe in
lobe_neighbour_check.csv (a system with a doubtful lobe is in Tier C).
The criteria were made explicit after the systems had been graded, so they are used only to lower a tier.

usage: tier_criteria.py            (reads and writes in catalog/)
"""
import csv, re
from pathlib import Path
from astropy.cosmology import Planck18

C = Path(__file__).resolve().parents[1]
C = C / "catalog" if (C / "catalog").is_dir() else C
read = lambda n: list(csv.DictReader(open(C / n, encoding="utf-8-sig")))
# Peaks with a VLASS/FIRST component that lie outside the measured source, where lobe_host_check.py could not
# reproduce the published size and therefore left in_published_size blank (name, separation from host in arcsec).
OUTSIDE = {("J023435.8-380015", "149.3"), ("M1 J004059-0651", "107.3"), ("B4_2 J011012-0310", "191.2")}
# Peak that does not set the size: #12 keeps 1.38 Mpc without it.
NOT_SIZE = {("#12 J000312-0701", "40.0")}
beam = {}
for r in read("measurements_by_fits.csv"):
    if r["beam_major_arcsec"]:
        beam.setdefault(r["source_name"], float(r["beam_major_arcsec"]))
mask = {}
for r in read("mask_sensitivity.csv"):
    mask.setdefault(r["name"], []).append(float(r["las_arcsec"]))
pair = {r["name"]: float(r["pair_sep_arcsec"]) for r in read("trackc_selected_pairs_23.csv")}
peaks = read("lobe_host_check.csv")
seen = {(p["name"], p["sep_host_arcsec"]) for p in peaks}
assert OUTSIDE <= seen and NOT_SIZE <= seen
doubt = {r["name"] for r in read("lobe_neighbour_check.csv") if r["doubtful"] == "1"}
out = []
for table in ("table1_zspec_grgs.csv", "table2_zphot_candidates.csv"):
    for r in read(table):
        n, z = r["name"], float(re.match(r"[\d.]+", r["z"])[0])
        mpc = Planck18.kpc_proper_per_arcmin(z).value / 6e4
        d5 = float(re.match(r"[\d.]+", r["d_mpc"])[0])
        b = beam[n]
        low = min([d5] + [x * mpc for x in mask.get(n, [])]) - b * mpc
        t = [p for p in peaks if p["name"] == n and p["in_published_size"] != "0" and (n, p["sep_host_arcsec"]) not in OUTSIDE and (p["VLASS_peak_mJy"] or p["FIRST_peak_mJy"])]
        pa = [float(p["pa_deg"]) for p in t]
        both = any(abs((x - y + 180) % 360 - 180) > 90 for x in pa for y in pa)
        host = [p for p in t if p["separate_host_at_peak"] == "1" and (n, p["sep_host_arcsec"]) not in NOT_SIZE]
        crit = [r["z_type"] == "z_spec", low >= 0.7, bool(t), not host, n not in doubt]
        out.append(dict(name=n, evidence_tier=r["evidence_tier"], z_type=r["z_type"], beam_major_arcsec=b, d_5s_mpc=d5, d_5s_minus_beam_mpc=round(d5 - b * mpc, 3), min_size_all_masks_minus_beam_mpc=round(low, 3),
                        d_sep_mpc=round(pair[n] * mpc, 3) if n in pair and not n.startswith("B3_11") else "", n_peaks_with_vlass_or_first=len(t), lobes_with_vlass_or_first=2 if both else int(bool(t)),
                        c1_z_spec=int(crit[0]), c2_size=int(crit[1]), c3_lobe_component=int(crit[2]), c4_no_separate_host=int(crit[3]), c5_no_doubtful_lobe=int(crit[4]), meets_all=int(all(crit))))
with open(C / "tier_criteria.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0], lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for r in out:
    print(*[r[k] for k in r])
q = lambda k: sum(r[k] >= 1 for r in out)
ds = [r["d_sep_mpc"] for r in out if r["d_sep_mpc"] != ""]
print("5-sigma size >= 1 Mpc:", q("d_5s_mpc"), "; minus one beam:", q("d_5s_minus_beam_mpc"), "; below 0.7:", [r["name"] for r in out if r["d_5s_minus_beam_mpc"] < 0.7])
print("EMU lobe separations:", len(ds), "; >= 1 Mpc:", sum(d >= 1 for d in ds), "; min:", min(ds))
print("lobes with a VLASS/FIRST component (0, 1, 2):", [sum(r["lobes_with_vlass_or_first"] == k for r in out) for k in (0, 1, 2)], "; Tier A:", [sum(r["lobes_with_vlass_or_first"] == k for r in out if r["evidence_tier"] == "A") for k in (0, 1, 2)])
print("Tier A failing:", [r["name"] for r in out if r["evidence_tier"] == "A" and not r["meets_all"]])
print("Lower tier but meeting all:", [r["name"] for r in out if r["evidence_tier"] != "A" and r["meets_all"]])
