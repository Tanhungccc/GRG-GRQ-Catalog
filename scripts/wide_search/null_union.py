"""Shifted-core null for the union of the main and relaxed searches (D_sep >= 0.7 Mpc). usage: null_union.py START N OLD..."""
import sys,json,time,numpy as np; import wide_search as W
s=W.S(dict(np.load('wide_dedup.npz')),dict(np.load('wide_desi.npz')),[dict(np.load(o)) for o in sys.argv[3:]])
def cnt(x,y,z):
    q=[]
    for k in('primary','secondary'): i,j,_,_=s.find(x,y,k); q.append(set(i[s.l[j]*W.kz(z[i])>=.7]))
    return len(q[0]),len(q[1]),len(q[0]|q[1]),len(q[1]-q[0])
o={'real':cnt(s.ra[s.c],s.dec[s.c],s.z),'sim':[]}; a=int(sys.argv[1]); t=time.time()
for m in range(a,a+int(sys.argv[2])): x,y,k=s.shift(np.random.default_rng(W.SEED+m)); o['sim'].append(cnt(x,y,s.z[k]))
json.dump(o,open(f'null_union_{a}.json','w'),default=int); print(o['real'],np.mean(o['sim'],0),round(time.time()-t))
