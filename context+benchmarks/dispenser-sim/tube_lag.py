"""Start and stop lag at the tip, 300 mm x 3 mm tube with a pull-back valve. Run: python3 tube_lag.py 24
untimed = pump and valve get no head start; fixed = one setting for all fillings; strip = a test strip first."""
import sys
from bowden_valve import *
V_=V
D=dict(DES['400 mm tube, pull-back valve'],L=300)
def one(i):
    p=sample(np.random.default_rng(300+i)); o=[]
    for t in (dict(lead=0,lag=0,dv=1.,Pair=0),pick(D,nominal()),pick(D,p)):
        q,_=run(*args(D,p,t,S2,T2,pre,dt=4e-4)); m=metrics(q,S2,pre,t['lead'])
        o+=[np.median(m[0])/V_*1000,np.median(m[1])/V_*1000,np.median(m[3]),t['lead']*1000,t['lag']*1000,score(*m)]
    return o
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('spawn').Pool(4) as po: R=np.array(po.map(one,range(int(sys.argv[1]))))
    print('speed %.1f mm/s; numbers are middle (5%%..95%%) over fillings'%V_)
    f=lambda x:'%.0f (%.0f..%.0f)'%(np.median(x),*np.percentile(x,[5,95])); g=lambda x:'%.2f (%.2f..%.2f)'%(np.median(x),*np.percentile(x,[5,95]))
    for j,w in enumerate(('untimed','fixed','strip')):
        r=R[:,6*j:6*j+6]; print(w,'| start late ms',f(r[:,0]),'| stop late ms',f(r[:,1]),'| tail mm',g(r[:,2]),'| head start ms',f(r[:,3]),f(r[:,4]),'| error',g(r[:,5]))
