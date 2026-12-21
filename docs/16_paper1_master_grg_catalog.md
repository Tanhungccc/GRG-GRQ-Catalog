# Paper #1 Master GRG/GRQ Catalog (v10 — Wide-Cutout Verified v1.2)

- **Updated (UTC):** `2026-12-21T10:43:46.505210+00:00`
- **Total Paper #1 candidate systems:** **`44`** (**`28` with host `z_spec` [Table 1]** + **`16` with `z_phot` [Table 2]**)
- **Key v10/v1.2 update:** Re-extracted wider native CASDA cutouts (`12'×12'` / `14'×14'`) for all 4 previously edge-clipped sources (`M11`, `M1` FLASH+RACS-mid, `B4_2`, `B4_3`); all `5/5` are now `edge3=edge5=False` with `B4_2`/`B4_3` re-centered (`32.9"→1.3"`, `29.5"→2.0"`), corridor `ΔD ≤ 0.004 Mpc`, and uncapped anchored `3σ` extents documented in `results/phase5/edge4_wide_remeasure.json`.
- **Key v9/v1.1 fix:** Corrected `J234258.7-292203` redshift typo `0.964 -> 0.8157` (`2QZ Z_BEST=0.8157`, `QUALBEST=11`; `FLASH SB81017` `1i`), updated `J023435` (`2i`), `J000416` (`RACS`), `J003132` (`1i`), filled `z_type` for all Table 2 rows, cleared stale B7 `arX=429` flags (`0` hits verified on retry), and documented mask sensitivity (`#3, #18`) and JSON interloper flags (`#13, #18`).
- **Novelty caveat:** `0` hits within `120"` in 9 VizieR GRG/GRQ catalogs (`17,925` rows) + `arXiv API` `44/44` `0` hits + manual `SciX` checks, **but `SIMBAD TAP` remains down (`CDS 404 / CfA timeout`)** and independent full-text ADS search is still open.
- **Known GRGs re-detected (excluded):** **`1`** (`B4_7 J034208-0435`, `2018arXiv180807178V`).

## Table 1 — Spectroscopic-Redshift (`z_spec`) GRG/GRQ Candidates (`28` systems)

| # | Name | Batch | `z_spec` | `D_proj` (Mpc) | Islands | Survey | Key Notes |
|---:|---|---|---:|---|---|---|---|
| 1 | `J234258.7-292203` | `Phase4_v2` | `0.8157` | `1.262-1.308` | `1i` | `FLASH SB81017 / RACS / GLEAM-X` | CORRECTED from typo z=0.964 -> 2QZ Z_BEST=0.8157 (1i on FLASH SB81017); α_SW=-0.82, α_NE=-0.98 (4.9σ), Mg II 20.2σ |
| 2 | `J023435.8-380015` | `Phase4_v2` | `1.423` | `1.556-1.573` | `2i` | `EMU SB74400` | C III] 9.0σ, Mg II 10.3σ; 2i inside r≤96" aperture (PA 22°); blind re-detected in Track C |
| 3 | `J000416.7-290235` | `Phase4_v2` | `0.5584` | `0.841-0.944` | `2i` | `RACS (low2/mid/high)` | 6dFGS QSO q=4 (Milliquas z=0.553); multi-band RACS 0.841-0.944 Mpc; do not claim definitive backflow bridge |
| 4 | `#1 J213644-0027` | `Phase5_B1` | `1.83` | `1.796-1.875` | `2i` | `EMU SB64905` | L1/L2 cleared in 45" zoom; lateral min=-13.8σ (use 5σ=1.796 Mpc) |
| 5 | `#31 J034443-0155` | `Phase5_B1` | `0.942` | `1.796-1.817` | `3i` | `FLASH SB51441` | N peak cleared in 45" zoom |
| 6 | `#12 J000312-0701` | `Phase5_B1` | `0.6792` | `1.376-1.434` | `1i` | `EMU SB54097` | 1i winged/L-shaped S-W/SW |
| 7 | `#7 J000338-0211` | `Phase5_B1` | `0.793` | `1.217-1.246` | `1i` | `EMU SB54097` | 1i unbroken |
| 8 | `#3 J021152-2922` | `Phase5_B1` | `1.0539` | `1.102-1.132` | `1i` | `EMU SB50423` | 1i unbroken, min=-3.0σ; mask-sensitive LAS (133.0" core-only at 5σ vs 157.1" w/ branch) |
| 9 | `#29 J215915-0211` | `Phase5_B1` | `0.3057` | `1.050-1.068` | `2i` | `EMU SB51562` | 2i |
| 10 | `#13 J023749-0314` | `Phase5_B1` | `0.3713` | `0.922-0.935` | `1i` | `EMU SB55326` | 1i; caveat: soft galaxy r≈3.6" inside L1; JSON flag: P2 4.71" from SDSS QSO z=2.54731 (detached at 5σ; core+S=0.922 Mpc) |
| 11 | `M11 J215947-0048` | `Phase5_B2` | `0.7376` | `2.557-2.632` | `3i` | `EMU SB83885` | 459σ core; L1/L2 spotless; caveat: inner N knot sits on 3-4 faint warm galaxies; wide 12' cutout edge-free (rms=50.8uJy; uncapped anc 3s=374.5"/2.811 Mpc) |
| 12 | `M12 J002909-0404` | `Phase5_B2` | `1.918` | `2.310-2.329` | `3i` | `EMU SB62618` | 12.2σ core; blazing L1 + inward-tailed teardrop L2; spotless |
| 13 | `M1 J004059-0651` | `Phase5_B2` | `0.351` | `1.929-1.929` | `1i` | `FLASH SB63446` | 1i unbroken (FLASH UNCERTAIN flag; RACS-mid SB72567 wide 14' confirms 1.906 Mpc 2i, edge-free); 45" zoom clears L1/L2; wide 14' cutout edge-free (rms=77.8uJy; uncapped anc 3s=430.1"/2.196 Mpc) |
| 14 | `N12 J015029-0245` | `Phase5_B2` | `0.8135` | `1.696-1.751` | `3i` | `EMU SB77346` | 9.8σ core; aligned teardrop L1/L2; spotless |
| 15 | `#18 J39.76-8.28` | `Phase5_B2` | `0.4841` | `1.214-1.264` | `1i` | `EMU SB74272` | 1i S-/Z-bent giant; 111σ core; mask-sensitive LAS; JSON flag: P1 1.45" from QSO z=0.60587 on separate island (>80" off main) |
| 16 | `N6 J020702-2718` | `Phase5_B2` | `0.2087` | `1.074-1.099` | `3i` | `EMU SB50423` | 111σ core; mushroom N & crescent S lobes; spotless |
| 17 | `M5R J050416-3428` | `Phase5_B3` | `0.3096` | `1.576-1.604` | `2i` | `EMU SB75060` | 10' unclipped L1! 45" zoom clears L1; NE blob confirmed separate warm galaxy group |
| 18 | `B3_4 J021813-2829` | `Phase5_B3` | `0.894` | `2.038-2.088` | `3i` | `EMU SB50423` | Huge horned/winged FR-II; 45" zoom clears C S-bulge (QSO 11" N); check ref=12 lit. |
| 19 | `B3_14 J010200-0921` | `Phase5_B3` | `1.2739` | `0.987-1.033` | `1i` | `EMU SB62584` | 1i (3σ) museum-grade FR-II, spotless L1/L2; check ref=35 lit. & arXiv |
| 20 | `B3_11 J024505-0842` | `Phase5_B3` | `1.2384` | `0.746-1.130` | `1i` | `EMU SB90028` | INNER 1i triple ONLY (detached E edge dot excluded: 5σ=87.2", 3σ=132.1", 1097 px); check ref=34 lit. |
| 21 | `B4_1 J021240-0839` | `Phase5_B4` | `0.8858` | `1.005-1.038` | `2i` | `EMU SB59253` | NEDz=0.8858(SLS); textbook FR-II, L1/L2 spotless; check arXiv |
| 22 | `B4_2 J011012-0310` | `Phase5_B4` | `0.2084` | `0.942-0.947` | `1i` | `EMU SB85722` | NEDz=0.2084(SLS); 1i at both 3σ/5σ textbook FR-II, L1/L2 spotless; wide 12' cutout re-centered (32.9"→1.3") & edge-free (rms=40.3uJy; uncapped anc 3s=291.2"/1.025 Mpc) |
| 23 | `B5C_04 J024310-0304` | `Phase5_B5` | `0.4728` | `1.176-1.219` | `2i` | `EMU SB89704` | Museum-grade 2i FR-II; 186σ core bridged NW via jet to resolved L1 + SE teardrop L2; -3.6σ, spotless |
| 24 | `B5C_02 J210806-0016` | `Phase5_B5` | `0.4923` | `1.047-1.078` | `2i` | `EMU SB51448` | Textbook 2i FR-II; 132σ core bridged SE into resolved lobe + elongated NW L1; -3.3σ, spotless |
| 25 | `B5C_01 J021823-0819` | `Phase5_B5` | `0.5867` | `0.901-0.928` | `1i` | `EMU SB59253` | Textbook unbroken 1i FR-II; 109σ core bridged N to L2 & S through jet knot to L1; -3.2σ, spotless |
| 26 | `B6C_06 J020318-0356` | `Phase5_B6` | `0.2931` | `1.329-1.358` | `1i` | `EMU SB65905` | 1i unbroken jetted FR-II; 102.3σ core @0.8", -4.8σ; spotless dark sky |
| 27 | `B6C_10 J211135-0035` | `Phase5_B6` | `0.465` | `1.080-1.131` | `3i` | `EMU SB51448` | 3i symmetric 1:1 FR-II quasar; 1129.1σ core @1.2", -3.3σ; spotless dark sky; threshold-dependent island count (2i at 3σ / 3i at 5σ in independent audit) |
| 28 | `B6C_01 J235053-0632` | `Phase5_B6` | `0.6854` | `1.856-1.896` | `3i` | `EMU SB62516` | 3i collimated ~60" WSW jet; 29.8σ core @0.8", -3.3σ; fast 45" peak hygiene zoom optional |

## Table 2 — Photometric-Redshift (`z_phot`) GRG Candidates (`16` systems)

| # | Name | Batch | `z_phot` | `D_proj` (Mpc) | Islands | Survey | Verification | Key Notes |
|---:|---|---|---:|---|---|---|---|---|
| 1 | `J034021.6-311352` | `Phase4_v2` | `0.336±0.027` | `0.885-0.907` | `1i` | `EMU` | `RNAAS #3` | X-shaped GRG (wing 159.7") |
| 2 | `J003132.1-201021` | `Phase4_v2` | `0.694±0.065` | `0.867-1.092` | `1i` | `RACS/EMU` | `RNAAS #5` | Cand. GRG; core peak 9.85" off aperture center |
| 3 | `B4_3 J043956-1122` | `Phase5_B4` | `0.508±0.088` | `1.462-1.762 (1σ D22) / 1.615 (MQ)` | `1i` | `EMU SB75089` | `NED=1,arX=0 (retried OK)` | #1 z_spec follow-up star! Unbroken 1i cocoon even at 5σ; spotless L1/L2; wide 12' cutout re-centered (29.5"→2.0") & edge-free (rms=39.0uJy; uncapped anc 3s=292.9"/1.858 Mpc D22) |
| 4 | `B4_4 J053301-0912` | `Phase5_B4` | `0.300` | `1.336-1.353` | `2i` | `EMU SB73185` | `NED=1,arX=0 (retried OK)` | #2 z_spec follow-up star! Unclipped 6.5' EMU SB73185 2i FR-II; 61σ core, bright N jet, spotless L1/L2; uses B4_4R cutout in b5 |
| 5 | `B4_5 J022133-1357` | `Phase5_B4` | `1.396±0.289` | `1.099-1.135 (1σ D22) / 1.124 (MQ)` | `1i` | `FLASH SB45835` | `NED=2,arX=0 (retried OK)` | 1i (3σ) / 2i (5σ) textbook FR-II; Gaia R2 z=1.480; L1/L2 spotless |
| 6 | `B4_6R J015516-1448` | `Phase5_B5` | `1.800` | `0.997-1.012` | `3i` | `RACS-mid SB75519` | `VizGRG=0` | RACS-mid SB75519 (replaces all-NaN FLASH SB63397); clean symmetric N-S FR-II triple, 29σ core, -3.6σ, spotless L1/L2 |
| 7 | `B7A_04 J234413-1117` | `Phase5_B7` | `2.3` | `1.833-1.867` | `3i` | `FLASH_410` | `SciX=CLEAN (2012MNRAS.420..878K RA-only), arX=0, unWISE=PASS` | 3i inward-cupped FR-II, spotless DR10+unWISE; finite_frac=68.1% |
| 8 | `B7A_17 J053116-2405` | `Phase5_B7` | `1.8` | `1.665-1.697` | `2i` | `WALLABY_0542-21A` | `SciX=CLEAN (2015MNRAS.454.1468K LMC RA-only), arX=0, unWISE=PASS` | 2i core-bridged FR-II, spotless DR10+unWISE |
| 9 | `B7A_07 J011348-0510` | `Phase5_B7` | `1.0` | `2.339-2.406` | `3i` | `EMU_0104-04B` | `SciX=CLEAN (pair/prox 0 hits; 2006A&A CV star; LoTSS-DR3 N sky), arX=0, unWISE=PASS` | 3i elongated L1 + double-peaked L2, spotless DR10+unWISE |
| 10 | `B7A_18 J212553-3108` | `Phase5_B7` | `1.0` | `2.561-2.609` | `3i` | `FLASH_296` | `SciX=CLEAN (2009MNRAS.394.2197B 0 hits), arX=0, unWISE=PASS` | 3i twin backflow FR-II, fast 45" check on E star |
| 11 | `B7A_19 J214848-3715` | `Phase5_B7` | `1.3` | `2.010-2.127` | `3i` | `EMU_2149-37` | `SciX=CLEAN (GCN 41608 GW list only), arX=0 (retried OK), unWISE=PASS` | 3i symmetric FR-II, 360.5σ core, spotless DR10+unWISE |
| 12 | `B7A_09 J025323-1200` | `Phase5_B7` | `1.3` | `1.387-1.404` | `1i` | `EMU_0251-09A` | `SciX=CLEAN (numeric collisions only), arX=0 (retried OK), unWISE=PASS` | 1i unbroken FR-II, 537.2σ core, spotless DR10+unWISE |
| 13 | `B7A_13 J213535-1822` | `Phase5_B7` | `0.4` | `1.281-1.306` | `1i` | `RACS_2133-18` | `SciX=CLEAN (PASA 43 e136 compact HI search, non-GRG), arX=0 (retried OK), unWISE=PASS` | 1i unbroken FR-II, spotless DR10+unWISE |
| 14 | `B7A_08 J014920-1135` | `Phase5_B7` | `0.6` | `0.998-1.011` | `3i` | `RACS_0138-14` | `SciX=CLEAN (0 hits), arX=0 (retried OK), unWISE=PASS` | 3i shallow RACS-mid matching NVSS double, spotless DR10+unWISE |
| 15 | `B7A_01 J223259-0200` | `Phase5_B7` | `1.7` | `1.632-1.654` | `3i` | `EMU_2234+00A` | `SciX=CLEAN (HDF-S Dec=-60.5° collision), arX=0 (retried OK), unWISE=PASS` | 3i inward-cupped FR-II, spotless DR10+unWISE |
| 16 | `B7A_12 J052546-1339` | `Phase5_B7` | `0.2` | `1.040-1.067` | `1i` | `WALLABY_0532-16A` | `SciX=CLEAN (LMC Dec=-69° collisions), arX=0 (retried OK), unWISE=PASS` | 1i unbroken twin-plume giant (verify waist host), spotless DR10+unWISE |

## Known GRG Re-Detected (Excluded)

- **`B4_7 J034208-0435`** (`2018arXiv180807178V`, Villarreal Hernández & Andernach 2018) — excluded from new count.

## Audited Processing Ledger (`53` entries)

| Name | Batch | Status | Reason |
|---|---|---|---|
| `#24 J000534-0653` | `Phase5_B1` | `REJECT` | SB53313 all-NaN + bright golden elliptical dead-center on L1 |
| `N1 J212718-0138` | `Phase5_B2` | `CANDIDATE_HOLD` | Severe -23.6σ ripples + 2 bright optical objects inside L1 magenta contour (r<=14"); no bridge |
| `#16 J223547-0138` | `Phase5_B2` | `CANDIDATE_HOLD` | 45" zoom caught optical dots at r=4.5" (L1) & r=3.6" (L2); lean REJECT |
| `M15 J224043-0203` | `Phase5_B2` | `REJECT` | Chance trio (skewed peanut L2, circular L1, -7.4σ ripples) |
| `B3_3 J235211-0528` | `Phase5_B3` | `CANDIDATE_HOLD` | 45" zoom caught compact orange-red galaxy group RIGHT across L2 peak (r=2.8"/4"); needs VLASS/α |
| `B3_13 J005505-0245` | `Phase5_B3` | `CANDIDATE_HOLD` | QSO core confirmed & L1 (7.1σ) dark sky, but 19:1 asymmetry unbridged; needs unWISE/VHS + α + z_spec verify |
| `B3_12 J022556-0443` | `Phase5_B3` | `CANDIDATE_HOLD` | L1 dark sky in 45" zoom, but 2.5:1 asymmetry + unresolved L1; check ref=12 + VLASS/α |
| `B3_1 J015212-0300` | `Phase5_B3` | `CANDIDATE_HOLD` | Confused field; foreground spiral sits on inner-W knot |
| `B3_8 J023759-0342` | `Phase5_B3` | `CANDIDATE_HOLD` | Unbridged circular dots (~10-15° bend); lean REJECT |
| `B3_9 J211102-0009` | `Phase5_B3` | `CANDIDATE_HOLD` | Weak C with 45°-misaligned tail; mixed lobes |
| `B3_10 J011710-0605` | `Phase5_B3` | `CANDIDATE_HOLD` | Unbridged circular dots; lean REJECT |
| `B3_2 J235339-0255` | `Phase5_B3` | `REJECT` | Chance trio (circular unbridged dots) |
| `B3_5 J040354-3034` | `Phase5_B3` | `REJECT` | Messy cluster field + compact dots |
| `B3_6 J023955-0302` | `Phase5_B3` | `REJECT` | Corner edge interloper L1 (C+L2 smaller) |
| `B4_6 J015516-1448` | `Phase5_B4` | `RETRY_NAN` | FLASH SB63397 all-NaN (0% finite) -> retry RACS-mid/alternate tile |
| `B5C_24 J214757-0102` | `Phase5_B5` | `CANDIDATE_HOLD` | Weak 9σ core, unbridged circular N + double S blob; crowded field |
| `B5C_08 J022944-0337` | `Phase5_B5` | `CANDIDATE_HOLD` | Confused field; warm galaxy inside far-NW contour; skewed SW/E oval |
| `B5C_09 J005842-3409` | `Phase5_B5` | `CANDIDATE_HOLD` | 39σ core, unbridged 2:1 asymmetry (circular L1 vs skewed L2); ref=14 |
| `B5C_19 J001954-0726` | `Phase5_B5` | `CANDIDATE_HOLD` | 25σ core, unbridged circular N dot + oval S lobe; borderline REJECT |
| `B5C_10 J002339-0544` | `Phase5_B5` | `REJECT` | Messy multi-source field, unrelated E dot + edge-clipped W source |
| `B5C_15 J001341-0952` | `Phase5_B5` | `REJECT` | Weak 14σ core, non-collinear field, bright blue spiral on W dot |
| `B5C_12 J215126-0050` | `Phase5_B5` | `REJECT` | Weak 5σ core, circular unbridged dots across >80" voids |
| `B5C_07 J012521-2651` | `Phase5_B5` | `REJECT` | Weak 26σ core surrounded by bright unrelated E/ENE/W sources |
| `B5C_20 J022701-0646` | `Phase5_B5` | `REJECT` | Weak 8σ core, messy unaligned field |
| `B5C_05 J221545-0214` | `Phase5_B5` | `REJECT` | Weak 8σ core, unbridged dots + bright optical galaxy on L1 |
| `B6C_30 J005448-1014` | `Phase5_B6` | `REJECT` | DOWNGRADED by 45" zoom: L1 N sits dead-center on bright blue-white QSO/AGN with 12.9σ VLASS point core (C+L2 is ~0.5 Mpc only, NOT 2.28 Mpc) |
| `B6C_17 J001331-1009` | `Phase5_B6` | `CANDIDATE_HOLD` | 137σ core, spotless dark sky, slightly elongated L1/broad L2, unbridged ~90-120" voids; needs 45" zoom + VLASS/α |
| `B6C_14 J013403-0455` | `Phase5_B6` | `REJECT` | DOWNGRADED by unWISE-neo7: L1 (32.7σ EMU, 4.8σ VLASS) sits dead-center (r=0.0") on blazing warm-orange mid-IR AGN interloper |
| `B6C_04 J002158-0233` | `Phase5_B6` | `CANDIDATE_HOLD` | Razor perp=0.4", dark sky on elongated L1/L2, unbridged 19.9σ core + NNE double; needs 45" zoom + VLASS/α |
| `B6C_29 J002939-0538` | `Phase5_B6` | `REJECT` | DOWNGRADED by unWISE-neo7: L2 (114.9σ EMU, 21.7σ VLASS) sits dead-center (r=0.0") on blazing warm-orange mid-IR AGN interloper |
| `B6C_24 J214930-0204` | `Phase5_B6` | `REJECT` | Chance trio: unbridged circular 280σ core + circular L1 + bright unaligned field dots |
| `B6C_33 J212645-0813` | `Phase5_B6` | `REJECT` | Optical interloper dead-center inside L1 (bright white/blue object) + circular unbridged L2 |
| `B6C_25 J220656-0057` | `Phase5_B6` | `REJECT` | Weak 6.1σ core, confused 3-source L2 clump, likely optical interloper inside L1 |
| `B6C_13 J220310-0846` | `Phase5_B6` | `REJECT` | Messy 5i field, weak 15σ core, unbridged compact dots amid equally bright field sources |
| `B6C_09 J011212-0347` | `Phase5_B6` | `REJECT` | Compact C+L2 pair (bright dot inside L2) + unrelated circular L1 + bright N field dots |
| `B6C_05 J214132-0025` | `Phase5_B6` | `REJECT` | 32.9σ core real, but unbridged 4i with compact L1/L2 (L1 touches bright galaxy/pair) |
| `B6C_16 J214725-0125` | `Phase5_B6` | `REJECT` | C+L2 is a ~0.36 Mpc bent WAT/NAT; L1 SE is an unrelated detached field dot |
| `B6C_23 J015305-0215` | `Phase5_B6` | `REJECT` | Chaotic 5i field, weak 14σ core with adjacent WSW dot, circular unresolved L1/L2 |
| `B6C_07 J024403-0430` | `Phase5_B6` | `REJECT` | Weak 5.4σ core + circular unresolved L1/L2 dots + 5i clutter across ~120" voids |
| `B7A_05 J010410-0215` | `Phase5_B7` | `REJECT` | SMOKING-GUN INTERLOPER on L2: PKS 0101-025 (SDSS J010417.17-021538.5), independent z_spec=2.03184 radio-loud quasar (Milliquas v8, Gaia DR3 Plx=0.177±0.245 mas, M_i=-27.42, 470.9σ VLASS 14" double) vs HOST z_spec=3.0964! |
| `B6C_08 J213151-0030` | `Phase5_B7` | `REJECT` | Weak 6.7σ core, circular unbridged L1, bright unWISE-neo7 + LS-DR10 galaxy/IR interloper on L2 |
| `B6C_11 J014654-3847` | `Phase5_B7` | `CANDIDATE_HOLD` | Confused 5i field, weak 14.3σ core, brighter unaligned dot between host & L2; lean REJECT unless α/VLASS connects |
| `B6C_12 J222935-0206` | `Phase5_B7` | `CANDIDATE_HOLD` | 1047σ core @5.1", min=-17.4σ sidelobes, detached L1 dot with faint IR/optical dot in unWISE-neo7; needs 45" zoom |
| `B6C_15 J021731-0928` | `Phase5_B7` | `CANDIDATE_HOLD` | Weak 7.3σ core, circular L1, resolved L2, bright unrelated SSE dot; lean REJECT unless α/VLASS confirms |
| `B7A_15 J041512-1515` | `Phase5_B7` | `CANDIDATE_HOLD` | z_phot=1.5, 545σ core, wild curved NW wing/double + min=-15.8σ artifacts; needs 45" zooms |
| `B7A_03 J230544-0437` | `Phase5_B7` | `CANDIDATE_HOLD` | z_phot=2.0, shallow noisy 516 µJy RACS-mid (7i, 5.6σ core); dark sky in DR10 & unWISE — pull deeper EMU |
| `B7A_02 J225811-1256` | `Phase5_B7` | `NAN_RETRY` | all-NaN (fin=0.0%) on WALLABY_2253-16A.SB88726 north edge |
| `B7A_16 J045310-2930` | `Phase5_B7` | `NAN_RETRY` | all-NaN (fin=0.0%) on EMU_0510-32.SB75060 |
| `#11 J020809-2803` | `Phase5_B1` | `CANDIDATE_HOLD_INTERLOPER` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (84") SSW lobe peak sits r≈0-1" on small orange galaxy + clear unWISE IR peak; HOLD pending VLASS/spec-z |
| `#23 J024810-0352` | `Phase5_B1` | `CANDIDATE_HOLD_INTERLOPER` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (45") NW lobe peak sits r=0.0" dead-center on blazing golden galaxy + bright unWISE IR source (plus faint orange+IR on P1 SE); HOLD pending VLASS/spec-z |
| `N8 J235240-0435` | `Phase5_B2` | `CANDIDATE_HOLD_INTERLOPER` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (84") NE (338σ) lobe peak sits r=0.0" dead-center on blazing golden-white elliptical + bright unWISE IR source; HOLD pending VLASS/spec-z |
| `M14 J011416-0327` | `Phase5_B2` | `CANDIDATE_HOLD_INTERLOPER` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P1 (76") SE (91σ) lobe peak sits r=0.0" dead-center on inclined golden elliptical + bright unWISE IR source; HOLD pending VLASS/spec-z |
| `B5C_11 J222758-3537` | `Phase5_B5` | `CANDIDATE_HOLD_INTERLOPER` | DOWNGRADED from Table 1 (unWISE-neo7 retroactive gate): P2 (62") NW lobe peak sits r=0.0" dead-center on blazing golden elliptical + bright unWISE IR source; verify spec-z/core mis-ID; HOLD |
