#!/usr/bin/env python3
"""Draw Figures 1-3 of the paper from the catalog files."""
import argparse
import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--catalog-dir", type=Path, default=REPO / "catalog")
p.add_argument("--out-dir", type=Path, default=REPO / "paper" / "pasa_paper1" / "figures")
a = p.parse_args()


def read(name):
    with open(a.catalog_dir / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rng(s):
    v = [float(x) for x in re.findall(r"\d+\.\d+", s)][:2]
    return min(v), max(v)


def zval(s):
    v = [float(x) for x in re.findall(r"\d+\.\d+", s)]
    return v[0], (v[1] if "±" in s else 0.0)


t1, t2 = read("table1_zspec_grgs.csv"), read("table2_zphot_candidates.csv")
colors = {"A": "#1b7837", "B": "#2166ac", "C": "#d95f02"}
ZS, ZP = r"$z_{\rm spec}$", r"$z_{\rm phot}$"
tier = lambda t, k: [r for r in t if r["evidence_tier"] == k]
n = {k: len(tier(t1, k)) + len(tier(t2, k)) for k in "ABC"}

# Figure 1: sky distribution
fig, ax = plt.subplots(figsize=(6.8, 3.8))
for k, c in colors.items():
    for t, z, kw in ((t1, ZS, dict(s=36, c=c, marker="o", edgecolors="black", linewidths=0.45, zorder=4)),
                     (t2, ZP, dict(s=38, marker="s", facecolors="none", edgecolors=c, linewidths=1.1, zorder=3))):
        r = tier(t, k)
        if r:
            ax.scatter([float(x["radio_ra_deg"]) for x in r], [float(x["radio_dec_deg"]) for x in r],
                       label=f"{z} Tier {k} ({len(r)})", **kw)
ax.scatter([356.05494], [-11.29818], s=55, c="#b2182b", marker="x", linewidths=1.4, label="B7A_04 (excluded)", zorder=5)
ax.scatter([69.98427, 55.5333], [-11.36771, -4.59], s=50, c="#6a3d9a", marker="^", linewidths=0.6, edgecolors="black", label="B4_3, B4_7 (known GRGs)", zorder=5)
ax.scatter([12.85], [-27.13], s=65, c="gold", marker="*", edgecolors="black", linewidths=0.5, label="South Galactic Pole", zorder=6)
ax.set(xlabel="RA J2000 [deg]", ylabel="Dec J2000 [deg]", xlim=(365, -5), ylim=(-43, 3))
ax.set_title(f"Sky Distribution: {len(t1) + len(t2)} Candidates ({len(t1)} {ZS} + {len(t2)} {ZP})", fontsize=9.5)
ax.grid(alpha=0.22)
ax.legend(fontsize=6.8, ncol=2, loc="lower center", bbox_to_anchor=(0.46, 0.0), framealpha=0.92)
fig.tight_layout()
fig.savefig(a.out_dir / "fig1_sky_distribution.png", dpi=200)

# Figure 2: projected size versus redshift
fig, ax = plt.subplots(figsize=(6.8, 3.9))
for k, c in colors.items():
    for t, z, kw in ((t1, ZS, dict(fmt="o", ms=5, color=c, elinewidth=0.9, markeredgecolor="black", markeredgewidth=0.4, zorder=4)),
                     (t2, ZP, dict(fmt="s", ms=4.8, mfc="white", mec=c, elinewidth=0.8, zorder=3))):
        r = tier(t, k)
        if r:
            d = np.array([rng(x["d_mpc"]) for x in r])
            zz = np.array([zval(x["z"]) for x in r])
            ax.errorbar(zz[:, 0], d.mean(1), xerr=zz[:, 1] if t is t2 else None, yerr=(d[:, 1] - d[:, 0]) / 2,
                        ecolor=c, capsize=2, label=f"{z} Tier {k} ({len(r)})", **kw)
ax.axhline(0.7, color="#333333", ls="--", lw=1.0, label="0.7 Mpc threshold")
ax.axhline(1.0, color="#777777", ls=":", lw=0.9, label="1.0 Mpc reference")
ax.set(xlabel="Redshift z", ylabel=r"$D_{\mathrm{proj}}$ [Mpc] (Planck 2018)", xlim=(0.0, 2.2), ylim=(0.55, 3.3))
ax.set_title(f"Projected Linear Size vs Redshift (Tier A={n['A']}, B={n['B']}, C={n['C']})", fontsize=9.5)
ax.grid(alpha=0.22)
ax.legend(fontsize=6.8, ncol=2, loc="upper right", framealpha=0.92)
fig.tight_layout()
fig.savefig(a.out_dir / "fig2_dproj_vs_z.png", dpi=200)

# Figure 3: EMU pair counts versus shifted cores
m = json.loads((a.catalog_dir / "m_trackc_null_stress.json").read_text(encoding="utf-8"))
bins = ["60-120", "120-180", "180-300", "300-480"]
x, w = np.arange(4), 0.19
fig, ax = plt.subplots(figsize=(6.8, 3.8))
ax.bar(x - 1.5 * w, [m["real_counts"][b] for b in bins], width=w, color="#1f4e79", edgecolor="black", lw=0.4,
       label=f"Observed (N={sum(m['real_counts'].values()):,})")
for i, (k, c) in enumerate((("5-10", "#6baed6"), ("10-20", "#fd8d3c"), ("20-30", "#74c476"))):
    r = m["rings"][k]
    ax.bar(x + (i - 0.5) * w, [r["bins"][b]["null_mean"] for b in bins], width=w, capsize=2, color=c, edgecolor="black", lw=0.4,
           yerr=[r["bins"][b]["null_std"] for b in bins], label=f"Cores shifted by {k.replace('-', '–')}′ ({r['n_mc']} realizations)")
ax.set_xticks(x, [b.replace("-", "–") + "″" for b in bins])
ax.set(xlabel="Component separation", ylabel="Selected pairs (one per core)", yscale="log", ylim=(5, 1600))
ax.set_title("EMU Core–Lobe Pairs: Observed vs Shifted Cores", fontsize=9.5)
ax.grid(axis="y", alpha=0.25)
ax.legend(fontsize=7.2, loc="upper left", framealpha=0.92)
fig.tight_layout()
fig.savefig(a.out_dir / "fig3_trackc_null.png", dpi=200)
