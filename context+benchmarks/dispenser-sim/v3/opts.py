"""Can the start dot be made smaller? Each row changes one thing on design 1 or 2."""
from sim3 import *; from multiprocessing import get_context
A=D['1 Syringe + pull-back tap']; B=D['2 Syringe + turning tap']; t=dict(lead=.1,lag=.1,rel=0.,pd=.05)
J=[('tap, as tuned',B,dict(t,lead=.25)),('tap, no early start',B,dict(t,lead=0.)),('tap, .05 early',B,dict(t,lead=.05)),('tap, .05 early, stop .25 early',B,dict(t,lead=.05,lag=.25)),
 ]+[(f'pull-back {r} uL, pressed over {p} s, lead {l}',A,dict(lead=l,lag=.1,rel=r,pd=p)) for r in(.3,.6,1.) for p in(.25,.6) for l in(.0,.1)]
if __name__=='__main__':
    with get_context('spawn').Pool(4) as po:
        for x in po.imap(study,[(n,d,12,None,tu) for n,d,tu in J],chunksize=1): show(*x)
