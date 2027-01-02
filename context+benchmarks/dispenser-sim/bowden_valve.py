"""Upright pump without a valve against a 400 mm tube with a pull-back valve at the nozzle.
'fixed' = one setting for every filling. 'strip' = a test strip first for each filling. Run: python3 bowden_valve.py 16"""
import sys, numpy as np, os
os.environ.setdefault('DEAD','12')
from itertools import product
from sim2 import *
from no_valve import N
from no_valve_calibrated import S1,T1,S2,T2,pre,drawn_in
B=dict(k=0,sil=0,bore=12.06,cs=.7,va=.5)
DES={'upright, no valve':dict(N,**B,L=8),'400 mm tube, pull-back valve':dict(S,**B,L=400,d=3.,pl=8.,vt='pull',slew=.10,ct=.012,pin=1.6)}
def pick(d,p):
    best=None
    g=product([0,.08,.2,.4],[-.1,0,.06,.12,.2,.4],[1.]) if d['valve'] else product([0,.08,.2],[.04,.15,.3],[8,20,35,55,85,120])
    for lead,lag,dv in g:
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(d,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))
        if not d['valve']: s+=.5*max(0,drawn_in(q,S1)-.5)
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    return best[1]
def job(a):
    k,it=a; d=DES[k]; p=sample(np.random.default_rng(300+it)); o=[]
    for t in (pick(d,nominal()),pick(d,p)):
        q,_=run(*args(d,p,t,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,t['lead']); o+=[score(*m),np.median(m[3])]
    return k,o
if __name__=='__main__':
    from multiprocessing import get_context
    R={}
    with get_context('spawn').Pool(4) as po:
        for k,o in po.imap_unordered(job,[(k,i) for k in DES for i in range(int(sys.argv[1]))]): R.setdefault(k,[]).append(o)
    for k,v in R.items():
        v=np.array(v)
        for j,w in ((0,'fixed'),(2,'strip')): print('%-30s %s: error typical %.2f, 9 in 10 under %.2f, worst %.2f | tail typical %.2f mm, worst filling %.2f'%(k,w,np.median(v[:,j]),np.percentile(v[:,j],90),v[:,j].max(),np.median(v[:,j+1]),v[:,j+1].max()))
