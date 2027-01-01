"""Run with the supplied Python in this directory. Distances in mm, joint angles in degrees."""
import os
for var in ("OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[var]="1"
from pathlib import Path
from functools import lru_cache
import hashlib,sys,scipy
import json, itertools, multiprocessing as mp
import numpy as np
from scipy.spatial.transform import Rotation
import core, mach, check
from core import ap, unit

ROOT=Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR",str(ROOT/".mpl"))
PARAM=json.loads((ROOT.parent/"params.json").read_text())
def val(name): return PARAM[name]["v"]
SIZES=("medium","small","large")
KEYS="ABCDEF"
SEED=78301
STEP=.45
GAP=val("standoff_mm")
def dense_strokes(palm,step=STEP):
    """Follow each supplied segment in surface coordinates. Subdivide until chords <= step."""
    for i,(name,pts) in enumerate(core.strokes(palm)):
        out=[pts[0]]
        for j,((a,n),(b,m)) in enumerate(zip(pts,pts[1:])):
            def interpolate(t):
                if i in (2,3):
                    f=(j+t)/(len(pts)-1)
                    return core.fing("index",.12+.8*f) if i==2 else core.fing("thumb",.25+.65*f,-25+60*f)
                x,y=((1-t)*a+t*b)[:2]
                return core.skin(x,y,-1 if i==4 else 1)
            def add(l,r,p,q):
                if np.linalg.norm(q[0]-p[0])<=step:
                    out.append(q)
                else:
                    u=(l+r)/2
                    mid=interpolate(u)
                    add(l,u,p,mid)
                    add(u,r,mid,q)
            # Start with nearly uniform intervals and refine steep parts.
            count=int(np.ceil(np.linalg.norm(b-a)/step))
            for h in range(count):
                add(h/count,(h+1)/count,out[-1],(b,m) if h+1==count else interpolate((h+1)/count))
        yield name,out

def path_for(m):
    strokes=dict(dense_strokes(getattr(m,"palm",False)))
    path=[]
    seen=set()
    for p,n,pen,name in check.path_(m):
        if not pen:
            path.append((p,n,pen,name))
        elif name not in seen:
            path.extend((s+GAP*v,v,1,name) for s,v in strokes[name])
            seen.add(name)
    return path,list(strokes)

def inverse_point(T,p):
    return T[:3,:3].T@(p-T[:3,3])

class Closure:
    """Local branch of the parallel mechanism. Recover actual sockets from IK's leg poses."""
    def __init__(self,m,q,M):
        self.delta=m.key=="B"
        self.ids=["arm"+str(i) for i in range(3)] if self.delta else ["horn"+str(i) for i in range(6)]
        rods=["rod"+str(i)+"0" for i in range(3)] if self.delta else ["leg"+str(i) for i in range(6)]
        self.length=m.Lr if self.delta else 184.
        self.motor_pts=[inverse_point(M[key],M[r][:3,3]) for key,r in zip(self.ids,rods)]
        self.pads=np.array([inverse_point(q["platform"],ap(M[r],[0,0,self.length])) for r in rods])
        self.T=q["platform"]
        self.max_resid=0.
    def anchors(self,M):
        return np.array([ap(M[key],x) for key,x in zip(self.ids,self.motor_pts)])
    def solve(self,M):
        base=self.anchors(M)
        T=self.T.copy()
        for _ in range(10):
            u=self.pads@T[:3,:3].T
            v=T[:3,3]+u-base
            residual=(np.sum(v*v,axis=1)-self.length**2)/2
            if np.max(abs(residual))<1.e-9:
                self.max_resid=max(self.max_resid,float(np.max(abs(residual))/self.length))
                return T
            J=v if self.delta else np.column_stack((v,np.cross(u,v)))
            x=np.linalg.solve(J,-residual)
            T[:3,3]+=x[:3]
            if not self.delta: T[:3,:3]=Rotation.from_rotvec(x[3:]).as_matrix()@T[:3,:3]
        raise ArithmeticError("Rod closure did not converge")

def pose(m,q,loop=None):
    M=m.fk(q)
    if loop is not None:
        T=loop.solve(M)
        M=m.fk({**q,"platform":T})
    link,p,d=m.tip
    H=M["hand"]
    return inverse_point(H,ap(M[link],p)),H[:3,:3].T@M[link][:3,:3]@d

def differential(m,q,joints,eps=1.e-4):
    M=m.fk(q)
    loop=Closure(m,q,M) if m.free else None
    p,d=pose(m,q,loop)
    J=[]
    for key in joints:
        plus=pose(m,{**q,key:q[key]+eps},loop)
        minus=pose(m,{**q,key:q[key]-eps},loop)
        J.append((np.array(plus)-np.array(minus))/(2*eps))
    return p,d,np.array(J).transpose(1,2,0),loop.max_resid if loop else 0.

def geometry(key,size):
    core.setsize(size)
    m=mach.ALL[key]()
    path,names=path_for(m)
    keys=[i for i,l in m.by.items() if l["joint"]]
    plan=check.plan(m,path) if hasattr(m,"cands") else [m.ik(p,n) for p,n,_,_ in path]
    park=m.park()
    Q=[[park.get(i,0.) for i in keys]]
    data=[]
    errs=[]; limits=[]; frames=[]
    for j,((p,n,pen,name),result) in enumerate(zip(path,plan)):
        if result is None: raise ValueError((key,size,j,name,"unreachable"))
        q,_=result
        Q.append([q[i] for i in keys])
        if not pen: continue
        if m.limits(q): limits.append([j,m.limits(q)])
        tip,d,J,res=differential(m,q,keys)
        frames.append(m.fk(q))
        errs.append([np.linalg.norm(tip-p),res])
        data.append((j+1,names.index(name),p-GAP*n,n,d,J))
    ix,stroke,x,n,d,J=map(np.array,zip(*data))
    assert np.max(errs)<1.e-6,(key,size,np.max(errs))
    # Voronoi lengths along the curve. Compute the tangent in the skin plane.
    w=np.zeros(len(ix)); side=np.empty_like(n); time=w.copy()
    offset=0.
    for s in range(len(names)):
        mask=stroke==s
        pts=x[mask]
        arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        w[mask]=np.diff(np.r_[0,(arc[:-1]+arc[1:])/2,arc[-1]])
        time[mask]=offset+arc/val("draw_speed_mm_s")
        offset=time[mask][-1]+2
        side[mask]=np.array([unit(v) for v in np.cross(n[mask],np.gradient(pts,arc,axis=0))])
    print(key,size,len(ix),"error",np.max(errs,axis=0),"limits",len(limits),flush=True)
    return dict(key=key,size=size,frames={a:np.stack([f[a] for f in frames]) for a in frames[0]},keys=keys,ix=ix,stroke=stroke,x=x,n=n,d=d,J=J,Q=np.array(Q),
                side=side,w=w,time=time,names=names,limits=limits,errs=np.max(errs,axis=0))

# Beam compliance in mm/N, in the hand frame. Split by material so E is drawn per build.
I20=20**4/12
EA=val("aluminium_E_MPa")
EP=val("printed_plastic_E_MPa")[1]
def supported(L,a,I,E=EA):
    return (a*(L-a))**2/(3*E*I*L)
def beam(a,b,end,width,w,h,E=EP):
    """Integrate bending moment squared / EI for a rectangular cantilever.
    width axis, height axis perpendicular to beam. Gaussian quadrature is exact here."""
    u=unit(b-a); v=unit(width); z=np.cross(u,v)
    L=np.linalg.norm(b-a)
    C=L*np.outer(u,u)/(w*h*E)
    for t in (.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)):
        for axis,I in ((v,w*h**3/12),(z,h*w**3/12)):
            D=np.cross(axis,end-a-t*(b-a))
            C+=L*np.outer(D,D)/(2*E*I)
    return C

def flex(g):
    k=g['key']; core.setsize(g['size']); m=mach.ALL[k]()
    out=[]
    X,Y,Z=np.eye(3)
    for i,idx in enumerate(g["ix"]):
        q=dict(zip(g["keys"],g["Q"][idx]))
        p=g["x"][i]+GAP*g["n"][i]
        metal=np.zeros((3,3)); plastic=np.zeros_like(metal)
        if k in "AF":
            L,a,R,b=(344,q["head"]+172,383,q["beam"]+133) if k=="A" else (369,q["carriage"]+172,392,q["bridge"]+170)
            metal=np.diag([0.,supported(L,a,I20),supported(L,a,I20)+supported(R,b,I20)/2])
            if k=="A":
                M=m.fk(q)
                end=ap(M["hand"],p)
                a=end+[0,51,194-end[2]]
                plastic=beam(a,a-106*Z,end,X,48,6)
                R=M["hand"][:3,:3]
                plastic=R.T@plastic@R; metal=R.T@metal@R
        if k in "BF":
            q=m.ik(p,g['n'][i])[0]
            M=m.fk(q)
            loop=Closure(m,q,M)
            a=loop.anchors(M)
            r=loop.pads@loop.T[:3,:3].T
            u=(loop.T[:3,3]+r-a)/loop.length
            # Virtual work: map a unit force at the tip to axial reactions in the legs.
            if k=="B":
                T=np.linalg.inv(u)
                metal[2,2]=supported(356,178,128*8**3/12,10000)
            else:
                offset=p-loop.T[:3,3]
                T=np.c_[np.eye(3),np.cross(np.eye(3),offset).T]@np.linalg.inv(np.c_[u,np.cross(r,u)])
            for j,link in enumerate(loop.ids):
                joint=m.by[link]['joint']; axis=np.array(joint[2])
                start=ap(M[link],joint[1])
                if k=="B":
                    C=beam(start,a[j]+20*axis,a[j]+20*axis,axis,7,14)
                    C+=beam(start+104*Z,start,start,axis,8,20)
                    c=u[j]@C@u[j]
                else:
                    start+=axis*((a[j]-start)@axis)
                    C=beam(start,a[j],a[j],axis,5,5)
                    # Each bracket carries two horns. Platform spokes bend transverse to their radius.
                    spoke=unit(r[j])
                    c=u[j]@C@u[j]+2*92**3/(3*EP*(64*8**3/12))*u[j,2]**2
                    c+=(1-(spoke@u[j])**2)*(58*.65)**3/(3*EP*(np.pi*3.5**4/64))
                plastic+=c*np.outer(T[:,j],T[:,j])
        elif k=="C":
            M=m.fk(q)
            a=ap(M['lift'],[185,30,78]); b=ap(M['link1'],[45,30,78])
            c=b-16*Z; end=p+62*Z
            plastic=beam(a,b,p,np.cross(Z,b-a),30,12)+beam(c,end,p,np.cross(Z,end-c),30,12)
            metal=beam(np.array([246,30,0]),np.array([246,30,a[2]]),p,X,20,40,EA)
        elif k=="D":
            M=m.fk(q)
            R=M["ring"][:3,:3]
            length=np.pi*124.5/2
            dist=length*((q["ring"]+45)%90)/90
            plastic=R@np.diag([0,supported(length,dist,12*27**3/12,EP),supported(length,dist,27*12**3/12,EP)])@R.T
            base=ap(M["ring"],[0,29,13.5+q["slide"]+58])
            plastic+=beam(base,base-58*R[:,2],p,R[:,0],20,8)
            metal[2,2]=supported(389,q["carriage"]+161,I20)/2
        elif k=="E":
            reach=np.linalg.norm(p-[190,60,118])
            # Empirical equivalent cantilever includes joints, base and arm together.
            metal=np.eye(3)*7.5/(.300*9.81)*(reach/(116+135+92))**3
        out.append((metal,plastic))
    return np.array(out).transpose(1,0,2,3)

def rotation(g):
    # Convert world forces (including gravity) into the hand frame.
    if g["key"]=="A":
        return Rotation.from_euler("y",-g['Q'][g['ix'],0,None],degrees=True).as_matrix()
    return np.broadcast_to(np.eye(3),(len(g["ix"]),3,3))

@lru_cache(maxsize=6)
def mechanics(pair):
    g=geometry(*pair)
    g["C"]=flex(g)
    return g

def play(path,width):
    """Backlash is total lost travel. Output stays still until the other flank catches."""
    half=np.asarray(width).reshape(-1)/2
    actual=np.full(len(half),path[0])
    out=np.empty((len(path),len(half)))
    for i,x in enumerate(path):
        actual=np.minimum(np.maximum(actual,x-half),x+half)
        out[i]=actual-x
    return out.T

def direction(u):
    v=np.diff(u,prepend=u[0])
    j=np.maximum.accumulate(np.where(abs(v)>1.e-9,np.arange(len(u)),0))
    return np.sign(v[j])

def lag(mean,run_noise):
    return val("draw_speed_mm_s")*mean*(.2+.15*run_noise)

def project(n,d,side):
    # Downward ray hits the local plane. Subtract the nominal intersection.
    dot=lambda x,y:np.sum(x*y,axis=-1,keepdims=True)
    dn=dot(d,n)
    assert np.all(dn>0)
    pos=side-n*dot(d,side)/dn
    return pos,-GAP*pos/dn

def stages(g):
    """Motor travel, change in joints per output unit, type, radius and free belt lengths."""
    k=g["key"]; Q=g["Q"]; ix=g["ix"]
    eye=np.eye(Q.shape[1])
    for j,name in enumerate(g["keys"]):
        u=Q[:,j]; v=eye[j]; x=u[ix]
        kind="hobby"; radius=0; lengths=None; count=1
        if k=="E": kind="base" if not j else "smart"
        elif k=="A":
            if name=="cradle":
                kind="rotary"; radius=20; lengths=(np.hypot(68.5,13),)*2
            elif name=="nozzle": kind="screw"
            else:
                # CoreXY: u=x+y, v=x-y. Two paths via a head idler and a corner.
                s=1 if j==1 else -1
                v=(eye[2]+s*eye[1])/2; u=Q[:,2]+s*Q[:,1]
                y=Q[ix,1]; x=Q[ix,2]
                kind="linear"; lengths=(176+x+np.where(s==1,y+128,237-y),176-x+np.where(s==1,237-y,y+128))
        elif k=="B" and name.startswith("arm"):
            kind="delta"; radius=48; lengths=(np.hypot(72,39.5),)*2
        elif k=="C":
            if j==0: kind="screw"
            elif j in (1,2):
                kind="rotary"; radius=(40,29)[j-1]
                lengths=(np.hypot(54.5,63),np.hypot(24.5,63)) if j==1 else (np.hypot(93,22.5),)*2
            else: v=2*v; u=u/2
        elif k=="D":
            if j==0: kind="linear"; lengths=(x-24+140,171-x+24); count=2
            if j==1: kind="gear"; radius=132
            if j==2: kind="linear"; lengths=(x+18-58,147-x-18)
        elif k=="F" and j<2:
            kind="linear"
            if j==0: lengths=(165+x,191-x); count=2
            else: lengths=(138+x,151-x)
        yield name,u,v,kind,radius,lengths,count

class Samples:
    def __init__(self,builds,seed,extreme):
        self.b=builds; self.r=10*builds; self.seed=seed; self.extreme=extreme
    def rng(self,label):
        import zlib
        return np.random.default_rng([self.seed,zlib.crc32(label.encode())])
    def draw(self,key,tag="",run=False):
        n=self.r if run else self.b
        v=val(key)
        if isinstance(v,list):
            # Stratify marginal probabilities; independent random permutations by input.
            rng=self.rng(key+tag)
            p=(rng.permutation(n)+rng.random(n))/n
            l,m,h=v
            if self.extreme and PARAM[key]["src"].startswith("A"):
                v={"low":l,"likely":m,"high":h}[self.extreme]
            else:
                v=np.where(p<(m-l)/(h-l),l+np.sqrt(p*(h-l)*(m-l)),h-np.sqrt((1-p)*(h-l)*(h-m)))
        return np.broadcast_to(v,(n,))[:,None]
    def smooth(self,tag,t,period,dims=1):
        # Unit RMS sine per component, with independent phase and period for each drawing.
        rng=self.rng(tag)
        T=rng.uniform(*period,size=(dims,self.r,1))
        return np.sqrt(2)*np.sin(2*np.pi*t/T+rng.uniform(-np.pi,np.pi,(dims,self.r,1)))

def motor_faults(g,S):
    k=g["key"]; t=g["time"]; ix=g["ix"]; n=len(t)
    mass=val("head_mass_kg")[k]; R=rotation(g)
    # Estimate Cartesian acceleration, including starts, stops and changes in direction.
    p=g["x"]+GAP*g["n"]
    if k=="A": p=np.einsum('nji,nj->ni',R,p-[0,0,13.5])
    acc=np.zeros_like(p)
    for s in np.unique(g["stroke"]):
        sel=g["stroke"]==s
        v=np.gradient(p[sel],t[sel],axis=0)
        v[[0,-1]]=0.
        a=np.gradient(v,t[sel],axis=0)
        acc[sel]=a/np.maximum(1,np.linalg.norm(a,axis=1,keepdims=True)/val("accel_mm_s2"))
    inertia=np.einsum("nij,nj->ni",R,acc)*mass/1000
    weight=R[:,:,2]*mass*9.81
    fast={}; slow={}; live={}
    def add(dst,label,dq,J):
        if label not in dst: dst[label]=np.zeros((len(dq),n,4))
        dst[label]+=dq[:,:,None]*J
    P,D=project(g['n'],g['d'],g['side'])
    for name,u,v,kind,radius,lengths,count in stages(g):
        J0=g['J']@v
        H=J0[:,0,:]
        J=np.c_[H,np.sum(P*H+D*J0[:,1,:],axis=1)]
        x=u[ix]; sign=direction(u)[ix]
        for stage in range(count):
            tag=k+name+str(stage)
            draw=lambda key:S.draw(key,tag)
            key=dict(base="so101_base_slack_deg",smart="smart_servo_slack_deg",hobby="hobby_servo_slack_deg",
                     rotary="belt_joint_slack_deg",gear="belt_joint_slack_deg",screw="leadscrew_slack_mm",
                     delta="belt_tooth_slack_mm",linear="belt_tooth_slack_mm")[kind]
            slack=draw(key)
            if kind=="screw": slack=slack*.1
            if kind=="delta": slack=np.degrees(slack/radius)
            add(fast,key,play(u,slack)[:,ix]/count,J)
            if kind=="hobby":
                dead=S.draw("hobby_servo_deadband_deg",tag,True)
                # Rapid uncertainty within a run's dead-band envelope, independent between servos.
                noise=S.rng("fast"+tag).uniform(-1,1,(S.r,n))
                add(live,"deadband",dead*noise,J)
                continue
            if kind in ("smart","base"):
                res=val("smart_servo_resolution_deg")
                if res: add(fast,"resolution",np.broadcast_to(res*np.round(x/res)-x,(S.b,n)),J)
                continue
            # mm at belt per joint unit, and joint units per motor radian.
            scale=np.radians(radius) if radius else 1.
            motor=(7.5 if kind=="gear" else 6.5)/scale if kind!="screw" else 8/(2*np.pi)
            phase=S.rng("phase"+tag).uniform(0,2*np.pi,(S.b,1))
            ripple=np.sin(2*np.pi*np.degrees(x/motor)/1.8+phase)*np.radians(draw("stepper_error_deg"))*motor
            add(fast,"ripple",ripple/count,J)
            # H.T F gives required N mm / output unit. Twin motors share load.
            f=np.sum(inertia*H,axis=1)/count
            grav=np.sum(weight*H,axis=1)/count
            if name=="cradle": # the tool is not on the cradle; no hand mass was supplied
                f=np.zeros(n); grav=np.zeros(n)
            if k=="A" and kind=="linear":
                # Virtual work on the two rails. Friction on a diagonal move can
                # cancel at one motor and add at the other.
                for axis in (1,2):
                    f=f+v[axis]*S.draw("slide_friction_N","rail"+str(axis))*direction(g["Q"][:,axis])[ix]
            elif kind in ("linear","screw"):
                f=f+draw("slide_friction_N")*sign*np.linalg.norm(H,axis=1)/count
            load=np.radians(draw("stepper_load_deg_at_quarter_holding"))*motor**2/100.
            for force,dst in ((f,fast),(grav,slow)):
                add(dst,"stepper load",-force*load/count,J)
                if lengths:
                    l,r=lengths
                    assert np.min(l)>0 and np.min(r)>0
                    stiffness=draw("belt_EA_N")*(1/l+1/r)
                    add(dst,"stretch",-force/(scale**2*stiffness*count),J)
    return fast,slow,live

def field(g,S,tag,run=True):
    """Smooth, isotropic unit vector field over the workspace."""
    N=S.r if run else S.b
    rng=S.rng(tag)
    # Stratified solid angle avoids imbalance of the 50 build-fixed offsets.
    z=2*(rng.permutation(N)+rng.random(N))/N-1
    phi=2*np.pi*(rng.permutation(N)+rng.random(N))/N
    a=np.c_[np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z]
    b=rng.normal(size=(N,3))
    b=np.cross(a,b); b/=np.linalg.norm(b,axis=1)[:,None]
    angle=rng.normal(size=(N,3))@g["x"].T/90.
    return np.cos(angle)[:,:,None]*a[:,None,:]+np.sin(angle)[:,:,None]*b[:,None,:]

# Total play, not +/- tolerances. These ranges are all assumed (../seating.md).
PLAY={"worn":[.05,.10,.20],"preloaded":[.015,.03,.06],"bearing":[.01,.03,.06],
      "rod":[.02,.05,.10],"magnetic":0., "hobby":[.1,.2,.4],"smart":[.05,.1,.2]}
for name,v in PLAY.items():
    PARAM["play_"+name]={"v":v,"src":"A, seating.md","kind":"persistent per set",
                         "units":"degrees" if name in ("hobby","smart") else "mm"}

def dot(a,b): return np.sum(a*b,axis=-1)
def length(a): return np.linalg.norm(a,axis=-1)
def transform(R,x): return np.einsum('nij,nj->ni',R,x)
def held(gravity,opposing):
    return np.abs(gravity)>1.5*opposing

def line_seat(gravity,opposing,random_side,travel):
    """random_side is uniform in [-1,1], fixed over a drawing line.
    travel is one-sided. Return predictable and random parts separately."""
    h=held(gravity,opposing)
    return h*travel*np.sign(gravity),np.where(h,.1,1.)*travel*random_side

def residual(bias,scatter,H,first):
    # Register the constant *vector* in hand coordinates at each line start.
    # Changing lever, gravity sign, and seating transitions survive registration.
    v=bias[:,:,None]*H
    return v-v[:,first]+scatter[:,:,None]*H

def linkage(M,rods,L,p,d):
    """Six distance constraints: u dot (dc + omega cross r) = change in length.
    Columns map individual axial errors to tip displacement and direction change.
    For B this retains differential motion of the two rods in each parallelogram."""
    a=np.stack([M[r][:,:3,3] for r in rods],axis=1)
    u=np.stack([M[r][:,:3,2] for r in rods],axis=1)
    c=M["platform"][:,None,:3,3]
    r=a+L*u-c
    inv=np.linalg.inv(np.concatenate([u,np.cross(r,u)],axis=2)).transpose(0,2,1)
    omega=inv[:,:,3:]
    return a,u,inv[:,:,:3]+np.cross(omega,p[:,None]-c),np.cross(omega,d[:,None])

def bearing_modes(g):
    """(set, component, family, spacing, world displacement and direction gains,
    friction arms by stage, lever). Gains per mm shift or radian tilt.
    Virtual work gives signed gravity and worst horizontal hose load at the tip.
    Sliding friction and balancing drive form a couple about the wheel plane."""
    k=g['key']; M=g['frames']; m=mach.ALL[k]()
    X,Y,Z=np.eye(3)
    def at(id,x): return M[id][:,:3,3]+M[id][:,:3,:3]@np.array(x)
    def axis(id,x): return M[id][:,:3,:3]@np.array(x)
    p=at('nozzle',m.tip[1]); d=axis('nozzle',m.tip[2])
    out=[]
    def add(group,mode,family,H,D=0,span=None,arms=None,lever=None):
        h=np.broadcast_to(H,p.shape); u=np.broadcast_to(D,p.shape)
        out.append((group,mode,family,span,h,u,arms or {},length(h) if lever is None else lever))
    def turn(group,mode,family,o,a,span=None,friction=None):
        add(group,mode,family,np.cross(a,p-o),np.cross(a,d),span,
            {tag:abs(dot(a,couple)) for tag,couple in (friction or {}).items()})
    def servo(group,id,o,family,axes):
        for label,x in axes:
            turn(group,label,family,at(id,o),axis(m.by[id]['parent'],x))
    def bridge(id,x1,x2,y,z,span,drive_z,tags,drive_dx):
        # Left and right supports carry independent offsets. Interpolate height
        # at the tip and rotate the tool with the line between the rails.
        mid=at(id,[(x1+x2)/2,y,z]); width=x2-x1
        for sign,side,tag in zip((-1,1),('L','R'),tags):
            group=id+' '+side
            add(group,'shift X','wheel',.5*X)
            a=-sign*Y/width
            add(group,'shift Z + roll','wheel',.5*Z+np.cross(a,p-mid),np.cross(a,d),
                lever=length(np.cross(Y,p-mid)))
            # Common beam pitch and yaw are the mean of the two end slopes.
            for label,ax in [('pitch X',X),('yaw Z',Z)]:
                add(group,label,'wheel',.5*np.cross(ax,p-mid),.5*np.cross(ax,d),span,
                    {tag:abs(dot(ax,np.cross((drive_z-z)*Z+sign*drive_dx*X,Y)))*(.5 if k=='A' else 1.)},
                    length(np.cross(ax,p-mid)))
    def crossbar(id,z,along,across,drive,tag):
        o=at(id,[0,0,z])
        for label,x in [('shift Y',Y),('shift Z',Z)]: add(id,label,'wheel',x)
        for label,a,s in [('roll X',X,across),('pitch Y',Y,along),('yaw Z',Z,along)]:
            turn(id,label,'wheel',o,a,s,{tag:np.cross(drive,X)})
    if k=='A':
        bridge('beam',-204,204,0,185,28,241,['rail1']*2,-14)
        crossbar('head',213,28,38,[0,12.75,26],'rail2')
        # Opposite sign because the cradle moves the work, not the tip.
        # The supports are at y=-118 and 172. No hose or guide drives on the hand.
        for sign,side in [(-1,'front'),(1,'rear')]:
            for label,x in [('X',X),('Z',Z)]:
                a=sign*np.cross(Y,x)/290
                r=p-[0,27,13.5]
                add('cradle '+side,'shift '+label,'bearing',-(.5*x+np.cross(a,r)),
                    -np.cross(a,d),lever=length(np.cross(np.cross(Y,x),r)))
    elif k=='B':
        rods=[f'rod{i}{j}' for i in range(3) for j in range(2)]
        a,u,H,D=linkage(M,rods,m.Lr,p,d)
        for i in range(3):
            id='arm'+str(i); _,o,t,*_=m.by[id]['joint']
            radial=np.cross(t,Z); sl=slice(2*i,2*i+2)
            for label,x in [('radial',radial),('vertical',Z)]:
                for tilting in (False,True):
                    v=np.cross(x,a[:,sl]-o) if tilting else x
                    gains=dot(u[:,sl],v)[:,:,None]
                    add(id,('tilt ' if tilting else 'shift ')+label,'bearing',
                        (H[:,sl]*gains).sum(1),(D[:,sl]*gains).sum(1),32 if tilting else None)
        servo('tilt','nozzle',[0,0,-20],'hobby',[('X',X),('Z',Z)])
        # All twelve magnetic sockets have exactly zero play.
    elif k=='C':
        o=at('lift',[246,30,60])
        for label,x in [('shift X',X),('shift Y',Y)]: add('lift',label,'wheel',x)
        for label,x,s in [('tilt X',X,40),('tilt Y',Y,40),('yaw Z',Z,62)]:
            turn('lift',label,'wheel',o,x,s,{'Clift0':np.cross(52*Y,Z)})
        for id,o,s in [('link1',[185,30,72.25],31.5),('link2',[45,30,78],14)]:
            for label,x in [('X',X),('Y',Y)]:
                a=axis(m.by[id]['parent'],x)
                add(id,'shift '+label,'bearing',a)
                turn(id,'tilt '+label,'bearing',at(id,o),a,s)
        # Out-of-plane wobble conveyed 1:1 to driven shaft. Spin ratio is
        # already in the separate in-plane servo backlash and deadband model.
        servo('spin','nozzle',[-95,30,49.5],'hobby',[('X',X),('Y',Y)])
    elif k=='D':
        bridge('carriage',-103.05,103.05,-34,-173,68,-141,['Dcarriage0','Dcarriage1'],32.95)
        o=at('carriage',[0,-11.5,13.5])
        for label,x in [('X',X),('Z',Z)]:
            add('ring','shift '+label,'bearing',x)
            turn('ring','tilt '+label,'bearing',o,x,142*np.sqrt(2))
        servo('swivel','nozzle',[0,43,13.5],'hobby',[('X',X),('Z',Z)])
    elif k=='E':
        for id,o in [('pan',[190,60,68.25]),('upper',[190,60,118]),('fore',[74,60,118]),
                     ('wrist',[-61,60,118]),('nozzle',[-61,60,75])]:
            axes=[('X',X),('Y',Y)] if id in ('pan','nozzle') else [('X',X),('Z',Z)]
            servo(id,id,o,'smart',axes)
    elif k=='F':
        bridge('bridge',-190,215,0,340,44,377.3,['Fbridge0','Fbridge1'],-31)
        crossbar('carriage',362,30,40,[0,-39,20],'Fcarriage0')
        a,u,H,D=linkage(M,[f'leg{i}' for i in range(6)],184,p,d)
        for i in range(6):
            id='horn'+str(i); _,o,t,*_=m.by[id]['joint']
            r=a[:,i]-at(id,o)
            for label,x in [('vertical',Z),('tangent',np.cross(Z,t))]:
                gain=dot(u[:,i],np.cross(x,r))[:,None]
                add(id,label,'hobby',gain*H[:,i],gain*D[:,i])
            for end in ['top','bottom']:
                add('leg'+str(i),end,'rod',H[:,i],D[:,i])
    return out

def bearing_errors(g,S,hardware,stats):
    R=rotation(g); P,Q=project(g['n'],g['d'],g['side'])
    stroke=g['stroke']; first=np.flatnonzero(np.r_[True,np.diff(stroke)!=0])[stroke]
    pull=S.draw('tube_pull_N',run=True)
    weight=9.81*val('head_mass_kg')[g['key']]
    effects={}
    if 'modes' not in g: g['modes']=bearing_modes(g)
    for name,component,family,span,h,d,arms,lever in g['modes']:
        kind=hardware if family=='wheel' else family
        tag=name+('/'+component if family=='rod' else '')
        # Same quantiles across hardware cases. Preload scales all three bounds by .30.
        clearance=S.draw('play_'+('worn' if family=='wheel' else kind),tag)
        if kind=='preloaded': clearance=clearance*PLAY[kind][1]/PLAY['worn'][1]
        amplitude=np.radians(clearance)/2 if family in ('hobby','smart') else clearance/span if span else clearance/2
        gravity=-weight*h[:,2]
        opposing=pull*length(h[:,:2])
        for stage,arm in arms.items():
            opposing+=np.repeat(S.draw('slide_friction_N',stage),10,axis=0)*arm
        if name.startswith('cradle'):
            # Unit downward support load, sufficient for any positive weight
            # since no tip/slide forces act on the passive hand supports.
            gravity=np.full(len(h),-1. if component.endswith('Z') else 0.)
            opposing=np.zeros_like(opposing)
        mode=name+' / '+component
        side=S.rng('seat/'+mode).uniform(-1,1,(S.r,len(g['names'])))[:,stroke]
        bias,scatter=line_seat(gravity,opposing,side,np.repeat(amplitude,10,axis=0))
        H=np.column_stack((transform(R,h),transform(R,d)))
        offset=residual(bias,scatter,H,first)
        label={'wheel':name.split()[0]+' wheels','bearing':('hinge' if name.startswith('arm') else name.split()[0])+' bearings',
               'hobby':'shaft wobble','smart':'shaft wobble','rod':'rod ends'}[family]
        if label not in effects: effects[label]=np.zeros((S.r,len(h),4))
        effects[label][:,:,:3]+=offset[:,:,:3]
        effects[label][:,:,3]+=np.einsum('rni,ni->rn',offset[:,:,:3],P)+np.einsum('rni,ni->rn',offset[:,:,3:],Q)
        if stats is not None:
            frac=float(np.average(held(gravity,opposing).mean(0),weights=g['w']))
            def bounds(x): return [float(np.min(x)),float(np.max(x))]
            support={'A':408,'D':206.1,'F':405}.get(g['key']) if 'roll' in component else 290 if name.startswith('cradle') else None
            stats[mode]=dict(family=kind,spacing_mm=span or support,
                load_units='N mm' if span or kind in ('smart','hobby') else 'N',
                load_reference='unit weight' if name.startswith('cradle') else 'head at tip',
                gain_range=bounds(length(h)),lever_mm=bounds(lever) if span or kind in ('smart','hobby') or 'roll' in component or name.startswith('cradle') else None,
                gravity_abs=bounds(abs(gravity)),opposing=bounds(opposing),friction_arm_mm=arms,
                held_fraction=frac,state='held' if frac>1-1e-10 else 'loose' if frac<1e-10 else 'mixed')
    return effects

def errors(g,S,hardware="worn",stats=None):
    k=g["key"]; n=g["n"]; t=g["time"]; side=g["side"]
    P,_=project(n,g['d'],side)
    slope=np.sum(P*n,axis=1)
    project3=lambda x:np.einsum('rni,ni->rn',x,P)
    height=lambda x:np.einsum('rni,ni->rn',x,n)
    repeat=lambda x:np.repeat(x,10,axis=0)
    fast,slow,live=motor_faults(g,S)
    base=np.zeros((S.r,len(t),3))
    components={}
    def include(name,x):
        if len(x)==S.b: x=repeat(x)
        base[:]+=x[:,:,:3]
        components[name]=(x[:,:,3],height(x[:,:,:3]))
    for label,x in itertools.chain(fast.items(),live.items()): include(label,x)
    for label,x in bearing_errors(g,S,hardware,stats).items(): include(label,x)
    static=np.zeros_like(base)
    for label,x in slow.items():
        static+=repeat(x[:,:,:3])
    C=g["C"][0]+(EP/S.draw("printed_plastic_E_MPa"))[:,:,None,None]*g["C"][1]
    R=rotation(g)
    sag=np.einsum("bnij,nj->bni",C,R[:,:,2])*(-9.81*val("head_mass_kg")[k])
    tube=S.smooth("tube",t,(7,23))[0]/np.sqrt(2)
    # Unknown hose routing. Average over azimuth per build, then swing smoothly by ±1 rad.
    # Random-shift lattice balances routing and stiffness, including the softest builds.
    rank=S.draw("printed_plastic_E_MPa").ravel().argsort().argsort()[:,None]
    tube+=repeat(2*np.pi*((rank*(np.sqrt(5)-1)/2+S.rng("hose").random())%1))
    pull=S.draw("tube_pull_N",run=True)
    tube_force=R[None,:,:,0]*np.cos(tube)[:,:,None]+R[None,:,:,1]*np.sin(tube)[:,:,None]
    bend=np.einsum("bnij,brnj->brni",C,tube_force.reshape(S.b,10,len(t),3)).reshape(base.shape)*pull[:,:,None]
    calib=field(g,S,"calibration",False)*S.draw("frame_calibration_error_mm")[:,:,None]
    static+=repeat(sag+calib)+bend
    def surface(tag,xy,z):
        # XY is radial in the local tangent plane. Height is along the outward normal.
        rng=S.rng(tag)
        theta=rng.uniform(-np.pi,np.pi,(S.r,1))+rng.normal(size=(S.r,3))@g["x"].T/90.
        amp=S.draw(xy,run=True)
        h=S.draw(z,run=True)*S.smooth(tag+"Z",t,(12,38))[0]
        tangent=np.cross(side,n)
        vec=amp[:,:,None]*(np.cos(theta)[:,:,None]*side+np.sin(theta)[:,:,None]*tangent)+h[:,:,None]*n
        return vec,{xy:(amp*np.cos(theta),0.),z:(slope*h,h)}
    _,phone=surface("phone","hand_outline_error_mm","hand_height_error_mm")
    cam,vision=surface("cam","closeup_xy_residual_mm","closeup_height_residual_mm")
    def displacement(x): return project3(x),height(x)
    slow_parts=dict(phone)
    for label,x in slow.items(): slow_parts[label]=(repeat(x[:,:,3]),repeat(height(x[:,:,:3])))
    slow_parts.update({"sag":displacement(repeat(sag)),"tube":displacement(bend),"calibration":displacement(repeat(calib))})
    if k=="A":
        roll=g["Q"][g["ix"],0]/48
        slip=(repeat(field(g,S,"seating",False))+field(g,S,"slip"))/np.sqrt(2)
        slow_parts["roll slip"]=displacement(slip*S.draw("hand_slip_when_rolled_mm",run=True)[:,:,None]*roll[None,:,None])
    width=.5*val("line_width_mm")*val("line_width_variation")*S.smooth("width",t,(.6,3))[0]
    components["width"]=(width,0.)
    drift=S.smooth("hand",t,(5,30),3)/np.sqrt(3)
    tremor=S.smooth("tremor",t,(.09,.14),3)/np.sqrt(3)
    for on in (True,):
        parts=dict(components)
        for key,(a,b) in (vision if on else slow_parts).items():
            x,y=parts.get(key,(0.,0.))
            parts[key]=(x+a,y+b)
        # No hand, registration or paste errors in the mechanical comparison.
        machine=base+(cam if on else static)
        diff=pair_distances(machine)
        pure=pair_distances(base) if on else diff
        repeat_mech=quant(pure,g['w'])
        repeat_system=quant(diff,g['w']) if on else repeat_mech
        for motion in ("normal","bad"):
            a=val("hand_motion_mm")[motion+"_rms"]
            hand=(a*drift+.05*tremor)*(2 if k=="D" else 1)
            parts["hand motion"]=displacement(hand.transpose(1,2,0))
            yield ("on" if on else "off")+"_"+motion,parts,(repeat_mech,repeat_system)

def pair_distances(x):
    groups=x.reshape(-1,10,*x.shape[1:])
    # All 45 unordered pairs from each build. Limit transient memory.
    return np.concatenate([np.linalg.norm(groups[:,i]-groups[:,j],axis=2)
                           for i,j in itertools.combinations(range(10),2)])

def quant(x,w,prob=.95):
    """Length-weighted quantile. Locate its bin first, then sort only within that bin."""
    x=np.ascontiguousarray(x)
    if not x.any(): return 0.
    bins=np.minimum((x*1000).astype(np.int32),50000)
    hist=np.bincount(bins.ravel(),weights=np.broadcast_to(w,x.shape).ravel())
    target=prob*hist.sum()
    cum=np.cumsum(hist)
    b=cum.searchsorted(target)
    rows,cols=np.nonzero(bins==b)
    v=x[rows,cols]
    order=v.argsort()
    j=np.cumsum(w[cols[order]]).searchsorted(target-(cum[b-1] if b else 0.))
    return float(v[order[min(j,len(v)-1)]])

def measure(edge,gap,w):
    def frac(a):
        if np.all(a): return 1.
        return float(np.clip(np.mean(a@w)/w.sum(),0,1))
    return dict(median=quant(edge,w,.5),p95=quant(edge,w),worst=float(edge.max()),
                within_half=frac(edge<=.5),touch=frac(gap<=0),over_2=frac(gap>2))

def outcome(parts,w,stroke,names,diff,full=True):
    total=sum(x for x,_ in parts.values())
    h=sum(y for _,y in parts.values())
    edge=np.abs(total)
    result=measure(edge,GAP+h,w)
    result["repeat95"],result["repeat95_with_vision"]=diff
    result["passes_repeat"]=result["repeat95"]<=.5
    if not full: return result
    by_stroke={}
    for j,name in enumerate(names):
        sel=stroke==j
        by_stroke[name]=measure(edge[:,sel],(GAP+h)[:,sel],w[sel])
    result["by_stroke"]=by_stroke
    result["worst_stroke"]=max(by_stroke,key=lambda name:by_stroke[name]["p95"])
    result["max_stroke"]=names[stroke[edge.argmax()%len(w)]]
    if len(names)>4:
        common=stroke<4
        result["common_four"]=measure(edge[:,common],(GAP+h)[:,common],w[common])
    off={k:quant(np.abs(total-x),w) for k,(x,_) in parts.items()}
    result["p95_without"]=off
    if "closeup_xy_residual_mm" in parts:
        groups={
            "Play":[k for k in parts if k.endswith(("wheels","bearings","wobble","ends"))],"Hand":["hand motion"],"Slack":[k for k in parts if "slack" in k],
            "Dead band":["deadband"],"Camera":["closeup_xy_residual_mm","closeup_height_residual_mm"],
            "Drive":["stepper load","ripple","stretch","resolution"],"Width":["width"]}
        result["p95_drop_mm"]={key:result["p95"]-quant(np.abs(total-sum(parts[c][0] for c in group if c in parts)),w)
                               for key,group in groups.items()}
    result["top_three"]=sorted(off,key=off.get)[:3]
    return result

def paste(S):
    out={}
    for kind in ("start","stop"):
        mean=S.draw("paste_lag_"+kind+"_s")
        noise=S.rng("lag"+kind).normal(size=(S.r,1))
        x=lag(np.repeat(mean,10,axis=0),noise)
        out[kind]=dict(zip(["minimum","median","p95","maximum"],map(float,np.percentile(x,[0,50,95,100]))))
        out[kind]["negative_fraction"]=float(np.mean(x<0))
    return out

HARDWARE=('worn','preloaded')
LEVELS=('baseline','low','likely','high')
BUILDS=50
RESEED=74199
LAG_BUILDS=5000
METRICS=('median','p95','repeat95','repeat95_with_vision','within_half')

def simulate(pair,builds=BUILDS,seed=SEED,extreme=None,full=True,hardware='worn',stats=None):
    g=mechanics(pair)
    S=Samples(builds,seed,extreme)
    result={}
    for case,parts,diff in errors(g,S,hardware,stats):
        result[case]=outcome(parts,g["w"],g["stroke"],g["names"],diff,full)
    return result

def job(pair):
    g=mechanics(pair)
    weight=g["w"]
    sag=length(np.einsum("nij,nj->ni",g["C"].sum(0),rotation(g)[:,:,2])*(-9.81*val("head_mass_kg")[pair[0]]))
    result={"geometry":dict(points=len(weight),length=float(weight.sum()),nominal_errors=g["errs"].tolist(),
        drawing_limit_violations=g["limits"],sag_mm_at_mode=dict(median=quant(sag[None],weight,.5),maximum=float(sag.max())),
        max_tilt_deg=float(np.degrees(np.arccos(np.clip((g["n"]*g["d"]).sum(1),-1,1))).max()))}
    for hardware in HARDWARE:
        if hardware=='preloaded' and pair[0] in 'BE':
            result[hardware]=result['worn']
            continue
        row=result[hardware]={"seating":{}}
        for mode in LEVELS:
            stats=row["seating"][mode]={}
            row[mode]=simulate(pair,extreme=None if mode=='baseline' else mode,hardware=hardware,stats=stats)
        if pair[1]=='medium' and pair[0] in 'CF':
            # Check sensitivity to uncertain support centres inside the drawn envelopes.
            modes=g['modes']
            g['modes']=[(name,mode,kind,span/2 if span and name in ('link1','link2','bridge L','bridge R') else span,*rest)
                        for name,mode,kind,span,*rest in modes]
            try: row['half_inferred_spans']=simulate(pair,hardware=hardware,full=False)
            finally: g['modes']=modes
        if pair[1]=='medium':
            row["double"]=simulate(pair,2*BUILDS,SEED,full=False,hardware=hardware)
            row["reseed"]=simulate(pair,BUILDS,RESEED,full=False,hardware=hardware)
            row["stability_percent"]={v:{c:{m:100*(z[m]-row["baseline"][c][m])/max(1.e-12,row["baseline"][c][m])
                for m in METRICS+("worst",)} for c,z in row[v].items()} for v in ("double","reseed")}
    if pair==('E','medium'):
        # Its pass/fail changed on reseed. E's commanded servo errors are
        # build-fixed, so the only run-dependent mechanical source is wobble.
        seeds=list(range(SEED+1,SEED+11))
        distances=[]
        for seed in seeds:
            v=bearing_errors(g,Samples(BUILDS,seed,None),'worn',None)['shaft wobble']
            distances.append(pair_distances(v[:,:,:3]))
        pooled=quant(np.concatenate(distances),weight)
        result['borderline_check']=dict(seeds=seeds,builds=len(seeds)*BUILDS,
                                        repeat95=pooled,passes_repeat=pooled<=.5)
    print(pair,"finished",flush=True)
    return pair,result

def run():
    pairs=list(itertools.product("EFABCD",SIZES))
    out={s:{} for s in SIZES}
    with mp.get_context("spawn").Pool(5) as pool:
        for (k,s),result in pool.imap_unordered(job,pairs): out[s][k]=result
    return assemble(out)

def assemble(out):
    order={}
    for s in SIZES:
        order[s]={}
        for hw in HARDWARE:
            order[s][hw]={}
            for case in ('on_normal','on_bad'):
                variants=LEVELS+(("double","reseed") if s=="medium" else ())
                order[s][hw][case]={v:''.join(sorted(KEYS,key=lambda k:out[s][k][hw][v][case]["p95"])) for v in variants}
    data=dict(calculated=out,order_by_p95=order,
              lag_mm={v:paste(Samples(LAG_BUILDS*(2 if v=='double' else 1),RESEED if v=='reseed' else SEED,
                        v if v in LEVELS[1:] else None)) for v in LEVELS+('double','reseed')},lag_builds=LAG_BUILDS,
              inputs=PARAM,seed=SEED,builds=BUILDS,drawings_per_build=10,step_mm=STEP,
              notes=["Distances in mm. Shares are fractions weighted by skin length. Worst stroke by p95.",
                     "Lag signs: positive start short, positive stop long. Same run offset on each stroke.",
                     "repeat95 is mechanical 3D tip distance, all 45 same-build pairs, no hand, camera noise or paste. repeat95_with_vision includes residuals.",
                     "Baseline uses triangular draws. Low, likely, high pin assumed triangular inputs only. Sourced and calculated distributions stay sampled.",
                     f"Double uses {2*BUILDS} builds. Reseed uses {RESEED}."])
    data["provenance"]={"python":sys.version,"numpy":np.__version__,"scipy":scipy.__version__,
        "command":"python sim2.py","sha256":{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
        for f in ("mach.py","core.py","check.py","sim.py","sim2.py","test_sim2.py","../params.json","../seating.md","../common.md")}}
    data["verification"]={
        "command":"python -m unittest -v test_sim2",
        "stability_max_abs_percent":{v:{m:max(abs(z[m]) for r in out["medium"].values() for hw in HARDWARE for z in r[hw]["stability_percent"][v].values())
              for m in METRICS+("worst",)} for v in ("double","reseed")}}
    data['verification']['repeat_pass_changes']=[
        [k,hw,v] for k,r in out['medium'].items() for hw in HARDWARE for v in ('double','reseed')
        if r[hw]['baseline']['on_normal']['passes_repeat']!=r[hw][v]['on_normal']['passes_repeat']]
    data['verification']['initial_failures']=[
        'First line-constancy test required bit equality after hand-frame rotation. Peak discrepancy 2.08e-17 mm. Use 1e-15 mm tolerance and compare distinct line starts.',
        'Separate lag estimates with 50 builds and ten drawings exceeded 5% change. Increased lag-only sample to 5000 builds, unchanged physical model.']
    data['verification']['lag_original_50_builds']={v:paste(Samples(n,seed,None)) for v,n,seed in
        [('baseline',50,SEED),('double',100,SEED),('reseed',50,RESEED)]}
    data['verification']['lag_max_abs_percent']={trial:max(abs(data['lag_mm'][trial][end][metric]/data['lag_mm']['baseline'][end][metric]-1)*100
        for end in ('start','stop') for metric in ('median','p95')) for trial in ('double','reseed')}
    data["verification"]["stability_failures"]=[
        [k,hw,trial,c,m,v] for k,r in out["medium"].items() for hw in HARDWARE
        for trial,cases in r[hw]["stability_percent"].items() for c,z in cases.items()
        for m,v in z.items() if m in METRICS and abs(v)>5]
    data["model_assumptions"]=[
        "All play inputs assumed, per seating.md. Direct travel and angular wobble are total ranges, uniform +/-half independently by axis. Opposite seats give peak tilt clearance/spacing. Independent modal draws approximate possible combinations.",
        "At each drawing pose, signed load = -mg times vertical tip gain. Opposing envelope = per-drawing pull times horizontal gain norm plus guide friction times projected drive offset. Compare absolute load strictly above 1.5 times that envelope. N for shift, N mm for tilt. Use virtual work through all six rods on B and F.",
        "Guide friction acts locally against its own drive. A shares beam friction between rails. Passive cradle supports have positive vertical weight, no hose or guide forces. No support mass is specified, so normalized to 1 N. Signs inverted for hand motion.",
        "Independent side per line and mode. Held means seated at signed limit with 10% scatter. Close-up subtracts only the deterministic hand-frame vector at the start of that stroke. Changes in position and direction remain.",
        "Twin rails use two independent sets. Mean pitch and yaw, vertical difference over lateral spacing for roll. Dimensions from mach.py. C hub heights and F bridge shoe length are spacing proxies. Sensitivity halves these spans only. D roller spread is projected chord, A front cradle rollers one effective support.",
        "B magnetic joints have zero play. F uses independent M3 clearance at each of 12 ends. Servo axes are orthogonal to the driven axis. C spin wobble transferred one-to-one at the gear plane. No wheel clearance assigned to plain slides without depicted wheels (A height, D radial).",
        "Seating records give range of load magnitudes and length-weighted held fractions over runs. Lever is transverse distance or effective mm/rad through the linkage. Gain is mm/mm for direct shifts, mm/rad for rotations, including averaging.",
        "Only corrected cases requested. Correction replaces the same slow terms as sim.py, including roll slip, flex and smooth hose bending. Tube force is still used to assess seating.",

        "Angles in degrees, lengths mm. Width change signed on one edge. Gap uses local skin plane. Residual error relative to ideal tilted ray.",
        "Calibration and XY magnitudes are smooth vector lengths, height and motion are RMS (motion shared over three axes). Fixed input scalars stay fixed.",
        "Pressing load excluded. Head weight applied at tip, no joint or hand mass data. A cradle balanced. No rotary bearing friction data.",
        "A and C measured angular belt slack includes tooth play. Other belt stages use tooth play. Gear or pulley ratios from mach.py, screw lead assumed 8 mm.",
        "Dead band uniform ±run amplitude per sample. Pair distances use tip, not paste intersection. Correction absorbs roll slip and hose deflection.",
        "Tube pull horizontal with random build azimuth and ±1 rad swing over 7–23 s. Two seconds per transfer. Width period 0.6–3 s.",
        "B plywood E assumed 10000 MPa, F printed spokes and pinned rods, E uses measured whole-arm compliance. Beam geometry and load paths in sim.flex.",
        "Normal and bad use the supplied drift RMS plus 0.05 mm RMS tremor. No time for camera processing modeled. On leaves friction, ripple and inertia.",
        "Convergence judged on median and p95 absolute edge, within-half share and paired p95 distances. Observed maxima and rare event fractions are descriptive."]
    (ROOT/"results.json").write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n")
    return data


def chart(data):
    """Compare the two hardware cases on identical length scales."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    ink='#142d40'; muted='#485f70'; pale='#edf3f6'
    colors=['#385c81','#008474']; red='#be542e'
    fig=plt.figure(figsize=(14.4,8.15),facecolor='white')
    def label(x,y,body,size=11,color=ink,bold=False,**kw):
        fig.text(x,y,body,fontsize=size,color=color,weight='bold' if bold else 'normal',**kw)
    label(.036,.932,'Bearing play changes which machine leads',23,bold=True)
    label(.036,.883,'Calculated 95th percentiles in mm    /    Medium hand    /    Close-up correction on    /    50 builds × 10 drawings',12,muted)
    for x,color,body in [(.037,colors[0],'Worn wheels'),(.186,colors[1],'Preloaded wheels'),(.37,red,'0.5 mm target')]:
        fig.add_artist(Line2D([x,x+.024],[.828,.828],transform=fig.transFigure,color=color,
                              lw=2 if color==red else 7,ls='--' if color==red else '-',solid_capstyle='butt'))
        label(x+.031,.821,body,11,bold=True)
    label(.965,.821,'B and E have no wheels.',11,muted,ha='right')
    names=['CoreXY','Delta','SCARA','Ring','SO-ARM101','Six legs']
    base=data['calculated']['medium']
    for j,(title,case,metric) in enumerate([('Edge · normal motion','on_normal','p95'),
            ('Edge · bad motion','on_bad','p95'),('Machine repeatability','on_normal','repeat95')]):
        left=.158+.28*j
        ax=fig.add_axes([left,.19,.251,.52])
        label(left,.745,title,14,bold=True)
        ax.set_xlim(0,3.36); ax.set_ylim(5.5,-.5)
        ax.set_yticks([]); ax.spines[:].set_visible(False)
        ax.set_xticks(np.arange(0,3.01,.5))
        ax.tick_params(axis='x',colors=muted,labelsize=10,pad=7,length=0)
        for i in range(6):
            if i%2==0: ax.axhspan(i-.5,i+.5,color='#f4f7f9',zorder=-2)
            if j==0:
                y=.19+.52*(5.5-i)/6
                label(.036,y,KEYS[i],14,bold=True,va='center')
                label(.059,y,names[i],11,muted,va='center')
        for x in range(1,4): ax.axvline(x,color='#dae4e9',lw=.85,zorder=-1)
        ax.axvline(.5,color=red,ls=(0,(3,3)),lw=1.45,zorder=0)
        for l,hw in enumerate(HARDWARE):
            values=[base[k][hw]['baseline'][case][metric] for k in KEYS]
            ys=np.arange(6)+(l-.5)*.35
            ax.barh(ys,values,color=colors[l],height=.265)
            for y,v in zip(ys,values):
                ax.text(v+.045,y,f'{v:.3f}' if abs(v-.5)<.025 else f'{v:.2f}',
                        va='center',ha='left',color=colors[l],fontsize=10.5,weight='bold')
    label(.036,.092,'Edge error includes hand motion, camera residuals and line width. Repeatability compares tip positions on the same path and build.',11,bold=True)
    lag=data['lag_mm']['baseline']
    label(.036,.046,f"Paste lag is separate. At the 95th percentile, starts fall {lag['start']['p95']:.2f} mm short and stops run {lag['stop']['p95']:.2f} mm long. D includes its palm stroke.",11,muted)
    fig.savefig(ROOT/'chart.png',dpi=140)
    plt.close(fig)

if __name__=='__main__':
    chart(run())
