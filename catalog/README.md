# Southern-Sky Catalog of 44 New Giant Radio Galaxy / Quasar Candidates from Public ASKAP Archival Data (v1.0)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `2026-12-21`
- **Catalog version:** `v1.0` (synced from master catalog `v8`)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

This Zenodo deposit preserves the verified tabular catalog and audit ledger accompanying a forthcoming catalog manuscript prepared for *Publications of the Astronomical Society of Australia (PASA)*. All radio morphology measurements are derived from public archival **ASKAP** continuum mosaics/cutouts accessed via the CSIRO ASKAP Science Data Archive (**CASDA**; EMU, RACS-mid, FLASH, and WALLABY surveys).

- **Table 1 (`table1_zspec_grgs.csv`) — `28` spectroscopic-redshift (`z_spec`) GRGs/GRQs:** All `28` passed cross-matching against 17,925 rows from 9 public VizieR GRG/GRQ catalogs (`0` hits within `120"`), `SciX / NASA ADS` novelty searches (`CLEAN`), `arXiv` API checks, and the multi-wavelength anti-interloper gate (`LS-DR10 + unWISE-neo7 + Milliquas v8 + SDSS DR16Q + Gaia DR3`).
- **Table 2 (`table2_zphot_candidates.csv`) — `16` photometric-redshift (`z_phot`) GRG candidates:** All `16` are `0`-hit against the 17,925-row VizieR GRG/GRQ compilation, `CLEAN` on `SciX / NASA ADS`, and cleared on `LS-DR10 + unWISE-neo7`. Separated strictly from `z_spec` Table 1 systems.
- **Known GRG re-detected (`known_redetected.csv`) — `1` system:** `B4_7 J034208-0435` (`Villarreal Hernández & Andernach 2018`, `2018arXiv180807178V`), explicitly excluded from the new count.
- **Audited holds, rejects, and all-NaN ledger (`holds_rejects_ledger.csv`) — `53` systems:** Full transparency record including real interlopers caught by `LS-DR10 + unWISE-neo7 + VLASS + Milliquas/SDSS/Gaia` (e.g., `B7A_05 = PKS 0101-025`, an independent `z_spec=2.03184` radio-loud quasar projected onto the `L2` lobe region of a `z_spec=3.0964` host; and five systems downgraded from Table 1 pending `VLASS`/`z_spec` verification: `#11`, `#23`, `N8`, `M14`, `B5C_11`).

## Files Included

| File | Description |
| :--- | :--- |
| `table1_zspec_grgs.csv` | `28` verified `z_spec` GRGs/GRQs |
| `table2_zphot_candidates.csv` | `16` `z_phot` GRG candidates |
| `known_redetected.csv` | `1` previously published GRG re-detected and excluded |
| `holds_rejects_ledger.csv` | `53` audited holds, rejects, and NaN retry entries |
| `paper1_master_grg_catalog_v8.json` | Canonical JSON master catalog |
| `table1_interloper_audit.json` | Retroactive Table 1 `Milliquas`/`SDSS`/`Gaia`/`unWISE` audit output |
| `casda_p5_b7_arxiv.json` | Batch 7 `arXiv API` query log |
| `track_c_null_fixed.json` | `Track C` separation vs azimuthally shuffled null comparison |
| `CITATION.cff` | Citation metadata (CFF 1.2.0) |
| `SHA256SUMS.txt` | SHA-256 checksums for all files in this deposit |

## Known Limitations & Open External Checks

- **Spectroscopic vs. photometric redshifts:** Projected linear sizes `D_proj` for Table 2 depend on photometric redshifts (`z_phot`) and are reported separately from Table 1 (`z_spec`).
- **ASKAP flux-scale calibration uncertainty:** Quoted flux densities inherit survey-level systematic uncertainties (approximately 6% for RACS-mid at field center and 10% for RACS-high mosaics, higher toward tile edges).
- **External API gates remaining:** `SIMBAD TAP` experienced outages (`CDS HTTP 404` / `CfA timeout`) during final verification and will be re-checked prior to journal submission. Current Batch 7 `arXiv API` entries still returning `HTTP 429`: `0` (all 10 promoted Batch 7 `z_phot` candidates were manually verified `CLEAN` on `SciX / NASA ADS`).
- **Source-specific caveats:** Individual morphological notes (e.g., `#1 M1` FLASH `UNCERTAIN` flag confirmed by RACS-mid, `M11` inner N-knot faint warm galaxies, `#13` soft galaxy `r≈3.6"`, `B3_11` inner `1i` triple only) are preserved verbatim in the `note` column.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. We acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
