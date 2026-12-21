# GRG-GRQ-Catalog (ASKAP / CASDA Southern-Sky Catalog, v1.0)

**End-to-end reproducible repository** for independent scientific auditing of **44 newly identified southern-sky Giant Radio Galaxy / Quasar (GRG/GRQ) systems** ($D_{\rm proj} \ge 0.7\,\mathrm{Mpc}$, *Planck* 2018 cosmology) mined from public **ASKAP** archival data via **CASDA**.

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Target Journal:** *Publications of the Astronomical Society of Australia (PASA)* (Draft v0 included)
- **License:** `CC-BY-4.0`

## Catalog Summary (`v1.0` / master `v8`)

| Subset | Count | Verification Status |
| :--- | ---: | :--- |
| **Table 1 (`z_spec` GRGs/GRQs)** | **28** | `0` hits in 17,925 VizieR GRG/GRQ rows · `SciX/NASA ADS` CLEAN · `arXiv API` CLEAN · `unWISE-neo7` + `Milliquas v8` + `SDSS DR16Q` + `Gaia DR3` CLEAN |
| **Table 2 (`z_phot` candidates)** | **16** | `0` hits in 17,925 VizieR GRG/GRQ rows · `SciX/NASA ADS` CLEAN · `arXiv API` CLEAN (`0` remaining HTTP 429) · `unWISE-neo7` CLEAN |
| **Known GRG re-detected (excluded)** | **1** | `B4_7 J034208-0435` (*Villarreal Hernández & Andernach 2018*, `2018arXiv180807178V`) |
| **Audited Holds / Rejects / NaN ledger** | **53** | Includes real interlopers caught (e.g., `B7A_05 = PKS 0101-025`, `z_spec=2.03184` vs host `3.0964`) & 5 Table 1 downgrades (`#11, #23, N8, M14, B5C_11`) |

## Repository Structure

| Path | Contents |
| :--- | :--- |
| `catalog/` | Clean CSV tables (`table1_zspec_grgs.csv`, `table2_zphot_candidates.csv`, `known_redetected.csv`, `holds_rejects_ledger.csv`), JSON master catalog, `CITATION.cff`, `SHA256SUMS.txt` |
| `data/casda_fits/b1..b7/` | All **99 native CASDA `taylor.0` FITS cutouts** (`12.86 MB`) for independent re-measurement of RMS, contours, angular extent, and `D_proj` |
| `data/phase4_v2_bundle/` | `rnaas_verification_bundle.zip` (Phase 4 v2 verification bundle, included: `True`, `10.40 MB`) |
| `results/phase5/` | All **30 raw JSON measurement, cross-match, arXiv, interloper-audit, and Track C null-control outputs** |
| `proofs/` | Forensic multi-wavelength overlay sheets (`t1_unwise_zooms/`, `b7_zooms/` — **10 PNGs**) |
| `paper/pasa_paper1/` | Draft v0 LaTeX manuscript (`main.tex`, `tables_generated.tex`, `references.bib`, `figures/fig1..fig3.png`) |
| `docs/` | Human-readable master catalog (`16_paper1_master_grg_catalog.md`) |
| `scripts/` | Audit, packaging, and figure-generation Python scripts (8 scripts) |
| `SHA256SUMS_REPO.txt` | SHA-256 checksums for every file in this repository |

## End-to-End Scientific Audit Checklist (What to Check)

1. **Checksum integrity:** Verify `SHA256SUMS_REPO.txt` (and `catalog/SHA256SUMS.txt`).
2. **Independent FITS re-measurement:** Recompute background RMS, `3σ` / `5σ` connected islands, LAS (arcsec), and Planck 2018 `D_proj` (Mpc) directly from `data/casda_fits/b1..b7/*.fits` and compare against `results/phase5/casda_p5_b1..b7_measurements.json` and `catalog/table1_zspec_grgs.csv`.
3. **Host & redshift sanity:** Confirm `z_spec` vs `z_phot` segregation (never merge Table 2 into Table 1) and verify `B4_7` stays excluded.
4. **Interloper gate:** Inspect `proofs/t1_unwise_zooms/` and `proofs/b7_zooms/` to confirm `B7A_05` (`PKS 0101-025`), `B6C_29`, `B6C_14`, `B6C_30`, and the 5 downgraded Table 1 sources (`#11, #23, N8, M14, B5C_11`) are properly excluded from Table 1.
5. **Known open check:** `SIMBAD TAP` experienced outages (`CDS HTTP 404` / `CfA timeout`) during the final audit and should be re-queried before final journal submission.
6. **ASKAP calibration caveats:** Flux-scale systematic uncertainties are survey-dependent (`~6%` RACS-mid center, `~10%` RACS-high mosaics, higher near tile edges).

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.

## AI Usage Disclosure

AI assistants (Google Gemini / Antigravity and ChatGPT / OpenAI) were used as coding, data-organization, and drafting aids during catalog compilation and manuscript preparation. No AI system is listed as an author. The human author (Tan Hung Nguyen) assumes full responsibility for verifying all measurements, catalog cross-matches, citations, and scientific interpretations.
