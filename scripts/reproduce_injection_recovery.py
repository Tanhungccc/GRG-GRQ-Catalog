#!/usr/bin/env python3
"""Track C catalog-level injection-recovery on real EMU-79 backgrounds (paper Section 5.2).

Writes n_injection_recovery.csv and n_injection_summary.json to --out-dir. Requires
emu79_dedup.npz and zcat_master.npz inside --cache-dir (or GRG_CACHE_DIR).

Selection limits are inclusive and compared with a 1e-6 tolerance (arcsec for L, r and
p_perp; dimensionless for t). Without it, noiseless pairs injected exactly at a limit
(L = 60" or 480", t = 0.25) fail at random through floating-point rounding.

Assumptions: injected lobes inherit the RMS of their core, so the lobe RMS cut is not
tested; cores follow the post-filtered redshift match (23,049 cores). In the 1D slices
with t = 0.5 and no bend the injected pair has score 0 and cannot be displaced by a
background pair. any_pair_rate counts any accepted pair, injected or background.
"""
import argparse
import csv
import json
import os
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--cache-dir", default=os.environ.get("GRG_CACHE_DIR", "."), help="Directory with the two .npz inputs")
ap.add_argument("--out-dir", default=".", help="Directory for the CSV and JSON outputs")
args = ap.parse_args()
CACHE, OUT, TOL = Path(args.cache_dir), Path(args.out_dir), 1e-6

t0 = time.time()
rng = np.random.default_rng(20261223)

def radec_to_xyz(ra, dec):
    r, d = np.deg2rad(ra), np.deg2rad(dec)
    cd = np.cos(d)
    return np.column_stack([cd*np.cos(r), cd*np.sin(r), np.sin(d)])

emu = np.load(CACHE / "emu79_dedup.npz")
e_ra, e_dec = emu["ra"], emu["dec"]
e_fp, e_fi, e_rms = emu["fp"], emu["fi"], emu["rms"]

zc = np.load(CACHE / "zcat_master.npz", allow_pickle=True)
z_sp = zc["is_spec"].astype(bool)
z_ra, z_dec, z_val = zc["ra"][z_sp], zc["dec"][z_sp], zc["z"][z_sp]

e_xyz = radec_to_xyz(e_ra, e_dec)
z_tree = cKDTree(radec_to_xyz(z_ra, z_dec))
with np.errstate(divide="ignore", invalid="ignore"):
    ratio = e_fi / e_fp
cmask = (e_fi >= 0.3) & (e_fp > 0) & (ratio <= 1.8) & (e_rms <= 0.15) & np.isfinite(ratio) & np.isfinite(e_rms)
c_cand = np.where(cmask)[0]
dz, zi = z_tree.query(e_xyz[c_cand], distance_upper_bound=2.0*np.sin(np.deg2rad(3.0/3600.0)/2.0))
z_ok = np.isfinite(dz) & (z_val[np.minimum(zi, len(z_val)-1)] >= 0.05) & (z_val[np.minimum(zi, len(z_val)-1)] <= 6.0)
cores = c_cand[z_ok]

lmask = (e_fi >= 1.5) & (e_rms <= 0.20) & np.isfinite(e_fi) & np.isfinite(e_rms)
lobe_idx = np.where(lmask)[0]
l_ra, l_dec, l_fi = e_ra[lobe_idx], e_dec[lobe_idx], e_fi[lobe_idx]
l_tree = cKDTree(e_xyz[lobe_idx])
NB_MAX_R = 2.0 * np.sin(np.deg2rad(260.0 / 3600.0) / 2.0)

def recover_injected(ci, inj_dx, inj_dy, inj_fi, inj_rms):
    """Inject 2 synthetic lobes around real core ci into real EMU background.
    Returns (recovered_exact_pair, recovered_any_pair, fail_reason).
    """
    cra, cdec = float(e_ra[ci]), float(e_dec[ci])
    cosd = np.cos(np.deg2rad(cdec))
    # Real background lobes
    dists, locs = l_tree.query(e_xyz[ci], k=81, distance_upper_bound=NB_MAX_R)
    cands = []
    for dd, ll in zip(dists, locs):
        if not np.isfinite(dd): continue
        gi = int(lobe_idx[ll])
        if gi == ci: continue
        sep = 2.0*np.rad2deg(np.arcsin(np.clip(dd*0.5, 0, 1)))*3600.0
        if 6.0 <= sep <= 260.0:
            cands.append((((float(l_ra[ll]) - cra + 180.0) % 360.0 - 180.0)*cosd*3600.0, (float(l_dec[ll]) - cdec)*3600.0, float(l_fi[ll]), False))
    # Add injected lobes if they pass catalog lobe threshold (fi>=1.5, rms<=0.20, 6<=sep<=260)
    n_pass = 0
    for k in range(2):
        sep_k = float(np.hypot(inj_dx[k], inj_dy[k]))
        if (inj_fi[k] >= 1.5) and (inj_rms[k] <= 0.20) and (6.0 - TOL <= sep_k <= 260.0 + TOL):
            cands.append((float(inj_dx[k]), float(inj_dy[k]), float(inj_fi[k]), True))
            n_pass += 1
    if len(cands) > 80:
        # keep the brightest 80 (never reached in EMU-79: at most 15 lobes per core)
        cands.sort(key=lambda x: -x[2])
        cands = cands[:80]
    best = None
    for i in range(len(cands)):
        x1, y1, f1, t1 = cands[i]
        for j in range(i+1, len(cands)):
            x2, y2, f2, t2 = cands[j]
            vx, vy = x2 - x1, y2 - y1
            L = np.hypot(vx, vy)
            if not (60.0 - TOL <= L <= 480.0 + TOL): continue
            if abs(np.log10(max(f1,1e-6)/max(f2,1e-6))) > 1.0: continue
            t = (-x1*vx - y1*vy) / (L*L)
            if not (0.25 - TOL <= t <= 0.75 + TOL): continue
            perp = abs(-x1*vy + y1*vx) / L
            plim = min(16.0, max(6.0, 0.065*L))
            if perp <= plim + TOL:
                sc = perp/plim + 0.5*abs(t - 0.5)
                if best is None or sc < best[0]:
                    best = (sc, t1 and t2)
    if n_pass < 2:
        return False, best is not None, "lobe_below_threshold_or_sep"
    if best is None:
        return False, False, "failed_geometry_or_flux_ratio"
    if best[1]:
        return True, True, "exact_match"
    return False, True, "hijacked_by_background_pair"

def eval_grid(grid_name, configs, n_trials=200):
    rows = []
    for label, params in configs:
        exact = 0; any_p = 0; hijack = 0; fail_thr = 0; fail_geo = 0
        c_sample = rng.choice(cores, size=n_trials, replace=False)
        for ci in c_sample:
            L = params["L"]
            t_arm = params["t_arm"]
            bend_deg = params["bend_deg"]
            f1 = params["f1"]
            frat = params["frat"]
            pa = rng.uniform(0, 2*np.pi)
            r1 = t_arm * L
            r2 = (1.0 - t_arm) * L
            ang1 = pa
            ang2 = pa + np.pi + np.deg2rad(bend_deg)
            dx = [r1*np.cos(ang1), r2*np.cos(ang2)]
            dy = [r1*np.sin(ang1), r2*np.sin(ang2)]
            fi = [f1, f1 / frat]
            rms_l = [float(e_rms[ci]), float(e_rms[ci])]
            ex, ap, rs = recover_injected(int(ci), dx, dy, fi, rms_l)
            exact += int(ex); any_p += int(ap)
            if rs == "hijacked_by_background_pair": hijack += 1
            elif rs == "lobe_below_threshold_or_sep": fail_thr += 1
            elif rs == "failed_geometry_or_flux_ratio": fail_geo += 1
        rows.append({
            "axis": grid_name, "setting": label,
            "L_arcsec": params["L"], "t": params["t_arm"], "bend_deg": params["bend_deg"],
            "f_bright_mJy": params["f1"], "f_faint_mJy": round(params["f1"] / params["frat"], 3), "n_trials": n_trials,
            "exact_completeness": round(exact/n_trials, 4),
            "any_pair_rate": round(any_p/n_trials, 4),
            "hijack_rate": round(hijack/n_trials, 4),
            "fail_thr_rate": round(fail_thr/n_trials, 4),
            "fail_geo_rate": round(fail_geo/n_trials, 4),
        })
        print(f"  [{grid_name}] {label}: exact={exact}/{n_trials} ({100*exact/n_trials:.1f}%) hijack={100*hijack/n_trials:.1f}% thr={100*fail_thr/n_trials:.1f}% geo={100*fail_geo/n_trials:.1f}%")
    return rows

all_rows = []
print("Running Track C injection-recovery completeness (real EMU background, n=250/cell)...")
all_rows += eval_grid("separation_arcsec", [(f"{L}\"", {"L":L,"t_arm":0.5,"bend_deg":0,"f1":10.0,"frat":1.2}) for L in [60,90,120,180,240,300,420,480]], n_trials=250)
all_rows += eval_grid("lobe_flux_mJy", [(f"{f}mJy", {"L":180,"t_arm":0.5,"bend_deg":0,"f1":f,"frat":1.2}) for f in [1.0,1.5,2.0,5.0,15.0,50.0]], n_trials=250)
all_rows += eval_grid("bending_deg", [(f"{b}deg", {"L":180,"t_arm":0.5,"bend_deg":b,"f1":10.0,"frat":1.2}) for b in [0,5,10,15,20,30]], n_trials=250)
all_rows += eval_grid("flux_ratio", [(f"{fr}:1", {"L":180,"t_arm":0.5,"bend_deg":0,"f1":20.0,"frat":fr}) for fr in [1.0,2.0,5.0,9.0,12.0]], n_trials=250)
all_rows += eval_grid("arm_asymmetry_t", [(f"t={t}", {"L":180,"t_arm":t,"bend_deg":0,"f1":10.0,"frat":1.2}) for t in [0.50,0.40,0.30,0.25,0.20]], n_trials=250)

# Combined realistic GRG stress check (bend=0..15 deg, t=0.35..0.5, frat=1..4, L=90..420, f1=3..30 mJy)
print("\n=== Overall realistic FR-II ensemble (n=1000) ===")
n_ens = 1000
ex_tot = 0; hj_tot = 0; ft_tot = 0; fg_tot = 0
cs = rng.choice(cores, size=n_ens, replace=False)
for ci in cs:
    L = rng.uniform(90, 420)
    t_arm = rng.uniform(0.35, 0.50)
    bend = rng.uniform(-15, 15)
    f1 = 10**rng.uniform(np.log10(3.0), np.log10(30.0))
    frat = 10**rng.uniform(0, np.log10(4.0))
    pa = rng.uniform(0, 2*np.pi)
    dx = [t_arm*L*np.cos(pa), (1-t_arm)*L*np.cos(pa+np.pi+np.deg2rad(bend))]
    dy = [t_arm*L*np.sin(pa), (1-t_arm)*L*np.sin(pa+np.pi+np.deg2rad(bend))]
    ex, ap, rs = recover_injected(int(ci), dx, dy, [f1, f1/frat], [float(e_rms[ci]), float(e_rms[ci])])
    ex_tot += int(ex)
    if rs == "hijacked_by_background_pair": hj_tot += 1
    elif rs == "lobe_below_threshold_or_sep": ft_tot += 1
    elif rs == "failed_geometry_or_flux_ratio": fg_tot += 1
print(f"  Ensemble: exact={ex_tot}/{n_ens} ({100*ex_tot/n_ens:.1f}%), hijack={100*hj_tot/n_ens:.1f}%, thr={100*ft_tot/n_ens:.1f}%, geo={100*fg_tot/n_ens:.1f}%")

with open(OUT / "n_injection_recovery.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()), lineterminator="\n")
    w.writeheader(); w.writerows(all_rows)
ens = {
    "seed": 20261223, "n_ensemble": n_ens, "limit_tolerance": TOL,
    "exact_completeness": round(ex_tot/n_ens, 4),
    "hijack_rate": round(hj_tot/n_ens, 4),
    "fail_thr_rate": round(ft_tot/n_ens, 4),
    "fail_geo_rate": round(fg_tot/n_ens, 4),
    "note": "Catalog-level Track C completeness given an eligible z_spec core in EMU-79; does NOT measure purity, host-ID error, optical spectroscopic completeness, or pixel-bridge morphology.",
    "runtime_sec": round(time.time()-t0, 1),
}
json.dump(ens, open(OUT / "n_injection_summary.json", "w", encoding="utf-8", newline="\n"), indent=2)
print(f"Saved n_injection_recovery.csv and n_injection_summary.json to {OUT} in {time.time()-t0:.1f}s")
