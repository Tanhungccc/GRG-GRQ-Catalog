# Southern-Sky Catalog of 43 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v2.2)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Release date (UTC):** `2026-12-22`
- **Catalog version:** `v2.2` (confidential draft; NOT committed, pushed, or publicly released)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

- **Table 1 (`catalog/table1_zspec_grgs.csv`) — `29` spectroscopic (`z_spec`) candidates** (`0.747–2.632 Mpc`, `29/29` primary-source verified across VizieR CfA, SDSS DR17 SkyServer, and DESI DR1 `iron`; `29/29` separate host coordinates).
- **Table 2 (`catalog/table2_zphot_candidates.csv`) — `14` photometric (`z_phot`) candidates** (`0.867–2.609 Mpc`; strictly separated from `z_spec`).
- **Orthogonal Evidence Tiers (`catalog/tiers_h1_h4_matrix.csv`):** `Tier A = 19` (all `z_spec`, `16/19 ≥ 1.0 Mpc`), `Tier B = 17` (`6 z_spec`, `11 z_phot`), `Tier C = 7` (`4 z_spec`, `3 z_phot`).
- **Demoted / Known Controls (`catalog/holds_rejects_ledger.csv`, `54` rows):** Includes `B7A_04` (`CANDIDATE_HOLD_INTERLOPER`) and known 2018 system `B4_7` (`2018arXiv180807178V`).

## Key `v2.2` Validation Upgrades

1. **Full 7-table offline SIMBAD relational audit (`simbad_relational_audit.json`, `simbad_relational_papers.csv`):** `basic`, `ident`, `otypes`, `otypedef`, `mesVelocities`, `has_ref`, `ref` (`2026-10-28` snapshot, `22,163,492` rows, `950` source–paper links across `120` CORE/HOST/LOBE/CTRL positions). Recovers `[BPM2022] J0340-3113` (`2.09"`) with **0 other GRG/X-/Z-shaped/DDRG references**. Notes CDS Strasbourg cybersecurity incident (Nov 2026; CfA mirror stops at `2026-10-14`).
2. **Parsec-to-megaparsec VLBI jet checks (`gaia_dr3_and_b7a09_vlbi.json`):** `B7A_09` (`ICRF J025323.6-120028`) `PA_VLBI = 153°±3°` (`Plavin+2022`) aligns with VLASS `PA(C→S) = 153.73°` (`|ΔPA| = 0.73°`, all 4 pairs `0.08°–4.41°`, `D_peak ≥ 0.898 Mpc` across `z = 0.758, 1.300, 2.686`). In contrast, `B7A_13` (`8 GHz`, no MAD, `PA_VLBI = 153°±5°`) is misaligned by `62.7°` from its `1i` ASKAP axis (`90.31°`).
3. **Full LaTeX e-print cross-match (`arxiv_full_tex_xmatch.json`):** Parsed 5 complete arXiv LaTeX tarballs (`2006.07219` recovers `J034021.6-311352` at `2.09"`, 0 others; `2612.18340`, `2504.07314`, `2611.13185`, `2508.00585` → 0 hits).
4. **Gaia DR3 `I/356/qsocand` Table 2 audit:** `5/5` Table 1 calibration quasars (`PQSO ≥ 0.70`) agree within `|Δz| = 0.006–0.014`. All `8/8` matched Table 2 candidates stay `≥ 0.750 Mpc` at `z_gaia`; `B4_6R` (`0.535`), `B7A_17` (`0.493`), and `B7A_18` (`0.300`) flagged for `z_gaia` conflict; `B4_5` (`1.485`) and `B7A_19` (`1.285`) corroborated.
5. **100% spectroscopic verification:** `29/29` Table 1 primary-source verified (`sdss_vizier_spec_audit_all29.json`, `sdss_skyserver_all_missing.json`, `sdss_low_sn_1d_check.json`) and `15/15` unique DESI DR1 1D coadd targets measured (`desi_dr1_all_15_1d_summary.json`).

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.
