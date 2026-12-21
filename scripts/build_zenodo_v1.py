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
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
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
title: "A Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v1.2)"
version: "1.2.0"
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

readme = f"""# Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy / Quasar Systems from Public ASKAP Archival Data (v1.2)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `{now_utc}`
- **Catalog version:** `v1.1` (synced from audit-remediated master catalog `v9`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

This dataset packages the candidate catalog and audit ledger accompanying a draft catalog manuscript prepared for *Publications of the Astronomical Society of Australia (PASA)*. All radio morphology measurements are derived from public archival **ASKAP** continuum cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid/low/high, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `{n1}` candidate giant radio systems with spectroscopic host redshifts (`z_spec`):** All `{n1}` return `0` matches within `120"` in 17,925 rows from 9 public VizieR GRG/GRQ catalogs and `0` hits in `arXiv API` queries. Host `z_spec` values do not by themselves prove physical association between disconnected lobes; individual flags and edge-clipping notes are preserved.
- **Table 2 (`table2_zphot_candidates.csv`) — `{n2}` photometric-redshift (`z_phot`) GRG candidates:** All `{n2}` return `0` matches within `120"` in the 17,925-row VizieR GRG/GRQ compilation and `0` hits in `arXiv API` queries (`HTTP 429` remaining: `{n_arx_429}`). Strictly segregated from Table 1 (`z_spec`).
- **Known GRG re-detected (`known_redetected.csv`) — `{nk}` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new candidate count.
- **Audited processing ledger (`holds_rejects_ledger.csv`) — `{nh}` entries:** Contains `25` rejections, `20` holds, `5` `HOLD_INTERLOPER` downgrades from Table 1 (`#11, #23, N8, M14, B5C_11`), and `3` NaN retry entries (not 53 independent extra systems).

## Key `v1.1` Remediation Fixes (from Independent Audit)

- Corrected `J234258.7-292203` redshift typo `0.964 -> 0.8157` (`2QZ Z_BEST=0.8157`, `QUALBEST=11`, `VII/241` `r=0.44"`, `VII/294` `z=0.816`), `isl=1i` on `FLASH SB81017`.
- Aligned Phase 4 metadata: `J023435` (`2i` inside `r≤96"` aperture), `J000416` (`RACS`), `J003132` (`1i` on EMU), and populated `z_type="z_phot"` across all Table 2 rows.
- Updated 6 Batch 7 `ref` entries from stale `arX=429` to `arX=0 (retried OK)`.
- Normalized all text files to `LF` line endings for deterministic cross-platform SHA-256 verification.

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `{n1}` candidate giant radio systems with host `z_spec` |
| `table2_zphot_candidates.csv` | `{n2}` candidate giant radio systems with `z_phot` |
| `known_redetected.csv` | `{nk}` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `{nh}` processing ledger entries (holds, rejects, downgrades, NaN retries) |
| `paper1_master_grg_catalog_v8.json` | Canonical JSON master catalog (updated to `v9` schema inside) |
| `table1_interloper_audit.json` | Retroactive Table 1 interloper audit log (`#13` & `#18` flags noted) |
| `casda_p5_b7_arxiv.json` | Batch 7 `arXiv API` retry log (`0` remaining `HTTP 429`) |
| `track_c_null_fixed.json` | `Track C` separation vs azimuthally shuffled null comparison |
| `CITATION.cff` | Citation metadata (CFF 1.2.0) |
| `SHA256SUMS.txt` | LF-normalized SHA-256 checksums for all files in this deposit |

## Known Limitations & Open External Checks

- **Novelty completeness:** `SIMBAD TAP` experienced outages (`CDS HTTP 404` / `CfA timeout`) during verification, and independent automated full-text `NASA ADS` queries remain open. Zero hits in the 9 VizieR catalogs and `arXiv API` do not guarantee absolute novelty.
- **Cutout edge-clipping & mask sensitivity:** `M11`, `M1`, `B4_2`, and `B4_3` touch cutout boundaries (wider cutouts recommended); `#3` and `#18` have mask-sensitive LAS; `B3_11` reports the inner `1i` structure only.
- **ASKAP flux-scale calibration uncertainty:** Approximately `6%` for RACS-mid near field center and `10%` for RACS-high mosaics (higher toward tile edges).
- **Track C statistical note:** The reported `p = 3.2e-6` is a parametric Poisson tail (`lambda = 55.75`); for `M = 20` Monte Carlo draws, the minimum empirical permutation p-value is `1/(20+1) = 0.0476`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
"""
with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(readme)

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
