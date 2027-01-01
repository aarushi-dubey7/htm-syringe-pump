import core
from core import *
SK='#d9a88a';HN='#5a2d14';OR='#d2603a';MT='#5d6b75';PR='#e9e4d8';DK='#34424c';WD='#d9c39a';BE='#2b2b2b';AL='#aeb9c0';BR='#d8a93a';RD='#c62828'
cs,sn=lambda d:float(np.cos(np.radians(d))),lambda d:float(np.sin(np.radians(d)))
def mv(s,dx=0,dy=0,dz=0):
    k,a=s;a=a[:]
    for i,d in enumerate((dx,dy,dz)): a[i]+=d;a[i+3]+=d
    return (k,a)
def arc(cy0,cy1,zc,r,w,a0,a1,n): # ring pieces round the Y axis; angle 0 = top, clockwise seen from fingertips
    o=[];h=(a1-a0)/n
    for i in range(n):
        p,q=a0+i*h-.6,a0+(i+1)*h+.6;o.append(ob(r*sn(p),(cy0+cy1)/2,zc+r*cs(p),r*sn(q),(cy0+cy1)/2,zc+r*cs(q),1,1));k,a=o[-1];u=np.array([a[3]-a[0],0,a[5]-a[2]]);rr,f,_=frame(u);yfirst=abs(rr[1])>.5;a[6],a[7]=((cy1-cy0),w) if yfirst else (w,(cy1-cy0))
    return o
def base(m,x0,x1,y0,y1,z0,h,sx=None):
    """Plywood floor, posts, one side, front with the arm opening, stop button on the front, phone above."""
    m.box=(x0,x1,y0,y1,z0-6,z0+h)
    m.link('floor',None,WD,'wood','Plywood base',[bx(x0,y0,z0-6,x1,y1,z0)])
def shell(m,cam,top=None,open_w=None):
    x0,x1,y0,y1,z0,z1=m.box;z0+=6;t=6;ox=95;D_=y1-y0;pz=z0-6+(min(z1-z0+6,(1213-D_)/2) if m.key!='D' else z1-z0+6);m.panel=pz-z0+6
    m.link('front','floor',WD,'wood','Front panel with a wide, always-open arm slot',[bx(x0,y0,z0,-ox,y0+t,pz),bx(ox,y0,z0,x1,y0+t,pz),bx(-ox,y0,110,ox,y0+t,pz)])
    m.link('side','floor',WD,'wood','Side panel',[bx(x0-t-.2,y0,z0-6,x0-.2,y1,pz)])
    m.link('stop','front',RD,'bought','Stop button, on the front beside the laptop',[rd(x1-34,y0,pz-60,x1-34,y0-14,pz-60,26),rd(x1-34,y0-14,pz-60,x1-34,y0-24,pz-60,38)])
    cx,cy=cam;m.cam=(cx,cy,z1+22)
    m.link('phone','side',DK,'bought','Your phone, looking down',[bx(cx-38,cy-76,z1+22,cx+38,cy+76,z1+31)]);m.link('phone_arm','side',PR,'print','Phone holder',[bx(x0-t-.2,cy-10,pz,x0-.2,cy+10,z1+37),bx(x0-t-.2,cy-10,z1+31,cx+30,cy+10,z1+37)]);m.touch(('phone','phone_arm'))
    m.by['phone']['parent']='phone_arm';m.L.sort(key=lambda l:0 if l['id']!='phone' else 1)
def hand(m,par='floor'):
    m.link('hand',par,SK,'you','A medium adult hand',core.HAND);m.link('forearm','hand',SK,'you','Forearm',core.ARM);m.touch(('hand','forearm'))
NOZ=[rd(0,0,10,0,0,52,11),cp(0,0,0.9,0,0,10,.8,3.2)]
NEMA=lambda x,y,z,ax='z',L=38:{'z':bx(x-21,y-21,z,x+21,y+21,z+L),'y':bx(x-21,y,z-21,x+21,y+L,z+21)}[ax]
# ------------------------------------------------------------------ A
def A():
    m=Machine('A','CoreXY frame with a rolling hand cradle');Z0=-92;zc=13.5;base(m,-215,215,-150,292,Z0,362);SX=core.S[0];SY=core.S[1]
    m.link('cradle','floor',OR,'print','Rolling cradle. The thumb peg slides to fit each hand',[bx(-36,-50,-6,58,148,-.3),bx(-20,-56,-22,20,-44,-.3),bx(-20,-125,-22,20,-50,-16),bx(-12,-125,-66,12,-111,-16),bx(-20,146,-6,20,158,26),bx(52.5*SX,8*SY,-1,57*SX,22*SY,12)]+arc(-125,-111,zc,80,8,103,257,40),('turn',(0,0,zc),(0,1,0),-48,48))
    m.link('shaft','cradle',MT,'bought','Cradle shaft and belt wheel',[rd(0,157,zc,0,200,zc,8),rd(0,182,zc,0,192,zc,40)])
    hand(m,'cradle')
    m.link('rollers','floor',DK,'bought','Bearings under the cradle ring',[rd(95.1*sn(a),-125,zc+95.1*cs(a),95.1*sn(a),-111,zc+95.1*cs(a),22) for a in(155,205)])
    m.link('roller_blocks','floor',PR,'print','Bearing blocks',[bx(s*40.1-8,-138,Z0,s*40.1+8,-127,-64) for s in(1,-1)]+[rd(s*40.1,-128,-72.6,s*40.1,-108,-72.6,7) for s in(1,-1)]);m.touch(('rollers','roller_blocks'),('rollers','cradle'));m.extra={('cradle',i,'rollers',j) for i in range(120) for j in(0,1)}
    m.link('end_post','floor',PR,'print','Post holding the cradle shaft',[bx(-18,166,Z0,18,178,28)]);m.touch(('end_post','shaft'))
    m.link('roll_motor','floor',MT,'bought','Roll motor (bought, 5th motor)',[NEMA(0,200,-55,'y'),rd(0,180,-55,0,200,-55,5),rd(0,182,-55,0,192,-55,13),bx(-21,200,Z0,21,238,-76)])
    m.link('roll_belt','floor',BE,'bought','Roll belt',[ob(-19.5,187,zc,-6.5,187,-55,6,1.5),ob(19.5,187,zc,6.5,187,-55,6,1.5)]);m.touch(('roll_belt','shaft'),('roll_belt','roll_motor'))
    m.link('frame','floor',AL,'owned','Printer bars: four posts and two rails',[bx(s*190-10,y,Z0,s*190+10,y+20,175) for s in(1,-1) for y in(-143,240)]+[bx(s*190-10,-143,175,s*190+10,260,195) for s in(1,-1)])
    m.link('xy_motors','frame',MT,'owned','Two printer motors that share the X-Y moves',[bx(s*190-21,216,195,s*190+21,258,233) for s in(1,-1)]+[rd(s*190,237,233,s*190,237,246,13) for s in(1,-1)])
    m.link('belts','frame',BE,'owned','X-Y belts and idlers',[bx(s*190-7-1,-128,238,s*190-7+1,237,244) for s in(1,-1)]+[bx(s*190+6,-128,238,s*190+8,237,244) for s in(1,-1)]+[rd(s*190,-128,195,s*190,-128,246,14) for s in(1,-1)]);m.touch(('belts','xy_motors'))
    m.link('beam','frame',AL,'owned','Cross bar on wheels',[bx(-172,-10,203,172,10,223)]+[bx(min(s*168,s*206),-19,199,max(s*168,s*206),19,203) for s in(1,-1)]+[rd(s*204-4,y,185,s*204+4,y,185,18) for s in(1,-1) for y in(-14,14)]+[bx(s*206-(2 if s>0 else 0),-19,180,s*206+(2 if s<0 else 0)+0,19,203) for s in(1,-1)],('slide',(0,0,0),(0,1,0),-70,185))
    m.link('x_belt','beam',BE,'owned','Belt across the bar that pulls the head',[bx(-176,12,236,176,13.5,242)]+[rd(s*176,12,223,s*176,12,246,12) for s in(1,-1)]+[bx(min(s*160,s*184),4,221,max(s*160,s*184),20,224) for s in(1,-1)]);m.touch(('x_belt','head'),('x_belt','belts'))
    m.link('head','beam',PR,'print','Sliding head with height motor',[bx(-24,-18,88,24,-12,262),rd(-14,-12,232,-14,8,232,18),rd(14,-12,232,14,8,232,18),rd(0,-12,194,0,8,194,18),bx(-21,-60,224,21,-18,262),rd(0,-39,88,0,-39,224,8),bx(-9,-18,250,9,16,262),bx(-9,9,234,9,16,262)],('slide',(0,0,0),(1,0,0),-90,90))
    m.link('nozzle','head',HN,'print','Height slide with the henna nozzle, always vertical',[bx(-12,-76,62,12,-20,90),mv(NOZ[0],0,-66,0),mv(('rod',[0,0,50,0,0,64,11]),0,-66,0),mv(NOZ[1],0,-66,0)],('slide',(0,0,0),(0,0,1),0,125));m.touch(('nozzle','frame'))
    m.ok.discard(frozenset(('nozzle','frame')))
    m.link('nozcam','nozzle',DK,'bought','Your Logitech, watching the tip',[bx(38,-80,66,62,-52,90),bx(12,-70,74,38,-62,82)]);m.lens=('nozcam',(50,-66,65.9));m.park=lambda:dict(beam=185,head=90,nozzle=60)
    m.tip=('nozzle',(0,-66,0),(0,0,1))
    def ik(p,n):
        r=float(np.clip(-np.degrees(np.arctan2(n[0],n[2])),-48,48));w=ap(turn((0,0,zc),(0,1,0),r),p);d=turn((0,0,0),(0,1,0),r)[:3,:3].T@np.array([0,0,1.])
        return dict(cradle=r,beam=w[1]+66,head=w[0],nozzle=w[2]),d
    m.ik=ik;m.moved='cradle';shell(m,(-20,20));return m
# ------------------------------------------------------------------ B
def B():
    m=Machine('B','Delta with a tilting tip');base(m,-208,208,-120,262,0,442);hand(m)
    Rb,Re,La,Lr,Z,cy=95,32,110,235,330,34;az=[90,210,330];LT=52;DP=20
    m.link('ceiling','floor',WD,'wood','Top plate',[bx(-208,-100,434,-40,262,442),bx(40,-100,434,208,262,442),bx(-40,-100,434,40,-6,442),bx(-40,74,434,40,262,442)]+[bx(x,y,0,x+20,y+20,434) for x in(-202,182) for y in(-100,236)])
    m.link('pivots','ceiling',PR,'print','Hinge brackets',[]);br=[];mo=[];be=[]
    T=lambda a,r,t,z:(r*cs(a)-t*sn(a),cy+r*sn(a)+t*cs(a),z)
    for a in az:
        for t in(-16,16): br.append(ob(*T(a,Rb,t,320),*T(a,Rb,t,434),1,1));k,v=br[-1];v[6],v[7]=0,0
        mo.append((a,))
    def slab(a,r0,r1,t0,t1,z0,z1): # box aligned to an arm's own direction
        return ob(*T(a,r0,(t0+t1)/2,(z0+z1)/2),*T(a,r1,(t0+t1)/2,(z0+z1)/2),t1-t0,z1-z0)
    m.L.pop();m.by.pop('pivots')
    m.link('pivots','ceiling',PR,'print','Hinge brackets',[slab(a,Rb-10,Rb+10,t0,t1,320,434) for a in az for t0,t1 in((-18,-14),(14,18))]+[rd(*T(a,Rb,-18,Z),*T(a,Rb,18,Z),8) for a in az])
    m.link('motors','ceiling',MT,'owned','Three printer motors',[slab(a,Rb-21,Rb+21,19,57,391,433) for a in az]+[rd(*T(a,Rb,-5,412),*T(a,Rb,20,412),13) for a in az]);m.touch(('motors','pivots'))
    m.link('drive_belts','ceiling',BE,'bought','Arm belts',[ob(*T(a,Rb+s*46,0,Z+10),*T(a,Rb+s*6.5,0,412),1.5,6) for a in az for s in(1,-1)])
    for i,a in enumerate(az): m.touch(('drive_belts',f'arm{i}'));
    m.touch(('drive_belts','motors'))
    for i,a in enumerate(az):
        m.link(f'arm{i}','pivots',OR,'print','Upper arm with belt wheel',[slab(a,Rb-7,Rb+La+5,5,12,Z-7,Z+7),rd(*T(a,Rb,-4,Z),*T(a,Rb,4,Z),96),rd(*T(a,Rb,-4,Z),*T(a,Rb,8,Z),22),rd(*T(a,Rb+La,-13,Z),*T(a,Rb+La,13,Z),9),rd(*T(a,Rb+La,-20,Z),*T(a,Rb+La,20,Z),3.5)],('turn',T(a,Rb,0,Z),(-sn(a),cs(a),0),-45,95))
    m.link('platform','pivots',PR,'print','Moving platform',[rd(0,0,-4,0,0,4,44)]+[ob(0,0,0,Re*cs(a),Re*sn(a),0,12,8) for a in az]+[rd(Re*cs(a)+w*sn(a),Re*sn(a)-w*cs(a),0,Re*cs(a)-w*sn(a),Re*sn(a)+w*cs(a),0,e) for a in az for w,e in((13,9),(20,3.5))]+[bx(-20,8,-26,20,14,-3)]);m.free['platform']=1
    m.link('tilt_servo','platform',MT,'bought','Tilt servo',[bx(-30,14,-30,11,34,-10)])
    m.link('nozzle','platform',HN,'print','Tilting nozzle',[bx(-7,-6,-DP-6,7,6,-DP+6),rd(0,5,-DP,0,14,-DP,7),mv(('rod',[0,0,10,0,0,LT-4,11]),0,0,-DP-LT),mv(NOZ[1],0,0,-DP-LT)],('turn',(0,0,-DP),(0,1,0),-42,42));m.touch(('nozzle','tilt_servo'))
    m.link('nozcam','platform',DK,'bought','Your Logitech, watching the tip',[bx(-15,-34,-40,15,-18,-9),bx(-4,-20,-12,4,-14,-2)])
    for i in range(3):
        for s in(0,1):
            k=f'rod{i}{s}';m.link(k,'platform',AL,'bought','Carbon rod with magnetic ball ends',[rd(0,0,5,0,0,Lr-5,6),cp(0,0,-.1,0,0,.1,5,5),cp(0,0,Lr-.1,0,0,Lr+.1,5,5)]);m.free[k]=1;m.touch((k,f'arm{i}'),(k,'platform'))
    m.tip=('nozzle',(0,0,-DP-LT),(0,0,1));m.Lr=Lr
    def ik(p,n):
        t=float(np.clip(np.degrees(np.arctan2(n[0],n[2])),-42,42));d=np.array([sn(t),0,cs(t)]);c=np.array(p)+d*LT+[0,0,DP];M=np.eye(4);M[:3,3]=c;q=dict(platform=M,nozzle=t)
        for i,a in enumerate(az):
            x=c[0]*cs(a)+(c[1]-cy)*sn(a)+Re-Rb;y=-c[0]*sn(a)+(c[1]-cy)*cs(a);z=Z-c[2];K=(x*x+y*y+z*z+La**2-Lr**2)/(2*La);h=np.hypot(x,z)
            if abs(K)>h: return None
            w=np.degrees(np.arctan2(z,x)-np.arccos(K/h));q[f'arm{i}']=float(w);R=turn(T(a,Rb,0,Z),(-sn(a),cs(a),0),w)
            for s,o in((0,-20),(1,20)):
                e=ap(R,T(a,Rb+La,o,Z));f=c+[Re*cs(a)-o*sn(a),Re*sn(a)+o*cs(a),0];q[f'rod{i}{s}']=seg((0,0,0),(0,0,Lr),e,f);m.err=max(getattr(m,'err',0),abs(np.linalg.norm(f-e)-Lr))
        return q,d
    m.ik=ik;shell(m,(0,34));m.lens=('nozcam',(0,-26,-40.1));m.park=lambda:ik((-75,105,95),unit([0,0,1.]))[0];return m
# ------------------------------------------------------------------ C
def C():
    m=Machine('C','SCARA with a spinning bent tip');base(m,-135,285,-120,215,0,300);hand(m);X,Y=185,30;L1=L2=140
    m.link('column','floor',AL,'owned','Upright printer bars',[bx(236,10,0,256,50,290)])
    m.link('z_motor','floor',MT,'owned','Height motor and lead screw',[NEMA(246,82,0),rd(246,82,38,246,82,280,8)])
    m.link('lift','column',PR,'print','Height carriage',[bx(228,4,30,235.5,56,88),rd(231,-1,40,261,-1,40,20),rd(231,61,40,261,61,40,20),rd(231,-1,80,261,-1,80,20),bx(228,-6,34,234,66,46),bx(236,70,50,256,94,60),bx(228,56,50,238,94,60),bx(170,16,34,230,44,54),bx(179,-60,50,221,20,54),rd(X,Y,50,X,Y,90,8)],('slide',(0,0,0),(0,0,1),0,110));m.touch(('lift','z_motor'))
    m.link('motor1','lift',MT,'owned','Shoulder motor',[bx(179,-60,11.5,221,-18,49.5),rd(200,-39,49,200,-39,68,13)])
    m.link('belt1','lift',BE,'bought','Shoulder belt',[ob(X-39.5,Y-6,62,193.5,-39,62,1.5,6),ob(X+39.5,Y-6,62,206.5,-39,62,1.5,6)]);m.touch(('belt1','link1'),('belt1','motor1'))
    m.link('link1','lift',OR,'print','Upper arm',[ob(X,Y,78,X-L1,Y,78,1,1),rd(X,Y,57,X,Y,72,80),rd(X,Y,56.5,X,Y,88,30),rd(X-L1,Y,71,X-L1,Y,85,30),bx(X-70,Y-21,79,X-24,Y+21,84),bx(X-68,Y-21,84,X-26,Y-17,100),bx(X-68,Y+17,84,X-26,Y+21,100)],('turn',(X,Y,0),(0,0,1),-150,150));s=m.by['link1']['shapes'][0];s[1][6],s[1][7]=(30,12);r=frame([-1,0,0])[0]
    if abs(r[2])>.5: s[1][6],s[1][7]=12,30
    m.by['link1']['V'][0]=verts(s)
    m.link('motor2','link1',MT,'owned','Elbow motor',[bx(X-68,Y-21,100,X-26,Y+21,138),rd(X-47,Y,87,X-47,Y,100,13)])
    m.link('belt2','link1',BE,'bought','Elbow belt and wheel',[ob(X-47,Y-6.5,93,X-L1,Y-29,93,1.5,6),ob(X-47,Y+6.5,93,X-L1,Y+29,93,1.5,6)]);m.touch(('belt2','motor2'),('belt2','link2'))
    E=X-L1;s2=ob(E,Y,62,E-L2,Y,62,30,12);
    if abs(r[2])>.5: s2[1][6],s2[1][7]=12,30
    m.link('link2','link1',PR,'print','Forearm link',[s2,rd(E,Y,56,E,Y,68,34),rd(E,Y,56,E,Y,97,8),rd(E,Y,89,E,Y,97,58)],('turn',(E,Y,0),(0,0,1),-160,160))
    W=E-L2
    m.link('spin_servo','link2',MT,'owned','Small SG90 servo, geared 2 to 1 so the tip can face any way',[bx(W+10,Y-6,68,W+33,Y+6,92),rd(W+21,Y,51,W+21,Y,56,6),rd(W+21,Y,47,W+21,Y,52,27.9)])
    m.link('nozzle','link2',HN,'print','Bent nozzle, 17 degrees, spins about its own tip',[rd(W,Y,34,W,Y,56,7),rd(W,Y,47,W,Y,52,14.1),ob(W-3,Y,36,W+12,Y,36,8,5),rd(W+9.4,Y,31,W+9.4,Y,36,8),cp(W+.28,Y,.9,W+9.3,Y,30.3,.8,3.2)],('turn',(W,Y,0),(0,0,1),-182,182));m.touch(('nozzle','spin_servo'))
    m.link('nozcam','link2',DK,'bought','Your Logitech, watching the tip',[bx(W-34,Y-15,50,W-18,Y+15,72),bx(W-20,Y-14,58,W+2,Y-8,66)])
    m.tip=('nozzle',(W,Y,0),(sn(17),0,cs(17)))
    def ik(p,n):
        v=np.array(p[:2])-[X,Y];D=np.hypot(*v);c=(D*D-L1**2-L2**2)/(2*L1*L2)
        if abs(c)>1: return None
        best=None
        for sg in(1,-1):
            t2=sg*np.degrees(np.arccos(c));g=np.degrees(np.arctan2(v[1],v[0]));t1=g-np.degrees(np.arctan2(L2*sn(t2),L1+L2*cs(t2)))-180;t1=(t1+180)%360-180
            if sg==1: best=(t1,t2)
        t1,t2=best;g=np.radians(np.arange(-180,181,4)+t1+t2);er=np.degrees(np.arccos(np.clip(sn(17)*(np.cos(g)*n[0]+np.sin(g)*n[1])+cs(17)*n[2],-1,1)));sp=float(np.arange(-180,181,4)[np.argmin(np.maximum(er-17.5,0)*3+er*.05+.12*abs(np.arange(-180,181,4)-m.last))]);m.last=sp
        a=np.radians(sp+t1+t2);d=np.array([sn(17)*np.cos(a),sn(17)*np.sin(a),cs(17)]);return dict(lift=p[2],link1=float(t1),link2=float(t2),nozzle=float(sp)),d
    def cands(p,n):
        q,_=ik(p,n);o=[]
        for sp in range(-180,181,6):
            a=np.radians(sp+q['link1']+q['link2']);d=np.array([sn(17)*np.cos(a),sn(17)*np.sin(a),cs(17)]);o.append(((sp*.02,),{**q,'nozzle':float(sp)},d))
        return o
    m.cands=cands;m.last=0.;m.ik=ik;shell(m,(-20,40));m.lens=('nozcam',(W-26,Y,49.9));m.park=lambda:dict(lift=60,link1=-120,link2=120,nozzle=0);return m
# ------------------------------------------------------------------ D
def D():
    m=Machine('D','Orbiting ring');zc=13.5;Z0=-184;base(m,-212,212,-222,250,Z0,415);SY=core.S[1];SZ=core.S[2]
    m.link('forearm_rest','floor',PR,'print','Forearm rest, held from the front',[bx(-26,-205,-12,26,-100,-.4),bx(-26,-215,Z0,26,-203,-.4)])
    m.link('tip_rest','floor',PR,'print','Fingertip rest, held from the back',[bx(-30,104*SY,-5,30,236,4.2*SZ),bx(-30,236,Z0,30,248,4.2*SZ)]);hand(m);m.touch(('forearm','forearm_rest'))
    m.link('rails','floor',AL,'owned','Printer bars as rails',[bx(s*90-10,-184,Z0,s*90+10,205,Z0+20) for s in(1,-1)])
    m.link('along_motor','floor',MT,'owned','Two motors, one each side, that move the ring along the hand',[bx(s*130-21,150,Z0,s*130+21,192,Z0+38) for s in(1,-1)]+[rd(s*130,171,Z0+38,s*130,171,Z0+48,13) for s in(1,-1)])
    m.link('along_belt','floor',BE,'owned','Belts along the hand, one each side',[bx(min(s*135,s*137),-140,Z0+40,max(s*135,s*137),171,Z0+46) for s in(1,-1)]+[rd(s*130,-140,Z0,s*130,-140,Z0+48,13) for s in(1,-1)]);m.touch(('along_belt','along_motor'))
    m.link('carriage','rails',PR,'print','Travelling ring holder',arc(-28,-18,zc,150,34,0,360,24)+[bx(min(s*78,s*102),-78,Z0+22,max(s*78,s*102),10,Z0+32) for s in(1,-1)]+[bx(min(s*80,s*100),-28,Z0+30,max(s*80,s*100),-18,-95) for s in(1,-1)]+[rd(s*100.1,y,Z0+11,s*106,y,Z0+11,18) for s in(1,-1) for y in(-68,0)]+[bx(min(s*102.5,s*111),-78,Z0+11,max(s*102.5,s*111),10,Z0+30) for s in(1,-1)]+[*[bx(min(s*134.5,s*140),-28,Z0+34,max(s*134.5,s*140),-20,Z0+48) for s in(1,-1)],*[bx(min(s*100,s*140),-28,Z0+26,max(s*100,s*140),-20,Z0+36) for s in(1,-1)]],('slide',(0,0,0),(0,1,0),-104,96));m.touch(('carriage','along_belt'))
    m.link('rollers','carriage',DK,'bought','Bearings that hold the ring',[rd(142*sn(a),-19,zc+142*cs(a),142*sn(a),-13.4,zc+142*cs(a),30) for a in(45,135,225,315)]+[rd(142*sn(a),-14,zc+142*cs(a),142*sn(a),-9.5,zc+142*cs(a),10) for a in(45,135,225,315)]+[rd(142*sn(a),-9.5,zc+142*cs(a),142*sn(a),-2,zc+142*cs(a),22) for a in(45,135,225,315)]);m.touch(('rollers','ring'))
    m.link('ring_motor','carriage',MT,'owned','Motor that turns the ring',[ob(142,-66,zc,142,-28,zc,42,42),rd(142,-28,zc,142,-13.5,zc,5),rd(142,-13.5,zc,142,-9.5,zc,15)]);m.touch(('ring_motor','ring'))
    m.link('ring','carriage',OR,'print','Ring that turns around the hand, with gear teeth on its rim',arc(-13,14,zc,124.5,12,0,360,30)+arc(-13,-10,zc,132,5,0,360,36)+[bx(-24,8,zc+116,24,22,zc+136),bx(-24,16,zc+94,24,24.9,zc+168),bx(-54,16,zc+118,-18,24,zc+126),bx(-54,16,zc+118,-50,64,zc+168),bx(-54,38,zc+50,-50,48,zc+122)],('turn',(0,0,zc),(0,1,0),-205,205))
    m.link('radial_motor','ring',MT,'owned','Motor that moves the nozzle in and out',[bx(-92,22,zc+126,-54,64,zc+168),rd(-42,43,zc+147,-54,43,zc+147,5),rd(-42,43,zc+147,-49,43,zc+147,13)])
    m.link('radial_belt','ring',BE,'bought','Belt that moves the nozzle in and out',[rd(-42,43,zc+58,-51,43,zc+58,13),bx(-48.5,35.9,zc+58,-42.5,37,zc+147),bx(-48.5,49,zc+58,-42.5,50.1,zc+147)]);m.extra={('radial_belt',1,'slide',2)}|{('ring_motor',2,'ring',i) for i in range(66)};m.touch(('radial_belt','radial_motor'),('radial_belt','slide'))
    m.link('slide','ring',PR,'print','In-and-out slide with swivel servo',[bx(-10,25,zc-6,10,33,zc+58),bx(-10,33,zc+8,10,53,zc+42),bx(-49,33,zc+14,-10,36.2,zc+22)],('slide',(0,0,0),(0,0,1),52,128));m.link('nozzle','slide',HN,'print','Swivelling nozzle',[],None);m.L.pop();m.by.pop('nozzle')
    LT=50;YN=36
    m.link('nozzle','slide',HN,'print','Swivelling nozzle',[bx(-6,YN+1,zc-6,6,YN+13,zc+4),mv(('rod',[0,0,10,0,0,LT,10]),0,YN+7,zc-LT),mv(NOZ[1],0,YN+7,zc-LT),rd(0,31,zc,0,YN+2,zc,7)],('turn',(0,0,zc),(0,1,0),-48,48))
    m.link('nozcam','slide',DK,'bought','Your Logitech, watching the tip',[bx(-15,84,zc+14,15,102,zc+40),bx(-5,53,zc+24,5,84,zc+34)])
    m.tip=('nozzle',(0,YN+7,zc-LT),(0,0,1));m.last=0
    def ik(p,n):
        th=np.degrees(np.arctan2(n[0],n[2]))
        def f(t): c=np.array([p[0]+LT*sn(t),p[2]-zc+LT*cs(t)]);phi=np.degrees(np.arctan2(c[0],c[1]));return phi,np.hypot(*c),(t-phi+180)%360-180
        t=min(np.arange(th-40,th+41,2),key=lambda t:(abs(t-th)+(1e3 if not(52<=f(t)[1]<=128 and abs(f(t)[2])<=48) else 0)));phi,r,s=f(t)
        phi=min((phi+360*k for k in(-1,0,1) if abs(phi+360*k)<=205),key=lambda x:abs(x-m.last));m.last=phi
        return dict(carriage=p[1]-YN-7,ring=float(phi),slide=float(r),nozzle=float(s)),np.array([sn(t),0,cs(t)])
    m.ik=ik;m.palm=True;shell(m,(0,60));m.lens=('nozcam',(0,93,zc+13.9));m.park=lambda:dict(carriage=-104,ring=0,slide=128,nozzle=0);return m
# ------------------------------------------------------------------ E
def Ee():
    m=Machine('E','Your SO-ARM101');base(m,-150,265,-120,215,0,370);hand(m);X,Y,ZS=190,60,118;l1,l2,LT=116,135,92
    SV='#2f3a40'
    m.link('base','floor',PR,'owned','Arm base (rough shape)',[bx(X-30,Y-36,0,X+46,Y+36,10),bx(X-20,Y-26,10,X+30,Y+26,62)])
    m.link('pan','base',SV,'owned','Turning joint',[rd(X,Y,62.5,X,Y,74,52),bx(X-16,Y-20,74,X+16,Y+20,ZS+14)],('turn',(X,Y,0),(0,0,1),-110,110))
    m.link('upper','pan',PR,'owned','Upper arm',[ob(X,Y+25,ZS,X-l1,Y+25,ZS,1,1),ob(X,Y-25,ZS,X-l1,Y-25,ZS,1,1),rd(X,Y-28,ZS,X,Y+28,ZS,24),rd(X-l1,Y-28,ZS,X-l1,Y+28,ZS,12)],('turn',(X,Y,ZS),(0,1,0),-15,115))
    def fix(l,k,h,w):
        s=m.by[l]['shapes'][k];r=frame(np.subtract(s[1][3:6],s[1][:3]))[0];s[1][6],s[1][7]=(h,w) if abs(r[2])>.5 else (w,h);m.by[l]['V'][k]=verts(s)
    fix('upper',0,24,6);fix('upper',1,24,6);xe=X-l1;xw=xe-l2
    m.link('fore','upper',PR,'owned','Forearm',[ob(xe,Y,ZS,xw+22,Y,ZS,1,1),rd(xe,Y-20,ZS,xe,Y+20,ZS,26),bx(xw-12,Y-18,ZS-13,xw+24,Y+18,ZS+13),rd(xw,Y-26,ZS,xw,Y+26,ZS,8)],('turn',(xe,Y,ZS),(0,1,0),-165,0));fix('fore',0,22,30)
    m.link('wrist','fore',SV,'owned','Wrist, leans the tool',[bx(xw-13,Y-26,ZS-38,xw+13,Y-20,ZS+10),bx(xw-13,Y+20,ZS-38,xw+13,Y+26,ZS+10),bx(xw-13,Y-26,ZS-44,xw+13,Y+26,ZS-24)],('turn',(xw,Y,ZS),(0,1,0),-100,100))
    zt=ZS-LT
    m.link('nozzle','wrist',HN,'print','Henna tool in place of the gripper, bent 20 degrees',[rd(xw,Y,zt+34,xw,Y,ZS-43,16),ob(xw-3,Y,zt+34,xw+15,Y,zt+34,8,5),cp(xw+.4,Y,zt+.9,xw+11.4,Y,zt+31.5,.8,3.2)],('turn',(xw,Y,0),(0,0,1),-165,165))
    m.link('nozcam','wrist',DK,'bought','Your Logitech, watching the tip',[bx(xw-15,Y+26,ZS-46,xw+15,Y+42,ZS-22)])
    m.tip=('nozzle',(xw,Y,zt),(sn(20),0,cs(20)));m.last=0.
    def ik(p,n,out=None):
        best=None
        for lean in np.arange(-60,61,1.5 if out is None else 4):  # lean of the tool in the arm's own plane; + = wrist further from the base
            # wrist = tip + LT*(outward*sin + up*cos); outward direction depends on pan, tip and wrist share the pan plane
            v=np.array(p[:2])-[X,Y];D=np.hypot(*v);o=v/D;rw=D+LT*sn(lean);zw=p[2]+LT*cs(lean);R2=rw*rw+(zw-ZS)**2;c=(R2-l1**2-l2**2)/(2*l1*l2)
            if abs(c)>1 or rw<40: continue
            el=np.degrees(np.arccos(c)) # knee up
            g=np.degrees(np.arctan2(zw-ZS,rw));u=g+np.degrees(np.arctan2(l2*sn(el),l1+l2*cs(el)));pan=np.degrees(np.arctan2(v[1],v[0]))-180;pan=(pan+180)%360-180
            q=dict(pan=float(pan),upper=float(u),fore=float(-el));w=-lean-u+el;q['wrist']=float(w)
            if m.limits(q): continue
            t=np.array([o[0]*sn(lean),o[1]*sn(lean),cs(lean)])
            for ro in range(-165,166,15):
                q['nozzle']=float(ro);d=m.fk({**q})['nozzle'][:3,:3]@np.array(m.tip[2]);e=np.degrees(np.arccos(np.clip(d@n,-1,1)));out is None or out.append(((ro*.02,lean*.12),dict(q),d));k=e+abs(ro-m.last)*.12+abs(lean-getattr(m,'lz',0))*.6
                if best is None or k<best[0]: best=(k,dict(q),d,ro,lean)
        if out is not None: return out
        if best is None: return None
        m.last,m.lz=best[3],best[4];return best[1],best[2]
    m.cands=lambda p,n:ik(p,n,[]);m.ik=ik;shell(m,(0,40));m.lens=('nozcam',(xw,Y+34,ZS-46.1));m.park=lambda:dict(pan=-100,upper=80,fore=-120,wrist=30,nozzle=0);return m
# ------------------------------------------------------------------ F
def F():
    m=Machine('F','Six-legged tilting platform on slides');base(m,-205,235,-190,240,0,395);hand(m);cx=0;Zb,Rb,Rp,H,Lr,LT=274,92,58,45,184,58
    m.link('rail','floor',AL,'owned','Printer bars: posts and two overhead rails',[bx(x-10,-180,330,x+10,232,350) for x in(-190,215)]+[bx(x-10,y,0,x+10,y+20,330) for x in(-190,215) for y in(-180,212)])
    m.link('along_motors','rail',MT,'owned','Two motors, one each side, for moving along the hand',[bx(x-21,170,330,x+21,212,368) for x in(-159,184)]+[rd(x,191,368,x,191,382,13) for x in(-159,184)])
    m.link('along_belts','rail',BE,'owned','Belts along the hand, one each side',[bx(x+s*6.5-1,-165,374.6,x+s*6.5+1,191,380) for x in(-159,184) for s in(1,-1)]+[rd(x,-165,372,x,-165,382,13) for x in(-159,184)]+[bx(-196,-172,350,-150,-158,372),bx(175,-172,350,221,-158,372)]);m.touch(('along_belts','along_motors'),('along_belts','bridge'))
    m.link('bridge','rail',AL,'owned','Cross bar on wheels',[bx(-172,-10,352,197,10,372)]+[bx(x-15,-22,352.5,x+15,22,357) for x in(-190,215)]+[bx(-178,-22,352.5,-165,22,357),bx(190,-22,352.5,205,22,357)]+[bx(-168.5,-8,371,-164,8,384),bx(189,-8,371,193.5,8,384),bx(126,-18,350,176,-10,372),bx(-146,-48,366,-130,-10,374)]+[bx(x+s*11.5-1.5,-22,336,x+s*11.5+1.5,22,357) for x in(-190,215) for s in(1,-1)],('slide',(0,0,0),(0,1,0),-80,145))
    m.link('across_motor','bridge',MT,'owned','Motor for moving across the hand',[bx(130,-60,338,172,-18.1,376),rd(151,-39,376,151,-39,386,13)])
    m.link('across_belt','bridge',BE,'owned','Belt across the hand',[bx(-138,-39+s*6.5-.8,379,151,-39+s*6.5+.8,385) for s in(1,-1)]+[rd(-138,-39,374,-138,-39,386,13)]);m.touch(('across_belt','across_motor'),('across_belt','carriage'))
    m.link('carriage','bridge',PR,'print','Sliding carriage',[rd(0,0,Zb+26,0,0,Zb+34,70)]+[ob(0,0,Zb+30,104*cs(k),104*sn(k),Zb+30,*((64,8) if k==0 else (64,8))) for k in(0,120,240)]+[bx(-10,-33.4,378,10,-20,389),bx(-26,-24,Zb+34,26,24,Zb+42),bx(-26,-24,Zb+42,26,-14,392),rd(-15,-14,382,-15,8,382,20),rd(15,-14,382,15,8,382,20),rd(0,-14,342,0,8,342,18)],('slide',(0,0,0),(1,0,0),-75,85))
    ang=[-14+0,14,106,134,226,254];pa=[-46,46,74,166,194,286];sg=[-1,1,-1,1,-1,1]
    Bp=[];Pp=[];be=[]
    for i in range(6):
        k=[0,0,1,1,2,2][i]*120;s=sg[i];Bp.append(np.array([cx+Rb*cs(k)-s*18*sn(k),Rb*sn(k)+s*18*cs(k),Zb]));be.append(k+s*90);a=k+s*46;Pp.append(np.array([Rp*cs(a),Rp*sn(a),0.]))
    sv=[]
    for i in range(6):
        k=[0,0,1,1,2,2][i]*120;s=sg[i];r=np.array([cs(k),sn(k),0]);t=np.array([-sn(k),cs(k),0])*s;c=Bp[i]-r*22;sv.append(ob(*(c-t*8.),*(c+t*31),20 if abs(frame(t)[0][2])<.5 else 40,40 if abs(frame(t)[0][2])<.5 else 20))
        v=sv[-1][1];v[2]+=6;v[5]+=6
    for i in range(6): sv.append(rd(*(Bp[i]-22*np.array([cs([0,0,1,1,2,2][i]*120),sn([0,0,1,1,2,2][i]*120),0])),*Bp[i],6))
    m.link('servos','carriage',MT,'bought','Six hobby servos',sv)
    for i in range(6):
        b=np.radians(be[i]);u=np.array([np.cos(b),np.sin(b),0]);ax=np.cross(u,[0,0,1.]);r=np.array([cs([0,0,1,1,2,2][i]*120),sn([0,0,1,1,2,2][i]*120),0])
        m.link(f'horn{i}','servos',OR,'print','Servo arm',[ob(*(Bp[i]-r*4),*(Bp[i]-r*4+u*(H+1)),5,5),rd(*(Bp[i]-r*4+u*H),*(Bp[i]+r*5+u*H),3)],('turn',tuple(Bp[i]),tuple(ax),-75,75))
    m.link('platform','carriage',PR,'print','Moving platform',[rd(0,0,-4,0,0,3,50)]+[rd(*(p*.35),*p,3.5) for p in Pp]);m.free['platform']=1
    m.link('nozzle','platform',HN,'print','Henna nozzle, fixed to the platform',[mv(('rod',[0,0,10,0,0,LT-3,11]),0,0,-LT),mv(NOZ[1],0,0,-LT)]);m.link('nozcam','platform',DK,'bought','Your Logitech, watching the tip',[bx(-15,-30,-26,15,-12,-4)])
    for i in range(6): k=f'leg{i}';m.link(k,'platform',AL,'bought','Leg with ball joints',[rd(0,0,6,0,0,Lr-6,5),cp(0,0,-.1,0,0,.1,5.5,5.5),cp(0,0,Lr-.1,0,0,Lr+.1,5.5,5.5)]);m.free[k]=1;m.touch((k,f'horn{i}'),(k,'platform'))
    m.hop=0;m.lift=25;m.tip=('nozzle',(0,0,-LT),(0,0,1));m.swing=[];m.tmax=23
    def pose(p,d,yc,xc):
        d=unit(d);ax=np.cross([0,0,1.],d);t=np.degrees(np.arccos(np.clip(d[2],-1,1)));R=turn((0,0,0),ax,t) if t>.01 else np.eye(4);c=np.array(p)+d*LT;M=R.copy();M[:3,3]=c;q=dict(bridge=float(yc),carriage=float(xc),platform=M);sw=[]
        for i in range(6):
            r=np.array([cs([0,0,1,1,2,2][i]*120),sn([0,0,1,1,2,2][i]*120),0]);B0=Bp[i]+r*5+[xc,yc,0];P1=ap(M,Pp[i]);l=P1-B0;b=np.radians(be[i]);u=np.array([np.cos(b),np.sin(b),0]);e=2*H*l[2];f=2*H*(u@l);g=l@l-Lr**2+H**2;h=np.hypot(e,f)
            if abs(g)>h: return None
            al=np.arcsin(g/h)-np.arctan2(f,e);al=(al+np.pi)%(2*np.pi)-np.pi
            if abs(al)>np.pi/2: al=np.pi-2*np.arctan2(f,e)-al-2*0;al=(al+np.pi)%(2*np.pi)-np.pi
            K=B0+H*(np.cos(al)*u+np.array([0,0,np.sin(al)]));m.err=max(getattr(m,'err',0),abs(np.linalg.norm(P1-K)-Lr));q[f'horn{i}']=float(np.degrees(al));q[f'leg{i}']=seg((0,0,0),(0,0,Lr),K,P1);hx=np.cos(al)*u+np.array([0,0,np.sin(al)]);sw.append((np.array([r,hx,np.cross(r,hx)])@unit(P1-K),M[:3,:3].T@unit(K-P1)))
        return None if m.limits(q) else (q,sw)
    def ik(p,n):
        t=np.degrees(np.arccos(np.clip(n[2],-1,1)));h=unit([n[0],n[1],0]) if np.hypot(n[0],n[1])>1e-3 else np.array([0,0,0.])
        for a in np.arange(min(t,m.tmax),-41,-1):
            d=h*sn(a)+np.array([0,0,cs(a)]);c=np.array(p)+d*LT;r=pose(p,d,np.clip(c[1],-80,145),np.clip(c[0],-75,85))
            if r: m.swing.append(r[1]);return r[0],unit(d)
        return None
    m.poseq=lambda p,yc,xc:(pose(p,[0,0,1.],yc,xc) or [None])[0];m.ik=ik;shell(m,(0,20));m.lens=('nozcam',(0,-21,-26.1));m.park=lambda:pose((-70,110,62),[0,0,1.],110,-70)[0];return m
ALL=dict(A=A,B=B,C=C,D=D,E=Ee,F=F)
