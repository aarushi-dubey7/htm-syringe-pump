"""My own simple check, separate from Astra's: sideways error of a line, and of two neighbouring lines relative to each other. mm.
Neighbouring lines 1.5 mm apart, drawn dt seconds apart. Slow errors cancel between neighbours, fast ones do not."""
import numpy as np
r=np.random.default_rng(11);N=60000
T=lambda a,b,c:r.triangular(a,b,c,N)
s=lambda:r.choice([-1,1],N)
def run(dt,track,oneside,lean,recheck_same,motion=.3,tau=12.,hold=.6):
    # belt: slack + friction wind-up, sign flips with direction. one-sided spring take-up removes most of tooth slack.
    k=T(5000,9000,15000)*(1/300+1/500);slack=T(.02,.06,.15)*(.25 if oneside else 1)+2*T(.5,1.5,3)/k
    d1,d2=s(),s();same=r.random(N)<.5;d2=np.where(same,d1,d2)
    belt1,belt2=d1*slack/2,d2*slack/2
    rip=np.radians(T(.05,.11,.23))*6.4;ph=r.uniform(0,6.28,N);st1=rip*np.sin(ph);st2=rip*np.sin(ph+6.28*1.5/.2+r.normal(0,1,N))
    # head roll play left after preload: small angle at the wheels times 213-ish mm drop over the 68/80 mm wheel span
    play=T(.005,.012,.03);p1=play*r.normal(size=N)*150/68;p2=play*r.normal(size=N)*150/68
    stop=T(.02,.04,.08)*62/35*(1 if lean else .5);l1=stop*r.normal(size=N)/2;l2=np.where(r.random(N)<.9,l1,stop*r.normal(size=N)/2)
    roll=np.radians(T(.2,.42,.5))*17*.5;c1,c2=roll*r.uniform(-1,1,N)*.5,0;c2=np.where(r.random(N)<.8,c1,roll*r.uniform(-1,1,N)*.5)
    hz=T(.1,.25,.5)*np.tan(np.radians(12));h1=hz*r.normal(size=N)*.5;h2=h1*.9+hz*r.normal(size=N)*.2
    # hand drift: OU process per sideways axis, std motion*hold
    a=np.exp(-dt/tau);sd=motion*hold/np.sqrt(2);m1=r.normal(0,sd,N);m2=a*m1+np.sqrt(1-a*a)*r.normal(0,sd,N)
    if track:
        lagsd=sd*np.sqrt(2*(1-np.exp(-.7/tau)));n=T(.05,.1,.2)*.45;m1=r.normal(0,lagsd,N)+n*r.normal(size=N);m2=r.normal(0,lagsd,N)+n*r.normal(size=N)
    tr=.05/np.sqrt(2);t1,t2=r.normal(0,tr,N),r.normal(0,tr,N)
    cam=T(.05,.15,.3)*s()*r.random(N);cam2=cam if recheck_same else T(.05,.15,.3)*s()*r.random(N)
    e1=belt1+st1+p1+l1+c1+h1+m1+t1+cam;e2=belt2+st2+p2+l2+c2+h2+m2+t2+cam2;rel=e2-e1
    return dict(line95=round(np.percentile(abs(e1),95),2),rel_sigma=round(rel.std(),3),rel95=round(np.percentile(abs(rel),95),2))
for nm,a in {'neighbours 5 s apart, no tracking':(5,0,0,1,1),'neighbours 60 s apart, no tracking':(60,0,0,1,1),'60 s apart, camera re-zeroed between':(60,0,0,1,0),'60 s, live tracking':(60,1,0,1,1),'60 s, live tracking + one-sided belts':(60,1,1,1,1),'60 s, tracking + one-sided + nozzle upright':(60,1,1,0,1)}.items(): print(nm,run(*a))
print('bad hand motion, tracking + one-sided',run(60,1,1,1,1,motion=1.));print('bad hand motion, no tracking',run(60,0,1,1,1,motion=1.))
# line pair merging: width w, clear gap g, width CV
def merge(rel,w,g,cv): 
    wv=(r.normal(0,cv*w,N)+r.normal(0,cv*w,N))/2;return round(100*np.mean(r.normal(0,rel,N)+wv>g),1)
for rel in(.1,.15,.2,.25,.3): print('rel sigma',rel,{(w,g):merge(rel,w,g,.1) for w,g in((.5,.4),(.6,.5),(.8,.6),(.8,.8),(1,1))})
