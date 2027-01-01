
import reach2 as r,reach,numpy as np
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
  with ProcessPoolExecutor(6) as ex: R=list(ex.map(r.job,[(s,f,900,{}) for s in('small','medium','large') for f in(False,True)]))
  for i,s in enumerate(('small','medium','large')):
    d,u,tag=R[2*i][1],R[2*i+1][1],R[2*i][2];p,n,_=reach.sample(s,900);b=np.maximum(d,u)
    for nm,m in(('back half',n[:,2]>0),('front half',n[:,2]<0),('all',n[:,2]>-9)): print(s,nm,round(100*np.mean(b[m]>=4)),'within 30:',round(100*np.mean(b[m]>=3)))
    print('  ',{k:(round(100*np.mean(b[tag==j]>=4)),round(100*np.mean(b[tag==j]>=3))) for j,k in enumerate(reach.REGIONS)},'cam blocked',int(np.sum(b==4)))
