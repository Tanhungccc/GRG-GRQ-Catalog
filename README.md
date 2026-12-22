# Southern-Sky Catalogue of 38 Candidate Giant Radio Galaxy and Quasar Systems from Public ASKAP Archival Data (v2.4.0)

- **Author:** Tan Hung Nguyen (ORCID: [0009-0005-7802-7881](https://orcid.org/0009-0005-7802-7881))
- **Affiliation:** Department of Physics, International University, Vietnam National University Ho Chi Minh City, Ho Chi Minh City, Vietnam
- **Contact:** `seseiu25010@student.hcmiu.edu.vn` (institutional) / `nicknguyen123462@gmail.com` (permanent)
- **Last update:** `2026-12-23`
- **Catalog version:** `2.4.0` (pre-submission version, public on [GitHub](https://github.com/Tanhungccc/GRG-GRQ-Catalog); archived on Zenodo, [doi:10.5281/zenodo.25538120](https://doi.org/10.5281/zenodo.25538120))
- **License:** Creative Commons Attribution 4.0 International (`CC-BY-4.0`)

## Contents

| Repository | Archive package | Contents |
| --- | --- | --- |
| `catalog/` | top directory | Tables 1 and 2, evidence tiers, cross-matches, measurements, and test results |
| `scripts/` | `scripts/` (eleven scripts) | Reproduction, verification, figure, and packaging scripts |
| `scripts/wide_search/` | `supplementary_sample/` | Supplementary sample: code, results, and input cutouts |
| `paper/pasa_paper1/` | not included | LaTeX source, figures, and image descriptions of the paper |

The nine Tier A systems are identified as giant radio sources (eight quasars and one galaxy) from their radio morphology, host, and spectroscopic redshift. This is not a direct proof that the lobes belong to the host. The Tier B and C systems and the supplementary sample remain candidates.

## Summary

- **Table 1 (`catalog/table1_zspec_grgs.csv`) — `25` spectroscopic (`z_spec`) candidates** (`0.747–2.632 Mpc`, spectroscopic catalog entries across VizieR CfA [`14/25`], SDSS DR17 SkyServer [`10/25`], and DESI DR1 `iron` [`B7A_01`]; `25/25` separate host coordinates and unified `host_sep_arcsec`). Individual redshifts and radio associations can remain uncertain (e.g., `B3_11`, `B3_4`, `B5C_01`).
- **Table 2 (`catalog/table2_zphot_candidates.csv`) — `13` photometric or rounded catalogue-estimated candidates** (`0.867–2.609 Mpc`; strictly separated from `z_spec`). Three rows carry published photometric uncertainties; ten come from Milliquas v7.2/v8 (rounded to `0.1` increments without individual `σ_z`; formatted consistently to one decimal place, `z_min = 0.121–0.470` for `D_5 ≥ 0.7 Mpc`).
- **Ordinal Evidence Tiers (`catalog/tiers_h1_h4_matrix.csv`):** `Tier A = 9` (all `z_spec`, `8/9 ≥ 1.0 Mpc`), `Tier B = 22` (`11 z_spec`, `11 z_phot`), `Tier C = 7` (`5 z_spec`, `2 z_phot`). Across all 38 active systems, `13/38` are three-island (`3i`) at `3σ` (`2` in Tier A: `#31`, `B7A_01`); at `5σ`, `B6C_06` and `B7A_17` also split into three.
- **Tier A criteria and beam-corrected sizes (`catalog/tier_criteria.csv`, `38` rows):** the five numerical criteria for Tier A, the `5σ` size less one beam major axis (`24/38 ≥ 1.0 Mpc`), and the lobe separation `D_sep` of the EMU-search systems (`6/18 ≥ 1.0 Mpc`). The criteria were written after grading and used only to lower a tier: `N6`, `M5R`, `B4_2`, `B5C_04`, and `B6C_10` moved from Tier A to Tier B, and `B6C_01` from Tier A to Tier C, because none of their lobe peaks has a VLASS or FIRST component (`B6C_01` also fails the next check).
- **Lobe-neighbour check (`catalog/lobe_neighbour_check.csv`, `75` lobes):** a lobe is doubtful if it is not joined to the core at `3σ` and an unrelated radio source at least half as bright lies within `90"`. This puts `N12` and `B6C_01` in Tier C.
- **Published redshifts against DESI DR1 (`catalog/literature_redshift_check.csv`, `1,930` rows):** host redshifts and sizes of giant radio sources from five published catalogues, compared with DESI DR1 spectra (`scripts/literature_redshift_check.py`).
- **CatSouth redshifts (`catalog/catsouth_redshifts.csv`, `38` rows):** photometric redshifts of Fu et al. (2025) for `11` Table 1 and `8` Table 2 hosts, with sizes recomputed at those redshifts. The adopted redshifts are unchanged.
- **Aligned-pair control (`catalog/m_aligned_pairs_null.json`):** EMU pairs whose two lobes point along the source axis, compared with shifted cores (`scripts/aligned_pairs_null.py`).
- **Known systems recovered (`catalog/known_redetected.csv`, `2` rows):** `B4_7` (`2018arXiv180807178V`) and `B4_3` (Zhelenkova & Khoruzhenko 2026) were published by others and are not counted among the 38 candidates. Screening and cross-match files made before `B4_3` was moved still contain it, sometimes labelled `Table2`.
- **Excluded after the lobe-host check (`catalog/excluded_lobe_hosts.csv`, `4` rows):** `#1`, `#29`, `M12`, and `B5C_02` were among the 42 systems first selected, but the radio source at one or both of their lobes probably has a host of its own. `lobe_host_check.csv` lists the `172` radio peaks examined in the 42 systems. The same check moved `B5C_01` from Tier A to Tier C. Files made before this check (screening, cross-match, and measurement files) still contain the four systems.
- **Excluded sources (`catalog/holds_rejects_ledger.csv`, `58` rows):** Includes `B7A_04` (`CANDIDATE_HOLD_INTERLOPER`). Note `B7A_*` had `10` initially vetted systems (`8` retained in Table 2, `B7A_01` promoted to Table 1, `B7A_04` demoted).
- **Supplementary sample (`supplementary_sample/` in the archive, `scripts/wide_search/` in the repository):** seven further candidates (`D_sep = 0.71–0.93 Mpc`, `z = 0.727–1.267`) from EMU fields outside the area of the main search, with DESI DR1 redshifts. They are listed separately and are not among the 38 candidates. The search finds `19` pairs with `D_sep ≥ 0.7 Mpc`, against `3.5 ± 1.9` for shifted cores; a relaxed version brings the total to `32`, against `6.7 ± 2.7`. The contamination of the seven selected sources has not been measured.

## Standalone Verification & Reproducibility

From inside an unpacked `zenodo_v1/` archive directory:

```bash
python scripts/verify_zenodo.py
```

`verify_zenodo.py` checks `SHA256SUMS.txt` byte-for-byte, CSV/JSON counts (`25 + 13 = 38`), tier counts (`9/22/7`), the Tier A criteria, the four excluded systems, `CITATION.cff` parity, `host_sep_arcsec` (`25/25`), Milliquas 1-decimal formatting (`10/10`), DESI distinct `TARGETID`s (`16`), `measurements_by_fits.csv` (`56` rows, `B3_11` split), Track C null totals (`93/60/343/804`, total `1,300`), the supplementary sample (`7` rows), and—when `astropy` / `numpy` are installed—*Planck* 2018 `LAS -> D` conversions (`33` rows, `≤0.001 Mpc`) and `track_c_realizations.npz`.

To reproduce Track C core/group/pair counts from scratch with `scripts/reproduce_track_c.py`:

```bash
python scripts/reproduce_track_c.py --cache-dir /path/to/inputs
```

To regenerate `m_trackc_null_stress.json` (shifted-core rings, leave-one-SBID-out, SBID bootstrap; about one minute on 16 cores):

```bash
python scripts/reproduce_track_c_rings.py --cache-dir /path/to/inputs --out-json m_trackc_null_stress.json
```

The same script with `--edge-rule area --out-json m_trackc_null_area_footprint.json` repeats the rings with a footprint defined by component density within 10 arcmin instead of a component within 120 arcsec.

To regenerate the injection-recovery tables (seconds):

```bash
python scripts/reproduce_injection_recovery.py --cache-dir /path/to/inputs --out-dir .
```

To repeat the measurements, Table 8, and Figure 11 of the supplementary sample (needs numpy, scipy, astropy, matplotlib, and Pillow; under a minute):

```bash
python scripts/wide_search/make_desi_sample.py      # repository
python supplementary_sample/make_desi_sample.py     # archive package
```

To repeat the lobe-host check (queries VizieR; five pilot-search images are not in the repository):

```bash
python scripts/lobe_host_check.py --pilot-fits DIR --out-csv lobe_host_check.csv
```

In the repository, `scripts/make_pasa_figures.py` redraws Figures 1–10 and 12 (it also needs the external image cutouts), and `scripts/build_zenodo_v1.py` builds the archive package.

**External large inputs not bundled inside the archive:** `emu79_dedup.npz` (deduplicated from 79 public ASKAP EMU Selavy XML catalogs downloaded from CASDA, `1,631,782` components, `Dec ∈ [-44.5°, +2.6°]`) and `zcat_master.npz` (compiled from public SDSS DR16/DR17, 6dFGS DR3, 2QZ/6QZ, 2dFGRS, and Milliquas v7.2/v8 tables, `634,679` rows / `533,207` spectroscopic). Raw ASKAP FITS cutouts and measurement scripts for the candidates are likewise external; the cutouts and scripts for the supplementary sample are included, but its merged EMU component and DESI redshift tables are not.

## Names used in the paper

File and column names keep their working labels. In the paper, `Track C` is the EMU core-lobe search, `Track A` the RACS-mid host-based search, `Track B` the GLEAM-X diffuse-emission search, `Phase4_v2` the pilot search, `perp90` the 90-degree rotation, `HOLD_INTERLOPER` a probable interloper, and `1i/2i/3i` the number of `3σ` islands.

## Verification Status Summary (Completed vs. Open)

1. **Completed checks:**
   - **DESI DR1 per-HEALPix (`desi_dr1_all_15_1d_summary.json`):** `54` files, `18` Redrock rows corresponding to **`16` distinct `TARGETID`s** (`#31` and `B6C_10` repeat across dark/bright programs); `8` direct matches to current Table 1 hosts (10 before the lobe-host check) satisfy `r ≤ 2.5"` and `ZWARN=0`. Filename `desi_dr1_all_15_1d_summary.json` is retained for path compatibility.
   - **SDSS DR16/DR17 1D FITS & `SpecObj`:** Catalog spectroscopic entries available for `25/25` Table 1 hosts (`N12` 1D FITS hit transient SSL EOF).
   - **VizieR CfA 11-catalog lobe/core screen (`lobe_screening_results.csv`):** `594/594` completed queries (`46` lobe + `8` core-offset positions).
   - **Archival SIMBAD relational search (`simbad_relational_audit.json`, `simbad_relational_papers.csv`):** Offline `2026-10-28` snapshot (`22,163,492` rows) links `120` searched positions to `950` reference rows (`139` distinct bibcodes) and recovers `[BPM2022] J0340-3113` (`2.09"`). Live SIMBAD TAP, CDS X-Match, and TAPVizieR failed during testing (`SERVICE_ERROR`, not zero matches). Negative matches do not establish novelty.
   - **Parsec-to-megaparsec VLBI jet checks (`gaia_dr3_and_b7a09_vlbi.json`):** `B7A_09` (`ICRF J025323.6-120028`) `PA_VLBI = 153°±3°` (`Plavin+2022`) aligns in projection with VLASS `PA(C->S) = 153.73°` (`|ΔPA| = 0.73°`, all 4 pairs `0.08°–4.41°`, `D_peak ≥ 0.898 Mpc` across `z = 0.758, 1.3, 2.686`). `B7A_13` (`8 GHz`, `PA_VLBI = 153°±5°`) is misaligned by `62.7°` from its `1i` ASKAP axis (`90.31°`).
   - **Full LaTeX e-print cross-match (`arxiv_full_tex_xmatch.json`, `arxiv_2025_2026_xmatch.json`):** Parsed 5 complete arXiv LaTeX tarballs (`2006.07219` recovers `J034021.6-311352` at `2.09"`; `2612.18340` [Rasakanya et al. 2026], `2504.07314`, `2611.13185` [Manik et al. 2026: abstract reports `2,333` GRGs; HTML parser extracted `2,334` J-name tokens], and `2508.00585` [Zhelenkova & Khoruzhenko 2025] yield `0` hits within search radii). For `2508.00585` only the `28` coordinates printed in the text were checked, not its full list of `197` giants.
   - **NVGRC cross-match (`nvgrc_crossmatch.csv`):** Proctor (2016, VizieR `J/ApJS/224/18`, `1,616` entries, CfA mirror, 2026-12-22) lists `B4_3` (`J043956.9-112205`, `11.2"`) and `B7A_13` (`J213535.1-182219`, `6.2"`) as giant radio source candidates; no other system matches within `120"`. Zhelenkova & Khoruzhenko (2026, STP 12(2), 89) list `B4_3` among 187 confirmed giant radio sources (`https://www.sao.ru/hq/zhe/ProctorGRSres.txt`, host `0.3"` away, `z_phot = 0.508`), so it is an independent recovery of a published source and is listed in `known_redetected.csv`; no other candidate matches that table. `B7A_13` is a prior candidate. `radio_ra/dec` of `B7A_04` and `B4_7` in this file come from their rounded names.
   - **Bent-tail catalogue cross-match:** Lao et al. (2025, ApJS 276, 46; `4,876` sources) list the central source of `#29` (now excluded) as a bent-tail radio galaxy of `50"`. No other system matches within `120"`.
   - **TGSS giant-source cross-match (`tgss_giant_crossmatch.csv`):** Lao et al. (2026, ApJS 286, 14; `5,595` candidates) list `J034021.6-311352`, `B4_5`, `B4_6R`, `B7A_09`, and `B7A_12` as giant radio source candidates, so these five Table 2 systems are prior candidates; the list also contains `B4_3` and `B4_7`. For `B7A_12` the radio source is the same, but the host adopted there is a Galactic star (Gaia DR3 parallax `1.067±0.020` mas). No other system matches within `120"`. Bhukta et al. (2024, `34` sources) and Manik et al. (2025, `369` extended radio quasars with listed positions, `53` of them giant) give no match.
   - **Gaia DR3 `I/356/qsocand` check:** `3` matched Table 1 objects have `P_QSO ≥ 0.70` (plus `B3_11` at `0.697`), agreeing within `|Δz| = 0.007–0.014`. `8/10` Table 2 matches have `z_gaia` estimates; substituting these at fixed angular extent keeps all `8 ≥ 0.7496 Mpc` (`B4_6R` `z=0.535`, `B7A_17` `z=0.493`, `B7A_18` `z=0.300` flagged for redshift discrepancy).
   - **Track C null models (`track_c_shifted_core_audit.json`, `m_trackc_null_stress.json`):** Real `[93, 60, 343, 804]` (`1,300`); shifted-core `100×` MC `[13.86, 48.53, 348.05, 779.96]` (`1,190.4`, `91.6%` pre-vetting random expectation); azimuth-shuffle `100×` MC `[57.89, 92.55, 480.85, 1084.30]` (`1,715.59`); `perp90` `[72, 62, 341, 790]` (`1,265`; the `r ≤ 260"` core-lobe limit is reapplied after rotation; earlier `[71, 62, 338, 1207]` omitted it). Ring test (`5'-10'`, `10'-20'`, `20'-30'`; `300×` MC each): `60"-120"` excess `6.13–6.30×`; leave-one-SBID-out `5.922–6.263×`; bootstrap median `6.137×` (95% CI `5.060–7.316×`). Ring shifts are confined to the RA/Dec bounding box of the core's SBID (`5'` margin), an approximation because the script behind the archived `100×` run is no longer available. Selected pair separations of the 19 retained Track C systems: `5` in `60"-120"`, `6` in `120"-180"`, `8` above `180"` (`trackc_selected_pairs_23.csv` also lists the four excluded ones; component separation, not contour `LAS`).
   - **Known-GRG recall (`j_known_grg_recall_detail.csv`, `j_known_grg_recall_summary.json`):** `9/62` overall. `35/62` have only photometric published redshifts and cannot enter the spectroscopic Track C sample; `9/27` of the rest, `9/20` with a redshift-index entry within `3"`, `9/11` with an eligible EMU core.
   - **Injection-recovery (`n_injection_recovery.csv`, `n_injection_summary.json`):** `720/1,000` in the FR-II ensemble. Selection limits use a `1e-6` tolerance, so noiseless pairs placed exactly at a limit are no longer lost to floating-point rounding.
   - **NASA ADS/SciX full-text screening (`ads_fulltext_45_summary.csv`):** `45/45` completed queries (`B4_7` recovered, `0` GRG discovery hits; a name search, which missed the NVGRC and Lao et al. 2026 entries).
   - **50/50 FITS RMS/connectivity check (`fits_rms_connectivity_50.csv`)** and **16 FITS masks (`masks/`)**.
   - **Supplementary sample (`xcat3.json`, `null_union.json`):** `10` of the `32` pairs are in published giant-source catalogues. None of the `32` matches Ramdhanie et al. (2023), Norris et al. (2025), or Koribalski (2026). One pair that met the first selection, `J093027-073004`, was removed because its southern lobe peaks `0.8"` from another galaxy.
2. **Open / Future Work:**
   - False-positive rate of the supplementary selection, by applying the same criteria to shifted cores.
   - Live SIMBAD TAP final re-check upon CDS restoration.
   - Deeper high-resolution radio imaging for `B3_4`, `B3_11`, `B5C_01`, and the eastern lobe of `B6C_01` (`FITS_P2`, `190"` from the host, is outside the measured source).
   - Optical spectroscopy for `B7A_07`, `B7A_17`, `B4_6R`, and the object at the `B5C_01` south lobe.
   - Blind second-human Cohen's `κ` classification.
   - `N12` 1D SDSS FITS retry.
   - Zenodo archive: [doi:10.5281/zenodo.25538120](https://doi.org/10.5281/zenodo.25538120).

## Data Interpretation & Provenance

- Use `table1_zspec_grgs.csv` and `table2_zphot_candidates.csv` (or `paper1_master_grg_catalog.json`) for current 38-system membership.
- `measurements_by_fits.csv` (`56` rows) and `corridor_stress_40.csv` preserve historical selections labeled by `catalog_status`/`role`: `B3_11` legacy outer-pair (`1.684–1.738 Mpc`) is `historical_superseded` (active Table 1 row is the inner `E-W` pair at `0.747–1.136 Mpc`); `B7A_04` is `demoted_hold`; `B7A_01` is promoted to `Table1`; `table1_zspec_grgs.csv` unifies `host_sep_arcsec` (`radio_ra/dec` to `host_ra/dec`) while preserving prior logged values in `host_sep_legacy_logged_arcsec`.

## ASKAP / CASDA Acknowledgment

This scientific work uses data obtained from Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory. I acknowledge the Wajarri Yamaji People as the Traditional Owners and native title holders of the Observatory site. CSIRO's ASKAP radio telescope is part of the Australia Telescope National Facility (https://ror.org/05qajvd42). Operation of ASKAP is funded by the Australian Government with support from the National Collaborative Research Infrastructure Strategy. ASKAP uses the resources of the Pawsey Supercomputing Research Centre. Establishment of ASKAP, Inyarrimanha Ilgari Bundara, the CSIRO Murchison Radio-astronomy Observatory and the Pawsey Supercomputing Research Centre are initiatives of the Australian Government, with support from the Government of Western Australia and the Science and Industry Endowment Fund.
