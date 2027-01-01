"""A2 CAD precision study. Run with python prec3.py, then python -m unittest -v test_prec3.
Units mm, N, seconds, radians unless labelled. Read-only dependencies from the supplied studies.
"""
import os
import sys
from pathlib import Path
import importlib.util
import json
import hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key] = '1'
os.environ.setdefault('MPLCONFIGDIR', str(HERE/'.mpl'))
import a2
import numpy as np
import prec2 as old
from prec2 import A, F, V, RAD, add, scale, world, roll, rotate, stop_delta, MOTION, BUILDS, SEED

# Use the same circular Herschel-Bulkley law and storage quadrature as the flow study.
spec = importlib.util.spec_from_file_location('flow_reference', HERE.parent/'detail/detail.py')
flow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flow)
MASS = [.75,.90,1.05]
SLIDE = [.005,.015,.030]
WHEEL = [.015,.03,.06]
BALL = [.01,.03,.06]
VALVES = (15,30,50)
SPEED = 6
Q = flow.rate(.5,SPEED)
PLATE = 27.
RUNS = 64
ALT = 91427
LIMITS = {'0.4':.15,'0.6':.20}
SCENES = [(s,f) for f in (False,True) for s in A.SIZES]
PIVOT_SPAN = 12.
ACC = V('accel_mm_s2')

def path(size,front):
    # prec2.surface already applies A2's finger fan. Avoid applying it twice.
    setter = a2.core.setsize
    try:
        a2.core.setsize = a2._set
        return old.Path(size,front,True)
    finally:
        a2.core.setsize = setter

def hydraulic(hb, lengths=(*VALVES,60,500), steps=100, tube_compliance=.10):
    """Batch one or more paste triples. S(q) includes all of the taper and L mm of tube.
    Volume in mm^3 = uL. A rigid filled barrel adds pressure but no storage.
    """
    f = np.unique(np.r_[np.linspace(0,.1,steps+1)**2/.1, np.linspace(.1,.9,steps+1),
                        np.linspace(.9,1,steps+1)])
    h = flow.hydraulics(.5,Q*f,tuple(np.asarray(v)[...,None] for v in hb))
    out = {}
    for length in lengths:
        tube = h['tube']*length/60
        vol = np.pi*length*(h['tip']+tube/2)*tube_compliance/1e6 + h['tip_pv']*.01/1e6
        pressure = h['tip']+tube
        total = pressure+h['barrel']
        mid = (f[1:]+f[:-1])/2
        dt = np.diff(vol,axis=-1)/Q
        warm = (dt[...,mid<.9]/(1-mid[mid<.9])).sum(-1)
        stop = (dt[...,mid>.1]/mid[mid>.1]).sum(-1)
        tail = vol[...,-1]-vol[...,0]
        out[length] = dict(start90_s=warm,stop10_s=stop,cold90_s=warm+vol[...,0]/Q,
            tail_uL=tail,tail_mm=tail*SPEED/Q,stored_uL=vol[...,-1],yield_stored_uL=vol[...,0],
            valve_kPa=pressure[...,-1]/1000,pump_kPa=total[...,-1]/1000,
            plunger_with_drag_N=total[...,-1]*flow.AREA/1e6+flow.SEAL)
    return out

def flow_study():
    hb = dict(zip(('low','mode','high'),flow.HB))
    hb.update(yield30=(30,30,.4),yield200=(200,30,.4))
    tab = {name:hydraulic(v,steps=240) for name,v in hb.items()}
    for cases in tab.values():
        for rec in cases.values():
            rec['extra_vs_15'] = {k:rec[k]-cases[15][k] for k in
                                  ('start90_s','stop10_s','tail_uL','tail_mm')}
    return dict(rate_uL_s=Q,paste_y_K_n=hb,by_tube_mm=tab,
        stiffness_sensitivity={str(c):hydraulic(flow.HB[1],tube_compliance=c) for c in (.01,1.)},
        old_half_taper=flow.transient(.5,6,flow.HB[1])[0]['primed_valve'],
        notes=['Primed restart from yield to 90%, closure to 10%. Cold starts from zero pressure.',
               'Tail is stored volume above yield. Length assumes uniform full bead area, not a measured string.',
               '500 mm is total feed. With a primed local pinch only the downstream length discharges.',
               'Lumped quasi-steady flow. Air-free, no slip, pinch displacement, leakage, paste compression or thixotropy.'])

@lru_cache(None)
def bank(seed):
    b = old.build_bank(seed)
    rng = np.random.default_rng([seed,319])
    def strat(triple):
        u = (rng.permutation(BUILDS)+rng.random(BUILDS))/BUILDS
        return flow.triangular(u,*triple)
    for key,triple,n in [('mass',MASS,1),('wheel',WHEEL,12),('slide',SLIDE,1),('pivot',BALL,2)]:
        b[key] = [strat(triple) for _ in range(n)]
    hb = np.array([strat(t) for t in zip(*flow.HB)])
    b['hb'] = hb
    # Persistent paste/batch properties, as for the original lag means.
    for length in VALVES: b['delay'+str(length)] = []
    for start in range(0,BUILDS,10):
        table = hydraulic(hb[:,start:start+10],VALVES,steps=60)
        for length in VALVES:
            b['delay'+str(length)].append([table[length][k] for k in ('start90_s','stop10_s')])
    for length in VALVES:
        k = 'delay'+str(length)
        b[k] = np.concatenate(b[k],axis=1)
    return b

def moments(p,mass,fx,fy):
    # New assembly COM 45 mm forward. Only the .15 kg leaning subset moves off centre.
    g = mass*9.81
    lean = -.15*9.81*20*np.sin(p.t)
    pull = V('tube_pull_N')[-1]
    feed = p.wz+84*np.cos(p.t)
    beam = pull*abs(185-feed)
    head = pull*abs(213+20.4-feed)
    return [(45*g,56*fy+beam),(g*p.x+lean,54*fx+beam),
            (lean,7.6*fx+head),(45*g,head),(0,12.75*fx+pull*np.hypot(66,22*np.sin(p.t)))]

def wheel_modes(radial,axial,rail_x):
    # Each rail has two y stations, with opposed top/bottom contacts at each.
    # Fit the rigid vertical plane. Axial head offsets fit a plane in x,z.
    a,b,c,d,l,r = (radial[::2]+radial[1::2])/2
    tl,bl,tr,br = axial
    # Beam roll is constrained by both the vertical and lateral contact planes.
    z_diff = (a+b-c-d)/2
    x_diff = (rail_x[::2]-rail_x[1::2]).mean(0)
    beam_roll = 408*(408*z_diff+40.8*x_diff)/(408**2+40.8**2)
    shift = rail_x.mean(0)
    yaw = (rail_x[[0,1,4,5]]-rail_x[[2,3,6,7]]).mean(0)
    return ((a+b+c+d)/4,(b+d-a-c)/2,beam_roll,(l+r)/2,
            l-r,(tl+tr)/2,(bl+br-tl-tr)/2,(tr+br-tl-bl)/2,shift,yaw)

def wheel_move(x,dx,z,common,pitch,roll_,lift,tilt,axial,hp,yaw,rail_shift=0,rail_yaw=0):
    # 24 mm OD, 40.8 mm vertical centre spacing. Rail centre z=185, beam z=213.
    pitch,roll_,tilt,hp,yaw = pitch/80,roll_/408,tilt/68,hp/40.8,yaw/68
    return (-(185-z)*roll_-(233.4-z)*tilt+66*yaw+rail_shift+66*rail_yaw/80,
            (185-z)*pitch+axial+(233.4-z)*hp+dx*yaw+x*rail_yaw/80,
            common-x*roll_-66*(pitch+hp)+lift-dx*tilt)

def slide_move(down,dx,lower_x,upper_x,lower_y,upper_y):
    # Distances measured from block centre. Rotation cross (dx,0,-down).
    return ((lower_x+upper_x)/2+down*(lower_x-upper_x)/35,
            (lower_y+upper_y)/2+down*(lower_y-upper_y)/35,dx*(lower_x-upper_x)/35)

def pivot_move(down,dx,x1,x2,z1,z2,span=PIVOT_SPAN):
    # MR115 pair along Y. Rotation about Y is fixed by the hard stop.
    return ((x1+x2)/2,(down*(z2-z1)-dx*(x2-x1))/span,(z1+z2)/2)

def slide_ranges():
    return {str(d):dict(tilt_mm=[c*d/35 for c in SLIDE],
             one_sided_direct_plus_tilt_mm=[c*(.5+d/35) for c in SLIDE],
             full_direct_plus_tilt_mm=[c*(1+d/35) for c in SLIDE],
             independent_end_rms_mm=[c*np.sqrt((.5+d/35)**2+(.5-d/35)**2)/np.sqrt(12) for c in SLIDE])
            for d in (60,105,150)}

def roll_correction(m,ratio):
    """Replace prec2's implicit radius ratio with tooth counts, also in elastic terms."""
    p = m.p
    r = p.r
    ar = np.clip(p.acc[:,3]*SPEED**2,-ACC,ACC)
    torque = m.weight*(m.arm*(np.cos(r)-1)+8*np.sin(r)-.035**2*ar*1000/9.81)
    def angle(k):
        radius = 6.5*k
        length = np.hypot(68.5,radius-6.5 if k in (2,3) else 13.)
        belt = A.stiffness(m.ea[2],length,length)
        return (torque*(1/(belt*radius**2)+m.load[3]/k**2)
                +m.ripple[3]*np.sin(200*r*k+m.phase[3])/k)
    return p.project(roll(p.skin,angle(ratio)-angle(20/6.5)))

def acceleration(p):
    # Retain geometric curvature, include 30 ms tangential start and stop ramps.
    a = np.clip(p.acc[:,:2]*SPEED**2,-ACC,ACC)
    v = p.vel[:,:2]
    a[p.ends] = (p.start.astype(int)-p.end.astype(int))[p.ends,None]*ACC*(
        v[p.ends]/np.maximum(np.linalg.norm(v[p.ends],axis=1,keepdims=True),1e-12))
    return a.T

def deflect(p,m,fx,fy,plate=True):
    u,v = A.coupled(fx,fy)
    du,dv = [f*(1/A.stiffness(e,441-q,1227+q)+6.5**2*d)
             for f,e,d,q in zip((u,v),m.ea,m.load,(p.x+p.y,p.y-p.x))]
    x,y = A.coupled(du,dv)
    if plate: x,y = x+fx/PLATE,y+fy/PLATE
    return world(p,x,y)

def pull_at(m,seconds):
    p = m.p
    a = m.phase_t+2*np.pi*(p.s/SPEED+2*p.line+seconds)/17
    return m.pull*np.cos(a),m.pull*np.sin(a)

def swap(x):
    # Next independent seat or registration on the same machine, never cross builds.
    return x[np.arange(len(x))^1]

class Batch(old.Batch):
    def seats(self):
        p = self.p
        samples = self.rng(40).uniform(-.5,.5,(32,len(self.weight),len(old.NAMES)))
        c = self.wheel
        modes = wheel_modes(c*samples[:12],c[8:]*samples[12:16],c[:8]*samples[24:])
        beam,head = c[:8].mean(0),c[8:].mean(0)
        pairs = moments(p,self.mass[0],*self.fr)
        masks = [F.held(g,q) for g,q in pairs]
        locks = [True,*masks[:2],True,masks[2],False,*masks[3:],False,False]
        stops = [-beam/2,beam,np.sign(pairs[1][0])*beam,-head/2,
                 np.sign(pairs[2][0])*head,0,head,head,0,0]
        scatter,bias = zip(*(F.contact(v[:,p.line],s,l) for v,s,l in zip(modes,stops,locks)))
        sx = self.slide[0]*samples[16:20]
        x1,x2,z1,z2 = samples[20:24]*self.pivot[[0,1,0,1]]
        # Direct vertical compression seats. Rocking about X may unload one
        # bearing: compare gravity about the opposite contact to the hose moment.
        seated = F.held(.15*9.81*PIVOT_SPAN/2,V('tube_pull_N')[-1]*22*abs(np.cos(p.t)))
        common_z = .1*(z1+z2)/2
        rock = (z2-z1)[:,p.line]/2*np.where(seated,.1,1.)
        zmid = common_z[:,p.line]
        def at(gap):
            dx = p.dx-gap*np.sin(p.t)
            z = p.wz-gap*np.cos(p.t)
            geom = (p.x+dx,dx,z)
            w = wheel_move(*geom,*scatter)
            face = wheel_move(*geom,*bias)
            wheel = tuple(a+b-b[:,:1] for a,b in zip(w,face))
            down = np.clip(150-p.wz,60,150)+gap*np.cos(p.t)
            slide = slide_move(down,dx,*(v[:,p.line] for v in sx))
            arm = (62+gap)*np.cos(p.t)
            pivot = pivot_move(arm,dx,x1[:,p.line],x2[:,p.line],zmid-rock,zmid+rock)
            face_y = seated*arm*(self.pivot[0]-self.pivot[1])/(2*PIVOT_SPAN)
            pivot = add(pivot,(0,face_y-face_y[:,:1],0))
            return [world(p,*v) for v in (wheel,slide,pivot)]
        return at(0),[p.project(v) for v in at(p.gap)],masks

    def lag(self,length,retune=True):
        timing = self.pinch.copy()
        if length: timing += getattr(self,'delay'+str(length))
        shift = old.lag(timing,self.lag_noise,SPEED)
        if not retune: shift += .8*SPEED*(timing-self.pinch)
        return shift[0]*self.p.start+shift[1]*self.p.end

def drift_at(t,period,a,b):
    angle = 2*np.pi*t/period
    return a*np.cos(angle)+b*np.sin(angle)

def observations(m):
    """Each line is a sample of a repeating 60 s window, same age for its neighbour.
    Uniform placement conditional on the whole stroke fitting between scans.
    """
    p = m.p
    t = p.s/SPEED+2*p.line
    duration = t[p.end]-t[p.start]
    age0 = m.rng(71).random((len(m.weight),len(duration)))*(60-duration)
    anchor = (t[p.start]-age0)[:,p.line]
    rng = m.rng(1)
    ab = rng.normal(size=(3,2,*m.shape))
    trem = rng.normal(size=(2,3,*m.shape))
    def project(v): return scale(p.project(v),(not m.zero)/np.sqrt(3))
    def both(delta):
        now = t+delta
        axes = [old.smooth_drift(now,m.period,a,b) for a,b in ab]
        live = project([v[1] for v in axes])
        scan = project([v[0]-drift_at(anchor+delta,m.period,a,b) for (a,b),v in zip(ab,axes)])
        tremor = scale(project(drift_at(now,.11,*trem)),.05)
        if delta:
            # No shared frames 60 s apart. Only pointwise cross-track variance is needed.
            noise = p.project(m.noise*m.rng(72).normal(size=(3,len(m.weight),len(t)))/np.sqrt(5))
        else:
            noise = p.project([m.noise*old.filtered_noise(m.rng(k+2).normal(
                size=(len(m.weight),int(10*t[-1])+10)),t) for k in range(3)])
        return dict(live=(live,add(tremor,noise)),scan60=(scan,tremor))
    return both(0),both(60)

def neighbor_ripple(m,pitch):
    # Translate the local patch laterally in the hand frame. Same surface normal,
    # stop, roll and travel direction, new X,Y,Z motor phases.
    p = m.p
    x,y,z = p.side.T*pitch
    x,z = rotate(x,z,p.r)
    delta = []
    lead = 8/(2*np.pi)
    for j,(q,d,r) in enumerate([(p.x+p.y,x+y,6.5),(p.x-p.y,x-y,6.5),(p.lift,z,lead)]):
        phase = 200*q/r+m.phase[j]
        delta.append(r*m.ripple[j]*(np.sin(phase+200*d/r)-np.sin(phase)))
    return p.project(world(p,*A.coupled(*delta[:2]),delta[2]))[0]

class Pool(old.Pool):
    def __init__(self):
        super().__init__()
        self.pairs = {}
        self.sensitivity = {}

    def difference(self,key,d):
        s = self.pairs.setdefault(key,np.zeros(3))
        s += [d.size,d.sum(),np.sum(d*d)]

    def vary(self,label,values):
        self.sensitivity.setdefault(label,np.zeros(3))[:] += [values.size,values.sum(),np.sum(values**2)]

    def summary(self):
        out = super().summary()
        for label,(n,s,ss) in self.sensitivity.items():
            out.setdefault('sensitivity',{})[label+'_sigma_mm'] = np.sqrt(max(0,(ss-s*s/n)/(n-1)))
        for (rev,tracking,mode,gap),(n,s,sq) in self.pairs.items():
            row = out['cases'][rev][tracking][mode]
            sd = float(np.sqrt(max(0,(sq-s*s/n)/(n-1))))
            row.setdefault('neighbors',{})[gap] = dict(sigma_mm=sd,mean_mm=s/n,limit_mm=LIMITS[gap],
                 passes=sd<=LIMITS[gap],samples=int(n))
        return out

def evaluate(m,pool):
    p = m.p
    tube,parts = m.drives(SPEED)
    wheel_tip,wheel,locks = m.wheels()
    new_tip,new_seat,held = m.seats()
    for key,mask in [('before',locks),('after',held)]:
        pool.held.setdefault(key,[]).append([np.mean(x) for x in mask])
    br = m.bearings()
    stop = world(p,*stop_delta(p.t,m.stopangle))
    contact = add(p.project(br),p.project(world(p,*stop_delta(p.t,m.stopangle,62+p.gap))))
    slip = p.project((.6*m.slip*np.sin(p.r)/np.sin(48*RAD),0,0))
    register = add(m.xy,m.height)
    fixed = add(parts['drive'],parts['steps'],parts['cradle'],slip,register)
    # One-sided spring take-up, so backlash terms from drives() do not enter.
    obs,obs2 = observations(m)
    ripples = {gap:neighbor_ripple(m,.5+float(gap)) for gap in LIMITS}
    legacy = add(fixed,contact,wheel,parts['tube'],(0,m.lag(0)),obs['live'][1])
    for mode,rms in MOTION.items():
        pool.draw(('control',mode),add(legacy,scale(obs['live'][0],.6*rms)),m.width,p.ends)

    # Remove old head inertia, retain beam inertia and belt/friction faults.
    acc0 = np.clip(p.acc[:,:2].T*SPEED**2,-ACC,ACC)
    acc = acceleration(p)
    old_mass = V('head_mass_kg')['A']*(not m.zero)
    for rev,ratio,length in [('before',2,0),('after',3,50)]:
        new = rev=='after'
        mass = m.mass[0] if new else old_mass
        # The head plate carries head inertia and hose pull. Carriage drag
        # and the extra 0.6 kg of beam load act upstream of the plate.
        beam = .6*(not m.zero)
        change = [(a0*(old_mass+b)-a*(mass+b))/1000 for a0,a,b in zip(acc0,acc,(0,beam))]
        inertia = deflect(p,m,*change,plate=False)
        if new:
            inertia = add(inertia,world(p,*[-a*mass/(1000*PLATE) for a in acc]))
        tube0 = deflect(p,m,*pull_at(m,0),new) if new else tube
        tube1 = deflect(p,m,*pull_at(m,60),new)
        seats = add(contact,*new_seat) if new else add(contact,wheel)
        full_tip = [br,stop,tube0]+(new_tip if new else [wheel_tip])
        pool.repeat(rev,full_tip,m.count)
        base = add(fixed,seats,p.project(tube0),p.project(inertia),roll_correction(m,ratio))
        # Fixed build offsets, weight, roll, smooth slip and static sag are common.
        # Reseat per line, rotate tube pull over 60 s, keep the same drift process.
        mech_diff = swap(seats[0])-seats[0]+p.project(add(tube1,scale(tube0,-1)))[0]
        timing = m.lag(length)
        for tracking,(drift,random) in obs.items():
            drift2,random2 = obs2[tracking]
            delta = mech_diff+random2[0]-random[0]
            if tracking=='scan60':
                delta = delta+swap(register[0])-register[0]
            for mode,rms in MOTION.items():
                key = (rev,tracking,mode)
                noflow = add(base,random,scale(drift,.6*rms))
                e = add(noflow,(0,timing))
                pool.draw(('cases',*key),e,m.width,p.ends)
                fine = old.edge(*e,m.width*.5)
                pool.record(('cases',*key,'fine_edge_p95_mm'),fine)
                pool.record(('cases',*key,'fine_ends_p95_mm'),fine[:,p.ends])
                diff = delta+.6*rms*(drift2[0]-drift[0])
                for gap,ripple in ripples.items():
                    pool.difference((*key,gap),diff+ripple)
                if new and tracking=='live':
                    # Timing does not move the transverse centreline. Probe uncertainty
                    # in the angular clearance of the two MR115 seats and in hand slip.
                    pivot_y = p.project(world(p,0,new_tip[2][1]*(62+p.gap)/62,0))[0]
                    paired_y = swap(pivot_y)-pivot_y
                    for span in (8,16):
                        pool.vary(f'{mode}_gap06_span{span}',diff+ripples['0.6']+(PIVOT_SPAN/span-1)*paired_y)
                    pool.vary(f'{mode}_gap06_fresh_slip',diff+ripples['0.6']+swap(slip[0])-slip[0])
                if new:
                    for label,L,tune in [('15',15,True),('30',30,True),('50_old_tune',50,False)]:
                        alt = add(noflow,(0,m.lag(L,tune)))
                        edge = old.edge(*alt,m.width)
                        pool.record(('valves',label,tracking,mode,'edge_p95_mm'),edge)
                        pool.record(('valves',label,tracking,mode,'ends_p95_mm'),edge[:,p.ends])
                    if mode=='normal' and tracking=='live':
                        # Sensitivity to assumed bearing fit and lever, camera and motion correlations.
                        for label,part in [('slide',new_seat[1]),('pivot',new_seat[2])]:
                            pool.record(('sensitivity',label+'_side_p95_mm'),abs(part[0]))
                            pool.record(('sensitivity','without_'+label+'_edge_p95_mm'),
                                        old.edge(*add(e,scale(part,-1)),m.width))
                        pool.record(('sensitivity','residual_lag_p95_mm'),abs(timing[:,p.ends]))

def study(job):
    size,front,runs,seed = job
    p = path(size,front)
    pool = Pool()
    for i in range(0,BUILDS,10):
        evaluate(Batch(p,bank(seed),i,10,runs,seed),pool)
    result = pool.summary()
    result['geometry'] = p.info
    result['slide_lever_mm'] = [float(f(np.clip(150-p.wz,60,150))) for f in (min,max)]
    return result

def flat(block):
    def values(prefix,node):
        for k,v in node.items():
            if isinstance(v,dict):
                yield from values(prefix+'/'+k,v)
            elif k.endswith(('p95_mm','median_mm','sigma_mm')) or k=='passing':
                yield prefix+'/'+k,v
    for scene,record in block.items():
        for group in ('control','repeat','cases','valves','sensitivity'):
            yield from values(scene+'/'+group,record[group])

def compare(block,other):
    a,b = dict(flat(block)),dict(flat(other))
    assert a.keys()==b.keys()
    rows = {k:[x,b[k],100*abs(x-b[k])/x if x else (0 if b[k]==0 else None)] for k,x in a.items()}
    flips = [k for k,(x,y,_) in rows.items() if '/neighbors/' in k and
             (x<=LIMITS[k.split('/')[-2]])!=(y<=LIMITS[k.split('/')[-2]])]
    return dict(limit_crossings=flips,values_base_rerun_pct=rows,failed=[k for k,(x,y,_) in rows.items() if abs(x-y)>.05*x],
                max_pct=max(x[2] for x in rows.values() if x[2] is not None))

def torque(mass,friction,pull,accel=ACC):
    # Conservative simultaneous X and Y acceleration, with full hose pull on
    # each. Work conjugate motor forces. Add assumed rotor inertia at shaft.
    fx,fy = [friction+pull+kg*accel/1000 for kg in (mass,mass+.6)]
    rotor = 5e-6*2*accel/6.5
    return max(map(abs,A.coupled(fx,fy)))*.0065+rotor

def modes(mass,ea,load,x,y,plate=PLATE):
    # Compliance = H diag(C_u,C_v) H^T + I/k_plate; H = .5 [[1,1],[1,-1]].
    u,v = [1/A.stiffness(ea,441-q,1227+q)+6.5**2*load*RAD/100 for q in (x+y,y-x)]
    a = (u+v)/4+1/plate
    b = (u-v)/4
    # Larger eigenvalue of M^.5 C M^.5 gives lower mode.
    eig = (a*(2*mass+.6)+np.sqrt((.6*a)**2+4*mass*(mass+.6)*b*b))/2
    return np.sqrt(1000/eig)/(2*np.pi),1/(a+abs(b))

def ring(freq,velocity,acc=ACC):
    # Undamped residual after a finite rectangular acceleration pulse.
    w = 2*np.pi*freq
    return 2*acc/w**2*abs(np.sin(.5*w*velocity/acc))

def dynamics():
    paths = [path(*s) for s in SCENES]
    x,y = [np.concatenate([getattr(p,k) for p in paths]) for k in ('x','y')]
    rows = []
    for mass in [.45,*MASS]:
        for level,i in [('nominal',1),('soft_high_load',0),('stiff_low_load',2)]:
            ea = V('belt_EA_N')[i]
            load = V('stepper_load_deg_at_quarter_holding')[2-i]
            friction,pull = [V(k)[2-i] for k in ('slide_friction_N','tube_pull_N')]
            freq,k = modes(mass,ea,load,x,y,np.inf if mass==.45 else PLATE)
            demand = torque(mass,friction,pull)
            rows.append(dict(mass_kg=mass,case=level,EA_N=ea,load_deg=load,friction_N=friction,pull_N=pull,
                forward_Nmm=9.81*mass*(39 if mass==.45 else 45),head_accel_N=mass*ACC/1000,
                min_lateral_N_mm=min(k),lowest_Hz=min(freq),range_max_Hz=max(freq),
                torque_Nm=demand,margin_vs_assumed_running=.10/demand,
                draw_start_mm=max(ring(freq,6)),move_start_mm=max(ring(freq,60)),
                single_pulse_bound_mm=2*ACC/(2*np.pi*min(freq))**2,
                corner_two_pulse_bound_mm=4*ACC/(2*np.pi*min(freq))**2))
    speed = {str(v):dict(axis_rpm=v*60/(2*np.pi*6.5),diagonal_peak_rpm=np.sqrt(2)*v*60/(2*np.pi*6.5),
                         axis_full_step_Hz=v*200/(2*np.pi*6.5),ramp_s=v/ACC) for v in (6,60)}
    # Coarse estimate of vertical cradle bending at the centre load, no rib credit.
    return dict(rows=rows,speed=speed,cradle_centre_Hz={name:np.sqrt(1000*E/max(
        old.bend(0,True,1.)[0].item(),1e-12)/kg)/(2*np.pi) for name,E,kg in
        [('mode',2200,.7),('soft_heavy',1500,1.)]},
        assumptions='CoreXY 6.5 mm drive radius, +0.6 kg beam Y, 5e-6 kg m² rotor, 0.4 Nm holding, 0.10 Nm running screen from detail. No motor curve or spring force supplied. Both axes at full load bounds.',
        limits='Lowest XY mode across 870 points per case. Rigid wheel contacts. Cradle centre estimate is an independent un-ribbed vertical mode, hand as point mass. Ring is undamped acceleration response, not forced resonance. No damping, step spectrum or frame modes measured.')

def compute():
    sources = ['../params.json','../common.md','../seating.md','../v2.md','../detail/detail.py',
               '../detail/report.md','earlier-report.md','brief.md','prec2.py','core.py','mach.py','a2.py',
               'adeep.py','afix.py','prec3.py']
    records = dict(builds=BUILDS,drawings_per_build=RUNS,seed=SEED,reseed=ALT,
        source_sha256={k:hashlib.sha256((HERE/k).read_bytes()).hexdigest() for k in sources},
        parameters=A.PARAM,
        supplied=dict(new_mass_kg=MASS,forward_mm=45,plate_N_mm=PLATE,rail_wheels_per_side=4,
            diameter_mm=24,rail_pitch_mm=80,head_pitch_mm=68,vertical_pitch_mm=40.8,
            MGN12_total_mm=SLIDE,block_mm=35,roll_teeth=[[40,20],[60,20]],stroke_mm_s=6),
        assumed=dict(preload_mm=WHEEL,MR115_total_mm=BALL,pivot_span_mm=PIVOT_SPAN,
            slide='Independent end clearances per lateral axis. Block centre z=150 mm, lever clamped to 60..150 mm. Gravity through guide, free lateral reseating.',
            compliance='Plate in series for hose and head acceleration. Slide drag and beam inertia act at carriage. Static gravity sag registered out.',
            contact='Unheld modes reseat per stroke. Held modes retain 10% scatter and pose-dependent bias. Beam and head vertical seated. Rail axial shift/yaw, head axial, rear shaft X free. Front normals and rear shaft Z held. Pivot Z seated, rocking free (8.83 Nmm restoring vs 1.5 times 11.3..17.6 Nmm).',
            hold_fraction=.6,tracking_noise_mm=old.NOISE,tracking='10 Hz delayed 2 frames with trailing 5 samples. Common close-up bias.',
            scan60='Uniform stroke start within 60 s, conditioned on no mid-line scan. Subtract drift at last scan. New independent close-up XY and height each minute. Uncancelled tremor.',
            neighbors='0.5 mm width, local parallel tangent offsets by width + gap. Same build, roll, slip, load, direction and local plane. Delta phase for motor ripple and 17 s tube pull, new seats, stop, tremor phase and tracking noise. Continuous 5..30 s drift advanced exactly 60 s. Ignore smooth spatial gradients across one pitch.',
            sensitivity='gap06_span8/16 vary assumed bearing centre spacing in mm. fresh_slip independently resamples roll slip on second line.',
            spring='Perfect one-sided take-up',stop_RMS_mm_at_35=old.STOP,actuator_s=old.PINCH,
            delay='Old baseline uses pinch prior only. Add primed 90/10 delays for CAD. Independent triangular HB properties per build. Retune 80% of combined mean, 15% run scatter. Do not add equivalent tail again.',
            flow='0.5 mm opening, 30 mm linear taper from 2.5 mm, 2 mm ID tube. Tube/tip compliance 0.10/0.01 per MPa. Velocity equals travel.',
            width='Original 1 mm for comparison, fine metrics 0.5 mm. Both at 15% fractional SD.'),
        metrics=dict(repeat='95th percentile of paired 3D hand-frame tip distances on identical paths and loads. Per-build limit 0.5 mm inclusive. Same for either tracking mode.',
            edge='Hand tangent plane, sqrt((abs(side)+abs(half width change))²+along²). All 145 points, ends only for ends_p95. Histogram resolution 0.0001 mm.',
            neighbors='SD of signed transverse centreline error difference, 60 s apart, mm. Width excluded. Antithetic seat pairs within builds, samples are correlated.',
            control='Original prec2 including its 20/6.5 roll reduction. Before/after use 2/3 respectively and explicit start/stop acceleration.',
            held_pct_order=['beam pitch','beam roll','head roll','head pitch','head yaw']),
        flow=flow_study(),slide_mm=slide_ranges(),dynamics=dynamics(),stability={})
    with ProcessPoolExecutor(max_workers=4) as workers:
        for name,runs,seed in [('primary',RUNS,SEED),('double',2*RUNS,SEED),('reseed',RUNS,ALT)]:
            jobs = [(s,f,runs,seed) for s,f in SCENES]
            block = {s+('_front' if f else '_back'):v for (s,f),v in zip(SCENES,workers.map(study,jobs))}
            if name=='primary':
                records['scenes'] = block
            else:
                check = compare(records['scenes'],block)
                records['stability'][name] = check
                print(name,'max %',check['max_pct'],'failed',check['failed'],flush=True)
    return records

def save(data):
    (HERE/'results.json').write_text(json.dumps(data,indent=1,allow_nan=False,default=lambda x:x.tolist())+'\n')


def chart(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    ink,muted,teal,rust,grid = '#142f42','#4a6271','#00756b','#b8491c','#dae4e7'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
                         'xtick.color':muted,'ytick.color':ink,'axes.labelcolor':muted})
    fig = plt.figure(figsize=(13.6,8.4))
    def heading(x,y,title,sub):
        fig.text(x,y,title,fontsize=15,weight='bold')
        fig.text(x,y-.035,sub,fontsize=10.7,color=muted)
    fig.text(.045,.925,'A2 holds repeatability, but the longer tube delays line ends',size=21,weight='bold')
    fig.text(.046,.881,'Calculated in the hand frame   /   200 builds × 64 drawings   /   6 mm/s   /   All distances in mm',color=muted)
    heading(.046,.802,'Machine repeatability','Paired 3D tip distance, 95th percentile')
    heading(.54,.802,'Line-end error with live tracking','Medium back, 95th percentile including width')
    heading(.046,.405,'Spread between neighbours drawn one minute apart','Detailed head, 0.5 mm lines with a 0.6 mm gap. Points show all six hand cases.')
    def axis(rect,labels,xlim,ticks):
        ax = fig.add_axes(rect)
        ax.set_yticks(range(len(labels)),labels)
        ax.set_ylim(len(labels)-.5,-.5)
        ax.set_xlim(xlim)
        ax.set_xticks(ticks)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=6,labelsize=10)
        ax.set_axisbelow(True)
        ax.grid(axis='x',color=grid)
        return ax
    scenes = list(data['scenes'].values())
    ax = axis([.148,.516,.316,.205],[x.replace('_',' ').title() for x in data['scenes']],(.24,.525),[.25,.30,.35,.40,.45,.50])
    for i,row in enumerate(scenes):
        x,y = [row['repeat'][k]['p95_mm'] for k in ('before','after')]
        ax.plot([x,y],[i,i],color='#a6b7bd',lw=2)
        ax.scatter(x,i,color=muted,s=31,zorder=3)
        ax.scatter(y,i,color=teal,s=40,zorder=3)
    ax.axvline(.5,ls='--',color=rust,lw=1.3)
    ax.text(.49,2.4,'Limit  0.50',ha='right',color=rust,fontsize=10)
    for i,(name,c) in enumerate([('Before',muted),('After',teal)]):
        ax.text(.36,1.6+1.4*i,'●  '+name,color=c,va='center',weight='bold',size=10)
    ax = axis([.647,.516,.30,.205],['Before','15 mm tube','30 mm tube','50 mm tube'],(0,2.04),[0,.5,1,1.5,2])
    med = data['scenes']['medium_back']
    cases = [med['cases']['before'],med['valves']['15'],med['valves']['30'],med['cases']['after']]
    for i,row in enumerate(cases):
        x = row['live']['normal']['ends_p95_mm']
        c = [muted,teal,ink,rust][i]
        ax.barh(i,x,height=.48,color=c)
        ax.text(x+.04,i,f'{x:.2f}',va='center',weight='bold',color=c)
    ax.text(.985,1.035,'Normal motion',ha='right',transform=ax.transAxes,color=muted,size=10)
    ax = axis([.162,.139,.774,.173],['Live tracking','60 s scans'],(0,.81),np.arange(9)/10)
    ax.axvspan(0,.2,color='#e5f3ec',zorder=0)
    ax.axvline(.2,color=teal,lw=1.3,ls='--')
    ax.text(.206,.55,'Limit  0.20',color=teal,va='center',fontsize=10)
    for i,tr in enumerate(('live','scan60')):
        for j,(mode,c) in enumerate([('normal',teal),('bad',rust)]):
            xs = [r['cases']['after'][tr][mode]['neighbors']['0.6']['sigma_mm'] for r in scenes]
            y = i-.2+.4*j
            ax.scatter(xs,y+np.linspace(-.095,.095,6),color=c,s=23,edgecolor='white',lw=.35,zorder=3)
            ax.text(min(xs)-.013,y,f'{min(xs):.3f}–{max(xs):.3f}',ha='right',va='center',size=10,color=c,weight='bold')
    fig.legend([Line2D([],[],color=c,marker='o',ls='') for c in (teal,rust)],
               ['Normal motion','Bad motion'],frameon=False,ncol=2,loc='upper right',
               bbox_to_anchor=(.956,.421),handletextpad=.3,columnspacing=1)
    fig.text(.046,.044,'All 200 builds pass the 0.50 mm repeatability check in every case. For 0.4 mm gaps, every detailed-head case exceeds the 0.15 mm spread limit.',color=muted,fontsize=10.7)
    fig.savefig(HERE/'chart.png',dpi=165)
    plt.close(fig)

if __name__ == '__main__':
    data = compute()
    save(data)
    chart(data)
