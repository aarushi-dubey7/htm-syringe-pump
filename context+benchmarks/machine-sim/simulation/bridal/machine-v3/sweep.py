import sys,a2,reach,reach2,numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(a):
    stop,roll,spread,thumb,flip=a;a2.STOPS=(-stop,0.,stop) if stop else (0.,);a2.COMFORT=roll;a2.SPREAD=spread;f0=a2.setsize
    a2.THUMB=thumb
    _,st,tag,why=reach2.job(('medium',flip,700,{}));return a,st,tag
if __name__=='__main__':
    C=[(50,(-50.,15.),.5,0),(50,(-50.,15.),.5,14),(50,(-50.,15.),.5,20),(50,(-60.,20.),.5,14)]
    with ProcessPoolExecutor(9) as ex: R=list(ex.map(one,[c+(f,) for c in C for f in(False,True)]))
    for i,c in enumerate(C):
        d,u,tag=R[2*i][1],R[2*i+1][1],R[2*i][2];b=np.maximum(d,u);print(c);
        for k,n in((4,'20deg'),(3,'30deg')): print('   ',n,' '.join(f'{r}:{100*np.mean(b[tag==j]>=k):.0f}' for j,r in enumerate(reach.REGIONS)),'| all',round(100*np.mean(b>=k)))
