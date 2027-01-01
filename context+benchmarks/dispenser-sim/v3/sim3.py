"""Henna dispenser simulation, version 3. Units: mm, s, uL (=mm^3), kPa, kPa.s^n.

What is different from sim2.py:
 * every volume, bore and stiffness comes from the drawn design, not from a guessed "compliance"
 * the tip is a real taper, solved slice by slice
 * the machine starts empty of pressure and has to prime itself
 * a retracted henna surface (void) has to refill before the line can start
 * the whole line counts, first and last millimetre included, and drips become dots with a diameter
 * the valve pushes henna both ways with a volume worked out from the squeezed tube
Paste thickness is still NOT measured on real henna. See calibrate.py for the kitchen test that fixes that."""
import numpy as np, sys, json, os
from numba import njit
V=float(os.environ.get('SPEED','6')); W0=.6; H=.4; AREA=W0*H*np.pi/4; Q0=V*AREA; P0=101.3; NT=5
PLIM=float(os.environ.get('PLIM',180.))
SI=3000.; PP=1.3e6; PC=2.3e6; PTFE=5e5        # Young's moduli, kPa
A_PUMP=np.pi*14.5**2/4
def cpl(ri,ro,E): return 3*ro**2/(E*(ro**2-ri**2))   # relative bore growth per kPa, thick wall tube
TIPV=sum(np.pi*np.interp(z,[0,21,26],[.25,2.,2.1])**2*.05 for z in np.arange(.025,26,.05))
# ---- the designs, as drawn. below/above: tube lengths; water: pump drives a water line, not the henna
BASE=dict(Lab=70.,Rab=1.,Eab=SI,Rab_o=2.,res=10000.,Cres=.0,water=1,slew=.10)
CAM=dict(valve=1,Rv=1.,Lv=12.,Vb_soft=0.,Vb_hard=TIPV+45+150,Cbtn=.01,close=.05,rel=1.,slew=.15)
FORK=dict(valve=1,Rv=1.,Lv=6.,Vb_soft=31.,Vb_hard=TIPV+22,close=.5*.785*4*(1.2+1.5),rel=1.,slew=.10)
TAP=dict(valve=1,Rv=1.,Lv=12.,Vb_soft=0.,Vb_hard=TIPV+45,close=.05,rel=0.,slew=.15)
PINCH=dict(valve=1,Rv=1.,Lv=6.,Vb_soft=31.,Vb_hard=TIPV+22,close=.5*.785*4*(3.4+1.5),rel=0.,slew=.06)
D={
 '0 Machine as drawn now (300 mm soft tube, pinch)':dict(BASE,**dict(PINCH,Lab=250.,water=0)),
 '1 Syringe + pull-back tap':dict(BASE,**CAM),
 '2 Syringe + turning tap':dict(BASE,**TAP),
 '3 Cone in water jar + pull-back tap':dict(BASE,**dict(CAM,res=13000.,Cres=.19,Lab=75.)),
}
@njit
def tau(g,ty,K,n): return ty+K*g**n
@njit
def wall(Q,R,ty,K,n):             # wall stress that gives flow Q in a round bore
    lo=ty; hi=ty+1e4
    for _ in range(60):
        m=.5*(lo+hi); a=m-ty
        q=np.pi*R**3*n*a**(1+1/n)/(K**(1/n)*m**3)*(a*a/(3*n+1)+2*ty*a/(2*n+1)+ty*ty/(n+1)) if a>0 else 0.
        if q<Q: lo=m
        else: hi=m
    return .5*(lo+hi)
@njit
def table(rs,dz,ty,K,n,qs):       # pressure needed for each flow through a stack of slices
    out=np.zeros(len(qs))
    for i in range(len(qs)):
        for r in rs: out[i]+=2*dz/r*(wall(qs[i],r,ty,K,n) if qs[i]>0 else ty)
    return out
QS=np.concatenate([[0.],np.geomspace(1e-5,400,90)])
TR=np.interp(np.arange(.25,26,.5),[0,21,26],[.25,2.,2.1])
@njit
def flow(dp,tab,qs):
    s=1. if dp>0 else -1.; a=abs(dp)
    if a<=tab[0]: return 0.
    if a>=tab[-1]: return s*qs[-1]
    return s*np.interp(a,tab,qs)
@njit
def run(C0,Va,Cc,Cb,T1,Tv,Tt,Qs,lash,close,rel,pd,slew,lead,lag,wob,pulse,sched,T,t4,t1,dt,every,down):
    N=NT; P=np.zeros(N+2); void=0.; op=0.; slack=0.; pk=0.; sq=0.; m=int(T/dt); out=np.zeros(m//every+1); acc=0.; fb=1.; h=0.
    for i in range(m):
        t=i*dt; u=0.; want=0.
        if t<t4: u=4*Q0; want=1.
        elif t<t4+t1: u=Q0; want=1.
        else:
            for e in range(len(sched)):
                if sched[e,0]-lead<=t<sched[e,1]-lag: u=Q0*(sched[e,1]-sched[e,0])/max(.05,(sched[e,1]-lag)-(sched[e,0]-lead)); want=1.
        if slack<lash and u>0: slack+=u*dt; u=0.
        if P[0]>PLIM: u=0.        # pressure cut-off: a listed stopcock is rated 200 kPa (29 psi), so the pump must stop below that
        u*=1+pulse*np.sin(2*np.pi*t/24.)
        step=max(-dt/slew,min(dt/slew,want-op)); op+=step
        # squeeze sleeve: pressed before the tap opens, let go only after the tap is shut
        s2=max(-dt/.05,min(dt/pd,(1. if want>0 or op>0 else 0.)-sq)); sq+=s2
        F=np.zeros(N+2); C=np.zeros(N+2)
        C[0]=C0+Va*P0/(P0+max(P[0],-60.))**2; C[1:N+1]=Cc; C[N+1]=Cb
        for j in range(N+1):
            d=P[j]-P[j+1]
            if j<N: q=flow(d,T1,Qs)
            else: q=op**3*flow(d,Tv,Qs)
            lim=.35*abs(d)*C[j]*C[j+1]/(C[j]+C[j+1])/dt; F[j]=max(-lim,min(lim,q))
        q=flow(P[N+1],Tt,Qs); lim=.35*abs(P[N+1])*Cb/dt; q=max(-lim,min(lim,q))
        if q<0 and P[N+1]<0: void-=q*dt
        elif q>0 and void>0:
            use=min(void,q*dt); void-=use; acc-=use
        P[0]+=dt*(u-F[0])/C[0]
        w=wob*np.cos(2*np.pi*t/3.7)
        for j in range(1,N+1): P[j]+=dt*(F[j-1]-F[j]+w)/Cc
        # closing (step<0) pushes `close` each way and lets the squeezed lower tube spring back by `rel`
        # the tube cannot pull harder than its own springiness: 25 kPa
        dv=-step*close+s2*rel
        if dv<0 and P[N+1]<-25: dv=0.
        P[N+1]+=(dt*(F[N]-q)+dv)/Cb; P[N]+=-step*close/Cc
        acc+=max(q,0.)*dt
        pk=max(pk,P[0])
        if i%every==every-1: out[i//every]=acc/(dt*every); acc=0.
    return out,pk
def nominal(): return dict(ty=.12,K=.045,n=.40,drift=1.,air=60.,micro=.01,lash=.05,wob=.0005,pulse=.01,dclose=1.,drel=1.,softE=1.,dead=1.)
def sample(r,f=None):
    L=lambda s:float(np.exp(r.normal(0,s))); p=nominal(); f=L(.5) if f is None else f*L(.1)
    p.update(ty=.12*f*L(.2),K=.045*f*L(.2),n=r.uniform(.3,.55),drift=L(.12),air=60*L(.8),micro=r.uniform(.003,.03),lash=r.uniform(.02,.2)*A_PUMP*.1,
             wob=r.uniform(0,.002),pulse=r.uniform(0,.03),dclose=L(.25),drel=L(.25),softE=L(.2),dead=L(.2)); return p
def setup(d,p,tu,dt,cal=True):
    k=p['drift']; ty,K,n=p['ty']*k,p['K']*k,p['n']
    T1=table(np.full(4,d['Rab']),d['Lab']/NT/4,ty,K,n,QS); Tv=table(np.full(3,d['Rv']),d['Lv']/3,ty,K,n,QS); Tt=table(TR,.5,ty,K,n,QS)
    Vab=np.pi*d['Rab']**2*d['Lab']; air=p['micro']/P0
    Cc=Vab/NT*(cpl(d['Rab'],d['Rab_o'],d['Eab']*p['softE'])+air)+.004
    Cb=d.get('Cbtn',0.)+d['Vb_soft']*cpl(1.,2.,SI*p['softE'])+p['dead']*d['Vb_hard']*(3e-5+air)+.004
    # syringes: 2e4 kPa bulk stiffness of toothpaste in a plastic syringe, measured by Simeunovic & Hoelzle
    C0=d['res']/2.04e4+d['res']*.5*max(0,p['micro']-.005)/P0+d['Cres']
    if d['water']: C0+=10000/2.04e4*.5+1100*cpl(1.,2.,PTFE)+.05
    Va=p['air']*(1.6 if d['water'] else 1.)
    rel=(d['rel']>0)*max(0.,tu.get('rel',0.)*p['drel'])
    return (C0,Va,Cc,Cb,T1,Tv,Tt,QS,p['lash'],d['close']*p['dclose'],rel,tu.get('pd',.05),d['slew'],tu['lead'],tu['lag'],p['wob']*1.,p['pulse'])
def prime(d,p,tu):
    '''Automatic priming: push until the test stripe is within 5% of its set width, then stop.'''
    ev=np.array([[1e9,2e9]]); best=None
    for t4 in (40,):
        q,_=run(*setup(d,p,tu,DT*2),ev,t4+1000,t4,1000,DT*2,int(round(.01/(DT*2))),0.)
        m=q[:len(q)//500*500].reshape(-1,500).mean(1)/Q0; k0=int(t4/5)
        ok=[k for k in range(k0+1,len(m)) if np.all(abs(m[k-1:k+1]-1)<.05)]
        t1=(ok[0]+1)*5-t4 if ok else 1000
        if best is None or t4+t1<sum(best): best=(t4,t1)
    return best
def schedule(r,t0):
    t=t0+1.5; ev=[]
    for i in range(12):
        L=r.uniform(3,35) if i else 10.; ev.append((t,t+L/6)); t+=L/6+(20. if i==7 else r.uniform(.8,2.))
    ev=np.array(ev); return ev,t+1.
def metrics(q,S,w=.01):
    t=(np.arange(len(q))+.5)*w; R=dict(start=[],sdot=[],edot=[],bad=[],miss=[],W=[]); hang=0.
    for e,(a,b) in enumerate(S):
        prev=S[e-1][1] if e else S[0][0]-1.
        pre=q[(t>=max(prev+.1,a-1.))&(t<a)].sum()*w      # henna that came out before the stroke: blob at the start
        if e: pre=q[(t>=prev+.1)&(t<a)].sum()*w
        l=(t>=a)&(t<b); x=q[l]/Q0
        nxt=q[(t>=b)&(t<b+.1)].sum()*w
        on=np.where(x>.5)[0]; R['start'].append((on[0]*w*V) if len(on) else (b-a)*V)
        dot=lambda v: float(np.sqrt(W0**2+4*max(v,0)/(np.pi*H)))
        R['sdot'].append(dot(pre)); R['edot'].append(dot(nxt))
        k=max(1,int(round(.25/V/w))); xs=np.convolve(x,np.ones(k),'same')/np.convolve(np.ones(len(x)),np.ones(k),'same') if len(x)>k else x
        R['bad'].append(float(np.mean(abs(xs-1)>.2))*(b-a)*V); R['miss'].append(float(np.mean(xs<.3))*(b-a)*V); R['W']+=list((xs-1)*W0)
    R['len']=float(sum(b-a for a,b in S)*V); return R
def score(R): return np.mean(R['bad'])+2*np.sqrt(np.mean((np.array(R['sdot'])-W0)**2))+2*np.sqrt(np.mean((np.array(R['edot'])-W0)**2))
DT=float(os.environ.get('DT','2.5e-4')); T4=float(os.environ.get('PRIME4','40')); T1_=float(os.environ.get('PRIME1','30'))
def sim(d,p,tu,seed,dt=None,t4=None,t1=None):
    dt=dt or DT; t4=T4 if t4 is None else t4; t1=T1_ if t1 is None else t1
    S,T=schedule(np.random.default_rng(seed),t4+t1); q,pk=run(*setup(d,p,tu,dt),S,T,t4,t1,dt,int(round(.01/dt)),0.); return q,S,pk
def tune(d,p=None,fine=False):
    """The machine's own test stripe: draw lines, look at them with the camera, adjust three numbers."""
    p=p or nominal(); best=(1e9,None)
    rels=[0.] if d['rel']==0 else [0.,.3,.6,1.,1.6]
    for rel in rels:
        for pd in ([.05,.25,.6] if rel else [.05]):
            for lead in (0,.05,.1,.15,.25,.4):
                for lag in (0,.05,.1,.15,.25):
                    tu=dict(lead=lead,lag=lag,rel=rel,pd=pd); q,S,_=sim(d,p,tu,1,dt=5e-4,t4=20,t1=40); s=score(metrics(q,S))
                    if s<best[0]: best=(s,tu)
    return best
def summary(Rs,pk):
    c=lambda k:np.concatenate([R[k] for R in Rs]); L=sum(R['len'] for R in Rs); W=abs(c('W')); q=np.percentile
    return dict(start50=q(c('start'),50),start95=q(c('start'),95),sdot50=q(c('sdot'),50),sdot95=q(c('sdot'),95),edot50=q(c('edot'),50),edot95=q(c('edot'),95),
        bad=100*c('bad').sum()/L,miss=100*c('miss').sum()/L,w95=q(W,95),kPa50=q(pk,50),kPa95=q(pk,95),score=float(np.mean([score(R) for R in Rs])))
def study(a):
    name,d,Ns,f,tu=a; r=np.random.default_rng(11); tu=tu or tune(d)[1]; Rs=[];pk=[];pr=[];ps=[]
    for i in range(Ns):
        p=sample(r,f); ps.append(p); t4,t1=prime(d,p,tu); q,S,k=sim(d,p,tu,100+i,t4=t4,t1=t1); pr.append((t4+t1,(4*t4+t1)*Q0/1000)); Rs.append(metrics(q,S)); pk.append(k)
    z=summary(Rs,pk); pr=np.array(pr); z.update(prime_s50=np.median(pr[:,0]),prime_s95=np.percentile(pr[:,0],95),prime_mL95=np.percentile(pr[:,1],95)); z['_raw']=[(p_,score(R),float(np.mean(R['bad'])),float(np.mean(R['edot'])),float(np.mean(R['sdot'])),k) for p_,R,k in zip(ps,Rs,pk)]; return name,tu,z
def show(n,tu,s): print(n[:46].ljust(47),{k:round(v,2) for k,v in tu.items()},' '.join(f'{k}={v:.2f}' for k,v in s.items() if k[0]!='_'),flush=True)
if __name__=='__main__':
    from multiprocessing import get_context
    Ns=int(sys.argv[1]); fs=[None if x=='-' else float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [None]; pick=sys.argv[3] if len(sys.argv)>3 else '0123'
    out={}; names=[n for n in D if n[0] in pick]
    with get_context('spawn').Pool(4) as po:
        tus=dict(zip(names,po.map(tune,[D[n] for n in names],chunksize=1)))
        for f in fs:
            print('## henna thickness x',f or 'random spread around the middle guess',flush=True)
            for x in po.imap(study,[(n,D[n],Ns,f,tus[n][1]) for n in names],chunksize=1): show(*x); out[f'{x[0]}|{f}']=x[1:]
    json.dump(out,open(f'res3_{pick}.json','w'))
