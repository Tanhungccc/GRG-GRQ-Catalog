# Southern-Sky Catalog of 43 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v2.3.1)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Draft date (UTC):** `2026-12-22`
- **Catalog version:** `2.3.1` (private working draft; archival release pending)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

- **Table 1 (`catalog/table1_zspec_grgs.csv`) — `29` spectroscopic (`z_spec`) candidates** (`0.747–2.632 Mpc`, spectroscopic catalog entries across VizieR CfA [`17/29`], SDSS DR17 SkyServer [`11/29`], and DESI DR1 `iron` [`B7A_01`]; `29/29` separate host coordinates and unified `host_sep_arcsec`). Individual redshifts and radio associations can remain uncertain (e.g., `#1`, `B3_11`, `M12`, `B3_4`).
- **Table 2 (`catalog/table2_zphot_candidates.csv`) — `14` photometric (`z_phot`) candidates** (`0.867–2.609 Mpc`; strictly separated from `z_spec`).
- **Ordinal Evidence Tiers (`catalog/tiers_h1_h4_matrix.csv`):** `Tier A = 19` (all `z_spec`, `16/19 ≥ 1.0 Mpc`), `Tier B = 17` (`6 z_spec`, `11 z_phot`), `Tier C = 7` (`4 z_spec`, `3 z_phot`).
- **Demoted / Known Controls (`catalog/holds_rejects_ledger.csv`, `54` rows):** Includes `B7A_04` (`CANDIDATE_HOLD_INTERLOPER`) and known 2018 system `B4_7` (`2018arXiv180807178V`).

## Checks and Limitations

1. **Archival SIMBAD relational search (`simbad_relational_audit.json`, `simbad_relational_papers.csv`):** Offline `2026-10-28` snapshot (`22,163,492` rows) links 120 searched core/host/lobe/control positions to 950 reference rows (139 distinct bibcodes) and recovers `[BPM2022] J0340-3113` (`2.09"`). Live SIMBAD TAP endpoints failed during testing (`SERVICE_ERROR`, not zero matches). Negative matches do not establish novelty.
2. **Parsec-to-megaparsec VLBI jet checks (`gaia_dr3_and_b7a09_vlbi.json`):** `B7A_09` (`ICRF J025323.6-120028`) `PA_VLBI = 153°±3°` (`Plavin+2022`) aligns in projection with VLASS `PA(C->S) = 153.73°` (`|ΔPA| = 0.73°`, all 4 pairs `0.08°–4.41°`, `D_peak ≥ 0.898 Mpc` across `z = 0.758, 1.300, 2.686`). In contrast, `B7A_13` (`8 GHz`, `PA_VLBI = 153°±5°`) is misaligned by `62.7°` from its `1i` ASKAP axis (`90.31°`).
3. **Full LaTeX e-print cross-match (`arxiv_full_tex_xmatch.json`):** Parsed 5 complete arXiv LaTeX tarballs (`2006.07219` recovers `J034021.6-311352` at `2.09"`; `2612.18340`, `2504.07314`, `2611.13185`, `2508.00585` yield `0` hits within search radii).
4. **Gaia DR3 `I/356/qsocand` check:** `4` matched Table 1 objects have `P_QSO ≥ 0.70` (plus `B3_11` at `0.697`), agreeing within `|Δz| = 0.006–0.014`. `8/10` Table 2 matches have `z_gaia` estimates; substituting these at fixed angular extent keeps all `8 ≥ 0.7496 Mpc` (`B4_6R` `0.535`, `B7A_17` `0.493`, `B7A_18` `0.300` flagged for redshift discrepancy).
5. **DESI DR1 1D verification (`desi_dr1_all_15_1d_summary.json`):** `18` Redrock rows correspond to **`16` distinct `TARGETID`s** (`#31` and `B6C_10` repeat across dark/bright programs); `10` direct Table 1 host matches satisfy `r ≤ 2.5"` and `ZWARN=0`. Filename `desi_dr1_all_15_1d_summary.json` is retained for path compatibility.

## Data Interpretation & Provenance

- Use `table1_zspec_grgs.csv` and `table2_zphot_candidates.csv` (or `paper1_master_grg_catalog.json`) for current 43-system membership.
- `measurements_by_fits.csv` (`56` rows) and `corridor_stress_40.csv` preserve historical selections labeled by `catalog_status`/`role`: `B3_11` legacy outer-pair (`1.684–1.738 Mpc`) is `historical_superseded` (active Table 1 row is the inner `E-W` pair at `0.747–1.136 Mpc`); `B7A_04` is `demoted_hold`; `B7A_01` is promoted to `Table1`; `table1_zspec_grgs.csv` unifies `host_sep_arcsec` (`radio_ra/dec` to `host_ra/dec`) while preserving prior logged values in `host_sep_legacy_logged_arcsec`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.
