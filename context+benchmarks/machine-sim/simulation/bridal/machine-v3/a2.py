"""Machine A2: CoreXY + rolling cradle + nozzle that leans against three hard stops. mm, fingertips +Y, palm down unless flip."""
import numpy as np, core, mach
from mach import *
P=62;STOPS=(-50.,0.,50.);COMFORT=(-45.,15.);SPREAD=.5;THUMB=14.
BASEFI=None
_set=core.setsize
def setsize(name,spread=None):
    """Same hands, fingers fanned out as if by a printed finger comb."""
    _set(name);sp=SPREAD if spread is None else spread;add=dict(index=8,middle=0,ring=-7,little=-12,thumb=-THUMB/max(sp,1e-9))
    for k,a in add.items():
        p,q,r,t=core.FI[k];t0=np.radians(-a*sp);d=np.subtract(q,p);R=np.array([[np.cos(t0),-np.sin(t0),0],[np.sin(t0),np.cos(t0),0],[0,0,1]]);q2=tuple(np.array(p)+R@d);core.FI[k]=(p,q2,r,t)
    core.HAND[1:6]=[cp(*a,*b,r,t) for a,b,r,t in core.FI.values()]
core.setsize=setsize
def A2(flip=False,tilt=True,stops=None):
    m=mach.A();S=core.S;zc=13.5;g=-1 if flip else 1;Z0=-92
    keep=[l for l in m.L if l['id'] not in('nozzle','nozcam','cradle','rollers','roller_blocks','hand','forearm','shaft','head','beam')];old={l['id']:l for l in m.L}
    order=[l['id'] for l in m.L];m.L=[];m.by={}
    sx=lambda a,b:(min(g*a,g*b),max(g*a,g*b))
    def bxg(a,y0,z0,b,y1,z1): u,v=sx(a,b);return bx(u,y0,z0,v,y1,z1)
    FI=core.FI;mid=lambda i,j,t:(np.array(FI[i][0])*(1-t)+np.array(FI[i][1])*t+np.array(FI[j][0])*(1-t)+np.array(FI[j][1])*t)/2
    comb=[]
    for i,j in(('index','middle'),('middle','ring'),('ring','little')):
        c=mid(i,j,.8);comb+=[bx(g*c[0]-1.5,c[1]-8,-.3,g*c[0]+1.5,c[1]+8,4),bx(g*c[0]-2.5,c[1]-9,-6,g*c[0]+2.5,c[1]+9,-.3)]
    for i in order:
        if i=='cradle':
            m.link('cradle','floor',OR,'print','Rolling cradle with low finger ridges and a fingertip stop',[bxg(-32,-50,-6,34,148*max(1,S[1]),-.3),bxg(30,-30*S[1],-6,62*S[0],4*S[1],-.3),bxg(30,4*S[1],-6,51*S[0],26*S[1],-.3),bx(-20,-56,-22,20,-44,-.3),bx(-20,-125,-22,20,-50,-16),bx(-12,-125,-66,12,-111,-16),bx(-20,146*max(1,S[1]),-6,20,146*max(1,S[1])+8,26)]+comb+arc(-125,-111,zc,80,8,103,257,40),('turn',(0,0,zc),(0,1,0),-60,60))
        elif i=='rollers':
            m.link('rollers','floor',DK,'bought','Bearings under the cradle ring',[rd(95.1*sn(a),-125,zc+95.1*cs(a),95.1*sn(a),-111,zc+95.1*cs(a),22) for a in(164,196)])
            r=95.1*sn(164);z=zc+95.1*cs(164);m.link('roller_blocks','floor',PR,'print','Bearing blocks',[bx(s*r-8,-138,Z0,s*r+8,-127,z+6) for s in(1,-1)]+[rd(s*r,-128,z,s*r,-108,z,7) for s in(1,-1)])
        elif i in('roller_blocks','nozcam'): continue
        elif i=='nozzle':
            m.link('lift','head',PR,'print','Height slide carrying the leaning nozzle',[bx(-12,-52,P-10,12,-20,P+72),rd(0,-52,P,0,-60,P,8),bx(-24,-56,P+17,24,-52,P+24)],('slide',(0,0,0),(0,0,1),-30,90))
            m.link('lean_servo','lift',DK,'bought','Servo that flips the nozzle between its three stops',[bx(12,-50,P-2,33,-20,P+38)])
            m.link('nozzle','lift',HN,'print','Nozzle holder with a slim tip and a pinch valve',[cp(0,-66,.9,0,-66,30,.8,3.3),rd(0,-66,30,0,-66,P+22,11),rd(0,-58,P,0,-72,P,18),bx(-12,-76,P-14,12,-60,P+14)],('turn',(0,-66,P),(0,1,0),-50,50))
            m.link('nozcam','nozzle',DK,'bought','Your Logitech, watching the tip',[bx(-12,-128,46,12,-106,68),bx(-3,-108,60,3,-74,68)])
            m.lens=('nozcam',(0,-112,45.9));m.touch(('lift','frame'),('lean_servo','head'),('nozzle','lift'),('lean_servo','nozzle'))
        else:
            l=old[i];s=l['shapes']
            if i=='beam': s=[(k,list(a)) for k,a in s];s=[bx(-172,-10,203,172,10,223)]+[bx(min(k*168,k*206),-49,199,max(k*168,k*206),49,203) for k in(1,-1)]+[rd(k*204-4,y,185,k*204+4,y,185,18) for k in(1,-1) for y in(-40,40)]+[bx(k*206-(2 if k>0 else 0),-49,180,k*206+(2 if k<0 else 0),49,203) for k in(1,-1)]
            if i=='x_belt': s=s[:-2]+[bx(min(k*168,k*184),4,221,max(k*168,k*184),20,224) for k in(1,-1)]
            if i=='head': s=[(k,list(a)) for k,a in s];s=[bx(-44,-18,96,44,-12,262)]+[rd(x,-12,232,x,8,232,18) for x in(-34,34)]+[rd(x,-12,194,x,8,194,18) for x in(-34,34)]+[s[4],rd(0,-39,92,0,-39,224,8)]+s[6:]
            if i=='shaft': s=[rd(0,146*max(1,S[1])+1,zc,0,200,zc,8)]+s[1:]
            if i=='hand': s=core.HAND
            if i=='forearm': s=core.ARM
            if i=='frame': s=[bx(k*190-10,y,Z0,k*190+10,y+20,175) for k in(1,-1) for y in(-143,266)]+[bx(k*190-10,-143,175,k*190+10,286,195) for k in(1,-1)]
            if i=='xy_motors': s=[bx(k*190-21,244,195,k*190+21,286,233) for k in(1,-1)]+[rd(k*190,265,233,k*190,265,246,13) for k in(1,-1)]
            if i=='belts': s=[bx(k*190-8,-128,238,k*190-6,265,244) for k in(1,-1)]+[bx(k*190+6,-128,238,k*190+8,265,244) for k in(1,-1)]+[rd(k*190,-128,195,k*190,-128,246,14) for k in(1,-1)]
            j=l['joint']
            if i=='head': j=('slide',(0,0,0),(1,0,0),-125,125)
            if i=='beam': j=('slide',(0,0,0),(0,1,0),-70,190)
            m.link(i,l['parent'],l['color'],l['made'],l['label'],s,j)
    m.key='A2';m.flip=flip;m.tip=('nozzle',(0,-66,0),(0,0,1));m.stops=stops or (STOPS if tilt else (0.,));m.roll=(-COMFORT[1],-COMFORT[0]) if flip else COMFORT
    m.extra={('cradle',i,'rollers',j) for i in range(120) for j in(0,1)}|{('head',6,'lift',0)}
    m.touch(('rollers','roller_blocks'),('rollers','cradle'),('cradle','roller_blocks')) if False else m.touch(('rollers','roller_blocks'),('rollers','cradle'))
    def solve(p,r,t):
        w=ap(turn((0,0,zc),(0,1,0),r),p);d=np.array([sn(t),0,cs(t)]);c=w+d*P
        return dict(cradle=float(r),beam=float(w[1]+66),head=float(c[0]),lift=float(c[2]-P),nozzle=float(t)),turn((0,0,0),(0,1,0),r)[:3,:3].T@d
    m.solve=solve
    def cands(p,n,step=4):
        o=[]
        want=-np.degrees(np.arctan2(n[0],n[2]))
        for t in m.stops:
            for r in np.unique(np.r_[np.arange(m.roll[0],m.roll[1]+1,step),np.clip(want+t,*m.roll)]):
                q,d=solve(p,r,t);o.append(((r*.2,t*2.),q,d))
        return o
    m.cands=cands
    def ik(p,n):
        c=cands(p,n);j=int(np.argmax([d@n-.0002*abs(q['cradle'])-.0004*abs(q['nozzle']) for _,q,d in c]));return c[j][1],c[j][2]
    m.ik=ik;m.park=lambda:dict(cradle=0.,beam=185.,head=100.,lift=70.,nozzle=0.);return m
