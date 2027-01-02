"""Same syringe right above the tip, with and without a tap between them. Both get the same number of test settings.
'late' = the plunger rubber sticks, so the pull-back reaches the henna that many seconds later than in the test strip."""
import os, sys, numpy as np
from itertools import product
os.environ['DEAD']=sys.argv[2] if len(sys.argv)>2 else '12'
from sim2 import *
from no_valve import N
from no_valve_calibrated import S1,T1,S2,T2,pre,drawn_in
BASE=dict(k=0,L=8,sil=0,bore=12.06,cs=.7,va=.5)
DES={'no tap':dict(N,**BASE),'tap':dict(S,**BASE,pin=2.,pl=12.,vt='tap',slew=.15,ct=.012)}
def job(a):
    k,it=a; d=DES[k]; p=sample(np.random.default_rng(100+it)); best=None
    g=list(product([0,.08,.2],[.04,.15,.3],[8,20,35,55,85])) if k=='no tap' else list(product([0,.03,.06,.1,.2],[-.1,-.05,0,.04,.08,.12,.2,.3,.4],[1.]))
    for lead,lag,dv in g:
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(d,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))
        if k=='no tap': s+=.5*max(0,drawn_in(q,S1)-.5)
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    o=[]
    for late in ((0,.05,.1,.2,.3) if k=='no tap' else (0,)):
        t=dict(best[1]); t['lag']-=late; q,_=run(*args(d,p,t,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,t['lead']); o.append((late,score(*m),np.median(m[3]),np.percentile(m[3],95)))
    return k,o
if __name__=='__main__':
    from multiprocessing import get_context
    R={}
    with get_context('spawn').Pool(4) as po:
        for k,o in po.imap_unordered(job,[(k,i) for k in DES for i in range(int(sys.argv[1]))]):
            for x in o: R.setdefault((k,x[0]),[]).append(x[1:])
    print('henna below tap, uL:',os.environ['DEAD'])
    for k,v in sorted(R.items()): v=np.array(v); print(k,'score %.2f  tail median %.2f mm, worst lines %.2f mm'%tuple(np.median(v,0)))
