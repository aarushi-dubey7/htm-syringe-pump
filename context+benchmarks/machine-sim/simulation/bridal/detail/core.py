"""Links made of convex shapes, true joint motion, and checks on every pose. mm, Z up, fingertips +Y, forearm comes in from -Y, palm down at z=H0."""
import numpy as np, itertools
bx=lambda *a:('box',list(map(float,a)));rd=lambda *a:('rod',list(map(float,a)));ob=lambda *a:('obox',list(map(float,a)));cp=lambda *a:('cap',list(map(float,a)));sl=lambda *a:('slab',list(map(float,a)))
def unit(v): v=np.array(v,float);return v/np.linalg.norm(v)
def frame(u):
    u=unit(u);r=np.cross(u,[0,0,1.]);r=unit(r) if np.linalg.norm(r)>.05 else np.array([1.,0,0]);return r,np.cross(u,r),u
def verts(s):
    k,a=s;a=np.array(a)
    if k=='box': return np.array(list(itertools.product(*[(min(a[i],a[i+3]),max(a[i],a[i+3])) for i in range(3)])))
    if k in('rod','obox','cap'):
        p,q=a[:3],a[3:6];r,f,u=frame(q-p)
        if k=='obox': w,h=a[6]/2,a[7]/2;return np.array([e+i*w*r+j*h*f for e in(p,q) for i in(-1,1) for j in(-1,1)])
        t=np.arange(16)*np.pi/8;c=np.cos(t)[:,None]*r+np.sin(t)[:,None]*f
        if k=='rod': R=a[6]/2/np.cos(np.pi/16);return np.vstack([p+R*c,q+R*c])
        V=[]
        for e,R,s_ in((p,a[6],-1),(q,a[7],1)):
            for l in(0,.5,1.,1.4): V.append(e+R*(np.cos(l)*c+s_*np.sin(l)*u))
        return np.vstack(V)
    if k=='slab':  # y0,y1,z0,halfwidth,halfthick
        y0,y1,z0,A,B=a;t=np.linspace(0,2*np.pi,32,endpoint=False);c,s_=np.cos(t),np.sin(t);x=A*np.sign(c)*abs(c)**(2/2.6);z=z0+B+B*np.sign(s_)*abs(s_)**(2/2.6);return np.vstack([np.c_[x*g,0*x+y,z] for y,g in((y0,.75),(y0+35,1),(y1,1))])
def turn(o,ax,deg):
    o=np.array(o,float);u=unit(ax);t=np.radians(deg);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);R=np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K;M=np.eye(4);M[:3,:3]=R;M[:3,3]=o-R@o;return M
def slide(ax,d): M=np.eye(4);M[:3,3]=unit(ax)*d;return M
def seg(p0,q0,p1,q1):  # rigid move taking segment p0q0 onto p1q1 
    a,b=np.stack(frame(np.subtract(q0,p0)),1),np.stack(frame(np.subtract(q1,p1)),1);M=np.eye(4);M[:3,:3]=b@a.T;M[:3,3]=np.array(p1)-M[:3,:3]@np.array(p0);return M
def ap(M,P): return np.asarray(P,float)@M[:3,:3].T+M[:3,3]
def near(S):  # closest point of simplex to origin; returns point, kept vertices
    best=None
    for n in range(1,len(S)+1):
        for I in itertools.combinations(range(len(S)),n):
            Q=S[list(I)]
            if n==1: w=np.ones(1)
            else:
                D=(Q[1:]-Q[0]).T;G=D.T@D
                if np.linalg.det(G)<1e-9*np.trace(G)**len(G): continue
                l=np.linalg.solve(G,-D.T@Q[0]);w=np.r_[1-l.sum(),l]
            if (w<-1e-9).any(): continue
            x=w@Q;d=x@x
            if best is None or d<best[0]-1e-12: best=(d,x,Q)
    return best[1],best[2]
def dist(A,B):  # gap between convex point sets (0 = overlap)
    v=A.mean(0)-B.mean(0);S=np.zeros((0,3))
    for _ in range(40):
        w=A[np.argmin(A@v)]-B[np.argmax(B@v)]
        if v@v-v@w<1e-5*max(v@v,1e-6) and len(S): return np.sqrt(v@v)
        S=np.vstack([S,w]);v,S=near(S)
        if v@v<1e-6 or len(S)==4: return 0.
    return np.sqrt(v@v)
class Machine:
    def __init__(s,key,name): s.key,s.name=key,name;s.L=[];s.by={};s.ok=set();s.free={}
    def link(s,i,par,col,made,label,shapes,joint=None):
        l=dict(id=i,parent=par,color=col,made=made,label=label,shapes=shapes,joint=joint,V=[verts(x) for x in shapes]);s.L.append(l);s.by[i]=l
    def touch(s,*p):
        for a,b in p: s.ok.add(frozenset((a,b)))
    def fk(s,q):
        M={}
        for l in s.L:
            if l['id'] in q and isinstance(q[l['id']],np.ndarray) and q[l['id']].shape==(4,4): M[l['id']]=q[l['id']];continue
            T=M[l['parent']] if l['parent'] else np.eye(4);j=l['joint']
            if j:
                v=q.get(l['id'],0.);T=T@(turn(j[1],j[2],v) if j[0]=='turn' else slide(j[2],v))
            M[l['id']]=T
        return M
    def limits(s,q):
        return [f"{i}={q[i]:.1f} outside {l['joint'][3]}..{l['joint'][4]}" for i,l in s.by.items() if l['joint'] and i in q and not isinstance(q[i],np.ndarray) and not l['joint'][3]-1e-6<=q[i]<=l['joint'][4]+1e-6]
    def hits(s,M):
        """All overlapping shape pairs. Joined parts may overlap only where they already do in the home position (a pin in its hole)."""
        W={i:[ap(M[i],v) for v in l['V']] for i,l in s.by.items()};B={i:[(v.min(0),v.max(0)) for v in w] for i,w in W.items()};out=[]
        for a,b in itertools.combinations(s.by,2):
            joined=s.by[a]['parent']==b or s.by[b]['parent']==a or frozenset((a,b)) in s.ok
            for i,x in enumerate(W[a]):
                for j,y in enumerate(W[b]):
                    if (B[a][i][1]<B[b][j][0]).any() or (B[b][j][1]<B[a][i][0]).any() or joined and ('hand' not in (a,b) or 'forearm' in (a,b) or 'floor' in (a,b)) and (a,i,b,j) in s.home: continue
                    if dist(x,y)<.02: out.append((a,i,b,j,joined))
        return out
    home=frozenset()
    def loose(s,M,gap=2.1):  # every piece must connect, through touching pieces, to the floor
        N=[(l['id'],i,ap(M[l['id']],v)) for l in s.L for i,v in enumerate(l['V'])];B=[(v.min(0)-gap,v.max(0)+gap) for _,_,v in N]
        seen={0};todo=[0]
        while todo:
            i=todo.pop()
            for j in range(len(N)):
                if j in seen or N[j][0]=='hand' and N[i][0]!='hand' and 0: continue
                if (B[i][1]<B[j][0]).any() or (B[j][1]<B[i][0]).any(): continue
                if 'hand' in(N[i][0],) and N[j][0] not in('hand','forearm'): continue
                if dist(N[i][2],N[j][2])<gap: seen.add(j);todo.append(j)
        return [(N[j][0],N[j][1]) for j in range(len(N)) if j not in seen]
    multi=();done={}
# ---- the shared hand (about 185 x 84 x 27 mm, resting at z=0)
def setsize(name):
    global S,FI,HAND,ARM,HA,HB
    S=dict(small=(69/84,154/185,24/27),medium=(1.,1.,1.),large=(91/84,200/185,33/27))[name];x,y,z=S;f=lambda p:(p[0]*x,p[1]*y,p[2]*z);HA,HB=42*x,13.5*z
    FI={k:(f(a),f(b),r*z,t*z) for k,(a,b,r,t) in dict(thumb=((36,-45,12),(74,2,10),11,9),index=((28,38,14),(42,108,12),9.5,7.5),middle=((9,42,14),(12,122,12),9.5,7.5),ring=((-10,40,14),(-17,112,12),9,7),little=((-28,32,13),(-44,88,11),8,6.5)).items()}
    HAND=[sl(-55*y,42*y,0,HA,HB)]+[cp(*a,*b,r,t) for a,b,r,t in FI.values()]+[cp(*f((0,-56,17.5)),*f((0,-80,21.5)),17*z,21*z)];ARM=[cp(*f((0,-78,21.5)),0,-245,32.5*z,21*z,32*z)]
setsize('medium')
def skin(x,y,top=1):
    A,B,m=HA,HB,2.6;x=float(np.clip(x,-A*.9999,A*.9999));h=B*(1-abs(x/A)**m)**(1/m);nx=np.sign(x)*abs(x/A)**(m-1)/A;nz=(h/B)**(m-1)/B;return np.array([x,y,B+top*h]),unit([nx,0,top*nz])
def fing(k,t,side=0.):
    a,b,r,e=FI[k];a,b=np.array(a),np.array(b);u=unit(b-a);s=unit(np.cross(u,[0,0,1.]));n=np.cos(np.radians(side))*np.cross(s,u)+np.sin(np.radians(side))*s;return a+(b-a)*t+(r+(e-r)*t)*n,n
def strokes(palm=False):
    c=[]
    for k in range(5):
        for u in np.linspace(0,2*np.pi,7): r=5+9*(1-np.cos(u))/2;w=k*2*np.pi/5+.35*np.sin(u);c.append(skin(r*np.cos(w),-6+r*np.sin(w)))
    q=np.radians(np.linspace(0,78,14));edge=[skin(-HA*np.sin(a)**(2/2.6),2+10*np.sin(3*a)) for a in q]
    S=[('Flower on the back of the hand',c),('Line over the edge of the hand',edge),('Line along the index finger',[fing('index',t) for t in np.linspace(.12,.92,9)]),('Line along the thumb',[fing('thumb',t,s) for t,s in zip(np.linspace(.25,.9,8),np.linspace(-25,35,8))])]
    if palm: S.append(('Circle on the palm, from below',[skin(12*np.cos(u),-6+12*np.sin(u),-1) for u in np.linspace(0,2*np.pi,12)]))
    return S
