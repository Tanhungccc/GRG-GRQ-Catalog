#!/usr/bin/env python3
"""Build a clean, reproducible Zenodo v1.0 deposit package for Paper #1 GRG catalog."""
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
SRC_AUDIT = os.path.join(ROOT, "results", "phase5", "table1_interloper_audit.json")
SRC_TRACKC = os.path.join(ROOT, "results", "phase5", "track_c_null_fixed.json")
OUT_DIR = os.path.join(ROOT, "paper", "zenodo_v1")
OUT_ZIP = os.path.join(ROOT, "paper", "zenodo_v1_catalog_package.zip")

os.makedirs(OUT_DIR, exist_ok=True)

with open(SRC_CAT, encoding="utf-8") as f:
    cat = json.load(f)

with open(SRC_ARX_B7, encoding="utf-8") as f:
    arx_b7 = json.load(f)

# Summarize latest arXiv retry status for B7 z_phot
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

def write_csv(path, rows, preferred_cols):
    all_keys = set()
    for r in rows:
        all_keys.update(r.keys())
    cols = [c for c in preferred_cols if c in all_keys] + sorted(all_keys - set(preferred_cols))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    return len(rows), cols

# Enrich T2 copies with latest B7 arXiv retry status without mutating source
t2_out = []
for r in t2:
    rc = dict(r)
    bid = rc["name"].split()[0]
    if bid in b7_arx_map:
        rc["arxiv_api_latest"] = b7_arx_map[bid]
    t2_out.append(rc)

n1, _ = write_csv(
    os.path.join(OUT_DIR, "table1_zspec_grgs.csv"),
    t1,
    ["name", "batch", "z", "z_type", "z_src", "d_mpc", "isl", "survey", "rms_uJy", "core_sig_10arcsec", "min_sig", "unwise_gate", "ref", "file", "note"],
)
n2, _ = write_csv(
    os.path.join(OUT_DIR, "table2_zphot_candidates.csv"),
    t2_out,
    ["name", "batch", "z", "z_type", "z_src", "d_mpc", "isl", "survey", "unwise_gate", "ref", "arxiv_api_latest", "file", "note"],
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

# Copy structured JSON metadata
shutil.copy2(SRC_CAT, os.path.join(OUT_DIR, "paper1_master_grg_catalog_v8.json"))
shutil.copy2(SRC_ARX_B7, os.path.join(OUT_DIR, "casda_p5_b7_arxiv.json"))
if os.path.exists(SRC_AUDIT):
    shutil.copy2(SRC_AUDIT, os.path.join(OUT_DIR, "table1_interloper_audit.json"))
if os.path.exists(SRC_TRACKC):
    shutil.copy2(SRC_TRACKC, os.path.join(OUT_DIR, "track_c_null_fixed.json"))

n_arx_429 = sum(1 for v in b7_arx_map.values() if v == "HTTP_429")
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

citation_cff = f"""cff-version: 1.2.0
message: "If you use this catalog or dataset, please cite it as below."
title: "A Verified Southern-Sky Catalog of 44 Giant Radio Galaxy and Quasar Candidates from Public ASKAP Archival Data (v1.0)"
version: "1.0.0"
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
with open(os.path.join(OUT_DIR, "CITATION.cff"), "w", encoding="utf-8") as f:
    f.write(citation_cff)

readme = f"""# Southern-Sky Catalog of 44 New Giant Radio Galaxy / Quasar Candidates from Public ASKAP Archival Data (v1.0)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `{now_utc}`
- **Catalog version:** `v1.0` (synced from master catalog `v8`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

This Zenodo deposit preserves the verified tabular catalog and audit ledger accompanying a forthcoming catalog manuscript prepared for *Publications of the Astronomical Society of Australia (PASA)*. All radio morphology measurements are derived from public archival **ASKAP** continuum mosaics/cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `{n1}` spectroscopic-redshift (`z_spec`) GRGs/GRQs:** All `{n1}` passed cross-matching against 17,925 rows from 9 public VizieR GRG/GRQ catalogs (`0` hits within `120"`), `SciX / NASA ADS` novelty searches (`CLEAN`), `arXiv` API checks, and the multi-wavelength anti-interloper gate (`LS-DR10 + unWISE-neo7 + Milliquas v8 + SDSS DR16Q + Gaia DR3`).
- **Table 2 (`table2_zphot_candidates.csv`) — `{n2}` photometric-redshift (`z_phot`) GRG candidates:** All `{n2}` are `0`-hit against the 17,925-row VizieR GRG/GRQ compilation, `CLEAN` on `SciX / NASA ADS`, and cleared on `LS-DR10 + unWISE-neo7`. Separated strictly from `z_spec` Table 1 systems.
- **Known GRG re-detected (`known_redetected.csv`) — `{nk}` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new count.
- **Audited holds, rejects, and all-NaN ledger (`holds_rejects_ledger.csv`) — `{nh}` systems:** Full transparency record including real interlopers caught by `LS-DR10 + unWISE-neo7 + VLASS + Milliquas/SDSS/Gaia` (e.g., `B7A_05 = PKS 0101-025`, an independent `z_spec=2.03184` radio-loud quasar projected onto the `L2` lobe region of a `z_spec=3.0964` host; and five systems downgraded from Table 1 pending `VLASS`/`z_spec` verification: `#11`, `#23`, `N8`, `M14`, `B5C_11`).

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `{n1}` verified `z_spec` GRGs/GRQs |
| `table2_zphot_candidates.csv` | `{n2}` `z_phot` GRG candidates |
| `known_redetected.csv` | `{nk}` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `{nh}` audited holds, rejects, and NaN retry entries |
| `paper1_master_grg_catalog_v8.json` | Canonical JSON master catalog |
| `table1_interloper_audit.json` | Retroactive Table 1 `Milliquas`/`SDSS`/`Gaia`/`unWISE` audit output |
| `casda_p5_b7_arxiv.json` | Batch 7 `arXiv API` query log |
| `track_c_null_fixed.json` | `Track C` separation vs azimuthally shuffled null comparison |
| `CITATION.cff` | Citation metadata (CFF 1.2.0) |
| `SHA256SUMS.txt` | SHA-256 checksums for all files in this deposit |

## Known Limitations & Open External Checks

- **Spectroscopic vs. photometric redshifts:** Projected linear sizes `D_proj` for Table 2 depend on photometric redshifts (`z_phot`) and are reported separately from Table 1 (`z_spec`).
- **ASKAP flux-scale calibration uncertainty:** Quoted flux densities inherit survey-level systematic uncertainties (approximately 6% for RACS-mid at field center and 10% for RACS-high mosaics, higher toward tile edges).
- **External API gates remaining:** `SIMBAD TAP` experienced outages (`CDS HTTP 404` / `CfA timeout`) during final verification and will be re-checked prior to journal submission. Current Batch 7 `arXiv API` entries still returning `HTTP 429`: `{n_arx_429}` (all 10 promoted Batch 7 `z_phot` candidates were manually verified `CLEAN` on `SciX / NASA ADS`).
- **Source-specific caveats:** Individual morphological notes (e.g., `#1 M1` FLASH `UNCERTAIN` flag confirmed by RACS-mid, `M11` inner N-knot faint warm galaxies, `#13` soft galaxy `r≈3.6"`, `B3_11` inner `1i` triple only) are preserved verbatim in the `note` column.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. We acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
"""
with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

# Generate SHA256SUMS.txt over all files except SHA256SUMS.txt itself
sha_path = os.path.join(OUT_DIR, "SHA256SUMS.txt")
files = sorted(
    fn for fn in os.listdir(OUT_DIR)
    if os.path.isfile(os.path.join(OUT_DIR, fn)) and fn != "SHA256SUMS.txt"
)
with open(sha_path, "w", encoding="utf-8") as sf:
    for fn in files:
        fp = os.path.join(OUT_DIR, fn)
        h = hashlib.sha256()
        with open(fp, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        sf.write(f"{h.hexdigest()}  {fn}\n")

# Build zip archive
if os.path.exists(OUT_ZIP):
    os.remove(OUT_ZIP)
with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(OUT_DIR)):
        fp = os.path.join(OUT_DIR, fn)
        if os.path.isfile(fp):
            zf.write(fp, arcname=f"zenodo_v1/{fn}")

print(f"Built Zenodo v1.0 package: {OUT_DIR}")
print(f"  Table 1 (z_spec): {n1} | Table 2 (z_phot): {n2} | Known: {nk} | Ledger: {nh}")
print(f"  B7 arXiv HTTP 429 remaining: {n_arx_429}")
print(f"  Zip: {OUT_ZIP} ({os.path.getsize(OUT_ZIP):,} bytes)")
