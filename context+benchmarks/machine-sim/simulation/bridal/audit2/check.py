import sys,json,collections;import core;from mach import *
def home(m):
    p,n=strokes()[0][1][0];r=m.ik(p+n*20,n);q=r[0];z=q if m.free else {i:0. for i in q}
    m.home=frozenset();return frozenset(h[:4] for h in m.hits(m.fk(z)) if h[4] and ('hand' not in (h[0],h[2]) or 'forearm' in (h[0],h[2])))
def path_(m):
    S=strokes(getattr(m,'palm',False));P=[];sy,sx=core.S[1],core.S[0]
    for i,(nm,pts) in enumerate(S):
        if i:
            a,b=S[i-1][1][-1],pts[0];mv='Moving to the next line'
            if nm.startswith('Circle'):
                th=np.degrees(np.arctan2(a[1][0],a[1][2]));Y=62*sy;P+=[(a[0]+a[1]*d,a[1],0,mv) for d in(14,30)]
                go=lambda t:np.array([72*sx*sn(t),Y,13.5+(72*sx if abs(sn(t))>.5 else 52)*cs(t)]);s=a[0]+a[1]*30;e=go(th)
                P+=[(s+(e-s)*u,a[1],0,mv) for u in(.25,.5,.75)]+[(go(t),np.array([sn(t),0,cs(t)]),0,'Moving round to the palm') for t in np.linspace(th,180,22)]
                f=b[0]+b[1]*24;s=go(180);P+=[(s+(f-s)*u,unit([1e-3,0,-1.]),0,mv) for u in(.25,.5,.75,1)]+[(b[0]+b[1]*12,b[1],0,mv)]
            else:
                P+=[(a[0]+a[1]*14,a[1],0,mv)]
                for t in np.linspace(0,1,9): P.append(((1-t)*(a[0]+a[1]*getattr(m,'lift',32))+t*(b[0]+b[1]*getattr(m,'lift',32))+[0,0,getattr(m,'hop',12)*np.sin(np.pi*t)],unit((1-t)*a[1]+t*b[1]+[0,0,1e-3]),0,mv))
                P+=[(b[0]+b[1]*14,b[1],0,mv)]
        for j,(p,n) in enumerate(pts):
            if j and np.linalg.norm(p-pts[j-1][0])<16: q,o=pts[j-1];P.append(((p+q)/2+unit(n+o)*1.1,unit(n+o),2,nm))
            P.append((p+n*1.,n,1,nm))
    if getattr(m,'palm',False):  # go back the way it came before parking
        i0=next(i for i,x in enumerate(P) if x[3]=='Moving round to the palm');i1=max(i for i,x in enumerate(P) if x[2]==0);P+=[(p,n,0,'Going back round to park') for p,n,_,_ in P[i1:i0-6:-1]]
    if not getattr(m,'palm',False): p,n,_,_=P[-1];P+=[(p+n*13,n,0,'Lifting clear to park'),(p+n*13+[0,0,18],n,0,'Lifting clear to park'),(p+n*13+[0,0,28],n,0,'Lifting clear to park')]
    p,n,_,_=P[0];P=[(p+n*14+[0,0,14],n,0,'Coming in from park')]+P
    if getattr(m,'poseq',None): P+=[(p+n*13+[0,0,18],unit(n*(1-t)+np.array([0,0,1.])*t),0,'Levelling the head to park') for t in(.34,.67,1.)]
    return P
def see(m,M,a,b,skip,trim=4):
    d=unit(b-a);s=verts(cp(*a,*(b-d*trim),.15,.15))
    lo,hi=s.min(0),s.max(0)
    for l in m.L:
        if l['id'] in skip: continue
        for v in l['V']:
            w=ap(M[l['id']],v)
            if (w.max(0)<lo).any() or (w.min(0)>hi).any(): continue
            if dist(s,w)<.01: return l['id']
    return None
def plan(m,path):
    # choose tool turns for the whole drawing at once, so the wrist never spins round in the middle of a line
    C=[m.cands(p,n) for p,n,_,_ in path];B=[];cost=None
    for j,((p,n,pen,_),c) in enumerate(zip(path,C)):
        e=np.degrees(np.arccos(np.clip(np.array([d for _,_,d in c])@n,-1,1)));own=(np.maximum(e-18,0)*2+e*.05)*(1 if pen else .03);X=np.array([s for s,_,_ in c])
        if cost is None: cost=own;B.append(None)
        else:
            t=((np.abs(X[:,None]-Y[None]).sum(2))*(3 if pen and path[j-1][2] else .5))+cost[None];b=t.argmin(1);cost=t.min(1)+own;B.append(b)
        Y=X
    i=int(cost.argmin());o=[]
    for j in range(len(path)-1,-1,-1):
        o.append(C[j][i][1:]); i=B[j][i] if j else 0
    return o[::-1]
def run(k,verbose=1,size='medium'):
    core.setsize(size);m=ALL[k]();m.home=home(m)|getattr(m,'extra',set());m.ok.add(frozenset(('floor','hand')));m.home|={('floor',0,'hand',x) for x in range(8)};path=path_(m);C=collections.Counter
    H=C();ang=[];miss=[];lim=[];te=0;P=[];F=C();cam=C();nc=0;m.first={};PL=plan(m,path) if hasattr(m,'cands') else None;dev=0;out_=C();jump=0;pj=0;first=None;last=None
    for j,(p,n,pen,nm) in enumerate(path):
        r=PL[j] if PL else m.ik(p,n)
        if r is None: miss.append((j,nm,np.round(p).tolist()));continue
        q,d=r;M=m.fk(q);l=m.limits(q)
        if l: lim.append((j,l))
        T=M[m.tip[0]];tip=ap(T,m.tip[1]);dw=T[:3,:3]@np.array(m.tip[2]);HM=M['hand'];te=max(te,np.linalg.norm(tip-ap(HM,p)));e=np.degrees(np.arccos(np.clip(dw@(HM[:3,:3]@n),-1,1)))
        if pen==1: ang.append((nm,e))
        if last:  # joints must move smoothly: also test halfway between neighbouring poses, in joint space
            for i in q:
                if not isinstance(q[i],np.ndarray) and m.by[i]['joint'][0]=='turn': jump=max(jump,abs(q[i]-last[i]))
            if pen and path[j-1][2]: pj=max(pj,max(abs(q[i]-last[i]) for i in q if not isinstance(q[i],np.ndarray) and m.by[i]['joint'][0]=='turn'))
            if not m.free:
                N=m.fk({i:(q[i]+last[i])/2 for i in q})
                if pen and path[j-1][2]: dev=max(dev,np.linalg.norm(ap(N[m.tip[0]],m.tip[1])-(ap(N['hand'],(p+path[j-1][0])/2))))
                for a,i,b,g,jn in m.hits(N): H[(a,b)]+=1;m.first.setdefault((a,b),(j-.5,i,g,nm))
        last=q
        if first is None: first=q
        for a,i,b,g,jn in m.hits(M): H[(a,b)]+=1;m.first.setdefault((a,b),(j,i,g,nm))
        for f in m.loose(M): F[f]+=1
        if pen==1:
            nc+=1;b=see(m,M,ap(M[m.lens[0]],m.lens[1]),tip,(m.lens[0],))
            if b: cam[b]+=1
        x0,x1,y0,y1,z0,z1=m.box
        for o in [l['id'] for l in m.L if l['id'] not in('side','forearm','phone','phone_arm','stop','hand') and any((ap(M[l['id']],v).min(0)<[x0-1,y0-1,z0-1]).any() or (ap(M[l['id']],v).max(0)>[x1+1,y1+1,z1+1]).any() for v in l['V'])]: out_[o]+=1
        P.append((nm,pen,M,e))
        if j%3==0:  # pull the hand straight out from this pose, nozzle lifted out of the way of its own touch point
            axis=HM[:3,:3]@np.array([0,-1.,0])
            hv=[ap(HM,v) for v in m.by['hand']['V']];ot=[(l['id'],i,ap(M[l['id']],v)) for l in m.L if l['id'] not in('hand','forearm','nozzle','floor') for i,v in enumerate(l['V'])]
            for s in range(6,240,12):
                for u in hv:
                    w=u+axis*s;lo,hi=w.min(0),w.max(0)
                    for a,i,v in ot:
                        if (v.max(0)<lo).any() or (v.min(0)>hi).any(): continue
                        if dist(w,v)<.02: out_[('PULL-OUT BLOCKED BY',a)]+=1
    q=m.park()
    for ends,(p0,n0) in((last,path[-1][:2]),(first,path[0][:2])):  # the moves to and from parking
        if ends is None or first is last and ends is first: continue
        for t in np.linspace(.04,.96,24):
            if m.free:
                a=np.array(p0)+(np.array([0,0,25.]) if ends is first else 0);b=ap(m.fk(q)[m.tip[0]],m.tip[1]);r=m.ik(a+(b-a)*t,unit(np.array(n0)*(1-t)+np.array([0,0,1.])*t));
                if r is None: miss.append(('park',t));continue
                N=m.fk(r[0])
            else: N=m.fk({i:ends[i]+(q[i]-ends[i])*t for i in q})
            for a_,i,b_,g,_ in m.hits(N): H[(a_,b_)]+=1;m.first.setdefault((a_,b_),('parking',round(float(t),2),i,g))
    M=m.fk(q) ;pv=C();ph=m.hits(M);n=0
    x0,x1,y0,y1,z0,z1=m.box
    for l in m.L:
        if l['id'] not in('side','forearm','phone','phone_arm','stop','hand') and any((ap(M[l['id']],v).max(0)>[x1+1,y1+1,z1+1]).any() or (ap(M[l['id']],v).min(0)<[x0-1,y0-1,z0-1]).any() for v in l['V']): out_[('PARKED OUTSIDE',l['id'])]+=1
    if m.limits(q): lim.append(('park',m.limits(q)))
    for nm,s in strokes():
        for p,nn in s:
            if nn[2]>.25: n+=1;pv[see(m,M,np.array(m.cam),ap(M['hand'],p+nn*1.5),('phone','phone_arm'),0)]+=1
    if verbose:
        x0,x1,y0,y1,z0,z1=m.box;print(f'== {k} {size} {m.name} | box {x1-x0+6:.0f}x{y1-y0+24:.0f}x{z1-z0:.0f} | poses {len(path)} missed {len(miss)} | tip error {te:.4f} | rod error {getattr(m,"err",0):.0e} | biggest joint step {jump:.0f} deg, {pj:.0f} while drawing, path bow {dev:.2f} mm')
        print('   angles:',{nm[:12]:f'{sum(e<=20.01 for a,e in ang if a==nm)}/{sum(a==nm for a,e in ang)} max {max(e for a,e in ang if a==nm):.0f}' for nm in dict.fromkeys(a for a,_ in ang)})
        print(f'   webcam sees tip {nc-sum(cam.values())}/{nc}',dict(cam),f'| phone, parked, sees {pv[None]}/{n}',{a:b for a,b in pv.items() if a},'| parked hits',sorted({(a,i,b,g) for a,i,b,g,_ in ph}))
        if miss: print('  MISSED',miss[:4])
        if lim: print('  LIMIT',len(lim),lim[:3])
        for a,c in H.most_common(12): print('  HIT',a,c,m.first.get(a))
        if out_: print('  OUT/BLOCK',dict(out_))
        if F: print('  LOOSE',dict(F))
        if getattr(m,'swing',None):
            for e,nm in((0,'arm'),(1,'platform')):
                w=[]
                for i in range(6):
                    X=np.array([s[i][e] for s in m.swing]);ax=np.linalg.svd(X)[2][2];w.append(np.degrees(np.arcsin(np.clip(np.abs(X@ax),0,1))).max())
                print('  ball joint tilt with best pin angle, at',nm,round(max(w),1))
    return m,P,dict(H),miss,lim,ang,dict(F),dict(out_),nc-sum(cam.values()),nc,pv[None],n
if __name__=='__main__':
    for s in(sys.argv[2].split(',') if len(sys.argv)>2 else ['medium']):
        for k in(sys.argv[1] if len(sys.argv)>1 else 'ABCDEF'):
            try: run(k,1,s)
            except Exception:
                import traceback;print('ERR',k);traceback.print_exc(limit=4)
