"""How much play in the pump can no-tap drawing stand? The play is lost at every change of direction.
Each simulated filling sets its pull-back on a test strip with the play present. Run: python3 play_in_pump.py 24"""
import sys, numpy as np, os
os.environ.setdefault('DEAD','12')
from itertools import product
from sim2 import *
from no_valve import N
from no_valve_calibrated import S1,T1,S2,T2,pre,drawn_in
D0=dict(N,k=0,L=8,sil=0,bore=12.06,cs=.7,va=.5)
def job(a):
    play,it=a; p=sample(np.random.default_rng(100+it)); p['lash']=play; best=None
    for lead,lag,dv in product([0,.08,.2],[.04,.15,.3],[8,20,35,55,85,120]):
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(D0,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))+.5*max(0,drawn_in(q,S1)-.5)
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    t=best[1]; q,_=run(*args(D0,p,t,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,t['lead']); return play,np.median(abs(m[0])),np.median(m[3]),np.percentile(m[3],95),t['dv']
if __name__=='__main__':
    from multiprocessing import get_context
    R={}
    with get_context('spawn').Pool(4) as po:
        for x in po.imap_unordered(job,[(a,i) for a in (0.,.05,.1,.2,.3,.5) for i in range(int(sys.argv[1]))]): R.setdefault(x[0],[]).append(x[1:])
    for k,v in sorted(R.items()): print('play %.2f mm: start error %.2f mm, tail %.2f mm, worst tails %.2f mm, pull-back %.0f uL'%(k,*np.median(np.array(v),0)))
