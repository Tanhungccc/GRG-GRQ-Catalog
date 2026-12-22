# Southern-Sky Catalog of 43 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v2.3.2)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Draft date (UTC):** `2026-12-22`
- **Catalog version:** `2.3.2` (private working draft; Zenodo archival release and DOI pending)
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Summary

- **Table 1 (`catalog/table1_zspec_grgs.csv`) — `29` spectroscopic (`z_spec`) candidates** (`0.747–2.632 Mpc`, spectroscopic catalog entries across VizieR CfA [`17/29`], SDSS DR17 SkyServer [`11/29`], and DESI DR1 `iron` [`B7A_01`]; `29/29` separate host coordinates and unified `host_sep_arcsec`). Individual redshifts and radio associations can remain uncertain (e.g., `#1`, `B3_11`, `M12`, `B3_4`).
- **Table 2 (`catalog/table2_zphot_candidates.csv`) — `14` photometric or rounded catalogue-estimated candidates** (`0.867–2.609 Mpc`; strictly separated from `z_spec`). Four rows carry published photometric uncertainties; ten come from Milliquas v7.2/v8 (rounded to `0.1` increments without individual `σ_z`; formatted consistently to one decimal place, `z_min = 0.121–0.470` for `D_5 ≥ 0.7 Mpc`).
- **Ordinal Evidence Tiers (`catalog/tiers_h1_h4_matrix.csv`):** `Tier A = 19` (all `z_spec`, `16/19 ≥ 1.0 Mpc`), `Tier B = 17` (`6 z_spec`, `11 z_phot`), `Tier C = 7` (`4 z_spec`, `3 z_phot`). Across all 43 active systems, `14/43` are three-island (`3i`) at `5σ` (`6` in Tier A: `#31`, `N12`, `N6`, `B6C_10`, `B6C_01`, `B7A_01`).
- **Demoted / Known Controls (`catalog/holds_rejects_ledger.csv`, `54` rows):** Includes `B7A_04` (`CANDIDATE_HOLD_INTERLOPER`) and known 2018 system `B4_7` (`2018arXiv180807178V`). Note `B7A_*` had `10` initially vetted systems (`8` retained in Table 2, `B7A_01` promoted to Table 1, `B7A_04` demoted).

## Standalone Verification & Reproducibility

From inside an unpacked `zenodo_v1/` archive directory:

```bash
python scripts/verify_zenodo.py
```

`verify_zenodo.py` checks `SHA256SUMS.txt` byte-for-byte, CSV/JSON counts (`29 + 14 = 43`), tier counts (`19/17/7`), `CITATION.cff` parity, `host_sep_arcsec` (`29/29`), Milliquas 1-decimal formatting (`10/10`), DESI distinct `TARGETID`s (`16`), `measurements_by_fits.csv` (`56` rows, `B3_11` split), Track C null totals (`93/60/343/804`, total `1,300`), and—when `astropy` / `numpy` are installed—*Planck* 2018 `LAS -> D` conversions (`38` rows, `≤0.001 Mpc`) and `track_c_realizations.npz`.

To reproduce Track C core/group/pair counts from scratch with `scripts/reproduce_track_c.py`:

```bash
python scripts/reproduce_track_c.py --cache-dir /path/to/inputs
```

**External large inputs not bundled inside the archive:** `emu79_dedup.npz` (deduplicated from 79 public ASKAP EMU Selavy XML catalogs downloaded from CASDA, `1,631,782` components, `Dec ∈ [-44.5°, +2.6°]`) and `zcat_master.npz` (compiled from public SDSS DR16/DR17, 6dFGS DR3, 2QZ/6QZ, 2dFGRS, and Milliquas v7.2/v8 tables, `634,679` rows / `533,207` spectroscopic). Raw ASKAP FITS cutouts and full measurement/injection scripts are likewise external to this lightweight catalog package.

## Verification Status Summary (Completed vs. Open)

1. **Completed checks:**
   - **DESI DR1 per-HEALPix (`desi_dr1_all_15_1d_summary.json`):** `54` files, `18` Redrock rows corresponding to **`16` distinct `TARGETID`s** (`#31` and `B6C_10` repeat across dark/bright programs); `10` direct Table 1 host matches satisfy `r ≤ 2.5"` and `ZWARN=0`. Filename `desi_dr1_all_15_1d_summary.json` is retained for path compatibility.
   - **SDSS DR16/DR17 1D FITS & `SpecObj`:** Catalog spectroscopic entries available for `29/29` Table 1 hosts (`N12` 1D FITS hit transient SSL EOF).
   - **VizieR CfA 11-catalog lobe/core screen (`lobe_screening_results.csv`):** `594/594` completed queries (`46` lobe + `8` core-offset positions).
   - **Archival SIMBAD relational search (`simbad_relational_audit.json`, `simbad_relational_papers.csv`):** Offline `2026-10-28` snapshot (`22,163,492` rows) links `120` searched positions to `950` reference rows (`139` distinct bibcodes) and recovers `[BPM2022] J0340-3113` (`2.09"`). Live SIMBAD TAP, CDS X-Match, and TAPVizieR failed during testing (`SERVICE_ERROR`, not zero matches). Negative matches do not establish novelty.
   - **Parsec-to-megaparsec VLBI jet checks (`gaia_dr3_and_b7a09_vlbi.json`):** `B7A_09` (`ICRF J025323.6-120028`) `PA_VLBI = 153°±3°` (`Plavin+2022`) aligns in projection with VLASS `PA(C->S) = 153.73°` (`|ΔPA| = 0.73°`, all 4 pairs `0.08°–4.41°`, `D_peak ≥ 0.898 Mpc` across `z = 0.758, 1.3, 2.686`). `B7A_13` (`8 GHz`, `PA_VLBI = 153°±5°`) is misaligned by `62.7°` from its `1i` ASKAP axis (`90.31°`).
   - **Full LaTeX e-print cross-match (`arxiv_full_tex_xmatch.json`, `arxiv_2025_2026_xmatch.json`):** Parsed 5 complete arXiv LaTeX tarballs (`2006.07219` recovers `J034021.6-311352` at `2.09"`; `2612.18340` [Rasakanya et al. 2026], `2504.07314`, `2611.13185` [Manik et al. 2026: abstract reports `2,333` GRGs; HTML parser extracted `2,334` J-name tokens], and `2508.00585` [Zhelenkova & Khoruzhenko 2025] yield `0` hits within search radii).
   - **Gaia DR3 `I/356/qsocand` check:** `4` matched Table 1 objects have `P_QSO ≥ 0.70` (plus `B3_11` at `0.697`), agreeing within `|Δz| = 0.006–0.014`. `8/10` Table 2 matches have `z_gaia` estimates; substituting these at fixed angular extent keeps all `8 ≥ 0.7496 Mpc` (`B4_6R` `z=0.535`, `B7A_17` `z=0.493`, `B7A_18` `z=0.300` flagged for redshift discrepancy).
   - **Track C null models (`track_c_shifted_core_audit.json`, `m_trackc_null_stress.json`):** Real `[93, 60, 343, 804]` (`1,300`); shifted-core `100×` MC `[13.86, 48.53, 348.05, 779.96]` (`1,190.4`, `91.6%` pre-vetting random expectation); azimuth-shuffle `100×` MC `[57.89, 92.55, 480.85, 1084.30]` (`1,715.59`); `perp90` `[71, 62, 338, 1207]` (`1,678`). `14/23` Track C systems have `LAS_5s > 180"` (`15/23` at `3σ`).
   - **NASA ADS/SciX full-text screening (`ads_fulltext_45_summary.csv`):** `45/45` completed queries (`B4_7` recovered, `0` GRG discovery hits).
   - **50/50 FITS RMS/connectivity check (`fits_rms_connectivity_50.csv`)** and **16 FITS masks (`masks/`)**.
2. **Open / Future Work:**
   - Live SIMBAD TAP final re-check upon CDS restoration.
   - Deeper high-resolution radio imaging for `M12`, `B3_4`, `B3_11`, and `B6C_01 FITS_P2` (`0.55"` CatWISE proximity, `W1-W2 = +0.74`).
   - Optical spectroscopy for `#1`, `B7A_07`, `B7A_17`, `B4_3`, and `B4_6R`.
   - Blind second-human Cohen's `κ` classification.
   - `N12` 1D SDSS FITS retry.
   - Persistent Zenodo DOI upon archival release.

## Data Interpretation & Provenance

- Use `table1_zspec_grgs.csv` and `table2_zphot_candidates.csv` (or `paper1_master_grg_catalog.json`) for current 43-system membership.
- `measurements_by_fits.csv` (`56` rows) and `corridor_stress_40.csv` preserve historical selections labeled by `catalog_status`/`role`: `B3_11` legacy outer-pair (`1.684–1.738 Mpc`) is `historical_superseded` (active Table 1 row is the inner `E-W` pair at `0.747–1.136 Mpc`); `B7A_04` is `demoted_hold`; `B7A_01` is promoted to `Table1`; `table1_zspec_grgs.csv` unifies `host_sep_arcsec` (`radio_ra/dec` to `host_ra/dec`) while preserving prior logged values in `host_sep_legacy_logged_arcsec`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.
