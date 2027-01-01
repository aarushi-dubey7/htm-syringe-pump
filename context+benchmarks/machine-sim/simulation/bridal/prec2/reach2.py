import sys,json,a2,core,check,reach;from a2 import *
from concurrent.futures import ProcessPoolExecutor
BL=[]
FL=np.array([-1.,1.,-1.])
def build(size,flip,tilt=True,stops=None):
    core.setsize(size);m=A2(flip,tilt,stops);m.home=check.home(m)|m.extra;m.ok.add(frozenset(('floor','hand')));m.home|={('floor',0,'hand',x) for x in range(8)};m.offset=np.array([0,0,max(v[:,2].max() for v in m.by['hand']['V'])])
    if flip: m.by['hand']['V']=[v*FL+m.offset for v in m.by['hand']['V']]
    m.home={h for h in m.home if not('hand' in(h[0],h[2]) and 'nozzle' in(h[0],h[2]))};m.blocker=None;return m
def cand(m,p,n):
    c=[x for x in m.cands(p,n) if x[2]@n>=reach.MARG];return np.array([x[2] for x in c]).reshape(-1,3),lambda j:c[j][1]
reach.candidates=cand
def job(a):
    size,flip,count,cfg=a;reach.surface.cache_clear();p,n,tag=reach.sample(size,count);m=build(size,flip,**cfg)
    if flip: p,n=p*FL+m.offset,n*FL
    st=[];why={}
    for x,y in zip(p,n):
        s=reach.classify(m,x,y);st.append(s)
        if s==2 and m.blocker: BL.append((np.round(x),np.round(y,1),m.blocker));why[m.blocker[0],m.blocker[2]]=why.get((m.blocker[0],m.blocker[2]),0)+1
    return a,np.array(st),tag,why
if __name__=='__main__':
    cnt=int(sys.argv[1]);sizes=sys.argv[2].split(',');cfgs=[dict(tilt=False),dict()]
    jobs=[(s,f,cnt,c) for c in cfgs for s in sizes for f in(False,True)]
    R={}
    with ProcessPoolExecutor(9) as ex:
        for a,st,tag,why in ex.map(job,jobs): R[a[0],a[1],str(a[3])]=(st,tag);print(a[0],'palm up' if a[1] else 'palm down',a[3],'blocked by',sorted(why.items(),key=lambda t:-t[1])[:6])
    for c in cfgs:
        for s in sizes:
            d,tag=R[s,False,str(c)];u,_=R[s,True,str(c)]
            def f(x,k): return ' '.join(f'{r[:9]}:{100*np.mean(x[tag==i]>=k):.0f}' for i,r in enumerate(reach.REGIONS))+f' | all {100*np.mean(x>=k):.0f}'
            print(c,s);print('  down',f(d,4));print('  up  ',f(u,4));print('  both',f(np.maximum(d,u),4));print('  both within 30deg',f(np.maximum(d,u),3))
