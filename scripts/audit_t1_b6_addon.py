import io
import json
import os
import urllib.parse
import urllib.request
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image

b6_spec = {s['id']: s for s in json.load(open(r'D:\tmp\grg_cache\casda_17_b6_spec.json', encoding='utf-8'))}
b6_meas = {m['id']: m for m in json.load(open(r'd:\Radio Telescope\grg discovery\results\phase5\casda_p5_b6_measurements.json', encoding='utf-8'))}

def vq(src, ra, dec, rs=7.0, cols=''):
    u = f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={urllib.parse.quote(src)}&-c={ra:.6f}%20{dec:.6f}&-c.rs={rs:.1f}&-out={urllib.parse.quote(cols)}&-out.max=3"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=18) as r:
            txt = r.read().decode('utf-8', errors='replace')
        rows, hdr = [], None
        for l in txt.splitlines():
            if not l.strip() or l.startswith('#'): continue
            parts = l.split('\t')
            if hdr is None: hdr = [p.strip() for p in parts]; continue
            if set(parts[0].strip()) <= {'-', ' '} and len(parts[0].strip()) >= 3: continue
            if 'deg' in parts[0] or 'mas' in ''.join(parts): continue
            rows.append(dict(zip(hdr, [p.strip() for p in parts])))
        return rows
    except Exception:
        return []

def fetch_jpg(ra, dec, layer, fov=45.0, size=200):
    ps = fov / float(size)
    u = f"https://www.legacysurvey.org/viewer/cutout.jpg?ra={ra:.6f}&dec={dec:.6f}&size={size}&layer={layer}&pixscale={ps:.4f}"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=16) as r:
            raw = r.read()
        if len(raw) > 500:
            return np.array(Image.open(io.BytesIO(raw)))
    except Exception:
        pass
    return None

ids = ['B6C_06', 'B6C_10', 'B6C_01']
pairs = []
for bid in ids:
    s = b6_spec[bid]
    m = b6_meas[bid]
    fpath = os.path.join(r'D:\tmp\grg_cache\casda_p5_b6', m['file'])
    for lbl, ra, dec in [('L1', s['l1_ra'], s['l1_dec']), ('L2', s['l2_ra'], s['l2_dec'])]:
        mq = vq('VII/294/catalog', ra, dec, 7.0, 'Name,Type,z,Rmag')
        sdq = vq('VII/289/dr16q', ra, dec, 7.0, 'SDSS,z,iMAG')
        gaia = vq('I/355/gaiadr3', ra, dec, 5.0, 'Plx,e_Plx,Gmag')
        flag = ''
        if mq: flag += f"MQ:{mq[0].get('Name','')} z={mq[0].get('z','')} "
        if sdq: flag += f"SDSSQ:{sdq[0].get('z','')} "
        if gaia:
            try:
                plx, eplx, gm = float(gaia[0].get('Plx','0')), max(0.01, float(gaia[0].get('e_Plx','1'))), float(gaia[0].get('Gmag','99'))
                if abs(plx)/eplx < 3.0 and gm < 21: flag += f"GAIA:G={gm:.1f} "
            except Exception: pass
        print(f"{bid} {s['jname']:14s} {lbl}: {'FLAG '+flag if flag else 'CLEAN'}")
        pairs.append((bid, s['jname'], s['z'], lbl, ra, dec, fpath, flag.strip()))

fig, axes = plt.subplots(len(pairs), 2, figsize=(9.2, 3.1 * len(pairs)))
for ri, (bid, jn, z, lbl, ra, dec, fpath, flag) in enumerate(pairs):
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
    dra = ((wra - ra + 180) % 360 - 180) * np.cos(np.deg2rad(dec)) * 3600.0
    ddec = (wdec - dec) * 3600.0
    for ci, (lyr, sz) in enumerate([('ls-dr10', 200), ('unwise-neo7', 90)]):
        ax = axes[ri, ci]
        im = fetch_jpg(ra, dec, lyr, 45.0, sz)
        if im is not None:
            ax.imshow(im, extent=[22.5, -22.5, -22.5, 22.5], origin='upper')
        else:
            ax.set_facecolor('#111827')
        try:
            ax.contour(dra, ddec, img, levels=np.array([3, 5, 10, 20, 40]) * rms, colors='cyan', linewidths=0.85, alpha=0.9)
        except Exception:
            pass
        ax.plot(0, 0, '+', color='lime', ms=10, mew=1.8)
        ax.set_xlim(22.5, -22.5)
        ax.set_ylim(-22.5, 22.5)
        ax.set_title(f"{bid} {jn} {lbl} [{lyr}] {flag}\n(z={z:.3f})", fontsize=8.0, pad=3)
        ax.tick_params(labelsize=6.5)

fig.suptitle("Table 1 Batch 6 Winners (B6C_06, B6C_10, B6C_01) unWISE-neo7 Zooms — Sheet 6", fontsize=11, y=0.994)
plt.tight_layout(rect=[0, 0, 1, 0.98], h_pad=1.6)
out_p = r'D:\tmp\grg_cache\t1_unwise_zooms\t1_unwise_sheet6_b6.png'
fig.savefig(out_p, dpi=115)
plt.close(fig)
print("Saved", out_p)
