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
frame=[f'sketch plan on xz({f(-(BK+5))}) {{ outline = rect(80 mm, 130 mm, center: {P(16,121)}, corner: 4 mm){WIN} }}\nback = extrude(plan, 5 mm)']
frame+=['// The motor hangs under this shelf.',bx('motor_shelf',SX-22,SX+22,-22,BK+.5,71,77),cut_z('motor_hole',SX,0,23,70.9,77.1)]
for i,(a,b) in enumerate(((-15.5,-15.5),(15.5,-15.5),(-15.5,15.5),(15.5,15.5))): frame.append(cut_z(f'motor_screw{i}',SX+a,b,3.4,70.9,77.1))
frame+=["// The syringe's flange rests on this shelf, and the slot is open at the front so the syringe slides out.",bx('syringe_shelf',-24,14,-13,BK+.5,91,97),cut_z('barrel_hole',0,0,14.4,90.9,97.1),bx('barrel_slot',-7.2,7.2,-14,0,90.9,97.1,True),cut_z('clamp_hole',-18.5,0,4.4,90.9,97.1),hexcut('clamp_nut',-18.5,0,7.3,90.9,94.4)]
frame+=['// why: springy clip, 1.2 mm narrower than the syringe at its mouth, keeps the syringe upright.',
 f'sketch clip_plan on xy(68 mm) {{ outline = circle(r: 9.3 mm) + rect(8 mm, 18.5 mm, center: {P(0,BK+.5-9.25)}) - circle(r: 6.9 mm) - rect(30 mm, 10 mm, center: {P(0,-8)}) }}\nclip = extrude(clip_plan, 10 mm, down: true)']
frame+=['// The bearing in this shelf takes the push of the screw, so the motor does not have to.',bx('top_shelf',12,54,-13,BK+.5,176,186),cut_z('bearing_seat',SX,0,22.1,175.9,183),cut_z('collar_hole',SX,0,17,182.9,186.1)]
for i,x in enumerate(RX): frame+=[cut_z(f'rod_low{i}',x,RY,6.15,73,77.1),cut_z(f'rod_top{i}',x,RY,6.15,175.9,186.1)]
for i,(x,z) in enumerate(((-19,66),(-19,178),(50.5,104),(50.5,168))): frame.append(f'sketch mount{i}_plan on xz({f(-BK)}) {{ outline = circle(d: 3.4 mm, center: {P(x,z)}) }}\nmount{i} = cut(mount{i}_plan, depth: 5.1 mm)')
frame.append('// why: a screw and washer here stop the bearing from dropping when the plunger pulls back.')
for i,x in enumerate((SX-14.2,SX+14.2)): frame.append(cut_z(f'keeper{i}',x,-4,2.6,175.9,184))
prt('holder','Printed holder','#e6dfd1',J(*frame),f'place(back.start, at: {P(16,121)})')
# ---- printed carriage, drawn at the empty end of its travel
car=[bx('grip',-11.5,11.6,-11,11,106,120),bx('bar',11.5,49,-12,BK-1.5,106,120)]
for i,x in enumerate(RX): car.append(cyl_z(f'boss{i}',x,RY,15.4,101,120))
car+=[bx('boss_link',RX[0],RX[1],RY+1,RY+7,101,120)]
for i,x in enumerate(RX): car.append(cut_z(f'bearing{i}',x,RY,12.1,100.9,120.1))
car+=['// The round end of the plunger slides into this slot from the front.',cut_z('end_slot',0,0,18,109.8,113),bx('end_way',-9,9,-12,0,109.8,113,True),cut_z('stem_slot',0,0,11.6,105.9,110),bx('stem_way',-5.8,5.8,-12,0,105.9,110,True),
 cut_z('knob_hole',0,0,4.4,112.9,120.1),hexcut('knob_nut',0,0,7.3,112.9,116.3),cut_z('nut_body',SX,0,10.6,105.9,120.1),cut_z('nut_flange',SX,0,22.4,117,120.1)]
for i,(a,b) in enumerate(((8,0),(-8,0),(0,8),(0,-8))): car.append(cut_z(f'nut_screw{i}',SX+a,b,2.8,107,117.1))
prt('carriage','Printed pusher','#3f8fcf',J(*car),f'place(grip.start, at: {P(20,0)})')
# ---- clamp and knobs
prt('toe','Printed clamp','#d9a441',J(bx('toe',-24,-8.8,-5,5,99.5,104),bx('heel',-24,-21.5,-5,5,97,99.6),cut_z('hole',-18.5,0,4.4,99,104.1)),f'place(toe.start, at: {P(-16.4,0)})')
p=f'{OUT}/toe.part.txt'; t=open(p).read().rstrip()[:-1]; open(p,'w').write(t+'  frame turn = place(origin: [-18.5 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n')
def knob(name,x,z0,z1,l): prt(name,'Printed knob on an M4 screw','#3b4045',J(f'sketch k_plan on xy({f(z0)}) {{ outline = move(circle(d: 11 mm) - spin(circle(d: 2.4 mm, center: [6 mm, 0]), count: 8), by: {P(x,0)}) }}\nk = extrude(k_plan, {f(z1-z0)})',cyl_z('stud',x,0,4,z0-l,z0+1),'color stud "#b9c0c5"')); return
knob('clamp_knob',-18.5,104,111,12.6); knob('end_knob',0,122,129,9.9)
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
write('coupler','Shaft coupler','6061-T6','#aab2b8',J(cyl_z('body',SX,0,19,78.5,103.5),cut_z('low',SX,0,5.05,78.4,91.3),cut_z('up',SX,0,8.05,91.2,103.6)),B('5 mm to 8 mm shaft coupler, 19 x 25 mm'))
pts=[(0,91.6),(3.3,91.6)]; z=92
while z+2<=191: pts+=[(4,z+.6),(4,z+1.2),(3.2,z+2)]; z+=2
pts+=[(3.2,191.6),(0,191.6)]
write('screw','Lead screw','304 stainless','#b9c0c5','// rough: ridges stand in for the thread.\n'+rev('s',[(x,zz) for x,zz in pts]).replace('axis: y','axis: y)').replace('))',')')+f'\nplaced = move(s, by: {P(SX,0,0)})',B('T8 lead screw, 2 mm lead, 100 mm long'))
write('nut','Lead screw nut','360 brass','#c8a24b',J(cyl_z('flange',SX,0,22,117,120.5),cyl_z('body',SX,0,10.2,105.5,117.1),cut_z('bore',SX,0,8.2,105,121),*[cut_z(f'h{i}',SX+a,b,3.4,116.9,120.6) for i,(a,b) in enumerate(((8,0),(-8,0),(0,8),(0,-8)))]),B('T8 nut, 2 mm lead, anti-backlash type with a spring'))
for n,z0 in (('collar_low',168),('collar_top',183)): write(n,'Lock collar','6061-T6','#aab2b8',J(cyl_z('c',SX,0,14,z0,z0+8),cut_z('bore',SX,0,8.2,z0-.1,z0+8.1)),B('8 mm lock collar'))
write('bearing','608 bearing','1018 steel','#8b939a',J(cyl_z('b',SX,0,22,176,183),cut_z('bore',SX,0,8.2,175.9,183.1)),B('608 bearing, 8 x 22 x 7 mm'))
for i,x in enumerate(RX):
    write(f'rod{i}','Guide rod','304 stainless','#c5cbd0',cyl_z('r',x,RY,6,73,183),B('6 mm smooth steel rod, cut to 110 mm'))
    write(f'slide{i}','Sliding bearing','1018 steel','#8b939a',J(cyl_z('b',x,RY,12,101,120),cut_z('bore',x,RY,6.1,100.9,120.1)),B('LM6UU bearing, 6 x 12 x 19 mm'))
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
ALL=['holder','motor','coupler','screw','collar_low','bearing','collar_top','rod0','rod1','carriage','nut','slide0','slide1','end_knob','toe','clamp_knob','syringe','tip','plunger','rubber','henna','henna_tip','henna_end','skin']
A+=[f'  use {n} = part("{n}.part")' for n in ALL]
A.append('  joint stand = fixed(world, holder.o, same_way: true, offset_a: place(origin: [0, 0, 16 mm], z: [0, 0, 1], x: [1, 0, 0]))')
fx=lambda p,c,a='o',b='o':A.append(f'  joint {c}_j = fixed({p}.{a}, {c}.{b}, same_way: true)')
for c in('motor','bearing','rod0','rod1'): fx('holder',c)
A.append('  joint screw_j = revolute(holder.spin, screw.spin, same_way: true)')
for c in('coupler','collar_low','collar_top'): fx('screw',c)
A.append(f'  joint carriage_j = prismatic(holder.o, carriage.o, same_way: true, limit: 0..{ST} mm, at: 40 mm)')
for c in('nut','slide0','slide1'): fx('carriage',c)
A+=['  joint end_knob_j = prismatic(carriage.o, end_knob.o, same_way: true, limit: 0..6 mm, at: 0 mm)','  joint toe_j = revolute(holder.toe_at, toe.turn, same_way: true, limit: 0..90 deg, at: 0 deg)','  joint clamp_knob_j = prismatic(holder.o, clamp_knob.o, same_way: true, limit: 0..4 mm, at: 0 mm)',
 '  joint syringe_j = prismatic(holder.fwd, syringe.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)','  joint plunger_j = prismatic(carriage.fwd, plunger.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)']
fx('plunger','rubber'); fx('syringe','henna','henna_at'); fx('syringe','henna_tip'); fx('syringe','henna_end','end_at')
A+=['  joint tip_j = prismatic(syringe.down, tip.down, same_way: true, limit: 0..40 mm, at: 0 mm)','  joint skin_j = prismatic(holder.skin_at, skin.slide, same_way: true, limit: -22..22 mm, at: 0 mm)','}']
open(OUT+'/main.asm.txt','w').write('\n'.join(A)+'\n')
open(OUT+'/printer.txt','w').write('{"name":"Bambu Lab X2D","bed":["256 mm","256 mm","260 mm"]}')
