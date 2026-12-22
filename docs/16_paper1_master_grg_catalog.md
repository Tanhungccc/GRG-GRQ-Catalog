# Paper #1 Master GRG/GRQ Catalog — v2.3.1 (Working Draft)

- **Active sample:** **42** candidate GRG/GRQ systems = **29 `z_spec`** (Table 1) + **13 `z_phot`** (Table 2).
- **Evidence Tiers (ordinal alongside `z_type`):** **Tier A = 19** (all `z_spec`, 9/19 direct DESI DR1 `ZWARN=0`, 16/19 ≥1.0 Mpc), **Tier B = 17** (`6 z_spec`, `11 z_phot`), **Tier C = 6** (`4 z_spec`: `#1`, `M12`, `B3_4`, `B3_11`; `2 z_phot`: `B7A_17`, `B7A_07`).
- **Known systems recovered (not counted):** `B4_7` (Villarreal Hernández & Andernach 2018) and `B4_3` (Zhelenkova & Khoruzhenko 2026).
- **Demoted:** `B7A_04 J234413-1117` -> `CANDIDATE_HOLD_INTERLOPER` (three compact `VLASS` components with nonzero `DCMaj` `3.17"/0.85"/1.73"` coinciding with distinct `Duncan2022` galaxies at `0.170"/0.171"/0.340"`; 31.9% NaN pixels).
- **Promoted:** `B7A_01 J223259-0200` -> Table 1 `z_spec = 1.72020 ± 0.00039` (DESI DR1 `main/dark hp=18678`, `ZWARN=0`, `Δχ²=8,361.4`, 4 broad lines).
- **B4_1 `J021240-0839`:** DESI DR1 `z_spec = 0.88656 ± 0.00013` (`ZWARN=0`, `Δχ²=754.7`, `r_radio=1.14"`, `r_host=0.097"`, broad `Mg II +31.8σ`; DR12Q `3.316317` & DR16Q VI `0.880` preserved in provenance).
- **B3_4 `J021813-2829`:** `L1_arch` = `VLASS 9.9σ` (`r=0.630"`) + `AllWISE W1−W2=+1.35` (`r=0.72"`) + `D22 1.146±0.278` (`0.91σ` from `0.894`), no clear counterpart in the displayed LS-DR10 stretch.
- **Stress & repro checks:** J recall `9/62 (14.5%)` / `9/20 (45.0%)` with `zcat <= 3"` (`42/62` lack `zcat <= 3"`); M shifted-core rings `6.13–6.30×` (`LOSO 5.92–6.26×`, `39/79` SBIDs, `0/2,000` bootstrap `<= 1`); N injection–recovery `720/1,000` (`72.0%`) in ensemble + separate fixed-config `250/250` (`0°`), `217/250` (`10°`), `0/250` (`15°/20°/30°`); exact core/group reconciliation (`23,060 vs 23,049`, `10,982 vs 10,979`) traced in `master["track_c_repro_diff"]`.
- **ADS/SciX full-text:** `45/45` HTTP 200, positive control **`B4_7` recovered (`2018arXiv180807178V`)**, **`0` GRG/GRQ discovery hits** across 43 active + `B7A_04`; `Bhukta2022` online table not indexed in PDF full text (recovered in offline SIMBAD & LaTeX tarball checks).
