import json
import math
import urllib.parse
import urllib.request

s = [x for x in json.load(open(r'D:\tmp\grg_cache\casda_19_b7_spec.json', encoding='utf-8')) if x['id'] == 'B7A_05'][0]
ra_l2, dec_l2 = s['l2_ra'], s['l2_dec']
ra_obj = ra_l2 + (1.0 / 3600.0) / math.cos(math.radians(dec_l2))
dec_obj = dec_l2 - 1.8 / 3600.0
print(f"B7A_05 HOST: {s['host_ra']:.6f}, {s['host_dec']:.6f} (z={s['z']})")
print(f"B7A_05 L2  : {ra_l2:.6f}, {dec_l2:.6f}")
print(f"Offset pt  : {ra_obj:.6f}, {dec_obj:.6f}")

cats = [
    ('Gaia DR3', 'I/355/gaiadr3', 'RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,pmDE,Gmag,BP-RP'),
    ('Milliquas v8', 'VII/294/catalog', 'RAJ2000,DEJ2000,Name,Type,z,Rmag,Bmag'),
    ('SDSS DR16Q', 'VII/289/dr16q', 'RAdeg,DEdeg,SDSS,z,iMAG'),
    ('CatWISE2020', 'II/365/catwise', 'RA_ICRS,DE_ICRS,W1mpro,W2mpro'),
    ('SDSS DR16 PhotoObj', 'V/154/sdss16', 'RA_ICRS,DE_ICRS,class,gmag,rmag,imag,zsp,zph'),
]
for label, src, cols in cats:
    url = f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={urllib.parse.quote(src)}&-c={ra_obj:.6f}%20{dec_obj:.6f}&-c.rs=8&-out={urllib.parse.quote(cols)}&-out.max=5"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            txt = r.read().decode('utf-8', errors='replace')
        lines = [l for l in txt.splitlines() if l.strip() and not l.startswith('#')]
        print(f"\n=== {label} ({src}) ===")
        for l in lines[:8]:
            print(" ", l)
    except Exception as e:
        print(f"\n=== {label} ERR: {e} ===")
