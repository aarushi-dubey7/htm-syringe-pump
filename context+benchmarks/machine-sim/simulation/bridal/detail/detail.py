"""Henna bead and local two-stroke tests in the hand frame. Lengths in mm.
Run this file to rebuild results.json and the physical-size pattern comparison.
"""
import json
from functools import lru_cache
from itertools import product
from pathlib import Path
from math import pi, sqrt, hypot, exp, isfinite
import numpy as np
from scipy.special import ndtr, roots_hermitenorm, roots_legendre
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
TIPS = (.4, .5, .6, .8)
SPEEDS = (4, 6, 10)
WIDTHS = (.5, .8, 1.)
GAPS = (.4, .6, .8, 1., 1.5)
SIGMAS = (.05, .1, .15, .2, .3, .4, .5)
CVS = (.08, .15)
ENDS = (.1, .15, .2, .25, .3, .4, .5, .75, 1., 1.5, 2., 2.5, 3.)
HB = ((30,10,.3), (80,30,.4), (200,80,.55))
SPREAD = (1.,1.2,1.5)
AREA = pi*7.25**2
ATM = 101325.
CTUBE, CTIP = .10, .01  # fractional volume change per MPa
AIR = (0., .05, .2)
TORQUE, EFF, SEAL = .10, .20, 5.
THRUST = 2*pi*TORQUE*EFF/.001
N_DOTS = 11

# Local gap variation is the sum of three Gaussian processes with the
# same covariance. A*cos(x/L)+B*sin(x/L) is used only over 0 <= x <= L.
def merge_probability(sigma, width, gap, cv):
    s = hypot(sigma, width*cv/sqrt(2))
    if not s:
        return float(gap <= 0)
    z = gap/s
    # At most one upcrossing in one radian for a nonnegative threshold.
    return float(ndtr(-z) + exp(-.5*z*z)/(2*pi))

def _normal_nodes(n):
    x, w = roots_hermitenorm(n)
    return x, w/sqrt(2*pi)

Z, W = _normal_nodes(48)
ANG, AW = roots_legendre(96)
ANG, AW = (ANG+1)*pi/4, AW/4  # integral over positive axial half-plane / 2pi

def _radial_tail(radius, sd, scale):
    """P(R * scale > Normal(radius, sd)), R Rayleigh(1), radius positive."""
    # Negative radii have negligible probability in this task.
    v = np.hypot(scale, sd)
    if sd == 0:
        return np.exp(-.5*(radius/np.maximum(v,1e-50))**2)
    return (ndtr(-radius/sd) + scale/v * np.exp(-.5*(radius/v)**2)
            * ndtr(radius*scale/(sd*v)))

@lru_cache(None)
def joins(sigma, width, cv, end):
    # Collinear rays. A shortfall separates round caps, an overrun leaves
    # overlapping rays whose only possible separation is lateral.
    r, sd = width+.3, width*cv/sqrt(2)
    lateral = float(2*ndtr(-r/hypot(sigma,sd))) if sigma or sd else 0.
    over = float(ndtr(-.5/end)) if end else 0.
    if end:
        scale = np.hypot(end*np.cos(ANG), sigma*np.sin(ANG))
        opened = .5*lateral + float(AW @ _radial_tail(r,sd,scale))
    else:
        opened = lateral
    return opened, over, opened + over*(1-lateral)

def _neighbor(center, radius, pitch, sigma, dsd):
    # Integrate out a neighbour's Gaussian centre and radius. For positive
    # radii the two disjoint ways to miss are entirely left or entirely right.
    sd = hypot(sigma/sqrt(2), dsd/2)
    dist = np.abs(pitch-center)
    return ndtr((radius-dist)/sd) - ndtr((-radius-dist)/sd)

@lru_cache(None)
def dots(sigma, width, gap, cv):
    """Finite row, displacement along row. Count each touching dot once."""
    if not sigma and not cv:
        return float(gap <= 0)
    x = Z[:,None]*sigma/sqrt(2)
    r = width*(1+.5*cv*Z[None,:])  # central radius + mean neighbour radius
    p = _neighbor(x,r,width+gap,sigma,width*cv)
    # Condition on central dot so its shared errors aren't counted twice.
    both = p*p[::-1]
    return float(W @ (2*(N_DOTS-1)*p-(N_DOTS-2)*both) @ W / N_DOTS)

def simulate_detail(relative_sigma, width, gap, width_cv, end_error):
    """Return probabilities (0..1) and strict pass for one local detail test.

    relative_sigma is the SD of the difference in cross-track positions
    of two adjacent strokes. width_cv is fractional SD per stroke. end_error
    is signed axial mismatch SD per join, after timing correction (mm).
    Dots use the same relative SD along the row. All lengths in mm.
    """
    if (not all(map(isfinite,(relative_sigma,width,gap,width_cv,end_error)))
            or width <= 0 or min(relative_sigma,gap,width_cv,end_error) < 0):
        raise ValueError("Need finite positive width and nonnegative errors and gap")
    m = merge_probability(relative_sigma,width,gap,width_cv)
    op, ov, bad = joins(relative_sigma,width,width_cv,end_error)
    return dict(merge_per_10mm=m, join_open=op, overshoot=ov, bad_join=bad,
                dots_touching=dots(relative_sigma,width,gap,width_cv),
                passed=bool(m < .02 and bad < .05))

# Flow in a circular die. Q = pi R^3 integral_0^1 gamma_dot(x) x^2 dx,
# where x=r/R. Expand x^2 about the plug boundary tau_y/tau_wall.
def flux_factor(tau, y, k, n):
    b = y/tau
    a = np.maximum(1-b,0.)
    u = 1/n
    return (np.maximum(tau-y,0.)/k)**u * a * (
            a*a/(u+3) + 2*a*b/(u+2) + b*b/(u+1))

def wall(q, radius, hb):
    """Pa for nonnegative flow in uL/s, radius mm. q=0 returns yield limit."""
    y,k,n = hb
    target = q/(pi*radius**3)
    # 2*(y+unplugged stress) bounds the solution by comparison over x>=1/2.
    lo, hi = y, 2*(y+k*((3+1/n)*target)**n)
    for _ in range(43):
        mid = .5*(lo+hi)
        low = flux_factor(mid,y,k,n) < target
        lo, hi = np.where(low,mid,lo), np.where(low,hi,mid)
    return np.where(target==0,y,.5*(lo+hi))

@lru_cache(None)
def taper(d, order):
    # s measured upstream from exit. Split exactly at pinch plane.
    x, w = roots_legendre(order)
    s = np.r_[7.5*(1+x), 15+7.5*(1+x)]
    ds = np.tile(7.5*w,2)
    r0, slope = d/2, (1.25-d/2)/30
    r = r0+slope*s
    # By changing order of integration, integral P dV equals integral
    # (dP/ds) V(upstream of s) ds. Also evaluate the isolated distal half.
    def upstream(length):
        return pi*np.maximum((r0+slope*length)**3-r**3,0)/(3*slope)
    return r, ds, upstream(30), upstream(15)

def hydraulics(d, q, hb, order=16):
    """Pressure drops Pa and volume integrals Pa uL. Batch over q or paste."""
    r,ds,vol,distal = taper(d,order)
    hb = tuple(np.asarray(h)[...,None] for h in hb)
    radii = np.r_[r,1.,7.25]
    grad = 2*wall(np.asarray(q)[...,None],radii,hb)/radii
    dp = grad[...,:-2]*ds
    tip = dp.sum(axis=-1)
    tube = grad[...,-2]*60
    barrel = grad[...,-1]*10000/AREA
    return dict(tip=tip, tube=tube, barrel=barrel, total=tip+tube+barrel,
                tip_pv=dp@vol, distal_pv=dp@distal,
                tube_pv=pi*60*(tip+tube/2))

def rate(d,v):
    return pi*(d/2)**2*v

def storage(h, air_ml, ctube=CTUBE, ctip=CTIP):
    p = h['total']
    return dict(tube=h['tube_pv']*ctube/1e6, tip=h['tip_pv']*ctip/1e6,
                gas=1000*air_ml*p/(ATM+p), distal=h['distal_pv']*ctip/1e6)

def delays(f, volume, q, speed):
    # One storage state S(q_out). dS/dt = q_in - q_out. Midpoint quadrature
    # in flow fraction; nodes include 0, .1, .9 and 1.
    mid = (f[1:]+f[:-1])/2
    dt = np.diff(volume)/q
    on, off = mid < .9, mid > .1
    warm = (dt[on]/(1-mid[on])).sum()
    stop = (dt[off]/mid[off]).sum()
    tail = (volume[-1]-volume[0])/q
    return dict(cold_to_yield_s=volume[0]/q, cold_to_90_s=volume[0]/q+warm,
                restart_yield_to_90_s=warm, stop_to_10_s=stop,
                tail_uL=tail*q, equivalent_tail_s=tail, equivalent_tail_mm=tail*speed)

def transient(d,v,hb,steps=120,ctube=CTUBE,ctip=CTIP):
    q = rate(d,v)
    f = np.unique(np.r_[np.linspace(0,.1,steps+1)**2/.1,
                        np.linspace(.1,.9,steps+1),np.linspace(.9,1,steps+1)])
    h = hydraulics(d,q*f,hb)
    rows = []
    for air in AIR:
        s = storage(h,air,ctube,ctip)
        rows.append(dict(air_ml=air, stored_uL={k:a[-1] for k,a in s.items()},
                         no_valve=delays(f,s['tube']+s['tip']+s['gas'],q,v),
                         primed_valve=delays(f,s['distal'],q,v)))
    return rows

def flow_row(d,v,hb,steps=120):
    q = rate(d,v)
    h = hydraulics(d,q,hb)
    load = h['total']*AREA/1e6
    return dict(tip_mm=d, speed_mm_s=v, standoff_mm=1., flow_uL_s=q,
                width_mm=[d*a for a in SPREAD], ellipse_height_mm=[d/a for a in SPREAD],
                plunger_mm_s=q/AREA, screw_rpm=60*q/AREA,
                pressure_kPa={k:h[k]/1000 for k in ('tip','tube','barrel','total')},
                paste_force_N=load, with_seal_N=load+SEAL,
                required_Nm=(load+SEAL)*.001/(2*pi*EFF),
                drive_ok=bool(load+SEAL < THRUST), delays=transient(d,v,hb,steps))

def triangular(u,lo,mode,hi):
    return np.where(u < (mode-lo)/(hi-lo),lo+np.sqrt(u*(hi-lo)*(mode-lo)),
                    hi-np.sqrt((1-u)*(hi-lo)*(hi-mode)))

def uncertainty(power,seed):
    samples = qmc.Sobol(4,scramble=True,seed=seed).random_base2(power).T
    y,k,n,spread = [triangular(u,*a) for u,a in zip(samples,[*zip(*HB),SPREAD])]
    rows = []
    def pct(a):
        return np.percentile(a,[5,50,95]).tolist()
    for d,v in product(TIPS,SPEEDS):
        p = hydraulics(d,rate(d,v),(y,k,n),order=10)['total']
        rows.append(dict(tip_mm=d,speed_mm_s=v,pressure_kPa=pct(p/1000),
                         paste_force_N=pct(p*AREA/1e6), width_mm=pct(d*spread)))
    return rows

# Test coupons: vector paths in independent hand-frame patches. Adjacent
# tracks are measured along the shared normal, never across intended joins.
def test_patterns(width, gap):
    pitch = width+gap
    lines = [[[0,i*pitch],[10,i*pitch]] for i in range(5)]
    count = int(np.ceil(10/pitch))
    grid = [[[0,i*pitch],[count*pitch,i*pitch]] for i in range(count+1)]
    grid += [np.flip(a,axis=1).tolist() for a in grid]
    # Parallel offset of both flanks of an almond (circular arcs). Use
    # concentric arcs, extending each offset to the new intersection.
    def almond(offset):
        r = 10+offset
        a = np.arccos(6/r)
        t = np.linspace(-a,a,65)
        flank = np.c_[r*np.sin(t), r*np.cos(t)-6]
        return np.r_[flank,flank[-2::-1]*[1,-1],flank[:1]].round(6).tolist()
    return dict(parallel=lines, jaal=grid, nested_petals=[almond(i*pitch) for i in range(3)],
                dot_centers=[[i*pitch,0] for i in range(N_DOTS)],
                outline=almond(gap+width/2), solid_inlay_boundary=almond(0),
                pair=lines[:2], join=[[[-5,0],[0,0]],[[0,0],[5,0]]])

def motif():
    """(path, width) with positive width for strokes/dots, zero for solids."""
    def rot(p,a):
        return np.asarray(p) @ [[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]
    def circle(r):
        t = np.linspace(0,2*pi,320)
        return r*np.c_[np.cos(t),np.sin(t)]
    def cubic(a,b,c,d):
        t = np.linspace(0,1,70)[:,None]
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    def petal(root,base,shoulder,wide,tip):
        half = cubic([root,base],[shoulder,wide],[tip-1.8,wide],[tip,0])
        return np.r_[half,half[-2::-1]*[1,-1]]
    for i in range(-3,4):
        h = i*1.12
        l = sqrt(4.05**2-h*h)
        for a in (pi/4,-pi/4):
            yield rot([[-l,h],[l,h]],a),.5
    yield circle(4.02),.58
    yield circle(5.05),.55
    for i in range(10):
        a = pi/2+i*pi/5
        yield rot(petal(4.8,1.56,7.9,3.0,13.25),a),.55
        half = cubic([6.05,0],[7.15,2.18],[9.9,1.95],[11.78,0])
        yield rot(np.r_[half,half[-2::-1]*[1,-1]],a),.5
        half = cubic([7.04,0],[7.62,.92],[8.65,.75],[9.85,0])
        yield rot(np.r_[half,half[-2::-1]*[1,-1]],a),0
        yield rot([[14.38,0]],a),1.10
        for r,diam in ((10.55,.65),(11.83,1.02),(13.28,.64)):
            yield rot([[r,0]],a+pi/10),diam
        for sign in (-1,1):
            yield rot([[13.78,sign*1.35]],a),.56

def plot_patterns(path=HERE/'patterns.png'):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Circle
    bg, ink = '#F4CFAD','#582616'
    fig = plt.figure(figsize=(152/25.4,50/25.4),facecolor=bg,dpi=508)
    ax = fig.add_axes([0,0,1,1],xlim=(0,152),ylim=(0,50),aspect='equal')
    ax.axis('off')
    def label(x,y,s,size,bold=False,ha='center'):
        ax.text(x,y,s,fontsize=size,color=ink,ha=ha,va='center',
                fontweight='bold' if bold else 'normal')
    label(3,46.4,'JAAL  /  PETAL STUDY',7,True,'left')
    label(57,46.4,'Relative placement σ   ·   8% width variation on noisy strokes',5.8,False,'left')
    ax.plot([136,146],[46.5]*2,color=ink,lw=.8,solid_capstyle='butt')
    for x in (136,146):
        ax.plot([x,x],[45.8,47.2],lw=.65,color=ink)
    label(141,44.1,'10 mm',5.3)
    for j,sig in enumerate((0,.1,.2,.35)):
        cx = 19+38*j
        label(cx,4.2,('Intended' if not j else f'σ = {sig:.2f} mm'),7.2,True)
        rng = np.random.default_rng(708)
        for p,w in motif():
            ds = np.linalg.norm(np.diff(p,axis=0),axis=1)
            s = np.r_[0,np.cumsum(ds)]
            # Closed contours use a periodic field so the seam stays closed.
            if len(p)>1 and np.linalg.norm(p[0]-p[-1]) < 1e-6:
                phase = 2*pi*s/s[-1]
                amp = min(1,s[-1]/(20*pi))
                basis = np.c_[amp*np.cos(phase),amp*np.sin(phase),
                              np.full_like(s,sqrt(1-amp**2))]
            else:
                basis = np.c_[np.cos(s/10),np.sin(s/10),0*s]
            noise = basis @ rng.standard_normal((3,3))
            p = p + [cx,25] + noise[:,:2]*(sig/sqrt(2))
            scale = 1+noise[:,2]*(.08 if sig else 0.)
            if len(p)==1:
                ax.add_patch(Circle(p[0],w*scale[0]/2,fc=ink,ec='none'))
            elif w==0:
                p = p.mean(0)+(p-p.mean(0))*scale[:,None]
                ax.fill(*p.T,color=ink,lw=0)
            else:
                seg = np.stack([p[:-1],p[1:]],axis=1)
                ax.add_collection(LineCollection(seg,colors=ink,capstyle='round',
                          linewidths=w*scale[:-1]*72/25.4))
    fig.savefig(path,dpi=508)
    plt.close(fig)

def lag_reference(params):
    # Same fixed prior as the other A2 analyses. Residual on ONE stop.
    out = []
    for v,t in product(SPEEDS,params['paste_lag_stop_s']['v']):
        bias, sd = v*t*.2,v*t*.15
        out.append(dict(speed_mm_s=v,mean_lag_s=t,raw_mm=v*t,
                        residual_bias_mm=bias,residual_sd_mm=sd,
                        p_stop_beyond_half_mm=float(ndtr((bias-.5)/sd)),
                        independent_equal_lag_join_sd_mm=sqrt(2)*sd))
    return out

def sweep():
    rows, limits = [], []
    for w,g,cv,e in product(WIDTHS,GAPS,CVS,ENDS):
        passed = []
        for s in SIGMAS:
            stats = simulate_detail(s,w,g,cv,e)
            rows.append(dict(width=w,gap=g,width_cv=cv,end_error=e,relative_sigma=s,**stats))
            if stats['passed']:
                passed.append(s)
        limits.append(dict(width=w,gap=g,width_cv=cv,end_error=e,
                           largest_passing_sigma=max(passed,default=None)))
    return rows, limits

def random_check(power,seed):
    """Independent QMC check using actual extrema, join distances and dot contacts."""
    from scipy.special import ndtri
    z = ndtri(qmc.Sobol(10,seed=seed).random_base2(power)).T
    result = []
    for s,w,g,cv,e in ((.15,.5,.4,.08,.25),(.2,.5,.4,.15,.4)):
        a,b = hypot(s,w*cv/sqrt(2))*z[:2]
        # Check both boundaries and a stationary maximum inside [0,1].
        maximum = np.maximum(a,a*np.cos(1.)+b*np.sin(1.))
        mask = (b>0)&(np.arctan2(b,a)<1.)
        maximum[mask] = np.hypot(a[mask],b[mask])
        x,y,r = e*z[2],s*z[3],w*(1+cv*z[4]/sqrt(2))
        op = np.hypot(np.maximum(x,0),y) > r+.3
        ov = x < -.5
        # Two neighbours. Adjacent sums of radii have correlation 1/2
        # because they share the central radius.
        left,right = w+g+(z[5:7]-z[7])*s/sqrt(2)
        rl = w*(1+cv*z[8]/sqrt(2))
        rr = w*(1+cv*(.5*z[8]+sqrt(.75)*z[9])/sqrt(2))
        hit1,hit2 = np.abs(left)<=rl,np.abs(2*(w+g)-right)<=rr
        frac = ((N_DOTS-2)*(hit1|hit2).mean()+hit1.mean()+hit2.mean())/N_DOTS
        result.append([float(x) for x in ((maximum>=g).mean(),op.mean(),ov.mean(),
                                           (op|ov).mean(),frac)])
    return result

@lru_cache(None)
def stability():
    trials = [(19,510),(20,510),(19,826)]
    estimates = [random_check(*t) for t in trials]
    keys = ['merge_per_10mm','join_open','overshoot','bad_join','dots_touching']
    cases = [(.15,.5,.4,.08,.25),(.2,.5,.4,.15,.4)]
    exact = np.array([[simulate_detail(*case)[k] for k in keys] for case in cases])
    est = np.asarray(estimates)
    def relative(a):
        return float(np.max(np.abs(a[1:]/a[0]-1)))
    rheology = [uncertainty(m,seed) for m,seed in [(11,510),(12,510),(11,826)]]
    uq = np.array([[row['pressure_kPa']+row['width_mm'] for row in batch] for batch in rheology])
    err = dict(direct_detail=relative(est), vs_formula=float(np.max(abs(est/exact-1))),
               triangular_quantiles=relative(uq))
    return dict(cases=cases,columns=keys,trials_n_seed=[(2**m,s) for m,s in trials],
                estimates=estimates,formula=exact.tolist(),triangular_n=[2048,4096,2048],
                max_relative_changes=err,within_5_percent=max(err.values())<.05),rheology[1]

def build():
    params = json.loads((HERE.parent/'params.json').read_text())
    rows,limits = sweep()
    checks,uq = stability()
    return dict(
        units="mm, s, N, kPa gauge, uL unless named otherwise. Probabilities 0..1.",
        sourced_from_brief=dict(fine_cone_mm=[.32,.52],bottle_mm=[.5,.7,.9]),
        assumed=dict(hb_low_mode_high_y_Pa_K_Pa_sn_n=HB,spread=SPREAD,width_cv=CVS,
            feed="exit speed equals travel speed, ellipse, free bridge at 1 mm",
            tube_tip_fraction_per_MPa=[CTUBE,CTIP],ambient_Pa=ATM,
            air="initial atmospheric volume at plunger, isothermal",
            pinch="15 mm upstream. Isolate distal storage, upstream precharged, ideal actuator. Primed restart from yield; cold first fill uses no-valve.",
            pump=dict(holding_Nm=.4,available_Nm=TORQUE,lead_mm=1,efficiency=EFF,seal_N=SEAL),
            relative_sigma=SIGMAS,widths=WIDTHS,gaps=GAPS,end_error=ENDS,
            model="Independent zero-mean Gaussian faults. Local covariance cos(delta_mm/10) for normal offset and width on a 10 mm window. End_error is net axial mismatch SD at round joins. Dots shift along row, immediate neighbours only.",
            A2={k:params[k]['v'] for k in ['draw_speed_mm_s','standoff_mm','line_width_mm',
                'line_width_variation','paste_lag_start_s','paste_lag_stop_s','paste_lag_compensation',
                'closeup_height_residual_mm']}),
        geometry_mm=dict(taper_length=30,inlet_diameter=2.5,tube_length=60,tube_bore=2,
                         syringe_bore=14.5,full_column=10000/AREA,pinch_from_exit=15),
        calculation_notes=[
            "Low, mode and high use simultaneous input triples. Quantiles independently sample triangular marginals. No rheology measurements.",
            "Q=pi*d^2*v/4. Solve the plug-corrected circular-pipe law locally, integrate 2*tau_wall/R. Rigid full barrel, no entrance losses, gravity or slip.",
            "Tube and taper store the local pressure times fractional compliance integrated over volume. Distal is included in tip. Air loss V0*P/(Patm+P).",
            "Quasi-steady lumped balance dS/dt=Qin-Qout. Tail volume released down to yield, divided by Q and multiplied by speed for equivalent length. First unpressurized startup uses no_valve. For primed_valve use restart_yield_to_90_s.",
            "On a 10 mm interval, z=gap/hypot(relative_sigma,width*CV/sqrt(2)). Merge = upper normal tail(z) + exp(-z^2/2)/(2*pi) by one possible upcrossing.",
            "Round collinear rays. Open if hypot(max(axial,0),lateral) exceeds summed radii plus 0.3. Overshoot if axial < -0.5. Union counts simultaneous defects once. Flush alternative gives no cap credit and tests axial only.",
            "Each dot can touch either immediate neighbour. Integrate over common central position and radius. No transversely displaced dots or distant neighbours.",
            "Coupon merge rates refer to local 10 mm neighbouring segments of each pair, parallel set, same-direction jaal family, petal flanks or inlay margin. Dot and join rates use the corresponding separate coupons. No whole-pattern independence assumed."],
        clog_screen=[dict(tip_mm=d,max_particle_mm=d/5,passes_100um=d>=.5,
                          passes_200um=d>=1.) for d in TIPS],
        thrust_N=THRUST,
        flow={name:[flow_row(d,v,hb) for d,v in product(TIPS,SPEEDS)]
              for name,hb in zip(('low','mode','high'),HB)},
        independent_triangular_p05_p50_p95=uq,
        compliance_sensitivity_at_05_tip_6_speed_mode=[
            dict(tube_per_MPa=c,tip_per_MPa=t,air_free=transient(.5,6,HB[1],ctube=c,ctip=t)[0])
            for c,t in [(.01,.01),(.1,.01),(1.,.01),(.1,.10)]],
        A2_lag_prior_one_stop=lag_reference(params),
        legibility=rows,limits=limits,
        pass_rule="merge < .02 and P(open > .3 or overshoot > .5) < .05; null = none tested",
        flush_edge_sensitivity=[dict(end_error=e,open=float(ndtr(-.3/e)),
                bad=float(ndtr(-.3/e)+ndtr(-.5/e))) for e in ENDS],
        detail_levels=[dict(level=level,width=w,gap=g,end_error=.15,width_cv=.08,
                            largest_passing_sigma=max(s for s in SIGMAS if
                            simulate_detail(s,w,g,.08,.15)['passed']))
                       for level,w,g in [('simple',1.,1.5),('medium',.8,.8),('bridal',.5,.4)]],
        spread_at_fixed_pitch=[dict(pitch=1.,relative_sigma=.15,width=w,gap=1-w,width_cv=.08,
            end_error=.15,**simulate_detail(.15,w,1-w,.08,.15)) for w in (.5,.6,.75)],
        recommended_case=[dict(relative_sigma=s,width=w,gap=g,width_cv=cv,end_error=.15,
            **simulate_detail(s,w,g,cv,.15)) for w,g,s,cv in product((.5,.6,.75),(.4,.6),SIGMAS,CVS)],
        coupon_key="Local XY polylines. Width = dot diameter. Filled boundary is actual edge. Use adjacent normal clearances; crossings and cusps excluded. Inlay treated as outer edge of a final perimeter stroke.",
        coupons=[dict(width=w,gap=g,paths=test_patterns(w,g)) for w,g in product(WIDTHS,GAPS)],
        figure=dict(size_mm=[152,50],dpi=508,seed=708,relative_sigma=[0,.1,.2,.35],
                    cv=[0,.08,.08,.08],description="Common draw. Closed loops periodic. No axial timing fault."),
        validation=checks)

if __name__ == '__main__':
    import sys, unittest
    sys.modules['detail'] = sys.modules[__name__]
    plot_patterns()
    data = build()
    suite = unittest.defaultTestLoader.loadTestsFromName('test_detail')
    ids = [case.id() for group in suite for case in group]
    run = unittest.TextTestRunner(verbosity=2).run(suite)
    bad = {c.id():msg for c,msg in run.errors+run.failures}
    data['tests'] = {k:bad.get(k,'passed') for k in ids}
    (HERE/'results.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    sys.exit(not run.wasSuccessful())
