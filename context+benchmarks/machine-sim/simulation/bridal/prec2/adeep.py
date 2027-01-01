"""Machine A only. Run here with the supplied Python. Units mm, N, s, radians.
Each array has drawing x waypoint axes. Vector components are in hand coordinates
until projection onto the local cross-track, along-track and normal basis.
"""
import os
from pathlib import Path
import json
import numpy as np
import core, mach, check

HERE = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(HERE/'.mpl'))
PARAM = json.loads((HERE.parent/'params.json').read_text())
def val(key):
    return PARAM[key]['v']

SIZES = ('small','medium','large')
SEED = 31871
G = 9.81
RAD = np.pi/180
SPEED = val('draw_speed_mm_s')
MASS = val('head_mass_kg')['A']
GAP = val('standoff_mm')
CHANGES = {
    'wheels': [0,5], 'approach': [0,0], 'slow': [0,0],
    'light': [5,12], 'look': [0,0], 'bearing': [3,8], 'strap': [3,3]
}

def coupled(a,b):
    """Motor travel u=x+y, v=x-y. Also maps XY force to motor forces by work."""
    return (a+b)/2, (a-b)/2

def stiffness(ea,l1,l2):
    return ea*(1/l1+1/l2)

def wheel_tip(w,x,beam_drop,head_drop):
    """Full contact displacements. Beam corners L-/L+/R-/R+, head L/R/B.
    Rigid plane fit to four heights; top head radial pair sets tilt about Y.
    The three axial head offsets fit a plane in X,Z (pitch and yaw).
    """
    a,b,c,d,l,r,yl,yr,yb = w
    pitch = (b+d-a-c)/56
    roll = (a+b-c-d)/816
    tilt = (l-r)/28
    hp = (yb-(yl+yr)/2)/38
    yaw = (yr-yl)/28
    return (-(beam_drop*roll+head_drop*tilt)+66*yaw,
            beam_drop*pitch + (yl+yr)/2 + (head_drop+19)*hp,
            (a+b+c+d)/4 - x*roll - 66*(pitch+hp) + (l+r)/2)

def screw_slack(deadband,direction):
    return -deadband*.1*direction/2

def roll_delta(p,angle):
    # Inverse rotation of the tip through a small positive cradle error.
    return (-(p[:,2]-13.5)*angle, 0*angle, p[:,0]*angle)

def bend(y):
    """Unit-load integral for a simply supported print, force centred at y=0.
    Segment boundaries from mach.A, ignoring short fillets, ribs and cutouts.
    Integrate M_load M_probe/I by midpoint quadrature, multiply by F/E later.
    """
    u = np.arange(-117.75,152,.5)[:,None]
    def moment(v):
        return (152-v)/270*(u+118)-np.maximum(u-v,0)
    b = np.where(u < -50,40.,94.)
    h = np.where(u < -50,6.,5.7)
    weight = .5*moment(0)*moment(y)*12
    return (weight/(b*h**3)).sum(0), (weight/(h*b**3)).sum(0)

def torsion(torque,length,e):
    # Thin rectangular strip in Saint-Venant torsion, Poisson ratio 0.35
    j = 94*5.7**3/3*(1-.63*5.7/94)
    return torque*length/(e/2.7*j)

def norm(v):
    return np.linalg.norm(v,axis=-1)

def unit(v):
    return v/norm(v)[...,None]

def path(size,sweep=False):
    core.setsize(size)
    m = mach.A()
    if sweep:
        # Interior samples along the same middle finger at commanded roll angles.
        # Choose a normal orthogonal to the finger with nx/nz = -tan(roll).
        a,b,r,t = core.FI['middle']
        a,b = np.array(a),np.array(b)
        u = b-a
        pts = []
        for angle in np.arange(-48,49,8):
            nx = -np.tan(angle*RAD)
            n = unit(np.array([nx,-(nx*u[0]+u[2])/u[1],1.]))
            for f in np.linspace(.12,.78,12):
                pts.append((a+f*u+(r+f*(t-r)+GAP)*n,n,1,str(angle)))
    else:
        pts = [row for row in check.path_(m) if row[2]]
    q = [m.ik(p,n)[0] for p,n,_,_ in pts]
    assert not any(m.limits(j) for j in q)
    return pts,np.array([[j[k] for k in ('head','beam','nozzle','cradle')] for j in q])

class Model:
    def __init__(self,size,builds=50,runs=20,seed=SEED,sweep=False):
        self.size,self.B,self.R,self.seed = size,builds,runs,seed
        pts,q = path(size,sweep)
        self.p,self.n = (np.stack(col) for col in list(zip(*pts))[:2])
        self.x,self.y,self.z,self.deg = q.T
        self.rad = self.deg*RAD
        self.radius = np.hypot(self.p[:,0],self.p[:,2]-13.5)
        self.line = np.cumsum([0]+[a[3]!=b[3] for a,b in zip(pts,pts[1:])])
        self.start = np.r_[True,np.diff(self.line)!=0]
        self.end = np.r_[self.start[1:],True]
        self.gap = np.array([1.1 if k==2 else GAP for _,_,k,_ in pts])
        skin = self.p-self.n*self.gap[:,None]
        self.ds = np.where(self.start,0,norm(skin-np.roll(skin,1,0)))
        self.s = self.ds.cumsum()
        self.time = self.s/SPEED + self.line*2
        self.sweep = sweep
        tangent = np.empty_like(skin)
        # Use incoming segment for motion and last nonzero direction for slack.
        self.velocity = np.empty_like(q)
        self.accel = np.empty_like(q)
        for i in np.unique(self.line):
            ix = self.line==i
            tangent[ix] = np.gradient(skin[ix],axis=0)
            v = np.diff(q[ix],axis=0)/self.ds[ix][1:,None]
            self.velocity[ix] = np.vstack((v[0],v))
            self.accel[ix] = np.gradient(self.velocity[ix],self.s[ix],axis=0)
        self.cross = unit(np.cross(self.n,tangent))
        self.along = np.cross(self.cross,self.n)
        self.bending = bend(self.p[:,1])
        self.rng = np.random.default_rng(seed)
        self.shape = (builds*runs,1)
        self.draw_faults()

    def build(self,lo,mid,hi):
        # Stratify each independent build parameter across its inverse CDF.
        u = (self.rng.permutation(self.B)+self.rng.random(self.B))/self.B
        x = np.where(u<(mid-lo)/(hi-lo),lo+np.sqrt(u*(hi-lo)*(mid-lo)),
                     hi-np.sqrt((1-u)*(hi-lo)*(hi-mid)))
        return x.repeat(self.R)[:,None]

    def rand(self,key):
        return self.rng.triangular(*val(key),size=self.shape)

    def phase(self):
        return self.rng.uniform(0,2*np.pi,self.shape)

    def wave(self,t,period):
        # Independent Gaussian coefficients give variance one at any time.
        a,b = self.rng.normal(size=(2,*self.shape))
        w = 2*np.pi*t/period
        return a*np.cos(w)+b*np.sin(w)

    def draw_faults(self):
        b = lambda key:self.build(*val(key))
        self.ea = [b('belt_EA_N') for _ in range(3)]
        self.friction = [b('slide_friction_N') for _ in range(2)]
        self.tooth = [b('belt_tooth_slack_mm') for _ in range(2)]
        self.slack = b('belt_joint_slack_deg')*RAD
        self.nut = b('leadscrew_slack_mm')
        self.E = b('printed_plastic_E_MPa')
        self.ripple = [b('stepper_error_deg')*RAD for _ in range(4)]
        self.load = [b('stepper_load_deg_at_quarter_holding')*RAD/100 for _ in range(4)]
        self.phases = [self.rng.uniform(0,2*np.pi,(self.B,1)).repeat(self.R,0) for _ in range(4)]
        self.cal = b('frame_calibration_error_mm')
        self.lag = [b('paste_lag_'+k+'_s')*(.2+.15*self.rng.normal(size=self.shape))
                    for k in ('start','stop')]
        # Each clearance is fixed on a build; contact re-seats after a lift.
        def seats(count):
            return self.rng.uniform(-.5,.5,(count,self.shape[0],self.line.max()+1))[:,:,self.line]
        play = np.stack([self.build(.05,.125,.2) for _ in range(7)])
        self.w = play[[0,1,2,3,4,5,4,5,6]]*seats(9)
        self.seat = .05*seats(3)
        self.weight = self.rng.uniform(.4,1.,self.shape)*G
        self.arm = self.rng.uniform(-6,6,self.shape)
        self.pull = self.rand('tube_pull_N')
        self.tubephase = self.phase()
        self.slip = self.rand('hand_slip_when_rolled_mm')
        self.width = .5*val('line_width_mm')*val('line_width_variation')*self.wave(self.s,32)
        self.vision = {}
        for mode,xy,z in [('on','closeup_xy_residual_mm','closeup_height_residual_mm'),
                          ('off','hand_outline_error_mm','hand_height_error_mm')]:
            angle = self.phase()+self.p[:,1]/60+self.p[:,0]/50
            amp = self.rand(xy)
            height = self.rand(z)*self.rng.choice([-1,1],size=self.shape)
            self.vision[mode] = (amp*np.cos(angle),amp*np.sin(angle),height)
        self.motion_seed = self.rng.integers(2**32)

    def motion(self,speed):
        self.rng = np.random.default_rng(self.motion_seed)
        t = self.s/speed+self.line*2
        period = self.rng.uniform(5,30,self.shape)
        self.drift = self.project(*(self.wave(t,period)/np.sqrt(3) for _ in range(3)))
        self.tremor = self.project(*(self.wave(t,.11)*.05/np.sqrt(3) for _ in range(3)))

    def project(self,x=0,y=0,z=0,world=False):
        if world:
            c,s = np.cos(self.rad),np.sin(self.rad)
            x,z = c*x-s*z,s*x+c*z
        return np.stack([x*v[:,0]+y*v[:,1]+z*v[:,2] for v in (self.cross,self.along,self.n)],axis=-1)

    def rotate(self,angle):
        return self.project(*roll_delta(self.p,angle))

    def wheels(self,cap=None):
        a,b = 185-self.z,213-self.z
        if cap:
            a,b = np.minimum(a,cap),np.minimum(b,cap)
        return self.project(*wheel_tip(self.w,self.x,a,b),world=True)

    def components(self,speed=SPEED,mass=MASS):
        """Return additive effects. Separate flat bias from changes after rolling."""
        self.motion(speed)
        D = {}
        x,y,z,r = self.x,self.y,self.z,self.rad
        c,s = np.cos(r),np.sin(r)
        P = self.project
        def world(*args):
            return P(*args,world=True)
        def sign(v):
            out = np.sign(np.where(abs(v)<1e-8,0,v))
            for i in range(len(out)):
                if not out[i]:
                    out[i] = out[i-1] if i else 1
            return out
        vx,vy,vz,vr = self.velocity.T
        ax,ay,az,ar = np.clip(self.accel.T*speed**2,-val('accel_mm_s2'),val('accel_mm_s2'))
        # One free path goes directly to a rear motor. The other wraps the
        # front idler and follows the long return. Each loop has constant total length.
        L = 176+237
        ku,kv = [stiffness(e,L-d,L+2*(237+128)+d) for e,d in zip(self.ea,(x+y,y-x))]
        rad = 6.5
        pitch = 8/(2*np.pi)  # assumed 8 mm lead
        ratio = rad/20
        def planar(u,v):
            return world(*coupled(u,v))
        fu,fv = coupled(-sign(vx)*self.friction[0]-ax*mass/1000,
                        -sign(vy)*self.friction[1]-ay*(mass+.6)/1000)
        D['XY stretch'] = planar(fu/ku,fv/kv)
        D['XY teeth'] = planar(-sign(vx+vy)*self.tooth[0]/2,-sign(vx-vy)*self.tooth[1]/2)
        D['Z screw'] = world(0,0,screw_slack(self.nut,sign(vz)))
        D['Roll slack'] = self.rotate(-sign(vr)*self.slack/2)
        def ripple(i,angle):
            return self.ripple[i]*np.sin(angle*200+self.phases[i])
        D['Step ripple'] = (planar(rad*ripple(0,(x+y)/rad),rad*ripple(1,(x-y)/rad))
                            +world(0,0,pitch*ripple(2,z/pitch))+self.rotate(ratio*ripple(3,r/ratio)))
        du,dv,dz,dr = self.load
        # Gravity on the moving syringe/sled; height motor stays on the head.
        D['Motor load'] = (planar(fu*rad**2*du,fv*rad**2*dv)
                           +world(0,0,-.15*(G+az/1000)*pitch**2*dz))
        theta = self.tubephase+2*np.pi*(self.s/speed+2*self.line)/17
        tu,tv = coupled(self.pull*np.cos(theta),self.pull*np.sin(theta))
        D['Tube'] = planar(tu*(1/ku+rad**2*du),tv*(1/kv+rad**2*dv))
        D['Wheels'] = self.wheels()
        # Simply supported 344 mm extrusion, effective I=50% of solid.
        a,h = 172+x,172-x
        Eal = val('aluminium_E_MPa')
        sag = mass*G*a**2*h**2/(3*Eal*(20**4/24)*344)
        twist = mass*G*39*a*h/((Eal/2.66)*(.07*20**4)*344)
        D['Bar flex'] = world(0,twist*(213-z),-sag-66*twist)
        # Weight centred at y=0, nominal COM 8 mm above the axis. Torque is
        # positive for positive world X. Ring rolls freely, drive takes torque.
        tau0 = self.weight*self.arm
        tau = self.weight*(self.arm*c+8*s) - (self.weight/G)*.035**2*ar*RAD*1000
        kr = stiffness(self.ea[2],np.hypot(68.5,13),np.hypot(68.5,13))
        shaft = 35/(79000*np.pi*8**4/32)
        length = np.clip(152-self.p[:,1],0,152)
        soft,stiff = self.bending
        for tag,T,cc,ss in [('flat',tau0,1,0),('rolled',tau,c,s)]:
            D[tag+' roll drive'] = self.rotate(T*(1/(kr*20**2)+shaft+dr*ratio**2))
            D[tag+' print twist'] = self.rotate(torsion(T,length,self.E))
            D[tag+' print sag'] = P(-self.weight*ss*stiff/self.E,0,self.weight*cc*soft/self.E)
        # Extrapolate two bearing planes back to cradle. Reaction changes
        # shaft bending; a free second bearing cannot restrain shaft torsion.
        frac = (self.p[:,1]+118)/270
        for key,span,seat in [('Bearing',12,self.seat[1]),('extra',32,self.seat[2])]:
            drop = self.weight*118/270*14**2*(14+span)/(3*210000*np.pi*8**4/64)
            D[key] = world(0,0,frac*(drop-self.seat[0]+14*(seat-self.seat[0])/span))
        D['Calibration'] = world(self.cal*np.cos(y/90+self.phases[0]),
                                 self.cal*np.sin(y/90+self.phases[0]),0)
        D['Slip'] = P(self.slip*s/np.sin(48*RAD),0,0)
        D['Lag'] = np.zeros_like(D['Wheels'])
        if not self.sweep:
            D['Lag'][...,1] = speed*(self.lag[0]*self.start+self.lag[1]*self.end)
        return D

    def assemble(self,D,cam='on',motion='normal',changes=()):
        on = cam=='on'
        strap = .6 if 'strap' in changes else 1
        seen = on and 'look' in changes
        errors = {k:D[k] for k in ('XY stretch','XY teeth','Z screw','Roll slack',
                                    'Step ripple','Motor load','Tube','Wheels','Bearing','Lag')}
        if 'wheels' in changes:
            errors['Wheels'] = .3*D['Wheels']
        if 'bearing' in changes:
            errors['Bearing'] = D['extra']
        if 'approach' in changes:
            # Optimistic calibrated take-up at every reversal, no friction credit.
            for k in ('XY teeth','Z screw','Roll slack'):
                del errors[k]
        if not on:
            errors.update({k:D[k] for k in ('Calibration','Bar flex')})
        if seen:
            errors.pop('Roll slack',None)
        else:
            for k in ('roll drive','print twist','print sag'):
                errors[k] = D['rolled '+k] - (D['flat '+k] if on else 0)
            errors['Slip'] = strap*D['Slip']
        xy1,xy2,h = self.vision[cam]
        errors['Registration'] = self.project(xy1,xy2,0)
        errors['Height map'] = self.project(0,0,h)
        rms = val('hand_motion_mm')[motion+'_rms']
        errors['Motion'] = strap*(rms*self.drift+self.tremor)
        return errors

    def repeat(self,D,changes=(),reverse=False):
        # Identical toolpath, load and hand fixture. All fixed effects cancel.
        # Remove the small load-dependent part of bearing sag from both trials.
        span = 32 if 'bearing' in changes else 12
        seat = self.seat[2 if 'bearing' in changes else 1]
        seat_shift = (-self.seat[0]+14*(seat-self.seat[0])/span)*(self.p[:,1]+118)/270
        err = D['Tube']+self.project(0,0,seat_shift,world=True)
        err += (.3 if 'wheels' in changes else 1)*D['Wheels']
        diff = err[::2]-err[1::2]
        if reverse:
            # Reverse travel, same accelerations: isolate friction and deadbands.
            x,y = self.x,self.y
            u,v = coupled(*[-np.sign(vel)*f for vel,f in zip(self.velocity.T,self.friction)])
            ku,kv = [stiffness(e,413-d,1143+d) for e,d in zip(self.ea,(x+y,y-x))]
            back = self.project(*coupled(u*(1/ku+6.5**2*self.load[0]),
                                         v*(1/kv+6.5**2*self.load[1])),world=True)
            if 'approach' not in changes:
                back += D['Z screw']+D['XY teeth']+D['Roll slack']
            diff += 2*back[::2]
        return norm(diff)

def edge(e,width):
    # Maximum of the distances to the two corresponding line edges.
    return np.hypot(abs(e[...,0])+abs(width),e[...,1])

def p95(a):
    return float(np.percentile(a,95))

def stats(e,w,nominal=GAP):
    a = edge(e,w)
    med,p = np.percentile(a,[50,95])
    gap = nominal+e[...,2]
    return dict(median_mm=float(med),p95_mm=float(p),worst_mm=float(a.max()),
                touch_pct=float(100*np.mean(gap<=0)),far_pct=float(100*np.mean(gap>2)))

def repeat_stats(m,d,changes=()):
    a = m.repeat(d,changes)
    by_build = np.percentile(a.reshape(m.B,-1),95,axis=1)
    return dict(p95_mm=p95(a),passing_builds=int(sum(by_build<=.5)),
                build_p95_range_mm=[float(by_build.min()),float(by_build.max())],
                reverse_p95_mm=p95(m.repeat(d,changes,True)))

def cases(m,d,changes=()):
    out = {}
    for cam in ('off','on'):
        for motion in ('normal','bad'):
            pieces = m.assemble(d,cam,motion,changes)
            out[cam+'_'+motion] = stats(sum(pieces.values()),m.width,m.gap)
    return out

def bins(m,e):
    def collect(x,bounds):
        out = []
        for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
            keep = (x>=a)&((x<=b) if b==bounds[-1] else (x<b))
            row = dict(range=[a,b],points=int(sum(keep)))
            if keep.any():
                row.update(stats(e[:,keep],m.width[:,keep],m.gap[keep]))
            out.append(row)
        return out
    return dict(roll_deg=collect(m.deg,[-48,-32,-16,-4,4,16,32,48]),
                radius_mm=collect(m.radius,[0,15,25,35,45,55,65,80]))

def ablate(pieces,w):
    e = sum(pieces.values())
    base = p95(edge(e,w))
    rows = {}
    for k,v in {**pieces,'Line width':None}.items():
        disabled = p95(edge(e-v,w) if v is not None else edge(e,0))
        rows[k] = dict(without_mm=disabled,reduction_mm=base-disabled)
    return dict(sorted(rows.items(),key=lambda pair:-pair[1]['reduction_mm']))

def study(size,builds=50,runs=20,seed=SEED,full=True):
    m = Model(size,builds,runs,seed)
    d = m.components()
    out = dict(baseline=cases(m,d),repeat=repeat_stats(m,d),
               points=len(m.p),bar_drop_mm=[float(min(213-m.z)),float(max(213-m.z))])
    if not full:
        # Re-run both the mechanical fix and the full package for convergence.
        tight = repeat_stats(m,d,('wheels',))
        del d
        both = m.components(speed=5,mass=.25)
        out['changes'] = {'wheels':dict(repeat=tight),
                          'all':dict(repeat=repeat_stats(m,both,tuple(CHANGES)))}
        out['combined'] = {k:v for k,v in cases(m,both,tuple(CHANGES)).items() if k.startswith('on')}
        return out
    def assess(data,changes):
        lo,hi = np.sum([CHANGES[k] for k in changes],axis=0)
        return dict(cost_USD=[int(lo),int(hi)],repeat=repeat_stats(m,data,changes),
                    **{k:v['p95_mm'] for k,v in cases(m,data,changes).items() if k.startswith('on')})
    out['changes'] = {k:assess(d,[k]) for k in CHANGES if k not in ('slow','light')}
    out['bins'] = {}
    out['causes'] = {}
    for cam in ('on','off'):
        for motion in ('normal','bad'):
            label = cam+'_'+motion
            pieces = m.assemble(d,cam,motion)
            out['bins'][label] = bins(m,sum(pieces.values()))
            out['causes'][label] = ablate(pieces,m.width)
    e = sum(m.assemble(d).values())
    out['sensitivity'] = {}
    out['individual_3d_p95_mm'] = {k:p95(norm(v)) for k,v in d.items()}
    out['individual_3d_p95_mm']['roll slack at maximum radius bound'] = float(.5*RAD*.5*m.radius.max())
    out['sensitivity']['flat_bias_already_seen_by_phone'] = stats(
        sum(m.assemble(d,'off').values()) - d['flat print sag'] - d['flat print twist']
        - d['flat roll drive'],m.width,m.gap)
    out['sensitivity']['look_at_largest_roll'] = {}
    for changes in ((),('look',)):
        actual = sum(m.assemble(d,changes=changes).values())
        mask = abs(m.deg)>=30
        out['sensitivity']['look_at_largest_roll']['after' if changes else 'before'] = stats(
            actual[:,mask],m.width[:,mask],m.gap[mask])
    def sensitivity(label,wheels):
        alt = dict(d,Wheels=wheels)
        out['sensitivity'][label] = dict(repeat_mm=p95(m.repeat(alt)),
                                           edge_mm=p95(edge(e-d['Wheels']+wheels,m.width)))
    sensitivity('135 mm cap',m.wheels(135))
    sensitivity('play interpreted as plus or minus',2*d['Wheels'])
    sensitivity('fully seated on same faces',0*d['Wheels'])
    save = m.w
    m.w = save.copy()
    m.w[6:] = 0
    sensitivity('no axial head play',m.wheels())
    m.w = save
    out['sensitivity']['start take-up only_mm'] = p95(edge(
        e-m.start[:,None]*(d['XY teeth']+d['Roll slack']+d['Z screw']),m.width))
    tilted = m.assemble(d,'off')
    out['sensitivity']['ignore print bending phone'] = stats(sum(tilted.values())-tilted['print sag'],m.width,m.gap)
    out['sensitivity']['per axis motion_mm'] = p95(edge(e+(.3*np.sqrt(3)-.3)*m.drift,m.width))
    out['sensitivity']['interior_only_mm'] = p95(edge(e,m.width)[:,~(m.start|m.end)])
    out['sensitivity']['endpoints_only_mm'] = p95(edge(e,m.width)[:,m.start|m.end])
    out['sensitivity']['static_mass'] = {}
    for kg in (.4,1.):
        load = kg*G/m.weight[...,None]
        loaded = sum(v*load if k in ('print sag','print twist','roll drive') else v
                     for k,v in tilted.items())
        out['sensitivity']['static_mass'][str(kg)] = stats(loaded,m.width,m.gap)
    del tilted, pieces
    light = m.components(mass=.25)
    out['changes']['light'] = assess(light,['light'])
    del light
    slow = m.components(speed=5)
    out['changes']['slow'] = assess(slow,['slow'])
    del slow
    both = m.components(speed=5,mass=.25)
    out['changes']['all'] = assess(both,tuple(CHANGES))
    out['combined'] = {k:v for k,v in cases(m,both,tuple(CHANGES)).items() if k.startswith('on')}
    out['combined_causes'] = ablate(m.assemble(both,changes=tuple(CHANGES)),m.width)
    return out

def sweep(size):
    m = Model(size,sweep=True)
    d = m.components()
    out = {}
    for cam in ('off','on'):
        for motion in ('normal','bad'):
            e = sum(m.assemble(d,cam,motion).values())
            out[cam+'_'+motion] = {str(angle):stats(e[:,m.line==i],m.width[:,m.line==i])
                                   for i,angle in enumerate(range(-48,49,8))}
    return out

def move_time(length,v):
    a = val('accel_mm_s2')
    return length/v+v/a if length>=v*v/a else 2*np.sqrt(length/a)

def timing(speed):
    # 200 lines of 20 mm. One lift/lower and traverse per transition.
    draw = 200*move_time(20,speed)
    travel = 199*move_time(10,50)
    lifts = 398*move_time(3,15)
    rolls = 60*2
    ml = 4000*val('line_width_mm')*.6/1000
    return dict(draw_s=draw,travel_s=travel,lift_s=lifts,roll_s=rolls,
                total_min=(draw+travel+lifts+rolls)/60,paste_ml=ml,refills=int(np.ceil(ml/10)-1))

def drift_study():
    m = Model('medium')
    out = {}
    for v in (5,10,20):
        info = timing(v)
        d = m.components(speed=v)
        e = sum(m.assemble(d).values())
        # Uniform elapsed-time samples of a representative back/finger point.
        # In-plane Brownian marginal conditional on elapsed time since last look.
        keep = (m.line==0)|(m.line==2)
        e,w = e[:,keep],m.width[:,keep]
        info['no_extra_drift_mm'] = p95(edge(e,w))
        rng = np.random.default_rng(SEED+73)
        times = rng.uniform(0,info['total_min'],size=w.shape)
        noise = rng.normal(size=(*w.shape,2))/np.sqrt(2)
        info['interval_min'] = {}
        for interval in (1,5,15):
            age = times%interval
            shift = noise*(.3*np.sqrt(age))[...,None]
            shift *= np.minimum(1,3/np.maximum(norm(shift),1e-12))[...,None]
            actual = p95(edge(e[...,:2]+shift,w))
            info['interval_min'][interval] = dict(edge_mm=actual,increase_mm=actual-info['no_extra_drift_mm'],
                drift_rms_mm=float(np.sqrt(np.mean(norm(shift)**2))),drift_p95_mm=p95(norm(shift)),
                peak_uncapped_rms_mm=.3*np.sqrt(min(interval,info['total_min'])))
        out[v] = info
    return out

def stability(base):
    """Check population estimates separately from extremes and rare-event tails."""
    out = {}
    for label,B,R,seed in [('double_builds',100,20,SEED),('double_drawings',50,40,SEED),
                           ('other_seed',50,20,92417)]:
        comparisons = {}
        for size in SIZES:
            alt = study(size,B,R,seed,False)
            def compare(name,value,ref,primary):
                relative = abs(value/ref-1)*100 if ref else (0 if not value else None)
                comparisons[size+'/'+name] = dict(primary=primary,original=ref,rerun=value,
                      change_pct=relative,within_5_pct=relative is not None and relative<=5)
            for case,row in alt['baseline'].items():
                for k,v in row.items():
                    compare(case+'/'+k,v,base[size]['baseline'][case][k],k in ('median_mm','p95_mm'))
            compare('repeat',alt['repeat']['p95_mm'],base[size]['repeat']['p95_mm'],True)
            for fix in ('wheels','all'):
                compare(fix+'/repeat',alt['changes'][fix]['repeat']['p95_mm'],
                        base[size]['changes'][fix]['repeat']['p95_mm'],True)
            for case,row in alt['combined'].items():
                compare('all/'+case+'/p95_mm',row['p95_mm'],base[size]['combined'][case]['p95_mm'],True)
        failed = [k for k,v in comparisons.items() if not v['within_5_pct']]
        out[label] = dict(builds=B,drawings=R,seed=seed,failed=failed,
            primary_failed=[k for k in failed if comparisons[k]['primary']],values=comparisons)
    return out

def chart(result):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MultipleLocator
    r = result['medium']
    base = r['baseline']['on_normal']['p95_mm']
    final = r['changes']['all']['on_normal']
    navy,teal,gray = '#18334A','#087D73','#546879'
    fig,(left,right) = plt.subplots(1,2,figsize=(13,7.7),dpi=160)
    fig.subplots_adjust(left=.167,right=.955,top=.78,bottom=.16,wspace=.66)
    fig.text(.037,.92,'Wheel play dominates the baseline error',size=21,weight='bold',color=navy)
    fig.text(.038,.867,'Machine A    /    Medium hand    /    Close-up correction    /    Normal movement    /    50 builds × 20 drawings',
             size=11,color=gray)
    def panel(ax,title,labels):
        ax.set_title(title,loc='left',fontsize=12.5,fontweight='bold',color=navy,pad=19)
        ax.spines[:].set_visible(False)
        ax.set_yticks(np.arange(len(labels)),labels,color=navy,fontsize=10.5)
        ax.set_ylim(len(labels)-.45,-.55)
        ax.tick_params(axis='both',length=0,pad=7)
        ax.tick_params(axis='x',colors=gray)
        ax.grid(axis='x',color='#E3EAED',lw=.8)
        ax.set_axisbelow(True)
    keys = list(r['causes']['on_normal'])[:10]
    panel(left,'Reduction when one cause is removed',keys)
    for i,(rows,col,label) in enumerate([(r['causes']['on_normal'],navy,'Before changes'),
                                        (r['combined_causes'],teal,'After all changes')]):
        vals = [rows.get(k,{}).get('reduction_mm',0) for k in keys]
        left.barh(np.arange(len(keys))+(i-.5)*.36,vals,height=.32,color=col,label=label)
    left.set_xlim(0,.46)
    left.xaxis.set_major_locator(MultipleLocator(.1))
    left.set_xlabel('Decrease in 95th percentile edge error (mm)',labelpad=10,color=gray)
    left.legend(loc='center right',frameon=False,labelcolor=navy,fontsize=10)
    names = ['Baseline','Tighter wheels','Draw at 5 mm/s','Strap and peg','Look after roll',
             'Take up slack','Lighter head','Extra bearing','All changes']
    panel(right,'95th percentile edge error',names)
    vals = [base]+[r['changes'][k]['on_normal'] for k in
                   ('wheels','slow','strap','look','approach','light','bearing','all')]
    for i,v in enumerate(vals):
        color = navy if i==0 else teal if i==8 else '#7193A7'
        right.barh(i,v,height=.55,color=color)
        right.text(v+.025,i,f'{v:.3f}',va='center',size=10,color=navy)
    right.set_xlim(0,1.47)
    right.xaxis.set_major_locator(MultipleLocator(.3))
    right.set_xlabel('Edge error (mm)   ·   Lower is better',labelpad=10,color=gray)
    fig.text(.038,.036,f'Calculated from assumed faults. The ten largest baseline effects are shown. Reductions do not add. '
             f'All changes cut edge error by {100*(1-final/base):.0f}%.',color=gray,size=10)
    fig.savefig(HERE/'chart.png',facecolor='white')
    plt.close(fig)

def main():
    results = {size:study(size) for size in SIZES}
    results['roll_sweep'] = {s:sweep(s) for s in SIZES}
    results['bridal'] = drift_study()
    results['stability'] = stability(results)
    results['method'] = dict(
        provenance='Simulation outputs calculated. Inputs retain src from params.json. All other modelling choices assumed.',
        builds=50,drawings_each=20,seed=SEED,hand_sizes='Paired draws across sizes and changes',
        sampling='Equal weight for 128 pen-down path points, including 62 check midpoints. Lag only at eight ends. Gap relative to local tangent plane at 1 mm standoff or 1.1 mm at check midpoints.',
        repeat='3D Euclidean distance, disjoint pairs of drawings on fixed load and path, ten pairs per build. Reverse stress reverses friction and slack signs.',
        roll_sweep='Separate middle finger interior tracks, 12 points per angle, no endpoints. Kinematic limits checked, not collision tested.',
        bins='Lower inclusive, upper exclusive except final bin. Empty bins have no estimates. Radius of nominal tip about y axis at z=13.5.',
        costs='USD incremental parts only. Wheel and strap from brief, remote motor and extra bearing ranges assumed. No labour.',
        mechanisms='Full wheel clearance triangular 0.05/0.125/0.20 mm. Uniform reseating per line, independent axial and radial. Printed plate simply supported -118..152, weight at y=0. COM x uniform +/-6 mm, z 8 above axis. Steel shaft G 79 GPa, E 210 GPa. Bearing planes at 166/178 or 166/198, 0.05 mm total play.',
        correction='Close-up replaces map, calibration, bar bias and flat roll/print deflection. Second look removes incremental roll bias, slack and slip, retaining one vision residual. Approach assumes calibrated take-up on each reversal.',
        motion='Independent isotropic 3D Gaussian sinusoids, vector RMS; 5–30 s plus 0.05 mm RMS tremor. Slip signed with sine of roll, common direction, random magnitude.',
        bridal='Representative corrected back and index points, normal movement. Elapsed times sampled uniformly. Extra in-plane drift resets on scheduled absolute registrations, separate from roll settling. 200 strokes, 199 traverses, 398 vertical moves. No purge, dwell or roll transit beyond 2 s allowance.',
        verification='test_adeep.py checks analytical cases and primary stability. Worst, touch and far comparisons also reported, including failures.',
        inputs={k:v for k,v in PARAM.items() if not k.startswith(('so101','smart_servo','hobby_servo','_'))})
    chart(results)
    (HERE/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    for k,v in results['stability'].items():
        print(k,'primary failures',v['primary_failed'],'all failures',len(v['failed']))

if __name__=='__main__':
    main()
