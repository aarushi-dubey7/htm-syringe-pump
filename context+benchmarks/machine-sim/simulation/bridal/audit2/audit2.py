"""Independent A2 geometric audit. All lengths in mm and angles in degrees."""
import os
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMBA_NUM_THREADS'):
    os.environ[key] = '1'
import json
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import math
import a2
import core
import numpy as np
from scipy.spatial import ConvexHull
from scipy.stats import qmc
from numba import njit

HERE = Path(__file__).resolve().parent
GAP = json.loads((HERE.parent/'params.json').read_text())['standoff_mm']['v']
SIZES = ('small', 'medium', 'large')
JOINTS = ('cradle', 'beam', 'head', 'lift', 'nozzle')
BODY = ('hand', 'forearm')
NAMES = ('palm slab','thumb','index','middle','ring','little','wrist','forearm')
TOL = 1.e-6
CONNECT = 2.1

# GJK distance threshold. Closest point on a simplex by enumerating interior
# projections on its faces. Edges/vertices handle degenerate triangles.
@njit
def project(S, n):
    best = 1e100
    mask = 0
    v = np.zeros(3)
    if n == 4:
        a,b,c,d = S[0],S[1],S[2],S[3]
        u,w,t = b-a,c-a,d-a
        det = triple(u,w,t)
        if abs(det)>1e-15:
            x,y,z = -triple(a,w,t)/det,-triple(u,a,t)/det,-triple(u,w,a)/det
            if min(x,y,z,1-x-y-z)>=0:
                return v,4
    for i in range(n):
        a = S[i]
        h = a@a
        if h < best:
            v[:], best, mask = a,h,1<<i
        for j in range(i):
            u = S[j]-a
            uu = u@u
            if uu < 1.e-24:
                continue
            au = -(a@u)
            if 0 < au < uu:
                p = a+(au/uu)*u
                h = p@p
                if h < best:
                    v[:],best,mask = p,h,(1<<i)|(1<<j)
            for k in range(j):
                w = S[k]-a
                ww,uw,aw = w@w,u@w,-(a@w)
                det = uu*ww-uw*uw
                if det <= 1.e-15*uu*ww:
                    continue
                s,t = (au*ww-uw*aw)/det,(aw*uu-uw*au)/det
                if min(s,t,1-s-t) >= 0:
                    p = a+s*u+t*w
                    h = p@p
                    if h < best:
                        v[:],best,mask = p,h,(1<<i)|(1<<j)|(1<<k)
    count = 0
    for i in range(n):
        if mask & (1<<i):
            S[count,:] = S[i,:]
            count += 1
    return v,count

@njit
def triple(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])
            +a[2]*(b[0]*c[1]-b[1]*c[0]))

@njit
def extreme(A,v,sign):
    h = -1e100
    idx = 0
    for i in range(len(A)):
        d = (A[i,0]*v[0]+A[i,1]*v[1]+A[i,2]*v[2])*sign
        if d>h:
            idx,h = i,d
    return idx

@njit
def near(A,B,tol):
    S = np.empty((4,3))
    v = A[0]-B[0]
    n = 0
    for _ in range(80):
        d2 = v@v
        if d2 <= tol*tol:
            return True
        w = A[extreme(A,v,-1)]-B[extreme(B,v,1)]
        if v@w > tol*math.sqrt(d2):
            return False
        if n and d2-v@w <= 1.e-14*d2:
            return d2 <= (tol+1e-10)**2
        S[n] = w
        v,n = project(S,n+1)
    raise ArithmeticError("GJK did not converge")

@njit
def within(a,b,tol):
    for i in range(3):
        if a[i+3]+tol < b[i] or b[i+3]+tol < a[i]:
            return False
    return True

@njit
def bounds(v):
    b = np.empty(6)
    for d in range(3):
        lo,hi = v[0,d],v[0,d]
        for i in range(1,len(v)):
            lo,hi = min(lo,v[i,d]),max(hi,v[i,d])
        b[d],b[d+3] = lo,hi
    return b

# Motion groups: fixed, roll, beam, head, lift, lean. All rotation axes parallel Y.
@njit
def place(q, geo):
    V,ix,groups = geo
    r,y,x,z,t = q
    c,s = math.cos(math.radians(r)),math.sin(math.radians(r))
    u,w = math.cos(math.radians(t)),math.sin(math.radians(t))
    W = V.copy()
    B = np.empty((len(groups),6))
    for i,g in enumerate(groups):
        for j in range(ix[i],ix[i+1]):
            a,b,h = V[j]
            if g==1:
                W[j,0],W[j,2] = c*a+s*(h-13.5),13.5-s*a+c*(h-13.5)
            elif g>=2:
                W[j,1] = b+y
                if g>=3: W[j,0] = a+x
                if g>=4: W[j,2] = h+z
                if g==5:
                    W[j,0],W[j,2] = x+u*a+w*(h-62),z+62-w*a+u*(h-62)
        B[i] = bounds(W[ix[i]:ix[i+1]])
    return W,B

@njit
def pairs_at(W,B,ix,pairs,tol):
    out = np.zeros(len(pairs),np.bool_)
    for k in range(len(pairs)):
        i,j = pairs[k]
        if within(B[i],B[j],tol):
            out[k] = near(W[ix[i]:ix[i+1]],W[ix[j]:ix[j+1]],tol)
    return out

def arrayq(q):
    return np.array([q[k] for k in JOINTS],float)

def join_graph(n,edges):
    labels = np.arange(n)
    for i,j in edges:
        if labels[i]!=labels[j]:
            labels[labels==labels[j]] = labels[i]
    return labels

class Model:
    def __init__(self,size,flip):
        core.setsize(size)
        m = self.m = a2.A2(flip)
        self.size,self.flip = size,flip
        self.R = np.array([-1.,1.,-1.]) if flip else np.ones(3)
        self.offset = np.array([0.,0.,max(v[:,2].max() for v in m.by['hand']['V']) if flip else 0.])
        self.raw = [v.copy() for v in m.by['hand']['V']+m.by['forearm']['V']]
        self.hulls = [ConvexHull(v) for v in self.raw]
        self.keys,self.v,self.g = [],[],[]
        for link in m.L:
            name = link['id']
            g = next((j for j,ls in enumerate([(),('cradle','shaft',*BODY),
                ('beam','x_belt'),('head',),('lift','lean_servo'),('nozzle','nozcam')]) if name in ls),0)
            for j,v in enumerate(link['V']):
                self.keys.append((name,j))
                self.v.append(v*self.R+self.offset if name=='hand' else v)
                self.g.append(g)
        self.n = len(self.v)
        self.geo = np.vstack(self.v),np.cumsum([0]+list(map(len,self.v))),np.array(self.g)
        self.ix = self.geo[1]
        self.labels = [f'{a}.{i}' for a,i in self.keys]
        self.body = np.array([i for i,(a,_) in enumerate(self.keys) if a in BODY])
        self.hardware = np.array([i for i,(a,_) in enumerate(self.keys) if a not in BODY])
        self.limits = np.array([m.by[k]['joint'][3:] for k in JOINTS])
        self.park = arrayq(m.park())
        self.box = np.array(m.box).reshape(3,2).T.ravel()
        self.init_pairs()

    def joined(self,i,j):
        (a,ai),(b,bi) = self.keys[i],self.keys[j]
        if a in BODY or b in BODY:
            return a in BODY and b in BODY
        return (a==b or self.m.by[a]['parent']==b or self.m.by[b]['parent']==a
                or frozenset((a,b)) in self.m.ok)

    def init_pairs(self):
        allpairs = np.array(list(combinations(range(self.n),2)))
        W,B = place(np.zeros(5),self.geo)
        contacts = allpairs[pairs_at(W,B,self.ix,allpairs,TOL)]
        self.allowed = {tuple(p) for p in contacts if self.joined(*p)}
        # Ring runs across successive rollers, deliberately sliding contact.
        self.allowed.update((i,j) for i,(a,k) in enumerate(self.keys) if a=='cradle' and k>=10
                            for j,(b,_) in enumerate(self.keys) if b=='rollers')
        def check(i,j):
            a,b = self.keys[i][0],self.keys[j][0]
            return a!=b and not (a in BODY and b in BODY) and (i,j) not in self.allowed
        cross = np.array([(i,j) for i,j in allpairs if self.g[i]!=self.g[j]])
        self.static = np.array([(i,j) for i,j in contacts if self.g[i]==self.g[j] and check(i,j)],int).reshape(-1,2)
        self.dynamic = np.array([(i,j) for i,j in cross if check(i,j)])
        # Only intentional connections can carry a load. No paths through a hand.
        links = np.array([(i,j) for i,j in allpairs if self.joined(i,j) and i not in self.body])
        fixed = links[[self.g[i]==self.g[j] for i,j in links]]
        self.fixed = fixed[pairs_at(W,B,self.ix,fixed,CONNECT)]
        self.links = np.array([(i,j) for i,j in links if self.g[i]!=self.g[j]])
        self.components = join_graph(self.n,self.fixed)
        self.home_contact = contacts
        self.touching = fixed[pairs_at(W,B,self.ix,fixed,TOL)]

    def pairname(self,pair):
        return '/'.join(self.labels[i] for i in pair)

    def view(self,W,i):
        return W[self.ix[i]:self.ix[i+1]]

    def hits(self,q):
        W,B = place(q,self.geo)
        return [self.pairname(p) for p in self.dynamic[pairs_at(W,B,self.ix,self.dynamic,TOL)]] + [self.pairname(p) for p in self.static]

    def loose(self,q,gap=CONNECT):
        W,B = place(q,self.geo)
        edges = self.links[pairs_at(W,B,self.ix,self.links,gap)]
        labels = join_graph(self.n,np.vstack([self.fixed if gap==CONNECT else self.touching,edges]))
        return [self.labels[i] for i in self.hardware if labels[i]!=labels[0]]

def inside(P,hull):
    e = np.unique(hull.equations.round(11),axis=0)
    v = hull.points
    keep = ((P>=v.min(0)-1e-8)&(P<=v.max(0)+1e-8)).all(1)
    idx = np.where(keep)[0]
    for i in range(0,len(idx),1024):
        j = idx[i:i+1024]
        keep[j] = (P[j]@e[:,:3].T+e[:,3] <= 1.e-8).all(1)
    return keep

def sample(m,power,seed):
    # Sample the boundary of the union. Reject buried area, including the arm seam.
    tris,ns,ids = [],[],[]
    for j,h in enumerate(m.hulls[:7]):
        tris.extend(h.points[h.simplices])
        ns.extend(h.equations[:,:3])
        ids.extend([j]*len(h.simplices))
    tris = np.array(tris)
    a,b,c = tris.transpose(1,0,2)
    cumulative = np.cumsum(np.linalg.norm(np.cross(b-a,c-a),axis=1)/2)
    u,v,w = qmc.Sobol(3,seed=seed,scramble=True).random_base2(power).T
    k = np.searchsorted(cumulative,cumulative[-1]*u)
    i,n = np.array(ids)[k],np.array(ns)[k]
    v = np.sqrt(v)
    P = a[k]+(b[k]-a[k])*(v*w)[:,None]+(c[k]-a[k])*(v*(1-w))[:,None]
    ok = np.ones(len(P),bool)
    for j,h in enumerate(m.hulls):
        ok &= (i==j)|~inside(P,h)
    level = abs(n[:,2])<1.e-9
    keep = ok & (level | (n[:,2]*m.R[2] > 1.e-9))
    # Split vertical faces equally, count once across the two orientations.
    tag = np.full(len(P),'wrist',dtype='<U24')
    tag[i==0] = 'hand edges'
    tag[(i==0)&(abs(n[:,2])>=2**-.5)] = 'palm' if m.flip else 'back'
    tag[i==1] = 'thumb'
    for j in range(2,6):
        tag[i==j] = 'finger sides'
        tag[(i==j)&(abs(n[:,2])>=2**-.5)] = 'undersides' if m.flip else 'tops'
        p,q = m.raw[j][:16].mean(0),m.raw[j][64:80].mean(0)
        tag[(i==j)&((P-q)@(q-p)>1.e-8)] = 'fingertips'
    tag[(i==0)&(abs(n[:,1])>1-1.e-9)] = 'flat slab ends'
    for j in range(1,7):
        axis = m.raw[j][64:80].mean(0)-m.raw[j][:16].mean(0)
        axis /= np.linalg.norm(axis)
        tag[(i==j)&(abs(n@axis)>1-1.e-9)] = 'flat cap ends'
    return (P[keep]*m.R+m.offset,n[keep]*m.R,tag[keep],
            np.where(level[keep],.5,1.)*cumulative[-1]/len(P),np.where(keep)[0])

@njit
def solve(p,r,t):
    c,s = math.cos(math.radians(r)),math.sin(math.radians(r))
    u,w = math.cos(math.radians(t)),math.sin(math.radians(t))
    return np.array([r,p[1]+66.,p[0]*c+(p[2]-13.5)*s+62*w,
                     13.5-p[0]*s+(p[2]-13.5)*c+62*(u-1),t])

@njit
def first_hit(q,geo,pairs):
    W,B = place(q,geo)
    ix = geo[1]
    for k in range(len(pairs)):
        i,j = pairs[k]
        if within(B[i],B[j],TOL) and near(W[ix[i]:ix[i+1]],W[ix[j]:ix[j+1]],TOL):
            return k
    return -1

@njit
def classify(P,N,geo,pairs,limits,lo,hi,step):
    # -1 reached, -2 direction impossible, -3 travel, else first blocking pair
    answer = np.full((len(P),2),-2,np.int64)
    cut = np.cos(np.radians(np.array([20.,30.]))) - 1e-10
    for i in range(len(P)):
        n = N[i]
        phi = math.degrees(math.atan2(n[0],n[2]))
        target = P[i]+GAP*n
        for t in (0.,-50.,50.):
            if answer[i,0]==-1: break
            ideal = min(max(t-phi,lo),hi)
            for j in range(-1,int(math.ceil((hi-lo)/step))+1):
                r = ideal if j==-1 else min(hi,lo+j*step)
                a = math.radians(t-r)
                score = math.sin(a)*n[0]+math.cos(a)*n[2]
                if j==-1 and score<cut[1]: break
                if score<cut[1] or (score<cut[0] and answer[i,1]==-1): continue
                status = -3
                q = solve(target,r,t)
                if all_limits(q,limits):
                    status = first_hit(q,geo,pairs)
                for col in range(2):
                    old = answer[i,col]
                    if score>=cut[col] and (old==-2 or (old==-3 and status>=0) or status==-1):
                        answer[i,col] = status
                if answer[i,0]==-1 or (answer[i,1]==-1 and j==-1 and score<cut[0]): break
    return answer

@njit
def all_limits(q,limits):
    for k in range(5):
        if q[k]<limits[k,0]-1e-9 or q[k]>limits[k,1]+1e-9: return False
    return True

def study(m,power=15,seed=812,step=2.):
    P,N,tags,weights,order = sample(m,power,seed)
    assert not len(m.static), 'Fixed interference must be resolved before counting reachable samples'
    status = classify(P,N,m.geo,m.dynamic,m.limits,*m.m.roll,step)
    names = {-1:'reached',-2:'angle',-3:'travel'}
    for k in np.unique(status[status>=0]):
        i,j = m.dynamic[k]
        def key(i):
            a,b = m.keys[i]
            return NAMES[b] if a=='hand' else a
        names[k] = key(i)+'/'+key(j)
    def summary(mask,scale=1.):
        w = weights[mask]*scale
        out = {'area_mm2':round(w.sum(),2),'samples':len(w)}
        for j,deg in enumerate(('20','30')):
            c = Counter()
            for k,v in zip(status[mask,j],w):
                c[names[k]] += v
            out[deg] = {k:round(100*v/w.sum(),3) for k,v in c.items()}
        return out
    return {**{tag:summary(tags==tag) for tag in sorted(set(tags))},
            'total':summary(slice(None)), 'excluding_flat':summary(~np.char.startswith(tags,'flat')),
            'half_count':summary(order<2**(power-1),2.)}


def facet(m,j,k):
    V = m.raw[j]
    l = 16 if j else 32
    inds = np.array([k,(k+1)%l])
    a = V[inds+(0 if j else 32)].mean(0)
    b = V[inds+64].mean(0)
    e = m.hulls[j].equations
    d = e[:,:3]@((a+b)/2)+e[:,3]
    assert abs(d.max())<1e-7
    return a*m.R+m.offset,b*m.R+m.offset,e[d.argmax(),:3]*m.R

def pattern(m,roll=4.,edge=.70):
    # Straight lines on actual planar facets. Inner faces start beyond the webs.
    strokes = []
    sign = int(m.R[0])
    def add(region,j,k,start,end,side):
        a,b,n = facet(m,j,k)
        p0,p1 = a+(b-a)*start,a+(b-a)*end
        t,r = 50.*side*sign,-roll*side*sign
        q0,q1 = [solve(p+GAP*n,r,t) for p in (p0,p1)]
        axis = np.radians(t-r)
        err = np.degrees(np.arccos(np.clip(n@[np.sin(axis),0,np.cos(axis)],-1,1)))
        assert err<=30, (region,err)
        strokes.append((region,j,q0,q1,n,err))
    for side in [-1,0,1]:
        if side==0:
            for k in range(4,12):
                add(('palm' if m.flip else 'back')+str(k),0,31-k if m.flip else k,.04,.9,side)
            for j in range(1,6):
                add(NAMES[j]+(' underside' if m.flip else ' top'),j,3 if m.flip else 12,
                    .32 if j==1 else .25,.94 if j!=3 else .84,side)
        else:
            label = ' radial' if side>0 else ' ulnar'
            k = 0 if side>0 else 15
            add('edge'+label,0,31-k if m.flip else k,edge if side>0 else .1,.89,side)
            for j in range(1 if side==1 else 2,6):
                k = 14 if side>0 else 9
                if m.flip: k = 15-k
                add(NAMES[j]+label,j,k,.48 if j!=1 else .38,.94 if j!=3 else .84,side)
    q = m.park.copy()
    legs = []
    def move(target,kind,stroke=None):
        nonlocal q
        if not np.allclose(target,q):
            legs.append((kind,q.copy(),target.copy(),stroke))
            q = target.copy()
    def up(a):
        b = a.copy()
        b[3] = 82
        return b
    move(up(q),'depart')
    for s in strokes:
        label,j,a,b,n,err = s
        for i,kind in [(0,'roll'),(4,'flip')]:
            dest = q.copy()
            dest[i] = a[i]
            move(dest,kind)
        if np.linalg.norm(q[1:3]-b[1:3]) < np.linalg.norm(q[1:3]-a[1:3]):
            a,b = b,a
        move(up(a),'transfer')
        move(a,'lower')
        move(b,'draw',s)
        move(up(b),'lift')
    for i,kind in [(4,'flip'),(0,'roll')]:
        dest = q.copy()
        dest[i] = 0
        move(dest,kind)
    move(up(m.park),'return')
    move(m.park,'park')
    return legs

def poses(legs,spacing=2.,degrees=1.):
    yield 'park',legs[0][1],None,False
    for kind,q0,q1,s in legs:
        delta = abs(q1-q0)
        # Always include the joint midpoint.
        steps = 2*max(1,math.ceil(max(delta[1:4].max()/spacing,delta[::4].max()/degrees)/2))
        for k in range(1,steps+1):
            yield kind,q0+(q1-q0)*(k/steps),s,bool(k%2)

@njit
def sweep_pairs(W,U,B,C,ix,pairs,moving,tol):
    out = np.zeros(len(pairs),np.bool_)
    both = B.copy()
    for i in range(len(B)):
        if moving[i]:
            for j in range(3):
                both[i,j] = min(B[i,j],C[i,j])
                both[i,j+3] = max(B[i,j+3],C[i,j+3])
    for k in range(len(pairs)):
        i,j = pairs[k]
        if moving[i]==moving[j] or not within(both[i],both[j],tol): continue
        if moving[j]: i,j = j,i
        swept = np.vstack((W[ix[i]:ix[i+1]],U[ix[i]:ix[i+1]]))
        out[k] = near(swept,W[ix[j]:ix[j+1]],tol)
    return out

def segment(m,a,b):
    idx = np.flatnonzero(abs(a-b)>1e-10)
    if not len(idx): return []
    # Translation affects nested stages, but simultaneous beam/head moves
    # have two velocities. Group pairs by their relative translation.
    W,B = place(a,m.geo)
    U,C = place(b,m.geo)
    g = m.geo[2]
    if len(idx)==1:
        k = idx[0]
        moving = (g==1) if k==0 else (g>=k+1)
        extra = 0.
        if k in (0,4):
            extra = 180*(1-math.cos(math.radians(a[k]-b[k])/2))
        p = m.dynamic
        return [m.pairname(x) for x in p[sweep_pairs(W,U,B,C,m.ix,p,moving,TOL+extra)]]
    assert 0 not in idx and 4 not in idx
    return [m.pairname(x) for x in m.dynamic[translation_pairs(W,U,B,C,m.ix,m.dynamic)]]

@njit
def translation_pairs(W,U,B,C,ix,pairs):
    out = np.zeros(len(pairs),np.bool_)
    for k in range(len(pairs)):
        i,j = pairs[k]
        possible = True
        for d in range(3):
            if (min(B[i,d]-B[j,d+3],C[i,d]-C[j,d+3])>TOL or
                min(B[j,d]-B[i,d+3],C[j,d]-C[i,d+3])>TOL):
                possible = False
                break
        if not possible: continue
        v = C[i,:3]-B[i,:3]-C[j,:3]+B[j,:3]
        A = W[ix[i]:ix[i+1]]
        out[k] = near(np.vstack((A,A+v)),W[ix[j]:ix[j+1]],TOL)
    return out

def ray_interval(v,start,end):
    e = ConvexHull(v).equations
    d,h = e[:,:3]@(end-start),e[:,:3]@start+e[:,3]
    if (h[abs(d)<1e-10]>1e-8).any(): return None
    lo = max(0,np.max(-h[d < -1e-10]/d[d < -1e-10],initial=-np.inf))
    hi = min(1,np.min(-h[d > 1e-10]/d[d > 1e-10],initial=np.inf))
    if lo>hi: return None
    return [float((1-x)*np.linalg.norm(end-start)) for x in (lo,hi)]

def camera(m,W,B,q):
    a = math.radians(q[4])
    d = np.array([math.sin(a),0.,math.cos(a)])
    tip = np.array([q[2],q[1]-66.,q[3]+62.])-62*d
    lens = tip+45.9*d-[0.,46.,0.]
    ray = np.stack([lens,tip])
    b = bounds(ray)
    candidates = np.flatnonzero(((B[:,:3]<=b[3:]+TOL)&(B[:,3:]>=b[:3]-TOL)).all(1))
    return [m.labels[i] for i in candidates if near(ray,m.view(W,i),TOL)]

def pull(m,q,bodypairs,height=82.):
    # Raise the real slide vertically (including servo, camera and bracket),
    # checking the complete lift. Also test with everything but the nozzle frozen.
    top = q.copy()
    top[3] = max(top[3],height)
    rise = segment(m,q,top)
    def withdraw(W,B):
        U = W.copy()
        for i in m.body:
            m.view(U,i)[:,1] -= 360.
        C = B.copy()
        C[m.body,1] -= 360.
        C[m.body,4] -= 360.
        hits = sweep_pairs(W,U,B,C,m.ix,bodypairs,np.isin(np.arange(m.n),m.body),TOL)
        return [m.pairname(p) for p in bodypairs[hits]]
    actual = withdraw(*place(top,m.geo))
    W,B = place(q,m.geo)
    frozen = [p for p in withdraw(W,B) if '/nozzle.' not in p]
    return rise,actual,frozen

def gap(A,B,upper=200):
    lo,hi = 0.,upper
    for _ in range(28):
        mid = (lo+hi)/2
        if near(A,B,mid): hi = mid
        else: lo = mid
    return round(hi,5)

def assembly(m):
    v = lambda name:m.v[m.labels.index(name)]
    a,b = map(v,('nozzle.0','cradle.6'))
    lens,tip = np.array(m.m.lens[1]),np.array(m.m.tip[1])
    return dict(
        shaft_stop_gap=gap(b,v('shaft.0')),
        ring_lateral_ridge_to_plate=gap(v('cradle.9'),v('cradle.0')),
        stop_to_post_y=round(166.-b[:,1].max(),4),
        middle_to_stop_y=round(b[:,1].min()-v('hand.3')[:,1].max(),4),
        slab_above_plate=round(v('hand.0')[:,2].min()+.3,4),
        lowest_finger_above_ridge=round(min(v(f'hand.{j}')[:,2].min() for j in range(2,6))-4,5),
        minimal_finger_ridge_sweep_gap=min(gap(np.vstack([v(f'hand.{j}'),v(f'hand.{j}')-[0,360,0]]),
                                   v(f'cradle.{k}')) for j in range(2,6) for k in (7,8,9)),
        pivot_pin_gap=gap(v('lift.1'),v('nozzle.2')),
        servo_to_slide=gap(v('lean_servo.0'),v('lift.0')),
        side_to_base=gap(v('side.0'),v('floor.0')),
        ray_taper_distances_from_tip=ray_interval(a,lens,tip),
        loose_at_zero_tolerance=m.loose(m.park,TOL),
        allowed_home_contacts=[m.pairname(p) for p in m.home_contact
                                    if tuple(p) in m.allowed and m.keys[p[0]][0]!=m.keys[p[1]][0]])

def witness(q,i,kind):
    return {'index':i,'move':kind,'q':q.round(5).tolist()}

def audit(m,legs,spacing=2.,degrees=1.):
    problems = defaultdict(Counter)
    first = defaultdict(dict)
    obscured = []
    def log(kind,items):
        for item in items:
            problems[kind][item] += 1
            if item not in first[kind]:
                first[kind][item] = witness(q,i,move)
    bodypairs = np.array([(i,j) for i in m.body for j in m.hardware])
    static = [m.pairname(p) for p in m.static]
    cams,steps = Counter(),Counter()
    stroke_info = []
    draws,pulls,midpoints = 0,0,0
    strict_loose = Counter()
    prev = None
    worst_error,worst_angle = 0.,0.
    extremes = np.stack([m.box[:3],m.box[3:]]).astype(float)
    for i,(move,q,s,mid) in enumerate(poses(legs,spacing,degrees)):
        W,B = place(q,m.geo)
        steps[move]+=1
        midpoints+=int(mid)
        if not all_limits(q,m.limits): log('limits',['mechanical'])
        if not m.m.roll[0]<=q[0]<=m.m.roll[1]: log('limits',['roll comfort'])
        if move=='draw' and q[4] not in m.m.stops: log('limits',['lean stop'])
        log('contact',static+[m.pairname(p) for p in m.dynamic[pairs_at(W,B,m.ix,m.dynamic,TOL)]])
        if prev is not None:
            log('swept_to_pose',segment(m,prev,q))
        prev = q
        edges = m.links[pairs_at(W,B,m.ix,m.links,CONNECT)]
        labels = m.components.copy()
        for x,y in edges:
            if labels[x]!=labels[y]:
                labels[labels==labels[y]]=labels[x]
        log('loose',[m.labels[j] for j in m.hardware if labels[j]!=labels[0]])
        strict = join_graph(m.n,np.vstack([m.touching,m.links[pairs_at(W,B,m.ix,m.links,TOL)]]))
        strict_loose.update(m.labels[j] for j in m.hardware if strict[j]!=strict[0])
        exterior = ((B[:,:3]<m.box[:3]-TOL)|(B[:,3:]>m.box[3:]+TOL)).any(1)
        log('outside',[m.labels[j] for j in np.where(exterior)[0]])
        extremes[0] = np.minimum(extremes[0],B[m.hardware,:3].min(0))
        extremes[1] = np.maximum(extremes[1],B[m.hardware,3:].max(0))
        blockers = camera(m,W,B,q)
        cams.update(blockers)
        for label in blockers:
            if label=='nozzle.0': continue
            M = m.m.fk(dict(zip(JOINTS,q)))['nozzle']
            lens,tip = core.ap(M,m.m.lens[1]),core.ap(M,m.m.tip[1])
            obscured.append(dict(**witness(q,i,move),blocker=label,stroke=s[0] if s else None,
                distances_from_tip=ray_interval(m.view(W,m.labels.index(label)),lens,tip)))
        log('ray_other',[x for x in blockers if x!='nozzle.0'])
        if i%10==0 or move=='park' and np.allclose(q,m.park):
            pulls+=1
            for kind,hits in zip(('lift_off','withdraw','frozen_except_nozzle'),pull(m,q,bodypairs)):
                log(kind,hits)
        if move=='draw':
            draws+=1
            name,j,a,b,n,ang = s
            T = m.m.fk(dict(zip(JOINTS,q)))
            H = np.linalg.inv(T['hand'])@T['nozzle']
            point = core.ap(H,m.m.tip[1])
            err = np.degrees(np.arccos(np.clip(H[:3,2]@n,-1,1)))
            worst_angle = max(err,worst_angle)
            skin = (point-GAP*n-m.offset)*m.R
            e = m.hulls[j].equations
            worst_error = max(worst_error,abs((e[:,:3]@skin+e[:,3]).max()))
            if err>30+1e-7: log('angle',[name])
            if any((h.equations[:,:3]@skin+h.equations[:,3]).max()<-1e-7
                   for k,h in enumerate(m.hulls) if k!=j):
                log('buried',[name])
    for move,a,b,s in legs:
        if move=='draw':
            stroke_info.append(dict(name=s[0],angle=round(s[-1],3),start=a.round(5).tolist(),
                                    end=b.round(5).tolist(),length=round(np.linalg.norm(a-b),3)))
    return dict(poses=i+1,midpoints=midpoints,pulls=pulls,draws=draws,steps=dict(steps),
                strokes=stroke_info,max_angle=round(worst_angle,5),max_surface_error=worst_error,
                camera_blocks=dict(cams),skin_occlusions=obscured,strict_loose=dict(strict_loose),counts={k:dict(v) for k,v in problems.items()},first=dict(first),
                hardware_bounds=extremes.round(4).tolist(),
                roll_lean_travel=np.sum([abs(b-a)[::4] for _,a,b,s in legs],axis=0).tolist())

def extra_escape(m):
    """Stress the roll extremes and side draws beyond the pattern."""
    bodypairs = np.array([(i,j) for i in m.body for j in m.hardware])
    P,N,_,_,_ = sample(m,12,4201)
    totals = Counter()
    first = {}
    for r in np.linspace(*m.m.roll,6):
        for t in m.m.stops:
            a = np.radians(t-r)
            mask = N@np.array([np.sin(a),0.,np.cos(a)])>=math.cos(math.pi/6)
            for j in np.where(mask)[0][::3]:
                q = solve(P[j]+GAP*N[j],r,t)
                if not all_limits(q,m.limits) or first_hit(q,m.geo,m.dynamic)!=-1: continue
                totals['tested']+=1
                probes = pull(m,q,bodypairs)
                if probes[0] or probes[1]:
                    higher = pull(m,q,bodypairs,89.9)
                    totals['still_blocked_at_89.9'] += int(bool(higher[0] or higher[1]))
                for what,items in zip(['lift_off','withdraw','frozen_except_nozzle'],probes):
                    if items:
                        totals[what]+=1
                        first.setdefault(what,dict(q=q.round(6).tolist(),hits=items,
                                                  skin=P[j].round(6).tolist(),normal=N[j].round(6).tolist()))
    return dict(counts=dict(totals),first=first)

def stress(m):
    trial = pattern(m,12.,.57)
    failed = {}
    for i,(kind,q,s,mid) in enumerate(poses(trial)):
        if kind!='draw': continue
        for hit in m.hits(q):
            if (s[0],hit) not in failed:
                failed[s[0],hit] = dict(**witness(q,i,kind),stroke=s[0],hit=hit,angle=round(s[-1],4))
    q = np.array([0.,-30.,0.,82.,0.])
    W,B = place(q,m.geo)
    def box(label): return B[m.labels.index(label)].tolist()
    probe = dict(q=q.tolist(),hits=m.hits(q),camera=box('nozcam.0'),header=box('front.2'))
    q[1]=-15.
    probe['after_beam_minus15']=m.hits(q)
    low = np.array([0.,-70.,0.,60.,0.])
    return dict(rejected_draws=list(failed.values()),front_probe=probe,
                low_beam=dict(q=low.tolist(),hits=m.hits(low)),escape=extra_escape(m))

def trap(m):
    bp = np.array([(i,j) for i in m.body for j in m.hardware])
    samples = []
    for roll,z in [(50.,82.),(50.,89.9),(50.,90.),(45.,89.9)]:
        q = np.array([roll,40.,-23.,z,0.])
        W,B = place(q,m.geo)
        v = m.view(W,m.body[1])
        draw = dict(q=q.tolist(),initial=m.hits(q),thumb_zmax=v[:,2].max(),
                    withdraw=pull(m,q,bp)[1],intervals={})
        for label in ['head.6','nozzle.0']:
            tool = m.view(W,m.labels.index(label))
            # Solve exact entry/exit on half spaces. The hand point at
            # withdrawal d is inside iff its preimage (x,y+d,z) is inside.
            from scipy.optimize import linprog
            A,E = ConvexHull(v).equations,ConvexHull(tool).equations
            constraints = np.vstack((np.c_[A[:,:3],A[:,1]],np.c_[E[:,:3],np.zeros(len(E))]))
            rhs = -np.r_[A[:,3],E[:,3]]
            interval = []
            for sign in [1,-1]:
                result = linprog([0,0,0,sign],A_ub=constraints,b_ub=rhs,
                                 bounds=[(None,None)]*3+[(0,360)])
                if result.status==2: break
                assert result.success
                interval.append(round(float(result.x[3]),5))
            if interval: draw['intervals'][label] = interval
        samples.append(draw)
    return samples

def run_case(size,f):
    m = Model(size,f)
    data = dict(assembly=assembly(m),path=audit(m,pattern(m)),stress=stress(m))
    if size=='large' and f: data['high_roll_pull'] = trap(m)
    counts = study(m,16,812,1.)
    alt = study(m,15,1312,1.)
    differences = []
    for threshold in ('20','30'):
        main = counts['total'][threshold]['reached']
        for other in [counts['half_count'],alt['total']]:
            differences.append(100*abs(main-other[threshold]['reached'])/main)
    data.update(reach=counts,other_seed=alt['total'],max_relative_change_pct=max(differences))
    return data

def main():
    result = dict(joint_order=JOINTS,units='mm, degrees, percent of row area',
        sampled_hull_points=[32768,65536],seeds=[812,1312],roll_grid_deg=1,
        method='Conditional pose reach. Unobstructed 1 mm normal offset, angle and travel. Excludes path, sight and withdrawal requirements.',
        motion='Joint linear, max 2 mm per axis and 1 degree, lifts at 82 mm. Pull 360 mm along -Y every tenth sample plus final park.',
        box_xyz=[[-215,-150,-98],[215,292,270]],sessions={})
    for size in SIZES:
        for f in (False,True):
            name = size+('_up' if f else '_down')
            data = run_case(size,f)
            result['sessions'][name] = data
            print(name,data['max_relative_change_pct'],flush=True)
    result['inputs'] = dict(sourced='a2.A2, core hulls, mach shell and joints, reach2 flip convention',
        assumed=dict(standoff_from_params=GAP, connect_mm=CONNECT, collision_epsilon_mm=TOL,
            flip='Mirror hand about X and Z, raise by original maximum hand Z. Arm unchanged.',
            skin='Exposed anatomical hand hulls including wrist. Split vertical facets equally.',
            ordering='Roll 0,4,0,-4,0 and lean 0,-50,0,50,0. Reverse signs for palm up.',
            exclusions='Only intentional home mating pairs and running ring bearings. No external skin exemptions.'),
        calculated='All session outputs. Empty failure categories have zero occurrences. Shape indices start at zero.')
    result['stability_pass'] = all(s['max_relative_change_pct']<5 for s in result['sessions'].values())
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    main()
