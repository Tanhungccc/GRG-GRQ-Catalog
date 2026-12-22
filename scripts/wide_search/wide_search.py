"""Frozen 60"-120" double search around EMU cores with DESI DR1 redshifts (criteria: review/04_wide_search_criteria.md).
usage: wide_search.py COMPONENTS.npz DESI.npz OUT.json [--old OLD.npz ...] [--nshift N] [--nshuffle N]"""
import argparse,json,sys,numpy as np
from scipy.spatial import cKDTree
from astropy.cosmology import Planck18
SEED=20261224; AS=206264.806
def xyz(a,d): a,d=np.deg2rad(a),np.deg2rad(d); return np.column_stack([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)])
def ch(s): return 2*np.sin(s/AS/2)
def dra(a,b): return (a-b+180)%360-180
ZG=np.linspace(0,6.1,12201); KG=np.r_[0,Planck18.angular_diameter_distance(ZG[1:]).value]/AS
def kz(z): return np.interp(z,ZG,KG)
def boxes(ra,dec,sb):
    o={}
    for s in np.unique(sb):
        m=sb==s; r0=np.rad2deg(np.angle(np.exp(1j*np.deg2rad(ra[m])).mean())); w=dra(ra[m],r0); o[int(s)]=(r0,w.min(),w.max(),dec[m].min(),dec[m].max())
    return o
def inbox(ra,dec,b): w=dra(ra,b[0]); return (w>=b[1])&(w<=b[2])&(dec>=b[3])&(dec<=b[4])
class S:
    def __init__(s,e,z,old=()):
        s.e=e; s.ra,s.dec=e['ra'],e['dec']; X=xyz(s.ra,s.dec); fi,fp,rms=e['fi'],e['fp'],e['rms']
        s.old=[b for o in old for b in boxes(o['ra'],o['dec'],o['sbid']).values()]
        with np.errstate(all='ignore'): q=(fi>=.3)&(fp>0)&(fi/fp<=1.8)&(rms<=.15)
        s.ndc=np.flatnonzero(q); s.ndc=s.ndc[~s.inold(s.ra[s.ndc],s.dec[s.ndc])]
        g=(z['z']>=.05)&(z['z']<=6)&(z['dchi2']>=25); d,i=cKDTree(xyz(z['ra'][g],z['dec'][g])).query(X[s.ndc],distance_upper_bound=ch(3)); k=np.isfinite(d)
        s.nd=s.ndc[~k]; o=np.lexsort((d[k],i[k])); o=np.sort(o[np.r_[True,np.diff(i[k][o])!=0]])  # one core per galaxy: nearest component
        s.c=s.ndc[k][o]; s.zi=np.flatnonzero(g)[i[k][o]]; s.z=z['z'][s.zi]; s.sep=d[k][o]*AS
        s.tree=cKDTree(X); L=np.flatnonzero((fi>=1.5)&(rms<=.20)); s.L=L; s.lt=cKDTree(X[L]); P=s.lt.query_pairs(ch(120),output_type='ndarray'); s.sets={}
        a,b=L[P[:,0]],L[P[:,1]]; cd=np.cos(np.deg2rad((s.dec[a]+s.dec[b])/2)); vx=dra(s.ra[b],s.ra[a])*cd*3600; vy=(s.dec[b]-s.dec[a])*3600; l=np.hypot(vx,vy); r=np.abs(np.log10(fi[a]/fi[b])); ok=(l>=60)&(l<120)&(r<=1)
        s.a,s.b,s.vx,s.vy,s.l=(x[ok] for x in(a,b,vx,vy,l)); s.mra=s.ra[s.a]+dra(s.ra[s.b],s.ra[s.a])/2; s.md=(s.dec[s.a]+s.dec[s.b])/2; s.dc=np.minimum(e['dcmaj'][s.a],e['dcmaj'][s.b]); s.dx=np.maximum(e['dcmaj'][s.a],e['dcmaj'][s.b])
        ax=np.degrees(np.arctan2(s.vx,s.vy)); s.pa=np.array([np.abs((e['pa'][i]-ax+90)%180-90) for i in(s.a,s.b)]); mis=((e['dcmaj'][s.a]>=8)&(s.pa[0]>45))|((e['dcmaj'][s.b]>=8)&(s.pa[1]>45))
        s.sets={'primary':s.dc>=8,'secondary':(s.dx>=8)&~mis}; s.box=boxes(s.ra,s.dec,e['sbid']); s.cb=np.array([s.box[int(q)] for q in e['sbid'][s.c]]).reshape(-1,5)
        p=np.random.default_rng(1).choice(len(X),min(4000,len(X)),replace=False); s.n600=np.median(s.tree.query_ball_point(X[p],ch(600),return_length=True)); s.pt={k:(np.flatnonzero(v),cKDTree(xyz(s.mra[v],s.md[v]))) for k,v in s.sets.items()}
    def inold(s,ra,dec):
        o=np.zeros(len(ra),bool)
        for b in s.old: o|=inbox(ra,dec,b)
        return o
    def find(s,ra,dec,k='primary'):
        """best pair per position: arrays (position index, pair index)"""
        idx,t=s.pt[k]; N=t.query_ball_point(xyz(ra,dec),ch(22)); n=np.array([len(x) for x in N]); i=np.repeat(np.arange(len(ra)),n); j=idx[np.concatenate([np.array(x,int) for x in N if x])] if n.sum() else np.zeros(0,int)
        cx=dra(ra[i],s.mra[j])*np.cos(np.deg2rad(dec[i]))*3600; cy=(dec[i]-s.md[j])*3600; L=s.l[j]; t_=(cx*s.vx[j]+cy*s.vy[j])/L**2; p=np.abs(cx*s.vy[j]-cy*s.vx[j])/L; lim=np.minimum(16,np.maximum(6,.065*L)); ok=(np.abs(t_)<=.15)&(p<=lim)
        i,j,t_,p,lim=(x[ok] for x in(i,j,t_,p,lim)); o=np.lexsort((p/lim+.5*np.abs(t_),i)); i,j,t_,p=i[o],j[o],t_[o],p[o]; f=np.r_[True,i[1:]!=i[:-1]] if len(i) else np.zeros(0,bool); return i[f],j[f],t_[f],p[f]
    def shift(s,rng,r0=10,r1=30):
        ra0,d0=s.ra[s.c],s.dec[s.c]; ra,d=ra0.copy(),d0.copy(); bad=np.arange(len(ra0))
        for _ in range(20):
            r=np.sqrt(rng.uniform(r0**2,r1**2,len(bad)))/60; a=rng.uniform(0,2*np.pi,len(bad)); y=d0[bad]+r*np.sin(a); x=(ra0[bad]+r*np.cos(a)/np.cos(np.deg2rad(d0[bad])))%360; B=s.cb[bad]; w=dra(x,B[:,0]); mr=5/60/np.cos(np.deg2rad(y))
            ok=(w>=B[:,1]+mr)&(w<=B[:,2]-mr)&(y>=B[:,3]+5/60)&(y<=B[:,4]-5/60); ok[ok]&=s.dens(x[ok],y[ok]); ok[ok]&=~s.inold(x[ok],y[ok]); ra[bad[ok]],d[bad[ok]]=x[ok],y[ok]; bad=bad[~ok]
            if not len(bad): break
        k=np.ones(len(ra0),bool); k[bad]=False; return ra[k],d[k],k
    def dens(s,ra,dec):
        """footprint: component count within 10' at least half the median, from a 0.05 deg density grid"""
        if not hasattr(s,'grid'): s.grid={}
        gx,gy=np.floor(ra/.05).astype(int),np.floor(dec/.05).astype(int); u,inv=np.unique(gx*100000+gy+50000,return_inverse=True); new=[q for q in u if q not in s.grid]
        if new:
            q=np.array(new); a=(q//100000+.5)*.05; b=(q%100000-50000+.5)*.05
            for q_,v in zip(new,s.tree.query_ball_point(xyz(a,b),ch(600),return_length=True)>=.5*s.n600): s.grid[q_]=v
        return np.array([s.grid[q] for q in u])[inv.ravel()] if len(u) else np.zeros(0,bool)
def summ(real,x):
    x=np.array(x); return dict(real=int(real),mean=round(float(x.mean()),3),sd=round(float(x.std(ddof=1)),3),p=round((1+int((x>=real).sum()))/(len(x)+1),5),n=len(x))
if __name__=='__main__':
    A=argparse.ArgumentParser(); A.add_argument('comp'); A.add_argument('desi'); A.add_argument('out'); A.add_argument('--old',nargs='*',default=[]); A.add_argument('--nshift',type=int,default=1000); A.add_argument('--nshuffle',type=int,default=10000); a=A.parse_args()
    s=S(dict(np.load(a.comp)),dict(np.load(a.desi)),[dict(np.load(o)) for o in a.old]); R={'cores':len(s.c),'non_desi_cores':len(s.nd),'lobes':len(s.L),'tiles_with_cores':len(np.unique(s.e['sbid'][s.c]))}; ra,dec=s.ra[s.c],s.dec[s.c]
    F={}
    for k in s.sets:
        i,j,t,p=s.find(ra,dec,k); D=s.l[j]*kz(s.z[i]); F[k]=(i,j,t,p,D); rng=np.random.default_rng(SEED)
        # z shuffle: redshifts permuted among all DESI cores, pairs fixed
        L=s.l[j]; sh=[int((L*kz(rng.choice(s.z,len(L)))>=.7).sum()) for _ in range(a.nshuffle)]; R[k]={'pairs':len(i),'z_shuffle_D07':summ((D>=.7).sum(),sh)}
    N={(k,r):[] for k in s.sets for r in((10,30),(5,10),(20,30))}; ex=[]
    for r in((10,30),(5,10),(20,30)):
        for m in range(a.nshift if r==(10,30) else a.nshift//5):
            x,y,kp=s.shift(np.random.default_rng(SEED+m),*r); ex.append(int((~kp).sum()))
            for k in s.sets:
                i,j,_,_=s.find(x,y,k); N[k,r].append((len(i),int((s.l[j]*kz(s.z[kp][i])>=.7).sum())))
    for (k,r),v in N.items(): v=np.array(v); R[k][f'shift_{r[0]}_{r[1]}']={'all_D':summ(R[k]['pairs'],v[:,0]),'D07':summ((F[k][4]>=.7).sum(),v[:,1])}
    i,j,_,_=s.find(s.ra[s.nd],s.dec[s.nd]); q=[int((s.l[j]*kz(np.random.default_rng(SEED+m).choice(s.z,len(j)))>=.7).sum()) for m in range(500)]; f=len(s.c)/max(len(s.nd),1); R['non_desi_control']={'pairs':len(i),'scaled_pairs':round(len(i)*f,2),'scaled_D07':round(float(np.mean(q))*f,2)}; R['mean_unplaced']=float(np.mean(ex))
    e=s.e; C=[]
    for k in s.sets:
        for i,j,t,p,D in zip(*F[k]):
            if D<.7: continue
            C.append(dict(set=k,ra=float(ra[i]),dec=float(dec[i]),z=float(s.z[i]),zi=int(s.zi[i]),desi_sep=round(float(s.sep[i]),2),L=round(float(s.l[j]),1),D=round(float(D),3),t=round(float(t+.5),3),perp=round(float(p),1),core_mjy=float(e['fi'][s.c[i]]),sbid=int(e['sbid'][s.c[i]]),pa_off=[round(float(q),1) for q in s.pa[:,j]],lobes=[[float(e[q][l]) for q in('ra','dec','fi','dcmaj','dcmin')] for l in(s.a[j],s.b[j])]))
    json.dump(dict(stats=R,cand=C),open(a.out,'w'),indent=1); print(json.dumps(R,indent=1))
