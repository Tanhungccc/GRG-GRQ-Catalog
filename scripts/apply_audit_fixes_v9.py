#!/usr/bin/env python3
"""Apply all verified Major Revision fixes from independent audit (BAO_CAO.md) -> Master v9 / Release v1.1."""
import csv
import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone

ROOT = r"d:\Radio Telescope\grg discovery"
CAT_PATH = os.path.join(ROOT, "results", "phase5", "paper1_master_grg_catalog.json")
MD_PATH = os.path.join(ROOT, "docs", "16_paper1_master_grg_catalog.md")

with open(CAT_PATH, encoding="utf-8") as f:
    cat = json.load(f)

now_utc = datetime.now(timezone.utc).isoformat()
cat["timestamp_utc"] = now_utc
cat["catalog_version"] = "v9 (audit-remediated v1.1)"

# 1. Patch Table 1 (28 z_spec candidates)
for r in cat["table1_zspec_grgs"]:
    nm = r["name"]
    if nm == "J234258.7-292203":
        r["z"] = 0.8157
        r["z_type"] = "z_spec"
        r["z_src"] = "2QZ (QUALBEST=11; VII/241 r=0.44\", VII/294 z=0.816)"
        r["isl"] = "1i"
        r["survey"] = "FLASH SB81017 / RACS / GLEAM-X"
        r["d_mpc"] = "1.262-1.308"
        r["note"] = "CORRECTED from typo z=0.964 -> 2QZ Z_BEST=0.8157 (1i on FLASH SB81017); α_SW=-0.82, α_NE=-0.98 (4.9σ), Mg II 20.2σ"
    elif nm == "J023435.8-380015":
        r["isl"] = "2i"
        r["z_src"] = "6dFGS (Q=3; Mg II/C III] fit z≈1.411-1.413)"
        r["note"] = "C III] 9.0σ, Mg II 10.3σ; 2i inside r≤96\" aperture (PA 22°); blind re-detected in Track C"
    elif nm == "J000416.7-290235":
        r["survey"] = "RACS (low2/mid/high)"
        r["z_src"] = "6dFGS (Q=4, cz=167392 km/s)"
        r["note"] = "6dFGS QSO q=4 (Milliquas z=0.553); multi-band RACS 0.841-0.944 Mpc; do not claim definitive backflow bridge"
    elif nm.startswith("#1 "):
        r["z_src"] = "SDSS DR16Q (z=1.830; zPipe=3.433 noted)"
    elif nm.startswith("#3 "):
        if "mask-sensitive" not in r.get("note", ""):
            r["note"] = (r.get("note", "") + "; mask-sensitive LAS (133.0\" core-only at 5σ vs 157.1\" w/ branch)").strip("; ")
    elif nm.startswith("#13 "):
        r["note"] = "1i; caveat: soft galaxy r≈3.6\" inside L1; JSON flag: P2 4.71\" from SDSS QSO z=2.54731 (detached at 5σ; core+S=0.922 Mpc)"
    elif nm.startswith("#18 "):
        r["note"] = "1i S-/Z-bent giant; 111σ core; mask-sensitive LAS; JSON flag: P1 1.45\" from QSO z=0.60587 on separate island (>80\" off main)"
    elif nm.startswith("M11 "):
        if "edge-clipped" not in r.get("note", ""):
            r["note"] = (r.get("note", "") + "; cutout edge-clipped (wider cutout recommended)").strip("; ")
    elif nm.startswith("M1 "):
        if "edge-clipped" not in r.get("note", ""):
            r["note"] = (r.get("note", "") + "; FLASH cutout edge-clipped").strip("; ")
    elif nm.startswith("B4_1 "):
        r["z_src"] = "SDSS DR16Q (z=0.880; zPipe=0.885701)"
    elif nm.startswith("B4_2 "):
        if "edge-clipped" not in r.get("note", ""):
            r["note"] = (r.get("note", "") + "; cutout edge-clipped").strip("; ")
    elif nm.startswith("B6C_10 "):
        r["note"] = (r.get("note", "") + "; threshold-dependent island count (2i at 3σ / 3i at 5σ in independent audit)").strip("; ")

# 2. Patch Table 2 (16 z_phot candidates)
for r in cat["table2_zphot_candidates"]:
    nm = r["name"]
    r["z_type"] = "z_phot"
    if nm == "J003132.1-201021":
        r["isl"] = "1i"
        r["z_src"] = "SDSS DR16 (z_phot=0.6936±0.0647)"
    elif nm == "J034021.6-311352":
        r["z_src"] = "Duncan22"
    elif nm.startswith("B4_3 "):
        r["note"] = (r.get("note", "") + "; cutout edge-clipped (wider cutout recommended)").strip("; ")
    elif nm.startswith("B4_4 "):
        r["note"] = (r.get("note", "") + "; uses B4_4R cutout in b5").strip("; ")
    elif nm.startswith("B7A_04 "):
        r["note"] = (r.get("note", "") + "; finite_frac=68.1%").strip("; ")
    # Update stale arX=429 strings after verified retry (0 hits)
    if "ref" in r and "arX=429" in str(r["ref"]):
        r["ref"] = str(r["ref"]).replace("arX=429", "arX=0 (retried OK)")

# Update open_gates honestly
cat["open_gates"] = [
    "SIMBAD TAP outage (CDS HTTP 404 / CfA timeout) — retry prior to journal submission",
    "Independent full-text ADS search (SciX manual checks done; automated full-text audit pending)",
    "Wider cutouts recommended for edge-clipped fields: M11, M1, B4_2, B4_3",
    "Explicit measurement masks recommended for bent/branched sources: #3, #18",
    "Pending VLASS/spec-z follow-up for 5 HOLD_INTERLOPER systems (#11, #23, N8, M14, B5C_11)",
]
cat["b7_zphot_pending_novelty"] = []

with open(CAT_PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(cat, f, indent=2, ensure_ascii=False)
    f.write("\n")

# 3. Regenerate human-readable markdown doc (LF)
lines = [
    "# Paper #1 Master GRG/GRQ Catalog (v9 — Audit-Remediated v1.1)",
    "",
    f"- **Updated (UTC):** `{now_utc}`",
    "- **Total Paper #1 candidate systems:** **`44`** (**`28` with host `z_spec` [Table 1]** + **`16` with `z_phot` [Table 2]**)",
    "- **Key v9/v1.1 fix:** Corrected `J234258.7-292203` redshift typo `0.964 -> 0.8157` (`2QZ Z_BEST=0.8157`, `QUALBEST=11`; `FLASH SB81017` `1i`), updated `J023435` (`2i`), `J000416` (`RACS`), `J003132` (`1i`), filled `z_type` for all Table 2 rows, cleared stale B7 `arX=429` flags (`0` hits verified on retry), and documented edge-clipping (`M11, M1, B4_2, B4_3`), mask sensitivity (`#3, #18`), and JSON interloper flags (`#13, #18`).",
    "- **Novelty caveat:** `0` hits within `120\"` in 9 VizieR GRG/GRQ catalogs (`17,925` rows) + `arXiv API` `44/44` `0` hits + manual `SciX` checks, **but `SIMBAD TAP` remains down (`CDS 404 / CfA timeout`)** and independent full-text ADS search is still open.",
    "- **Known GRGs re-detected (excluded):** **`1`** (`B4_7 J034208-0435`, `2018arXiv180807178V`).",
    "",
    "## Table 1 — Spectroscopic-Redshift (`z_spec`) GRG/GRQ Candidates (`28` systems)",
    "",
    "| # | Name | Batch | `z_spec` | `D_proj` (Mpc) | Islands | Survey | Key Notes |",
    "|---:|---|---|---:|---|---|---|---|",
]
for i, r in enumerate(cat["table1_zspec_grgs"], 1):
    lines.append(f"| {i} | `{r['name']}` | `{r['batch']}` | `{r['z']}` | `{r['d_mpc']}` | `{r['isl']}` | `{r['survey']}` | {r.get('note','')} |")

lines += [
    "",
    "## Table 2 — Photometric-Redshift (`z_phot`) GRG Candidates (`16` systems)",
    "",
    "| # | Name | Batch | `z_phot` | `D_proj` (Mpc) | Islands | Survey | Verification | Key Notes |",
    "|---:|---|---|---:|---|---|---|---|---|",
]
for i, r in enumerate(cat["table2_zphot_candidates"], 1):
    lines.append(f"| {i} | `{r['name']}` | `{r['batch']}` | `{r['z']}` | `{r['d_mpc']}` | `{r['isl']}` | `{r['survey']}` | `{r.get('ref','')}` | {r.get('note','')} |")

lines += [
    "",
    "## Known GRG Re-Detected (Excluded)",
    "",
    "- **`B4_7 J034208-0435`** (`2018arXiv180807178V`, Villarreal Hernández & Andernach 2018) — excluded from new count.",
    "",
    f"## Audited Processing Ledger (`{len(cat['holds_rejects'])}` entries)",
    "",
    "| Name | Batch | Status | Reason |",
    "|---|---|---|---|",
]
for r in cat["holds_rejects"]:
    lines.append(f"| `{r['name']}` | `{r['batch']}` | `{r['status']}` | {r.get('note', r.get('reason',''))} |")

with open(MD_PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print(f"Updated master catalog JSON & MD to v9 (28 z_spec + 16 z_phot + {len(cat['holds_rejects'])} ledger entries)")
