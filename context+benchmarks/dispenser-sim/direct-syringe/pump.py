"""5 ml henna pump: one description of every part, written out twice, for the 3D view (Partdown) and for Onshape (FeatureScript).
Sizes in mm. z = 0 is the opening of the tip. The syringe axis is x = y = 0. -y is the front."""
import os, json, math, sys
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,'project'); os.makedirs(OUT,exist_ok=True)
class V(float):
    """a size that keeps its formula, so Onshape can change it"""
    def __new__(c,v,e=None): o=float.__new__(c,v); o.e=e if e else n(v); return o
def n(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def ex(v): return v.e if isinstance(v,V) else n(v)
def _op(sym,fn):
    def a(s,o): return V(fn(float(s),float(o)),f'({ex(s)} {sym} {ex(o)})')
    def b(s,o): return V(fn(float(o),float(s)),f'({ex(o)} {sym} {ex(s)})')
    return a,b
for nm,sym,fn in (('add','+',lambda a,b:a+b),('sub','-',lambda a,b:a-b),('mul','*',lambda a,b:a*b),('truediv','/',lambda a,b:a/b)):
    a,b=_op(sym,fn); setattr(V,f'__{nm}__',a); setattr(V,f'__r{nm}__',b)
V.__neg__=lambda s:V(-float(s),f'(-{ex(s)})')
# ---- sizes of the real syringe: change these once it is measured
PAR=[('sod','Syringe outside diameter',13.6),('fth','Syringe flange thickness',2.5),('fw','Syringe flange width, across the wings',26.),('stem','Plunger stem width',10.2),('pdd','Plunger end disc diameter',17.),('pdt','Plunger end disc thickness',2.),
     ('shaft','Motor shaft diameter',5.),('rodc','Sliding clearance, whole diameter',.15)]
SOD,FTH,FW,STEM,PDD,PDT,SHAFT,RC=[V(v,f'p.{k}') for k,_,v in PAR]
SX=33; RX=(24,42); RY=18; BK=26.5; ST=44
parts={}; order=[]; place={}
class Part:
    def __init__(s,key,title,mat,color,made,what='',alpha=1,group='bought'):
        s.k=key; s.title=title; s.mat=mat; s.color=color; s.made=made; s.what=what; s.alpha=alpha; s.group=group; s.ops=[]; s.tint={}; parts[key]=s; order.append(key)
    def op(s,m,name,kind,*a,why=''): s.ops.append((m,name,kind,a,why)); return s
    def __getattr__(s,nm):   # p.add_box(name, ...), p.cut_cylz(name, ...)
        if nm[:4] in('add_','cut_'): return lambda name,*a,why='':s.op('+' if nm[0]=='a' else '-',name,nm[4:],*a,why=why)
        raise AttributeError(nm)
PRINT='made by print(walls: 5, infill: 40)'
def printed(k,t,c): return Part(k,t,'PETG',c,PRINT,group='printed')
def bought(k,t,mat,c,d,alpha=1,group='bought'): return Part(k,t,mat,c,'bought\ndesignation "%s"'%d,d,alpha,group)
CREAM='#e9e4d8'; BLUE='#2f7fc4'; AMBER='#e0a030'; STEEL='#b9c0c5'; DARK='#25282b'; ALU='#c9ced2'; BRASS='#c8a24b'
# ============ printed parts ============
h=printed('holder','Printed holder',CREAM)
h.add_boxy('back',-24,56,56,192,BK,BK+5,4)
h.cut_boxy('window_left',-12,10,110,168,BK-.1,BK+5.1,4); h.cut_boxy('window_right',19,47,116,170,BK-.1,BK+5.1,4)
h.add_box('motor_shelf',SX-22,SX+22,-22,BK+3,71,78,3,why='The motor hangs under this shelf.')
h.add_box('syringe_shelf',-24,14,-13,BK+3,91,97,3,why="The syringe's flange rests here. The slot is open at the front so the syringe slides out.")
h.add_box('lip_post',FW/2+.4,16.6,-7,7,91,97+FTH+3.5,0); h.add_box('lip',9,16.6,-7,7,97+FTH+.25,97+FTH+3.5,0)
h.add_box('top_shelf',8,58,-13,BK+3,180,189.6,2,why='The bearing in this shelf takes the push of the screw, so the motor does not have to.')
for i,(a,b) in enumerate(((8,20.4),(45.6,58))): h.add_box(f'spring_floor_{i+1}',a,b,-13,BK+3,174.5,180.5,0)
h.add_box('switch_pad',22,44,-17,-9,177,189.6,0); h.add_prismx('switch_pad_slope',((-4.5,180.5),(-9.1,180.5),(-9.1,177)),22,44)
for nm,x0,x1,z0,z1 in (('rib1',8,11,175,164),('rib2',53,56,175,164),('rib3',11,13.7,78,90),('rib4',52.3,55,78,90),('rib5',-24,-20.5,91,79),('rib6',9.5,13,91,79)):
    h.add_prismx(nm,((BK+.5,z0),(BK-11.5,z0),(BK+.5,z1)),x0,x1,why='Ribs stiffen the shelves where printed layers could split.' if nm=='rib1' else '')
h.cut_cylz('motor_hole',SX,0,23,70.9,78.1)
MS=[(SX+a,b) for a in(-15.5,15.5) for b in(-15.5,15.5)]
for i,(x,y) in enumerate(MS): h.cut_cylz(f'motor_m3_{i+1}',x,y,3.4,70.9,78.1)
h.cut_cylz('barrel_hole',0,0,SOD+.8,90.9,97.1); h.cut_box('barrel_slot',-(SOD+.8)/2,(SOD+.8)/2,-14,0,90.9,97.1,0)
h.cut_cylz('clamp_m3',-18.5,0,3.4,90.9,97.1); h.cut_hexz('clamp_m3_nut',-18.5,0,5.8,90.9,93.6)
h.cut_cylz('bearing_seat',SX,0,22.1,183,189.7,why='The bearing drops in from above and sits on a 3 mm ledge.'); h.cut_cylz('nut_hole',SX,0,18,176.9,183.1)
SP=(12.8,53.2)
h.cut_box('spring_way_1',7.9,20.4,-17.1,13,180.4,189.7,0); h.cut_box('spring_way_2',45.6,58.1,-17.1,13,180.4,189.7,0)
for i,x in enumerate(SP): h.cut_cylz(f'limit_m3_{i+1}',x,0,3.4,174.4,180.5); h.cut_hexz(f'limit_m3_nut_{i+1}',x,0,5.8,174.4,178)
SW=(28.25,37.75)
for i,x in enumerate(SW): h.cut_cyly(f'switch_m2_{i+1}',x,181.4,1.7,-17.1,-11)
for i,x in enumerate(RX): h.cut_cylz(f'rod_low_{i+1}',x,RY,6+RC,73,78.1); h.cut_cylz(f'rod_top_{i+1}',x,RY,6+RC,179.9,189.7)
RT=((28.9,RY),(37.1,RY))
for i,(x,y) in enumerate(RT): h.cut_cylz(f'rod_stop_m2_{i+1}',x,y,1.7,184,189.7)
CL=((-5,63),(5,63))
for i,(x,z) in enumerate(CL): h.cut_cyly(f'clip_m3_{i+1}',x,z,3.4,BK-.1,BK+5.1); h.cut_cyly(f'clip_head_{i+1}',x,z,6.4,BK+1.8,BK+5.1)
MT=((-19,66),(-19,184),(50.5,104),(50.5,160))
for i,(x,z) in enumerate(MT): h.cut_cyly(f'mount_m3_{i+1}',x,z,3.4,BK-.1,BK+5.1)
for i,(x,z) in enumerate(MT[2:]): h.cut_cyly(f'mount_head_{i+1}',x,z,6.5,BK-.1,BK+3,why='These two screw heads sit flush, because the pusher passes in front of them.' if i==0 else '')
c=printed('pusher','Printed pusher',BLUE)
c.add_box('arm',-11.5,50,-11,11,106,123,3); c.add_box('arm_back',16,50,0,25.7,84,123,3,why='Long bores for the two sliding bearings keep the pusher from tilting.')
c.cut_box('arm_back_trim',15.9,50.1,-.1,10.7,83.9,106,0)
for i,x in enumerate(RX): c.cut_cylz(f'bearing_{i+1}',x,RY,12.1,88,123.1); c.cut_cylz(f'rod_way_{i+1}',x,RY,8,83.9,88.1)
c.cut_cylz('disc_slot',0,0,PDD+1,110,111+PDT,why='The round end of the plunger slides into this slot from the front.'); c.cut_box('disc_way',-(PDD+1)/2,(PDD+1)/2,-12,0,110,111+PDT,0)
c.cut_cylz('stem_slot',0,0,STEM+1.4,105.9,110.1); c.cut_box('stem_way',-(STEM+1.4)/2,(STEM+1.4)/2,-12,0,105.9,110.1,0)
c.cut_cylz('knob_m3',0,0,3.4,112,123.1); c.cut_hexz('knob_m3_nut',0,0,5.8,112,111+PDT+2.7)
c.cut_cylz('screw_way',SX,0,6.8,105.9,123.1); c.cut_hexz('top_m6_nut',SX,0,10.2,117.8,123.1,why='The top nut pushes the plunger down. The spring and lower nut take up the play, so pulling back starts at once.'); c.cut_hexz('low_m6_nut',SX,0,10.3,105.9,114.8)
BS=((31.5,20.6),(34.5,15.4))
for i,(x,y) in enumerate(BS): c.cut_cylz(f'bearing_stop_m2_{i+1}',x,y,1.7,117.5,123.1)
k=printed('clip','Printed syringe clip',AMBER)
k.add_cylz('ring',0,0,SOD+5,58,68,why='A separate piece printed lying flat, so its two arms bend along the layers and do not split.'); k.add_box('neck',-4,4,7,21,58,68,0); k.add_box('foot',-9,9,20,BK,58,68,0)
k.cut_cylz('bore',0,0,SOD+.2,57.9,68.1); k.cut_box('mouth',-12,12,-14,-2.3,57.9,68.1,0)
for i,(x,z) in enumerate(CL): k.cut_cyly(f'm3_{i+1}',x,z,2.6,19.9,BK+.1)
t=printed('clamp','Printed flange clamp',AMBER)
t.add_box('bar',-24,-8.8,-5,5,97+FTH,104,1.5); t.add_box('heel',-24,-21.5,-5,5,97,97+FTH+.1,0); t.cut_cylz('m3',-18.5,0,3.4,96.9,104.1)
def knob(key,title,x,z0,zh):
    q=printed(key,title,DARK); q.add_cylz('grip',x,0,13,z0,z0+7)
    for i in range(12): a=math.radians(30*i); q.cut_cylz(f'groove_{i+1}',x+7*math.cos(a),7*math.sin(a),2.4,z0-.1,z0+7.1)
    q.cut_cylz('m3',x,0,3.2,z0-.1,z0+7.1); q.cut_cylz('m3_head',x,0,5.9,zh,z0+7.1)
knob('knob_clamp','Printed clamp knob',-18.5,104,108); knob('knob_pusher','Printed pusher knob',0,125,128)
s=printed('sleeve','Printed bearing sleeve',BLUE); s.add_cylz('tube',SX,0,7.95,183.1,189.9); s.cut_cylz('bore',SX,0,6.15,183,190)
l=printed('limit_plate','Printed push limiter plate',AMBER)
def side(m): return tuple((SX+m*d,z) for d,z in ((0,190),(12.8,190),(13.2,189.6),(13.2,181.2),(25,181.2),(25,184.2),(15.9,184.2),(15.9,196),(0,196)))
l.add_prismy('half_1',side(1),-12.5,12.5,why='Two springs hold this plate down on the bearing. If the tip blocks, the screw lifts it and the switch opens.'); l.add_prismy('half_2',side(-1),-12.5,12.5)
l.add_box('nose',26,40,-24,-12.4,193,196,0); l.cut_cylz('nut_hole',SX,0,18.6,189.9,196.1); l.cut_box('m2_slot',28.5,37.5,-21.3,-19.1,192.9,196.1,0,why='The small screw slides along this slot until it sits over the button of the switch.')
for i,x in enumerate(SP): l.cut_box(f'm3_{i+1}',x-2.2,x+2.2,-1.8,1.8,181.1,184.3,1.7)
# ============ syringe ============
y=bought('barrel','5 ml syringe barrel','Polypropylene','#e4eef2','5 ml luer lock syringe, 12 mm bore. Measure yours, brands differ. New one for each person',.35,'syringe')
R=SOD/2
y.add_rev('barrel',0,0,((1.1,26),(2,26),(2.1,33.2),(4.95,33.2),(4.95,27),(6.1,27),(6.1,35),(R,35),(R,97),(R+1.2,97),(R+1.2,97+FTH),(6.03,97+FTH),(6.03,37),(1.1,37)))
y.add_box('flange',-FW/2,FW/2,-7.5,7.5,97,97+FTH,5); y.cut_cylz('bore',0,0,12.06,96,97+FTH+.1)
m=bought('marks','Syringe scale','ABS','#1d1f21','Printed on the syringe',1,'syringe')
for i in range(26):   # 0.2 ml steps, 8.76 mm per ml
    z=37+i*.2*8.755; w=3.6 if i%5==0 else 2.; m.add_box(f'mark_{i}',-w,0,-(R+.05),-(R-.9),z,z+.3,0)
m.add_box('line',-.15,.15,-(R+.05),-(R-.9),37,37+25*.2*8.755+.3,0); m.cut_cylz('inside',0,0,SOD,36,97.1) 
q=bought('tip','Tapered tip','Polypropylene','#d0603a','Tapered plastic dispensing tip, 0.5 mm opening, 32 mm, luer lock. New one for each person',.75,'syringe')
q.add_rev('tip',0,0,((.25,0),(.7,0),(3.4,26),(4.6,27),(4.6,33),(2.15,33),(2.05,25.8)))
g=bought('plunger','Syringe plunger','Polypropylene','#f1f4f5','Comes with the syringe',1,'syringe')
g.add_box('rib_a',-5,5,-.8,.8,42,110.1,0); g.add_box('rib_b',-.8,.8,-5,5,42,110.1,0); g.add_cylz('foot',0,0,11,42,43.5); g.add_cylz('end_disc',0,0,PDD,110,110+PDT)
g=bought('rubber','Rubber end of the plunger','Nitrile rubber',DARK,'Comes with the syringe',1,'syringe')
g.add_rev('rubber',0,0,((0,37),(4.6,37.9),(6,38.3),(6,39.3),(5.5,39.6),(5.5,40.4),(6,40.7),(6,42),(0,42)))
g=Part('henna','Henna in the syringe','Henna paste','#6b3f18','made by "filled by hand"',group='syringe'); g.add_cylz('henna',0,0,11.9,37,77)
g=Part('henna_tip','Henna in the tip','Henna paste','#6b3f18','made by "filled by hand"',group='syringe'); g.add_rev('henna',0,0,((0,5),(.58,5),(2.0,25.8),(1.05,26),(1.05,37),(0,37)))
g=Part('henna_end','Henna at the opening','Henna paste','#6b3f18','made by "filled by hand"',group='syringe'); g.add_rev('henna',0,0,((0,0),(.2,0),(.56,5),(0,5)))
# ============ drive ============
m=bought('motor','Motor (NEMA 17)','Motor iron and copper','#1f2123','NEMA 17 stepper motor, 42 x 42 x 23 mm, 17 N·cm, 5 mm shaft'); m.add_box('core',SX-21.15,SX+21.15,-21.15,21.15,55,64,4)
m=bought('motor_caps','Motor end caps and shaft','6061-T6',ALU,'Part of the motor'); m.add_box('top_cap',SX-21.15,SX+21.15,-21.15,21.15,64,71,4); m.add_box('low_cap',SX-21.15,SX+21.15,-21.15,21.15,48,55,4)
m.add_cylz('pilot',SX,0,22,70.9,73); m.add_cylz('shaft',SX,0,SHAFT,48.5,91); m.cut_box('flat',SX+2,SX+3,-3,3,74,91.1,0)
for i,(x,y0) in enumerate(MS): m.cut_cylz(f'm3_{i+1}',x,y0,2.6,68,71.1); m.cut_cylz(f'bolt_{i+1}',x,y0,5.4,47.9,50)
m.cut_cylz('low_recess',SX,0,10,47.9,49.5)
m.cut_box('link',SX-22,SX+22,-22,22,55,64,0); m.add_cylz('spindle',SX,0,SHAFT,55-.1,64+.1)
parts['motor'].cut_cylz('way',SX,0,SHAFT+.2,54.9,64.1)
m=bought('plug','Motor plug','ABS','#eeeae0','Part of the motor'); m.add_box('plug',SX-8,SX+8,21.1,26,49,55,0,why='Turn the motor so its plug faces the back. The laser arm wraps round the front and right side.'); m.cut_box('socket',SX-7,SX+7,22.5,26.1,50,54,0)
for nm,z0,z1,bo,zs in (('low',78.5,86.5,SHAFT+.05,82.5),('up',95.5,103.5,6.05,99.5)):
    m=bought('coupler_'+nm,'Jaw coupling, '+('motor' if nm=='low' else 'screw')+' half','6061-T6',ALU,'5 mm to 6 mm jaw (plum) coupling with a rubber star, 20 mm wide, 25 mm long. Its halves can slide apart a little, so lifting the screw does not pull on the motor')
    m.add_cylz('hub',SX,0,20,z0,z1)
    for j in range(3): a=math.radians(120*j+(0 if nm=='low' else 60)); c0,s0=math.cos(a),math.sin(a); m.add_cylz(f'jaw_{j+1}',SX+6.9*c0,6.9*s0,5.4,*((86.4,94.5) if nm=='low' else (87.5,95.6)))
    m.cut_cylz('bore',SX,0,bo,z0-.1,z1+.1); m.cut_cyly('set_screw',SX,zs,3,-10.1,0)
m=bought('star','Rubber star of the coupling','Nitrile rubber','#c23b2e','Part of the jaw coupling')
m.add_cylz('ring',SX,0,8.3,87.5,94.5)
for j in range(6): a=math.radians(60*j+30); [m.add_cylz(f'pad_{j+1}{q}',SX+ra*math.cos(a),ra*math.sin(a),1.45,87.5,94.5) for q,ra in zip('abc',(4.7,5.8,6.9))]
m.cut_cylz('hole',SX,0,7.2,87.4,94.6)
m=bought('screw','M6 lead screw','1018 steel','#c8b06a','M6 x 1.0 threaded rod, or the M6 bolt on hand with its head and damaged tip cut off, 108 mm')
pts=[(0,95.5),(2.45,95.5)]
for i in range(107): z=96+i; pts+=[(2.95,z+.42),(2.95,z+.58),(2.45,z+1)]
pts+=[(2.45,203.5),(0,203.5)]; m.add_rev('rod',SX,0,pts)
def hexnut(key,z0):
    m=bought(key,'M6 nut','1018 steel',STEEL,'M6 x 1.0 hex nut (on hand)'); m.add_hexz('nut',SX,0,9.9,z0,z0+5); m.cut_cylz('bore',SX,0,6.1,z0-.1,z0+5.1)
    for nm,a,b in (('low',z0,z0+.8),('top',z0+5,z0+4.2)): m.cut_rev(f'bevel_{nm}',SX,0,((4.9,a+(.01 if b<a else -.01)),(6.4,a+(.01 if b<a else -.01)),(6.4,b)))
for key,z0 in (('nut_top',117.8),('nut_low',106),('lock_1',171.4),('lock_2',176.4),('lock_3',191.6),('lock_4',196.6)): hexnut(key,z0)
for key,z0 in (('washer_low',181.4),('washer_top',190)): m=bought(key,'M6 flat washer','1018 steel',STEEL,'M6 flat washer (on hand)'); m.add_cylz('washer',SX,0,12,z0,z0+1.6); m.cut_cylz('bore',SX,0,6.4,z0-.1,z0+1.7)
m=bought('spring','Spring that takes up the play','304 stainless','#9aa2a8','Small compression spring, 10 mm outside, about 20 N when squeezed to 3.8 mm')
for i in range(3):
    z=111.5+i*1.4; m.add_rev(f'coil_{i+1}',SX,0,tuple((4.4+.5*math.cos(a*math.pi/4),z+.5*math.sin(a*math.pi/4)) for a in range(8)))
m.add_rev('core',SX,0,((4.3,111.5),(4.5,111.5),(4.5,114.3),(4.3,114.3)))
m=bought('bearing','608 bearing','1018 steel',STEEL,'608 bearing, 8 x 22 x 7 mm'); m.add_cylz('body',SX,0,22,183,190); m.cut_cylz('bore',SX,0,8.05,182.9,190.1)
for nm,a,b in (('low',182.9,183.6),('top',189.4,190.1)): m.cut_rev(f'shield_{nm}',SX,0,((6.1,a),(9.3,a),(9.3,b),(6.1,b)))
for i,x in enumerate(RX):
    m=bought(f'rod_{i+1}','Guide rod','1018 steel','#d3d8dc','6 mm hardened, ground linear shaft, 116.5 mm long. Plain soft rod wears under these bearings'); m.add_cylz('rod',x,RY,6,73,189.5)
    m=bought(f'slide_{i+1}','Long sliding bearing','1018 steel','#8b939a','LM6LUU long bearing, 6 x 12 x 35 mm'); m.add_cylz('shell',x,RY,12,88,123); m.cut_cylz('bore',x,RY,6.1,87.9,123.1)
    for j,z in enumerate((91.5,118.4)): m.cut_rev(f'groove_{j+1}',x,RY,((5.6,z),(6.1,z),(6.1,z+1.1),(5.6,z+1.1)))
for i,x in enumerate(SP):
    m=bought(f'limit_spring_{i+1}','Push limiter spring','304 stainless','#e2b71e','Yellow die spring, 8 x 4 x 20 mm, the kind used under 3D printer beds, about 7.6 N per mm')
    z0=184.2; L=17.75; N=7
    for j in range(N): z=z0+.9+j*(L-1.8)/(N-1); m.add_rev(f'coil_{j+1}',x,0,((2.1,z-.9),(3.95,z-.9),(3.95,z+.9),(2.1,z+.9)))
    m.add_rev('core',x,0,((2.1,z0),(2.3,z0),(2.3,z0+L),(2.1,z0+L)))
m=bought('switch','Stop switch','ABS','#202225','Small button switch without a lever, 20 x 6.4 x 10 mm body, two 2.4 mm holes 9.5 mm apart (Omron SS-5 or SS-01 size). Wire COM and NO')
m.add_boxy('body',23.1,42.9,178.5,188.7,-23.4,-17,0)
for i,x in enumerate(SW): m.cut_cyly(f'm2_{i+1}',x,181.4,2.35,-23.5,-16.9)
m.add_cylz('button',33,-20.2,2,188.6,189.7)
for i,x in enumerate((24.6,33,41.4)): m.add_box(f'pin_{i+1}',x-.25,x+.25,-21.8,-18.6,172.1,178.6,0)
m.tint={k:STEEL for k in('pin_1','pin_2','pin_3')}
# ============ screws ============ (drawn head up at the origin, head's underside at z = 0)
SCR=[]
def screw(size,L,wash=None):
    d,hd,hh,key={3:(2.9,5.5,3,2.5),2:(1.9,3.8,2,1.5)}[size]; k=f'm{size}x{L}'
    if k not in parts:
        m=bought(k,f'M{size} x {L} screw','304 stainless','#4a4f54',f'M{size} x {L} mm socket head screw'); m.add_cylz('head',0,0,hd,0,hh); m.add_cylz('shank',0,0,d,-L,.1); m.cut_hexz('key',0,0,key,hh*.45,hh+.1)
    return k
def nut3():
    if 'm3_nut' not in parts: m=bought('m3_nut','M3 nut','1018 steel',STEEL,'M3 hex nut'); m.add_hexz('nut',0,0,5.5,0,2.4); m.cut_cylz('bore',0,0,3.05,-.1,2.5)
    return 'm3_nut'
def lock3():
    if 'm3_lock' not in parts: m=bought('m3_lock','M3 lock nut','1018 steel',STEEL,'M3 nylon lock nut'); m.add_hexz('nut',0,0,5.5,0,2.9); m.add_cylz('collar',0,0,4.9,2.8,4); m.cut_cylz('bore',0,0,3.05,-.1,4.1)
    return 'm3_lock'
def nut2():
    if 'm2_nut' not in parts: m=bought('m2_nut','M2 nut','1018 steel',STEEL,'M2 hex nut'); m.add_hexz('nut',0,0,4,0,1.6); m.cut_cylz('bore',0,0,2.05,-.1,1.7)
    return 'm2_nut'
def wash(size):
    if size==9:
        if 'washer_m3_wide' not in parts: m=bought('washer_m3_wide','Wide M3 washer','304 stainless',STEEL,'Wide M3 washer, 9 mm across, 0.8 mm thick'); m.add_cylz('washer',0,0,9,0,.8); m.cut_cylz('bore',0,0,3.2,-.1,.9)
        return 'washer_m3_wide'
    k=f'washer_m{size}'; 
    if k not in parts: od,idd,t={3:(7,3.2,.5),2:(5,2.2,.3)}[size]; m=bought(k,f'M{size} washer','304 stainless',STEEL,f'M{size} washer, {od} mm wide'); m.add_cylz('washer',0,0,od,0,t); m.cut_cylz('bore',0,0,idd,-.1,t+.1)
    return k
def put(name,part,parent,o,up=(0,0,1)): SCR.append((name,part,parent,o,up))
for i,(x,y0) in enumerate(MS): put(f'motor_washer_{i+1}',wash(3),'holder',(x,y0,78)); put(f'motor_screw_{i+1}',screw(3,10),'holder',(x,y0,78.5))
for i,(x,z) in enumerate(CL): put(f'clip_screw_{i+1}',screw(3,8),'holder',(x,BK+1.8,z),(0,1,0))
LT=184.2+17.75
for i,x in enumerate(SP): put(f'limit_washer_{i+1}',wash(9),'holder',(x,0,LT)); put(f'limit_screw_{i+1}',screw(3,30),'holder',(x,0,LT+.8)); put(f'limit_nut_{i+1}',lock3(),'holder',(x,0,178),(0,0,-1))
for i,x in enumerate(SW): put(f'switch_washer_{i+1}',wash(2),'holder',(x,-23.4,181.4),(0,-1,0)); put(f'switch_screw_{i+1}',screw(2,12),'holder',(x,-23.7,181.4),(0,-1,0))
put('striker',screw(2,10),'limit_plate',(33,-20.2,199.7)); put('striker_nut_1',nut2(),'limit_plate',(33,-20.2,196)); put('striker_nut_2',nut2(),'limit_plate',(33,-20.2,191.4))
for i,(x,y0) in enumerate(RT): put(f'rod_washer_{i+1}',wash(2),'holder',(x,y0,189.6)); put(f'rod_screw_{i+1}',screw(2,5),'holder',(x,y0,189.9))
for i,(x,y0) in enumerate(BS): put(f'slide_washer_{i+1}',wash(2),'pusher',(x,y0,123)); put(f'slide_screw_{i+1}',screw(2,5),'pusher',(x,y0,123.3))
put('clamp_nut',nut3(),'holder',(-18.5,0,91)); put('clamp_screw',screw(3,20),'knob_clamp',(-18.5,0,108))
put('pusher_nut',nut3(),'pusher',(0,0,113.1)); put('pusher_screw',screw(3,16),'knob_pusher',(0,0,128))
STOCK={p for _,p,_,_,_ in SCR}
if __name__=='__main__':
    import partdown
    partdown.write()
