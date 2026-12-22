#!/usr/bin/env python3
"""Draw Figures 1-10 and 12 of the paper (Figure 11: wide_search/make_desi_sample.py).

Every figure is checked before it is saved: the script stops if a legend or
label covers a data point, line or contour.
"""
import argparse
import csv
import json
import re
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.cosmology import Planck18
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from matplotlib.colors import PowerNorm
from matplotlib.text import Text
from PIL import Image
from scipy import ndimage
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist

REPO = Path(__file__).resolve().parents[1]
# One colour per meaning in every sky image (Figures 6-8 and 10-12; Figure 11 is drawn by wide_search/make_desi_sample.py).
# Yellow + = reference position, white ticks = host.
C_EMU, C_VLASS, C_FIRST = "cyan", "#ff8c00", "#39ff14"
VLASS_LEVELS = [4, 8, 16, 32, 64]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--catalog-dir", type=Path, default=REPO / "catalog")
p.add_argument("--out-dir", type=Path, default=REPO / "paper" / "pasa_paper1" / "figures")
a = p.parse_args()


def covered(fig):
    """Return the legends and labels that lie on top of drawn data."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    items = []
    for ax in fig.axes:
        leg = ax.get_legend()
        if leg:
            items.append((ax, leg, "legend", leg.get_window_extent(r)))
        for t in ax.texts:
            box = Text.get_window_extent(t, r)
            if t.get_bbox_patch():
                box = t.get_bbox_patch().get_window_extent(r)
            items.append((ax, t, repr(t.get_text()), box))
    # Hide images, grid lines and backgrounds, so that only data marks remain.
    hidden = [im for ax in fig.axes for im in ax.images + [c for c in ax.collections if c.get_gid() == "image"]]
    hidden += [g for ax in fig.axes for g in ax.get_xgridlines() + ax.get_ygridlines()]
    state = [(h, h.get_visible()) for h in hidden]
    for h, _ in state:
        h.set_visible(False)
    bad = []
    for ax, item, name, box in items:
        item.set_visible(False)
        fig.canvas.draw()
        ink = np.asarray(fig.canvas.buffer_rgba())[..., :3].min(axis=2) < 200
        item.set_visible(True)
        top = ink.shape[0]
        x0, x1 = max(int(box.x0), 0), int(np.ceil(box.x1))
        y0, y1 = max(int(top - box.y1), 0), int(np.ceil(top - box.y0))
        if ink[y0:y1, x0:x1].any():
            bad.append(f"{name} in '{ax.get_title()[:40]}'")
    for h, v in state:
        h.set_visible(v)
    return bad


def save(fig, name, dpi=200):
    bad = covered(fig)
    if bad:
        raise SystemExit(f"{name}: covers data: " + "; ".join(bad))
    # no transparency layer (journal requirement); photographic figures as JPEG to keep the files small
    if name.endswith(".jpg"):
        fig.savefig(a.out_dir / name, dpi=dpi, pil_kwargs=dict(quality=93, subsampling=0))
    else:
        fig.savefig(a.out_dir / name, dpi=dpi)
        Image.open(a.out_dir / name).convert("RGB").save(a.out_dir / name, optimize=True, dpi=(dpi, dpi))
    plt.close(fig)
    print("ok", name)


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
save(fig, "fig1_sky_distribution.png")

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
save(fig, "fig2_dproj_vs_z.png")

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
           yerr=[r["bins"][b]["null_std"] for b in bins], label=f"Cores shifted by {k.replace('-', '–')}′ ({r['n_mc']} realisations)")
ax.set_xticks(x, [b.replace("-", "–") + "″" for b in bins])
ax.set(xlabel="Component separation", ylabel="Selected pairs (one per core)", yscale="log", ylim=(5, 1600))
ax.set_title("EMU Core–Lobe Pairs: Observed vs Shifted Cores", fontsize=9.5)
ax.grid(axis="y", alpha=0.25)
ax.legend(fontsize=7.2, loc="upper left", framealpha=0.92)
fig.tight_layout()
save(fig, "fig3_trackc_null.png")

# Figure 5: B3_11 lobe pairs and sensitivity of the size to the adopted noise
RMS = 39.9e-6
hdu = fits.open(REPO / "data/casda_fits/b3/cutout-2382068-imagecube-658836.fits")[0]
img = np.squeeze(hdu.data).astype(float)
wcs = WCS(hdu.header).celestial
pix = abs(hdu.header["CDELT2"]) * 3600
prov = json.loads((a.catalog_dir / "b3_11_pair_provenance.json").read_text(encoding="utf-8"))
ra0, dec0 = prov["core_emu_component"]["ra"], prov["core_emu_component"]["dec"]
cy, cx = np.unravel_index(np.argmax(img), img.shape)
offs = lambda ra, dec: ((ra - ra0) * np.cos(np.radians(dec0)) * 3600, (dec - dec0) * 3600)
halo = [pe.withStroke(linewidth=2.2, foreground="white")]


def core_island(mask, structure):
    lab, _ = ndimage.label(mask, structure)
    return lab == lab[cy, cx]


def size_mpc(mask):
    y, x = np.nonzero(mask)
    pts = np.c_[x, y] * pix
    return pdist(pts[ConvexHull(pts).vertices]).max() * Planck18.kpc_proper_per_arcmin(1.2384).value / 60e3


full, step = np.ones((3, 3)), np.round(np.arange(-5, 5.01, 0.1), 1)
curves = []
for q in step:
    r = RMS * (1 + q / 100)
    env = core_island(img >= 3 * r, full)
    curves.append([size_mpc(env & (img >= 5 * r)), size_mpc(core_island(img >= 5 * r, full)),
                   size_mpc(core_island(img >= 5 * r, None)), size_mpc(core_island(img - np.median(img) >= 5 * r, full))])
curves = np.array(curves).T

fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.6, 4.9), gridspec_kw=dict(width_ratios=[1.18, 1]))
yy, xx = np.indices(img.shape)
E, N = offs(*wcs.pixel_to_world_values(xx, yy))
ax.pcolormesh(E, N, img * 1e6, cmap="gray_r", norm=PowerNorm(0.6, 0, 2000), shading="nearest", rasterized=True).set_gid("image")
ax.contour(E, N, img, levels=[3 * RMS], colors="#0072b2", linewidths=1.2)
ax.contour(E, N, img, levels=[5 * RMS], colors="#d55e00", linewidths=1.2)
for key, col, ls, lab in (("legacy_track_c_L1_L2", "#7b3294", "--", "Selected outer pair"), ("retained_inner_E_W", "#009e73", "-", "Adopted inner pair")):
    q = next(v for v in prov["pairs"] if v["pair"] == key)
    (x1, y1), (x2, y2) = offs(q["p_east_ra_deg"], q["p_east_dec_deg"]), offs(q["p_west_ra_deg"], q["p_west_dec_deg"])
    ax.plot([x1, x2], [y1, y2], color=col, ls=ls, lw=2.2, marker="o", mfc="white", ms=6,
            label=f"{lab} (L={q['L_arcsec']:.1f}″, p⊥={q['perp_offset_arcsec']:.1f}″)")
ax.plot([], [], color="#0072b2", lw=1.2, label="3σ contour")
ax.plot([], [], color="#d55e00", lw=1.2, label="5σ contour")
ax.plot(0, 0, "+", color="#e0b000", ms=11, mew=2, ls="none", label="Radio core")
for x, y, t, ha in ((121, 40, "L1 / P2", "center"), (74, -36, "E", "center"), (0, 25, "Core", "center"), (-32, 9, "W / L2 / P1", "left")):
    ax.text(x, y, t, ha=ha, va="bottom", fontsize=9, path_effects=halo)
ax.set(xlim=(138, -137), ylim=(-50, 56), aspect="equal", xlabel="Offset East (arcsec)", ylabel="Offset North (arcsec)")
ax.set_title("A. B3_11 Pair Comparison (ASKAP SB90028)", fontsize=11.5)
ax.legend(fontsize=8.3, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.22))
for c, col, ls, lab in zip(curves, ("#009e73", "#0072b2", "#d55e00", "#7b3294"), ("-", "-", "--", ":"),
                           ("5σ inside 3σ env.", "8-conn raw", "4-conn raw", "8-conn med-sub.")):
    bx.plot(step, c, color=col, ls=ls, lw=2.1, label=lab)
bx.axhline(0.7, color="black", ls="--", lw=1.1, label="0.70 Mpc threshold")
bx.axvline(0, color="#666666", ls=":", lw=1.0)
bx.annotate("Bridge lost, +1.32%\n(40.43 µJy/beam)", (1.36, 0.6), (1.8, 0.86), color="#0072b2", fontsize=8.5,
            arrowprops=dict(arrowstyle="->", color="#0072b2"))
bx.set(xlim=(-5, 5), ylim=(0.35, 1.25), xlabel="RMS Perturbation from 39.9 µJy/beam (%)", ylabel=r"Projected Size $D_{\rm proj}$ (Mpc)")
bx.set_title(r"B. B3_11 5$\sigma$ RMS Sensitivity ($z=1.2384$)", fontsize=11.5)
bx.grid(alpha=0.22)
bx.legend(fontsize=8.3, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16))
fig.tight_layout()
save(fig, "fig5_b311_pair_and_rms.png")

# Figure 9: DESI DR1 spectra
lines = [("SiIV", 1396.76), ("CIV", 1549.06), ("CIII]", 1908.73), ("MgII", 2798.75), ("[OII]", 3727.09), ("Hβ", 4861.33), ("[OIII]", 5006.84)]
spec = np.load(REPO / "data/figure_inputs/desi_dr1_spectra.npz")
info = (("B4_1", "main/dark hp=17666 | z=0.88656±0.00013 | ZWARN=0 | Δχ²=754.7 | QSO/LOZ", 0.886562, "MgII"),
        ("B7A_01", "main/dark hp=18678 | z=1.72020±0.00039 | ZWARN=0 | Δχ²=8361.4 | QSO/HIZ", 1.720203, "CIV"),
        ("B7A_07", "main/dark hp=17640 | z=1.05775±0.00060 | ZWARN=4 | Δχ²=8.5 | QSO/LOZ", 1.057754, "MgII"))
grid = np.arange(3600.0, 9800.0, 4.0)
fig, axes = plt.subplots(3, 1, figsize=(10.5, 8.6))
for ax, (tag, text, z, strongest) in zip(axes, info):
    num, den = np.zeros_like(grid), np.zeros_like(grid)
    for cam in "BRZ":
        w, f, iv = (spec[f"{tag}_{cam}_{q}"] for q in ("WAVELENGTH", "FLUX", "IVAR"))
        i = np.floor((w - 3600) / 4).astype(int)
        ok = (iv > 0) & np.isfinite(f) & (i >= 0) & (i < len(grid))
        np.add.at(num, i[ok], (f * iv)[ok])
        np.add.at(den, i[ok], iv[ok])
    flux = np.where(den > 0, num / np.maximum(den, 1e-30), np.nan)
    ax.plot(grid, flux, lw=0.7, color="#1f4e79")
    lo, hi = np.nanpercentile(flux, [2, 98])
    pad = max(0.3, 0.2 * (hi - lo))
    peak = np.nanmax(flux[np.abs(grid - dict(lines)[strongest] * (1 + z)) < 60])
    ax.set_ylim(lo - pad, max(hi + pad, peak + 0.4 * pad))
    for name, rest in lines:
        x = rest * (1 + z)
        if 3650 <= x <= 9750:
            ax.axvline(x, color="#c0392b", ls="--", lw=0.8, alpha=0.7)
            # Line names sit above the frame, clear of the spectrum.
            ax.text(x, 1.02, name, transform=ax.get_xaxis_transform(), fontsize=8, color="#922b21", ha="center", va="bottom")
    ax.set_title(f"{tag} — DESI DR1 {text}", fontsize=9.5, loc="left", pad=17)
    ax.set_ylabel("Flux [10⁻¹⁷ erg/s/cm²/Å]", fontsize=8.5)
    ax.grid(alpha=0.2)
axes[-1].set_xlabel("Observed Wavelength [Å]", fontsize=9.5)
fig.tight_layout()
save(fig, "fig9_desi_dr1_spectra.png", dpi=160)

# Figure 10: optical images with VLASS contours
warnings.simplefilter("ignore", FITSFixedWarning)
ZPH = r"$z_{\rm phot}$"
panels = (("B7A_04_wide", "B7A_04 (5.5′×5.5′)", ((356.05494, -11.29818, "Core"), (356.038871, -11.310094, "P1"), (356.075121, -11.275615, "P2"))),
          ("B7A_04_P1", "B7A_04 P1 (45″×45″), AllWISE/D22 z=0.66", ()), ("B7A_04_P2", "B7A_04 P2 (45″×45″), AllWISE/D22 z=1.03", ()),
          ("B3_4_L1", f"B3_4 L1 (45″×45″), W1−W2=+1.35, {ZPH}=1.15", ()), ("num13_L1", f"#13 L1 (45″×45″), W1−W2=+0.88, {ZPH}=0.42", ()),
          ("B5C_01_S", f"B5C_01 south lobe (60″×60″), {ZPH}=1.28", ((34.594721, -8.342586, "FIRST"),)))


def sky_axes(ax, half, step):
    t = np.arange(-step * (half // step), half, step)
    ax.set(xlim=(half, -half), ylim=(-half, half), xticks=t, yticks=t)
    ax.tick_params(labelsize=8, length=2)


def overlay(ax, tag, title, marks):
    with fits.open(REPO / f"data/figure_inputs/{tag}_vlass1.2.fits") as f:
        d, w = np.squeeze(f[0].data).astype(float), WCS(f[0].header).celestial
    mad = 1.4826 * np.nanmedian(np.abs(d - np.nanmedian(d)))
    snr = (d - np.nanmedian(d)) / mad
    ny, nx = d.shape
    ra0, dec0 = w.pixel_to_world_values((nx - 1) / 2, (ny - 1) / 2)  # both images are centred on the marked position
    iy, ix = np.indices(d.shape)
    al, de = w.pixel_to_world_values(ix, iy)
    off = lambda ra, dec: ((ra - ra0) * np.cos(np.radians(dec0)) * 3600, (dec - dec0) * 3600)
    X, Y = off(al, de)
    half = np.ptp(Y[:, nx // 2]) / 2 * ny / (ny - 1)
    ax.imshow(np.asarray(Image.open(REPO / f"data/figure_inputs/{tag}_ls-dr10.jpg")), extent=[half, -half, -half, half])
    lv = [v for v in VLASS_LEVELS if v < 0.98 * np.nanmax(snr)]
    if lv:
        ax.contour(X, Y, snr, levels=lv, colors=C_VLASS, linewidths=1.1).set(path_effects=[pe.withStroke(linewidth=2.2, foreground="black")])
    ax.plot(0, 0, "+", color="black", ms=14, mew=2.8)
    ax.plot(0, 0, "+", color="yellow", ms=12, mew=1.3)
    for ra, dec, lab in marks:
        x, y = off(ra, dec)
        first = lab == "FIRST"
        if first:  # an open ring keeps the faint source visible
            ax.plot(x, y, "o", color=C_FIRST, mfc="none", ms=17, mew=1.2)
        ax.annotate(lab, (x, y), (14, -16) if first else (12, 0), textcoords="offset points", color=C_FIRST if first else "white", fontsize=9,
                    va="center", path_effects=[pe.withStroke(linewidth=2, foreground="black")])
    ax.set_title(f"{title}\nVLASS peak={np.nanmax(snr):.1f}σ (RMS={mad * 1e6:.0f} µJy/beam)", fontsize=9)
    sky_axes(ax, half, 60 if half > 100 else 15)


def sky_figure(fig, axes, text, name):
    for q in axes[1]:
        q.set_xlabel("ΔRA (arcsec)", fontsize=9)
    for q in axes[:, 0]:
        q.set_ylabel("ΔDec (arcsec)", fontsize=9)
    fig.suptitle(text + "\nNorth up, east left", fontsize=11, y=0.985)
    fig.tight_layout(rect=[0, 0, 1, 0.985])
    save(fig, name, dpi=150)


fig, axes = plt.subplots(2, 3, figsize=(13.2, 8.8))
for ax, q in zip(axes.flat, panels):
    overlay(ax, *q)
sky_figure(fig, axes, "LS-DR10 images. Orange: VLASS 1.2 (3 GHz) at 4, 8, 16, 32, 64σ. Yellow +: marked position. Green circle: FIRST source.", "fig10_b7a04_b34_overlays.png")

# Figure 12: systems excluded because a lobe has its own host
excluded = read("excluded_lobe_hosts.csv")
panels = (("num1_wide", "#1", "b1/cutout-2381914-imagecube-397312.fits"), ("num1_SE", f"#1 southeastern peak (60″×60″), {ZPH}=1.55", ()), ("num1_NW", f"#1 northwestern peak (60″×60″), {ZPH}=1.34", ()),
          ("num29_wide", "#29", "b1/cutout-2381925-imagecube-175047.fits"), ("num29_N", "#29 northern peak (60″×60″), DESI z=0.3714", ()), ("B5C_02_S", f"B5C_02 southern peak (60″×60″), {ZPH}=0.89", ()))
fig, axes = plt.subplots(2, 3, figsize=(13.2, 8.8))
for ax, (tag, title, extra) in zip(axes.flat, panels):
    if not isinstance(extra, str):
        overlay(ax, tag, title, extra)
        continue
    row = next(q for q in excluded if q["name"].startswith(title + " "))
    ra, dec, rms = float(row["host_ra_deg"]), float(row["host_dec_deg"]), float(row["rms_uJy"]) * 1e-6
    with fits.open(REPO / "data/casda_fits" / extra) as f:
        d, w = np.squeeze(f[0].data).astype(float), WCS(f[0].header).celestial
    iy, ix = np.indices(d.shape)
    al, de = w.pixel_to_world_values(ix, iy)
    ax.imshow(np.asarray(Image.open(REPO / f"data/figure_inputs/{tag}_ls-dr10.jpg")), extent=[200, -200, -200, 200])
    ax.contour((al - ra) * np.cos(np.radians(dec)) * 3600, (de - dec) * 3600, d / rms, levels=[3, 5, 10, 20, 40, 80, 160, 320], colors=C_EMU, linewidths=0.8)
    for q in (([0, 0], [15, 29]), ([15, 29], [0, 0])):  # host
        ax.plot(*q, color="white", lw=1.6, path_effects=[pe.withStroke(linewidth=3, foreground="black")])
    sky_axes(ax, 190, 60)
    ax.set_title(f"{title} (380″×380″), host z={row['z']}\nEMU RMS={rms * 1e6:.0f} µJy/beam", fontsize=9)
sky_figure(fig, axes, "LS-DR10 images. Cyan: EMU at 3, 5, 10, 20, … 320σ. Orange: VLASS 1.2 at 4, 8, 16, 32, 64σ. Yellow +: EMU peak. White ticks: host.", "fig12_excluded_lobes.jpg")

# Figure 4: effect of the mask definition
fig, axes = plt.subplots(3, 3, figsize=(10.26, 9.54), gridspec_kw=dict(hspace=0.3, wspace=0.12))
fig.subplots_adjust(left=0.075, right=0.985, top=0.905, bottom=0.05)
cols = (("8conn_core_raw_5s", "8-conn / raw (5σ)"), ("4conn_core_raw_5s", "4-conn / raw (5σ)"), ("8conn_core_medsub_5s", "8-conn / med-sub (5σ)"))
sens = read("mask_sensitivity.csv")
for i, (tag, z, stem) in enumerate((("#3", 1.0539, "s3"), ("#18", 0.4841, "s18"), ("B3_11", 1.2384, "b3_11"))):
    rows = {q["convention"]: q for q in sens if q["tag"] == tag}
    q0 = rows["8conn_core_raw_3s"]
    fname = next((REPO / "data/casda_fits").rglob(q0["fits_file"]))
    d = np.squeeze(fits.getdata(fname)).astype(float) * 1e6
    rms = float(q0["rms_used_uJy"])
    mask = lambda c: np.squeeze(fits.getdata(a.catalog_dir / "masks" / f"{stem}_{c}.fits")).astype(float)
    ref = mask("8conn_core_raw_3s")
    y, x = np.nonzero(ref)
    ny, nx = d.shape
    x0, x1, y0, y1 = max(x.min() - 22, 0), min(x.max() + 22, nx - 1), max(y.min() - 22, 0), min(y.max() + 22, ny - 1)
    w4 = WCS(fits.getheader(fname)).celestial
    cat = next(q for q in t1 if q["name"] == q0["name"])
    px, py = w4.world_to_pixel_values(float(cat["radio_ra_deg"]), float(cat["radio_dec_deg"]))
    for j, (conv, title) in enumerate(cols):
        ax, q = axes[i, j], rows[conv]
        ax.imshow(d, origin="lower", cmap="gray_r", vmin=0, vmax=40 * rms)
        ax.contour(ref, levels=[0.5], colors="#0072b2", linewidths=1.1)
        ax.contour(mask(conv), levels=[0.5], colors="#d55e00", linewidths=1.3)
        ax.plot(px, py, "+", color="#ffd700", ms=9, mew=1.3)
        ax.set(xlim=(x0, x1), ylim=(y0, y1), xticks=[], yticks=[], xlabel=f"LAS={float(q['las_arcsec']):.1f}\"  |  D={float(q['d_proj_mpc']):.3f} Mpc")
        if i == 0:
            ax.set_title(title, fontsize=10.5)
        if j == 0:
            ax.set_ylabel(f"{q0['name']}\nz={z}, σ={rms:.1f} µJy")
fig.suptitle("Mask & Connectivity Sensitivity at 5σ (blue: 3σ 8-conn ref.; orange: selected 5σ mask; +: radio core)", fontsize=11, y=0.965)
save(fig, "fig4_mask_sensitivity.png")

# Figures 6-8: multi-wavelength cutouts
IN = REPO / "data/figure_inputs"
where = json.loads((IN / "positions.json").read_text(encoding="utf-8"))


def grid_on_sky(c, half, n):
    x, y = np.meshgrid(np.linspace(half, -half, n), np.linspace(-half, half, n))
    return c.spherical_offsets_by(x * u.arcsec, y * u.arcsec)


def sample(path, sky):
    data, header = fits.getdata(path, header=True)
    data = np.squeeze(data).astype(float)
    x, y = WCS(header).celestial.world_to_pixel(sky)
    return ndimage.map_coordinates(data, [y, x], order=1, cval=np.nan), data, WCS(header).celestial


def offset(c, radec):
    x, y = c.spherical_offsets_to(SkyCoord(*radec, unit="deg"))
    return x.arcsec, y.arcsec


def target(ax, s1, s2):
    ax.scatter(0, 0, c="black", s=s1, marker="+", lw=3.0, zorder=9)
    ax.scatter(0, 0, c="yellow", s=s2, marker="+", lw=1.38, zorder=10)


for key, labels, cutout, name in (("B3_11", ("E", "W", "out"), "b3/cutout-2382068-imagecube-658836.fits", "fig6_b311_multiwave.png"),
                                  ("M12", ("P1", "L1", "P2"), "b2/cutout-2382027-imagecube-365174.fits", "fig7_m12_multiwave.png")):
    rms = float(next(q for q in read("measurements_by_fits.csv") if q["source_name"].startswith(key + " "))["rms_uJy"])
    fig, axes = plt.subplots(3, 4, figsize=(11.3, 8.95))
    fig.subplots_adjust(left=0.065, right=0.98, top=0.888, bottom=0.093, wspace=0.08, hspace=0.11)
    title = next(q["name"] for q in t1 + excluded if q["name"].startswith(key + " ")).split()[1]
    fig.text(0.064, 0.961, f"{key}   /   {title}", fontsize=17, weight="bold", color="#103557")
    fig.text(0.064, 0.932, "Matched sky positions    •    East to the left, north up    •    Offsets in arcsec", fontsize=10, color="#40586b")
    for i, lab in enumerate(labels):
        c = SkyCoord(*where["positions"][f"{key}_{lab}"], unit="deg")
        sky, ext = grid_on_sky(c, 19, 230), [19, -19, -19, 19]
        radio = sample(REPO / "data/casda_fits" / cutout, sky)[0] * 1e6 / rms
        vl, full_v, wv = sample(IN / f"{key}_vlass1.2.fits.gz", sky)
        iy, ix = np.indices(full_v.shape)
        x, y = wv.world_to_pixel(c)
        r = np.hypot(ix - x, iy - y) * 0.8
        ann = full_v[(r > 26) & (r < 56) & np.isfinite(full_v)]
        sn = (vl - np.median(ann)) / (1.4826 * np.median(np.abs(ann - np.median(ann))))
        images = (radio, sn, sample(IN / f"{key}_{lab}_lsdr10_r.fits.gz", sky)[0], sample(IN / f"{key}_unwise_w1.fits.gz", sky)[0])
        for j, arr in enumerate(images):
            ax = axes[i, j]
            if j < 2:
                show = np.arcsinh(arr / 3)
                lo, hi = -0.7, max(1.3, np.nanpercentile(show, 99.96))
            else:
                med = np.nanmedian(arr)
                show = np.arcsinh((arr - med) / max(1.4826 * np.nanmedian(np.abs(arr - med)), 1e-10))
                lo, hi = -1.3, max(2, np.nanpercentile(show, 99.85))
            ax.imshow(show, origin="lower", extent=ext, cmap="gray", vmin=lo, vmax=hi)
            if j > 1 and np.nanmax(sn) > VLASS_LEVELS[0]:
                ax.contour(sn, origin="lower", extent=ext, levels=VLASS_LEVELS, colors=C_VLASS, linewidths=0.9)
            if j == 1:
                for q in where["first"][key]:
                    x, y = offset(c, q)
                    if max(abs(x), abs(y)) < 19:
                        ax.scatter(x, y, s=230, facecolors="none", edgecolors=C_FIRST, lw=1.4)
            target(ax, 105, 78)
            ax.set(xlim=(19, -19), ylim=(-19, 19), xticks=[15, 0, -15], yticks=[-15, 0, 15])
            ax.tick_params(labelsize=8, labelleft=j == 0, labelbottom=i == 2, length=2)
            if i == 0:
                ax.set_title(("ASKAP / EMU", "VLASS 1.2", "Legacy DR10 / r", "unWISE neo7 / W1")[j], fontsize=11, weight="bold")
            if j == 0:
                ax.set_ylabel("L1" if lab == "out" else lab, weight="bold", fontsize=12)
    fig.text(0.065, 0.03, "Yellow +  marked position     •     Green circles  FIRST sources     •     Orange  VLASS at 4, 8, 16, 32, 64 × local MAD scale     •     Display stretches vary.", fontsize=9)
    save(fig, name, dpi=160)

c = SkyCoord(*where["positions"]["B7A_09"], unit="deg")
sky, ext = grid_on_sky(c, 90, 500), [90, -90, -90, 90]
rms = float(next(q for q in read("measurements_by_fits.csv") if q["source_name"].startswith("B7A_09 "))["rms_uJy"])
im, raw, _ = sample(REPO / "data/casda_fits/b7/cutout-2415558-imagecube-658836.fits", sky)
emu = (im - np.nanmedian(raw)) * 1e6 / rms
im, raw, _ = sample(IN / "B7A_09_vlass1.2.fits.gz", sky)
vlass = (im - np.nanmedian(raw)) / (1.4826 * np.nanmedian(np.abs(raw - np.nanmedian(raw))))
im, raw, _ = sample(IN / "B7A_09_unwise_w1.fits.gz", sky)
w1 = (im - np.nanmedian(raw)) / np.nanstd(raw)
fig, axes = plt.subplots(1, 3, figsize=(12, 4.7))
fig.subplots_adjust(left=0.055, right=0.985, bottom=0.155, top=0.86, wspace=0.1)
for i, (ax, im, title) in enumerate(zip(axes, (emu, vlass, w1), ("EMU 943 MHz", "VLASS 1.2", "unWISE W1 + EMU contours"))):
    ax.imshow(np.arcsinh(im / (3 if i != 2 else 0.16)), extent=ext, origin="lower", cmap="gray",
              vmin=-0.65 if i != 2 else -1, vmax=(4, 3, 3)[i])
    if i == 2:
        ax.contour(emu, levels=[5, 20, 100], colors=C_EMU, linewidths=0.9, extent=ext, origin="lower")
    for q in where["vlass_lobes"]["B7A_09"]:
        ax.scatter(*offset(c, q), s=60, facecolor="none", edgecolor=C_VLASS, lw=1.3)
    target(ax, 135, 105)
    ax.set_title(title, fontsize=11)
    ax.set(xticks=[60, 30, 0, -30, -60], yticks=[-60, -30, 0, 30, 60])
    ax.tick_params(labelsize=8, labelleft=i == 0)
fig.text(0.054, 0.944, "B7A_09   /   J025323–1200", fontsize=15, color="#133951", weight="bold")
fig.text(0.05, 0.056, "North up, east left   •   Offsets in arcsec   •   Yellow +  core   •   Orange circles  VLASS components   •   Cyan  EMU 5, 20, 100 × RMS", fontsize=10)
save(fig, "fig8_b7a09_vlass.png", dpi=170)
