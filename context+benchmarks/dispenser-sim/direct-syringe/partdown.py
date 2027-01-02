"""Writes the parts and the assembly for the 3D view."""
import os, glob, math
from pump import *
DENS={'Polypropylene':905,'Henna paste':1150,'Nitrile rubber':1200,'Motor iron and copper':4300,'Silicone skin':1100}
def f(v): s=n(v); return '0' if s=='0' else s+' mm'
def P(*a): return '['+', '.join(f(x) for x in a)+']'
def body(nm,m,k,a):
    a=[tuple(tuple(float(q) for q in p) for p in x) if isinstance(x,(tuple,list)) else float(x) for x in a]
    act=lambda sk,d:f'  {nm} = '+(f'extrude({nm}_plan, {f(d)})' if m=='+' else f'cut({nm}_plan, depth: {f(d)})')
    sk=lambda pl,o:f'  sketch {nm}_plan on {pl} {{ outline = {o} }}'
    cr=lambda c:f', corner: {f(c)}' if c else ''
    # extrudes run along the plane's normal, cuts against it
    if k in('box','cylz','hexz'):
        if k=='box': x0,x1,y0,y1,z0,z1,c=a; o=f'rect({f(x1-x0)}, {f(y1-y0)}, center: {P((x0+x1)/2,(y0+y1)/2)}{cr(c)})'
        elif k=='cylz': x,y,d,z0,z1=a; o=f'circle(d: {f(d)}, center: {P(x,y)})'
        else: x,y,d,z0,z1=a; o=f'move(ngon(6, across: {f(d)}), by: {P(x,y)})'
        return [sk(f'xy({f(z0 if m=="+" else z1)})',o),act(0,z1-z0)]
    if k in('boxy','cyly','prismy'):
        if k=='boxy': x0,x1,z0,z1,y0,y1,c=a; o=f'rect({f(x1-x0)}, {f(z1-z0)}, center: {P((x0+x1)/2,(z0+z1)/2)}{cr(c)})'
        elif k=='cyly': x,z,d,y0,y1=a; o=f'circle(d: {f(d)}, center: {P(x,z)})'
        else: pts,y0,y1=a; o='polygon(['+', '.join(P(*p) for p in pts)+'])'
        return [sk(f'xz({f(-y1 if m=="+" else -y0)})',o),act(0,y1-y0)]
    if k in('cylx','prismx'):
        if k=='cylx': y,z,d,x0,x1=a; o=f'circle(d: {f(d)}, center: {P(y,z)})'
        else: pts,x0,x1=a; o='polygon(['+', '.join(P(*p) for p in pts)+'])'
        return [sk(f'yz({f(x0 if m=="+" else x1)})',o),act(0,x1-x0)]
    if k=='rev':
        x,y,pts=a; L=[]
        pl='xz' if y==0 else f'xz({f(-y)})'
        o='polygon(['+', '.join(P(p[0]+x,p[1]) for p in pts)+'])'; ax='axis: y'+(f', at: {f(x)}' if x else '')
        return [sk(pl,o),f'  {nm} = '+(f'revolve({nm}_plan, {ax})' if m=='+' else f'cut({nm}_plan, {ax})')]
    raise KeyError(k)
FR={}
def frame(k,nm,o,z=(0,0,1),x=(1,0,0)): FR.setdefault(k,[]).append((nm,o,z,x))
FWD=((0,0,0),(0,-1,0)); DOWN=((0,0,0),(0,0,-1))
for k in parts: frame(k,'o',(0,0,0))
frame('bearing','spin',(SX,0,0)); frame('holder','ls_at',(0,0,201.95)); frame('screw','spin',(SX,0,0)); frame('holder','fwd',*FWD); frame('barrel','fwd',*FWD); frame('pusher','fwd',*FWD); frame('plunger','fwd',*FWD)
frame('barrel','down',*DOWN); frame('tip','down',*DOWN); frame('holder','toe_at',(-18.5,0,0)); frame('clamp','turn',(-18.5,0,0))
frame('barrel','henna_at',(0,0,37)); frame('barrel','end_at',(0,0,5)); frame('holder','skin_at',(0,0,0),(1,0,0),(0,1,0))
for nm,k,par,o,up in SCR: frame(par,'f_'+nm,o,up,(1,0,0) if up[0]==0 else (0,1,0))
BED={'holder':('back','end',None),'pusher':('arm','top',None)}
def asm():
    st=[k for k in order if k not in STOCK]; J=[]; fx=lambda nm,a,b:J.append(f'joint {nm}_j = fixed({a}, {b}, same_way: true)')
    L=['partdown 3','assembly "5 ml henna pump" {']+[f'  use {k} = part("{k}.part")' for k in st]+[f'  use {nm} = part("{k}.part")' for nm,k,*_ in SCR]+['  use skin = part("skin.part")']
    J.append('joint stand = fixed(world, holder.o, same_way: true, offset_a: place(origin: [0, 0, 16 mm], z: [0, 0, 1], x: [1, 0, 0]))')
    for k in ('motor','motor_caps','plug','rod_1','rod_2','clip','switch'): fx(k,'holder.o',k+'.o')
    J.append('joint lift_j = prismatic(holder.o, bearing.o, same_way: true, limit: 0..2 mm, at: 0 mm)'); fx('limit_plate','bearing.o','limit_plate.o')
    for i in '12': J.append(f'joint limit_spring_{i}_j = fixed(holder.ls_at, limit_spring_{i}.o, same_way: true)')
    J.append('joint screw_j = revolute(bearing.spin, screw.spin, same_way: true)')
    for k in ('coupler_low','coupler_up','star','lock_1','lock_2','lock_3','lock_4','washer_low','washer_top','sleeve'): fx(k,'screw.o',k+'.o')
    J.append('joint carriage_j = prismatic(holder.o, pusher.o, same_way: true, limit: 0..44 mm, at: 40 mm)')
    for k in ('nut_top','nut_low','spring','slide_1','slide_2'): fx(k,'pusher.o',k+'.o')
    J+=['joint end_knob_j = prismatic(pusher.o, knob_pusher.o, same_way: true, limit: 0..1 mm, at: 0 mm)','joint toe_j = revolute(holder.toe_at, clamp.turn, same_way: true, limit: 0..90 deg, at: 0 deg)',
        'joint clamp_knob_j = prismatic(holder.o, knob_clamp.o, same_way: true, limit: 0..1 mm, at: 0 mm)','joint syringe_j = prismatic(holder.fwd, barrel.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)',
        'joint plunger_j = prismatic(pusher.fwd, plunger.fwd, same_way: true, limit: 0..90 mm, at: 0 mm)']
    fx('marks','barrel.o','marks.o'); fx('rubber','plunger.o','rubber.o')
    J+=['joint henna_j = fixed(barrel.henna_at, henna.o, same_way: true)']; fx('henna_tip','barrel.o','henna_tip.o'); J.append('joint henna_end_j = fixed(barrel.end_at, henna_end.o, same_way: true)')
    J+=['joint tip_j = prismatic(barrel.down, tip.down, same_way: true, limit: 0..40 mm, at: 0 mm)','joint skin_j = prismatic(holder.skin_at, skin.slide, same_way: true, limit: -22..22 mm, at: 0 mm)']
    for nm,k,par,o,up in SCR: fx(nm,f'{par}.f_{nm}',nm+'.o')
    return '\n'.join(L+['  '+j for j in J]+['}'])+'\n'
LOCAL={'limit_spring_1':201.95,'limit_spring_2':201.95,'henna':37,'henna_end':5}   # drawn from their own lower end, so the movie can shrink them
def write():
    for g in glob.glob(OUT+'/*.part.txt'): os.remove(g)
    for k,p in parts.items():
        d=f' (density: {DENS[p.mat]} kg/m3)' if p.mat in DENS else ''
        t=['partdown 3',f'part "{p.title}" {{',f'  material "{p.mat}"{d}']+['  '+x for x in p.made.split('\n')]+[f'  color "{p.color}"']
        for m,nm,kd,a,why in p.ops:
            if k in LOCAL:
                z=LOCAL[k]; a=(*a[:3],a[3]-z,a[4]-z) if kd=='cylz' else (a[0],a[1],tuple((r,q-z) for r,q in a[2]))
            if why: t.append('  // '+why)
            t+=body(nm,m,kd,a)
        for nm,c in p.tint.items(): t.append(f'  color {nm} "{c}"')
        for nm,o,z,x in FR.get(k,[]): t.append(f'  frame {nm} = place(origin: {P(*o)}, z: [{z[0]}, {z[1]}, {z[2]}], x: [{x[0]}, {x[1]}, {x[2]}])')
        open(f'{OUT}/{k}.part.txt','w').write('\n'.join(t+['}'])+'\n')
        open(OUT+'/main.asm.txt','w').write(asm())
    import shutil  # files that are not parts of the pump
    for g in('skin.part.txt','design.json','manifest.txt','printer.txt'): shutil.copy(os.path.join(H,'base',g),OUT)
