"""Syringe right above the tip, no valve. Sizes in mm, z = 0 is the opening of the tip, syringe axis is x = y = 0."""
import os, re, sys
H=os.path.dirname(os.path.abspath(__file__))
src=open(next(p for p in (os.path.join(H,'../four/gen.py'),os.path.join(H,'../four-feeds/gen.py')) if os.path.exists(p))).read().split('# ---------- shared parts')[0]
exec(src.replace("os.path.dirname(os.path.abspath(__file__))",repr(H)))
PR='made by print(walls: 4, infill: 40)'
SX=33; RX=(24,42); RY=18; BK=26.5; ST=44
def bx(n,x0,x1,y0,y1,z0,z1,cut=False):   # block drawn on a flat xy sketch
    top=f'sketch {n}_plan on xy({f(z1)}) {{ outline = rect({f(x1-x0)}, {f(y1-y0)}, center: {P((x0+x1)/2,(y0+y1)/2)}) }}\n'
    return top+(f'{n} = cut({n}_plan, depth: {f(z1-z0)})' if cut else f'{n} = extrude({n}_plan, {f(z1-z0)}, down: true)')
def hexcut(n,x,y,af,z0,z1): return f'sketch {n}_plan on xy({f(z1)}) {{ outline = move(ngon(6, across: {f(af)}), by: {P(x,y)}) }}\n{n} = cut({n}_plan, depth: {f(z1-z0)})'
def prt(name,title,color,body,bed=None,mat='PETG'):
    write(name,title,mat,color,body,PR)
    if bed:
        p=f'{OUT}/{name}.part.txt'; t=open(p).read().rstrip()[:-1]; open(p,'w').write(t+f'  frame print_bed = {bed}\n}}\n')
J=lambda *a:'\n'.join(a)
# ---- printed holder
WIN=f' - rect(22 mm, 58 mm, center: {P(-1,139)}, corner: 4 mm) - rect(28 mm, 54 mm, center: {P(33,143)}, corner: 4 mm)'
cut_clip='\n'.join(f'sketch clip_screw{i}_plan on xz({f(-BK)}) {{ outline = circle(d: 3.4 mm, center: {P(x,63)}) }}\nclip_screw{i} = cut(clip_screw{i}_plan, depth: 5.1 mm)\nsketch clip_head{i}_plan on xz({f(-BK-1.8)}) {{ outline = circle(d: 6.4 mm, center: {P(x,63)}) }}\nclip_head{i} = cut(clip_head{i}_plan, depth: 3.3 mm)' for i,x in enumerate((-5,5)))
frame=[f'sketch plan on xz({f(-(BK+5))}) {{ outline = rect(80 mm, 136 mm, center: {P(16,124)}, corner: 4 mm){WIN} }}\nback = extrude(plan, 5 mm)']
frame+=['// The motor hangs under this shelf.',bx('motor_shelf',SX-22,SX+22,-22,BK+.5,71,77),cut_z('motor_hole',SX,0,23,70.9,77.1)]
for i,(a,b) in enumerate(((-15.5,-15.5),(15.5,-15.5),(-15.5,15.5),(15.5,15.5))): frame.append(cut_z(f'motor_screw{i}',SX+a,b,3.4,70.9,77.1))
frame+=["// The syringe's flange rests on this shelf, and the slot is open at the front so the syringe slides out.",bx('syringe_shelf',-24,14,-13,BK+.5,91,97),bx('lip_post',13.4,16.6,-7,7,91,103),bx('lip',9,16.6,-7,7,99.75,103),cut_z('barrel_hole',0,0,14.4,90.9,97.1),bx('barrel_slot',-7.2,7.2,-14,0,90.9,97.1,True),cut_z('clamp_hole',-18.5,0,4.4,90.9,97.1),hexcut('clamp_nut',-18.5,0,7.3,90.9,94.4)]
frame+=[cut_clip]
frame+=['// The bearing in this shelf takes the push of the screw, so the motor does not have to.',bx('top_shelf',12,54,-13,BK+.5,182,192),cut_z('bearing_seat',SX,0,22.1,181.9,189),cut_z('nut_hole',SX,0,18,188.9,192.1)]
for i,x in enumerate(RX): frame+=[cut_z(f'rod_low{i}',x,RY,6.15,73,77.1),cut_z(f'rod_top{i}',x,RY,6.15,181.9,192.1)]
for i,(x,z) in enumerate(((-19,66),(-19,184),(50.5,104),(50.5,160))): frame.append(f'sketch mount{i}_plan on xz({f(-BK)}) {{ outline = circle(d: 3.4 mm, center: {P(x,z)}) }}\nmount{i} = cut(mount{i}_plan, depth: 5.1 mm)')
frame.append('// why: a screw and washer here stop the bearing from dropping when the plunger pulls back.')
for i,x in enumerate((SX-14.2,SX+14.2)): frame.append(cut_z(f'keeper{i}',x,-4,2.6,181.9,190))
frame.append('// why: these corners stiffen the shelves where the printed layers would otherwise split.')
for n,x0,x1,z0,z1 in (('g1',12,15,182,170),('g2',51,54,182,170),('g3',11,14.5,77,89),('g4',51.5,55,77,89),('g5',-24,-20.5,91,79),('g6',9.5,13,91,79)):
    frame.append(f'sketch {n}_plan on yz({f(x0)}) {{ outline = polygon([{P(BK+.5,z0)}, {P(BK-11.5,z0)}, {P(BK+.5,z1)}]) }}\n{n} = extrude({n}_plan, {f(x1-x0)})')
prt('holder','Printed holder','#e6dfd1',J(*frame),f'place(back.start, at: {P(16,124)})')
# ---- printed carriage, drawn at the empty end of its travel
car=[bx('grip',-11.5,11.6,-11,11,106,123),bx('bar',11.5,49,-12,BK-1.5,106,123)]
for i,x in enumerate(RX): car.append(cyl_z(f'boss{i}',x,RY,15.4,84,123))
car+=[bx('boss_link',RX[0],RX[1],RY+1,RY+7,84,123)]
for i,x in enumerate(RX): car.append(cut_z(f'bearing{i}',x,RY,12.1,85,123.1)+'\n'+cut_z(f'rod_way{i}',x,RY,8,83.9,85.1))
car+=['// The round end of the plunger slides into this slot from the front.',cut_z('end_slot',0,0,18,110,113),bx('end_way',-9,9,-12,0,110,113,True),cut_z('stem_slot',0,0,11.6,105.9,110),bx('stem_way',-5.8,5.8,-12,0,105.9,110,True),
 cut_z('knob_hole',0,0,4.4,112.9,123.1),hexcut('knob_nut',0,0,7.3,112.9,116.3),'// The top nut pushes the plunger down. The spring and lower nut take up the play, so pulling back starts at once.',cut_z('screw_way',SX,0,6.8,105.9,123.1),hexcut('top_nut',SX,0,10.2,117.8,123.1),hexcut('low_nut',SX,0,10.3,105.9,114.8)]
prt('carriage','Printed pusher','#3f8fcf',J(*car),f'place(grip.start, at: {P(20,0)})')
write('clip','Printed syringe clip','PETG','#d9a441',f'''// why: a separate piece printed lying flat, so its two arms bend along the layers and do not split.
sketch plan on xy(68 mm) {{ outline = circle(r: 9.3 mm) + rect(18 mm, {f(BK-20)}, center: {P(0,(BK+20)/2)}) + rect(8 mm, 15 mm, center: {P(0,14)}) - circle(r: 6.9 mm) - rect(30 mm, 10 mm, center: {P(0,-7.3)}) }}
clip = extrude(plan, 10 mm, down: true)
'''+J(*[f'sketch s{i}_plan on xz({f(-BK)}) {{ outline = circle(d: 2.6 mm, center: {P(x,63)}) }}\ns{i} = cut(s{i}_plan, depth: -1 mm)' if 0 else f's{i} = cut(along: [{P(x,BK+1,63)}, {P(x,BK-9,63)}], d: 2.6 mm)' for i,x in enumerate((-5,5))]),PR)
# ---- clamp and knobs
prt('toe','Printed clamp','#d9a441',J(bx('toe',-24,-8.8,-5,5,99.5,104),bx('heel',-24,-21.5,-5,5,97,99.6),cut_z('hole',-18.5,0,4.4,99,104.1)),f'place(toe.start, at: {P(-16.4,0)})')
p=f'{OUT}/toe.part.txt'; t=open(p).read().rstrip()[:-1]; open(p,'w').write(t+'  frame turn = place(origin: [-18.5 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n')
def knob(name,x,z0,z1,l): prt(name,'Printed knob on an M4 screw','#3b4045',J(f'sketch k_plan on xy({f(z0)}) {{ outline = move(circle(d: 11 mm) - spin(circle(d: 2.4 mm, center: [6 mm, 0]), count: 8), by: {P(x,0)}) }}\nk = extrude(k_plan, {f(z1-z0)})',cyl_z('stud',x,0,4,z0-l,z0+1),'color stud "#b9c0c5"')); return
knob('clamp_knob',-18.5,104,111,12.6); knob('end_knob',0,125,132,13)
# ---- bought
B=buy
SY='5 ml luer lock syringe, 12 mm bore. Measure yours, brands differ. New one for each person'
write('syringe','5 ml syringe','Polypropylene',CLEAR,rev('barrel',[(1.1,26),(2,26),(2.1,33.2),(4.95,33.2),(4.95,27),(6.1,27),(6.1,35),(6.8,35),(6.8,97),(8,97),(8,99.5),(6.03,99.5),(6.03,37),(1.1,37)])+f'\nsketch ear_plan on xy(97 mm) {{ outline = rect(26 mm, 15 mm, corner: 5 mm) - circle(r: 6.9 mm) }}\near = extrude(ear_plan, 2.5 mm)\n// Only the barrel\'s front half is taken away, so that the henna can be seen.\nsketch window_plan on xy(96.9 mm) {{ outline = rect(20 mm, 10 mm, center: [0, -5 mm]) }}\nwindow = cut(window_plan, depth: 75 mm)',B(SY))
write('tip','Tapered tip','Polypropylene',RED,rev('tip',[(.25,0),(.9,0),(4,27),(4.6,27),(4.6,33),(2.15,33),(2.05,25.8)])+'\n'+HALF,B('Tapered plastic dispensing tip, 0.5 mm opening, 32 mm, luer lock. New one for each person'))
write('plunger','Plunger','Polypropylene','#dfe5e8',rev('stem',[(0,42),(4.6,42),(4.6,110),(8.5,110),(8.5,112),(0,112)]),B('Comes with the syringe'))
write('rubber','Rubber end of the plunger','Nitrile rubber','#26292c',rev('rubber',[(0,37),(6,37),(6,42),(0,42)]),B('Comes with the syringe'))
mo='NEMA 17 stepper motor, 42 x 42 x 23 mm, 17 N·cm, 5 mm shaft'
write('motor','Motor','Motor iron and copper',DARK,f'''sketch body_plan on xy(71 mm) {{ outline = rect(42.3 mm, 42.3 mm, center: {P(SX,0)}, corner: 4 mm) }}
body = extrude(body_plan, 23 mm, down: true)
{cyl_z('pilot',SX,0,22,70.9,73)}
{cyl_z('shaft',SX,0,5,72,91)}
color shaft "{GREY}"''',B(mo))
p=f'{OUT}/motor.part.txt'; t=open(p).read().replace('"Motor iron and copper"','"Motor iron and copper" (density: 3400 kg/m3)'); open(p,'w').write(t)
write('coupler','Shaft coupler','6061-T6','#aab2b8',J(cyl_z('body',SX,0,19,78.5,103.5),cut_z('low',SX,0,5.05,78.4,91.3),cut_z('up',SX,0,6.05,91.2,103.6)),B('5 mm to 6 mm flexible clamping coupler, 19 x 25 mm'))
pts=[(0,91.6),(2.5,91.6)]; z=92
while z+2<=201: pts+=[(3,z+.7),(3,z+1.3),(2.5,z+2)]; z+=2
pts+=[(2.5,201.8),(0,201.8)]
write('screw','M6 lead screw','1018 steel','#c8b06a','// rough: ridges stand in for the 1 mm thread.\n'+rev('s',pts).replace('axis: y)','axis: y)')+f'\nplaced = move(s, by: {P(SX,0,0)})',B('M6 x 1.0 threaded rod, or the M6 bolt on hand with its head and damaged tip cut off, about 110 mm'))
def hexnut(name,z0,t='M6 nut'): write(name,t,'1018 steel','#b9c0c5',J(f'sketch h_plan on xy({f(z0)}) {{ outline = move(ngon(6, across: 9.9 mm), by: {P(SX,0)}) }}\nh = extrude(h_plan, 5 mm)',cut_z('bore',SX,0,6.1,z0-.1,z0+5.1)),B('M6 x 1.0 hex nut (on hand)'))
for n,z0 in (('nut_top',117.9),('nut_low',106),('jam1',170.4),('jam2',175.4),('jam3',190.6),('jam4',195.6)): hexnut(n,z0)
for n,z0 in (('washer_low',180.4),('washer_top',189)): write(n,'M6 flat washer','1018 steel','#8b939a',J(cyl_z('c',SX,0,12,z0,z0+1.6),cut_z('bore',SX,0,6.4,z0-.1,z0+1.7)),B('M6 flat washer (on hand)'))
write('spring','Spring that takes up the play','304 stainless','#9aa2a8',f'coil = tube(along: helix(d: 8.8 mm, pitch: 1.2 mm, turns: 2, about: place(origin: {P(SX,0,111.8)}, z: [0, 0, 1])), d: 1 mm)',B('Small compression spring, 10 mm outside, about 20 N when squeezed to 3.5 mm'))
write('bearing','608 bearing','1018 steel','#8b939a',J(cyl_z('b',SX,0,22,182,189),cut_z('bore',SX,0,8.1,181.9,189.1)),B('608 bearing, 8 x 22 x 7 mm'))
for i,x in enumerate(RX):
    write(f'rod{i}','Guide rod','304 stainless','#c5cbd0',cyl_z('r',x,RY,6,73,191),B('6 mm smooth steel rod, cut to 118 mm'))
    write(f'slide{i}','Sliding bearing','1018 steel','#8b939a',J(cyl_z('b',x,RY,12,85,120),cut_z('bore',x,RY,6.1,84.9,120.1)),B('LM6LUU long bearing, 6 x 12 x 35 mm'))
prt('sleeve','Printed sleeve','#3f8fcf',J(cyl_z('c',SX,0,7.95,182.1,188.9),cut_z('bore',SX,0,6.15,182,189)),f'place(c.start, at: {P(SX,0)})')
for i,x in enumerate((SX-14.2,SX+14.2)): write(f'keeper{i}','Screw and wide washer','304 stainless','#b9c0c5',J(cyl_z('washer',x,-4,10,181,182),cyl_z('head',x,-4,5.5,179,181.1),cyl_z('stud',x,-4,2.5,181.5,190)),B('M3 x 10 screw with a 10 mm wide washer'))
write('henna','Henna in the syringe','Henna paste',HENNA,cyl_z('h',0,0,11.96,0,40),'made by "filled by hand"')
write('henna_tip','Henna in the tip','Henna paste',HENNA,rev('h',[(0,5),(.60,5),(2.0,25.8),(1.05,26),(1.05,37),(0,37)]),'made by "filled by hand"')
write('henna_end','Henna at the opening','Henna paste',HENNA,rev('h',[(0,0),(.59,0),(.2,-5),(0,-5)]),'made by "filled by hand"')
write('skin','Skin','Silicone skin','#e9c19a','''sketch plan on yz(-50 mm) { outline = path([-32 mm, -14 mm], line([-32 mm, -10 mm]), arc([32 mm, -10 mm], through: [0, 0]), line([32 mm, -14 mm])) }
strip = extrude(plan, 100 mm)
soft = fillet(edges(strip.start + strip.end, strip.sides, convex), 2 mm)''','made by mold',{'slide':((0,0,0),(1,0,0),(0,0,-1))})
def addf(name,line):
    p=f'{OUT}/{name}.part.txt'; t=open(p).read().rstrip()[:-1]; open(p,'w').write(t+'  '+line+'\n}\n')
fwd='z: [0, -1, 0], x: [1, 0, 0]'
for n in('holder','syringe','carriage','plunger'): addf(n,f'frame fwd = place(origin: [0, 0, 0], {fwd})')
addf('holder','frame skin_at = place(origin: [0, 0, -0.9 mm], z: [1, 0, 0], x: [0, 0, -1])'); addf('holder','frame toe_at = place(origin: [-18.5 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])')
addf('holder',f'frame spin = place(origin: {P(SX,0,0)}, z: [0, 0, 1], x: [1, 0, 0])'); addf('screw',f'frame spin = place(origin: {P(SX,0,0)}, z: [0, 0, 1], x: [1, 0, 0])')
addf('syringe','frame henna_at = place(origin: [0, 0, 37 mm], z: [0, 0, 1], x: [1, 0, 0])'); addf('syringe','frame end_at = place(origin: [0, 0, 5 mm], z: [0, 0, 1], x: [1, 0, 0])')
addf('syringe','frame down = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])'); addf('tip','frame down = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])')
A=['partdown 3','assembly "Syringe right above the tip" {']
ALL=['holder','motor','coupler','screw','jam1','jam2','jam3','jam4','washer_low','washer_top','sleeve','bearing','keeper0','keeper1','clip','rod0','rod1','carriage','nut_top','nut_low','spring','slide0','slide1','end_knob','toe','clamp_knob','syringe','tip','plunger','rubber','henna','henna_tip','henna_end','skin']
A+=[f'  use {n} = part("{n}.part")' for n in ALL]
A.append('  joint stand = fixed(world, holder.o, same_way: true, offset_a: place(origin: [0, 0, 16 mm], z: [0, 0, 1], x: [1, 0, 0]))')
fx=lambda p,c,a='o',b='o':A.append(f'  joint {c}_j = fixed({p}.{a}, {c}.{b}, same_way: true)')
for c in('motor','bearing','rod0','rod1','keeper0','keeper1','clip'): fx('holder',c)
A.append('  joint screw_j = revolute(holder.spin, screw.spin, same_way: true)')
for c in('coupler','jam1','jam2','jam3','jam4','washer_low','washer_top','sleeve'): fx('screw',c)
A.append(f'  joint carriage_j = prismatic(holder.o, carriage.o, same_way: true, limit: 0..{ST} mm, at: 40 mm)')
for c in('nut_top','nut_low','spring','slide0','slide1'): fx('carriage',c)
A+=['  joint end_knob_j = prismatic(carriage.o, end_knob.o, same_way: true, limit: 0..1 mm, at: 0 mm)','  joint toe_j = revolute(holder.toe_at, toe.turn, same_way: true, limit: 0..90 deg, at: 0 deg)','  joint clamp_knob_j = prismatic(holder.o, clamp_knob.o, same_way: true, limit: 0..1 mm, at: 0 mm)',
 '  joint syringe_j = prismatic(holder.fwd, syringe.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)','  joint plunger_j = prismatic(carriage.fwd, plunger.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)']
fx('plunger','rubber'); fx('syringe','henna','henna_at'); fx('syringe','henna_tip'); fx('syringe','henna_end','end_at')
A+=['  joint tip_j = prismatic(syringe.down, tip.down, same_way: true, limit: 0..40 mm, at: 0 mm)','  joint skin_j = prismatic(holder.skin_at, skin.slide, same_way: true, limit: -22..22 mm, at: 0 mm)','}']
open(OUT+'/main.asm.txt','w').write('\n'.join(A)+'\n')
open(OUT+'/printer.txt','w').write('{"name":"Bambu Lab X2D","bed":["256 mm","256 mm","260 mm"]}')
