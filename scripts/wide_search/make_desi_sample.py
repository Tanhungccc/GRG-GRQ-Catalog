"""Table, measurements and figure for the seven DESI-selected giant radio source candidates.
Inputs: data/ (EMU cutouts, VLASS cutouts, DESI DR1 spectra, LS-DR10 images, sources.json).
Usage: python make_desi_sample.py [--paper DIR]   (writes DIR/figures/fig11_desi_sample.jpg, desi_sample.csv/.json, table_desi_sample.tex)"""
import argparse,csv,json,warnings
from pathlib import Path
import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from astropy.io import fits; from astropy.wcs import WCS; from astropy.cosmology import Planck18; from astropy.coordinates import SkyCoord
from scipy import ndimage; from scipy.spatial.distance import pdist,cdist; from scipy.spatial import ConvexHull; from PIL import Image
warnings.filterwarnings('ignore'); H=Path(__file__).resolve().parent; D=H/'data'
q=H.parents[1]/'paper/pasa_paper1'; a=argparse.ArgumentParser(); a.add_argument('--paper',type=Path,default=q if q.is_dir() else H/'output'); a=a.parse_args(); (a.paper/'figures').mkdir(parents=True,exist_ok=True)
LINES={'Lya':1215.7,'CIV':1549.1,'CIII]':1908.7,'MgII':2799.1,'[OII]':3728.8,'Hb':4862.7,'[OIII]4959':4960.3,'[OIII]5007':5008.2,'CaK':3934.8,'CaH':3969.6}
def spectrum(i,z):
    S=np.load(D/f'desi_{i}.npz'); w,f,v=(np.concatenate([S[b+q] for b in 'BRZ']) for q in 'wfi'); o={}
    for n,l in LINES.items():
        x=l*(1+z)
        if not 3620<x<9800: continue
        wd=40 if n in('Lya','CIV','CIII]','MgII') else (30 if n=='Hb' else 5)
        m=(abs(w-x)<wd)&(v>0); s=(abs(w-x)>2.2*wd)&(abs(w-x)<6*wd)&(v>0)
        c=np.polyval(np.polyfit(w[s]-x,f[s],1,w=np.sqrt(v[s])),w[m]-x); o[n]=round(float(((f[m]-c)*v[m]).sum()/np.sqrt(v[m].sum())),1)
    if z<1.3:
        q=[(v>0)&(w>p*(1+z))&(w<r*(1+z)) for p,r in((3850,3950),(4000,4100))]; b=[np.average(f[k],weights=v[k]) for k in q]; e=[v[k].sum()**-.5 for k in q]; o['D4000']=round(b[1]/b[0],2); o['break_sigma']=round((b[1]-b[0])/np.hypot(*e),1)
    return o
g=np.arange(-115,115.1,1.); GX,GY=np.meshgrid(g,g); R=[]
EXCLUDED={15}  # J093027-073004: VLASS peak of the southern lobe lies on an unrelated galaxy
src=sorted((s for s in json.load(open(D/'sources.json')) if s['id'] not in EXCLUDED),key=lambda s:s['ra']); fig,ax=plt.subplots(2,4,figsize=(15,8.1)); ax=ax.ravel()
def grid(path,s):
    h=fits.open(path)[0]; x,y=WCS(h.header).celestial.world_to_pixel_values(s['ra']+GX/3600/np.cos(np.deg2rad(s['dec'])),s['dec']+GY/3600); return ndimage.map_coordinates(np.squeeze(h.data).astype(float)*1e6,[y,x],order=1,cval=np.nan)
for k,(p,s) in enumerate(zip(ax,src)):
    i,cd=s['id'],np.cos(np.deg2rad(s['dec'])); off=lambda r,d:((r-s['ra'])*cd*3600,(d-s['dec'])*3600)
    h=fits.open(D/f'emu_{i}.fits')[0]; w=WCS(h.header).celestial; d=np.squeeze(h.data).astype(float)*1e6; y,x=np.indices(d.shape); X,Y=off(*w.pixel_to_world_values(x,y)); r=np.hypot(X,Y); beam=h.header['BMAJ']*3600
    v=d[(r<330)&np.isfinite(d)]
    for _ in range(15): m=np.median(v); q=1.4826*np.median(abs(v-m)); v=v[abs(v-m)<3*q]
    rms=v.std(); P=[(0,0)]+[off(*l[:2]) for l in s['lobes']]; kpc=Planck18.kpc_proper_per_arcmin(s['z']).value/60000; o={}
    for t in(3,5):
        lab,_=ndimage.label(d>t*rms,np.ones((3,3))); I=[]
        for q in P: u=lab[np.hypot(X-q[0],Y-q[1])<7]; u=u[u>0]; I.append(int(np.bincount(u).argmax()) if len(u) else 0)
        M=np.isin(lab,[q for q in I if q]); pt=np.column_stack([X[M],Y[M]]); o[t]=(I,pdist(pt[ConvexHull(pt).vertices]).max())
    half=[]
    for q in P[1:]:
        n=np.where(np.hypot(X-q[0],Y-q[1])<12,d,-1e9); j=np.unravel_index(n.argmax(),n.shape); lab,_=ndimage.label(d>.5*d[j],np.ones((3,3))); K=lab==lab[j]; half.append(np.column_stack([X[K],Y[K]]))
    h50=cdist(*half).max()-beam
    S=V=0; seen=set(); cov=np.ones(GX.shape,bool); mad=lambda q:1.4826*np.median(abs(q-np.median(q)))
    for f in range(3):   # one image per epoch; the noise uses only pixels covered by every epoch
        day=fits.getheader(D/f'vlass_{i}_{f}.fits')['DATE-OBS'][:10]; m=grid(D/f'vlass_{i}_{f}.fits',s); ok=np.isfinite(m)&(m!=0)
        if day in seen or ok.mean()<.4: continue
        seen.add(day); q=mad(m[ok]); S=S+np.where(ok,m,0)/q**2; V=V+ok/q**2; cov&=ok
    vl=np.where(cov,S/np.maximum(V,1e-12),0); vr=mad(vl[cov]); T=off(s['host_ra'],s['host_dec']); n=np.where(np.hypot(GX-T[0],GY-T[1])<4,vl,-1e9); j=np.unravel_index(n.argmax(),n.shape)
    I=o[3][0]; al=max(s['pa_off'])<=20 and min(l[3] for l in s['lobes'])>=8; br=len(set(I))==1
    c=SkyCoord(s['host_ra'],s['host_dec'],unit='deg'); nm='J'+c.ra.to_string('h',sep='',precision=2,pad=True)[:6]+c.dec.to_string(sep='',precision=1,alwayssign=True,pad=True)[:7]
    R.append(dict(name=nm,selection=s['set'],host_ra=round(s['host_ra'],5),host_dec=round(s['host_dec'],5),z=round(s['z'],5),type='QSO' if s['qso'] else 'GALAXY',dchi2=round(s['dchi2'],1),targetid=s['targetid'],sbid=s['sbid'],core_mjy=round(s['core_mjy'],2),lobe1_mjy=round(s['lobes'][0][2],1),lobe2_mjy=round(s['lobes'][1][2],1),core_host_arcsec=round(float(np.hypot(*T)),2),theta_sep=round(s['L'],1),D_sep=round(s['L']*kpc,3),theta5=round(o[5][1],1),theta3=round(o[3][1],1),D5=round(o[5][1]*kpc,3),D3=round(o[3][1]*kpc,3),D5_minus_beam=round((o[5][1]-beam)*kpc,3),D50_minus_beam=round(h50*kpc,3),rms_ujy=round(rms,1),beam=round(beam,1),bridge3=br,lobes_aligned=bool(al),n_isl5=len({q for q in o[5][0] if q}),pa_off=s['pa_off'],vlass_epochs=len(seen),vlass_core_sigma=round(float(vl[j]/vr),1),vlass_host_arcsec=round(float(np.hypot(GX[j]-T[0],GY[j]-T[1])),1),lines=spectrum(i,s['z'])))
    im=Image.open(D/f'ls_{i}.jpg'); p.imshow(np.asarray(im),extent=(125,-125,-125,125)); p.contour(X,Y,d/rms,levels=[3,5,10,20,40,80,160,320,640],colors='cyan',linewidths=1.0); p.contour(GX,GY,ndimage.gaussian_filter(vl,1)/vr,levels=[2.5,5,10,40,160],colors='#ff8c00',linewidths=.9)
    p.plot([T[0]]*2,[T[1]+9,T[1]+17],c='w',lw=1.4); p.plot([T[0]+9,T[0]+17],[T[1]]*2,c='w',lw=1.4)
    p.set(xlim=(115,-115),ylim=(-115,115)); p.set_title(f"{nm.replace('-',chr(8722))}   $z={s['z']:.3f}$",fontsize=11); p.tick_params(labelsize=9); p.set_xticks([-100,-50,0,50,100]); p.set_yticks([-100,-50,0,50,100])
    if k%4==0: p.set_ylabel(r'$\Delta$Dec (arcsec)')
    if k>2: p.set_xlabel(r'$\Delta$RA (arcsec)')
ax[7].axis('off'); ax[7].legend(handles=[Line2D([],[],c='cyan',label=r'EMU 943 MHz (from $3\sigma$)'),Line2D([],[],c='#ff8c00',label=r'VLASS 3 GHz (from $2.5\sigma$)'),Line2D([],[],c='w',lw=1.6,label='DESI host position')],loc='center',fontsize=12,facecolor='0.35',labelcolor='w')
fig.tight_layout(); fig.savefig(a.paper/'figures/fig11_desi_sample.jpg',dpi=160,pil_kwargs=dict(quality=93,subsampling=0))
json.dump(R,open(H/'desi_sample.json','w'),indent=1)
with open(H/'desi_sample.csv','w',newline='',encoding='utf8') as f: W=csv.DictWriter(f,R[0]); W.writeheader(); W.writerows(R)
for q in R: print({k:v for k,v in q.items()})
m=lambda s:s.replace('-','$-$'); dd=lambda x:f"${x:+.4f}$"
rows=[]
for q in R:
    ev=', '.join([*(['B'] if q['bridge3'] else []),*(['A'] if q['lobes_aligned'] else [])]); fn=r'$^{*}$' if q['selection']=='secondary' else ''
    rows.append(f"{m(q['name'])}{fn} & {q['host_ra']:.4f} & {dd(q['host_dec'])} & {q['z']:.4f} & {'Q' if q['type']=='QSO' else 'G'} & {q['dchi2']:,.0f} & {q['core_mjy']:.1f} & {q['lobe1_mjy']:.1f}, {q['lobe2_mjy']:.1f} & {q['theta_sep']:.1f} & {q['D_sep']:.2f} & {q['D5']:.2f}--{q['D3']:.2f} & {ev} & SB{q['sbid']} \\\\".replace(',','{,}',1 if q['dchi2']>=1000 else 0))
(a.paper/'table_desi_sample.tex').write_text(r"""\begin{table*}
\centering
\caption{Supplementary sample: seven candidate giant radio sources found in EMU fields outside the area of the main search, with host redshifts from \textsc{DESI DR1} (\texttt{ZWARN=0}). They are not part of the 38-system catalogue. Positions are those of the DESI targets (J2000). Type is the DESI spectral class (G: galaxy; Q: quasar). $S_{\rm core}$ and $S_{\rm lobes}$ are integrated 943\,MHz flux densities of the core and the two selected lobe components. $L$ is the separation of the two lobe components and $D_{\rm sep}$ the corresponding projected length, a lower limit to the size. $D_{\rm proj}$ is the range between the $5\sigma$ and $3\sigma$ contour sizes, defined as in Table~\ref{tab:t1_zspec} (the $15''$ beam is not subtracted). Evidence for association (Ev.): B, core and both lobes joined at $3\sigma$; A, both lobe components have a deconvolved major axis of at least $8''$ and are elongated within $20^\circ$ of the source axis. The selected components are not always the brightest or outermost ones of a source.}
\label{tab:desi_sample}
\scriptsize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{l r r r c r r r r r r c l}
\hline
Name & RA & Dec & $z_{\rm spec}$ & Type & $\Delta\chi^2$ & $S_{\rm core}$ & $S_{\rm lobes}$ & $L$ & $D_{\rm sep}$ & $D_{\rm proj}$ & Ev. & Field \\
 & ($^\circ$) & ($^\circ$) & & & & (mJy) & (mJy) & ($''$) & (Mpc) & (Mpc) & & \\
\hline
"""+'\n'.join(rows)+r"""
\hline
\end{tabular}

\vspace{2pt}
{\raggedright\scriptsize $^{*}$ Found only with the relaxed lobe criteria (Section~\ref{sec:desi_method}).\par}
\end{table*}
""",encoding='utf8')
