"""Bowden layout: syringe and motor fixed at the side, a long PTFE tube to the nozzle, with or without a tap at the nozzle.
Same errors as no_valve_calibrated.py, settings picked on a test strip. Run: python3 bowden.py 8"""
import sys, numpy as np, os
os.environ.setdefault('DEAD','12')
from itertools import product
from sim2 import *
from no_valve import N
from no_valve_calibrated import S1,T1,S2,T2,pre,drawn_in
B=dict(k=0,sil=0,bore=12.06,cs=.7,va=.5); TAP=dict(S,**{**B},pin=2.,pl=12.,vt='tap',slew=.15,ct=.012)
L=500
DES={'0 syringe on the tip, no tap':dict(N,**B,L=8),
 '1 tube 2 mm bore, no tap':dict(N,**B,L=L,d=2.),'2 tube 3 mm bore, no tap':dict(N,**B,L=L,d=3.),'3 tube 4 mm bore, no tap':dict(N,**B,L=L,d=4.),
 '4 tube 2 mm bore, tap at nozzle':dict(TAP,L=L,d=2.),'5 tube 3 mm bore, tap at nozzle':dict(TAP,L=L,d=3.),'6 tube 4 mm bore, tap at nozzle':dict(TAP,L=L,d=4.)}
def job(a):
    k,it=a; d=DES[k]; p=sample(np.random.default_rng(100+it)); best=None
    g=product([0,.08,.2,.4],[-.1,0,.06,.12,.2,.4],[1.]) if d['valve'] else product([0,.1,.3],[.04,.15,.4],[8,20,45,85,140,220])
    for lead,lag,dv in g:
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(d,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))
        if not d['valve']: s+=.5*max(0,drawn_in(q,S1)-.5)
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    q,pk=run(*args(d,p,best[1],S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,best[1]['lead'])
    th=dict(p,ty=.28,K=.11); _,pt=run(*args(d,th,best[1],S2,T2,pre,dt=4e-4))
    return k,[np.median(abs(m[0])),np.median(abs(m[1])),np.median(m[3]),np.percentile(m[3],95),np.percentile(abs(m[2]),95),pk,pt]
if __name__=='__main__':
    from multiprocessing import get_context
    R={}
    with get_context('spawn').Pool(4) as po:
        for k,o in po.imap_unordered(job,[(k,i) for k in DES for i in range(int(sys.argv[1]))]): R.setdefault(k,[]).append(o)
    for k,v in sorted(R.items()):
        d=DES[k]; m=np.median(np.array(v),0)
        print('%-33s start %.2f mm, end %.2f, tail %.2f, worst tails %.2f, width %.2f | pressure %.0f kPa, thick paste %.0f kPa = %.0f N | %.1f mL in the tube'%(k,*m[:7],m[6]*.1142,np.pi*d['d']**2/4*d['L']/1000))
