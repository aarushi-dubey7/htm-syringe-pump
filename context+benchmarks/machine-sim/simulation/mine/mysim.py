"""Independent first-order check. Actuator errors -> tip error in the hand's frame."""
import json,sys;from check import *
PR_={k:v['v'] for k,v in json.load(open('../params.json')).items() if isinstance(v,dict)}
rng=np.random.default_rng(4);tri=lambda k,n:rng.triangular(*(PR_[k] if isinstance(PR_[k],list) else (PR_[k]*.999,PR_[k],PR_[k]*1.001)),n)
def dense(p,k=6):
    o=[]
    for (a,na),(b,nb) in zip(p,p[1:]): o+=[(a+(b-a)*t,unit(na+(nb-na)*t)) for t in np.arange(k)/k]
    return o+[p[-1]]
def tiprel(m,M): T=M[m.tip[0]];h=M['hand'];return h[:3,:3].T@(ap(T,m.tip[1])-h[:3,3])
def jac(k,m,q):
    M=m.fk(q);p0=tiprel(m,M);J=[];HR=M['hand'][:3,:3].T;tip=ap(M[m.tip[0]],m.tip[1])
    def j1(**d):
        Q=dict(q)
        for i,v in d.items(): Q[i]=q[i]+v*1e-3
        return (tiprel(m,m.fk(Q))-p0)/1e-3
    if k=='A': return np.array([j1(beam=.5,head=.5),j1(beam=.5,head=-.5),j1(nozzle=1),j1(cradle=1)])
    if k in 'CDE': return np.array([j1(**{i:1}) for i in dict(C=['link1','link2','nozzle','lift'],D=['carriage','slide','ring','nozzle'],E=['pan','upper','fore','wrist','nozzle'])[k]])
    if k=='B':
        A=[];B=[]
        for i in range(3):
            R=M[f'rod{i}0'];Lr=m.Lr;K=R[:3,3];P=ap(R,(0,0,Lr));u=unit(P-K);jn=m.by[f'arm{i}']['joint'];dK=np.cross(unit(jn[1]),K-np.array(jn[0]) if 0 else K-np.array(jn[1-1+0] if 0 else m.by[f'arm{i}']['joint'][1]) if 0 else 0) if 0 else None
            o,ax=np.array(jn[1]),unit(jn[2]);A.append(u);B.append(u@np.cross(ax,K-o)*np.pi/180)
        X=np.linalg.inv(np.array(A))@np.diag(B);Q=dict(q);T=M['nozzle'];e=[X[:,i] for i in range(3)];Q['nozzle']=q['nozzle']+1e-3
        return np.array(e+[(tiprel(m,m.fk(Q))-p0)/1e-3])
    if k=='F':
        A=[];B=[];PM=M['platform'];c=PM[:3,3];cx=[]
        L=max(s[1][5] for s in m.by['leg0']['shapes'])
        base=np.eye(4);base[:3,3]=[q['carriage'],q['bridge'],0]
        for i in range(6):
            R=M[f'leg{i}'];K=R[:3,3];P=ap(R,(0,0,L));u=unit(P-K);jn=m.by[f'horn{i}']['joint'];o=ap(base,jn[1]);ax=unit(jn[2]);A.append(np.r_[u,np.cross(P-c,u)]);B.append(u@np.cross(ax,K-o)*np.pi/180)
        X=np.linalg.inv(np.array(A))@np.diag(B);return np.array([X[:3,i]+np.cross(X[3:,i],tip-c) for i in range(6)]+[[1,0,0],[0,1,0]])
SL=dict(A=['belt','belt','screw','roll'],B=['disc','disc','disc','hob'],C=['bj','bj','hob','screw'],D=['belt','belt','bj','hob'],E=['base','sm','sm','sm','sm'],F=['hob']*6+['belt','belt'])
MM=dict(A=[1,1,1,0],B=[0]*4,C=[0,0,0,1],D=[1,1,0,0],E=[0]*5,F=[0]*6+[1,1])
def go(k,nb=50,nr=10,off=()):
    core.setsize('medium');m=ALL[k]();out=[];S=[(nm,dense(p)) for nm,p in strokes()];path=[(p,n,1,nm) for nm,s in S for p,n in s]
    Q=plan(m,path) if hasattr(m,'cands') else [m.ik(p,n) for p,n,_,_ in path];J=np.array([jac(k,m,r[0]) for r in Q])  # points, actuators, 3
    act=[]
    for (q,_) in Q:
        act.append(dict(A=lambda:[q['beam']+q['head'],q['beam']-q['head'],q['nozzle'],q['cradle']],B=lambda:[q['arm0'],q['arm1'],q['arm2'],q['nozzle']],C=lambda:[q['link1'],q['link2'],q['nozzle'],q['lift']],D=lambda:[q['carriage'],q['slide'],q['ring'],q['nozzle']],E=lambda:[q[i] for i in('pan','upper','fore','wrist','nozzle')],F=lambda:[q[f'horn{i}'] for i in range(6)]+[q['carriage'],q['bridge']])[k]())
    act=np.array(act);N=np.array([p[1] for p in path]);X=np.array([p[0] for p in path]);sid=np.repeat(np.arange(len(S)),[len(s) for _,s in S])
    d=np.sign(np.round(np.diff(act,axis=0,append=act[-1:]),5));
    for i in range(1,len(d)): d[i]=np.where(d[i]==0,d[i-1],d[i])
    tn=np.gradient(X,axis=0);tn-= (tn*N).sum(1)[:,None]*N;tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-9;side=np.cross(N,tn);T=len(X);na=act.shape[1]
    tilt=np.array([np.arccos(np.clip((r[1]@n),-1,1)) for r,(p,n,_,_) in zip(Q,path)]);dirs=np.array([r[1] for r in Q]);sh=-(dirs-(dirs*N).sum(1)[:,None]*N)/(dirs*N).sum(1)[:,None]
    E1=[];rep=[];allv=[];gap=[]
    smooth=lambda amp,cyc:sum(rng.normal(size=(1,1))*np.cos(2*np.pi*f*np.linspace(0,cyc,T)[:,None]+rng.uniform(0,6.28))/np.sqrt(4) for f in(.5,1,1.7,2.6,3.3,4.1,5,6.2))*amp/1.0
    for b in range(nb):
        s=np.zeros(na)
        EA,fr=tri('belt_EA_N',1)[0],tri('slide_friction_N',1)[0];kb=EA*(1/300+1/500)
        for i,t in enumerate(SL[k]):
            s[i]={'belt':lambda:tri('belt_tooth_slack_mm',1)[0]+2*fr/kb+2*np.radians(tri('stepper_load_deg_at_quarter_holding',1)[0]*(fr*.0064/.1))*6.4,'screw':lambda:tri('leadscrew_slack_mm',1)[0]/10,'roll':lambda:tri('belt_joint_slack_deg',1)[0],'bj':lambda:tri('belt_joint_slack_deg',1)[0],'disc':lambda:np.degrees((tri('belt_tooth_slack_mm',1)[0]+2*fr*.3/kb)/36),'hob':lambda:tri('hobby_servo_slack_deg',1)[0],'sm':lambda:tri('smart_servo_slack_deg',1)[0],'base':lambda:.77}[t]()
        if 'slack' in off: s[:]=0
        rip=tri('stepper_error_deg',na);ph=rng.uniform(0,6.28,na);bias=d*s/2
        for i,t in enumerate(SL[k]):
            if t in('belt','disc','bj','roll'):
                per={'belt':40/200,'disc':1.8/6,'bj':1.8/4,'roll':1.8/3}[t];amp=np.radians(rip[i])*6.4 if t=='belt' else rip[i]/{'disc':6,'bj':4,'roll':3}[t];bias[:,i]+=amp*np.sin(2*np.pi*act[:,i]/per+ph[i])
        prev=None
        for r in range(nr):
            e=bias.copy()
            for i,t in enumerate(SL[k]):
                if t=='hob': e[:,i]+=rng.uniform(-.5,.5,T).repeat(1)*tri('hobby_servo_deadband_deg',1)[0]
                if t in('sm','base'): e[:,i]+=rng.uniform(-.044,.044,T)
            mech=np.einsum('ta,tac->tc',e,J);
            if prev is not None: rep.append(np.linalg.norm(((mech-prev)-((mech-prev)*N).sum(1)[:,None]*N),axis=1))
            prev=mech
            hm=np.hstack([smooth(.3*(2 if k=='D' else 1),1) for _ in range(3)])*(0 if 'hand' in off else 1)
            cam=rng.normal(size=3);cam*=tri('closeup_xy_residual_mm',1)[0]/np.linalg.norm(cam);h=rng.choice([-1,1])*tri('closeup_height_residual_mm',1)[0]*(0 if 'height' in off else 1)
            if k=='A' and 'slip' not in off: hm=hm+np.outer(np.sin(np.radians(act[:,3]))/np.sin(np.radians(48)),rng.choice([-1,1])*tri('hand_slip_when_rolled_mm',1)[0]*np.array([1,0,0]))
            tot=mech+hm+cam+sh*h;w=.15*smooth(1.,2)[:,0]/2
            E1.append(np.abs((tot*side).sum(1))+np.abs(w));gap.append(1+h+(( mech+hm)*N).sum(1))
    E1=np.array(E1);g=np.array(gap);worst={nm:round(float(np.percentile(E1[:,sid==i],95)),2) for i,(nm,_) in enumerate(S)}
    return dict(med=round(float(np.median(E1)),2),p95=round(float(np.percentile(E1,95)),2),max=round(float(E1.max()),2),within05=round(float((E1<=.5).mean()*100)),mech95=None,rep95=round(float(np.percentile(np.array(rep),95)),2),touch=round(float((g<=0).mean()*100),1),worst=worst,maxstep=round(float(np.linalg.norm(J,axis=2).max()),2))
if __name__=='__main__':
    for k in sys.argv[1]:
        print(k,go(k));print('  off:',{o:go(k,30,8,(o,))['p95'] for o in('slack','hand','height','slip')},flush=True)
