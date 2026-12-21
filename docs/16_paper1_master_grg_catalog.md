# Paper #1 Master GRG/GRQ Catalog (v1.6 — Integrity & Provenance Synced)

- **Updated (UTC):** `2026-12-21T11:06:36.754605+00:00`
- **Catalog version:** `v1.6` (replaces earlier v1.0–v1.2 drafts; synced from `results/phase5/paper1_master_grg_catalog.json`)
- **Author:** Tan Hung Nguyen (ORCID `0009-0005-7802-7881`), Department of Physics, International University, VNU-HCMC
- **Counts:** `Table 1 (z_spec) = 28`, `Table 2 (z_phot) = 16`, `Total = 44` candidate systems; `1` prior GRG excluded (`B4_7`); `53` processing ledger entries (`25` rejections, `20` holds, `5` downgrades, `3` all-NaN retries).
- **Key v1.2/v1.6 updates:**
  - All 5 formerly edge-clipped cutouts (`M11`, `M1` [FLASH+RACS-mid], `B4_2`, `B4_3`) replaced with centered `12'-14'` CASDA cutouts (`edge3=edge5=False`, corridor ΔD ≤ 0.004 Mpc; uncapped 8-conn `3σ` extents logged in `edge4_wide_remeasure.json`).
  - Honest `arXiv API` JSON provenance across all 44 rows: **`44/44 OK_LOGGED`** (`0 HTTP_429`, `0 unlogged`; 15-source retry logged at `casda_p5_arxiv15_retry.json`, `2026-12-21T11:16:49Z`, all `HTTP 200`, `total=0`; coordinate-string search only). `B3_14` corrected to `OK (retried)` from `casda_p5_b3b4_arxiv_retry.json`.
  - Populated missing `z_src` (`MQ_PHOT:R/RX/qR`) for all 10 `B7A_*` Table 2 rows from `casda_p5_b7_measurements.json` (no fabricated `±σ_z` where Milliquas v8 reports none).
  - Replaced overstated prose with cautious scientific wording across all notes and tables.
  - Retained prior `v1.1` fix: `J234258.7-292203` `z_spec = 0.8157` (`2QZ QUALBEST=11`, correcting earlier `0.964` typo).

- **Live `NED TAP` (`120"` cone, `TOP 50`):** **`44/44 OK`, `0` errors** (`casda_p5_ned_tap_44.json`, `2026-12-21T11:37:52Z`): `|z_NED - z_cat| > 0.02`: **`0`**; `0` `PKS/3C/4C/MRC/GRG` named objects; `2` `PMN` radio-catalog entries (`PMN J0344-0154` at `65.1"` near `#31`, `PMN J2135-1822` at `38.7"` near `B7A_13`); `12` fields contain an object with `n_crosref >= 8` (highest: `B3_14` `ref=35`, `B3_11` `ref=34`).
- **Offline `SIMBAD` snapshot audit (`SNAPSHOT_ONLY`, `44/44`, `220/220` check PASS):** `phanerozoic/SIMBAD` Parquet (`22,163,492` rows, collected from CfA `2026-10-28`, CDS data through `2026-10-14`, SHA-256 `320f22bd...`). Nearby-object counts: `21/44` (`2"`), `23/44` (`5"`), `24/44` (`10"`), `27/44` (`30"`), `38/44` (`120"`). **Key findings:** (a) **`J034021.6-311352`** matches **`[BPM2022] J0340-3113`** at `2.087"` (Bhukta, Pal & Mondal 2022, `MNRAS 512, 4308`, `DOI:10.1093/mnras/stac447`, Table 1 row 10a; X-shaped candidate, `z`/`D` blank — keep in Table 2 with citation!); (b) **`B4_1 J021240-0839`** `DR12 z=3.316317` **superseded** by `DR16Q VI z=0.880` / `DR16 pipe z=0.88570±0.00028` + `GALEX AIS NUV=21.52±0.23` (`4.7σ`) & `u_0-g_0=+0.63` (`b4_1_redshift_audit.json`; raw 1D FITS visual check still recommended); (c) `J234258.7-292203` snapshot `z=0.817` corroborates corrected 2QZ `z=0.8157`; (d) `B4_5` (`1.4847`) & `B7A_19` (`1.2845`) match `Gaia DR3` QSO redshifts (`qual=D, s`); (e) `#29` is near redMaPPer cluster `[RRB2014] RM J215915.6-021125.4` (`ClG`, `z_phot=0.3404`; retain host `z_spec=0.3057`). Status: `SIMBAD LIVE TAP: SERVICE_ERROR`, `SIMBAD OFFLINE: SNAPSHOT_ONLY`, `NOVELTY: PARTIAL (final live recheck required)`.
- **Open gates:** `SIMBAD TAP` = `SERVICE_ERROR` (`2026-12-21`: CDS 404, USTRASBG 404, CfA timeout, IDIA timeout; `casda_p5_simbad_tap_44.json`); independent automated full-text `ADS/SciX` = `UNCHECKED`; `arXiv` gaps (`3 HTTP_429 + 12 unlogged`); explicit measurement masks for `#3`, `#18`, `B3_11`.
- **Track C summary (`23,060` cores, `10,982` groups, seed `20261220`):** `60"-120"` bin `93` vs `55.75±7.61` (`1.67x`; parametric `p_Pois=3.2e-06`, empirical permutation floor `p_perm >= 1/21 = 0.0476` for 20 MC draws).

## Table 1 — Candidate Systems with Spectroscopic Host Redshifts (`z_spec`, N = 28)

| # | Name | Batch | `z_spec` | `D_proj` (Mpc) | Islands | Survey / Tile | `arXiv` JSON | Ref | Notes |
| ---: | :--- | :--- | ---: | :--- | :---: | :--- | :--- | :--- | :--- |
| 1 | `J234258.7-292203` | `Phase4_v2` | `0.8157` | `1.262-1.308` | `1i` | `FLASH SB81017 / RACS / GLEAM-X` | `OK_LOGGED` | `RNAAS #1` | CORRECTED from typo z=0.964 -> 2QZ Z_BEST=0.8157 (1i on FLASH SB81017); α_SW=-0.82, α_NE=-0.98 (4.9σ), Mg II 20.2σ |
| 2 | `J023435.8-380015` | `Phase4_v2` | `1.423` | `1.556-1.573` | `2i` | `EMU SB74400` | `OK_LOGGED` | `RNAAS #2` | C III] 9.0σ, Mg II 10.3σ; 2i inside r≤96" aperture (PA 22°); blind re-detected in Track C |
| 3 | `J000416.7-290235` | `Phase4_v2` | `0.5584` | `0.841-0.944` | `2i` | `RACS (low2/mid/high)` | `OK_LOGGED` | `RNAAS #4` | 6dFGS QSO q=4 (Milliquas z=0.553); multi-band RACS 0.841-0.944 Mpc; do not claim definitive backflow bridge |
| 4 | `#1 J213644-0027` | `Phase5_B1` | `1.83` | `1.796-1.875` | `2i` | `EMU SB64905` | `OK_LOGGED` | `NED=3,arX=0` | L1/L2 cleared in 45" zoom; lateral min=-13.8σ (use 5σ=1.796 Mpc) |
| 5 | `#31 J034443-0155` | `Phase5_B1` | `0.942` | `1.796-1.817` | `3i` | `FLASH SB51441` | `OK_LOGGED` | `NED=10,arX=0` | N peak cleared in 45" zoom |
| 6 | `#12 J000312-0701` | `Phase5_B1` | `0.6792` | `1.376-1.434` | `1i` | `EMU SB54097` | `OK_LOGGED` | `NED=4,arX=0` | 1i winged/L-shaped S-W/SW |
| 7 | `#7 J000338-0211` | `Phase5_B1` | `0.793` | `1.217-1.246` | `1i` | `EMU SB54097` | `OK_LOGGED` | `NED=2,arX=0` | 1i unbroken |
| 8 | `#3 J021152-2922` | `Phase5_B1` | `1.0539` | `1.102-1.132` | `1i` | `EMU SB50423` | `OK_LOGGED` | `NED=15,arX=0` | 1i unbroken, min=-3.0σ; mask-sensitive LAS (133.0" core-only at 5σ vs 157.1" w/ branch) |
| 9 | `#29 J215915-0211` | `Phase5_B1` | `0.3057` | `1.050-1.068` | `2i` | `EMU SB51562` | `OK_LOGGED` | `NED=5,arX=0` | 2i |
| 10 | `#13 J023749-0314` | `Phase5_B1` | `0.3713` | `0.922-0.935` | `1i` | `EMU SB55326` | `OK_LOGGED` | `NED=3,arX=0` | 1i; caveat: soft galaxy r≈3.6" inside L1; JSON flag: P2 4.71" from SDSS QSO z=2.54731 (detached at 5σ; core+S=0.922 Mpc) |
| 11 | `M11 J215947-0048` | `Phase5_B2` | `0.7376` | `2.557-2.632` | `3i` | `EMU SB83885` | `OK_LOGGED` | `arX=0` | 459σ core; no apparent opt/IR counterpart on L1/L2; caveat: inner N knot sits on 3-4 faint warm galaxies; wide 12' cutout edge-free (rms=50.8uJy; uncapped anc 3s=374.5"/2.811 Mpc) |
| 12 | `M12 J002909-0404` | `Phase5_B2` | `1.918` | `2.310-2.329` | `3i` | `EMU SB62618` | `OK_LOGGED` | `arX=0` | 12.2σ core; bright mid-IR L1 + inward-tailed teardrop L2; no apparent counterpart |
| 13 | `M1 J004059-0651` | `Phase5_B2` | `0.351` | `1.929-1.929` | `1i` | `FLASH SB63446` | `OK_LOGGED` | `arX=0` | 1i unbroken (FLASH UNCERTAIN flag; RACS-mid SB72567 wide 14' confirms 1.906 Mpc 2i, edge-free); 45" zoom clears L1/L2; wide 14' cutout edge-free (rms=77.8uJy; uncapped anc 3s=430.1"/2.196 Mpc) |
| 14 | `N12 J015029-0245` | `Phase5_B2` | `0.8135` | `1.696-1.751` | `3i` | `EMU SB77346` | `OK_LOGGED` | `NED=1,arX=0` | 9.8σ core; aligned teardrop L1/L2; no apparent counterpart |
| 15 | `#18 J39.76-8.28` | `Phase5_B2` | `0.4841` | `1.214-1.264` | `1i` | `EMU SB74272` | `OK_LOGGED` | `arX=0 (retried 2026-12-21 HTTP 200)` | 1i S-/Z-bent giant; 111σ core; mask-sensitive LAS; JSON flag: P1 1.45" from QSO z=0.60587 on separate island (>80" off main) |
| 16 | `N6 J020702-2718` | `Phase5_B2` | `0.2087` | `1.074-1.099` | `3i` | `EMU SB50423` | `OK_LOGGED` | `arX=0` | 111σ core; mushroom N & crescent S lobes; no apparent counterpart |
| 17 | `M5R J050416-3428` | `Phase5_B3` | `0.3096` | `1.576-1.604` | `2i` | `EMU SB75060` | `OK_LOGGED` | `NED=0,arX=0` | 10' unclipped L1! 45" zoom clears L1; NE blob confirmed separate warm galaxy group |
| 18 | `B3_4 J021813-2829` | `Phase5_B3` | `0.894` | `2.038-2.088` | `3i` | `EMU SB50423` | `OK_LOGGED` | `NED=12,arX=0` | Huge horned/winged FR-II; 45" zoom clears C S-bulge (QSO 11" N); check ref=12 lit. |
| 19 | `B3_14 J010200-0921` | `Phase5_B3` | `1.2739` | `0.987-1.033` | `1i` | `EMU SB62584` | `OK_LOGGED` | `NED=35,arX=0 (retried OK)` | 1i (3σ) well-resolved FR-II, no apparent opt/IR counterpart on L1/L2; check ref=35 lit. & arXiv |
| 20 | `B3_11 J024505-0842` | `Phase5_B3` | `1.2384` | `0.746-1.130` | `1i` | `EMU SB90028` | `OK_LOGGED` | `NED=34,arX=0` | INNER 1i triple ONLY (detached E edge dot excluded: 5σ=87.2", 3σ=132.1", 1097 px); check ref=34 lit. |
| 21 | `B4_1 J021240-0839` | `Phase5_B4` | `0.8858` | `1.005-1.038` | `2i` | `EMU SB59253` | `OK_LOGGED` | `NED=7,arX=0 (retried 2026-12-21 HTTP 200)` | NEDz=0.8858(SLS); well-resolved FR-II, no apparent opt/IR counterpart on L1/L2; check arXiv |
| 22 | `B4_2 J011012-0310` | `Phase5_B4` | `0.2084` | `0.942-0.947` | `1i` | `EMU SB85722` | `OK_LOGGED` | `NED=12,arX=0 (1 unrelated astro-ph hit cleared)` | NEDz=0.2084(SLS); 1i at both 3σ/5σ well-resolved FR-II, no apparent opt/IR counterpart on L1/L2; wide 12' cutout re-centered (32.9"->1.3") & edge-free (rms=40.3uJy; uncapped anc 3s=291.2"/1.025 Mpc) |
| 23 | `B5C_04 J024310-0304` | `Phase5_B5` | `0.4728` | `1.176-1.219` | `2i` | `EMU SB89704` | `OK_LOGGED` | `NED=6,VizGRG=0` | Well-resolved 2i FR-II; 186σ core bridged NW via jet to resolved L1 + SE teardrop L2; -3.6σ, no apparent counterpart |
| 24 | `B5C_02 J210806-0016` | `Phase5_B5` | `0.4923` | `1.047-1.078` | `2i` | `EMU SB51448` | `OK_LOGGED` | `NED=7,VizGRG=0` | Well-resolved 2i FR-II; 132σ core bridged SE into resolved lobe + elongated NW L1; -3.3σ, no apparent counterpart |
| 25 | `B5C_01 J021823-0819` | `Phase5_B5` | `0.5867` | `0.901-0.928` | `1i` | `EMU SB59253` | `OK_LOGGED` | `NED=5,VizGRG=0` | Well-resolved unbroken 1i FR-II; 109σ core bridged N to L2 & S through jet knot to L1; -3.2σ, no apparent counterpart |
| 26 | `B6C_06 J020318-0356` | `Phase5_B6` | `0.2931` | `1.329-1.358` | `1i` | `EMU SB65905` | `OK_LOGGED` | `ADS=0 matches (specified search),arX=0,VizieR=0` | 1i unbroken jetted FR-II; 102.3σ core @0.8", -4.8σ; no apparent optical counterpart |
| 27 | `B6C_10 J211135-0035` | `Phase5_B6` | `0.465` | `1.080-1.131` | `3i` | `EMU SB51448` | `OK_LOGGED` | `ADS=0 matches (specified search),arX=0,VizieR=0` | 3i symmetric 1:1 FR-II quasar; 1129.1σ core @1.2", -3.3σ; no apparent optical counterpart; threshold-dependent island count (2i at 3σ / 3i at 5σ in independent audit) |
| 28 | `B6C_01 J235053-0632` | `Phase5_B6` | `0.6854` | `1.856-1.896` | `3i` | `EMU SB62516` | `OK_LOGGED` | `ADS=0 matches (specified search),arX=0,VizieR=0` | 3i collimated ~60" WSW jet; 29.8σ core @0.8", -3.3σ; fast 45" peak hygiene zoom optional |

## Table 2 — Candidate Systems with Photometric / Estimated Redshifts (`z_phot`, N = 16)

*(Strictly segregated from Table 1. Rows without `±σ_z` originate from Milliquas v8 photometric estimates that do not report individual uncertainties.)*

| # | Name | Batch | `z_phot` | `z_src` | `D_proj` (Mpc) | Islands | Survey / Tile | `arXiv` JSON | Ref | Notes |
| ---: | :--- | :--- | ---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| 1 | `J034021.6-311352` | `Phase4_v2` | `0.336±0.027` | `Duncan22` | `0.885-0.907` | `1i` | `EMU` | `OK_LOGGED` | `RNAAS #3` | X-shaped GRG (wing 159.7") |
| 2 | `J003132.1-201021` | `Phase4_v2` | `0.694±0.065` | `SDSS DR16 (z_phot=0.6936±0.0647)` | `0.867-1.092` | `1i` | `RACS/EMU` | `OK_LOGGED` | `RNAAS #5` | Cand. GRG; core peak 9.85" off aperture center |
| 3 | `B4_3 J043956-1122` | `Phase5_B4` | `0.508±0.088` | `D22(=MQ0.50)` | `1.462-1.762 (1σ D22) / 1.615 (MQ)` | `1i` | `EMU SB75089` | `OK_LOGGED` | `NED=1,arX=0 (retried 2026-12-21 HTTP 200)` | #1 z_spec high-priority follow-up candidate; Unbroken 1i cocoon even at 5σ; no apparent opt/IR counterpart on L1/L2; wide 12' cutout re-centered (29.5"->2.0") & edge-free (rms=39.0uJy; uncapped anc 3s=292.9"/1.858 Mpc D22) |
| 4 | `B4_4 J053301-0912` | `Phase5_B4` | `0.300` | `MQ_PHOT` | `1.336-1.353` | `2i` | `EMU SB73185` | `OK_LOGGED` | `NED=1,arX=0 (retried OK)` | #2 z_spec high-priority follow-up candidate; Unclipped 6.5' EMU SB73185 2i FR-II; 61σ core, bright N jet, no apparent opt/IR counterpart on L1/L2; uses B4_4R cutout in b5 |
| 5 | `B4_5 J022133-1357` | `Phase5_B4` | `1.396±0.289` | `D22(=MQ1.30)` | `1.099-1.135 (1σ D22) / 1.124 (MQ)` | `1i` | `FLASH SB45835` | `OK_LOGGED` | `NED=2,arX=0 (retried OK)` | 1i (3σ) / 2i (5σ) well-resolved FR-II; Gaia R2 z=1.480; no apparent opt/IR counterpart on L1/L2 |
| 6 | `B4_6R J015516-1448` | `Phase5_B5` | `1.800` | `MQ_PHOT` | `0.997-1.012` | `3i` | `RACS-mid SB75519` | `OK_LOGGED` | `VizGRG=0` | RACS-mid SB75519 (replaces all-NaN FLASH SB63397); symmetric N-S FR-II triple, 29σ core, -3.6σ, no apparent opt/IR counterpart on L1/L2 |
| 7 | `B7A_04 J234413-1117` | `Phase5_B7` | `2.3` | `MQ_PHOT:R` | `1.833-1.867` | `3i` | `FLASH_410` | `OK_LOGGED` | `SciX=0 matches (specified search) (2012MNRAS.420..878K RA-only), arX=0, unWISE=PASS` | 3i inward-cupped FR-II, no apparent DR10/unWISE counterpart; finite_frac=68.1% |
| 8 | `B7A_17 J053116-2405` | `Phase5_B7` | `1.8` | `MQ_PHOT:RX` | `1.665-1.697` | `2i` | `WALLABY_0542-21A` | `OK_LOGGED` | `SciX=0 matches (specified search) (2015MNRAS.454.1468K LMC RA-only), arX=0, unWISE=PASS` | 2i core-bridged FR-II, no apparent DR10/unWISE counterpart |
| 9 | `B7A_07 J011348-0510` | `Phase5_B7` | `1.0` | `MQ_PHOT:qR` | `2.339-2.406` | `3i` | `EMU_0104-04B` | `OK_LOGGED` | `SciX=0 matches (specified search) (pair/prox 0 hits; 2006A&A CV star; LoTSS-DR3 N sky), arX=0, unWISE=PASS` | 3i elongated L1 + double-peaked L2, no apparent DR10/unWISE counterpart |
| 10 | `B7A_18 J212553-3108` | `Phase5_B7` | `1.0` | `MQ_PHOT:qR` | `2.561-2.609` | `3i` | `FLASH_296` | `OK_LOGGED` | `SciX=0 matches (specified search) (2009MNRAS.394.2197B 0 hits), arX=0, unWISE=PASS` | 3i twin backflow FR-II, fast 45" check on E star |
| 11 | `B7A_19 J214848-3715` | `Phase5_B7` | `1.3` | `MQ_PHOT:qR` | `2.010-2.127` | `3i` | `EMU_2149-37` | `OK_LOGGED` | `SciX=0 matches (specified search) (GCN 41608 GW list only), arX=0 (retried OK), unWISE=PASS` | 3i symmetric FR-II, 360.5σ core, no apparent DR10/unWISE counterpart |
| 12 | `B7A_09 J025323-1200` | `Phase5_B7` | `1.3` | `MQ_PHOT:qR` | `1.387-1.404` | `1i` | `EMU_0251-09A` | `OK_LOGGED` | `SciX=0 matches (specified search) (numeric collisions only), arX=0 (retried OK), unWISE=PASS` | 1i unbroken FR-II, 537.2σ core, no apparent DR10/unWISE counterpart |
| 13 | `B7A_13 J213535-1822` | `Phase5_B7` | `0.4` | `MQ_PHOT:qR` | `1.281-1.306` | `1i` | `RACS_2133-18` | `OK_LOGGED` | `SciX=0 matches (specified search) (PASA 43 e136 compact HI search, non-GRG), arX=0 (retried OK), unWISE=PASS` | 1i unbroken FR-II, no apparent DR10/unWISE counterpart |
| 14 | `B7A_08 J014920-1135` | `Phase5_B7` | `0.6` | `MQ_PHOT:qR` | `0.998-1.011` | `3i` | `RACS_0138-14` | `OK_LOGGED` | `SciX=0 matches (specified search) (0 hits), arX=0 (retried OK), unWISE=PASS` | 3i shallow RACS-mid matching NVSS double, no apparent DR10/unWISE counterpart |
| 15 | `B7A_01 J223259-0200` | `Phase5_B7` | `1.7` | `MQ_PHOT:qR` | `1.632-1.654` | `3i` | `EMU_2234+00A` | `OK_LOGGED` | `SciX=0 matches (specified search) (HDF-S Dec=-60.5° collision), arX=0 (retried OK), unWISE=PASS` | 3i inward-cupped FR-II, no apparent DR10/unWISE counterpart |
| 16 | `B7A_12 J052546-1339` | `Phase5_B7` | `0.2` | `MQ_PHOT:qR` | `1.040-1.067` | `1i` | `WALLABY_0532-16A` | `OK_LOGGED` | `SciX=0 matches (specified search) (LMC Dec=-69° collisions), arX=0 (retried OK), unWISE=PASS` | 1i unbroken twin-plume giant (verify waist host), no apparent DR10/unWISE counterpart |

## Known Re-detected Prior GRG (Excluded, N = 1)

| Name | Batch | Status | `z` | `D_proj` (Mpc) | Prior Ref | Ref | Notes |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| `B4_7 J034208-0435` | `Phase5_B4` | `PRIOR_GRG` | `0.316±0.096*` | `0.821-1.262 (1σ D22) / 1.728 (MQ)` | Villarreal Hernández & Andernach (2018), 2018arXiv180807178V (LAS=3.28', z_phot=0.3, LLS=0.88 Mpc, 2RXS J034208.1-043539) | `arX=0 astro-ph FP (3 unrelated hits cleared)` | *CONFLICT z_D22=0.316 vs MQ=0.800 (still >0.7 Mpc even at z-1σ!); rms=466µJy, bottom kiss on L1, E spur hits warm gal |

## Processing Ledger (Holds, Rejections, Downgrades, NaN Retries; N = 53)

| Name | Batch | Status | `z` | `D_proj` (Mpc) | Notes |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `#24 J000534-0653` | `Phase5_B1` | `REJECT` | `0.5144` | `n/a` | SB53313 all-NaN + bright golden elliptical coincident on L1 |
| `N1 J212718-0138` | `Phase5_B2` | `CANDIDATE_HOLD` | `0.5494` | `2.921-2.961` | Severe -23.6σ ripples + 2 bright optical objects inside L1 magenta contour (r<=14"); no bridge |
| `#16 J223547-0138` | `Phase5_B2` | `CANDIDATE_HOLD` | `2.6220` | `1.465-1.510` | 45" zoom caught optical dots at r=4.5" (L1) & r=3.6" (L2); lean REJECT |
| `M15 J224043-0203` | `Phase5_B2` | `REJECT` | `0.4085` | `2.158-2.164` | Chance trio (skewed peanut L2, circular L1, -7.4σ ripples) |
| `B3_3 J235211-0528` | `Phase5_B3` | `CANDIDATE_HOLD` | `0.5120` | `1.480-1.504` | 45" zoom caught compact orange-red galaxy group RIGHT across L2 peak (r=2.8"/4"); needs VLASS/α |
| `B3_13 J005505-0245` | `Phase5_B3` | `CANDIDATE_HOLD` | `3.3930` | `0.946-0.980` | QSO core confirmed & L1 (7.1σ) dark sky, but 19:1 asymmetry unbridged; needs unWISE/VHS + α + z_spec verify |
| `B3_12 J022556-0443` | `Phase5_B3` | `CANDIDATE_HOLD` | `0.6780` | `1.451-1.463` | L1 dark sky in 45" zoom, but 2.5:1 asymmetry + unresolved L1; check ref=12 + VLASS/α |
| `B3_1 J015212-0300` | `Phase5_B3` | `CANDIDATE_HOLD` | `0.8990` | `1.804-1.920` | Confused field; foreground spiral sits on inner-W knot |
| `B3_8 J023759-0342` | `Phase5_B3` | `CANDIDATE_HOLD` | `0.3210` | `1.002-1.019` | Unbridged circular dots (~10-15° bend); lean REJECT |
| `B3_9 J211102-0009` | `Phase5_B3` | `CANDIDATE_HOLD` | `0.6650` | `1.299-1.323` | Weak C with 45°-misaligned tail; mixed lobes |
| `B3_10 J011710-0605` | `Phase5_B3` | `CANDIDATE_HOLD` | `1.0830` | `1.583-1.605` | Unbridged circular dots; lean REJECT |
| `B3_2 J235339-0255` | `Phase5_B3` | `REJECT` | `1.0210` | `1.842-1.894` | Chance trio (circular unbridged dots) |
| `B3_5 J040354-3034` | `Phase5_B3` | `REJECT` | `0.5390` | `1.583-1.603` | Messy cluster field + compact dots |
| `B3_6 J023955-0302` | `Phase5_B3` | `REJECT` | `0.5620` | `1.771-1.791` | Corner edge interloper L1 (C+L2 smaller) |
| `B4_6 J015516-1448` | `Phase5_B4` | `RETRY_NAN` | `1.8000` | `0.000` | FLASH SB63397 all-NaN (0% finite) -> retry RACS-mid/alternate tile |
| `B5C_24 J214757-0102` | `Phase5_B5` | `CANDIDATE_HOLD` | `0.6855` | `1.866-1.919` | Weak 9σ core, unbridged circular N + double S blob; crowded field |
| `B5C_08 J022944-0337` | `Phase5_B5` | `CANDIDATE_HOLD` | `0.2944` | `1.012-1.026` | Confused field; warm galaxy inside far-NW contour; skewed SW/E oval |
| `B5C_09 J005842-3409` | `Phase5_B5` | `CANDIDATE_HOLD` | `1.525` | `1.877-1.909` | 39σ core, unbridged 2:1 asymmetry (circular L1 vs skewed L2); ref=14 |
| `B5C_19 J001954-0726` | `Phase5_B5` | `CANDIDATE_HOLD` | `0.4227` | `1.408-1.428` | 25σ core, unbridged circular N dot + oval S lobe; borderline REJECT |
| `B5C_10 J002339-0544` | `Phase5_B5` | `REJECT` | `0.931` | `1.916-1.925` | Messy multi-source field, unrelated E dot + edge-clipped W source |
| `B5C_15 J001341-0952` | `Phase5_B5` | `REJECT` | `0.6136` | `1.731-1.750` | Weak 14σ core, non-collinear field, bright blue spiral on W dot |
| `B5C_12 J215126-0050` | `Phase5_B5` | `REJECT` | `0.3831` | `1.231-1.251` | Weak 5σ core, circular unbridged dots across >80" voids |
| `B5C_07 J012521-2651` | `Phase5_B5` | `REJECT` | `0.245` | `0.830-0.838` | Weak 26σ core surrounded by bright unrelated E/ENE/W sources |
| `B5C_20 J022701-0646` | `Phase5_B5` | `REJECT` | `0.5086` | `1.537-1.794` | Weak 8σ core, messy unaligned field |
| `B5C_05 J221545-0214` | `Phase5_B5` | `REJECT` | `0.3746` | `1.046-1.068` | Weak 8σ core, unbridged dots + bright optical galaxy on L1 |
| `B6C_30 J005448-1014` | `Phase5_B6` | `REJECT` | `1.7432` | `2.279-2.310` | DOWNGRADED by 45" zoom: L1 N sits coincident on bright blue-white QSO/AGN with 12.9σ VLASS point core (C+L2 is ~0.5 Mpc only, NOT 2.28 Mpc) |
| `B6C_17 J001331-1009` | `Phase5_B6` | `CANDIDATE_HOLD` | `0.7595` | `1.710-1.731` | 137σ core, no apparent optical counterpart, slightly elongated L1/broad L2, unbridged ~90-120" voids; needs 45" zoom + VLASS/α |
| `B6C_14 J013403-0455` | `Phase5_B6` | `REJECT` | `0.4848` | `1.474-1.559` | DOWNGRADED by unWISE-neo7: L1 (32.7σ EMU, 4.8σ VLASS) sits coincident (r=0.0") on bright warm-orange mid-IR AGN interloper |
| `B6C_04 J002158-0233` | `Phase5_B6` | `CANDIDATE_HOLD` | `0.6777` | `1.914-2.013` | Razor perp=0.4", dark sky on elongated L1/L2, unbridged 19.9σ core + NNE double; needs 45" zoom + VLASS/α |
| `B6C_29 J002939-0538` | `Phase5_B6` | `REJECT` | `0.5365` | `1.690-1.730` | DOWNGRADED by unWISE-neo7: L2 (114.9σ EMU, 21.7σ VLASS) sits coincident (r=0.0") on bright warm-orange mid-IR AGN interloper |
| `B6C_24 J214930-0204` | `Phase5_B6` | `REJECT` | `0.5522` | `1.631-1.654` | Chance trio: unbridged circular 280σ core + circular L1 + bright unaligned field dots |
| `B6C_33 J212645-0813` | `Phase5_B6` | `REJECT` | `0.2146` | `0.977-0.987` | Optical interloper coincident inside L1 (bright white/blue object) + circular unbridged L2 |
| `B6C_25 J220656-0057` | `Phase5_B6` | `REJECT` | `0.5282` | `1.807-1.833` | Weak 6.1σ core, confused 3-source L2 clump, likely optical interloper inside L1 |
| `B6C_13 J220310-0846` | `Phase5_B6` | `REJECT` | `0.9217` | `1.484-1.643` | Messy 5i field, weak 15σ core, unbridged compact dots amid equally bright field sources |
| `B6C_09 J011212-0347` | `Phase5_B6` | `REJECT` | `0.5548` | `1.030-1.056` | Compact C+L2 pair (bright dot inside L2) + unrelated circular L1 + bright N field dots |
| `B6C_05 J214132-0025` | `Phase5_B6` | `REJECT` | `0.5421` | `1.703-1.821` | 32.9σ core real, but unbridged 4i with compact L1/L2 (L1 touches bright galaxy/pair) |
| `B6C_16 J214725-0125` | `Phase5_B6` | `REJECT` | `0.2256` | `0.863-0.890` | C+L2 is a ~0.36 Mpc bent WAT/NAT; L1 SE is an unrelated detached field dot |
| `B6C_23 J015305-0215` | `Phase5_B6` | `REJECT` | `0.5748` | `1.621-1.649` | Chaotic 5i field, weak 14σ core with adjacent WSW dot, circular unresolved L1/L2 |
| `B6C_07 J024403-0430` | `Phase5_B6` | `REJECT` | `0.5383` | `1.733-1.758` | Weak 5.4σ core + circular unresolved L1/L2 dots + 5i clutter across ~120" voids |
| `B7A_05 J010410-0215` | `Phase5_B7` | `REJECT` | `3.0964` | `1.756-1.787` | Strong evidence for projected interloper on L2: PKS 0101-025 (SDSS J010417.17-021538.5), independent z_spec=2.03184 radio-loud quasar (Milliquas v8, Gaia DR3 Plx=0.177±0.245 mas, M_i=-27.42, 470.9σ VLASS 14" double) vs HOST z_spec=3.0964! |
| `B6C_08 J213151-0030` | `Phase5_B7` | `REJECT` | `0.4941` | `0.893-0.928` | Weak 6.7σ core, circular unbridged L1, bright unWISE-neo7 + LS-DR10 galaxy/IR interloper on L2 |
| `B6C_11 J014654-3847` | `Phase5_B7` | `CANDIDATE_HOLD` | `2.27` | `1.692-1.958` | Confused 5i field, weak 14.3σ core, brighter unaligned dot between host & L2; lean REJECT unless α/VLASS connects |
| `B6C_12 J222935-0206` | `Phase5_B7` | `CANDIDATE_HOLD` | `0.4837` | `1.051-1.078` | 1047σ core @5.1", min=-17.4σ sidelobes, detached L1 dot with faint IR/optical dot in unWISE-neo7; needs 45" zoom |
| `B6C_15 J021731-0928` | `Phase5_B7` | `CANDIDATE_HOLD` | `0.6495` | `1.588-1.603` | Weak 7.3σ core, circular L1, resolved L2, bright unrelated SSE dot; lean REJECT unless α/VLASS confirms |
| `B7A_15 J041512-1515` | `Phase5_B7` | `CANDIDATE_HOLD` | `1.5` | `2.207-2.280` | z_phot=1.5, 545σ core, wild curved NW wing/double + min=-15.8σ artifacts; needs 45" zooms |
| `B7A_03 J230544-0437` | `Phase5_B7` | `CANDIDATE_HOLD` | `2.0` | `0.903-0.938` | z_phot=2.0, shallow noisy 516 µJy RACS-mid (7i, 5.6σ core); dark sky in DR10 & unWISE — pull deeper EMU |
| `B7A_02 J225811-1256` | `Phase5_B7` | `NAN_RETRY` | `0.6` | `0.000-0.000` | all-NaN (fin=0.0%) on WALLABY_2253-16A.SB88726 north edge |
| `B7A_16 J045310-2930` | `Phase5_B7` | `NAN_RETRY` | `1.0` | `0.000-0.000` | all-NaN (fin=0.0%) on EMU_0510-32.SB75060 |
| `#11 J020809-2803` | `Phase5_B1` | `CANDIDATE_HOLD_INTERLOPER` | `1.1638` | `1.459-1.495` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (84") SSW lobe peak sits r≈0-1" on small orange galaxy + clear unWISE IR peak; HOLD pending VLASS/spec-z |
| `#23 J024810-0352` | `Phase5_B1` | `CANDIDATE_HOLD_INTERLOPER` | `0.6119` | `1.424-1.474` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (45") NW lobe peak sits r=0.0" coincident on bright golden galaxy + bright unWISE IR source (plus faint orange+IR on P1 SE); HOLD pending VLASS/spec-z |
| `N8 J235240-0435` | `Phase5_B2` | `CANDIDATE_HOLD_INTERLOPER` | `1.899` | `2.254-2.281` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (84") NE (338σ) lobe peak sits r=0.0" coincident on bright golden-white elliptical + bright unWISE IR source; HOLD pending VLASS/spec-z |
| `M14 J011416-0327` | `Phase5_B2` | `CANDIDATE_HOLD_INTERLOPER` | `1.21` | `1.934-1.958` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P1 (76") SE (91σ) lobe peak sits r=0.0" coincident on inclined golden elliptical + bright unWISE IR source; HOLD pending VLASS/spec-z |
| `B5C_11 J222758-3537` | `Phase5_B5` | `CANDIDATE_HOLD_INTERLOPER` | `0.2342` | `1.112-1.145` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (62") NW lobe peak sits r=0.0" coincident on bright golden elliptical + bright unWISE IR source; verify spec-z/core mis-ID; HOLD |
