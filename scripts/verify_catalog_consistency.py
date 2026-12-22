#!/usr/bin/env python3
"""Verify internal consistency, checksums, Planck18 conversions, and Table/TeX/JSON alignment."""
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

from astropy.coordinates import SkyCoord
from astropy.cosmology import Planck18


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    cat = root / "catalog"
    tex_dir = root / "paper" / "pasa_paper1"
    failures = []

    def check(label, got, expected):
        ok = got == expected
        print(f"{'PASS' if ok else 'FAIL'} | {label}: got={str(got)[:100]}" + ("" if ok else f" expected={str(expected)[:100]}"))
        if not ok:
            failures.append(label)

    # 1. SHA-256 manifests
    for base, name in [(root, "SHA256SUMS_REPO.txt"), (cat, "SHA256SUMS.txt")]:
        rows = [line.split(None, 1) for line in (base / name).read_text(encoding="utf-8").splitlines() if line.strip()]
        ok_cnt = sum(hashlib.sha256((base / fn).read_bytes()).hexdigest() == dg for dg, fn in rows)
        check(f"{name} checksums", ok_cnt, len(rows))

    # 2. Master JSON identity & counts
    m1 = json.loads((cat / "paper1_master_grg_catalog.json").read_text(encoding="utf-8"))
    m2 = json.loads((root / "results" / "phase5" / "paper1_master_grg_catalog.json").read_text(encoding="utf-8"))
    check("two master JSONs identical", m1 == m2, True)

    t1 = read_csv(cat / "table1_zspec_grgs.csv")
    t2 = read_csv(cat / "table2_zphot_candidates.csv")
    active = t1 + t2
    check("active totals", [m1["table1_n_zspec"], m1["table2_n_zphot"], m1["total_active_candidates"]], [25, 13, 38])
    check("tier counts", m1["tier_counts"], dict(collections.Counter(r["evidence_tier"] for r in active)))
    check("table1_by_batch", m1["table1_by_batch"], dict(collections.Counter(r["batch"] for r in t1)))

    # Systems excluded because a lobe has its own host
    ex = sorted(r["name"] for r in read_csv(cat / "excluded_lobe_hosts.csv"))
    check("Excluded after lobe-host check", [n.split()[0] for n in ex], ["#1", "#29", "B5C_02", "M12"])
    check("Excluded systems (JSON)", sorted(r["name"] for r in m1["excluded_lobe_hosts"]), ex)
    check("Excluded systems not among candidates", [r["name"] for r in active if r["name"] in ex], [])
    check("Excluded systems in ledger", sorted(r["name"] for r in read_csv(cat / "holds_rejects_ledger.csv") if r["status"] == "EXCLUDED_SEPARATE_LOBE_HOST"), ex)
    lh = read_csv(cat / "lobe_host_check.csv")
    check("Lobe-host check covers candidates and excluded systems", sorted(set(r["name"] for r in lh)), sorted([r["name"] for r in active] + ex))
    check("Lobe-host check flags inside published sizes", sorted(set(r["name"].split()[0] for r in lh if r["separate_host_at_peak"] == "1" and r["in_published_size"] == "1")), ["#1", "#12", "#29", "B3_4", "B5C_01", "B5C_02", "M12"])

    tcr = read_csv(cat / "tier_criteria.csv")
    check("Tier criteria cover the candidates", {r["name"]: r["evidence_tier"] for r in tcr}, {r["name"]: r["evidence_tier"] for r in active})
    check("Tier A systems failing a criterion", [r["name"] for r in tcr if r["evidence_tier"] == "A" and "0" in (r["c1_z_spec"], r["c2_size"], r["c3_lobe_component"], r["c4_no_separate_host"], r["c5_no_doubtful_lobe"])], [])
    check("Sizes >= 1 Mpc [5 sigma, minus beam]", [sum(float(r[k]) >= 1 for r in tcr) for k in ("d_5s_mpc", "d_5s_minus_beam_mpc")], [28, 24])
    check("3-sigma island counts", sum(r["isl"] == "3i" for r in active), 13)
    isl3 = {r["source_name"]: r["n_isl_3s"] for r in read_csv(cat / "measurements_by_fits.csv") if r["role"] == "primary" and r["n_isl_3s"] and r["catalog_status"].startswith("active")}
    check("Island column equals 3-sigma count", [r["name"] for r in active if r["name"] in isl3 and r["isl"] != isl3[r["name"]] + "i"], [])

    lit = read_csv(cat / "literature_redshift_check.csv")
    for zt, want in (("z_spec", (962, 13, 2, 415, 0)), ("z_phot", (968, 72, 36, 417, 1))):
        s = [r for r in lit if r["z_type"] == zt]
        low = [r for r in s if float(r["size_at_z_desi_mpc"]) < 0.695]
        off = sum(abs(float(r["z_desi"]) - float(r["z_published"])) / (1 + float(r["z_desi"])) > 0.15 for r in s)
        check(f"Published {zt} hosts against DESI (n, off, < 0.7 Mpc, >= 1 Mpc, of these < 0.7)",
              (len(s), off, len(low), sum(float(r["size_published_mpc"]) >= 1 for r in s), sum(float(r["size_published_mpc"]) >= 1 for r in low)), want)
    nb = read_csv(cat / "lobe_neighbour_check.csv")
    tier = {r["name"]: r["evidence_tier"] for r in active}
    check("Lobe-neighbour check covers the candidates", {r["name"]: r["evidence_tier"] for r in nb}, tier)
    joined = {}
    for r in nb:
        if r["evidence_tier"] == "A":
            joined[r["name"].split()[0]] = joined.get(r["name"].split()[0], 0) + int(r["joined_to_core_3s"])
    check("Tier A lobes joined to the core at 3 sigma", joined, {"J234258.7-292203": 2, "#7": 2, "#12": 2, "M1": 2, "B3_14": 2, "J023435.8-380015": 1, "B4_1": 1, "#31": 0, "B7A_01": 0})
    check("Systems with a doubtful lobe, all in Tier C", sorted((r["name"], tier[r["name"]]) for r in nb if r["doubtful"] == "1"), [("B6C_01 J235053-0632", "C"), ("N12 J015029-0245", "C")])
    check("Lobes [all, joined to the core]", [len(nb), sum(r["joined_to_core_3s"] == "1" for r in nb)], [75, 42])
    cs = read_csv(cat / "catsouth_redshifts.csv")
    check("CatSouth matches [z_spec, z_phot]", [sum(r["z_type"] == t and r["matched"] == "1" for r in cs) for t in ("z_spec", "z_phot")], [11, 8])
    check("CatSouth adopted redshifts equal the catalogue", {r["name"]: r["z_adopted"] for r in cs}, {r["name"]: r["z"] for r in active})
    check("CatSouth sizes > 0.99 Mpc (Table 2)", min(float(r["d5_catsouth_mpc"]) for r in cs if r["z_type"] == "z_phot" and r["matched"] == "1") > 0.99, True)
    ap = json.loads((cat / "m_aligned_pairs_null.json").read_text(encoding="utf-8"))
    check("Aligned-pair run: all pairs as in the EMU search", ap["all_pairs"], [93, 60, 343, 804])
    check("Aligned-pair list matches the counts", len(ap["aligned_pairs"]), sum(ap["rings"]["10-30"]["aligned"]))

    # 3. CFF version parity
    for cff_path in [root / "CITATION.cff", cat / "CITATION.cff"]:
        lines = cff_path.read_text(encoding="utf-8").splitlines()
        cff_ver = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in lines if ln.startswith("version:")), None)
        cff_spec = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in lines if ln.startswith("cff-version:")), None)
        check(f"{cff_path.relative_to(root)} cff-version", cff_spec, "1.2.0")
        check(f"{cff_path.relative_to(root)} version", cff_ver, m1["version"])

    # 4. CSV vs TeX alignment (38 rows; Table 1 has 9 cols, Table 2 has 10 cols with z_min)
    tex_tables = (tex_dir / "tables_generated.tex").read_text(encoding="utf-8")
    tex_plain = tex_tables.replace(r"\_", "_").replace(r"\#", "#").replace(r"$\pm$", "±").replace(r"$\sigma$", "σ").replace(r"$^{\dagger}$", "").replace(r"$^{\ddagger}$", "")
    # Table cells may add the redshift source after the size range
    size = lambda s: s.split(" ")[0]
    matched = 0
    for r in active:
        row_line = next((ln for ln in tex_plain.splitlines() if f"& {r['name']} &" in ln), "")
        cols = [c.strip() for c in row_line.split("&")]
        if len(cols) == 9 and [cols[3], size(cols[5]), cols[7]] == [r["z"], size(r["d_mpc"]), r["evidence_tier"]]:
            matched += 1
        elif len(cols) == 10 and [cols[3], size(cols[6]), cols[8]] == [r["z"], size(r["d_mpc"]), r["evidence_tier"]]:
            matched += 1
    check("CSV vs TeX (name, z, d_mpc, tier)", matched, 38)

    # 5. Table 1 host_sep_arcsec unified 25/25 check
    sep_ok = 0
    for r in t1:
        if r.get("host_sep_arcsec", "").strip():
            c_rad = SkyCoord(float(r["radio_ra_deg"]), float(r["radio_dec_deg"]), unit="deg")
            c_hst = SkyCoord(float(r["host_ra_deg"]), float(r["host_dec_deg"]), unit="deg")
            if abs(c_rad.separation(c_hst).arcsec - float(r["host_sep_arcsec"])) < 0.002:
                sep_ok += 1
    check("Table 1 unified host_sep_arcsec", sep_ok, 25)

    # 6. DESI distinct TARGETIDs = 16
    dj = json.loads((cat / "desi_dr1_all_15_1d_summary.json").read_text(encoding="utf-8"))
    dr = read_csv(cat / "desi_dr1_crossmatch.csv")
    check("DESI unique TARGETIDs summary", dj["n_unique_targets_verified"], len(set(r["targetid"] for r in dr)))

    # 7. measurements_by_fits.csv 56-row provenance & status check
    mbf = read_csv(cat / "measurements_by_fits.csv")
    check("measurements_by_fits row count", len(mbf), 56)
    b311_rows = [r for r in mbf if r["source_name"].startswith("B3_11 ")]
    check("B3_11 split active vs historical", sorted(r["catalog_status"] for r in b311_rows), ["active_primary", "historical_superseded"])

    # 8. Planck18 reproduction on all 33 rows with LAS_5s / LAS_3s
    p18_max_diff = 0.0
    p18_checked = 0
    for r in active:
        l5 = r.get("las_5s_arcsec", "").strip()
        l3 = r.get("las_3s_arcsec", "").strip()
        zd = r.get("z_used_for_D", "").strip()
        if l5 and l3 and zd:
            scale = Planck18.kpc_proper_per_arcmin(float(zd)).value / 60000.0
            d5_calc = float(l5) * scale
            d3_calc = float(l3) * scale
            d5_rep = float(r["d_5s_mpc"])
            d3_rep = float(r["d_3s_mpc"])
            p18_max_diff = max(p18_max_diff, abs(d5_calc - d5_rep), abs(d3_calc - d3_rep))
            p18_checked += 1
    check("Planck18 LAS->D rows checked", p18_checked, 33)
    check("Planck18 max |diff| <= 0.001 Mpc", p18_max_diff <= 0.001, True)

    # 9. Editorial / stale phrase scan in manuscript
    article = (tex_dir / "main.tex").read_text(encoding="utf-8") + "\n" + tex_tables
    banned = [
        "orthogonal evidence tier",
        "textbook",
        "optically blank",
        "unresolved vlass sources",
        "0/29 conflicts",
        "42 candidate",
        "/42 ",
        "/29 ",
        "the true host/agn",
        "draft v",
        "43 candidate",
        "/43",
        "track~c",
        "phase4",
        "phase5",
        "hold\\_int",
        "recheck\\_",
        "bridge cliff",
    ]
    for phrase in banned:
        check(f"banned phrase {phrase!r}", article.lower().count(phrase), 0)

    print(f"Summary: {len(failures)} failure(s)")
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
