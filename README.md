# Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy / Quasar Systems from Public ASKAP Archival Data (v1.1)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `2026-12-21`
- **Catalog version:** `v1.1` (synced from audit-remediated master catalog `v9`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

End-to-end reproducible repository for independent scientific auditing of **44 candidate southern-sky Giant Radio Galaxy / Quasar (GRG/GRQ) systems** mined from public **ASKAP** archival data via **CASDA** (accompanying Draft v1.1 prepared for *PASA*).

- **Native radio cutouts:** `data/casda_fits/b1..b7/` (`99` CASDA `taylor.0` FITS cutouts, `94` finite, `5` all-NaN).
- **Phase 4 v2 bundle:** `data/phase4_v2_bundle/rnaas_verification_bundle.zip`.
- **Raw Phase 5 JSON outputs:** `results/phase5/`.
- **Forensic overlays:** `proofs/` (`t1_unwise_zooms/`, `b7_zooms/`).
- **Manuscript draft:** `paper/pasa_paper1/` (`main.tex`, `tables_generated.tex`, `references.bib`, `figures/`).
- **Reproducible scripts:** `scripts/`.
- **Full repo checksums:** `SHA256SUMS_REPO.txt` (LF-normalized via `.gitattributes`). All radio morphology measurements are derived from public archival **ASKAP** continuum cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid/low/high, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `28` candidate giant radio systems with spectroscopic host redshifts (`z_spec`):** All `28` return `0` matches within `120"` in 17,925 rows from 9 public VizieR GRG/GRQ catalogs and `0` hits in `arXiv API` queries. Host `z_spec` values do not by themselves prove physical association between disconnected lobes; individual flags and edge-clipping notes are preserved.
- **Table 2 (`table2_zphot_candidates.csv`) — `16` photometric-redshift (`z_phot`) GRG candidates:** All `16` return `0` matches within `120"` in the 17,925-row VizieR GRG/GRQ compilation and `0` hits in `arXiv API` queries (`HTTP 429` remaining: `0`). Strictly segregated from Table 1 (`z_spec`).
- **Known GRG re-detected (`known_redetected.csv`) — `1` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new candidate count.
- **Audited processing ledger (`holds_rejects_ledger.csv`) — `53` entries:** Contains `25` rejections, `20` holds, `5` `HOLD_INTERLOPER` downgrades from Table 1 (`#11, #23, N8, M14, B5C_11`), and `3` NaN retry entries (not 53 independent extra systems).

## Key `v1.1` Remediation Fixes (from Independent Audit)

- Corrected `J234258.7-292203` redshift typo `0.964 -> 0.8157` (`2QZ Z_BEST=0.8157`, `QUALBEST=11`, `VII/241` `r=0.44"`, `VII/294` `z=0.816`), `isl=1i` on `FLASH SB81017`.
- Aligned Phase 4 metadata: `J023435` (`2i` inside `r≤96"` aperture), `J000416` (`RACS`), `J003132` (`1i` on EMU), and populated `z_type="z_phot"` across all Table 2 rows.
- Updated 6 Batch 7 `ref` entries from stale `arX=429` to `arX=0 (retried OK)`.
- Normalized all text files to `LF` line endings for deterministic cross-platform SHA-256 verification.

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `28` candidate giant radio systems with host `z_spec` |
| `table2_zphot_candidates.csv` | `16` candidate giant radio systems with `z_phot` |
| `known_redetected.csv` | `1` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `53` processing ledger entries (holds, rejects, downgrades, NaN retries) |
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
