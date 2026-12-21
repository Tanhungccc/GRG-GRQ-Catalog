import glob
import io
import json
import os
import urllib.request
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image

audit = json.load(open(r'd:\Radio Telescope\grg discovery\results\phase5\table1_interloper_audit.json', encoding='utf-8'))
sky = {r['name']: r for r in json.load(open(r'D:\tmp\grg_cache\sky_globe_data.json', encoding='utf-8'))['t1']}
fits_idx = {}
for root_dir in [r'D:\tmp\grg_cache', r'd:\Radio Telescope\grg discovery']:
    for p in glob.glob(os.path.join(root_dir, '**', '*.fits'), recursive=True):
        fits_idx[os.path.basename(p)] = p

targets = ['J023435.8', '#13', '#18', 'N6', 'N8', 'M14', '#23', '#11', 'B5C_11']
recs = [s for s in audit['systems'] if any(s['name'].startswith(t) for t in targets)]

def fetch_ls(ra, dec, fov_arcmin, size=280):
    ps = (fov_arcmin * 60.0) / float(size)
    u = f"https://www.legacysurvey.org/viewer/cutout.jpg?ra={ra:.5f}&dec={dec:.5f}&size={size}&layer=ls-dr10&pixscale={ps:.4f}"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20) as r:
            raw = r.read()
        if len(raw) > 500:
            return np.array(Image.open(io.BytesIO(raw)))
    except Exception:
        pass
    return None

fig, axes = plt.subplots(3, 3, figsize=(14.5, 14.5))
axes = axes.flatten()
for i, rec in enumerate(recs):
    ax = axes[i]
    nm = rec['name']
    sc = sky[nm]
    hra, hdec = float(sc['ra']), float(sc['dec'])
    fpath = fits_idx.get(rec['fits'])
    fov = 6.5
    if fpath:
        with fits.open(fpath) as hdul:
            data = np.squeeze(hdul[0].data).astype(float)
            wcs = WCS(hdul[0].header).celestial
        vals = data[np.isfinite(data)]
        med = float(np.median(vals))
        rms = float(np.median(np.abs(vals - med)) * 1.4826)
        img = data - med
        ny, nx = img.shape
        yy, xx = np.mgrid[0:ny, 0:nx]
        wra, wdec = wcs.pixel_to_world_values(xx, yy)
        dra = ((wra - hra + 180) % 360 - 180) * np.cos(np.deg2rad(hdec)) * 3600.0
        ddec = (wdec - hdec) * 3600.0
        fov = min(8.5, max(5.2, (np.nanmax(np.abs(dra)) * 2.0) / 60.0))
    else:
        dra = ddec = img = None

    ls = fetch_ls(hra, hdec, fov, 280)
    half = fov * 30.0
    if ls is not None:
        ax.imshow(ls, extent=[half, -half, -half, half], origin='upper')
    else:
        ax.set_facecolor('#111827')
    if img is not None:
        try:
            ax.contour(dra, ddec, img, levels=np.array([3, 5, 10, 20, 40]) * rms, colors='cyan', linewidths=0.8, alpha=0.92)
        except Exception:
            pass
    ax.plot(0, 0, '+', color='lime', ms=12, mew=2.0)
    for pk, col in zip(rec['peaks'], ['#ff4d6d', '#fbbf24']):
        dx = ((pk['ra'] - hra + 180) % 360 - 180) * np.cos(np.deg2rad(hdec)) * 3600.0
        dy = (pk['dec'] - hdec) * 3600.0
        ax.plot(dx, dy, 'x', color=col, ms=12, mew=2.5)
        ax.text(dx, dy + half * 0.08, f"{pk['label']}({pk['r_host_arcsec']:.0f}\")", color=col, fontsize=8.5, ha='center', fontweight='bold')
    ax.set_xlim(half, -half)
    ax.set_ylim(-half, half)
    ax.set_title(f"{nm} ({rec['isl']}, z={rec['z']:.3f}, {rec['d_mpc']}Mpc)\nP1(red x), P2(amber x), HOST(green +)", fontsize=8.5, pad=4)
    ax.tick_params(labelsize=7)

fig.suptitle("Full-Field Verification of 9 Flagged Table 1 GRGs — Are P1/P2 REAL Lobes or Detached Field Dots?", fontsize=12.5, y=0.992)
plt.tight_layout(rect=[0, 0, 1, 0.975])
out_p = r'D:\tmp\grg_cache\t1_unwise_zooms\t1_9_flagged_fullfield.png'
fig.savefig(out_p, dpi=120)
plt.close(fig)
print("Saved", out_p)
