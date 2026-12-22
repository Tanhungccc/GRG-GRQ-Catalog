#!/usr/bin/env python3
"""Standalone verification script for an unpacked Zenodo catalog package.

Run from inside the unpacked zenodo_v1 directory (or pass --root <path>).
Only the Python standard library is required for manifest/CSV/JSON checks;
if astropy is installed, Planck18 LAS->D conversions are also verified.
"""
import argparse
import collections
import csv
import hashlib
import json
import math
import sys
from pathlib import Path


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def angular_sep_arcsec(ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float) -> float:
    r1, d1 = math.radians(ra1_deg), math.radians(dec1_deg)
    r2, d2 = math.radians(ra2_deg), math.radians(dec2_deg)
    a = math.sin((d2 - d1) / 2.0) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2.0) ** 2
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        default="",
        help="Path to unpacked zenodo_v1 directory (default: parent of scripts/)",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    failures = []

    def check(label, got, expected):
        ok = got == expected
        print(f"{'PASS' if ok else 'FAIL'} | {label}: got={str(got)[:100]}" + ("" if ok else f" expected={str(expected)[:100]}"))
        if not ok:
            failures.append(label)

    # 1. SHA256SUMS.txt
    manifest = root / "SHA256SUMS.txt"
    rows = [line.split(None, 1) for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    ok_cnt = sum((root / fn).is_file() and hashlib.sha256((root / fn).read_bytes()).hexdigest() == dg for dg, fn in rows)
    check("SHA256SUMS.txt checksums", ok_cnt, len(rows))

    # 2. Master JSON & CSV counts
    m1 = json.loads((root / "paper1_master_grg_catalog.json").read_text(encoding="utf-8"))
    t1 = read_csv(root / "table1_zspec_grgs.csv")
    t2 = read_csv(root / "table2_zphot_candidates.csv")
    active = t1 + t2
    check("active totals [T1, T2, total]", [m1["table1_n_zspec"], m1["table2_n_zphot"], m1["total_active_candidates"]], [25, 13, 38])
    check("CSV row counts [T1, T2]", [len(t1), len(t2)], [25, 13])
    check("tier counts", m1["tier_counts"], dict(collections.Counter(r["evidence_tier"] for r in active)))
    check("table1_by_batch", m1["table1_by_batch"], dict(collections.Counter(r["batch"] for r in t1)))

    # Systems excluded because a lobe has its own host
    ex = sorted(r["name"] for r in read_csv(root / "excluded_lobe_hosts.csv"))
    check("Excluded after lobe-host check", [n.split()[0] for n in ex], ["#1", "#29", "B5C_02", "M12"])
    check("Excluded systems (JSON)", sorted(r["name"] for r in m1["excluded_lobe_hosts"]), ex)
    check("Excluded systems not among candidates", [r["name"] for r in active if r["name"] in ex], [])
    check("Excluded systems in ledger", sorted(r["name"] for r in read_csv(root / "holds_rejects_ledger.csv") if r["status"] == "EXCLUDED_SEPARATE_LOBE_HOST"), ex)
    lh = read_csv(root / "lobe_host_check.csv")
    check("Lobe-host check covers candidates and excluded systems", sorted(set(r["name"] for r in lh)), sorted([r["name"] for r in active] + ex))
    check("Lobe-host check flags inside published sizes", sorted(set(r["name"].split()[0] for r in lh if r["separate_host_at_peak"] == "1" and r["in_published_size"] == "1")), ["#1", "#12", "#29", "B3_4", "B5C_01", "B5C_02", "M12"])

    tcr = read_csv(root / "tier_criteria.csv")
    check("Tier criteria cover the candidates", {r["name"]: r["evidence_tier"] for r in tcr}, {r["name"]: r["evidence_tier"] for r in active})
    check("Tier A systems failing a criterion", [r["name"] for r in tcr if r["evidence_tier"] == "A" and "0" in (r["c1_z_spec"], r["c2_size"], r["c3_lobe_component"], r["c4_no_separate_host"], r["c5_no_doubtful_lobe"])], [])
    check("Sizes >= 1 Mpc [5 sigma, minus beam]", [sum(float(r[k]) >= 1 for r in tcr) for k in ("d_5s_mpc", "d_5s_minus_beam_mpc")], [28, 24])
    check("3-sigma island counts", sum(r["isl"] == "3i" for r in active), 13)
    isl3 = {r["source_name"]: r["n_isl_3s"] for r in read_csv(root / "measurements_by_fits.csv") if r["role"] == "primary" and r["n_isl_3s"] and r["catalog_status"].startswith("active")}
    check("Island column equals 3-sigma count", [r["name"] for r in active if r["name"] in isl3 and r["isl"] != isl3[r["name"]] + "i"], [])

    lit = read_csv(root / "literature_redshift_check.csv")
    for zt, want in (("z_spec", (962, 13, 2, 415, 0)), ("z_phot", (968, 72, 36, 417, 1))):
        s = [r for r in lit if r["z_type"] == zt]
        low = [r for r in s if float(r["size_at_z_desi_mpc"]) < 0.695]
        off = sum(abs(float(r["z_desi"]) - float(r["z_published"])) / (1 + float(r["z_desi"])) > 0.15 for r in s)
        check(f"Published {zt} hosts against DESI (n, off, < 0.7 Mpc, >= 1 Mpc, of these < 0.7)",
              (len(s), off, len(low), sum(float(r["size_published_mpc"]) >= 1 for r in s), sum(float(r["size_published_mpc"]) >= 1 for r in low)), want)
    nb = read_csv(root / "lobe_neighbour_check.csv")
    tier = {r["name"]: r["evidence_tier"] for r in active}
    check("Lobe-neighbour check covers the candidates", {r["name"]: r["evidence_tier"] for r in nb}, tier)
    joined = {}
    for r in nb:
        if r["evidence_tier"] == "A":
            joined[r["name"].split()[0]] = joined.get(r["name"].split()[0], 0) + int(r["joined_to_core_3s"])
    check("Tier A lobes joined to the core at 3 sigma", joined, {"J234258.7-292203": 2, "#7": 2, "#12": 2, "M1": 2, "B3_14": 2, "J023435.8-380015": 1, "B4_1": 1, "#31": 0, "B7A_01": 0})
    check("Systems with a doubtful lobe, all in Tier C", sorted((r["name"], tier[r["name"]]) for r in nb if r["doubtful"] == "1"), [("B6C_01 J235053-0632", "C"), ("N12 J015029-0245", "C")])
    check("Lobes [all, joined to the core]", [len(nb), sum(r["joined_to_core_3s"] == "1" for r in nb)], [75, 42])
    cs = read_csv(root / "catsouth_redshifts.csv")
    check("CatSouth matches [z_spec, z_phot]", [sum(r["z_type"] == t and r["matched"] == "1" for r in cs) for t in ("z_spec", "z_phot")], [11, 8])
    check("CatSouth adopted redshifts equal the catalogue", {r["name"]: r["z_adopted"] for r in cs}, {r["name"]: r["z"] for r in active})
    check("CatSouth sizes > 0.99 Mpc (Table 2)", min(float(r["d5_catsouth_mpc"]) for r in cs if r["z_type"] == "z_phot" and r["matched"] == "1") > 0.99, True)
    ap = json.loads((root / "m_aligned_pairs_null.json").read_text(encoding="utf-8"))
    check("Aligned-pair run: all pairs as in the EMU search", ap["all_pairs"], [93, 60, 343, 804])
    check("Aligned-pair list matches the counts", len(ap["aligned_pairs"]), sum(ap["rings"]["10-30"]["aligned"]))

    # 3. CITATION.cff version parity
    cff = (root / "CITATION.cff").read_text(encoding="utf-8").splitlines()
    cff_ver = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in cff if ln.startswith("version:")), None)
    cff_spec = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in cff if ln.startswith("cff-version:")), None)
    check("CITATION.cff cff-version", cff_spec, "1.2.0")
    check("CITATION.cff version", cff_ver, m1["version"])

    # 4. Table 1 host_sep_arcsec check (pure stdlib Haversine)
    sep_ok = 0
    for r in t1:
        if r.get("host_sep_arcsec", "").strip():
            sep = angular_sep_arcsec(
                float(r["radio_ra_deg"]), float(r["radio_dec_deg"]),
                float(r["host_ra_deg"]), float(r["host_dec_deg"]),
            )
            if abs(sep - float(r["host_sep_arcsec"])) < 0.002:
                sep_ok += 1
    check("Table 1 unified host_sep_arcsec", sep_ok, 25)

    # 5. Table 2 Milliquas 0.1-step rounding check
    mq_no_err = [r for r in t2 if "±" not in r["z"]]
    check("Table 2 un-errored Milliquas count", len(mq_no_err), 10)
    bad_round = [r["name"] for r in mq_no_err if "." in r["z"] and len(r["z"].split(".")[1]) != 1]
    check("Table 2 Milliquas 1-decimal formatting", bad_round, [])

    # 6. DESI distinct TARGETIDs
    dj = json.loads((root / "desi_dr1_all_15_1d_summary.json").read_text(encoding="utf-8"))
    dr = read_csv(root / "desi_dr1_crossmatch.csv")
    check("DESI unique TARGETIDs", dj["n_unique_targets_verified"], len(set(r["targetid"] for r in dr)))

    # 7. measurements_by_fits.csv
    mbf = read_csv(root / "measurements_by_fits.csv")
    check("measurements_by_fits row count", len(mbf), 56)
    b311_rows = [r for r in mbf if r["source_name"].startswith("B3_11 ")]
    check("B3_11 active vs historical split", sorted(r["catalog_status"] for r in b311_rows), ["active_primary", "historical_superseded"])

    # 8. Track C null audit consistency
    tc = json.loads((root / "track_c_shifted_core_audit.json").read_text(encoding="utf-8"))
    check("Track C real counts", [tc["real_counts"][k] for k in ("60-120", "120-180", "180-300", "300-480")], [93, 60, 343, 804])
    check("Track C shifted-core total mean", round(tc["shifted_core_mc"]["total_null_mean"], 1), 1190.4)
    check("Track C azimuth-shuffle total mean", round(tc["azimuth_shuffle_mc"]["total_null_mean"], 2), 1715.59)
    check("Track C perp90 total", tc["perp90_total_pairs"], 1265)

    # NVGRC (Proctor 2016) prior candidates
    nv = read_csv(root / "nvgrc_crossmatch.csv")
    check("NVGRC rows", len(nv), 45)
    nv_hit = sorted(r["name"].split()[0] for r in nv if float(r["nvgrc_sep_arcsec"]) <= 120)
    check("NVGRC matches <=120 arcsec", nv_hit, ["B4_3", "B7A_13"])
    check("Zhelenkova & Khoruzhenko 2026 matches <=120 arcsec", [r["name"].split()[0] for r in nv if float(r["zk2026_host_sep_arcsec"]) <= 120], ["B4_3"])
    check("NVGRC flag in Table 2", sorted(r["name"].split()[0] for r in t2 if "PRIOR_CANDIDATE_NVGRC2016" in r["sensitivity_flags"]), ["B7A_13"])
    # TGSS giant radio source candidates (Lao et al. 2026)
    five = ["B4_5", "B4_6R", "B7A_09", "B7A_12", "J034021.6-311352"]
    lao = read_csv(root / "tgss_giant_crossmatch.csv")
    check("Lao 2026 rows", len(lao), 45)
    check("Lao 2026 matches <=120 arcsec", sorted(r["name"].split()[0] for r in lao if float(r["lao2026_sep_arcsec"]) <= 120), sorted(five + ["B4_3", "B4_7"]))
    check("Lao 2026 flag in Table 2", sorted(r["name"].split()[0] for r in t2 if "PRIOR_CANDIDATE_LAO2026" in r["sensitivity_flags"]), five)
    # Shifted-core null with a density-based footprint
    area = json.loads((root / "m_trackc_null_area_footprint.json").read_text(encoding="utf-8"))["rings"]
    check("Area-footprint 60-120 null means", [area[k]["bins"]["60-120"]["null_mean"] for k in ("5-10", "10-20", "20-30")], [13.19, 14.42, 13.35])
    check("Area-footprint 120-180 ratios", [area[k]["bins"]["120-180"]["ratio"] for k in ("5-10", "10-20", "20-30")], [1.394, 1.348, 1.355])
    known = sorted(r["name"].split()[0] for r in read_csv(root / "known_redetected.csv"))
    check("Known systems (CSV)", known, ["B4_3", "B4_7"])
    check("Known systems (JSON)", sorted(r["name"].split()[0] for r in m1["known_redetected"]), known)
    names = [r["name"] for r in active]
    check("Known systems not among candidates", [n for n in names if n.split()[0] in known], [])
    for fn in ("tiers_h1_h4_matrix.csv", "p_dproj_sensitivity.csv"):
        check(f"{fn} names", sorted(r["name"] for r in read_csv(root / fn)), sorted(names))

    # Supplementary sample (separate from the 38 candidates)
    sup = root / "supplementary_sample"
    if not sup.is_dir():
        sup = root / "scripts" / "wide_search"
    if sup.is_dir():
        ss = json.loads((sup / "desi_sample.json").read_text(encoding="utf-8"))
        check("Supplementary sample names", [r["name"] for r in ss], ["J083809+010034", "J091404-090323", "J100952-051513", "J102651+041343", "J135324-072045", "J141435-063209", "J142932+061844"])
        check("Supplementary D_sep range (Mpc)", [round(f(r["D_sep"] for r in ss), 2) for f in (min, max)], [0.71, 0.93])
        check("Supplementary CSV rows", len(read_csv(sup / "desi_sample.csv")), 7)
        nu = json.loads((sup / "null_union.json").read_text(encoding="utf-8"))
        check("Supplementary pairs found (main, relaxed, either)", [nu[k]["real"] for k in ("primary", "relaxed", "union")], [19, 27, 32])
    else:
        print("SKIP | supplementary sample (folder not found)")

    # 9. Optional astropy Planck18 LAS->D check
    try:
        from astropy.cosmology import Planck18
        p18_max_diff = 0.0
        p18_checked = 0
        for r in active:
            l5, l3, zd = r.get("las_5s_arcsec", "").strip(), r.get("las_3s_arcsec", "").strip(), r.get("z_used_for_D", "").strip()
            if l5 and l3 and zd:
                scale = Planck18.kpc_proper_per_arcmin(float(zd)).value / 60000.0
                d5_calc = float(l5) * scale
                d3_calc = float(l3) * scale
                p18_max_diff = max(p18_max_diff, abs(d5_calc - float(r["d_5s_mpc"])), abs(d3_calc - float(r["d_3s_mpc"])))
                p18_checked += 1
        check("Planck18 LAS->D rows checked", p18_checked, 33)
        check("Planck18 max |diff| <= 0.001 Mpc", p18_max_diff <= 0.001, True)
    except ImportError:
        print("SKIP | Planck18 LAS->D check (astropy not installed)")

    # 10. Optional numpy check on track_c_realizations.npz
    try:
        import numpy as np
        with np.load(root / "track_c_realizations.npz") as npz:
            check("track_c_realizations keys non-empty", len(npz.files) > 0, True)
    except ImportError:
        print("SKIP | track_c_realizations.npz load check (numpy not installed)")

    print(f"Summary: {len(failures)} failure(s)")
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
