import glob
import io
import json
import math
import os
import time
import urllib.parse
import urllib.request
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image
from scipy.ndimage import maximum_filter

cat = json.load(open(r'd:\Radio Telescope\grg discovery\results\phase5\paper1_master_grg_catalog.json', encoding='utf-8'))
sky = json.load(open(r'D:\tmp\grg_cache\sky_globe_data.json', encoding='utf-8'))
b6_spec = {s['id']: s for s in json.load(open(r'D:\tmp\grg_cache\casda_17_b6_spec.json', encoding='utf-8'))}

sky_map = {r['name']: r for r in sky['t1']}

# Index all local FITS files in D:\tmp\grg_cache and workspace
fits_idx = {}
for root_dir in [r'D:\tmp\grg_cache', r'd:\Radio Telescope\grg discovery']:
    for p in glob.glob(os.path.join(root_dir, '**', '*.fits'), recursive=True):
        fits_idx[os.path.basename(p)] = p

# Manual fallback lookup for Phase4_v2 FITS if filename not stored
p4_hints = {
    'J234258.7-292203': 'j234258',
    'J023435.8-380015': 'j023435',
    'J000416.7-290235': 'j000416',
}

def find_fits(r):
    fn = r.get('file', '')
    if fn and fn in fits_idx:
        return fits_idx[fn]
    for k, hint in p4_hints.items():
        if k in r['name']:
            cands = [p for bn, p in fits_idx.items() if hint in p.lower() and ('emu' in bn.lower() or 'racs' in bn.lower() or 'cutout' in bn.lower())]
            if cands:
                return sorted(cands)[0]
    return None

def extract_lobe_peaks(fpath, host_ra, host_dec):
    with fits.open(fpath) as hdul:
        data = np.squeeze(hdul[0].data).astype(float)
        wcs = WCS(hdul[0].header).celestial
    fin = np.isfinite(data)
    if not np.any(fin):
        return []
    vals = data[fin]
    med = float(np.median(vals))
    rms = float(np.median(np.abs(vals - med)) * 1.4826)
    if rms <= 0:
        return []
    img = data - med
    cd = np.abs(wcs.pixel_scale_matrix)
    pix_as = float(np.sqrt(cd[0, 0]**2 + cd[1, 0]**2) * 3600.0)
    ny, nx = img.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    wra, wdec = wcs.pixel_to_world_values(xx, yy)
    dra = ((wra - host_ra + 180) % 360 - 180) * np.cos(np.deg2rad(host_dec)) * 3600.0
    ddec = (wdec - host_dec) * 3600.0
    r_as = np.hypot(dra, ddec)

    # Local maxima >= 5 sigma, outside r=18" of host, not on outer 3px rim
    mx = maximum_filter(np.where(fin, img, -np.inf), size=7)
    is_pk = fin & (img == mx) & (img >= 5.0 * rms) & (r_as >= 18.0)
    is_pk[:3, :] = is_pk[-3:, :] = is_pk[:, :3] = is_pk[:, -3:] = False
    pys, pxs = np.where(is_pk)
    if len(pxs) == 0:
        return []
    snrs = img[pys, pxs] / rms
    order = np.argsort(-snrs)
    peaks = []
    for idx in order:
        px, py = pxs[idx], pys[idx]
        ra_p, dec_p = float(wra[py, px]), float(wdec[py, px])
        # ensure >= 25" from already-picked peaks
        if any(np.hypot(((ra_p - q['ra'] + 180) % 360 - 180) * np.cos(np.deg2rad(host_dec)) * 3600.0,
                        (dec_p - q['dec']) * 3600.0) < 25.0 for q in peaks):
            continue
        peaks.append({
            'ra': round(ra_p, 6), 'dec': round(dec_p, 6),
            'snr': round(float(snrs[idx]), 1),
            'r_host_arcsec': round(float(r_as[py, px]), 1),
        })
        if len(peaks) >= 3:
            break
    # Pick top 2 on opposite sides of host if possible
    if len(peaks) >= 2:
        p0 = peaks[0]
        v0 = np.array([((p0['ra'] - host_ra + 180) % 360 - 180) * np.cos(np.deg2rad(host_dec)), p0['dec'] - host_dec])
        opp = None
        for q in peaks[1:]:
            vq = np.array([((q['ra'] - host_ra + 180) % 360 - 180) * np.cos(np.deg2rad(host_dec)), q['dec'] - host_dec])
            if np.dot(v0, vq) < 0:
                opp = q
                break
        if opp:
            return [p0, opp]
    return peaks[:2]

def vizier_query(src, ra, dec, radius_as=7.0, cols=''):
    url = (
        f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
        f"?-source={urllib.parse.quote(src)}&-c={ra:.6f}%20{dec:.6f}&-c.rs={radius_as:.1f}"
        f"&-out={urllib.parse.quote(cols)}&-out.max=3"
    )
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=18) as r:
            txt = r.read().decode('utf-8', errors='replace')
        rows = []
        hdr = None
        for l in txt.splitlines():
            if not l.strip() or l.startswith('#'):
                continue
            parts = l.split('\t')
            if hdr is None:
                hdr = [p.strip() for p in parts]
                continue
            if set(parts[0].strip()) <= {'-', ' '} and len(parts[0].strip()) >= 3:
                continue
            if len(parts) < 2 or parts[0].strip() in ('deg', 'mag'):
                continue
            if 'deg' in parts[0] or 'mas' in ''.join(parts):
                continue
            rows.append(dict(zip(hdr, [p.strip() for p in parts])))
        return rows
    except Exception:
        return []

def fetch_jpg(ra, dec, layer, fov=45.0, size=200):
    ps = fov / float(size)
    u = f"https://www.legacysurvey.org/viewer/cutout.jpg?ra={ra:.6f}&dec={dec:.6f}&size={size}&layer={layer}&pixscale={ps:.4f}"
    for k in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=16) as r:
                raw = r.read()
            if len(raw) > 500:
                return np.array(Image.open(io.BytesIO(raw)))
        except Exception:
            time.sleep(0.5)
    return None

report = []
flagged = []
to_zoom = []

print(f"Auditing all {len(cat['table1_zspec_grgs'])} Table 1 z_spec GRGs...")
for i, r in enumerate(cat['table1_zspec_grgs'], 1):
    nm = r['name']
    sc_info = sky_map.get(nm)
    if not sc_info:
        print(f"  WARN missing sky coord for {nm}")
        continue
    hra, hdec = float(sc_info['ra']), float(sc_info['dec'])
    z_host = float(r['z'])
    fpath = find_fits(r)
    peaks = []
    # Use known L1/L2 coords for B6 systems if available; otherwise extract from FITS!
    bid = nm.split()[0]
    if bid in b6_spec:
        s = b6_spec[bid]
        peaks = [
            {'label': 'L1', 'ra': s['l1_ra'], 'dec': s['l1_dec'], 'snr': 0.0, 'r_host_arcsec': round(SkyCoord(hra*u.deg, hdec*u.deg).separation(SkyCoord(s['l1_ra']*u.deg, s['l1_dec']*u.deg)).arcsec, 1)},
            {'label': 'L2', 'ra': s['l2_ra'], 'dec': s['l2_dec'], 'snr': 0.0, 'r_host_arcsec': round(SkyCoord(hra*u.deg, hdec*u.deg).separation(SkyCoord(s['l2_ra']*u.deg, s['l2_dec']*u.deg)).arcsec, 1)},
        ]
    elif fpath:
        raw_pks = extract_lobe_peaks(fpath, hra, hdec)
        for pi, pk in enumerate(raw_pks):
            pk['label'] = f'P{pi+1}'
            peaks.append(pk)

    pk_hits = []
    for pk in peaks:
        mq = vizier_query('VII/294/catalog', pk['ra'], pk['dec'], 7.0, 'Name,Type,z,Rmag')
        sdq = vizier_query('VII/289/dr16q', pk['ra'], pk['dec'], 7.0, 'SDSS,z,iMAG')
        gaia = vizier_query('I/355/gaiadr3', pk['ra'], pk['dec'], 5.0, 'Plx,e_Plx,pmRA,pmDE,Gmag')
        hit_flag = None
        if mq:
            for q in mq:
                try:
                    zq = float(q.get('z', '-9'))
                except ValueError:
                    zq = -9.0
                if abs(zq - z_host) > 0.05 or zq < 0:
                    hit_flag = f"MILLIQUAS:{q.get('Name','')} Type={q.get('Type','')} z={q.get('z','')}"
        if sdq and not hit_flag:
            for q in sdq:
                try:
                    zq = float(q.get('z', '-9'))
                except ValueError:
                    zq = -9.0
                if abs(zq - z_host) > 0.05:
                    hit_flag = f"SDSS_DR16Q:{q.get('SDSS','')} z={q.get('z','')}"
        if gaia and not hit_flag:
            for g in gaia:
                try:
                    plx = float(g.get('Plx', '0'))
                    eplx = max(0.01, float(g.get('e_Plx', '1')))
                    gmag = float(g.get('Gmag', '99'))
                except ValueError:
                    plx, eplx, gmag = 0.0, 1.0, 99.0
                if abs(plx) / eplx < 3.0 and gmag < 21.0:
                    hit_flag = f"GAIA_LOW_PLX:G={gmag:.1f} Plx={plx:.2f}±{eplx:.2f}"
        pk_info = {**pk, 'mq': mq, 'sdq': sdq, 'gaia': gaia, 'flag': hit_flag}
        pk_hits.append(pk_info)
        if hit_flag:
            flagged.append((nm, r['isl'], z_host, pk['label'], hit_flag))

    rec = {
        'name': nm, 'batch': r['batch'], 'isl': r['isl'], 'z': z_host,
        'd_mpc': r['d_mpc'], 'fits': os.path.basename(fpath) if fpath else None,
        'peaks': pk_hits
    }
    report.append(rec)
    status = 'FLAG!' if any(p['flag'] for p in pk_hits) else 'CLEAN'
    print(f"  {i:2d}/33 {nm:22s} ({r['isl']}, z={z_host:.3f}) pks={len(pk_hits)} -> {status} {[p['flag'] for p in pk_hits if p['flag']]}")

    # Collect all 3i (unbridged) + any flagged systems for unWISE-neo7 visual zoom audit!
    if fpath and (r['isl'] == '3i' or any(p['flag'] for p in pk_hits)):
        to_zoom.append((rec, fpath))

out_json = r'd:\Radio Telescope\grg discovery\results\phase5\table1_interloper_audit.json'
json.dump({'total': len(report), 'flagged_count': len(flagged), 'flagged': flagged, 'systems': report}, open(out_json, 'w', encoding='utf-8'), indent=2)
print(f"\nSaved {out_json} | Total={len(report)}, Flagged peaks={len(flagged)}, To unWISE-zoom={len(to_zoom)}")

# Render unWISE-neo7 + LS-DR10 45"x45" zoom sheets for all 3i + flagged Table 1 systems!
os.makedirs(r'D:\tmp\grg_cache\t1_unwise_zooms', exist_ok=True)
pairs = []
for rec, fpath in to_zoom:
    for pk in rec['peaks']:
        pairs.append((rec, fpath, pk))

chunk = 12  # 4x3 grid of (LS-DR10 | unWISE) => 6 lobes per sheet (6 rows x 2 cols = 12 panels)
per_sheet = 6
for si in range(0, len(pairs), per_sheet):
    sub = pairs[si:si + per_sheet]
    fig, axes = plt.subplots(len(sub), 2, figsize=(9.2, 3.1 * len(sub)))
    if len(sub) == 1:
        axes = np.array([axes])
    for ri, (rec, fpath, pk) in enumerate(sub):
        try:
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
            dra = ((wra - pk['ra'] + 180) % 360 - 180) * np.cos(np.deg2rad(pk['dec'])) * 3600.0
            ddec = (wdec - pk['dec']) * 3600.0
        except Exception:
            dra = ddec = img = None
            rms = 1.0

        for ci, (lyr, sz) in enumerate([('ls-dr10', 200), ('unwise-neo7', 90)]):
            ax = axes[ri, ci]
            im = fetch_jpg(pk['ra'], pk['dec'], lyr, 45.0, sz)
            if im is not None:
                ax.imshow(im, extent=[22.5, -22.5, -22.5, 22.5], origin='upper')
            else:
                ax.set_facecolor('#111827')
            if img is not None:
                try:
                    ax.contour(dra, ddec, img, levels=np.array([3, 5, 10, 20, 40]) * rms, colors='cyan', linewidths=0.85, alpha=0.9)
                except Exception:
                    pass
            ax.plot(0, 0, '+', color='lime', ms=10, mew=1.8)
            ax.set_xlim(22.5, -22.5)
            ax.set_ylim(-22.5, 22.5)
            fl = f" [{pk['flag'][:22]}]" if pk['flag'] else ""
            ax.set_title(f"{rec['name']} {pk['label']} [{lyr}]{fl}\n({rec['isl']}, z={rec['z']:.3f}, r={pk['r_host_arcsec']:.0f}\")", fontsize=8.0, pad=3)
            ax.tick_params(labelsize=6.5)

    sheet_no = si // per_sheet + 1
    fig.suptitle(f"Table 1 (3i / Flagged) Lobe unWISE-neo7 Anti-Interloper Zooms — Sheet {sheet_no}", fontsize=11, y=0.994)
    plt.tight_layout(rect=[0, 0, 1, 0.98], h_pad=1.6)
    out_png = fr"D:\tmp\grg_cache\t1_unwise_zooms\t1_unwise_sheet{sheet_no}.png"
    fig.savefig(out_png, dpi=115)
    plt.close(fig)
    print(f"Saved {out_png}")
