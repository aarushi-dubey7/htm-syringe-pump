"""Upright pump (no valve) against the Bowden layout (stiff tube and pull-back valve at the nozzle), on the SAME fillings.
Written from scratch instead of reusing sim2.py's run(), so that the two programs can check each other.
Units mm, s, uL, kPa. Henna = Herschel-Bulkley paste. Nothing is measured: every range is an assumption (see fill()).
Beyond sim2.py: the play differs at every reversal, the henna is lumpy and thickens after the test strip, the air
changes as the syringe empties, and motor and servo timing jitter. Each filling sets itself on a test strip first.
Run: python3 bowden_vs_upright.py FILLINGS [scenario ...]      scenarios are listed in SC"""
import sys, os, json, numpy as np
from itertools import product
from numba import njit
V=6.; AREA=.6*.4*np.pi/4; Q0=V*AREA; P0=101.3; BORE=12.06; DT=float(os.environ.get('DT','4e-4')); NP=int(os.environ.get('NP','8')); AP=np.pi*BORE**2/4
@njit(error_model='numpy')
def hb(dp,R,L,ty,K,n):
    w=abs(dp)*R/(2*L)
    if w<=ty: return 0.
    a=w-ty; q=np.pi*R*R*R*n*a*(a/K)**(1/n)/(w*w*w)*(a*a/(3*n+1)+2*ty*a/(2*n+1)+ty*ty/(n+1))
    return q if dp>0 else -q
@njit(error_model='numpy')
def sim(valve,N,L,R,Ct,Cn,Cs,Va,ty,K,n,Rv,Lv,pull,ub,sw,z,slew,gmin,loss,back,a,b,on,off,dv,wob,mult,slow,rest,dt,T,pre,Pi):
    """a,b = wanted start and end of each line; on,off = when the pump and valve really act; loss = uL lost per reversal"""
    # lumps pass the tip quickly but average out along a tube that takes minutes to empty: 'slow' scales them there.
    # rest = how much still henna stiffens (0.4 = +40%); it sets in about 30 s and flow breaks it down.
    # void = henna pulled back up the tip: it has to be refilled before anything lands on the skin again.
    uo=1.; void=0.; qo=0.; lt=0.; lq=.6; gt=4/(np.pi*R**3); P=Pi.copy(); F=np.zeros(N+2); m=int(T/dt); ev=int(round(.01/dt)); out=np.zeros(m//ev+1); pk=0.; op=1.; slack=0.; E=len(a); e=0; Lc=L/N; Cc=Ct/N
    for i in range(m):
        t=i*dt; mm=mult[min(int(t/.1),len(mult)-1)]; mu=mm*(1+rest*lt); ms=(1+(mm-1)*slow)*(1+rest*lq); u=0.; want=0.
        if t<pre: u=Q0; want=1.
        else:
            while e<E-1 and t>=on[e+1]-.26: e+=1
            if on[e]<=t<off[e]: u=Q0*(b[e]-a[e])/max(.2,off[e]-on[e]); want=1.
            elif valve==0:
                if off[e]<=t<off[e]+.25: u=-dv/.25
                elif e>0 and on[e]-.25<=t<on[e]: u=dv/.25
                elif e>0 and off[e-1]<=t<off[e-1]+.25: u=-dv/.25
        d=0.
        if valve: o0=op; d=max(-dt/slew,min(dt/slew,want-op)); op+=d; seat=max(0.,(op-z)/(1-z))
        if u>0 and uo<=0 and e>0 and t>=pre: slack=max(0.,slack+back[e])      # the plunger does not come back to exactly the same spot
        uo=u
        if u<0:
            g=min(-u*dt,max(0.,loss[e]-slack)); slack+=g; u+=g/dt
        elif u>0 and slack>0:
            g=min(u*dt,slack); slack-=g; u-=g/dt
        C0=Cs+Va*P0/(P0+max(P[0],-60.))**2
        for j in range(N+1):
            if j==N and valve: f=max(seat**3,gmin)*hb(P[j]-P[j+1],Rv,Lv,ty*mu,K*mu,n)
            else: f=hb(P[j]-P[j+1],R,Lc if 0<j<N else Lc*.5,ty*ms,K*ms,n)
            ca=C0 if j==0 else Cc; cb=Cn if j==N else Cc; cap=.4*abs(P[j]-P[j+1])*ca*cb/(ca+cb)/dt
            F[j]=max(-cap,min(cap,f))
        q=hb(P[N+1],.25,5.,ty*mu,K*mu,n); cap=.4*abs(P[N+1])*Cn/dt; q=max(-cap,min(cap,q))
        if rest>0: lt+=dt*((1-lt)/30-lt*.05*abs(q)*81.); lq+=dt*((1-lq)/30-lq*.05*abs(F[N//2])*gt)
        if q<0: void-=q*dt; qo=q
        else: g=min(void,q*dt); void-=g; qo=q-g/dt
        P[0]+=dt*(u-F[0])/C0; w=wob*np.cos(1.7*t)*1.7
        for j in range(1,N+1): P[j]+=dt*(F[j-1]-F[j]+w/N)/Cc
        P[N+1]+=dt*(F[N]-q)/Cn
        if valve:       # first part of the stroke shuts the seat (and moves ub at the valve), the last part z sucks the tip back
            d2=min(op,z)-min(o0,z)
            P[N]+=(ub*(d-d2)/(1-z)-sw*d)/Cc; P[N+1]-=sw*d/Cn
            if z>0: P[N+1]+=pull*d2/z/Cn
        if t>pre: pk=max(pk,P[0])
        out[i//ev]+=qo/ev
    return out,pk
def need(R,L,ty,K,n):
    lo,hi=0.,3000.
    for _ in range(45):
        m=(lo+hi)/2; lo,hi=(m,hi) if hb(m,R,L,ty,K,n)<Q0 else (lo,m)
    return hi
def lines(r,k,pause=0):
    t=7.; o=[]
    for i in range(k):
        l=r.uniform(6,40); o.append((t,t+l/V)); t+=l/V+(25. if i==pause and pause else r.uniform(.8,2))
    return np.array(o),t+1
ST=lines(np.random.default_rng(1),6)
def fill(seed):                     # one filling: everything that differs from cone to cone
    r=np.random.default_rng(seed); ln=lambda s:np.exp(r.normal(0,s)); f=ln(.45)
    return dict(ty=.12*f,K=.045*f*ln(.15),n=r.uniform(.3,.5),Vair=30*ln(.8),Cs=.7*ln(.45),lash=r.uniform(.03,.2),micro=r.uniform(.003,.03),
        pv=ln(.3),wob=r.uniform(0,.002),lump=r.uniform(.02,.12),dry=ln(.08)*1.04,air2=ln(.3),vary=r.uniform(.1,.35),jit=r.uniform(.003,.015),seed=seed,gmin=0.,slew=.10,strip=1)
UP=dict(valve=0,L=8.,d=2.); BOW=dict(valve=1,L=300.,d=3.)
# valves: tap = turning plug, moves almost nothing, no pull-back. pin = sliding pin that shuts a seat in 3 mm and sucks back in
# the last 0.6 mm; its rod also moves 5 times the pull-back volume at the valve. ideal = pull-back with nothing else moved.
DES={'upright':UP,'tap':dict(BOW,vt='tap'),'pin':dict(BOW,vt='pin'),'ideal':dict(BOW,vt='ideal')}
for _k in ('tap','pin','ideal'): DES[_k+'400']=dict(DES[_k],L=400.)
def go(d,p,t,S,T,seed,later=0,dt=None,N=None):
    # the 8 mm hub needs few pieces but small steps; 2, 4 and 8 pieces agree to 3 digits (4 and 8 need steps of 5e-5 s)
    dt=dt or (DT if d['valve'] else DT/2); N=N or (NP if d['valve'] else 2)
    r=np.random.default_rng(seed); R=d['d']/2; Vt=np.pi*R*R*d['L']; th=p['dry'] if later else 1.
    ty,K,n=p['ty'],p['K'],p['n']; tt=np.arange(0,T+1,.1); ph=r.uniform(0,6.28,5); w=r.uniform(.3,2.5,5)
    mult=th*(1+p['lump']*np.sin(np.outer(tt,w)+ph).sum(1)/np.sqrt(2.5))
    Ct=Vt*(3/500e3+p['micro']*P0/(P0+60)**2)+.01+(.06 if d['L']<50 else 0); Cn=.02+12*p['micro']/P0+(.0056 if d['valve'] else 0)
    E=len(S); loss=p['lash']*AP*np.clip(r.normal(1,p['vary'],E),.1,3); j=r.normal(0,p['jit'],(2,E))
    if p.get('stick'): loss=r.uniform(.05,p['stick'],E)*AP
    x=r.normal(0,1,E+1)*p.get('back',0.); back=np.diff(x)*AP      # bounded: errors do not add up from line to line
    on=S[:,0]-t[0]+j[0]; off=np.maximum(S[:,1]-t[1]+j[1],on+.1)
    sl=min(1.,4*Q0/Vt); ty*=th; K*=th; rs=p.get('rest',0.); mult=mult/th      # the pressure has followed the slow thickening
    pt=need(.25,5.,ty,K,n); pv=need(.8,8.,ty,K,n) if d['valve'] else 0.; pl=need(R,d['L'],ty*(1+.6*rs),K*(1+.6*rs),n)
    Pi=np.array([pt+pv+pl]+[pt+pv+pl*(N-i-.5)/N for i in range(N)]+[pt])
    return sim(d['valve'],N,d['L'],R,Ct,Cn,p['Cs'],p['Vair']*(p['air2'] if later else 1),ty,K,n,.8,8.,*((0.,0.,.05*p['pv'],0.) if d.get('vt','tap')=='tap' else (t[2],5*t[2]*(d['vt']=='pin'),0.,1/6)),p['slew']*(1.5 if d.get('vt')=='tap' else 1),p['gmin'],loss,back,S[:,0].copy(),S[:,1].copy(),on,off,t[2],p['wob']*Vt*.15,mult,sl,rs,dt,T,6.,Pi)
def judge(q,S,lead,skip=0):
    """per line: start error mm (+ late), end error mm (+ long), henna left after the end (mm of line), air sucked in uL; and width error"""
    t=np.arange(len(q))*.01; o=[]; W=[]
    for e,(a,b) in enumerate(S):
        if e<skip: continue
        nx=S[e+1,0] if e+1<len(S) else b+1.5; on=q>.5*Q0
        i=np.where((t>=a-.75)&(t<b)&on)[0]; up=[j for j in i if not on[max(j-1,0)]]; s=(t[up[0]]-a)*V if up else (-.75*V if len(i) else (b-a)*V)
        i=np.where((t>=a)&(t<nx-lead-.05)&on)[0]; en=(t[i[-1]]+.01-b)*V if len(i) else -(b-a)*V
        g=(t>=b)&(t<nx-lead-.25); z=(t>=b-.3)&(t<nx-lead-.25); o.append((s,en,np.maximum(q[g],0).sum()*.01/AREA,-np.minimum(q[z],0).sum()*.01))
        v=(t>=a-.75)&(t<a+.4); bl=np.maximum(q[v],0).sum()*.01/AREA-.4*V; o[-1]+=(bl,)   # henna too much (+) or missing (-) where the line starts, mm of line
        h=(t>=a+.4)&(t<b-.3); W+=list((np.maximum(q[h],0)/Q0-1)*.6)
    return np.array(o),np.array(W)
def score(o,W):
    r=lambda x:np.sqrt(np.mean(x**2)); return r(o[:,0])+r(o[:,1])+.5*r(o[:,2])+.5*r(o[:,4])+2*r(W)+.5*max(0,o[:,3].max()-1.)
def setup(d,p):
    best=(9e9,None)
    def tryit(c):
        nonlocal best
        q,_=go(d,p,c,*ST,p['seed']+5*10**6); s=score(*judge(q,ST[0],c[0]))
        if np.isfinite(s) and s<best[0]: best=(s,c)
    vols=[1.] if d.get('vt')=='tap' else [.1,.3,.7,1.5] if d['valve'] else [8,18,30,45,70,110]
    for c in product([0,.08,.2],[0,.06,.15] if d['valve'] else [.04,.12,.25],vols): tryit(c)
    for _ in range(2):
        c=best[1]
        for k in ((0,.04),(0,-.04),(1,.03),(1,-.03),(2,1.2),(2,1/1.2)):
            if k[0]==2 and d.get('vt')=='tap': continue
            x=list(c); x[k[0]]=x[k[0]]*k[1] if k[0]==2 else x[k[0]]+k[1]
            if x[0]>=0: tryit(tuple(x))
    return best[1]
def mid(): p=fill(0); p.update(ty=.12,K=.045,n=.4,Vair=30.,Cs=.7,lash=.1,micro=.012,pv=1.,wob=.001,lump=.05); return p
SC=dict(normal={},no_strip=dict(strip=0),bubble=dict(Vair=400.),thick=dict(ty=.28,K=.11),sticky=dict(stick=.5),slow_valve=dict(slew=.25),leaky_valve=dict(gmin=.02),setting=dict(rest=.4),smooth=dict(lump=.02),lumpy=dict(lump=.2),back005=dict(back=.005),back01=dict(back=.01),back02=dict(back=.02),back04=dict(back=.04))   # backNN: how exactly the plunger returns, mm (1 sigma)
_fix={}
def job(a):
    sc,k,i=a; d=DES[k]; p=fill(1000+i); p.update(SC[sc])
    if p['strip']: t=setup(d,p)
    else: t=_fix.setdefault(k,None) or _fix.__setitem__(k,setup(d,mid())) or _fix[k]
    S,T=lines(np.random.default_rng(9*10**6+i),12,7)        # the drawing: different lines for every filling
    q,pk=go(d,p,t,S,T,p['seed']+7*10**6,later=1); o,W=judge(q,S,t[0],1)
    return sc,k,i,dict(o=np.round(o,3).tolist(),w=round(float(np.sqrt(np.mean(W**2))),4),wb=round(float(np.mean(abs(W)>.15)),4),s=round(float(score(o,W)),4),N=round(pk*AP/1000,2),t=[round(float(x),3) for x in t])
if __name__=='__main__':
    from multiprocessing import get_context
    import time
    n=int(sys.argv[1]); scs=sys.argv[2:] or ['normal']; out=os.environ.get('OUT','/tmp/bvu.jsonl'); ks=os.environ.get('KS','upright,tap,pin,ideal').split(','); t0=time.time()
    with get_context('spawn').Pool(4) as po, open(out,'a') as f:
        for r in po.imap_unordered(job,[(s,k,i) for s in scs for i in range(n) for k in ks],chunksize=2): f.write(json.dumps(r)+'\n'); f.flush()
    print('done',time.time()-t0)
