import math, os, sys
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'project'); os.makedirs(OUT,exist_ok=True)
HENNA='#7a4a1e'; BLUE='#3f8fcf'; BEIGE='#e6dfd1'; CLEAR='#dcebf2'; TAN='#cfa67c'; RED='#c0532f'; GREY='#8b939a'; DARK='#3b4045'; WHITE='#f2f4f5'
def f(v):
    s=('%.3f'%v).rstrip('0').rstrip('.')
    return '0' if s in('0','-0') else s+' mm'
def P(*a): return '['+', '.join(f(x) for x in a)+']'
def poly(pts): return 'polygon(['+', '.join(P(*p) for p in pts)+'])'
def write(name,title,mat,color,body,made,frames=None):
    dens={'Polypropylene':905,'Silicone rubber':1150,'Henna paste':1150,'Nitrile rubber':1200,'Soft PVC':1250,'Silicone skin':1100}
    m=f'material "{mat}"'+(f' (density: {dens[mat]} kg/m3)' if mat in dens else '')
    fr={'o':((0,0,0),(0,0,1),(1,0,0))}; fr.update(frames or {})
    t=['partdown 3',f'part "{title}" {{','  '+m]+['  '+x for x in made.split('\n')]+[f'  color "{color}"']
    t+=['  '+l for l in body.strip('\n').split('\n')]
    for k,(o,z,x) in fr.items(): t.append(f'  frame {k} = place(origin: {P(*o)}, z: [{z[0]}, {z[1]}, {z[2]}], x: [{x[0]}, {x[1]}, {x[2]}])')
    t.append('}')
    open(f'{OUT}/{name}.part.txt','w').write('\n'.join(t)+'\n')
PRINT='made by print(process: "SLS")'
def buy(d): return 'bought\ndesignation "%s"'%d
HALF='// The front half is taken away so that the henna inside can be seen.\nsection = cut(above: xz)'
def rev(n,pts,sk=None): return f'sketch {n}_half on xz {{ outline = {poly(pts)} }}\n{n} = revolve({n}_half, axis: y)'
def box(n,x0,x1,y0,y1,z0,z1,corner=0):
    c=f', corner: {f(corner)}' if corner else ''
    return f'sketch {n}_plan on xz({f(-y1)}) {{ outline = rect({f(x1-x0)}, {f(z1-z0)}, center: {P((x0+x1)/2,(z0+z1)/2)}{c}) }}\n{n} = extrude({n}_plan, {f(y1-y0)})'
def cyl_y(n,x,z,d,y0,y1): return f'sketch {n}_plan on xz({f(-y1)}) {{ outline = circle(d: {f(d)}, center: {P(x,z)}) }}\n{n} = extrude({n}_plan, {f(y1-y0)})'
def cyl_z(n,x,y,d,z0,z1): return f'sketch {n}_plan on xy({f(z0)}) {{ outline = circle(d: {f(d)}, center: {P(x,y)}) }}\n{n} = extrude({n}_plan, {f(z1-z0)})'
def cut_z(n,x,y,d,z0,z1): return f'sketch {n}_plan on xy({f(z1)}) {{ outline = circle(d: {f(d)}, center: {P(x,y)}) }}\n{n} = cut({n}_plan, depth: {f(z1-z0)})'

# ---------- shared parts ----------
# tip: opening at z = 0
write('tip','Tapered tip','Polypropylene',RED,rev('tip',[(.25,0),(.9,0),(4,27),(4.8,27),(4.8,33),(2.1,33),(2.1,26)])+'\n'+HALF,buy('Tapered plastic dispensing tip, 0.5 mm opening, 32 mm, luer lock'))
# 10 ml syringe: z = 0 is the inside of the bottom
def syringe(name,title,idd,od,L,fl,des):
    r,R=idd/2,od/2
    write(name,title,'Polypropylene',CLEAR,rev('barrel',[(1.3,-14),(2,-14),(2,-4),(3.5,-1.5),(R,-1.5),(R,L-2),(fl,L-2),(fl,L),(r,L),(r,0),(1.3,0)])+'\n'+HALF,buy(des))
syringe('syringe_big','10 ml syringe',14.5,17,75,13,'10 ml syringe, 14.5 mm bore')
syringe('syringe_small','1 ml syringe',4.8,6.8,62,8,'1 ml syringe, 4.8 mm bore')
def plunger(name,title,idd,L,disc,stem):
    r=idd/2-.05
    write(name,title,'Polypropylene',GREY,f'''// z = 0 is the rubber's lower face. The disc ends level with the arm that pushes it.
{rev('stem',[(0,6),(stem,6),(stem,L+4.5),(disc,L+4.5),(disc,L+6),(0,L+6)])}
{HALF}''',buy('Comes with the '+title.split(' plunger')[0]))
def rubber(name,idd): write(name,'Rubber seal of the plunger','Nitrile rubber','#26292c',rev('rubber',[(0,0),(idd/2,0),(idd/2,6),(0,6)])+'\n'+HALF,buy('Comes with the syringe'))
rubber('rubber_big',14.5); rubber('rubber_small',4.8)
plunger('plunger_big','10 ml syringe plunger',14.5,75,10,2.5)
plunger('plunger_small','1 ml syringe plunger',4.8,62,6,1.3)
# stepper: z = 0 is its face, shaft up
def stepper(name,title,s,L,sh,shl,des):
    write(name,title,'1018 steel',DARK,f'''sketch body_plan on xy {{ outline = rect({f(s)}, {f(s)}, corner: 3 mm) }}
body = extrude(body_plan, {f(L)}, down: true)
{cyl_z('shaft',0,0,sh,-.5,shl)}
color shaft "{GREY}"''',buy(des))
stepper('motor_17','Motor (NEMA 17)',42,34,5,14.5,'NEMA 17 stepper motor, 42 x 42 x 34 mm')
stepper('motor_11','Small motor (NEMA 11)',28,32,5,14.5,'NEMA 11 stepper motor, 28 x 28 x 32 mm')
stepper('motor_17_down','Pump motor (NEMA 17)',42,34,5,8,'NEMA 17 geared stepper motor')
# lead screw with visible ridges
def screw(name,L):
    pts=[(0,0),(2.5,0)]; z=0
    while z+2.5<=L: pts+=[(3,z+.9),(3,z+1.5),(2.5,z+2.5)]; z+=2.5
    pts+=[(2.5,L),(0,L)] if pts[-1][1]<L else [(0,L)]
    write(name,'Lead screw','304 stainless','#b9c0c5','// rough: ridges stand in for the M6 thread.\n'+rev('screw',pts),buy('M6 threaded rod, cut to length'))
write('coupler','Shaft coupler','6061-T6','#aab2b8',cyl_z('body',0,0,13,0,16)+'\n'+cut_z('lower',0,0,5.1,0,8)+'\n'+cut_z('upper',0,0,6.1,8,16),buy('5 mm to 6 mm shaft coupler'))
# servo: shaft end at origin, shaft up
write('servo','Small servo','ABS','#33507a','''sketch case_plan on xy(-29.9 mm) { outline = rect(22.8 mm, 12.2 mm, center: [5.5 mm, 0]) }
case = extrude(case_plan, 22.7 mm)
sketch ear_plan on xy(-14.5 mm) { outline = rect(32.2 mm, 12.2 mm, center: [5.5 mm, 0], corner: 1 mm) }
ears = extrude(ear_plan, 2.5 mm)
sketch boss_plan on xy(-7.2 mm) { outline = circle(d: 11.8 mm) }
boss = extrude(boss_plan, 4 mm)
sketch shaft_plan on xy(-3.2 mm) { outline = circle(d: 4.8 mm) }
shaft = extrude(shaft_plan, 3.2 mm)
color shaft "#c8a24b"''',buy('MG90S servo'))
# tap: origin = middle of the plug, flow along z, plug axis along y
def tap_body(name,title,left,low):
    b=box('block',-12,12,0,14,-12,12,4)+'\n'+rev('top_barb',[(0,10),(4,10),(4,13),(2,13),(2,21),(0,21)])
    b+='\n'+(rev('tip_stem',[(0,-10),(4.5,-10),(4.5,-15.8),(2.1,-15.8),(2.1,-23),(0,-23)]) if low else rev('low_barb',[(0,-10),(4,-10),(4,-13),(2,-13),(2,-21),(0,-21)]))
    if left: b+=f'\nsketch side_half on xz {{ outline = {poly([(-10,0),(-10,4),(-13,4),(-13,2),(-21,2),(-21,0)])} }}\nside_barb = revolve(side_half, axis: x)'
    b+='\nflow = cut(along: [[0, 0, 25 mm], [0, 0, -25 mm]], d: 3 mm)'
    if left: b+='\nside_flow = cut(along: [[-25 mm, 0, 0], [0, 0, 0]], d: 3 mm)'
    b+='\n'+f'sketch seat_plan on xz {{ outline = circle(d: 16 mm) }}\nseat = cut(seat_plan, depth: 12 mm)\nsketch key_plan on xz {{ outline = circle(d: 5 mm) }}\nkey_hole = cut(key_plan, depth: 20 mm)'
    b+='\n'+HALF
    write(name,title,'Polypropylene',WHITE,b,buy(title+', medical luer type'))
tap_body('tap','One-way tap',False,True); tap_body('tap_three_way','Three-way tap',True,False)
def plug(name,title,tee):
    b='// z points at the viewer here: the plug turns about it, and the bore lies in the cut face.\n'
    b+=cyl_y('plug',0,0,16,0,12)+'\n'+cyl_y('key',0,0,4.8,11.5,15)+'\n'+box('lever',-5,28,14.6,18.8,-4.5,4.5,2)+'\nsketch horn_plan on xz(-16 mm) { outline = circle(d: 4.9 mm) }\nhorn_hole = cut(horn_plan, depth: 3.5 mm)'
    b+='\nflow = cut(along: [[0, 0, 12 mm], [0, 0, -12 mm]], d: 3 mm)'
    if tee: b+='\nside_flow = cut(along: [[0, 0, 0], [9 mm, 0, 0]], d: 3 mm)'
    write(name,title,'Polypropylene',BLUE,b,buy('Part of the '+('three-way' if tee else 'one-way')+' tap'),{'turn':((0,0,0),(0,-1,0),(1,0,0))})
plug('plug','Turning plug',False); plug('plug_tee','Turning plug, T bore',True)
def slug(name,tee):
    b='flow = tube(along: [[0, 0, 7.7 mm], [0, 0, -7.7 mm]], d: 2.96 mm)'
    if tee: b+='\nside_flow = tube(along: [[0, 0, 0], [7.7 mm, 0, 0]], d: 2.96 mm)'
    write(name,'Henna in the tap','Henna paste',HENNA,b+'\n'+HALF,'made by "filled by hand"')
slug('henna_plug',False); slug('henna_plug_tee',True)
def henna_rev(name,title,pts): write(name,title,'Henna paste',HENNA,rev('henna',pts)+'\n'+HALF,'made by "filled by hand"')
def henna_col(name,idd,h): henna_rev(name,'Henna in the syringe',[(0,0),(idd/2-.05,0),(idd/2-.05,h),(0,h)])
# henna in the tip, z=0 opening up to the plug
henna_rev('henna_tip','Henna in the tip',[(0,0),(.24,0),(2.05,25.8),(1.48,26),(1.48,40.8),(0,40.8)])
# straight tube with henna
def tube(name,L): write(name,'Soft tube','Silicone rubber',TAN,rev('tube',[(2.02,0),(4,0),(4,L),(2.02,L)])+'\n'+HALF,buy('Silicone tube, 4 mm inside, 8 mm outside'))
def frod(name,L): write(name,'Guide rod','304 stainless','#c5cbd0',cyl_z('rod',0,0,5,0,L),buy('5 mm steel rod'))

def arm(name,dx):   # origin: plunger axis, z=0 = arm underside; screw at x=dx
    s=1 if dx>0 else -1
    x0,x1=(-9,dx+9) if dx>0 else (dx-9,9)
    b=box('bar',x0,x1,-6,6,0,8,2)+'\n'+box('guide',dx-7,dx+7,0,20,0,8,1)+'\n'+cyl_z('collar',dx,0,12,-6,1)
    b+='\n'+cut_z('screw_hole',dx,0,6.3,-7,9)+'\n'+cut_z('guide_hole',dx,13,5.3,-7,9)+f'\ncolor collar "#c8a24b"'
    write(name,'Pushing arm with nut','6061-T6',GREY,b,'made by machine\nor made by print(process: "SLS"), material "PA12"')

# ---------- head plates ----------
def servo_cut(n,x,z):  return [f'sketch {n}_plan on xz({f(-22)}) {{ outline = rect(12.8 mm, 23.4 mm, center: {P(x,z+5.5)}) }}',f'{n} = cut({n}_plan, depth: 6 mm)']
def plate(name,title,letter,l1,l2,outline,rest,cuts,frames,tx):
    b=[f'sketch plan on xz(-28 mm) {{ outline = {outline} }}','back = extrude(plan, 6 mm)']+rest+cuts
    b+=[f'sketch letter_plan on xz(-22 mm) {{ letter = text("{letter}", height: 14 mm, font: bold, at: {P(tx,288)}) }}','letter = extrude(letter_plan, 1 mm)',
        f'sketch name_plan on xz(-22 mm) {{ one = text("{l1}", height: 6 mm, font: bold, at: {P(tx+17,296.5)})\n    two = text("{l2}", height: 6 mm, font: bold, at: {P(tx+17,287)}) }}','names = extrude(name_plan, 1 mm)',
        'color letter "#26292c"','color names "#26292c"']
    write(name,title,'PA12',BEIGE,'\n'.join(b),PRINT,frames)
def outline(x0,x1,z0,tx0,tx1,tz):
    return f'rect({f(x1-x0)}, {f(308-z0)}, center: {P((x0+x1)/2,(308+z0)/2)}, corner: 5 mm) + rect({f(tx1-tx0)}, {f(z0+10-tz)}, center: {P((tx0+tx1)/2,(z0+10+tz)/2)}, corner: 4 mm)'
def saddle(n,x,zs,od):
    r=[]
    for i,(a,b) in enumerate(zs): r+=box(f'{n}{i}',x-(od/2+3),x+(od/2+3),2.5,23,a,b).split('\n')+cut_z(f'{n}{i}_bore',x,0,od+.1,a-.01,b+.01).split('\n')
    return r
def shelf(n,x,s,zt): return box(n,x-s/2,x+s/2,-s/2,23,zt,zt+4).split('\n')+cut_z(n+'_hole',x,0,16 if s>30 else 14,zt-.01,zt+4.01).split('\n')+cut_z(n+'_rod',x,13,5.05,zt+1,zt+4.01).split('\n')
def topb(n,x,z0): return box(n,x-8,x+8,-7,23,z0,z0+8,1.5).split('\n')+cut_z(n+'_screw',x,0,6.3,z0-.01,z0+8.01).split('\n')+cut_z(n+'_rod',x,13,5.05,z0-.01,z0+6).split('\n')

asm=[]; uses=[]; joints=[]
X=(1,0,0); Z=(0,0,1); Fm=(0,-1,0)
class D:
    def __init__(s,k): s.k=k; s.fr={}; s.fr['base']=((0,0,0),Z,X)
    def put(s,inst,part,o,kind='fixed',z=Z,x=X,pf='o',extra='',parent=None,pframe=None):
        uses.append(f'  use {s.k}_{inst} = part("{part}.part")')
        if parent is None:
            s.fr['f_'+inst]=(o,z,x); a=f'{s.k}_plate.f_{inst}'
        else: a=f'{s.k}_{parent}.{pframe or "o"}'
        joints.append(f'  joint {s.k}_{inst}_j = {kind}({a}, {s.k}_{inst}.{pf}, same_way: true{extra})')
def syr_drive(d,tag,x,zb,zf,col,colmax,mx,mt,ms,small,armname):
    """syringe with motor beside it"""
    k='small' if small else 'big'; L=62 if small else 75
    d.put('syringe'+tag,'syringe_'+k,(x,0,zb))
    d.put('henna'+tag,f'{d.k}_henna{tag}',(x,0,zb)); henna_col(f'{d.k}_henna{tag}',4.8 if small else 14.5,col)
    d.put('arm'+tag,armname,(x,0,zb+L+6),'prismatic',extra=f', limit: 0..{colmax} mm, at: {col} mm')
    d.put('plunger'+tag,'plunger_'+k,None,parent='arm'+tag,pframe='down')
    d.put('rubber'+tag,'rubber_'+k,None,parent='arm'+tag,pframe='down')
    d.put('motor'+tag,'motor_11' if ms<30 else 'motor_17',(mx,0,mt))
    d.put('coupler'+tag,'coupler',(mx,0,mt+7))
    top=zb+L+6+colmax+8+4
    sn=f'{d.k}_screw{tag}'; screw(sn,top+8-(mt+15)); d.put('screw'+tag,sn,(mx,0,mt+15))
    rn=f'{d.k}_rod{tag}'; frod(rn,top+6-(mt+1)-.2); d.put('rod'+tag,rn,(mx,13,mt+1))
    return shelf('shelf'+tag,mx,ms,mt)+topb('top'+tag,mx,top)
def tap_at(d,tag,z,tee):
    d.put('tap'+tag,'tap_three_way' if tee else 'tap',(0,0,z))
    d.put('plug'+tag,'plug_tee' if tee else 'plug',(0,0,z),'revolute',z=Fm,pf='turn',extra=', limit: 0..90 deg, at: 0 deg')
    d.put('slug'+tag,'henna_plug_tee' if tee else 'henna_plug',None,parent='plug'+tag)
    d.put('servo'+tag,'servo',(0,16,z),z=Fm,x=(0,0,1))
SK='skin'
def skin(d): d.put('skin','skin',(0,0,-.9),'prismatic',z=X,x=(0,0,-1),pf='slide',extra=', limit: -22..22 mm, at: 0 mm')
# skin strip: rounded like a forearm, top at z=0
write('skin','Skin','Silicone skin','#e9c19a','''sketch plan on yz(-50 mm) { outline = path([-32 mm, -14 mm], line([-32 mm, -10 mm]), arc([32 mm, -10 mm], through: [0, 0]), line([32 mm, -14 mm])) }
strip = extrude(plan, 100 mm)
soft = fillet(edges(strip.start + strip.end, strip.sides, convex), 2 mm)''','made by mold',{'slide':((0,0,0),X,(0,0,-1))})
COL=46
offs={'a':-240,'b':-112,'c':78,'e':238}
# ---- A
arm('arm_wide',45); arm('arm_near',32); 
a=D('a'); skin(a); a.put('tip','tip',(0,0,0)); a.put('tip_henna','henna_tip',(0,0,0)); tap_at(a,'',49,False)
tube('tube_long',39); a.put('tube','tube_long',(0,0,62.2))
henna_rev('henna_feed','Henna in the tube',[(0,57.2),(1.48,57.2),(1.48,0+70),(2,70),(2,91),(1.28,91),(1.28,105),(0,105)])
# tap barb ID is 3, syringe nose ID is 2.6
a.put('feed','henna_feed',(0,0,0))
ra=syr_drive(a,'',0,105,180,COL,60,45,150,42,False,'arm_wide')+saddle('saddle',0,[(108,116),(166,174)],17)
plate('a_plate','Head plate A','A','Syringe +','turning tap',outline(-36,72,95,-15,15,34),ra,servo_cut('servo_hole',0,49),a.fr,-31)
# ---- B
b=D('b'); skin(b); b.put('tip','tip',(0,0,0)); b.put('tube','tube_long',(0,0,62.2))
zc=49
vb='// z = 0 is the axis of the pin. Henna comes in at the top, passes the seat, and leaves at the bottom.\n'+box('block',-14,20,0,14,-12,12,3)
vb+='\n'+rev('top_barb',[(0,10),(4,10),(4,13),(2,13),(2,21),(0,21)])+'\n'+rev('tip_stem',[(0,-10),(4.5,-10),(4.5,-15.8),(2.1,-15.8),(2.1,-23),(0,-23)])
chan='[[0, 0, 25 mm], [0, 0, 8 mm], [8 mm, 0, 8 mm], [8 mm, 0, 0]]'
vb+=f'''
way_in = cut(along: {chan}, d: 3 mm, bend: 2 mm)
way_out = cut(along: [[0, 0, 0], [0, 0, -25 mm]], d: 3 mm)
sketch bore_half on xz {{ outline = {poly([(-6,0),(-6,3.5),(2,3.5),(2,1.5),(5,1.5),(5,3.5),(11,3.5),(11,1.6),(13,1.6),(13,3.5),(16,3.5),(16,1.6),(21,1.6),(21,0)])} }}
// why: the plug on the pin shuts the 3 mm seat, and pulling it further in draws henna back up the tip.
bore = cut(bore_half, axis: x)
{HALF}'''
write('valve','Pull-back valve body','PA12',WHITE,vb,PRINT+'\nor made by machine, material "6061-T6"')
PS=f"sketch pin_half on xz {{ outline = {poly([(-7,0),(-7,1.5),(12,1.5),(12,0)])} }}\npin_space = cut(pin_half, axis: x)\n{HALF}"
write('henna_valve_in','Henna before the seat','Henna paste',HENNA,f"""way_in = tube(along: {chan.replace('25 mm','20.9 mm')}, d: 2.96 mm, bend: 2 mm)
sketch in_half on xz {{ outline = {poly([(5.05,0),(5.05,3.45),(10.95,3.45),(10.95,0)])} }}
in_room = revolve(in_half, axis: x)
{PS}""",'made by "filled by hand"')
write('henna_valve_out','Henna after the seat','Henna paste',HENNA,f"""sketch out_half on xz {{ outline = {poly([(-5.95,0),(-5.95,3.45),(1.95,3.45),(1.95,0)])} }}
out_room = revolve(out_half, axis: x)
way_out = tube(along: [[0, 0, 0], [0, 0, -8 mm]], d: 2.96 mm)
{PS}""",'made by "filled by hand"')
write('henna_neck_pin','Henna around the thin neck of the pin','Henna paste',HENNA,f"sketch ring_half on xz {{ outline = {poly([(-1,.8),(-1,1.49),(8,1.49),(8,.8)])} }}\nring = revolve(ring_half, axis: x)\n{HALF}",'made by "filled by hand"')
write('pin','Sliding pin','304 stainless',BLUE,f'''// The pin is drawn in its open place. It slides 3.6 mm to the right: 3 mm shuts the seat, 0.6 mm sucks back.
sketch pin_half on xz {{ outline = {poly([(-4,0),(-4,1.5),(-1,1.5),(-1,.8),(8,.8),(8,1.5),(32,1.5),(32,0)])} }}
pin = revolve(pin_half, axis: x)
{box('yoke',30,40,-3,7,-9,9,2)}
sketch slot_plan on xz {{ outline = slot(from: [35 mm, -5 mm], to: [35 mm, 5 mm], width: 4.3 mm) }}
slot = cut(slot_plan)''','made by machine',{'slide':((0,0,0),X,(0,0,1))})
import math as m
ang=m.radians(90+36.87); cx,cz=3*m.cos(ang),3*m.sin(ang)
write('crank','Servo crank','PA12',DARK,cyl_y('disc',0,0,16,8,16)+'\n'+cyl_y('stud',cx,cz,4,-3,9),PRINT,{'turn':((0,0,0),Fm,X)})
write('o_ring','Rubber seal','Nitrile rubber','#26292c',f'sketch ring_half on xz {{ outline = circle(d: 1.9 mm, center: [0, 2.45 mm]) }}\nring = revolve(ring_half, axis: x)\n{HALF}',buy('O-ring, 3 mm inside, 2 mm thick'))
b.put('valve','valve',(0,0,zc)); b.put('henna_in','henna_valve_in',(0,0,zc)); b.put('henna_out','henna_valve_out',(0,0,zc)); b.put('seal','o_ring',(14.5,0,zc))
b.put('pin','pin',(0,0,zc),'prismatic',z=X,x=Z,pf='slide',extra=', limit: 0..3.6 mm, at: 0 mm')
b.put('henna_neck','henna_neck_pin',None,parent='pin')
b.fr['f_crank']=((36.8-1.8+1.8-.0,0,zc),Fm,X)
uses.append('  use b_crank = part("crank.part")')
b.put('servo','servo',(36.8,16,zc),z=Fm,x=(0,0,1))
CR=True
henna_rev('henna_feed_b','Henna in the tube',[(0,70.1),(2,70.1),(2,91),(1.28,91),(1.28,105),(0,105)]); b.put('feed','henna_feed_b',(0,0,0))
RC=.24+1.81*6/25.8
henna_rev('henna_drop','Henna at the end of the tip',[(0,0),(RC,0),(.24,-6),(0,-6)]); b.put('tip_end','henna_drop',(0,0,6))
henna_rev('henna_tip_b','Henna in the tip',[(0,6),(RC,6),(2.05,25.8),(1.48,26),(1.48,40.9),(0,40.9)]); b.put('tip_henna','henna_tip_b',(0,0,0))
rb=syr_drive(b,'',0,105,180,COL,60,45,150,42,False,'arm_wide')+saddle('saddle',0,[(108,116),(166,174)],17)
rb+=box('valve_back',-14,20,14,23,38,60).split('\n')
plate('b_plate','Head plate B','B','Syringe +','pull-back valve',outline(-36,72,95,-15,48,34),rb,servo_cut('servo_hole',36.8,zc),b.fr,-31)
joints.append('  joint b_crank_j = revolute(b_plate.f_crank, b_crank.turn, same_way: true, follows: b_pin_j, ratio: -20.48 deg/mm)')
# ---- C
c=D('c'); skin(c); c.put('tip','tip',(0,0,0)); c.put('tip_henna','henna_tip',(0,0,0)); tap_at(c,'_low',49,False); tap_at(c,'_top',95,True)
tube('tube_short',19.6); c.put('tube_low','tube_short',(0,0,62.2)); c.put('tube_top','tube_short',(0,0,108.2))
henna_rev('henna_link','Henna between the taps',[(0,57.2),(1.48,57.2),(1.48,70),(2,70),(2,74),(1.48,74),(1.48,86.8),(0,86.8)]); c.put('link','henna_link',(0,0,0))
henna_rev('henna_neck','Henna under the small syringe',[(0,103.2),(1.48,103.2),(1.48,116),(2,116),(2,120),(1.28,120),(1.28,134),(0,134)]); c.put('neck','henna_neck',(0,0,0))
cx0=-72
def bend(name,title,pts,d,wall,col,mat,made,bendr,extra=''):
    w=f', wall: {f(wall)}' if wall else ''
    write(name,title,mat,col,f'pipe = tube(along: [{", ".join(P(*p) for p in pts)}], d: {f(d)}{w}, bend: {f(bendr)})\n{extra}{HALF}',made)
TB=buy('Silicone tube, 4 mm inside, 8 mm outside')
bend('c_tube','Refill tube',[(cx0,0,130),(cx0,0,95),(-13.2,0,95)],8,1.98,TAN,'Silicone rubber',TB,24)
bend('c_tube_henna','Henna in the refill tube',[(cx0,0,119.9),(cx0,0,95),(-21.1,0,95)],4,0,HENNA,'Henna paste','made by "filled by hand"',24,
  f'nose = tube(along: [[{f(cx0)}, 0, 119 mm], [{f(cx0)}, 0, 134 mm]], d: 2.56 mm)\nend = tube(along: [[-22 mm, 0, 95 mm], [-8.2 mm, 0, 95 mm]], d: 2.96 mm)\n')
c.put('refill_tube','c_tube',(0,0,0)); c.put('refill_henna','c_tube_henna',(0,0,0))
rc=syr_drive(c,'_small',0,134,196,24,42,32,158,28,True,'arm_near')+syr_drive(c,'_big',cx0,134,209,34,46,cx0+34,168,28,False,'arm_near2')
arm('arm_near2',34)
rc+=saddle('sad_s',0,[(137,145),(184,192)],6.8)+saddle('sad_b',cx0,[(137,145),(195,203)],17)
plate('c_plate','Head plate C','C','Small syringe refilled','from a big one',outline(-96,54,80,-15,15,34),rc,servo_cut('servo_low',0,49)+servo_cut('servo_top',0,95),c.fr,-91)
# ---- E   progressive cavity pump
d_,e_=5.,1.5; RP=10.; zs0,zs1=38.,82.
e=D('e'); skin(e); e.put('tip','tip',(0,0,0))
henna_rev('henna_tip_e','Henna in the tip',[(0,0),(.24,0),(2.05,25.8),(1.48,26),(1.48,33.9),(4.4,37.9),(0,37.9)]); e.put('tip_henna','henna_tip_e',(0,0,0))
# body origin: z as in the dispenser
body=[box('block',-14,14,0,22,33.5,106,2)]
body.append(rev('tip_stem',[(0,35),(4.5,35),(4.5,33.2),(2.1,33.2),(2.1,26),(0,26)]))
body.append(f'sketch inlet_half on xz {{ outline = {poly([(-13,90),(-13,94),(-15,94),(-15,92),(-23,92),(-23,90)])} }}\ninlet = revolve(inlet_half, axis: x, at: 90 mm)')
body.append(f'sketch outlet_half on xz {{ outline = {poly([(0,25),(1.5,25),(1.5,34),(4.5,38.01),(0,38.01)])} }}\noutlet = cut(outlet_half, axis: y)')
body.append(f'sketch room_half on xz {{ outline = {poly([(0,82),(8,82),(8,100),(2.6,100),(2.6,101.5),(4.6,101.5),(4.6,104),(2.6,104),(2.6,107),(0,107)])} }}\nroom = cut(room_half, axis: y)')
body.append('inlet_way = cut(along: [[-25 mm, 0, 90 mm], [-5 mm, 0, 90 mm]], d: 3 mm)')
n=int((zs1-zs0)/1.0)+1; names=[]
W=d_; off=2*e_
for i in range(n):
    z=zs0+(zs1-zs0)*i/(n-1); a=360*z/(2*RP)
    body.append(f'sketch s{i} on xy({f(z)}) {{ outline = turn(slot(from: {P(-off,0)}, to: {P(off,0)}, width: {f(W)}), {a%360 if False else a:.2f} deg) }}'); names.append(f's{i}')
body.append(f'twist = cut(loft: [{", ".join(names)}])'); body.append(HALF)
for q in ('twist.walls','room.walls','outlet.walls'): body.append(f'color {q} "{HENNA}"')
write('pump_body','Pump body with twisted hole','Nitrile rubber','#565c62','\n'.join(body),'made by mold\nor made by print(process: "SLA")')
rb_=[]; names=[]; n=int((zs1-zs0)/.5)+1
for i in range(n):
    z=zs0+(zs1-zs0)*i/(n-1); t=2*math.pi*z/RP
    rb_.append(f'sketch r{i} on xy({f(z)}) {{ outline = circle(d: {f(d_)}, center: {P(e_*math.cos(t),e_*math.sin(t))}) }}'); names.append(f'r{i}')
rb_.append(f'rotor = loft([{", ".join(names)}])'); rb_.append(cyl_z('head',0,0,7.4,82,87.5)); rb_.append(cut_z('socket',0,0,5.2,83.4,88))
write('rotor','Twisting rotor','304 stainless','#b4bcc2','\n'.join(rb_),'made by machine')
write('link','Link with a universal joint at each end','304 stainless','#e0b93c',f"""// It carries the turning from the centred motor shaft to the rotor, whose middle wobbles in a 3 mm circle.
// rough: the cross pins of the two joints are left out.
rod = tube(along: [{P(0,0,95)}, {P(e_,0,86)}], d: 2.4 mm)
sketch top_half on xz {{ outline = path([0, 92.5 mm], arc([0, 97.5 mm], through: [2.5 mm, 95 mm])) }}
top_ball = revolve(top_half, axis: y)
sketch low_half on xz {{ outline = path([{f(e_)}, 83.5 mm], arc([{f(e_)}, 88.5 mm], through: [{f(e_+2.5)}, 86 mm])) }}
low_ball = revolve(low_half, axis: y, at: {f(e_)})""",buy('Small double universal joint'),{'rotor_axis':((e_,0,0),Z,X)})
write('drive_cup','Drive shaft','304 stainless',GREY,cyl_z('cup',0,0,8,92.5,99.5)+'\n'+cut_z('cup_bore',0,0,5.2,92,97.6)+'\n'+cyl_z('shaft',0,0,5,99,112),'made by turn')
e.put('pump','pump_body',(0,0,0))
e.put('orbit','link',(0,0,0),'revolute',extra=', at: -90 deg')
e.put('rotor','rotor',None,'revolute',parent='orbit',pframe='rotor_axis',extra=', follows: e_orbit_j, ratio: -2, at: 180 deg')
e.put('cup','drive_cup',(0,0,0),'revolute',extra=', follows: e_orbit_j, ratio: -1, at: 90 deg')
write('shaft_seal','Shaft seal','Nitrile rubber','#26292c',rev('ring',[(2.5,101.7),(4.55,101.7),(4.55,103.8),(2.5,103.8)])+'\n'+HALF,buy('Rubber shaft seal, 5 mm'))
e.put('shaft_seal','shaft_seal',(0,0,0))
e.put('motor','motor_17_down',(0,0,120),z=(0,0,-1),x=X)
ex=-58
bend('e_tube','Feed tube',[(ex,0,130),(ex,0,90),(-15.2,0,90)],8,1.98,TAN,'Silicone rubber',TB,24)
bend('e_tube_henna','Henna in the feed tube',[(ex,0,119.9),(ex,0,90),(-23.1,0,90)],4,0,HENNA,'Henna paste','made by "filled by hand"',24,
  f'nose = tube(along: [[{f(ex)}, 0, 119 mm], [{f(ex)}, 0, 134 mm]], d: 2.56 mm)\nend = tube(along: [[-24 mm, 0, 90 mm], [-8.1 mm, 0, 90 mm]], d: 2.96 mm)\n')
e.put('feed_tube','e_tube',(0,0,0)); e.put('feed_henna','e_tube_henna',(0,0,0))
EC=40
e.put('syringe','syringe_big',(ex,0,134)); e.put('henna','e_henna',(ex,0,134)); henna_col('e_henna',14.5,EC)
write('follower','Spring-pushed plunger','Polypropylene',GREY,cyl_z('rod',0,0,4,6,84)+'\n'+HALF,buy('Comes with the 10 ml syringe, stem cut down'))
e.put('plunger','follower',(ex,0,134),'prismatic',extra=f', limit: 0..40 mm, at: {EC} mm')
e.put('rubber','rubber_big',None,parent='plunger')
SL=75-EC-6.2
write('feed_spring','Spring that keeps the pump fed','304 stainless','#9aa2a8',f'// z = 0 is the spring\'s upper end, against the cap.\ncoil = tube(along: [helix_dummy], d: 1 mm)',buy('Long soft compression spring'))
write('feed_spring','Spring that keeps the pump fed','304 stainless','#9aa2a8',f'coil = tube(along: helix(d: 10.5 mm, pitch: {f((SL-1.4)/7)}, turns: 7, about: place(origin: [0, 0, {f(-SL+.7)}], z: [0, 0, 1])), d: 1.2 mm)',buy('Long soft compression spring'))
e.put('spring','feed_spring',(ex,0,209))
write('feed_cap','Clip-on cap','PA12',GREY,cyl_z('cap',0,0,30,0,4)+'\n'+cut_z('rod_hole',0,0,4.6,-1,5)+'\n'+HALF,PRINT); e.put('cap','feed_cap',(ex,0,209.05))
re_=saddle('saddle',ex,[(137,145),(195,203)],17)+shelf('shelf',0,42,116)[:4]
plate('e_plate','Head plate E','E','Twisting-rotor','pump',outline(-84,30,80,-15,15,34),re_,[],e.fr,-79)
# arms need the frame where the plunger hangs: rubber bottom is L+6 under the arm
for nm,L in (('arm_wide',75),('arm_near',62),('arm_near2',75)):
    p=f'{OUT}/{nm}.part.txt'; t=open(p).read().rstrip()[:-1]
    open(p,'w').write(t+f'  frame down = place(origin: [0, 0, {f(-(L+6))}], z: [0, 0, 1], x: [1, 0, 0])\n}}\n')
out=['partdown 3','assembly "Four ways to feed henna" {']
for k in 'abce': out.append(f'  use {k}_plate = part("{k}_plate.part")')
out+=uses
for k in 'abce': out.append(f'  joint {k}_plate_j = fixed(world, {k}_plate.base, same_way: true, offset_a: place(origin: {P(offs[k],0,16)}, z: [0, 0, 1], x: [1, 0, 0]))')
out+=joints+['}']
open(f'{OUT}/main.asm.txt','w').write('\n'.join(out)+'\n')
