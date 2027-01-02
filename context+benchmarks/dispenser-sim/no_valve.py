"""Ways to stop the henna without a tap, run with the same errors as sim2.py.
Run: python3 no_valve.py 60      (add PINCH=1 in front for the smaller pinch)"""
import sys, json, os
from sim2 import S, D, one
N=dict(S,valve=0)
W={
 'G1 Pull back only, syringe + 220 mm tube':dict(N,k=0,L=220,soft=60/220),
 'G2 Pull back only, syringe + 80 mm tube':dict(N,k=0,L=80),
 'G3 Pull back only, 10 mL syringe right above tip':dict(N,k=0,L=8,sil=0),
 'G4 Pull back only, 3 mL syringe right above tip':dict(N,k=0,L=8,sil=0,bore=8.7,cs=.4,va=.3),
}
P={'P Syringe 80 mm, pinch':D['R8 Syringe on lift 80 mm, 1 mm pinch']}
R={k:D[k] for k in ('A8 Syringe on lift 80 mm + turning tap','B8 Syringe on lift 80 mm + pull-back pin')}
if __name__=='__main__':
    from multiprocessing import get_context
    sets=P if os.environ.get('PINCH') else {**W,**P,**R}
    out={}
    with get_context('spawn').Pool(4) as po:
        for n,r in po.imap_unordered(one,[(n,d,int(sys.argv[1])) for n,d in sets.items()]):
            out[n]=r; print(n,r['tuned'],*[(m,{a:r[m][a] for a in('start95','start50','end50','blob95','width95','score','p95','bad')}) for m in('normal','bubble','thick')],sep='\n   ',flush=True)
    json.dump(out,open('/tmp/nv%s.json'%os.environ.get('PINCH',''),'w'),indent=1)
