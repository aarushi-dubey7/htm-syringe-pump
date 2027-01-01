"""Checks sim3 against formulas, a second solver and published syringe data."""
from sim3 import *; from scipy.integrate import solve_ivp, quad
# 1 paste formula against direct integration of the velocity profile
e=[]
for R_,ty,K,n in((1.,.12,.045,.4),(.25,.3,.1,.55),(2.,.05,.02,.3)):
    for Q in(.05,1.1,10.):
        w=wall(Q,R_,ty,K,n); g=lambda r:max(0,(w*r/R_-ty)/K)**(1/n); q=quad(lambda r:np.pi*r*r*g(r),0,R_,limit=200,points=[R_*ty/w])[0]; e.append(abs(q/Q-1))
print('1 pipe-flow formula vs direct integration: worst gap %.2g%%'%(100*max(e)))
# 2 newtonian limit (Hagen-Poiseuille)
w=wall(1.,1.,1e-9,.001,1.); print('2 water-like limit vs textbook: gap %.2g%%'%(100*abs(w/(4*.001*1/np.pi)-1)))
# 3 second solver: implicit, adaptive, separate right-hand side
d=D['2 Syringe + turning tap']; p=nominal(); p.update(lash=0.,wob=0.,pulse=0.); tu=dict(lead=.1,lag=.1,rel=0.,pd=.05)
S,T=schedule(np.random.default_rng(1),50); S=S[:3]; T=S[-1][1]+1
a=setup(d,p,tu,2.5e-4); C0,Va,Cc,Cb,T1,Tv,Tt,Q=a[:8]; close=a[9]
f=lambda x,t: np.sign(x)*(0 if abs(x)<=t[0] else np.interp(abs(x),t,Q))
def on(t): return 1. if t<50 or any(s-.1<=t<e-.1 for s,e in S) else 0.
edges=sorted([0,20,50,.15,50.15,T]+[x+k for s,e in S for x in(s-.1,e-.1) for k in(0,.15)])
ts=[];qs=[];y=np.zeros(NT+2);o=0.
for t0,t1 in zip(edges,edges[1:]):
    w=on(t0+1e-9); r=(1/.15 if w>o else -1/.15 if w<o else 0.); u=4*Q0 if t0<20 else (Q0 if on(t0+1e-9) else 0.)
    if t0>=50 and w: 
        s,e=[x for x in S if x[0]-.1<=t0+1e-9<x[1]-.1][0]; u=Q0
    def rhs(t,P,o=o,r=r,u=u):
        oo=min(1,max(0,o+r*(t-t0))); F=[f(P[j]-P[j+1],T1) for j in range(NT)]+[oo**3*f(P[NT]-P[NT+1],Tv)]; q=f(P[-1],Tt); g=np.zeros(NT+2)
        g[0]=(u-F[0])/(C0+Va*P0/(P0+P[0])**2)
        for j in range(1,NT+1): g[j]=(F[j-1]-F[j])/Cc
        g[NT]-=r*close/Cc; g[-1]=(F[NT]-q-r*close)/Cb; return g
    s=solve_ivp(rhs,(t0,t1),y,method='LSODA',rtol=1e-6,atol=1e-7,max_step=.05,dense_output=True); tt=np.arange(np.ceil(t0*100+.5)/100-.005,t1,.01)
    if len(tt): ts+=list(tt); qs+=[f(x,Tt) for x in s.sol(tt)[-1]]
    y=s.y[:,-1]; o=round(min(1,max(0,o+r*(t1-t0))),9)
q,_=run(*a,S,T,20,30,2.5e-4,40,0.); tm=(np.arange(len(q))+.5)*.01; z=np.interp(tm,ts,qs); m=(tm>50)&(tm<T-.02)
print('3 second solver: henna volume %.3f vs %.3f uL; typical flow gap %.2f%% of set flow'%(q[m].sum()*.01,z[m].sum()*.01,100*np.median(abs(q[m]-z[m]))/Q0))
for dt in(5e-4,1.25e-4):
    q2,_=run(*a,S,T,20,30,dt,int(.01/dt),0.); k=min(len(q),len(q2)); mm=m[:k]; print('4 time step %g s: volume change %.3f%%'%(dt,100*(q2[:k][mm].sum()/q[:k][mm].sum()-1)))
# 5 published: direct-drive 10 mL syringe, 5 mm/s, pastes measured by Simeunovic & Hoelzle. They report >10 s to stop.
print('5 published pastes, no valve (their nozzle length is assumed here: 12.7 mm)')
for nm,ty,K,n,B in(('hydroxyapatite',.19069,1.37093,.39,1.37e5),('solder paste',.2992,.04203,.78,6.41e3),('toothpaste',.14443,.07617,.70,2.04e4)):
    for dia in(.33,.51):
        QQ=np.concatenate([[0],np.geomspace(1e-6,10,120)]); tb=table(np.full(3,dia/2),12.7/3,ty,K,n,QQ); Qs=5*np.pi/4*dia**2; Pp=np.interp(Qs,QQ,tb); C=1e4/B; t=0; dep=0; P=Pp; t5=None
        while t<600:
            fl=np.interp(P,tb,QQ) if P>tb[0] else 0.; P-=fl*.01/C; dep+=fl*.01; t+=.01
            if t5 is None and fl<.05*Qs: t5=t
        print('   %s %.2f mm: %.0f kPa while flowing, %.0f s until flow is under 5%%, %.1f uL oozes after stop'%(nm,dia,Pp,t5 or 600,dep))
