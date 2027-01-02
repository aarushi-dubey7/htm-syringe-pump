"""Weight and balance point, worked out from the part descriptions by random sampling (a check that does not use either CAD program)."""
import numpy as np, sys
from pump import *
from partdown import *
RHO={'PETG':.97,'Polypropylene':.905,'Henna paste':1.15,'Nitrile rubber':1.2,'Motor iron and copper':4.3,'6061-T6':2.7,'1018 steel':7.87,'304 stainless':7.93,'ABS':1.05}   # PETG at 5 walls and 40% infill
rng=np.random.default_rng(1)
def poly_in(p,u,v):
    p=[(float(a),float(b)) for a,b in p]
    r=np.zeros(len(u),bool); j=len(p)-1
    for i in range(len(p)):
        (a,b),(c,d)=p[i],p[j]; 
        if b!=d: r^=((b>v)!=(d>v))&(u<(c-a)*(v-b)/(d-b)+a)
        j=i
    return r
def inside(k,a,X,Y,Z):
    a=[x if isinstance(x,(tuple,list)) else float(x) for x in a]
    if k=='box': return (X>a[0])&(X<a[1])&(Y>a[2])&(Y<a[3])&(Z>a[4])&(Z<a[5])
    if k=='boxy': return (X>a[0])&(X<a[1])&(Z>a[2])&(Z<a[3])&(Y>a[4])&(Y<a[5])
    if k=='cylz': return (np.hypot(X-a[0],Y-a[1])<a[2]/2)&(Z>a[3])&(Z<a[4])
    if k=='hexz': q=[abs((X-a[0])*math.cos(t)+(Y-a[1])*math.sin(t)) for t in(math.pi/2,math.pi/6,5*math.pi/6)]; return (np.max(q,0)<a[2]/2)&(Z>a[3])&(Z<a[4])
    if k=='cyly': return (np.hypot(X-a[0],Z-a[1])<a[2]/2)&(Y>a[3])&(Y<a[4])
    if k=='cylx': return (np.hypot(Y-a[0],Z-a[1])<a[2]/2)&(X>a[3])&(X<a[4])
    if k=='prismx': return poly_in(a[0],Y,Z)&(X>a[1])&(X<a[2])
    if k=='prismy': return poly_in(a[0],X,Z)&(Y>a[1])&(Y<a[2])
    if k=='rev': return poly_in(a[2],np.hypot(X-a[0],Y-a[1]),Z)
def props(p,N=400000):
    b=[]
    for m,nm,k,a,w in p.ops:
        if m=='-': continue
        if k=='box': q=a[:6]
        elif k=='boxy': q=(a[0],a[1],a[4],a[5],a[2],a[3])
        elif k in('cylz','hexz'): r=a[2]*.6; q=(a[0]-r,a[0]+r,a[1]-r,a[1]+r,a[3],a[4])
        elif k=='rev': r=max(t[0] for t in a[2]); z=[t[1] for t in a[2]]; q=(a[0]-r,a[0]+r,a[1]-r,a[1]+r,min(z),max(z))
        elif k=='prismx': y=[t[0] for t in a[0]]; z=[t[1] for t in a[0]]; q=(a[1],a[2],min(y),max(y),min(z),max(z))
        else: x=[t[0] for t in a[0]]; z=[t[1] for t in a[0]]; q=(min(x),max(x),a[1],a[2],min(z),max(z))
        b.append([float(v) for v in q])
    b=np.array(b); lo=b[:,::2].min(0); hi=b[:,1::2].max(0); P=lo+(hi-lo)*rng.random((N,3)); X,Y,Z=P.T; s=np.zeros(N,bool)
    for m,nm,k,a,w in p.ops: t=inside(k,a,X,Y,Z); s=s|t if m=='+' else s&~t
    v=np.prod(hi-lo)*s.mean(); return v,P[s].mean(0)
def total(full):
    M=0; C=np.zeros(3)
    for k in order:
        if k in STOCK: continue
        v,c=props(parts[k]); 
        if k in('pusher','nut_top','nut_low','spring','slide_1','slide_2','plunger','rubber','knob_pusher'): c=c+[0,0,40 if full else 0]
        if k=='henna' and not full: continue
        m=v*RHO[parts[k].mat]/1000; M+=m; C+=m*c
        if full and '-v' in sys.argv: print(f'{k:16s}{v:9.0f} mm3 {m:7.1f} g')
    for nm,k,par,o,up in SCR:
        v,c=props(parts[k],60000); m=v*RHO[parts[k].mat]/1000; c=np.array(o,float)+np.array(up,float)*c[2]+([0,0,40 if full else 0] if par in('pusher','knob_pusher') else 0); M+=m; C+=m*c
    return M,C/M
if __name__=='__main__':
    for f_ in(True,False): M,c=total(f_); print('full' if f_ else 'empty',f'{M:.0f} g, balance point x {c[0]:.1f}, y {c[1]:.1f}, z {c[2]:.1f} mm from the tip')
