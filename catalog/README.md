# Southern-Sky Catalog of 44 Candidate Giant Radio Galaxy / Quasar Systems from Public ASKAP Archival Data (v1.6)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `2026-12-21`
- **Catalog version:** `v1.6` (synced from `results/phase5/paper1_master_grg_catalog.json`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

This dataset packages the candidate catalog and audit ledger accompanying a draft catalog manuscript prepared for *Publications of the Astronomical Society of Australia (PASA)*. All radio morphology measurements are derived from public archival **ASKAP** continuum cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid/low/high, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `28` candidate giant radio systems with spectroscopic host redshifts (`z_spec`):** All `28` return `0` matches within `120"` in 17,925 rows from 9 public VizieR GRG/GRQ catalogs. Host `z_spec` values do not by themselves prove physical association between disconnected lobes; individual flags and `arXiv` JSON provenance (`arxiv_json_status`) are recorded per row.
- **Table 2 (`table2_zphot_candidates.csv`) — `16` photometric-redshift (`z_phot`) GRG candidates:** All `16` return `0` matches within `120"` in the 17,925-row VizieR GRG/GRQ compilation and carry `z_src` (`4` with `±σ_z` from SDSS/Duncan 2022; `12` from Milliquas v8 `MQ_PHOT:R/RX/qR` without individual `±σ_z`). Strictly segregated from Table 1 (`z_spec`).
- **Known GRG re-detected (`known_redetected.csv`) — `1` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new candidate count.
- **Audited processing ledger (`holds_rejects_ledger.csv`) — `53` entries:** Contains `25` rejections, `20` holds, `5` `HOLD_INTERLOPER` downgrades from Table 1 (`#11, #23, N8, M14, B5C_11`), and `3` all-NaN retry entries (not 53 independent extra systems).

## Key `v1.2`–`v1.6` Updates

- **Wide-cutout remediation (`v1.2`):** Replaced all 5 formerly edge-clipped cutouts (`M11`, `M1` [FLASH+RACS-mid], `B4_2`, `B4_3`) with centered `12'-14'` CASDA cutouts (`edge3=edge5=False`, corridor ΔD ≤ `0.004 Mpc`, background RMS dropped `6–13%`; uncapped 8-conn `3σ` extents logged in `edge4_wide_remeasure.json`).
- **Honest `arXiv API` JSON provenance (`v1.6`):** Across all 44 systems, saved `*arxiv*.json` logs cover **`44/44` `OK_LOGGED`**, **`0/44` `HTTP_429_UNRETRIED`** and **`0/44` `NO_ARXIV_JSON_LOG`** (all 15 retried on `2026-12-21` at `HTTP 200`, `total=0`; coordinate-string search only; logged in `casda_p5_arxiv15_retry.json`). Corrected `B3_14` to `OK (retried)` from `casda_p5_b3b4_arxiv_retry.json`.
- **Table 2 `z_src` completion (`v1.6`):** Populated `z_src` for all 10 `B7A_*` rows directly from `casda_p5_b7_measurements.json` without inventing `±σ_z`.
- **Scientific wording & file hygiene (`v1.6`):** Replaced overstated labels with cautious wording; renamed the legacy `_v8` master JSON copy to `paper1_master_grg_catalog.json` and removed obsolete draft copies.
- **Retained `v1.1` fix:** `J234258.7-292203` `z_spec = 0.8157` (`2QZ QUALBEST=11`, correcting earlier `0.964` typo), LF-normalized SHA-256 checksums.

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `28` candidate giant radio systems with host `z_spec` |
| `table2_zphot_candidates.csv` | `16` candidate giant radio systems with `z_phot` and `z_src` |
| `known_redetected.csv` | `1` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `53` processing ledger entries (holds, rejects, downgrades, NaN retries) |
| `paper1_master_grg_catalog.json` | Canonical JSON master catalog (`v1.6`) |
| `edge4_wide_remeasure.json` | Old vs centered `12'-14'` wide-cutout comparison (`M11, M1, B4_2, B4_3`) |
| `table1_interloper_audit.json` | Retroactive Table 1 interloper audit log (`#13` & `#18` flags noted) |
| `casda_p5_b7_arxiv.json` | Batch 7 `arXiv API` retry log (`0` remaining `HTTP 429` inside Batch 7) |
| `casda_p5_arxiv15_retry.json` | `2026-12-21` `arXiv API` retry log for the 15 previously throttled/unlogged systems (`15/15 HTTP 200`, `total=0`) |
| `casda_p5_simbad_tap_44.json` | `2026-12-21` `SIMBAD TAP` 4-mirror probe log (`SERVICE_ERROR`: CDS/USTRASBG 404, CfA/IDIA timeout) |
| `casda_p5_ned_tap_44.json` | `2026-12-21` live `NED TAP` `120"` cone search (`44/44 OK`, `0` err, `0` `|Δz|>0.02`, `2` `PMN` hits) |
| `simbad_offline_log.json` | Offline `SIMBAD` Parquet snapshot metadata (`SNAPSHOT_ONLY`, `22,163,492` rows, `220/220` check) |
| `simbad_offline_summary.csv` | Nearest `SIMBAD` offline match per target (`44` rows; `J034021=[BPM2022]`, `B4_1` z-conflict) |
| `simbad_offline_candidates.csv` | Full `133` `SIMBAD` offline rows within `120"` |
| `b4_1_redshift_audit.json` | `B4_1` `DR12 (3.3163)` vs `DR16Q VI (0.880)` + `GALEX AIS` UV-dropout audit |
| `track_c_null_fixed.json` | `Track C` separation vs azimuthally shuffled null comparison (`M=20`) |
| `CITATION.cff` | Citation metadata (CFF 1.2.0, `v1.6.0`) |
| `SHA256SUMS.txt` | LF-normalized SHA-256 checksums for all files in this deposit |

## Known Limitations & Open External Checks

- **Novelty completeness:** `SIMBAD TAP` returned service errors across all 4 official mirrors on `2026-12-21` (`CDS 404`, `USTRASBG 404`, `CfA timeout`, `IDIA timeout`; not zero matches); independent automated full-text `NASA ADS` queries are unchecked; `arXiv API` coordinate-string logs now cover `44/44` (`HTTP 200`). Zero hits in the 9 VizieR catalogs and logged `arXiv` queries do not guarantee absolute novelty.
- **Mask sensitivity & `0.7 Mpc` proximity:** `#3` and `#18` have mask-sensitive LAS; `B3_11` reports the inner `1i` structure only (`5σ = 0.746 Mpc`, only `+0.046 Mpc` above `0.7 Mpc`).
- **ASKAP flux-scale calibration uncertainty:** Approximately `6%` for RACS-mid near field center and `10%` for RACS-high mosaics (higher toward tile edges).
- **Track C statistical note:** The reported `p = 3.2e-6` is a parametric Poisson tail (`lambda = 55.75`); for `M = 20` Monte Carlo draws, the minimum empirical permutation p-value is `1/(20+1) = 0.0476`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
