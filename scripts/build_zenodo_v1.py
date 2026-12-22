#!/usr/bin/env python3
"""Build a clean, reproducible Zenodo v1.6.1-rev3 deposit package for Paper #1 GRG catalog."""
import csv
import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone

ROOT = r"d:\Radio Telescope\grg discovery"
SRC_CAT = os.path.join(ROOT, "results", "phase5", "paper1_master_grg_catalog.json")
SRC_ARX_B7 = os.path.join(ROOT, "results", "phase5", "casda_p5_b7_arxiv.json")
SRC_ARX_15 = os.path.join(ROOT, "results", "phase5", "casda_p5_arxiv15_retry.json")
SRC_SIMBAD = os.path.join(ROOT, "results", "phase5", "casda_p5_simbad_tap_44.json")
SRC_NED = os.path.join(ROOT, "results", "phase5", "casda_p5_ned_tap_44.json")
SRC_SIM_OFF = os.path.join(ROOT, "results", "phase5", "simbad_offline")
SRC_B41 = os.path.join(ROOT, "results", "phase5", "b4_1_redshift_audit.json")
SRC_AUDIT = os.path.join(ROOT, "results", "phase5", "table1_interloper_audit.json")
SRC_TRACKC = os.path.join(ROOT, "results", "phase5", "track_c_null_fixed.json")
SRC_EDGE4 = os.path.join(ROOT, "results", "phase5", "edge4_wide_remeasure.json")
OUT_DIR = os.path.join(ROOT, "paper", "zenodo_v1")
OUT_ZIP = os.path.join(ROOT, "paper", "zenodo_v1_catalog_package.zip")

os.makedirs(OUT_DIR, exist_ok=True)

# Remove obsolete v8-named JSON copy if present to prevent version confusion
stale_v8 = os.path.join(OUT_DIR, "paper1_master_grg_catalog_v8.json")
if os.path.exists(stale_v8):
    os.remove(stale_v8)

with open(SRC_CAT, encoding="utf-8") as f:
    cat = json.load(f)

with open(SRC_ARX_B7, encoding="utf-8") as f:
    arx_b7 = json.load(f)

b7_arx_map = {}
for row in arx_b7:
    hits = row.get("hits", [])
    if any("429" in str(h) for h in hits):
        b7_arx_map[row["id"]] = "HTTP_429"
    else:
        b7_arx_map[row["id"]] = f"OK({len(hits)})"

t1 = cat["table1_zspec_grgs"]
t2 = cat["table2_zphot_candidates"]
known = cat["known_redetected"]
holds = cat["holds_rejects"]
nov = cat.get("novelty_audit_summary", {})
arx_counts = nov.get("arxiv_api_json_logs", {"OK_LOGGED": 0, "HTTP_200_QUERY_MISMATCH": 0, "HTTP_429_UNRETRIED": 0, "NO_ARXIV_JSON_LOG": 0})


def write_csv(path, rows, preferred_cols):
    all_keys = set()
    for r in rows:
        all_keys.update(r.keys())
    cols = [c for c in preferred_cols if c in all_keys] + sorted(all_keys - set(preferred_cols))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    return len(rows), cols


t2_out = []
for r in t2:
    rc = dict(r)
    bid = rc["name"].split()[0]
    if bid in b7_arx_map:
        rc["arxiv_api_latest"] = b7_arx_map[bid]
    t2_out.append(rc)

t1_out = []
for r in t1:
    rc = dict(r)
    if rc["name"].startswith("B4_1 "):
        rc["z"] = f"{rc['z']:.3f}"
    t1_out.append(rc)

n1, _ = write_csv(
    os.path.join(OUT_DIR, "table1_zspec_grgs.csv"),
    t1_out,
    ["name", "batch", "z", "z_type", "z_src", "d_mpc", "isl", "survey", "rms_uJy", "rms_method", "core_sig_10arcsec", "core_sig_6arcsec", "core_sig_7x7box", "min_sig", "qc_sha256_16", "unwise_gate", "arxiv_json_status", "arxiv_query_audit", "ref", "file", "note"],
)
n2, _ = write_csv(
    os.path.join(OUT_DIR, "table2_zphot_candidates.csv"),
    t2_out,
    ["name", "batch", "z", "z_type", "z_src", "z_err_note", "d_mpc", "isl", "survey", "unwise_gate", "arxiv_json_status", "ref", "arxiv_api_latest", "file", "note"],
)
nk, _ = write_csv(
    os.path.join(OUT_DIR, "known_redetected.csv"),
    known,
    ["name", "batch", "status", "z", "z_src", "d_mpc", "isl", "survey", "prior_ref", "ref", "file", "retry_file", "retry_note", "note"],
)
nh, _ = write_csv(
    os.path.join(OUT_DIR, "holds_rejects_ledger.csv"),
    holds,
    ["name", "batch", "status", "z", "d_mpc", "note"],
)

# Copy canonical structured JSON metadata (clean unversioned filename matching source)
shutil.copy2(SRC_CAT, os.path.join(OUT_DIR, "paper1_master_grg_catalog.json"))
shutil.copy2(SRC_ARX_B7, os.path.join(OUT_DIR, "casda_p5_b7_arxiv.json"))
shutil.copy2(SRC_ARX_15, os.path.join(OUT_DIR, "casda_p5_arxiv15_retry.json"))
shutil.copy2(SRC_SIMBAD, os.path.join(OUT_DIR, "casda_p5_simbad_tap_44.json"))
shutil.copy2(SRC_NED, os.path.join(OUT_DIR, "casda_p5_ned_tap_44.json"))
shutil.copy2(SRC_B41, os.path.join(OUT_DIR, "b4_1_redshift_audit.json"))
for _fn in ("offline_log.json", "offline_summary.csv", "offline_candidates.csv"):
    shutil.copy2(os.path.join(SRC_SIM_OFF, _fn), os.path.join(OUT_DIR, f"simbad_{_fn}"))
if os.path.exists(SRC_AUDIT):
    shutil.copy2(SRC_AUDIT, os.path.join(OUT_DIR, "table1_interloper_audit.json"))
if os.path.exists(SRC_TRACKC):
    shutil.copy2(SRC_TRACKC, os.path.join(OUT_DIR, "track_c_null_fixed.json"))
if os.path.exists(SRC_EDGE4):
    shutil.copy2(SRC_EDGE4, os.path.join(OUT_DIR, "edge4_wide_remeasure.json"))

now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

citation_cff = f"""cff-version: 1.2.0
message: "If you use this catalog or dataset, please cite it as below."
title: "A Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v1.6.1-rev3)"
version: "1.6.1-rev3"
date-released: "{now_utc}"
license: "CC-BY-4.0"
authors:
  - family-names: "Nguyen"
    given-names: "Tan Hung"
    orcid: "https://orcid.org/0009-0005-7802-7881"
    affiliation: "Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam"
    email: "seseiu25010@student.hcmiu.edu.vn"
    # Permanent contact: nicknguyen123462@gmail.com
keywords:
  - "ASKAP"
  - "giant radio galaxies"
  - "radio astronomy"
  - "astronomical catalogs"
  - "active galactic nuclei"
  - "CASDA"
"""
with open(os.path.join(OUT_DIR, "CITATION.cff"), "w", encoding="utf-8", newline="\n") as f:
    f.write(citation_cff)

readme = f"""# Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy / Quasar Systems from Public ASKAP Archival Data (v1.6.1-rev3)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `{now_utc}`
- **Catalog version:** `v1.6.1-rev3` (synced from `results/phase5/paper1_master_grg_catalog.json`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

This dataset packages the candidate catalog and audit ledger accompanying a draft catalog manuscript prepared for *Publications of the Astronomical Society of Australia (PASA)*. All radio morphology measurements are derived from public archival **ASKAP** continuum cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid/low/high, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `{n1}` candidate giant radio systems with spectroscopic host redshifts (`z_spec`):** All `{n1}` return `0` matches within `120"` in 17,925 rows from 9 public VizieR GRG/GRQ catalogs. Host `z_spec` values do not by themselves prove physical association between disconnected lobes; individual flags and `arXiv` JSON provenance (`arxiv_json_status`) are recorded per row.
- **Table 2 (`table2_zphot_candidates.csv`) — `{n2}` photometric-redshift (`z_phot`) GRG candidates:** All `{n2}` return `0` matches within `120"` in the 17,925-row VizieR GRG/GRQ compilation and carry `z_src` (`4` with `±σ_z` from SDSS/Duncan 2022; `12` from Milliquas v8 `MQ_PHOT:R/RX/qR` without individual `±σ_z`). Strictly segregated from Table 1 (`z_spec`).
- **Known GRG re-detected (`known_redetected.csv`) — `{nk}` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new candidate count.
- **Audited processing ledger (`holds_rejects_ledger.csv`) — `{nh}` entries:** Contains `25` rejections, `20` holds, `5` `HOLD_INTERLOPER` downgrades from Table 1 (`#11, #23, N8, M14, B5C_11`), and `3` all-NaN retry entries (not 53 independent extra systems).

## Key `v1.2`–`v1.6.1-rev3` Updates

- **Independent `rev3` audit fixes (`v1.6.1-rev3`):** Re-measured `core_sig_6arcsec` and `min_sig` directly on the new wide FITS cutouts for `M11` (`491.6σ`, `-3.8σ`), `M1` FLASH (`89.5σ`, `-5.3σ`), and `B4_2` (`43.2σ`, `-4.5σ`) with `new_sha256` verification (`qc_sha256_16`). Downgraded `M12` `unwise_gate` from `PASS` to `RECHECK_P1` (`P1` lies `10.03"` from `mine2` `L1` and overlaps a compact orange optical source + unWISE-neo7 blob on `t1_unwise_sheet3.png`; `P2` clean). Clarified `B4_3` `z_ref` split (`z=0.500` MQ → `1.612–1.615 Mpc` vs `z=0.508` D22 → `1.625–1.629 Mpc`), corrected RMS reduction range to `2.76–13.23%` across all 5 wide cutouts, corrected `M1` RACS-mid island count (`2i` at `3σ`, `3i` at `5σ`), flagged `7` `arXiv` retry query-string mismatches (`#1, #31, #12, #7, #3, #29, #13`), and marked prior `NED TAP` log `REQUERY_REQUIRED` (`28/44 >15"`, `38/44 TOP 50`, `6/44` with `z` in `15"`).
- **`B4_1` redshift revision & robustness check (`v1.6.1`):** Adopted `SDSS DR16Q` Visual Inspection (`Lyke et al. 2020`, `DOI:10.3847/1538-4365/aba623`) `z_spec = 0.880` (no pipeline uncertainty assigned), recomputing `Planck18` `D_proj = 1.003–1.036 Mpc`. Preserved `DR16` pipeline `0.88570` (`ZWARNING=4`, `SMALL_DELTA_CHI2`), historical `DR12Q` `3.316317`, and prior catalog entry `0.8858` in `b4_1_redshift_audit.json`. Status: `PROVISIONAL_LOW_Z`, `PENDING_1D_SPEC`, `ROBUST_TO_TESTED_REDSHIFTS` (`0.962–0.994 Mpc` even at `z = 3.316317`). Explicitly separated shared-fiber spectroscopic catalogs (`DR12Q/DR16/DR16Q/Milliquas`) from independent photometry (`GALEX AIS`, optical colours, `Duncan 2022`).
- **Wide-cutout remediation (`v1.2`):** Replaced all 5 formerly edge-clipped cutouts (`M11`, `M1` [FLASH+RACS-mid], `B4_2`, `B4_3`) with centered `12'-14'` CASDA cutouts (`edge3=edge5=False`, background RMS dropped `2.76–13.23%` across all 5 cutouts; uncapped 8-conn `3σ` extents logged in `edge4_wide_remeasure.json`).
- **`Table 1` metadata & `M12` wording (`v1.6.1` rev2–rev3):** Populated `z_src` for all `28/28` rows from traceable local JSON records (including `N12=SDSS_GAL`, `N6=2dFGRS`); preserved strict definition separation for radio QC fields (`core_sig_10arcsec` only for Batch 6 `r<=10"`; `core_sig_6arcsec` for Batches 1–4 `r<=6"`; `core_sig_7x7box` for Batch 5 `7×7` px box; `rms_method` records exact MAD variant; `J023435`/`J000416` kept `null` where no parity-matched file exists). Fixed `VillarrealHernandez2018` title to match `arXiv:1808.07178`.
- **Honest `arXiv API` JSON provenance (`v1.6`–`v1.6.1-rev3`):** Across all 44 systems, saved `*arxiv*.json` logs cover **`{arx_counts['OK_LOGGED']}/44` `OK_LOGGED`**, **`{arx_counts.get('HTTP_200_QUERY_MISMATCH', 0)}/44` `HTTP_200_QUERY_MISMATCH`** (`#1, #31, #12, #7, #3, #29, #13` lacked exact `hhmmss-ddmm` substring; require alias re-verification), **`{arx_counts['HTTP_429_UNRETRIED']}/44` `HTTP_429_UNRETRIED`**, and **`{arx_counts['NO_ARXIV_JSON_LOG']}/44` `NO_ARXIV_JSON_LOG`**. Negative coordinate-string hits do not establish novelty.
- **Table 2 `z_src` completion (`v1.6`):** Populated `z_src` for all 10 `B7A_*` rows directly from `casda_p5_b7_measurements.json` without inventing `±σ_z`.
- **Scientific wording & file hygiene (`v1.6`):** Replaced overstated labels with cautious wording; renamed the legacy `_v8` master JSON copy to `paper1_master_grg_catalog.json` and removed obsolete draft copies.
- **Retained `v1.1` fix:** `J234258.7-292203` `z_spec = 0.8157` (`2QZ QUALBEST=11`, correcting earlier `0.964` typo), LF-normalized SHA-256 checksums.

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `{n1}` candidate giant radio systems with host `z_spec` |
| `table2_zphot_candidates.csv` | `{n2}` candidate giant radio systems with `z_phot` and `z_src` |
| `known_redetected.csv` | `{nk}` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `{nh}` processing ledger entries (holds, rejects, downgrades, NaN retries) |
| `paper1_master_grg_catalog.json` | Canonical JSON master catalog (`v1.6.1-rev3`) |
| `edge4_wide_remeasure.json` | Old vs centered `12'-14'` wide-cutout comparison (`M11, M1, B4_2, B4_3`) |
| `table1_interloper_audit.json` | Retroactive Table 1 interloper audit log (`#13` & `#18` flags noted) |
| `casda_p5_b7_arxiv.json` | Batch 7 `arXiv API` retry log (`0` remaining `HTTP 429` inside Batch 7) |
| `casda_p5_arxiv15_retry.json` | `2026-12-21` `arXiv API` retry log for the 15 previously throttled/unlogged systems (`15/15 HTTP 200`, `total=0`) |
| `casda_p5_simbad_tap_44.json` | `2026-12-21` `SIMBAD TAP` 4-mirror probe log (`SERVICE_ERROR`: CDS/USTRASBG 404, CfA/IDIA timeout) |
| `casda_p5_ned_tap_44.json` | Historical `NED TAP` `120"` log (`REQUERY_REQUIRED`: `28/44 >15"`, `38/44 TOP 50`, `6/44` with `z` in `15"`) |
| `simbad_offline_log.json` | Offline `SIMBAD` Parquet snapshot metadata (`SNAPSHOT_ONLY`, `22,163,492` rows, `220/220` check) |
| `simbad_offline_summary.csv` | Nearest `SIMBAD` offline match per target (`44` rows; `J034021=[BPM2022]`, `B4_1` z-conflict). Note: the `z_csv` column preserves the historical input redshifts used at the time of the original cross-match; current adopted redshifts are in `paper1_master_grg_catalog.json`. |
| `simbad_offline_candidates.csv` | Full `133` `SIMBAD` offline rows within `120"` |
| `b4_1_redshift_audit.json` | `B4_1` `DR16Q VI (0.880)` vs `DR16 pipe (0.88570, ZWARNING=4)` vs `DR12Q (3.316317)` + photometry & robustness audit |
| `track_c_null_fixed.json` | `Track C` separation vs azimuthally shuffled null comparison (`M=20`) |
| `CITATION.cff` | Citation metadata (CFF 1.2.0, `v1.6.1-rev3`) |
| `SHA256SUMS.txt` | LF-normalized SHA-256 checksums for all files in this deposit |

## Known Limitations & Open External Checks

- **Novelty completeness:** Four tested `SIMBAD TAP` endpoints returned service errors on `2026-12-21` (`CDS 404`, `USTRASBG 404`, `CfA timeout`, `IDIA timeout`; not zero matches). The archived `NED TAP` log is `REQUERY_REQUIRED` (`28/44 >15"` center offset, `38/44 TOP 50`). Independent automated full-text `NASA ADS` queries are unchecked; `7/15` `arXiv` retry queries lacked the exact short-name coordinate substring and require alias re-verification. Zero hits in the 9 VizieR catalogs and logged `arXiv` queries do not guarantee absolute novelty.
- **Mask sensitivity & `0.7 Mpc` proximity:** `#3` and `#18` have mask-sensitive LAS; `B3_11` reports the inner `1i` structure only (`5σ = 0.746 Mpc`, only `+0.046 Mpc` above `0.7 Mpc`).
- **ASKAP flux-scale calibration uncertainty:** Approximately `6%` for RACS-mid near field center and `10%` for RACS-high mosaics (higher toward tile edges).
- **Track C statistical note:** The reported `p = 3.2e-6` is a parametric Poisson tail (`lambda = 55.75`); for `M = 20` Monte Carlo draws, the minimum empirical permutation p-value is `1/(20+1) = 0.0476`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
"""
with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(readme)

# Normalize CRLF -> LF on all text files in OUT_DIR so SHA-256 matches Git LF checkout identically
for fn in os.listdir(OUT_DIR):
    fp = os.path.join(OUT_DIR, fn)
    if os.path.isfile(fp) and fn != "SHA256SUMS.txt" and os.path.splitext(fn)[1].lower() in {".md", ".csv", ".json", ".cff", ".txt"}:
        with open(fp, "rb") as f:
            raw = f.read()
        if b"\r\n" in raw:
            with open(fp, "wb") as f:
                f.write(raw.replace(b"\r\n", b"\n"))

# Generate SHA256SUMS.txt over all files except SHA256SUMS.txt itself (LF)
sha_path = os.path.join(OUT_DIR, "SHA256SUMS.txt")
files = sorted(
    fn for fn in os.listdir(OUT_DIR)
    if os.path.isfile(os.path.join(OUT_DIR, fn)) and fn != "SHA256SUMS.txt"
)
with open(sha_path, "w", encoding="utf-8", newline="\n") as sf:
    for fn in files:
        fp = os.path.join(OUT_DIR, fn)
        h = hashlib.sha256()
        with open(fp, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        sf.write(f"{h.hexdigest()}  {fn}\n")

if os.path.exists(OUT_ZIP):
    os.remove(OUT_ZIP)
with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(OUT_DIR)):
        fp = os.path.join(OUT_DIR, fn)
        if os.path.isfile(fp):
            zf.write(fp, arcname=f"zenodo_v1/{fn}")

print(f"Built Zenodo v1.6.1-rev3 package: {OUT_DIR}")
print(f"  Table 1 (z_spec): {n1} | Table 2 (z_phot): {n2} | Known: {nk} | Ledger: {nh}")
print(f"  arXiv JSON logs: {arx_counts}")
print(f"  Files: {len(files)} (+ SHA256SUMS.txt)")
print(f"  Zip: {OUT_ZIP} ({os.path.getsize(OUT_ZIP):,} bytes)")
