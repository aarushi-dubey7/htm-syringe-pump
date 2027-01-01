"""Reproduce with the supplied Python, from this directory: python afix.py
python -m unittest -v test_afix. Units mm, N, seconds and degrees unless noted.
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(HERE/'.mpl'))
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import json, math, types
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import adeep as old
import core, mach, check

SIZES = old.SIZES
W = old.MASS*old.G
RAD = old.RAD
SEED = old.SEED
HEIGHT = 213
SPANS = (38,48,80)

def modified_A(height=HEIGHT, span=38):
    """Independent A instance. Lower XY assembly on the stationary Z backplate.
    Retain Z screw, motor, slide, camera and IK. Relocate wheel holes and belt tab.
    """
    m = mach.A()
    dz = height-HEIGHT
    def set_shapes(key,seq):
        link=m.by[key]
        link['shapes']=seq
        link['V']=[core.verts(shape) for shape in seq]
    for key in ('frame','xy_motors','belts','beam','x_belt','head'):
        seq=[]
        for i,shape in enumerate(m.by[key]['shapes']):
            if key=='frame' and i<4:
                shape[1][5]+=dz  # shorten posts at top only
            elif key=='head' and i in (0,4,5):
                if i==0:
                    shape[1][2]=min(88,height+19-span-9)  # stock or longer plate
            else:
                shape=mach.mv(shape,dz=dz-(span-38 if key=='head' and i==3 else 0))
            seq.append(shape)
        if key=='beam' and span!=38:
            # Bottom wheel's nominal contact is 9 above its axle. Tie the
            # separated rails at their ends, outside the carriage sweep.
            bottom=height+28-span
            seq.append(core.bx(-172,-10,bottom,172,10,min(height-10,bottom+20)))
            if bottom+20<height-10:
                seq.extend(core.bx(x-4,-9,bottom+20,x+4,9,height-10) for x in (-150,150))
        set_shapes(key,seq)
    return m

def peak(m,key):
    """Exact maximum Z of each convex mesh over the entire roll interval.
    Each vertex follows c + A cos(t) + B sin(t). Check ends and interior maximum.
    """
    v=np.vstack(m.by[key]['V'])
    _,o,_,lo,hi=m.by['cradle']['joint']
    c=o[2]
    t=np.arctan2(-v[:,0],v[:,2]-c)
    angles=np.stack([np.full_like(t,lo),np.full_like(t,hi),np.clip(t/RAD,lo,hi)])
    z=c+(v[:,2]-c)*np.cos(angles*RAD)-v[:,0]*np.sin(angles*RAD)
    j,i=np.unravel_index(z.argmax(),z.shape)
    r=float(angles[j,i])
    return r,core.ap(core.turn(o,(0,1,0),r),v[i])

def clearance(size,span):
    core.setsize(size)
    base=modified_A(HEIGHT,span)
    tops={k:peak(base,k) for k in ('hand','cradle','forearm')}
    r,xyz=max(tops.values(),key=lambda a:a[1][2])
    reach=HEIGHT-base.by['head']['V'][3][:,2].min()
    limit=float(xyz[2]+reach)
    h=math.ceil(limit+.02)
    # Place lowest wheel over limiting vertex. Verify using check.py's
    # collision engine even when the offending pose isn't in the four strokes.
    q=dict(cradle=r,beam=xyz[1]+2,head=xyz[0],nozzle=100)
    witnesses={}
    for z in (h-1,h):
        m=modified_A(z,span)
        m.home=check.home(m)|m.extra
        assert not m.limits(q)
        pair=[list(hit[:4]) for hit in m.hits(m.fk(q))]
        witnesses[str(z)]=pair
    assert witnesses[str(h-1)] and not witnesses[str(h)],witnesses
    # All central parts of lowered assembly are at or above this wheel.
    # Side rails, posts, motors and brackets are outboard of the rolled body.
    body=np.vstack([np.vstack(m.by[k]['V']) for k in tops])
    radius=np.hypot(body[:,0],body[:,2]-13.5).max()
    assert radius<110
    for key in ('frame','xy_motors','belts','beam','x_belt','head'):
        for v in m.by[key]['V']:
            if key!='head' and (v[:,0].min()>radius or v[:,0].max() < -radius):
                continue
            assert v[:,2].min() >= h-reach-1e-8
            # Camera rides with head. Its Y interval remains in front of bars
            # and plate. Check motor/screw with X separation if Y overlaps.
            for cam in m.by['nozcam']['V']:
                if key=='head':
                    assert any(v[:,i].min()>cam[:,i].max() or v[:,i].max()<cam[:,i].min() for i in (0,1))
                elif np.min(v[:,1])<=np.max(cam[:,1]):
                    assert np.min(abs(v[:,0]))>90+62
    # At full roll during transfers, use high Z. During drawing the camera
    # follows the commanded path (check.run below). Independent rotation with
    # tool down is not a valid fixture motion.
    m.home=check.home(m)|m.extra
    for angle in (-48,0,48):
        assert not m.hits(m.fk(dict(q,cradle=angle)))
    # For any roll, every hand/cradle vertex is below the support plane
    # AND inside the roll cylinder. Bound both camera solids across each
    # entire linear joint segment (including both park transitions).
    qs=[m.ik(p,n)[0] for p,n,_,_ in check.path_(m)]
    qs=[m.park()]+qs+[m.park()]
    margins=[]
    for u,v in zip(qs,qs[1:]):
        for cam in m.by['nozcam']['V']:
            z=min(u['nozzle'],v['nozzle'])+cam[:,2].min()
            x=max(0,min(u['head'],v['head'])+cam[:,0].min())
            margins.append(max(z-xyz[2],np.hypot(x,z-13.5)-radius))
    assert min(margins)>.02
    return dict(camera_all_roll_gap_bound_mm=float(min(margins)),
                min_center_integer_mm=h,contact_center_mm=limit,
                rail_center_mm=h-28,min_gap_mm=h-limit,limiting_roll_deg=r,
                peak_z_mm={k:float(v[1][2]) for k,v in tops.items()},
                witness_q={k:float(x) for k,x in q.items()},hits_by_center_mm=witnesses)

def geometry_job(args):
    size,span=args
    row=clearance(size,span)
    h=row['min_center_integer_mm']
    # Local registry for the unmodified check.run, including park, halfway
    # poses, pull-out test, camera sightlines and unintended home contacts.
    runner=types.FunctionType(check.run.__code__,dict(vars(check),ALL={'A':lambda:modified_A(h,span)}))
    m,P,H,miss,lim,_,loose,box,cam,nc,pv,n=runner('A',0,size)
    row.update(path_poses=len(P),hits={str(k):v for k,v in H.items()},missed=len(miss),
               limits=len(lim),loose={str(k):v for k,v in loose.items()},
               outside_or_blocked={str(k):v for k,v in box.items()},
               park_hits=len(m.hits(m.fk(m.park()))),webcam=[cam,nc],phone=[pv,n])
    return row

def all_geometry():
    jobs=[(s,t) for s in SIZES for t in SPANS]
    out={s:{} for s in SIZES}
    with ProcessPoolExecutor(3) as pool:
        for (s,t),row in zip(jobs,pool.map(geometry_job,jobs)):
            out[s][str(t)]=row
            print(s,t,row,flush=True)
    return out

def held(gravity,opposing):
    return np.abs(gravity)>1.5*opposing

def moments(x,z,fx,fy,h=213,feed=64,com=39):
    """Largest opposing horizontal pull, independently for each moment.
    Motors pull above the wheels. Friction is at the slide, NOT at the tip.
    Gravity sign is the direction of the corresponding small rotation.
    """
    pull=old.val('tube_pull_N')[2]
    beam_arm=np.abs(h-28-z-feed)
    head_arm=np.abs(h+19-z-feed)
    return {
        'beam pitch': (W*com,56*fy+pull*beam_arm),
        'beam roll': (W*x,54*fx+pull*beam_arm),
        'head pitch': (W*com,pull*head_arm),
        'head roll': (0,7*fx+pull*head_arm),
        'head yaw': (0,12.75*fx+66*pull),
    }

def contact(sample,face,lock):
    """Random signed displacements plus fixed offset, split for calibration."""
    return np.where(lock,.1*sample,sample),np.where(lock,face,0.)

def move(x,b,t,span,wide,common,pitch,roll,lift,tilt,axial,hp,yaw):
    """Linearized motion about rail centre and upper head contact plane.
    Pitch/roll/tilt/yaw inputs are displacement differences, not radians.
    """
    pitch,roll,tilt,hp,yaw=pitch/28,roll/408,tilt/wide,hp/span,yaw/wide
    return (-b*roll-t*tilt+66*yaw,b*pitch+axial+t*hp,
            common-x*roll-66*(pitch+hp)+lift)

def modes(w):
    a,b,c,d,l,r,yl,yr,yb=w
    return ((a+b+c+d)/4,(b+d-a-c)/2,(a+b-c-d)/2,(l+r)/2,
            l-r,(yl+yr)/2,yb-(yl+yr)/2,yr-yl)

def bearing_delta(y,front_left,front_right,near_x,far_x,near_z,far_z):
    """Front reactions along roller normals; rear extrapolation as in adeep."""
    f=(y+118)/270
    x0=(front_left-front_right)/(2*np.sin(25*RAD))
    z0=(front_left+front_right)/(2*np.cos(25*RAD))
    def shaft(a,b):
        return a+14*(a-b)/12
    return (-(1-f)*x0-f*shaft(near_x,far_x),-(1-f)*z0-f*shaft(near_z,far_z))

def lag_error(mean,variation,fraction):
    return old.SPEED*mean*(fraction+.15*variation)

class Trial(old.Model):
    def draw_faults(self):
        # Keep the old streams for a matched random-reseating control.
        super().draw_faults()
        self.clear=np.stack([self.build(.05,.10,.20) for _ in range(7)])[[0,1,2,3,4,5,4,5,6]]
        self.bclear=np.stack([self.build(.01,.03,.06) for _ in range(4)])[[0,1,2,3,2,3]]
        self.randseat=self.rng.uniform(-.5,.5,(15,self.B*self.R,self.line.max()+1))[:,:,self.line]
        self.means=[self.build(*old.val('paste_lag_'+k+'_s')) for k in ('start','stop')]
        self.noise=self.rng.normal(size=(2,*self.shape))

    def flow(self,fraction):
        lag=sum(lag_error(a,b,fraction)*mask for a,b,mask in
                zip(self.means,self.noise,(self.start,self.end)))
        return np.stack([lag*0,lag,lag*0],axis=-1)

    def bearings(self,random=False):
        # Roller support = 152/270 W. Each normal carries half /cos(25).
        # Post = 118/270 W. No slide or tube acts across the air gap.
        # Vertical offsets are constant over world Y for each bearing, but
        # their interpolation varies with the nozzle location.
        free=self.bclear*self.randseat[9:]
        scat,bias=contact(free,-self.bclear/2,np.array(
            [True,True,False,False,True,True])[:,None,None] & (not random))
        x,z=bearing_delta(self.p[:,1],*scat)
        u,v=bearing_delta(self.p[:,1],*bias)
        return self.project(x+u-u[:,:1],0,z+v-v[:,:1],world=True)

    def wheels_at(self,h,span,wide=28,random=False,feed=64,com=39):
        pairs=moments(self.x,self.z,*self.friction,h,feed,com)
        masks={k:held(*v) & (not random) for k,v in pairs.items()}
        c=self.clear
        # Decompose into independent rigid-body modes before deciding seating.
        # A held Z translation does not imply a held rotation. Use the full
        # directional excursion of each fitted mode for its stop position.
        raw=modes(c*self.randseat[:9])
        A,B,C,D,E,F,G=c[0],c[1],c[2],c[3],c[4],c[5],c[8]
        beam=(A+B+C+D)/4
        top=(E+F)/2
        stops=(-beam/2,beam,np.sign(self.x)*beam,-top/2,top,0,(G+top)/2,top)
        locks=(not random,masks['beam pitch'],masks['beam roll'],not random,
               masks['head roll'],False,masks['head pitch'],masks['head yaw'])
        scatter,bias=zip(*(contact(*a) for a in zip(raw,stops,locks)))
        args=(self.x,h-28-self.z,h+19-self.z,span,wide)
        free=move(*args,*scatter)
        face=move(*args,*bias)
        corrected=[u+(v-v[:,:1]) for u,v in zip(free,face)]
        return self.project(*corrected,world=True),masks

def reverse_shift(m,d):
    # Same velocity reversal stress as earlier study; fixed spring bias
    # subtracts out, sliding friction does not.
    u,v=old.coupled(*[-np.sign(vel)*f for vel,f in zip(m.velocity.T,m.friction)])
    ku,kv=[old.stiffness(e,413-t,1143+t) for e,t in zip(m.ea,(m.x+m.y,m.y-m.x))]
    return m.project(*old.coupled(u*(1/ku+6.5**2*m.load[0]),
                                  v*(1/kv+6.5**2*m.load[1])),world=True)

def mechanical(d,spring):
    return sum(d[k] for k in ('XY stretch','Motor load','Step ripple','Tube','Bearing','Wheels')) + (
        0 if spring else sum(d[k] for k in ('XY teeth','Z screw','Roll slack')))

def groups(m,d):
    original=m.assemble(d)
    # Shaft deflection is independent of radial clearance. Old bearing term
    # contained both. Subtract the old random part exactly.
    seat=m.seat
    frac=(m.p[:,1]+118)/270
    shift=(-seat[0]+14*(seat[1]-seat[0])/12)*frac
    static=d['Bearing']-m.project(0,0,shift,world=True)
    machine=mechanical(d,True)-d['Wheels']-d['Bearing']+static
    for key in ('roll drive','print twist','print sag'):
        machine+=original[key]
    vision=original['Registration']+original['Height map']
    motion=original['Slip']+original['Motion']
    slack=sum(d[k] for k in ('XY teeth','Z screw','Roll slack'))
    return machine,slack,vision,motion

def paired(v):
    return v[::2]-v[1::2]

def pbuild(dist,n):
    return np.percentile(dist.reshape(n,-1),95,axis=1)

class Pool:
    """Merge batches to 0.0001 mm, avoiding retention of full pose grids."""
    def __init__(self):
        self.hist={}
        self.builds={}
        self.counts={}
    def add(self,label,values):
        vals=np.rint(np.asarray(values).ravel()*10000).astype(int)
        hist=np.bincount(vals)
        prev=self.hist.get(label)
        if prev is not None:
            if len(prev)>len(hist):
                hist,prev=prev,hist
            hist[:len(prev)]+=prev
        self.hist[label]=hist
    def summary(self):
        out={}
        for (case,name),hist in self.hist.items():
            c=hist.cumsum()
            i=.95*(c[-1]-1)
            p=np.interp(i,[int(i),int(i)+1],np.searchsorted(c,[int(i)+1,int(i)+2]))/10000
            out.setdefault(case,{})[name]=float(p)
        for case,b in self.builds.items():
            row=out[case]
            values=np.concatenate(b)
            row.update(passing=int(sum(values<=.5)),pass_pct=float(100*np.mean(values<=.5)),
                       build_p95_mm=old.p95(values),per_build_mm=values.round(6).tolist())
        return out

def add_preload_flow(pool,m,base):
    for pct in (100,10):
        err=base+m.flow(pct/100)
        pool.add(('stock_pre','edge_lag_'+str(pct)+'_mm'),old.edge(err,m.width))

def batch(pool,m,heights):
    d=m.components()
    fixed,slack,vision,motion=groups(m,d)
    tube=d['Tube']
    back=reverse_shift(m,d)
    bearing=m.bearings()
    lag={v:m.flow(v) for v in (1,.2,.1)}
    ends=m.start|m.end
    def record(name,wheel,br=bearing,spring=False,strap=False,frac=.2,split=False,legacy=False):
        # Fixed effects cancel for repeatability at fixed hand load. The
        # drawing calculation includes load variation across people.
        diff=paired(wheel+br+tube)
        a=old.norm(diff)
        pool.add((name,'repeat_mm'),a)
        pool.builds.setdefault(name,[]).append(pbuild(a,m.B))
        rev=back if spring else back+slack
        pool.add((name,'reverse_mm'),old.norm(diff+2*rev[::2]))
        machine=fixed+wheel+br
        if not spring:
            machine+=slack
        hand=motion*(.6 if strap else 1)
        flow=lag[frac] if not legacy else d['Lag']
        drawn=machine+vision+hand+flow
        edge=old.edge(drawn,m.width)
        pool.add((name,'edge_mm'),edge)
        if split:
            for key,value in {
                'machine_edge':old.edge(machine,0),
                'vision_only':old.edge(vision,0),
                'hand_only':old.edge(hand,0),
                'paste_only':old.edge(flow,m.width),
                'still_with_vision':old.edge(machine+vision,0),
                'moving_no_paste':old.edge(machine+vision+hand,0),
                'endpoints':edge[:,ends],
                'interior':edge[:,~ends],
                'end_lag_only':abs(flow[:,ends,1]),
            }.items():
                pool.add((name,key+'_mm'),value)
    frac=(m.p[:,1]+118)/270
    prev=m.project(0,0,(-m.seat[0]+14*(m.seat[1]-m.seat[0])/12)*frac,world=True)
    record('earlier',d['Wheels'],prev,legacy=True)
    record('random',m.wheels_at(213,38,random=True)[0],m.bearings(True))
    for span in SPANS:
        for low in (False,True):
            h=heights[span] if low else HEIGHT
            wheel,masks=m.wheels_at(h,span)
            label=('stock' if span==38 else str(span))+('_low' if low else '')
            for k,v in masks.items():
                pool.counts[label,k]=pool.counts.get((label,k),0)+float(np.mean(v))
            record(label,wheel,split=label=='stock')
            # Preload triangular is exactly .30 times the given wheel law.
            record(label+'_pre',.3*wheel,split=True)
            if label=='stock':
                add_preload_flow(pool,m,fixed+slack+.3*wheel+bearing+vision+motion)
                for name,changes in [('spring',dict(spring=True)),('raw',dict(frac=1)),
                    ('tune20',dict(frac=.2)),('tune10',dict(frac=.1)),('strap',dict(strap=True))]:
                    record(name,wheel,**changes)
                for f in (.2,.1):
                    record('pre_spring_strap_'+str(round(100*f)),.3*wheel,
                           spring=True,strap=True,frac=f,split=True)
                for key,kw in [('tube_tip',dict(feed=0)),('short_COM',dict(com=20))]:
                    alt,locks=m.wheels_at(h,span,**kw)
                    record(key,alt)
                    record(key+'_pre',.3*alt)
                    for k,v in locks.items():
                        pool.counts[key,k]=pool.counts.get((key,k),0)+float(np.mean(v))
            elif span!=38:
                # Numerical sensitivity only: simultaneously widen upper pair.
                both=m.wheels_at(h,span,wide=span)[0]
                record(label+'_wide',both)
                if low:
                    for f in (.2,.1):
                        record('all_'+str(span)+'_'+str(round(100*f)),.3*wheel,
                               spring=True,strap=True,frac=f,split=True)
                else:
                    # Literal 28 -> 48 or 80 in the original tilt and yaw equations.
                    record(str(span)+'_horizontal',m.wheels_at(h,38,wide=span)[0])

def study(size,heights,builds,runs,seed):
    assert runs%2==0 and builds%16==0
    pool=Pool()
    for i in range(builds//16):
        m=Trial(size,16,runs,seed+1009*i)
        batch(pool,m,heights)
    stats=pool.summary()
    seating={}
    for (label,k),v in pool.counts.items():
        seating.setdefault(label,{})[k]=round(v*100/(builds//16),6)
    return dict(cases=stats,held_pct=seating,drop_mm={str(h):[float(min(h-m.z)),float(max(h-m.z))]
                      for h in [213,*heights.values()]})

PRIMARY=(512,64,SEED)
PILOT=(512,32,SEED)

def repeats(base):
    b,r,s=base
    return dict(double_builds=(2*b,r,s),double_drawings=(b,r*2,s),other_seed=(b,r,92417))

def common_pass(data):
    out={}
    for k in data['small']['cases']:
        worst=np.max([data[s]['cases'][k]['per_build_mm'] for s in SIZES],axis=0)
        out[k]=dict(passing=int(sum(worst<=.5)),pass_pct=float(100*np.mean(worst<=.5)),
                    build_p95_mm=old.p95(worst))
    return out

def compare(data,other):
    """Relative changes, including failures even for very low success rates."""
    changes={}
    def test(path,a,b):
        err=abs(b/a-1)*100 if a else (None if b else 0)
        changes[path]=dict(base=a,rerun=b,change_pct=err,passed=err is not None and err<=5)
    for size in SIZES+('all_sizes',):
        first,second=[common_pass(d) if size=='all_sizes' else d[size]['cases'] for d in (data,other)]
        for key,row in first.items():
            for metric,a in row.items():
                if metric not in ('passing','per_build_mm'):
                    test('/'.join((size,key,metric)),a,second[key][metric])
        if size!='all_sizes':
            for variant,row in data[size]['held_pct'].items():
                for angle,pct in row.items():
                    test('/'.join((size,variant,angle,'held_pct')),pct,other[size]['held_pct'][variant][angle])
    failed=[k for k,v in changes.items() if not v['passed']]
    return dict(checks=len(changes),failed=failed,values=changes)

def stability(runs,base):
    return {k:dict(config=spec,**compare(runs[base],runs[spec])) for k,spec in repeats(base).items()}

def summarize(geometry,runs):
    main=runs[PRIMARY]
    joint=common_pass(main)
    single=['stock','stock_pre','stock_low','48','80','spring','strap','tune20','tune10']
    method=dict(
        provenance='Outputs calculated from shared inputs. Unsourced mechanical, behavioural and price assumptions are scenarios, not LK4 measurements.',
        builds=PRIMARY[0],drawings_each=PRIMARY[1],seed=SEED,
        sampling='Independent batches of 16 stratified builds (seed increment 1009), common draws across sizes and fixes. 128 equally weighted pen-down points, four lines, eight endpoints. Quantiles in mm, pooled histograms rounded to 0.0001. Pass test uses unrounded per-build P95, serialized to 6 decimals.',
        repeat='Fixed fixture, load and direction. 3D pair distance in hand frame, disjoint drawing pairs. Passing requires per-build P95 <= 0.5 on every size. Reverse P95 also flips drive friction and slack. build_p95_mm = 95th percentile over build P95s.',
        edge='Close-up, normal motion. Worse corresponding line-edge distance in local tangent plane, both along and cross-track. Absolute half-width deviation added to absolute cross-track. Lag acts along track at ends. Split component P95s are not additive.',
        mechanics='adeep.py for belts, load, step error, sag, twist, registration and dynamics. Flat close-up removes frame and bar bias. Same assumed 0.4-1 kg cradle load and +/-6 mm eccentricity. No variable spring drag, extra rail mass or rail flex credit. Strap multiplies motion and slip by 0.6 as before.',
        seating='Independent triangular total play per wheel set 0.05/0.10/0.20, preload 0.015/0.03/0.06. Bearing radial 0.01/0.03/0.06. Per-line uniform +/-half, projected onto fitted translation and rotation modes. Held if |gravity| > 1.5 maximum opposing moment. Use signed stop plus 10% scatter, remove constant world offset at first point only. Linear modes neglect contact coupling.',
        moments='N mm. Head weight 4.4145 N, assume COM at motor Y -39, centred X. Tube horizontal worst 0.8 N at Ztip+64. Rail and top-row pivots H-28 and H+19, drive planes H+28 and H+26. Beam pitch/roll oppose 56 Fy/54 Fx plus tube, gravity 39W/xW. Head pitch opposes tube only (Y slide friction closes through beam), roll 7 Fx plus tube, yaw 12.75 Fx plus 66 x tube. Head roll/yaw have zero gravity moment. Sensitivities feed at tip or 20 mm COM.',
        bearings='Vertical wheel translation held by gravity with horizontal forces. Roller normals carry 152/270 of weight divided by 2 cos(25 deg), shaft vertical reaction 118/270 of weight. No opposing slide/tube across air gap. Rear lateral play loose. Effective post planes 12 apart, 14 overhang as earlier. Front roller normals 25 deg from vertical.',
        geometry='World Z in mach.py. Bare assembly. Lower bars, rails, belt tab, wheel mounts and XY drives, shorten posts, retain Z motor, screw, camera and nozzle. Full continuous roll support bounds; wheel aligned over limiting vertex for collision witness. Bar and camera separated in plan. Free roll with tip lifted to Z100; drawing uses prescribed IK rolls. check.run paths include midpoint, parking, withdrawal and visibility. No free roll at arbitrary low Z. One height per spacing, max over hand sizes. 48 needs 10 mm under-track, 80 needs 22 mm separation between 20 mm bars. Joint contacts per check.home.',
        cases='earlier = old random model rerun; random = same new clearances/geometry with all loose. stock = seated, 20% mean lag left. 48/80 = actual vertical spacing only (38 stock), _horizontal changes 28 only, _wide changes both as sensitivity. _low uses common minimum Z. _pre preloads all V wheels. all_SPAN_PERCENT includes low, preload, spring, strap and given remaining mean lag. raw = 100%. 15% run noise of original mean persists. Spring optimistically holds tooth, Z and roll slack on one flank; no wheel/friction reduction.',
        prices_assumed_USD=dict(preload=[0,5],second_bar=[0,8],lower_mounts=[0,3],spring=[2,6],
                                camera_tuning=[0,0],strap_and_peg=[3,3],preload_only=[0,5],all=[5,25]),
        inputs={k:v for k,v in old.PARAM.items() if not k.startswith(('smart_servo','so101','hobby_servo','_'))})
    out=dict(method=method,geometry=geometry,results=main,all_sizes=joint,
             qualifying_single_changes=[k for k in single if joint[k]['pass_pct']>=95],
             stability=stability(runs,PRIMARY),pilot_stability=stability(runs,PILOT))
    return out

def run_all():
    geometry=all_geometry()
    heights={t:max(v[str(t)]['min_center_integer_mm'] for v in geometry.values()) for t in SPANS}
    configs=list(dict.fromkeys([PRIMARY,*repeats(PRIMARY).values(),PILOT,*repeats(PILOT).values()]))
    with ProcessPoolExecutor(4) as pool:
        jobs={(spec,s):pool.submit(study,s,heights,*spec) for spec in configs for s in SIZES}
        runs={spec:{s:jobs[spec,s].result() for s in SIZES} for spec in configs}
    return summarize(geometry,runs)

def chart(r):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    navy='#153149'
    teal='#00796F'
    rust='#AC4A24'
    slate='#526B7B'
    rows=[('random','All clearances random'),('stock','Seating rule'),('48','48 mm vertical span'),
          ('80','80 mm vertical span'),('stock_low','Lower bar'),('spring','Spring take-up'),
          ('tune10','10% lag left'),('strap','Strap and peg'),('stock_pre','Wheel preload'),
          ('stock_low_pre','Preload + lower bar'),('all_48_10','All changes, 48 mm'),
          ('all_80_10','All changes, 80 mm')]
    fig,(ax,bx)=plt.subplots(1,2,figsize=(13.8,8.3),dpi=150,gridspec_kw={'width_ratios':[1.16,1]})
    fig.subplots_adjust(left=.21,right=.955,top=.746,bottom=.168,wspace=.24)
    fig.text(.038,.92,'Wheel preload meets the machine target',color=navy,weight='bold',size=22)
    passes=r['all_sizes']['stock_pre']['passing']
    fig.text(.039,.866,f'{passes} of 512 simulated builds passed on all three hand sizes. With normal movement, the drawn edge still misses by about 0.84 mm at P95.',color=slate,size=11)
    for i,(axis,title,sub,xmax) in enumerate([(ax,'Machine repeatability','P95 across builds of their worst hand-size P95',1.82),
                                             (bx,'Drawn edge error','P95 over all medium-hand drawings',1.57)]):
        axis.text(0,1.103,title,transform=axis.transAxes,weight='bold',size=14,color=navy)
        axis.text(0,1.044,sub,transform=axis.transAxes,color=slate,size=10)
        axis.spines[:].set_visible(False)
        axis.set_ylim(len(rows)-.45,-.55)
        axis.set_xlim(0,xmax)
        axis.set_yticks(range(len(rows)),[v[1] for v in rows] if not i else [])
        axis.xaxis.set_major_locator(MultipleLocator(.5))
        axis.tick_params(length=0,pad=8,colors=slate,labelsize=10.5)
        axis.grid(axis='x',color='#dce5e9',linewidth=.8)
        axis.set_axisbelow(True)
        axis.axhspan(7.52,8.48,color='#E5F5F0',zorder=-2)
        axis.axvline(.5,color=rust,ls=(0,(4,3)),lw=1.4,zorder=3)
        for j,(key,label) in enumerate(rows):
            x=r['results']['medium']['cases'][key]['edge_mm'] if i else r['all_sizes'][key]['build_p95_mm']
            color=teal if x<=.5 else (navy if j in (1,8) else '#7891A2')
            axis.barh(j,x,height=.48,color=color)
            axis.text(x+.032,j,f'{x:.2f}',color=navy,va='center',size=10,
                      weight='bold' if j==8 else 'normal',bbox=dict(facecolor='#E5F5F0' if j==8 else 'white',edgecolor='none',pad=.6),zorder=5)
        if not i:
            axis.get_yticklabels()[8].set_weight('bold')
            axis.get_yticklabels()[8].set_color(teal)
        axis.set_xlabel('Error (mm)',color=slate,labelpad=8)
    fig.text(.04,.065,'Dashed line = 0.50 mm.  Calculated from 64 drawings per build at 10 mm/s.  Close-up tuning leaves 20% of mean lag unless marked 10% or all changes.',color=slate,size=9.7)
    fig.text(.04,.031,'All changes include preload, a lowered second-bar assembly, spring take-up, strap and peg, and 10% remaining mean lag.  The 48 mm layout needs a thin track.',color=slate,size=9.7)
    fig.savefig(HERE/'chart.png',facecolor='white')
    plt.close(fig)

def save(result):
    import unittest
    path=HERE/'results.json'
    def write():
        path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    chart(result)
    write()
    suite=unittest.defaultTestLoader.loadTestsFromName('test_afix')
    tests=unittest.TextTestRunner(verbosity=2).run(suite)
    result['unit_tests']=dict(ran=tests.testsRun,passed=tests.wasSuccessful(),
        problems=[(str(t),why) for t,why in tests.failures+tests.errors],
        note='Tolerance failures, including pilot, listed separately in each stability section.')
    write()
    if not tests.wasSuccessful():
        raise SystemExit(1)

if __name__=='__main__':
    save(run_all())
