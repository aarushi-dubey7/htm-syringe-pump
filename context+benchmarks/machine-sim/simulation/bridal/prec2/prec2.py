"""A2 precision, mm / N / s. Run python prec2.py then python -m unittest -v test_prec2.
Uses the supplied core and old precision helpers and ../params.json. The new
kinematics are explicit here. No import or execution of the A2 design file.
"""
import os
from pathlib import Path
HERE=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(HERE/'.mpl'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import core
import adeep as A
import afix as F

V=A.val
RAD=np.pi/180
SIZES=A.SIZES
NAMES=('flower','edge','index','thumb','index_side')
SEED=31871
BUILDS=200
RUNS=64
STOP=[.02,.04,.08]
PINCH=[.05,.1,.25]
NOISE=[.05,.1,.2]
# columns: new geometry, pinch, restrained hand, live tracking, spring, slow
STEPS=('A_preloaded','A2_frame','pinch','hold','track','spring','full')
CASES={k:tuple(j<i for j in range(6)) for i,k in enumerate(STEPS)}
for i,k in enumerate(('frame','pinch','hold','track','spring','slow')):
    CASES['without_'+k]=tuple(j!=i for j in range(6))
CASES['without_preload']=(True,)*6
MOTION={'normal':V('hand_motion_mm')['normal_rms'],'bad':V('hand_motion_mm')['bad_rms']}
norm=A.norm
unit=A.unit

def surface(size,front,new):
    core.setsize(size)
    if new:
        for k,deg in dict(index=-4,middle=0,ring=3.5,little=6,thumb=14).items():
            a,b,r,t=core.FI[k]
            core.FI[k]=(a,core.ap(core.turn(a,(0,0,1),deg),b),r,t)
    # As in reach2, flip beneath the highest hand vertex (including the wrist).
    h=max(v[:,2].max() for v in map(core.verts,core.HAND))
    strokes=[s for _,s in core.strokes()]
    if front:
        strokes[:2]=[[core.skin(*p[:2],-1) for p,n in s] for s in strokes[:2]]
    def finger(k,t,angle=0):
        return core.fing(k,t,180-angle if front else angle)
    strokes[2]=[finger('index',t) for t in np.linspace(.12,.92,9)]
    strokes[3]=[finger('thumb',t,a) for t,a in zip(np.linspace(.25,.9,8),np.linspace(-25,35,8))]
    strokes.append([finger('index',t,72) for t in np.linspace(.2,.9,9)])
    for pts in strokes:
        rows=[]
        for j,(p,n) in enumerate(pts):
            if j and norm(p-pts[j-1][0])<16:
                q,o=pts[j-1]
                rows.append(((p+q)/2,unit(n+o),1.1))
            rows.append((p,n,V('standoff_mm')))
        p,n,gap=map(np.array,zip(*rows))
        if front:
            p=p*[-1,1,-1]+[0,0,h]
            n=n*[-1,1,-1]
        yield p,n,gap

def rotate(x,z,r):
    return x*np.cos(r)+z*np.sin(r),z*np.cos(r)-x*np.sin(r)

def solve(p,n,gap,front,new):
    """One stop per continuous line. Seek square first, then least roll."""
    bounds=((-15,50) if front else (-50,15)) if new else (-48,48)
    choices=[]
    for t in ([0,-50,50] if new else [0]):
        r=np.clip(t-np.degrees(np.arctan2(n[:,0],n[:,2])),*bounds)*RAD
        lean=np.full(len(r),t*RAD)
        d=np.column_stack((np.sin(lean-r),0*r,np.cos(lean-r)))
        cos=(d*n).sum(1)
        tip=p+gap[:,None]*d
        x,z=rotate(tip[:,0],tip[:,2]-13.5,r)
        q=np.column_stack((x+62*np.sin(lean),tip[:,1]+66,
                           z+13.5+62*(np.cos(lean)-1),r,lean))
        lo,hi=([-128,-70,-30],[128,190,90]) if new else ([-90,-70,0],[90,185,125])
        ok=(cos>=np.cos(30*RAD)-1e-12)&(q[:,:3]>=lo).all(1)&(q[:,:3]<=hi).all(1)
        score=(-int(ok.sum()),round(float((1-cos).sum()),8),np.mean(abs(r)))
        choices.append((score,ok,q,d))
    _,ok,q,d=min(choices,key=lambda c:c[0])
    return ok,q,d

class Path:
    def __init__(self,size,front,new):
        self.new=new
        lines=[]
        self.info={}
        for name,(p,n,gap) in zip(NAMES,surface(size,front,new)):
            ok,q,d=solve(p,n,gap,front,new)
            idx=np.flatnonzero(ok)
            for ix in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
                if len(ix)<2: continue
                lines.append((p[ix],n[ix],gap[ix],q[ix],d[ix]))
            self.info[name]=dict(requested=len(p),used=int(ok.sum()),lean_deg=round(q[0,4]/RAD),
                roll_deg=np.round([q[idx,3].min()/RAD,q[idx,3].max()/RAD],4).tolist(),
                max_off_square_deg=round(float(np.degrees(np.arccos(np.clip((n[idx]*d[idx]).sum(1).min(),-1,1)))),5))
        self.skin,self.n,self.gap,self.q,self.d=map(np.concatenate,zip(*lines))
        self.tip=self.skin+self.gap[:,None]*self.d
        self.line=np.concatenate([np.full(len(p),i) for i,(p,*_) in enumerate(lines)])
        self.start=np.r_[True,np.diff(self.line)!=0]
        self.end=np.r_[self.start[1:],True]
        self.ends=self.start|self.end
        self.x,self.y,self.lift,self.r,self.t=self.q.T
        self.dx=-62*np.sin(self.t)
        self.wx=self.x+self.dx
        self.wz=self.lift+62*(1-np.cos(self.t))
        self.s=np.cumsum(np.where(self.start,0,norm(self.skin-np.roll(self.skin,1,0))))
        tangent=np.empty_like(self.n)
        self.vel=np.empty_like(self.q[:,:4])
        self.acc=np.empty_like(self.vel)
        for i in range(len(lines)):
            ix=self.line==i
            tangent[ix]=np.gradient(self.skin[ix],axis=0)
            v=np.diff(self.q[ix,:4],axis=0)/np.diff(self.s[ix])[:,None]
            self.vel[ix]=np.vstack((v[0],v))
            self.acc[ix]=np.gradient(self.vel[ix],self.s[ix],axis=0)
        self.side=unit(np.cross(self.n,tangent))
        self.along=np.cross(self.side,self.n)
        self.map=landing_basis(self.n,self.d,self.side,self.along)
        self.soft,self.stiff=bend(self.skin[:,1],new,float(core.S[1]))

    def project(self,v):
        return tuple(sum(x*b[:,j] for j,x in enumerate(v)) for b in self.map)

def landing_basis(n,d,*axes):
    # Hit on local plane moves by u - d (n.u)/(n.d) for a tip shift u.
    return tuple(b-n*((d*b).sum(1)/(n*d).sum(1))[:,None] for b in axes)

def bend(y,new,sy):
    if not new: return A.bend(y)
    # A2 insert has a 66 mm main strip, stepped thumb wing and 40 mm wrist.
    # Equivalent solid width in bending. Ignore stiffening by the ribs.
    u=np.arange(-117.75,152,.5)[:,None]
    def M(v): return (152-v)/270*(u+118)-np.maximum(u-v,0)
    w=np.where(u<-50,40.,np.where((u>=-30*sy)&(u<=4*sy),32+62*core.S[0],
                  np.where((u>4*sy)&(u<=26*sy),32+51*core.S[0],66.)))
    h=np.where(u<-50,6.,5.7)
    a=6*M(0)*M(y)
    return (a/(w*h**3)).sum(0),(a/(h*w**3)).sum(0)

def add(*args): return tuple(map(sum,zip(*args)))
def scale(a,c): return tuple(c*x for x in a)
def world(path,x=0,y=0,z=0):
    X,Z=rotate(x,z,-path.r)
    return X,y,Z

def roll(p,a):
    return -(p[:,2]-13.5)*a,0*a,p[:,0]*a

def stop_delta(t,angle,arm=62):
    return -arm*np.cos(t)*angle,0*angle,arm*np.sin(t)*angle

def move(new,x,dx,z,common,pitch,roll_,lift,tilt,axial,hp,yaw):
    """omega cross lever, wheel modes measured as displacement differences."""
    rail,width=(80,68) if new else (28,28)
    pitch,roll_,tilt,hp,yaw=pitch/rail,roll_/408,tilt/width,hp/38,yaw/width
    return (-(185-z)*roll_-(232-z)*tilt+66*yaw,
            (185-z)*pitch+axial+(232-z)*hp+dx*yaw,
            common-x*roll_-66*(pitch+hp)+lift-dx*tilt)

def moments(p,fx,fy,feed_tip=False):
    # Assumed 0.15 kg on pivot, centred 20 mm below it. The remaining
    # 0.30 kg moves with the head. Forward COM retained from afix.
    cg=-20*np.sin(p.t)/3
    h=p.wz+(84*np.cos(p.t) if p.new else 64)
    if feed_tip: h=p.wz
    tx=p.dx if feed_tip else 22*np.sin(p.t)
    pull=V('tube_pull_N')[-1]
    b=pull*abs(185-h)
    a=pull*abs(232-h)
    return [(F.W*39,56*fy+b),(F.W*(p.x+cg),54*fx+b),
            (F.W*cg,7*fx+a),(F.W*39,a),(0,12.75*fx+pull*np.hypot(66,tx))]

def bearing(y,new,l,r,nx,fx,nz,fz):
    f=(y+118)/270
    a=(16 if new else 25)*RAD
    def shaft(v,w): return v+14*(v-w)/12
    return (-(1-f)*(l-r)/(2*np.sin(a))-f*shaft(nx,fx),0*l,
            -(1-f)*(l+r)/(2*np.cos(a))-f*shaft(nz,fz))

def sign(a):
    v=np.sign(np.where(abs(a)<1e-8,0,a))
    for j in range(len(v)):
        if not v[j]: v[j]=v[j-1] if j else 1
    return v

def lag(mean,variation,speed): return speed*mean*(.2+.15*variation)

def edge(side,along,width): return np.sqrt((abs(side)+abs(width))**2+along**2)

def camera_frames(t):
    return np.floor(10*t+1e-10).astype(int)[:,None]-2-np.arange(5)

def smooth_drift(t,period,a,b):
    w=2*np.pi/period
    actual=a*np.cos(w*t)+b*np.sin(w*t)
    # Arithmetic mean of frames k-2 ... k-6, exact sinusoid response.
    phase=w*camera_frames(t)[:,2]*.1
    gain=(1+2*np.cos(.1*w)+2*np.cos(.2*w))/5
    return actual,actual-gain*(a*np.cos(phase)+b*np.sin(phase))

def filtered_noise(samples,t):
    # samples[:,0] is the pre-roll frame at -0.6 s
    k=camera_frames(t)[:,0]+6
    cs=np.cumsum(np.pad(samples,((0,0),(1,0))),axis=1)
    return (cs[:,k+1]-cs[:,k-4])/5

def build_bank(seed,high=False):
    rng=np.random.default_rng(seed)
    def tri(key):
        low,mid,hi=V(key) if isinstance(key,str) else key
        u=(rng.permutation(BUILDS)+rng.random(BUILDS))/BUILDS
        if high: return np.full(BUILDS,float(hi))
        return np.where(u<(mid-low)/(hi-low),low+np.sqrt(u*(hi-low)*(mid-low)),
                        hi-np.sqrt((1-u)*(hi-low)*(hi-mid)))
    return dict(ea=[tri('belt_EA_N') for _ in range(3)],fr=[tri('slide_friction_N') for _ in range(2)],
                tooth=[tri('belt_tooth_slack_mm') for _ in range(2)],nut=[tri('leadscrew_slack_mm')],
                slack=[tri('belt_joint_slack_deg')*RAD],E=[tri('printed_plastic_E_MPa')],
                ripple=[tri('stepper_error_deg')*RAD for _ in range(4)],
                phase=[rng.uniform(0,2*np.pi,BUILDS) for _ in range(4)],
                load=[tri('stepper_load_deg_at_quarter_holding')*RAD/100 for _ in range(4)],
                clear=[tri([.015,.03,.06]) for _ in range(7)],
                bclear=[tri([.01,.03,.06]) for _ in range(4)],
                stop=[tri(STOP)],paste=[tri('paste_lag_'+k+'_s') for k in ('start','stop')],
                pinch=[tri(PINCH) for _ in range(2)])

class Batch:
    def __init__(self,p,bank,first,count,runs,seed,high=False,zero=False):
        self.p=p
        self.count=count
        self.runs=runs
        self.high=high
        self.seed=seed
        self.first=first
        self.zero=zero
        self.shape=(count*runs,1)
        for k,a in bank.items():
            b=np.repeat(np.array(a)[:,first:first+count],runs,axis=1)[:,:,None]
            if zero and k not in ('ea','E','phase'): b.fill(0)
            setattr(self,k,b)
        rng=self.rng(0)
        def tri(k):
            t=V(k) if isinstance(k,str) else k
            return (np.full(self.shape,t[-1]) if high else rng.triangular(*t,size=self.shape))*(not zero)
        def uniform(l,h):
            return (np.full(self.shape,h) if high else rng.uniform(l,h,self.shape))
        self.weight=9.81*uniform(.4,1)*(not zero)
        self.arm=uniform(-6,6)
        self.pull=tri('tube_pull_N')
        self.phase_t=rng.uniform(0,2*np.pi,self.shape)
        self.slip=tri('hand_slip_when_rolled_mm')
        self.period=uniform(5,30)
        self.noise=tri(NOISE)
        theta=rng.uniform(0,2*np.pi,self.shape)+p.tip[:,1]/60+p.tip[:,0]/50
        amp=tri('closeup_xy_residual_mm')
        self.xy=p.project((amp*np.cos(theta),amp*np.sin(theta),0))
        self.h=tri('closeup_height_residual_mm')*rng.choice([-1,1],self.shape)
        self.height=p.project((0,0,self.h))
        lines=(count*runs,int(p.line.max())+1)
        self.seat=rng.uniform(-.5,.5,(15,*lines))[:,:,p.line]
        self.stopangle=self.stop[0]/35*rng.normal(size=lines)[:,p.line] if p.new else 0*p.r
        self.lag_noise=rng.normal(size=(2,*self.shape))
        a,b=rng.normal(size=(2,*self.shape))
        w=2*np.pi*p.s/32
        self.width=.5*V('line_width_mm')*V('line_width_variation')*(a*np.cos(w)+b*np.sin(w))*(not zero)

    def rng(self,key):
        return np.random.default_rng([self.seed,self.first,key])

    def wheels(self,feed_tip=False):
        p=self.p
        c=self.clear
        modes=F.modes(c[[0,1,2,3,4,5,4,5,6]]*self.seat[:9])
        beam=c[:4].mean(0)
        top=c[4:6].mean(0)
        pairs=moments(p,*self.fr,feed_tip)
        masks=[F.held(g,q) for g,q in pairs]
        locks=[True,*masks[:2],True,masks[2],False,*masks[3:]]
        stops=[-beam/2,beam,np.sign(pairs[1][0])*beam,-top/2,np.sign(pairs[2][0])*top,0,(c[6]+top)/2,top]
        scatter,bias=zip(*(F.contact(*t) for t in zip(modes,stops,locks)))
        def at(gap):
            dx=p.dx-gap*np.sin(p.t)
            args=(p.new,p.x+dx,dx,p.wz-gap*np.cos(p.t))
            free=move(*args,*scatter)
            face=move(*args,*bias)
            return world(p,*(s+b-b[:,:1] for s,b in zip(free,face)))
        return at(0),p.project(at(p.gap)),masks

    def bearings(self):
        p=self.p
        c=self.bclear[[0,1,2,3,2,3]]
        scat,bias=F.contact(c*self.seat[9:],-c/2,np.array([1,1,0,0,1,1],bool)[:,None,None])
        args=p.skin[:,1],p.new
        return world(p,*(s+b-b[:,:1] for s,b in zip(bearing(*args,*scat),bearing(*args,*bias))))

    def drives(self,speed):
        p=self.p
        x,y,z,r=p.x,p.y,p.lift,p.r
        vx,vy,vz,vr=p.vel.T
        limit=V('accel_mm_s2')
        ax,ay,az,ar=np.clip(p.acc.T*speed**2,-limit,limit)
        motor=265 if p.new else 237
        L=176+motor
        ku,kv=[A.stiffness(e,L-u,L+2*(motor+128)+u) for e,u in zip(self.ea,(x+y,y-x))]
        rad=6.5
        pitch=8/(2*np.pi)
        ratio=rad/20
        du,dv,dz,dr=self.load
        def planar(u,v): return world(p,*A.coupled(u,v))
        mass=V('head_mass_kg')['A']*(not self.zero)
        fu,fv=A.coupled(-sign(vx)*self.fr[0]-ax*mass/1000,
                        -sign(vy)*self.fr[1]-ay*(mass+.6*(not self.zero))/1000)
        drive=add(planar(fu*(1/ku+rad**2*du),fv*(1/kv+rad**2*dv)),
                  world(p,0,0,-.15*(9.81+az/1000)*pitch**2*dz))
        ang=self.phase_t+2*np.pi*(p.s/speed+2*p.line)/17
        u,v=A.coupled(self.pull*np.cos(ang),self.pull*np.sin(ang))
        tube=planar(u*(1/ku+rad**2*du),v*(1/kv+rad**2*dv))
        slack=add(planar(-sign(vx+vy)*self.tooth[0]/2,-sign(vx-vy)*self.tooth[1]/2),
                  world(p,0,0,A.screw_slack(self.nut[0],sign(vz))),
                  roll(p.skin,-sign(vr)*self.slack[0]/2))
        def ripple(i,q): return self.ripple[i]*np.sin(200*q+self.phase[i])
        steps=add(planar(rad*ripple(0,(x+y)/rad),rad*ripple(1,(x-y)/rad)),
                  world(p,0,0,pitch*ripple(2,z/pitch)),roll(p.skin,ratio*ripple(3,r/ratio)))
        # Static gantry sag and frame bias removed by initial close-up.
        # Cradle compliance retains the change from the flat pose.
        c,s=np.cos(r),np.sin(r)
        weight=self.weight
        dtau=weight*(self.arm*(c-1)+8*s)-weight/9.81*.035**2*ar*1000
        length=np.clip(152-p.skin[:,1],0,152)
        kr=A.stiffness(self.ea[2],np.hypot(68.5,13),np.hypot(68.5,13))
        shaft=35/(79000*np.pi*8**4/32)
        w=66 if p.new else 94
        J=w*5.7**3/3*(1-.63*5.7/w)
        E=self.E[0]
        twist=dtau*(1/(kr*20**2)+shaft+dr*ratio**2+length*2.7/(E*J))
        sag=(-weight*s*p.stiff/E,0,weight*(c-1)*p.soft/E)
        drop=weight*118/270*14**2*26/(3*210000*np.pi*8**4/64)
        cradle=add(roll(p.skin,twist),sag,world(p,0,0,drop*(p.skin[:,1]+118)/270))
        return tube,dict(drive=p.project(drive),tube=p.project(tube),steps=p.project(steps),
                         cradle=p.project(cradle),slack=p.project(slack))

    def motion(self,speed,fast=False):
        p=self.p
        t=p.s/speed+2*p.line
        rng=self.rng(1)
        period=5+0*self.period if fast else self.period
        axes=[smooth_drift(t,period,*rng.normal(size=(2,*self.shape))) for _ in range(3)]
        raw,live=[scale(p.project(v),(not self.zero)/np.sqrt(3)) for v in zip(*axes)]
        a,b=rng.normal(size=(2,3,*self.shape))
        w=2*np.pi*t/.11
        trem=scale(p.project(a*np.cos(w)+b*np.sin(w)),.05*(not self.zero)/np.sqrt(3))
        # Independent per-axis RMS observations with shared frames in overlapping windows.
        noise=p.project([self.noise*filtered_noise(self.rng(k+2).normal(
            size=(self.shape[0],int(10*t[-1])+10)),t) for k in range(3)])
        slip=p.project((self.slip*np.sin(p.r)/np.sin(48*RAD),0,0))
        return raw,live,trem,noise,slip

    def flow(self,speed,pinch):
        return sum(lag(a,b,speed)*mask for a,b,mask in
                   zip(self.pinch if pinch else self.paste,self.lag_noise,(self.p.start,self.p.end)))

class Pool:
    """Accumulate to 0.0001 mm without retaining full experiments."""
    def __init__(self):
        self.hist={}
        self.passes={}
        self.held={}
    def record(self,key,x):
        h=np.bincount(np.rint(x.ravel()*10000).astype(int))
        h0=self.hist.get(key)
        if h0 is not None:
            if len(h)<len(h0): h,h0=h0,h
            h[:len(h0)]+=h0
        self.hist[key]=h
    def repeat(self,key,parts,count):
        dist=np.sqrt(sum(F.paired(v)**2 for v in add(*parts)))
        self.record(('repeat',key,'p95_mm'),dist)
        self.passes.setdefault(key,[]).extend(F.pbuild(dist,count).tolist())
    def draw(self,key,e,width,ends):
        side,along=e
        edges=edge(side,along,width)
        self.record((*key,'side'),abs(side))
        self.record((*key,'edge_p95_mm'),edges)
        self.record((*key,'ends_p95_mm'),edges[:,ends])
        self.record((*key,'end_along_p95_mm'),abs(along[:,ends]))
    def summary(self):
        out={}
        for key,h in self.hist.items():
            row=out
            for k in key[:-1]: row=row.setdefault(k,{})
            c=h.cumsum()
            def percentile(q):
                i=q*(c[-1]-1)
                a,b=np.searchsorted(c,[int(i)+1,int(i)+2])
                return round(float(a+(b-a)*(i-int(i)))/10000,6)
            if key[-1]=='side':
                row.update(side_median_mm=percentile(.5),side_p95_mm=percentile(.95))
            else: row[key[-1]]=percentile(.95)
        for k,v in self.passes.items():
            passed=int(np.sum(np.array(v)<=.5))
            out['repeat'][k].update(passing=passed,pass_pct=100*passed/len(v),
                                    per_build_mm=v)
        out['held_pct']={k:np.round(np.mean(v,axis=0)*100,5).tolist() for k,v in self.held.items()}
        return out

def evaluate(m,pool,detail):
    p=m.p
    wt,wheel,masks=m.wheels()
    br=m.bearings()
    stop=world(p,*stop_delta(p.t,m.stopangle))
    seat=p.project(world(p,*stop_delta(p.t,m.stopangle,62+p.gap)))
    family='A2' if p.new else 'A'
    pool.held.setdefault(family,[]).append([np.mean(v) for v in masks])
    for speed in (10,6):
        tube,components=m.drives(speed)
        components.update(wheels=wheel,bearings=p.project(br),stop=seat,xy=m.xy,height=m.height)
        raw,live,trem,noise,slip=m.motion(speed)
        for name,(new,pinch,hold,track,spring,slow) in CASES.items():
            if new!=p.new or slow!=(speed==6) or name=='without_slow': continue
            if name in ('A_preloaded','A2_frame','without_frame','full','without_preload'):
                factor=1/.3 if name=='without_preload' else 1
                pool.repeat(name,[scale(wt,factor),br,tube,stop],m.count)
            parts=components.copy()
            if spring: del parts['slack']
            if name=='without_preload': parts['wheels']=scale(wheel,1/.3)
            f=.6 if hold else 1
            parts.update(tremor=trem,slip=scale(slip,f),flow=(0,m.flow(speed,pinch)))
            if track: parts['tracking_noise']=noise
            base=add(*parts.values())
            for mode,rms in MOTION.items():
                drift=scale(live if track else raw,f*rms)
                e=add(base,drift)
                pool.draw(('cases',name,mode),e,m.width,p.ends)
                if name=='full' and detail:
                    for i,k in enumerate(NAMES):
                        ix=p.line==i
                        pool.draw(('strokes',k,mode),tuple(a[:,ix] for a in e),m.width[:,ix],p.ends[ix])
                    for k,v in dict(parts,drift=drift).items():
                        pool.record(('omit',mode,k),edge(*add(e,scale(v,-1)),m.width))
                    pool.record(('omit',mode,'width'),edge(*e,0))
                    pool.record(('sensitivity',mode,'height_world_z'),
                        edge(*add(e,scale(m.height,-1),p.project(world(p,0,0,m.h))),m.width))
                    pool.record(('sensitivity',mode,'feed_at_tip'),
                        edge(*add(e,scale(wheel,-1),m.wheels(True)[1]),m.width))
                    if m.high:
                        pool.record(('sensitivity',mode,'five_second_drift'),
                          edge(*add(base,scale(m.motion(speed,True)[1],f*rms)),m.width))
                    pool.record(('sensitivity',mode,'lag_alone'),abs(parts['flow'][1][:,p.ends]))

def study(job):
    size,front,runs,seed,high,detail=job
    pool=Pool()
    bank=build_bank(seed,high)
    paths={}
    for new in [False,True]:
        p=Path(size,front,new)
        paths['A2' if new else 'A']=p.info
        for i in range(0,BUILDS,10):
            evaluate(Batch(p,bank,i,10,runs,seed,high),pool,detail)
    out=pool.summary()
    out['cases']['without_slow']=out['cases']['spring']
    if high:
        # All repeat-relevant manufacturing parameters are now identical.
        # Keep actual 32-pair counts AND the more precise common-law estimate.
        for row in out['repeat'].values():
            row['shared_distribution_pass_pct']=100 if row['p95_mm']<=.5 else 0
    out['geometry']=paths
    return out

def legacy():
    """Independent control using the unchanged afix equations and four strokes."""
    pool=Pool()
    for i in range(0,BUILDS,10):
        m=F.Trial('medium',10,RUNS,SEED+1009*i)
        d=m.components()
        fixed,slack,vision,motion=F.groups(m,d)
        wheel=.3*m.wheels_at(213,38)[0]
        br=m.bearings()
        err=fixed+slack+wheel+br+vision+motion+m.flow(.2)
        pool.record(('edge_p95_mm',),A.edge(err,m.width))
        pool.record(('repeat_p95_mm',),norm(F.paired(wheel+br+d['Tube'])))
        pool.record(('end_p95_mm',),A.edge(err,m.width)[:,m.start|m.end])
    res=pool.summary()
    del res['held_pct']
    return res

def rep_key(case):
    return case if case in ('A_preloaded','without_frame','without_preload') else (
        'full' if CASES[case][-1] else 'A2_frame')

def flat(block):
    for scene,data in block.items():
        for case,modes in data['cases'].items():
            for mode,v in modes.items():
                for metric,x in v.items():
                    yield '/'.join((scene,case,mode,metric)),x
        for case,record in data['repeat'].items():
            for k in ('p95_mm','pass_pct'):
                yield '/'.join((scene,case,k)),record[k]
        for line,modes in data.get('strokes',{}).items():
            for mode,v in modes.items():
                for k,x in v.items():
                    yield '/'.join((scene,'stroke',line,mode,k)),x
        for key in ('sensitivity','omit'):
            for mode,v in data.get(key,{}).items():
                for k,x in v.items():
                    yield '/'.join((scene,key,mode,k)),x

def compare(base,rerun):
    left,right=dict(flat(base)),dict(flat(rerun))
    assert left.keys()==right.keys()
    rows={}
    for k,x in left.items():
        y=right[k]
        rows[k]=[x,y,round(100*abs(x-y)/x,5) if x else (0 if y==0 else None)]
    failures=[k for k,(x,y,_) in rows.items() if abs(x-y)>.05*x+1e-12]
    return dict(comparisons=len(rows),failed=failures,values_base_rerun_change_pct=rows)

def compute():
    results=dict(
        calculated='Simulations only. Distances in mm. Case values pool points, drawings and builds.',
        sourced={'inputs':'../params.json with original labels, ../seating.md, ../v2.md and brief.md',
          'geometry':'core.py, mach.A, a2.py (constants transcribed), reach2 flip convention',
          'legacy_reference_mm':dict(edge_p95=0.843,repeat_p95=0.342,end_p95=2.718)},
        assumed=dict(stop_rms_mm=STOP,stop_radius_mm=35,delay_s=PINCH,lag_left=.2,lag_run_sd=.15,
          residual_motion_fraction=.6,tracking_rms_per_axis_mm=NOISE,tracking_hz=10,delay_frames=2,
          trailing_samples=5,tremor_3d_rms_mm=.05,transfer_s=2,side_angle_deg=72,
          hand_load_kg=[.4,1],load_offset_mm=[-6,6],head_com_forward_mm=39,
          lean_mass_kg=.15,lean_com_below_pivot_mm=20,lead_mm=8,
          high='All active triangular upper bounds, even stiffness. 1 kg, +6 mm, 30 s. Random signs, phases, seating and run noise retained. Also test 5 s drift.',
          tracking='Pre-buffered 3D hand drift in hand frame. No effect on slip, tremor, registration, tip faults or width.',
          projection='Local plane intersection along perturbed nozzle axis. Close-up height along hand Z. Alternate gantry Z in sensitivity.',
          omit='Full-set edge P95 with just the named term zeroed. Drive includes belt stretch and motor load. Flow excludes width.'),
        builds=BUILDS,drawings_per_build=RUNS,seed=SEED,alternate_seed=91427,
        validation=dict(double_drawings=RUNS*2,tolerance_relative=.05,
          method='Stratified persistent parameters across 200 builds. Run variables redrawn per drawing. Same builds for double. New build and run streams for reseed. All rerun differences including failures below.',
          initial_failure='First test_coverage found 165 vs 164 after rounding per-build P95 to seven decimals. Now storing original precision. Counts always use unrounded values.',
          high_pass='At upper bounds the relevant build parameters coincide. Raw 32-pair pass counts fluctuate. shared_distribution_pass_pct applies the pooled P95 to that one common build law.'),
        seating=dict(always_held=['vertical translation','front roller normals','rear shaft Z'],
            always_free=['head axial','rear shaft X'],scatter_fraction_held=.1,
            rule='Gravity > 1.5 times maximum opposing moment. Loose uniform seat per line. Held offset subtracted at first pose only.'),
        geometry_mm=dict(beam_rail_pitch_span=80,beam_roll_span=408,rail_z=185,
            head_upper_z=232,head_x_span=68,head_z_span=38,tip_forward=66,
            lean_radius=62,feed_above_tip_on_nozzle=84,roller_angle_deg=16,rear_motor_y=265),
        steps=STEPS,case_flags_frame_pinch_hold_track_spring_slow=CASES,
        repeat_lookup={k:rep_key(k) for k in CASES},
        held_order=['beam pitch','beam roll','head roll','head pitch','head yaw'],
        metrics={'side':'absolute transverse centreline displacement, all points',
          'edge':'sqrt((abs(side)+abs(half width change))**2+along**2), all points',
          'ends':'same edge measure on starts and stops only','end_along':'absolute longitudinal error on starts and stops',
          'repeat':'paired fixed-path fixed-load 3D tip distance. Each build passes if its P95 <= 0.5 mm.'},
        parameters={k:v for k,v in A.PARAM.items() if k not in ('_format',) and not k.startswith(('smart','hobby','so101'))},
        stability={})
    with ProcessPoolExecutor(max_workers=4) as ex:
        control=ex.submit(legacy)
        for label,runs,seed in [('primary',RUNS,SEED),('double',RUNS*2,SEED),('reseed',RUNS,91427)]:
            for high in (False,True):
                key='high' if high else 'nominal'
                jobs=[(s,f,runs,seed,high,True) for s in SIZES for f in (False,True)]
                block={s+('_front' if f else '_back'):row for (s,f,*_),row in zip(jobs,ex.map(study,jobs))}
                if label=='primary':
                    results[key]=block
                else:
                    test=compare(results[key],block)
                    results['stability'][key+'_'+label]=test
                    print(key,label,len(test['failed']),'unstable of',test['comparisons'],flush=True)
            print(label,'complete',flush=True)
        results['legacy_rerun_mm']=control.result()
    for label in ('nominal','high'):
        for scene in results[label].values():
            for case in CASES:
                repeat=scene['repeat'][rep_key(case)]
                scene.setdefault('machine_by_case',{})[case]={k:v for k,v in repeat.items() if k!='per_build_mm'}
    return results

def chart(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FormatStrFormatter
    ink='#162f3e'
    gray='#506574'
    teal='#00796e'
    orange='#bc4a20'
    grid='#dce5e8'
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':gray,
                         'xtick.color':gray,'ytick.color':ink,'font.size':11})
    fig=plt.figure(figsize=(14.5,10.2),facecolor='white')
    fig.text(.045,.946,'Where A2 lands the line',size=24,weight='bold')
    fig.text(.046,.906,'Calculated 95th percentile error in mm   /   Medium hand   /   200 builds × 64 drawings',size=12,color=gray)
    fig.legend([Line2D([],[],color=c,marker=mk,ls='',markersize=8) for c,mk in [(teal,'o'),(orange,'D')]],
               ['Normal motion','Bad motion'],frameon=False,ncol=2,loc='upper right',
               bbox_to_anchor=(.97,.96),handletextpad=.3,columnspacing=1.1)
    fig.text(.046,.841,'01    Edge error as each change is added',size=15,weight='bold')
    fig.text(.046,.406,'02    Edge error by stroke with all changes at 6 mm/s',size=15,weight='bold')
    for i,face in enumerate(('back','front')):
        scene=data['nominal']['medium_'+face]
        for j in (0,1):
            labels=(['Preloaded A','A2 frame','+ Pinch valve','+ Hold-down','+ Tracking','+ Spring','+ 6 mm/s']
                    if j==0 else ['Flower','Index finger','Thumb','Hand edge','Finger side'])
            cases=([scene['cases'][k] for k in STEPS] if j==0 else
                   [scene['strokes'][k] for k in ('flower','index','thumb','edge','index_side')])
            vals=np.array([[v[m]['edge_p95_mm'] for m in MOTION] for v in cases])
            pos=.161+.462*i
            ax=fig.add_axes([pos,.54 if j==0 else .143,.264,.237 if j==0 else .196])
            ax.set_xlim((.4,1.8) if j==0 else (.4,.8))
            ax.set_xticks(np.arange(.4,1.81,.2) if j==0 else np.arange(.4,.81,.1))
            ax.xaxis.set_major_formatter(FormatStrFormatter('%.1f'))
            ax.set_ylim(len(cases)-.5,-.5)
            ax.set_yticks(range(len(labels)),labels)
            ax.tick_params(length=0,pad=8,labelsize=10.5)
            ax.spines[:].set_visible(False)
            ax.set_axisbelow(True)
            ax.grid(axis='x',color=grid,linewidth=.8)
            ax.axvline(.5,color='#718a95',linestyle=(0,(3,3)),lw=1.1)
            ax.text(0,1.07,'Back' if i==0 else 'Front',transform=ax.transAxes,weight='bold',size=12)
            for row,(l,r) in enumerate(vals):
                ax.plot([l,r],[row]*2,color='#afbdc5',lw=2.2,zorder=2)
                ax.scatter([l],[row],s=48,color=teal,zorder=3,edgecolor='white',linewidth=.6)
                ax.scatter([r],[row],s=41,color=orange,marker='D',zorder=3,edgecolor='white',linewidth=.6)
                for a,b,c in [(1.036,l,teal),(1.17,r,orange)]:
                    ax.text(a,row,f'{b:.2f}',transform=ax.get_yaxis_transform(),va='center',color=c,
                            fontsize=10.5,fontweight='bold',ha='left')
    fig.text(.046,.058,'The dashed line marks 0.50 mm. Edge error includes line ends and width variation. The lower charts use a closer scale.',color=gray,size=11)
    fig.savefig(HERE/'chart.png',dpi=170)
    plt.close(fig)

if __name__=='__main__':
    data=compute()
    (HERE/'results.json').write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')
    chart(data)
