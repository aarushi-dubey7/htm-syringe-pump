"""Area estimates on the same convex polyhedra used by core.Machine.hits.
Run with the supplied Python. No edits to the input modules are required.
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
for env in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[env] = '1'
os.environ.setdefault('MPLCONFIGDIR', str(HERE / '.mpl'))
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
import numpy as np
from scipy.spatial import ConvexHull
from scipy.stats import qmc
import core
import check
from mach import ALL

REGIONS = ('back', 'palm', 'finger tops', 'finger sides', 'finger undersides',
           'thumb', 'hand edges', 'fingertips')
COUNTS = dict(medium=1500, small=800, large=800)
STANDOFF = json.loads((HERE.parent / 'params.json').read_text())['standoff_mm']['v']
SEED = 7123
# Higher status wins across poses and sessions. Visible implies reached.
STATUS = ('angle', 'travel', 'collision', 'marginal', 'reached', 'visible')
FLIP = np.array([-1., 1., -1.])


def subtract(poly, solid):
    """Split a convex polygon against a convex solid, keeping only outside pieces."""
    planes, lo, hi = solid
    if (poly.max(0) < lo).any() or (poly.min(0) > hi).any():
        return [poly]
    d = planes[:, :3] @ poly.T + planes[:, 3:]
    if (d.min(1) > 1e-8).any():
        return [poly]
    pieces = []
    for plane in planes[d.max(1) > 1e-8]:
        delta = poly @ plane[:3] + plane[3]
        outside = delta > 1e-8
        if outside.all():
            return pieces + [poly]
        if not outside.any():
            continue
        inside_part, outside_part = [], []
        for i, vertex in enumerate(poly):
            if outside[i-1] != outside[i]:
                cross = vertex + (poly[i-1]-vertex)*delta[i]/(delta[i]-delta[i-1])
                inside_part.append(cross)
                outside_part.append(cross)
            (outside_part if outside[i] else inside_part).append(vertex)
        pieces.append(np.array(outside_part))
        poly = np.array(inside_part)
    return pieces


def region(i, tri, n):
    if i == 1:
        return 'thumb'
    if 2 <= i <= 5:
        a, b, *_ = list(core.FI.values())[i-1]
        if (tri.mean(0)-b) @ np.subtract(b, a) > 0:
            return 'fingertips'
        return ('finger tops' if n[2] >= np.sqrt(.5) else
                'finger undersides' if n[2] <= -np.sqrt(.5) else 'finger sides')
    return ('back' if n[2] >= np.sqrt(.5) else
            'palm' if n[2] <= -np.sqrt(.5) else 'hand edges')


@lru_cache(None)
def surface(size):
    core.setsize(size)
    hulls = [ConvexHull(core.verts(s)) for s in core.HAND + core.ARM]
    solids = [(np.unique(h.equations.round(11), axis=0),
               h.points.min(0), h.points.max(0)) for h in hulls]
    rows = []
    for i, hull in enumerate(hulls[:len(core.HAND)]):
        for tri, normal in zip(hull.points[hull.simplices], hull.equations[:, :3]):
            tag = region(i, tri, normal)
            polys = [tri]
            for j, solid in enumerate(solids):
                if i != j:
                    polys = [part for poly in polys for part in subtract(poly, solid)]
            for poly in polys:
                for j in range(1, len(poly)-1):
                    t = poly[[0, j, j+1]]
                    area = np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0]))/2
                    if area > 1e-7:
                        # Stratify across finger, tilt, azimuth, then location.
                        key = (REGIONS.index(tag), i, *normal[[2,0,1]].round(7), *t.mean(0))
                        rows.append((key, t, normal, area))
    keys, tris, normals, areas = zip(*sorted(rows, key=lambda r:r[0]))
    return np.array(tris), np.array(normals), np.array(areas), np.array([k[0] for k in keys])


def sample(size, count, seed=SEED):
    """Equal-area systematic strata and scrambled Sobol barycentric coordinates."""
    core.setsize(size)
    tri, normal, area, tag = surface(size)
    u = (np.arange(count) + np.random.default_rng(seed).random()) / count
    idx = np.searchsorted(area.cumsum(), u * area.sum())
    v, w = qmc.Sobol(2, scramble=True, seed=seed).random_base2(
        int(np.ceil(np.log2(count))))[:count].T
    v = np.sqrt(v)
    p = np.einsum('ij,ijk->ik', np.c_[1-v, v*(1-w), v*w], tri[idx])
    return p, normal[idx], tag[idx]


def machine(k, size='medium', flip=False):
    core.setsize(size)
    m = ALL[k]()
    m.home = check.home(m) | getattr(m, 'extra', set())
    m.ok.add(frozenset(('floor', 'hand')))
    m.home |= {('floor', 0, 'hand', x) for x in range(8)}
    m.offset = np.array([0., 0., max(v[:,2].max() for v in m.by['hand']['V'])])
    if flip:
        m.by['hand']['V'] = [v*FLIP + m.offset for v in m.by['hand']['V']]
    m.blocker = None
    return m


def arm_grid(p):
    """Vector form of mach.Ee.cands. Same lean/roll pairs and motor limits."""
    x, y, z = p - [190, 60, 118]
    pan = np.degrees(np.arctan2(y, x)) % 360 - 180
    lean = np.arange(-60, 61, 4)
    s, c = np.sin(np.radians(lean)), np.cos(np.radians(lean))
    rw = np.hypot(x, y) + 92*s
    zw = z + 92*c
    ce = (rw**2 + zw**2 - 116**2 - 135**2)/(2*116*135)
    el = np.arccos(np.clip(ce, -1, 1))
    u = np.degrees(np.arctan2(zw, rw) + np.arctan2(135*np.sin(el), 116+135*np.cos(el)))
    fore = -np.degrees(el)
    wrist = -lean-u-fore
    valid = ((abs(ce)<=1) & (rw>=40) & (abs(pan)<=110+1e-6) &
             (u>=-15-1e-6) & (u<=115+1e-6) & (fore>=-165-1e-6) & (abs(wrist)<=100+1e-6))
    i = np.repeat(np.flatnonzero(valid), 23)
    roll = np.tile(np.arange(-165, 166, 15), valid.sum())
    # Rz(pan) Ry(-lean) Rz(roll) applied to the 20 degree bent tip.
    a, b = np.radians(20), np.radians(pan)
    dx = np.sin(a)*np.cos(np.radians(roll))
    dy = np.sin(a)*np.sin(np.radians(roll))
    tx = c[i]*dx - s[i]*np.cos(a)
    dirs = np.c_[tx*np.cos(b)-dy*np.sin(b), tx*np.sin(b)+dy*np.cos(b),
                 s[i]*dx+c[i]*np.cos(a)]
    def pose(j):
        h = i[j]
        return dict(pan=pan, upper=u[h], fore=fore[h], wrist=wrist[h], nozzle=roll[j])
    return dirs, pose


def rolls(m, p, n):
    lo, hi = m.by['cradle']['joint'][3:]
    ideal = np.clip(-np.degrees(np.arctan2(n[0], n[2])), lo, hi)
    r = np.unique(np.r_[np.arange(lo, hi+1), ideal])
    s, c = np.sin(np.radians(r)), np.cos(np.radians(r))
    z0 = m.by['cradle']['joint'][1][2]
    def pose(j):
        return dict(cradle=r[j], beam=p[1]+66, head=c[j]*p[0]+s[j]*(p[2]-z0),
                    nozzle=z0-s[j]*p[0]+c[j]*(p[2]-z0))
    return np.c_[-s, np.zeros_like(r), c], pose


def candidates(m, p, n):
    if m.key == 'A':
        return rolls(m, p, n)
    if m.key == 'E':
        return arm_grid(p)
    if m.key == 'C':
        if m.ik(p, n) is None:  # cands unpacks ik without checking this
            return np.empty((0,3)), None
        choices = m.cands(p, n)
        return np.array([r[2] for r in choices]), lambda j: choices[j][1]
    answer = m.ik(p, n)
    if not answer:
        return np.empty((0,3)), None
    return np.array([answer[1]]), lambda j: answer[0]


def blocked(m, M):
    # Retry the last colliding shape pair first for nearly identical poses.
    # No nozzle-hand pair has a home exemption, including adjacent fingers.
    if m.blocker:
        a, i, b, j = m.blocker
        v = core.ap(M[a], m.by[a]['V'][i])
        w = core.ap(M[b], m.by[b]['V'][j])
        if ((v.max(0)>=w.min(0)).all() and (w.max(0)>=v.min(0)).all()
                and core.dist(v,w)<.02):
            return True
    hits = m.hits(M)
    if hits:
        m.blocker = hits[0][:4]
    return bool(hits)


def tip_check(m, M, target, normal):
    tool, tip, axis = m.tip
    point = core.ap(M[tool], tip)
    hand = M['hand']
    error = np.linalg.norm(hand[:3,:3].T @ (point-hand[:3,3]) - target)
    cosine = normal @ (hand[:3,:3].T @ (M[tool][:3,:3] @ axis))
    return point, error, cosine


GOOD, MARG = np.cos(np.radians([20, 30])) - 1e-10


def classify(m, skin, n):
    p = skin + STANDOFF*n
    # Absolute pointing envelope of F, even before checking the legs.
    if m.key == 'F' and n[2] < np.cos(np.radians(m.tmax+30))-1e-10:
        return 0
    dirs, pose = candidates(m, p, n)
    if not len(dirs):
        return 1
    score = dirs @ n
    ids = np.flatnonzero(score >= MARG)
    if not len(ids):
        return 0
    status = 1
    for j in ids[np.argsort(-score[ids], kind='stable')]:
        q = pose(j)
        if m.limits(q):
            continue
        M = m.fk(q)
        tip, error, cosine = tip_check(m, M, p, n)
        if error > 1e-5:
            continue
        if cosine < MARG:
            continue
        status = 2
        if blocked(m, M):
            continue
        if cosine < GOOD:
            return 3
        lens, at = m.lens
        return 4 + int(check.see(m, M, core.ap(M[lens], at), tip, (lens,)) is None)
    return status


def box(m):
    """Nominal enclosed volume plus actual protrusions, including the parked tool."""
    x0,x1,y0,y1,z0,z1 = m.box
    M = m.fk(m.park())
    bounds = np.array([[x0,y0,z0],[x1,y1,z1]], float)
    result = {}
    for name, phone in [('outside',False), ('with_phone_holder',True)]:
        v = np.vstack([bounds] + [core.ap(M[l['id']], v) for l in m.L
                     if l['id'] not in ('hand','forearm') and
                     (phone or l['id'] not in ('phone','phone_arm')) for v in l['V']])
        dims = np.ptp(v, axis=0)
        result[name] = dict(mm=dims.round(3).tolist(), fits=bool((dims<=[600,500,500]).all()))
    return result


def sweep(job):
    import time
    size, k, flip, count, seed = job
    t = time.monotonic()
    p, n, tags = sample(size, count, seed)
    m = machine(k, size, flip)
    if flip:
        p, n = p*FLIP + m.offset, n*FLIP
    state = np.array([classify(m,x,y) for x,y in zip(p,n)], dtype=np.uint8)
    print(job, np.bincount(state, minlength=6), round(time.monotonic()-t,1), flush=True)
    return job, state


def compute(counts=COUNTS, seed=SEED):
    jobs = [(size,k,flip,count,seed) for size,count in counts.items()
            for k in 'FBDAEC' for flip in range(1 if k=='D' else 2)]
    with ProcessPoolExecutor(max_workers=5) as pool:
        tasks = [pool.submit(sweep, job) for job in jobs]
        states = {}
        for future in as_completed(tasks):
            (size,k,flip,_,_), state = future.result()
            states[size,k,flip] = state
    return states


def stats(state):
    count = np.bincount(state, minlength=6)
    reached = int(count[4:].sum())
    fields = {name+'_pct':round(100*int(num)/len(state),4)
              for name,num in zip(STATUS[:5], [*count[:4],reached])}
    return dict(points=len(state), reached=reached, visible=int(count[5]), **fields,
                camera_pct=round(100*int(count[5])/reached,4) if reached else None)


def summarize(states, counts=COUNTS, seed=SEED):
    output = {}
    for size, count in counts.items():
        _, _, tags = sample(size, count, seed)
        _, _, area, groups = surface(size)
        def tabulate(state):
            return {'whole':stats(state), **{r:stats(state[tags==i])
                                           for i,r in enumerate(REGIONS)}}
        records = {}
        for k in ALL:
            down = states[size,k,0]
            records[k] = {'down':tabulate(down)}
            if k != 'D':
                both = np.maximum(down, states[size,k,1])
                records[k]['both'] = tabulate(both)
        output[size] = dict(points=count, exposed_mm2=round(area.sum(),2),
                            region_mm2=dict(zip(REGIONS,np.bincount(groups,area).round(2))),
                            turned_height_mm=round(max(core.verts(s)[:,2].max() for s in core.HAND),3),
                            machines=records)
    return output


def compare(a,b):
    """Absolute changes in percentage points. Do not dilute thin strata in the audit."""
    worst = {}
    for size in a:
        for k, machine_data in a[size]['machines'].items():
            for session, table in machine_data.items():
                for tag, row in table.items():
                    other = b[size]['machines'][k][session][tag]
                    for field in ('reached','marginal','angle','travel','collision','camera'):
                        x, y = row[field+'_pct'], other[field+'_pct']
                        if x is None or y is None:
                            continue
                        metric = ('whole_' if tag=='whole' else 'regional_')+field
                        diff = round(abs(x-y),4)
                        if metric not in worst or diff>worst[metric]['max_pp']:
                            worst[metric] = dict(max_pp=diff, passed=diff<=5,
                                cell=[size,k,session,tag], baseline=x, check=y)
    return worst


def chart(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Rectangle
    ink, muted = '#102f41', '#405d6a'
    cmap = LinearSegmentedColormap.from_list('coverage',
             ['#f0f4f4','#c9e8df','#74c9b7','#238d89','#095575','#12304f'])
    fig = plt.figure(figsize=(12,14.4), facecolor='white')
    def label(x,y,s,size=11,color=ink,**kw):
        fig.text(x,y,s,fontsize=size,color=color,va='center',**kw)
    label(.041,.963,'How much skin can each machine reach?',23,weight='bold')
    label(.042,.931,'Calculated share of exposed area (%)   /   Within 20° of square, in travel and free of collisions',11,muted)
    left, step = .218,.0665
    x2 = left+step*6+.028
    for x,keys,title in [(left,'ABCDEF','Palm down'),(x2,'ABCEF','Either session')]:
        label(x+step*len(keys)/2,.894,title,13,ha='center',weight='bold')
    tags = ('whole',)+REGIONS
    for top,size in zip([.842,.58,.318],['medium','small','large']):
        label(.042,top+.021,size.capitalize()+' hand',13,weight='bold')
        height=.0245
        for i,tag in enumerate(tags):
            name = 'Whole hand' if not i else tag.capitalize()
            label(.042,top-(i+.5)*height,name,10.8,weight='bold' if not i else 'normal')
        for x,keys,session in [(left,'ABCDEF','down'),(x2,'ABCEF','both')]:
            for j,k in enumerate(keys):
                label(x+(j+.5)*step,top+.019,k,11,weight='bold',ha='center')
                for i,tag in enumerate(tags):
                    value=data[size]['machines'][k][session][tag]['reached_pct']
                    fill=cmap(value/100)
                    y=top-(i+1)*height
                    fig.add_artist(Rectangle((x+j*step,y),step-.0018,height-(.0025 if i==0 else .0014),
                                   facecolor=fill,transform=fig.transFigure,edgecolor='none'))
                    label(x+(j+.5)*step,y+height*.48,f'{value:.0f}',10.6,
                          'white' if value>=57 else ink,ha='center',weight='bold' if i==0 else 'normal')
    label(.042,.065,'Each point counts once. D reaches under the hand in one session. The other five include a palm-up session at right.',10,muted)
    label(.042,.042,'Small regions vary most across samples. Fingertips have only 27–46 points per hand. Values are rounded.',10,muted)
    fig.savefig(HERE/'chart.png',dpi=168)
    plt.close(fig)


def unstable_cells(base, double, reseed):
    """List comparisons outside tolerance, including changes of camera availability."""
    failed = []
    for size, sample_data in base.items():
        for k, machine_data in sample_data['machines'].items():
            for session, table in machine_data.items():
                for tag, row in table.items():
                    repeats = [run[size]['machines'][k][session][tag] for run in (double,reseed)]
                    for field, initial in row.items():
                        if not field.endswith('_pct'):
                            continue
                        values = [r[field] for r in repeats]
                        if any((initial is None) != (v is None) or
                               (v is not None and abs(v-initial)>5) for v in values):
                            failed.append(dict(cell=[size,k,session,tag,field], baseline=initial,
                                               doubled=values[0], reseeded=values[1]))
    return failed


def results(baseline, doubled, reseeded):
    import cost
    costs = cost.simulate()
    return dict(
        units='mm, mm², USD, percentages 0–100. pp = percentage points.',
        inputs=dict(source='brief.md, core.HAND, core.ARM, mach.ALL, check.py, ../params.json',
                    standoff_mm=STANDOFF, reach_deg=20, marginal_upper_deg=30,
                    limit_mm=[600,500,500], sample_counts=COUNTS, seed=SEED,
                    cost_draws=cost.RUNS, cost_seed=cost.SEED, tax_shipping_factor=cost.TAX_FACTOR,
                    triangular_order=['low','mode','high'], shared=cost.SHARED, extras=cost.EXTRAS,
                    replacement=cost.REPLACEMENT, replacement_probability=cost.RATE,
                    replacement_excluded=['E']),
        interpretation=dict(down='Palm down only. D includes its ability to orbit the hand.',
            both='Pointwise union of palm down and turned. Each area counted once.',
            flip='Rotate core.HAND by 180 degrees about Y and rest its lowest vertex at z=0. Forearm remains in place.',
            regions='45 degree split about vertical. Wrist included with main hand. Four distal caps are fingertips. Entire thumb separate.',
            selection='Best aligned clear pose per session. Visibility in either successful session counts.',
            camera_pct='Visible among reached only. Null means no reached points.',
            misses='Disjoint, best status first: reached, marginal, collision, travel, angle.',
            box='Nominal shell plus parked geometry, side and stop. With holder includes phone.',
            audit='5 percentage points for percentages and 5% relative for USD quantiles. Regional camera compares nonempty denominators only.'),
        reach=baseline, boxes={k:box(factory()) for k,factory in ALL.items()}, costs=costs,
        checks=dict(cost=cost.audit(costs), reach=dict(double=compare(baseline,doubled),
                    reseed=compare(baseline,reseeded), alternate_seed=5191,
                    unstable=unstable_cells(baseline,doubled,reseeded))))


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['base','double','reseed','finish','all'],default='all',
                        help='Run individual stages in order for shorter jobs. finish reads saved stages.')
    stage = parser.parse_args().stage
    batches = {}
    for name,scale,seed in [('base',1,SEED),('double',2,SEED),('reseed',1,5191)]:
        if stage not in (name,'finish','all'):
            continue
        if stage in (name,'all'):
            counts = {size:scale*n for size,n in COUNTS.items()}
            batches[name] = summarize(compute(counts,seed), counts, seed)
            if stage==name:
                (HERE/f'.{name}.json').write_text(json.dumps(batches[name]))
                return
        else:
            batches[name] = json.loads((HERE/f'.{name}.json').read_text())
    save(batches['base'],batches['double'],batches['reseed'])


def save(base,double,reseed):
    result = results(base,double,reseed)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    chart(base)
    print(json.dumps(result['checks']['cost'],indent=2))
    for run in ('double','reseed'):
        for key, value in result['checks']['reach'][run].items():
            print(run, key, 'PASS' if value['passed'] else 'FAIL', value['max_pp'], 'pp')


if __name__ == '__main__':
    main()
