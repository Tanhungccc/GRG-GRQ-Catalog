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
    check("active totals", [m1["table1_n_zspec"], m1["table2_n_zphot"], m1["total_active_candidates"]], [29, 13, 42])
    check("tier counts", m1["tier_counts"], dict(collections.Counter(r["evidence_tier"] for r in active)))
    check("table1_by_batch", m1["table1_by_batch"], dict(collections.Counter(r["batch"] for r in t1)))

    # 3. CFF version parity
    for cff_path in [root / "CITATION.cff", cat / "CITATION.cff"]:
        lines = cff_path.read_text(encoding="utf-8").splitlines()
        cff_ver = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in lines if ln.startswith("version:")), None)
        cff_spec = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in lines if ln.startswith("cff-version:")), None)
        check(f"{cff_path.relative_to(root)} cff-version", cff_spec, "1.2.0")
        check(f"{cff_path.relative_to(root)} version", cff_ver, m1["version"])

    # 4. CSV vs TeX alignment (42 rows; Table 1 has 9 cols, Table 2 has 10 cols with z_min)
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
    check("CSV vs TeX (name, z, d_mpc, tier)", matched, 42)

    # 5. Table 1 host_sep_arcsec unified 29/29 check
    sep_ok = 0
    for r in t1:
        if r.get("host_sep_arcsec", "").strip():
            c_rad = SkyCoord(float(r["radio_ra_deg"]), float(r["radio_dec_deg"]), unit="deg")
            c_hst = SkyCoord(float(r["host_ra_deg"]), float(r["host_dec_deg"]), unit="deg")
            if abs(c_rad.separation(c_hst).arcsec - float(r["host_sep_arcsec"])) < 0.002:
                sep_ok += 1
    check("Table 1 unified host_sep_arcsec", sep_ok, 29)

    # 6. DESI distinct TARGETIDs = 16
    dj = json.loads((cat / "desi_dr1_all_15_1d_summary.json").read_text(encoding="utf-8"))
    dr = read_csv(cat / "desi_dr1_crossmatch.csv")
    check("DESI unique TARGETIDs summary", dj["n_unique_targets_verified"], len(set(r["targetid"] for r in dr)))

    # 7. measurements_by_fits.csv 56-row provenance & status check
    mbf = read_csv(cat / "measurements_by_fits.csv")
    check("measurements_by_fits row count", len(mbf), 56)
    b311_rows = [r for r in mbf if r["source_name"].startswith("B3_11 ")]
    check("B3_11 split active vs historical", sorted(r["catalog_status"] for r in b311_rows), ["active_primary", "historical_superseded"])

    # 8. Planck18 reproduction on all 37 rows with LAS_5s / LAS_3s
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
    check("Planck18 LAS->D rows checked", p18_checked, 37)
    check("Planck18 max |diff| <= 0.001 Mpc", p18_max_diff <= 0.001, True)

    # 9. Editorial / stale phrase scan in manuscript
    article = (tex_dir / "main.tex").read_text(encoding="utf-8") + "\n" + tex_tables
    banned = [
        "orthogonal evidence tier",
        "textbook",
        "optically blank",
        "unresolved vlass sources",
        "0/29 conflicts",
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
