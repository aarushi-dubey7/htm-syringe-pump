"""Syringe lying sideways, joined to the tip by a stiff bend or a soft tube, against standing right above the tip.
No tap. Same errors as no_valve_calibrated.py, pull-back set on a test strip. Run: python3 sideways.py 12"""
import sys, numpy as np, os
os.environ.setdefault('DEAD','12')
from itertools import product
from sim2 import *
from no_valve import N
from no_valve_calibrated import S1,T1,S2,T2,pre,drawn_in
B=dict(N,k=0,sil=0,bore=12.06,cs=.7,va=.5)
DES={'1 upright, tip on the syringe':dict(B,L=8),'2 sideways, stiff 25 mm bend':dict(B,L=25),'3 sideways, stiff 45 mm bend':dict(B,L=45),'4 sideways, soft 45 mm tube':dict(B,L=45,sil=1)}
def job(a):
    k,late,it=a; d=DES[k]; p=sample(np.random.default_rng(100+it)); best=None
    for lead,lag,dv in product([0,.08,.2],[.04,.15,.3],[8,20,35,55,85,120]):
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(d,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))+.5*max(0,drawn_in(q,S1)-.5)
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    t=best[1]; o=[]
    for f in (1.,.75):
        u=dict(t,dv=t['dv']*f); q,pk=run(*args(d,p,u,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,u['lead']); o+=[np.median(abs(m[0])),np.median(m[3]),np.percentile(m[3],95)]
    return k,o+[pk]
if __name__=='__main__':
    from multiprocessing import get_context
    R={}
    with get_context('spawn').Pool(4) as po:
        for k,o in po.imap_unordered(job,[(k,0,i) for k in DES for i in range(int(sys.argv[1]))]): R.setdefault(k,[]).append(o)
    for k,v in sorted(R.items()): print('%-32s start error %.2f mm, tail %.2f, worst tails %.2f | pull-back 25%% short: start %.2f, tail %.2f, worst %.2f | pressure %.0f kPa'%(k,*np.median(np.array(v),0)))
