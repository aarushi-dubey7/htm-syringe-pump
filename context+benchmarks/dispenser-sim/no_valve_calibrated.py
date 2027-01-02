"""Same errors as no_valve.py, but each simulated filling gets a short test strip first: the pull-back (or the tap's
timing) is picked on strip 1 and judged on strip 2, with the pull-back then 25% too small, right, and 25% too big."""
import sys, numpy as np, json
from itertools import product
from sim2 import *
from no_valve import W, D
DES={'G2':W['G2 Pull back only, syringe + 80 mm tube'],'G3':W['G3 Pull back only, 10 mL syringe right above tip'],
     'G4':W['G4 Pull back only, 3 mL syringe right above tip'],'A8':D['A8 Syringe on lift 80 mm + turning tap'],'B8':D['B8 Syringe on lift 80 mm + pull-back pin']}
pre=10; S1,T1=schedule(1,pre); S2,T2=schedule(2,pre)
def drawn_in(q,s): return max(-np.minimum(q[int(b/.01):int(s[e+1][0]/.01)],0).sum()*.01 for e,(a,b) in enumerate(s[:-1]))
def job(a):
    k,it,bub=a; d=DES[k]; p=sample(np.random.default_rng(100+it))
    if bub: p['Vair']=400./d.get('va',1.)
    best=None; grid=[1.] if d['valve'] else [3,6,10,15,22,32,45,60,80,110]
    for lead,lag,dv in product([0,.08,.2,.4],[.04,.12,.25,.4],grid):
        t=dict(lead=lead,lag=lag,dv=dv,Pair=0); q,_=run(*args(d,p,t,S1,T1,pre,dt=4e-4)); s=score(*metrics(q,S1,pre,lead))
        if not d['valve']: s+=.5*max(0,drawn_in(q,S1)-.5)     # a person would see the tip sucking air and back off
        if np.isfinite(s) and (best is None or s<best[0]): best=(s,t)
    o=[]
    for f in (.75,1.,1.25):
        t=dict(best[1]); t['dv']*=f; q,_=run(*args(d,p,t,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,t['lead'])
        o.append((score(*m),np.median(abs(m[0])),np.median(m[3]),np.percentile(m[3],95),drawn_in(q,S2)))
    return k,bub,best[1]['dv'],o
if __name__=='__main__':
    from multiprocessing import get_context
    n=int(sys.argv[1]); R={}
    with get_context('spawn').Pool(4) as po:
        for k,b,dv,o in po.imap_unordered(job,[(k,i,b) for k in DES for b in (0,1) for i in range(n)]): R.setdefault((k,b),[]).append((dv,o))
    for (k,b),v in sorted(R.items()):
        print(k,'bubble' if b else 'normal','pull-back uL',sorted(x[0] for x in v)[len(v)//2])
        for j,f in enumerate(('-25%','right','+25%')):
            z=np.array([x[1][j] for x in v]); print('   %-6s score med %.2f p90 %.2f | start med %.2f | tail med %.2f, worst %.2f | sucks >1uL air in %d of %d'%(f,np.median(z[:,0]),np.percentile(z[:,0],90),np.median(z[:,1]),np.median(z[:,2]),np.median(z[:,3]),(z[:,4]>1).sum(),len(z)))
