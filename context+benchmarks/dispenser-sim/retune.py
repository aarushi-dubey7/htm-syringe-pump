"""Does re-tuning the valve timing for the actual paste each session help? 150 mm cartridge."""
import sim, numpy as np
from multiprocessing import get_context
def job(i):
    d=sim.D['Cartridge, 150 mm tube, stiff short tip'] if i>=100 else sim.D['Cartridge, 150 mm tube']
    r=np.random.default_rng(1000+i%100); p=sim.sample(r); q=dict(p,drift=1.)
    _,g=sim.tune(d); save=sim.nominal; sim.nominal=lambda:q; _,t=sim.tune(d); sim.nominal=save
    sc,T=sim.schedule(2,10); o=[]
    for tu in(g,t):
        m=sim.metrics(sim.run(*sim.args(d,p,tu,sc,T,10,dt=4e-4))[0],sc,10,tu["lead"]); o.append([m[0],m[1],m[3]])
    return i,o
if __name__=='__main__':
    with get_context('spawn').Pool(4) as po: R=po.map(job,list(range(12))+list(range(100,112)),chunksize=1)
    for lab,lo in(('standard tip',0),('stiff tip',100)):
        for k,n in((0,'fixed timing'),(1,'retuned each session')):
            x=[np.concatenate([o[k][j] for i,o in R if lo<=i<lo+100]) for j in range(3)]
            print(lab,n,'start/end/blob 95%:',[round(float(np.percentile(abs(v),95)),2) for v in x],'median',[round(float(np.median(abs(v))),2) for v in x])
