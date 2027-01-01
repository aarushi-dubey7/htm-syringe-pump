"""Lumped pressure/flow comparison of henna dispensers. Units: mm, s, uL (=mm^3), kPa.
Paste = Herschel-Bulkley. Each dispenser = chain of nodes (compliance) joined by HB pipes.
Nothing here is measured on the real paste: every range below is an assumption."""
import numpy as np, json, sys
from numba import njit, prange
V=6.0                      # drawing speed mm/s
AREA=0.60*0.40*np.pi/4     # paste cross-section for a 0.6 mm wide, 0.4 mm high bead, mm2
Q0=V*AREA                  # uL/s wanted
P0=101.3
NT=6                       # pipe cells
# kinds: 0 syringe(volume) 1 air(pressure) 2 cone rollers 3 auger at tip 4 peristaltic
S=dict(bore=14.5,d=2.0,sil=1,valve=1,pin=1.0)
D={ # k: 0 syringe 1 air 2 cone rollers 3 auger 4 peristaltic. pin = bore of the pinched section. Every one gets the same valve.
 'Today (300 mm soft tube, 2 mm pinch)':dict(S,k=0,L=300,pin=2.0),
 'Today + 1 mm pinch':dict(S,k=0,L=300),
 'Cartridge, 150 mm tube':dict(S,k=0,L=150),
 'Cartridge, 150 mm tube, stiff short tip':dict(S,k=0,L=150,ct=.008),
 'Cartridge, 220 mm soft tube, stiff short tip':dict(S,k=0,L=220,ct=.008),
 'Cartridge, 220 mm (160 PTFE + 60 soft), stiff short tip':dict(S,k=0,L=220,ct=.008,soft=60/220),
 'Frame, 600 mm PTFE, 3 mm, stiff short tip':dict(S,k=0,L=600,sil=0,d=3.0,ct=.008),
 'Cone rollers + valve, stiff short tip':dict(S,k=2,L=40,ct=.008),
 'Peristaltic + valve, stiff short tip':dict(S,k=4,L=60,ct=.008),
 'Auger + valve, stiff short tip':dict(S,k=3,L=80,d=3.0,ct=.008),
 'Air pressure, 80 mm tube, stiff short tip':dict(S,k=1,L=80,ct=.008),
 'Cartridge, 80 mm tube':dict(S,k=0,L=80),
 'Cartridge, 80 mm tube, 2 mm pinch':dict(S,k=0,L=80,pin=2.0),
 'Cartridge leans with tip, no valve':dict(S,k=0,L=10,sil=0,valve=0),
 'Frame syringe, 600 mm PTFE, 2 mm':dict(S,k=0,L=600,sil=0),
 'Frame syringe, 600 mm PTFE, 3 mm':dict(S,k=0,L=600,sil=0,d=3.0),
 'Air pressure, 80 mm tube':dict(S,k=1,L=80),
 'Cone rollers + valve':dict(S,k=2,L=40),
 'Auger at tip + valve':dict(S,k=3,L=80,d=3.0),
 'Peristaltic + valve':dict(S,k=4,L=60),
 'Water-pushed cartridge, 80 mm tube':dict(S,k=0,L=80,hyd=1),
}
@njit(error_model='numpy')
def hb(dp,R,L,ty,K,n):           # kPa -> uL/s ; ty,K in kPa
    s=1.0 if dp>0 else -1.0
    tw=abs(dp)*R/(2*L)
    if tw<=ty: return 0.0
    a=tw-ty
    q=np.pi*R**3*n*a**(1+1/n)/(K**(1/n)*tw**3)*(a*a/(3*n+1)+2*ty*a/(2*n+1)+ty*ty/(n+1))
    return s*q
@njit(error_model='numpy')
def run(kind,valve,Lt,Rt,Ct,Ctip,Csyr,Vair,lash,ty,K,n,Rtip,Ltip,Pair,lead,lag,disp,gain,pulse,pocket,leak,dist,sched,nev,T,dt,pre,Pini):
    """sched rows: start,end of strokes. returns Q trace at the tip, sampled every 10 ms"""
    N=NT; P=Pini.copy()  # P[0]=syringe, 1..N tube cells, N+1 = tip chamber below valve
    m=int(T/dt); every=int(round(0.01/dt)); out=np.zeros(m//every+1); pk=0.0
    Lc=Lt/N; Cc=Ct/N; slack=0.0; last=1; ph=0.0; op=1.0; Pfeed=0.0
    for i in range(m):
        t=i*dt
        # commands. 'pump' runs over stroke shifted by lead (start) and lag (stop); pre = purge time
        on=False; vopen=False; vol=0.0
        if t<pre: on=True; vopen=True
        else:
            for e in range(nev):
                if t>=sched[e,0]-lead and t<sched[e,1]-lag: vopen=True
                if t>=sched[e,0]-lead and t<sched[e,1]-lag: on=True
        r=gain*Q0
        if t<0: r=r*4            # fast purge
        u=0.0
        if on: u=r*(1.0)
        # volume per stroke must equal Q0*stroke: correct for lead/lag
        if t>=pre and on:
            for e in range(nev):
                if t>=sched[e,0]-lead and t<sched[e,1]-lag:
                    u=r*(sched[e,1]-sched[e,0])/max(0.2,(sched[e,1]-lag)-(sched[e,0]-lead))
        # valve slews in 60 ms
        tgt=1.0 if (vopen or valve==0) else 0.0
        dop=0.0
        if op<tgt: dop=min(tgt-op,dt/0.06)
        elif op>tgt: dop=-min(op-tgt,dt/0.06)
        op+=dop
        # no-valve syringe: suck back disp uL after stroke, push again before next
        if kind in (0,2) and valve==0 and t>=pre:
            for e in range(nev):
                te=sched[e,1]-lag
                if t>=te and t<te+0.25: u=-disp/0.25
                ts=sched[e,0]-lead
                if t>=ts-0.25 and t<ts: u=disp/0.25
        # lost motion on reversal
        if kind==0:
            if u<0:
                slack+=-u*dt
                if slack<=lash: u=0.0
                else: slack=lash
            elif u>0 and slack>0:
                slack-=u*dt
                u=0.0
        if kind==2 and u<0: u=u*0.3    # rollers barely pull paste back
        air=Vair*P0/(P0+max(P[0],-60.0))**2
        C0=Csyr+air
        # flows
        F=np.zeros(N+2)                # F[j] flow from node j to j+1
        for j in range(N+1):
            g=1.0
            if j==N and valve==1: g=op**3
            if kind==3 and j==N: continue
            F[j]=g*hb(P[j]-P[j+1],Rt,Lc if j>0 else Lc*0.5+0.1,ty,K,n)
            # never equalise two neighbours by more than 40% in one step (keeps the explicit step stable)
            ca=Cc if j>0 else C0; cb=Cc if j<N else Ctip
            cap=0.4*abs(P[j]-P[j+1])*ca*cb/(ca+cb)/dt
            F[j]=max(-cap,min(cap,F[j]))
        if kind==3:                     # auger: flow set by screw, plus leak driven by feed minus tip pressure
            um=u*(1+pulse*np.sin(ph)); ph+=2*np.pi*max(u,0)/pocket*dt
            F[N]=op**3*um+op**3*leak*hb(P[N]-P[N+1],0.5,20.0,ty,K,n)
        qt=hb(P[N+1],Rtip,Ltip,ty,K,n)
        cap=0.4*abs(P[N+1])*Ctip/dt; qt=max(-cap,min(cap,qt))
        if kind in (0,2): src=u*(1.0+(pulse*np.sin(2*np.pi*t/7.0) if kind==2 else 0.0))
        elif kind==4:
            ph+=max(u,0)/pocket*dt; f=ph-np.floor(ph)
            src=u*(1-pulse) if f<0.2 else u*(1+pulse*0.25)
        else: src=0.0
        if kind in(1,3): P[0]+= (Pair-P[0])*min(1,dt/0.03)
        else: P[0]+=dt*(src-F[0])/C0
        # head movement squeezes the tube a little
        w=dist*np.cos(2*np.pi*t/3.7)*2*np.pi/3.7
        for j in range(1,N+1):
            P[j]+=dt*(F[j-1]-F[j]+w/N)/Cc
        # pinching pushes paste down into the tip
        P[N+1]+=dt*(F[N]-qt)/Ctip - (disp*dop/Ctip if valve==1 else 0.0)
        if valve==1: P[N]-=disp*dop/Cc
        pk=max(pk,P[0]) if t>pre else pk
        if i%every==0: out[i//every]=max(qt,0.0) if qt>0 else qt
    return out,pk
def schedule(seed,pre):
    r=np.random.default_rng(seed); t=pre+1.0; ev=[]
    for i in range(12):
        L=r.uniform(6,40); ev.append((t,t+L/V)); t+=L/V+(25.0 if i==7 else r.uniform(.8,2))
    return np.array(ev),t
def nominal(): # middle values
    return dict(ty=.12,K=.045,n=.40,drift=1.,Vair=60.,Csyr=1.0,lash=.10,micro=.01,Es=3000.,reg=1.,tipL=5.,cone=8.,vdisp=1.0,coneerr=1.,leak=1.,wob=.001)
def sample(r):
    p=nominal(); ln=lambda m,s:m*np.exp(r.normal(0,s))
    f=ln(1,.45)                       # thin..thick batch
    p.update(ty=.12*f,K=.045*f*ln(1,.15),n=r.uniform(.3,.5),drift=ln(1,.12),Vair=ln(60,.8),Csyr=ln(1,.45),lash=r.uniform(.03,.2),
      micro=r.uniform(.003,.03),Es=r.uniform(2000,4500),reg=r.normal(1,.03),cone=ln(8,.4),vdisp=ln(1,.3),coneerr=r.normal(1,.08),leak=ln(1,.5),wob=r.uniform(0,.002))
    return p
def need(R,L,ty,K,n): # pressure for Q0, from the undrifted paste: the session's calibration
    lo,hi=0.,2000.
    for _ in range(40):
        m=(lo+hi)/2
        if hb(m,R,L,ty,K,n)<Q0: lo=m
        else: hi=m
    return hi
def args(d,p,tuned,sched,T,pre,used=.0,dt=2e-4):
    k=d['k']; R=d['d']/2; Vt=np.pi*R*R*d['L']
    dr=p['drift']; ty,K,n=p['ty']*dr,p['K']*dr,p['n']
    wall=(4/p['Es']*d.get('soft',1.)+3/500e3) if d['sil'] else 3/500e3
    Ct=Vt*(wall+p['micro']*P0/(P0+60)**2)+.01
    Ctip=d.get('ct',.02)+ .004*(1 if d['valve'] else 0)+12*p['micro']/P0
    Csyr=p['Csyr'] if k in(0,1,3) else (p['cone'] if k==2 else .05)
    Va=p['Vair'] if k!=4 else p['Vair']*.3
    area=np.pi*d['bore']**2/4
    lash=p['lash']*area
    if d.get('hyd'): Csyr+=p['Csyr']*1.0+.4; Va+=p['Vair']*.3
    disp=(p['vdisp']*(d['pin']/2)**2 if d['valve'] else tuned['dv'])
    wob=p['wob']*Vt*(1 if d['sil'] else .15)
    gain=1.0; pulse=0.; pocket=8.; tipL=p['tipL']+(3.8 if d['valve'] and d['pin']<1.5 else 0)
    g=Q0
    pt=need(.25,tipL,p['ty'],p['K'],n); pl=need(R,d['L'],p['ty'],p['K'],n)
    Pi=np.array([pt+pl*(NT+.5)/NT]+[pt+pl*(NT-j)/NT for j in range(NT)]+[pt])
    Pair=0.
    if k==1: Pair=need(R,d['L']*(NT+.5)/NT,p['ty'],p['K'],n)+need(.25,tipL,p['ty'],p['K'],n)
    if k==3: Pair=need(R,d['L'],p['ty'],p['K'],n)+need(.25,tipL,p['ty'],p['K'],n)
    if k==2: gain=p['coneerr']; pulse=.10
    if k==3: pulse=.08; pocket=3.
    if k==4: pulse=1.; pocket=18.; gain=p['coneerr']
    return (k,d['valve'],float(d['L']),R,Ct,Ctip,Csyr,Va,lash,ty,K,n,.25,tipL,Pair*p['reg'],tuned['lead'],tuned['lag'],disp,gain,pulse,pocket,
            .25*p['leak'],wob,sched,len(sched),T,dt,pre,Pi)
def metrics(q,sched,pre):
    t=np.arange(len(q))*.01; st=[];en=[];wd=[];bl=[]
    for e,(a,b) in enumerate(sched):
        if e<3: continue
        nxt=sched[e+1][0] if e+1<len(sched) else b+2
        # start: signed mm from stroke start at which flow stays above half target
        w=(t>=a-.5)&(t<b); i=np.where(w&(q>.5*Q0))[0]
        st.append((t[i[0]]-a)*V if len(i) else (b-a)*V)
        # end: where flow last drops below half target, and paste laid after the line should have ended
        i=np.where((t>=a)&(t<nxt-.5)&(q>.5*Q0))[0]
        en.append((t[i[-1]]+.01-b)*V if len(i) else -(b-a)*V)
        g=(t>=b)&(t<nxt-.5)&(q>0); bl.append(q[g].sum()*.01/AREA)
        h=(t>=a+.4)&(t<b-.3)
        if h.sum()>20: wd+=list((np.sqrt(np.maximum(q[h],0)/Q0)-1)*.6)
    return np.array(st),np.array(en),np.array(wd),np.array(bl)
def score(st,en,wd,bl): return .5*np.sqrt(np.mean(bl**2))+np.sqrt(np.mean(st**2))+np.sqrt(np.mean(en**2))+4*np.sqrt(np.mean(wd**2))
def tune(d,pre=10):
    """Every dispenser gets the same calibration chance, on mid-range paste."""
    from itertools import product
    sched,T=schedule(1,pre); p=nominal(); best=None
    Pg=0
    dvs=[1.] if d['valve'] else [0,4,16,40,80,140]
    for lead,lag,dv in product([0,.04,.08,.12,.2,.3,.45,.7],[0,.04,.08,.12,.2,.3,.4],dvs):
        tu=dict(lead=lead,lag=lag,dv=dv,Pair=Pg)
        q,_=run(*args(d,p,tu,sched,T,pre,dt=4e-4)); s=score(*metrics(q,sched,pre))
        if np.isfinite(s) and(best is None or s<best[0]): best=(s,tu)
    return best
DT=4e-4
def one(a):
    name,d,Ns=a; pre=10; sched,T=schedule(2,pre); _,tu=tune(d); out=dict(tuned=tu)
    q95=lambda x:round(float(np.percentile(np.abs(x),95)),2); md=lambda x:round(float(np.median(np.abs(x))),2)
    rr=np.random.default_rng(7); pv=[]
    for _ in range(300):
        p=sample(rr); A=args(d,p,tu,sched,T,pre); Pi=A[-1]
        pv.append((A[6]*Pi[0]+A[7]*Pi[0]/(P0+Pi[0])+A[4]*Pi[1:-1].mean())/Q0 if d['k'] not in(1,3) else 0)
    out['settle50']=round(float(np.median(pv))); out['settle95']=round(float(np.percentile(pv,95)))
    for mode in ('normal','bubble','thick'):
        r=np.random.default_rng(7); S=[];E=[];W=[];B=[];PK=[];bad=0
        for _ in range(Ns if mode=='normal' else Ns//2):
            p=sample(r)
            if mode=='bubble': p['Vair']=400.
            if mode=='thick': p['ty'],p['K']=.28,.11
            q,pk=run(*args(d,p,tu,sched,T,pre,dt=DT))
            if not np.all(np.isfinite(q)): bad+=1; continue
            a,b,c,bb=metrics(q,sched,pre); S+=list(a);E+=list(b);W+=list(c[::5]);B+=list(bb);PK.append(pk)
        out[mode]=dict(start95=q95(S),end95=q95(E),blob95=q95(B),width95=q95(W),start50=md(S),end50=md(E),pk50=md(PK),pk95=q95(PK),bad=bad)
    return name,out
if __name__=='__main__':
    from multiprocessing import get_context
    Ns=int(sys.argv[1]); pick=sys.argv[2:] 
    jobs=[(n,d,Ns) for n,d in D.items() if not pick or any(x in n for x in pick)]
    res={}
    with get_context('spawn').Pool(4) as po:
        for n,r in po.imap_unordered(one,jobs,chunksize=1):
            res[n]=r; print(n,r['tuned'],r['settle50'],r['settle95'],*[str(list(r[m].values())) for m in('normal','bubble','thick')],sep=' | ',flush=True)
    if not pick: json.dump(res,open('res.json','w'),indent=1)
