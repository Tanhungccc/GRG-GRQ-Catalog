#!/usr/bin/env python3
"""Generate publication figures for Paper #1 (PASA) strictly from verified catalog JSON."""
import json
import os
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"d:\Radio Telescope\grg discovery"
CAT_PATH = os.path.join(ROOT, "results", "phase5", "paper1_master_grg_catalog.json")
TC_PATH = os.path.join(ROOT, "results", "phase5", "track_c_null_fixed.json")
OUT_DIR = os.path.join(ROOT, "paper", "pasa_paper1", "figures")
os.makedirs(OUT_DIR, exist_ok=True)

with open(CAT_PATH, encoding="utf-8") as f:
    cat = json.load(f)
with open(TC_PATH, encoding="utf-8") as f:
    tc = json.load(f)

def parse_radec_from_name(name):
    """Parse RA/Dec in degrees from JHHMMSS[+-]DDMM(SS) or Jdeg-deg format."""
    m_deg = re.search(r"J(\d{1,3}\.\d+)([+-]\d{1,2}\.\d+)", name)
    if m_deg:
        return float(m_deg.group(1)), float(m_deg.group(2))
    m_hms = re.search(r"J(\d{2})(\d{2})(\d{2}(?:\.\d+)?)([+-])(\d{2})(\d{2})(\d{2}(?:\.\d+)?)?", name)
    if m_hms:
        hh, mm, ss = float(m_hms.group(1)), float(m_hms.group(2)), float(m_hms.group(3))
        sign = 1.0 if m_hms.group(4) == "+" else -1.0
        dd, dm = float(m_hms.group(5)), float(m_hms.group(6))
        ds = float(m_hms.group(7)) if m_hms.group(7) else 0.0
        ra = (hh + mm / 60.0 + ss / 3600.0) * 15.0
        dec = sign * (dd + dm / 60.0 + ds / 3600.0)
        return ra, dec
    raise ValueError(f"Cannot parse RA/Dec from: {name}")

def parse_d_mid(d_str):
    nums = re.findall(r"\d+\.\d+", str(d_str))
    if not nums:
        return np.nan, np.nan, np.nan
    # Take first range (primary D_3sigma/5sigma)
    v1 = float(nums[0])
    v2 = float(nums[1]) if len(nums) >= 2 and "-" in str(d_str).split()[0] else v1
    lo, hi = min(v1, v2), max(v1, v2)
    return 0.5 * (lo + hi), lo, hi

def parse_z_val(z_val):
    if isinstance(z_val, (int, float)):
        return float(z_val), 0.0
    s = str(z_val)
    m = re.match(r"(\d+\.\d+)(?:±(\d+\.\d+))?", s)
    if m:
        return float(m.group(1)), float(m.group(2)) if m.group(2) else 0.0
    return np.nan, 0.0

def wrap_ra_180(ra_deg):
    return ra_deg - 360.0 if ra_deg > 180.0 else ra_deg

t1 = cat["table1_zspec_grgs"]
t2 = cat["table2_zphot_candidates"]
known = cat["known_redetected"]

# Global clean publication style
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10.5,
    "axes.linewidth": 0.9,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "savefig.dpi": 240,
})

# ---- Figure 1: Equatorial Sky Distribution (RA/Dec) ----
fig, ax = plt.subplots(figsize=(8.6, 4.6))
t1_ra, t1_dec = zip(*[(wrap_ra_180(parse_radec_from_name(r["name"])[0]), parse_radec_from_name(r["name"])[1]) for r in t1])
t2_ra, t2_dec = zip(*[(wrap_ra_180(parse_radec_from_name(r["name"])[0]), parse_radec_from_name(r["name"])[1]) for r in t2])
k_ra, k_dec = zip(*[(wrap_ra_180(parse_radec_from_name(r["name"])[0]), parse_radec_from_name(r["name"])[1]) for r in known])

# South Galactic Pole (J2000: RA=12.8595 deg, Dec=-27.1283 deg)
ax.scatter([12.8595], [-27.1283], marker="*", s=240, color="#E69F00", edgecolor="black", lw=0.7, zorder=4, label="South Galactic Pole (SGP)")
ax.scatter(t2_ra, t2_dec, s=52, marker="s", facecolors="none", edgecolors="#0072B2", lw=1.4, zorder=5, label=f"Table 2: $z_{{\\rm phot}}$ candidates ($N={len(t2)}$)")
ax.scatter(t1_ra, t1_dec, s=58, marker="o", color="#D55E00", edgecolor="white", lw=0.5, zorder=6, label=f"Table 1: $z_{{\\rm spec}}$ GRGs ($N={len(t1)}$)")
ax.scatter(k_ra, k_dec, s=75, marker="D", color="#666666", edgecolor="black", lw=0.6, zorder=5, label=f"Re-detected prior GRG ($N={len(known)}$)")

ax.set_xlim(92, -55)  # Astronomical RA increases to the left
ax.set_ylim(-42, 4)
ax.set_xlabel("Right Ascension J2000 (deg)")
ax.set_ylabel("Declination J2000 (deg)")
ax.set_title("Sky Distribution of the 44 Candidate ASKAP GRG/GRQ Systems (Catalog v1.6.1-rev3)")
ax.grid(True, linestyle="--", alpha=0.35)
ax.legend(loc="lower left", fontsize=8.8, frameon=True, framealpha=0.92)
fig.tight_layout()
f1 = os.path.join(OUT_DIR, "fig1_sky_distribution.png")
fig.savefig(f1, bbox_inches="tight")
plt.close(fig)

# ---- Figure 2: Projected Linear Size D_proj vs Redshift z ----
fig, ax = plt.subplots(figsize=(8.0, 4.9))
t1_z, t1_d, t1_lo, t1_hi = [], [], [], []
for r in t1:
    zv, _ = parse_z_val(r["z"])
    dm, lo, hi = parse_d_mid(r["d_mpc"])
    t1_z.append(zv); t1_d.append(dm); t1_lo.append(dm - lo); t1_hi.append(hi - dm)

t2_z, t2_ze, t2_d, t2_lo, t2_hi = [], [], [], [], []
for r in t2:
    zv, ze = parse_z_val(r["z"])
    dm, lo, hi = parse_d_mid(r["d_mpc"])
    t2_z.append(zv); t2_ze.append(ze); t2_d.append(dm); t2_lo.append(dm - lo); t2_hi.append(hi - dm)

ax.axhline(0.7, color="#222222", linestyle="--", lw=1.2, label="Canonical GRG threshold ($0.7\\,\\mathrm{Mpc}$)")
ax.errorbar(
    t2_z, t2_d, xerr=t2_ze, yerr=[t2_lo, t2_hi],
    fmt="s", ms=6.0, mfc="none", mec="#0072B2", ecolor="#0072B2", elinewidth=0.9, capsize=2.2,
    alpha=0.9, zorder=4, label=f"Table 2: $z_{{\\rm phot}}$ candidates ($N={len(t2)}$)"
)
ax.errorbar(
    t1_z, t1_d, yerr=[t1_lo, t1_hi],
    fmt="o", ms=6.2, mfc="#D55E00", mec="white", mew=0.4, ecolor="#D55E00", elinewidth=1.0, capsize=2.0,
    zorder=5, label=f"Table 1: $z_{{\\rm spec}}$ GRGs ($N={len(t1)}$)"
)

ax.set_xlim(0.05, 2.55)
ax.set_ylim(0.50, 2.85)
ax.set_xlabel("Redshift ($z$)")
ax.set_ylabel("Projected Linear Size $D_{\\rm proj}$ (Mpc)")
ax.set_title("Projected Linear Size vs. Redshift (Planck 2018 Cosmology)")
ax.grid(True, linestyle="--", alpha=0.35)
ax.legend(loc="upper right", fontsize=8.9, frameon=True, framealpha=0.92)
fig.tight_layout()
f2 = os.path.join(OUT_DIR, "fig2_dproj_vs_z.png")
fig.savefig(f2, bbox_inches="tight")
plt.close(fig)

# ---- Figure 3: Track C Real Pairs vs Null Baselines ----
bins = [b["bin"] + '"' for b in tc["bins"]]
real = np.array([b["real"] for b in tc["bins"]], dtype=float)
perp = np.array([b["perp90_fixed"] for b in tc["bins"]], dtype=float)
az_m = np.array([b["az_mc20_mean"] for b in tc["bins"]], dtype=float)
az_s = np.array([b["az_mc20_std"] for b in tc["bins"]], dtype=float)

x = np.arange(len(bins))
w = 0.27
fig, ax = plt.subplots(figsize=(7.6, 4.5))
ax.bar(x - w, real, width=w, color="#D55E00", label="Observed aligned pairs")
ax.bar(x, perp, width=w, color="#56B4E9", label="Perpendicular ($90^\\circ$) control")
ax.bar(x + w, az_m, width=w, yerr=az_s, capsize=3, color="#888888", label="Azimuthal MC null ($20\\times$, $\\pm 1\\sigma$)")

# Annotate 60-120" excess
r_az = tc["bins"][0]["ratio_az"]
p_az = tc["bins"][0]["p_az"]
ax.text(x[0] - w, real[0] + 22, f"{r_az:.2f}x\n($p_{{\\rm Pois}}={p_az:.1e}$;\n$p_{{\\rm perm}}\\geq 0.048$)", ha="center", va="bottom", fontsize=7.2, color="#A63603", fontweight="bold")

ax.set_xticks(x)
ax.set_xticklabels(bins)
ax.set_xlabel("Angular Separation Bin")
ax.set_ylabel("Pair Count")
ax.set_title(f"Track C Candidate Separation vs. Null Controls ({tc['n_cores']:,} cores, {tc['n_groups']:,} groups)")
ax.grid(True, axis="y", linestyle="--", alpha=0.35)
ax.legend(loc="upper left", fontsize=8.7, frameon=True, framealpha=0.92)
fig.tight_layout()
f3 = os.path.join(OUT_DIR, "fig3_trackc_null.png")
fig.savefig(f3, bbox_inches="tight")
plt.close(fig)

print("Generated PASA figures:")
for fp in (f1, f2, f3):
    print(f"  {fp} ({os.path.getsize(fp):,} bytes)")
