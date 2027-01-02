import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
OFF={'a':-240,'b':-112,'c':78,'e':238}; Z0=16; H='#8d5a28'
mm=lambda v:f'{round(v,3)} mm'
def W(k,x,z,y=-1): return [mm(OFF[k]+x),mm(y),mm(z+Z0)]
def line(k,name,x0,L,taper=False):
    return {name:{'on':k+'_skin','at':[mm(x0),0,'0.35 mm'],'scale':[0.01,1,1],'shapes':[{'tube':[[0,0,0],[mm(L*.5),0,0],[mm(L),0,0]],'d':['1.8 mm','1.1 mm','0.4 mm'] if taper else '1.8 mm','color':'#5f3713','finish':'matte','ghost':True}]}}
def flow(k,name,pts,d): return {name:{'opacity':0,'shapes':[{'tube':[W(k,x,z,-.2) for x,z in pts],'d':mm(d),'flow':'25 mm/s','finish':'gloss','color':'#a8713a','ghost':True}]}}
def drv(t,T,j,to,b=None,**kw):
    s={'t':f'{t} s','for':f'{T} s','drive':j,'to':to,'hold':'999 s'}; s.update(kw)
    if b: s['button']=b
    return s
def chg(t,T,n,**kw): return {'t':f'{t} s','for':f'{T} s','change':n,**kw}
def mark(k,n,x,z,txt,when=None,y=-6):
    m={'mark':n,'at':W(k,x,z,y),'text':txt}
    if when: m['when']=when
    return m
def cam(k,x,z,span): return {'from':['14 deg','7 deg'],'at':W(k,x,z,0),'span':mm(span)}
FR={'friction':'20 N'}
joints={}
for j in ['a_arm_j','b_arm_j','c_arm_small_j','c_arm_big_j','e_plunger_j']: joints[j]={'friction':'15 N','sound':'motor'}
joints['e_plunger_j']['sound']='plain'
for k in 'abce': joints[k+'_skin_j']={'friction':'3 N','start':'22 mm','sound':'plain'}
joints['b_pin_j']={'friction':'3 N','sound':'motor'}
for j in ['a_plug_j','c_plug_low_j','c_plug_top_j']: joints[j]={'friction':'0.05 N·m','sound':'motor'}
joints['e_orbit_j']={'friction':'0.02 N·m','sound':'motor'}
import re
names=re.findall(r'use (\w+) = part',open(HERE+'/project/main.asm.txt').read())
flex=[n for n in names if not n.endswith('_plate')]
S=[]
# ---- A
S.append({'title':'A Turning tap','duration':'8 s','camera':cam('a',14,118,400),
 'joints':{'a_plug_j':{'friction':'0.05 N·m','sound':'motor','start':'90 deg'}},
 'props':{**line('a','a_line',-22,40),**line('a','a_tail',18,4,True),**flow('a','a_flow',[(0,128),(0,90),(0,60),(0,30),(0,8)],1.6)},
 'steps':[drv(.3,.6,'a_plug_j','0 deg','Draw a line'),chg(.9,.2,'a_flow',opacity=1),
  drv(1,4,'a_arm_j','34 mm'),chg(1,4,'a_henna',scale=[1,1,round(34/46,4)]),drv(1,4.4,'a_skin_j','-22 mm'),
  chg(1,4,'a_line',scale=[1,1,1]),drv(5,.4,'a_plug_j','90 deg'),chg(5,.2,'a_flow',opacity=0),chg(5,.4,'a_tail',scale=[1,1,1])],
 'electronics':{'sensors':{'tap':{'joint':'a_plug_j'}},'loop':{'open':'tap < 20 deg'},'outputs':[
  mark('a','Motor',45,133,'turns the screw, which lowers the arm',y=-24),mark('a','Syringe',-10,150,'holds the henna'),
  mark('a','Tap',-12,49,'OPEN: henna runs through','open'),mark('a','Tap',-12,49,'SHUT: a quarter turn blocks it','not(open)'),
  mark('a','Tip',-4,12,'leaves a small tail at the end')]},
 'expect':['joint of a_plug_j over 80 deg']})
# ---- B
S.append({'title':'B Pull-back valve','duration':'8 s','camera':cam('b',14,118,400),
 'joints':{'b_pin_j':{'friction':'3 N','sound':'motor','start':'3.6 mm'}},
 'props':{'b_tip_end':None} if 0 else {**line('b','b_line',-22,40),**flow('b','b_flow',[(0,128),(0,90),(0,62)],1.6),**flow('b','b_flow_low',[(0,42),(0,25),(0,8)],1.6)},
 'steps':[chg(0,.05,'b_tip_end',scale=[1,1,.03]),
  drv(.3,.35,'b_pin_j','3 mm','Draw a line'),chg(.3,.35,'b_tip_end',scale=[1,1,1]),drv(.65,.35,'b_pin_j','0 mm'),chg(1,.2,'b_flow',opacity=1),chg(1,.2,'b_flow_low',opacity=1),
  drv(1,4,'b_arm_j','34 mm'),chg(1,4,'b_henna',scale=[1,1,round(34/46,4)]),drv(1,4,'b_skin_j','-18 mm'),
  chg(1,4,'b_line',scale=[1,1,1]),chg(4.9,.2,'b_flow',opacity=0),chg(4.9,.2,'b_flow_low',opacity=0),drv(5,.5,'b_pin_j','3 mm'),drv(5.6,.6,'b_pin_j','3.6 mm'),chg(5.6,.6,'b_tip_end',scale=[1,1,.03]),
  ],
 'electronics':{'sensors':{'pin':{'joint':'b_pin_j'}},'loop':{'shut':'pin > 2.9 mm'},'outputs':[
  mark('b','Motor',45,133,'turns the screw, which lowers the arm',y=-24),mark('b','Syringe',-10,150,'holds the henna'),
  mark('b','Blue pin',-14,49,'OPEN: henna flows around its thin neck','not(shut)'),mark('b','Blue pin',-14,49,'PULLED BACK: shuts and sucks henna up','shut'),
  mark('b','Tip',-4,12,'stops with a clean end')]},
 'expect':['joint of b_pin_j over 3.4 mm']})
# ---- C
S.append({'title':'C Small + big syringe','duration':'14 s','camera':cam('c',-20,138,470),
 'joints':{'c_plug_low_j':{'friction':'0.05 N·m','sound':'motor','start':'90 deg'}},
 'props':{**line('c','c_line',-22,40),**line('c','c_tail',18,3.5,True),**flow('c','c_flow',[(0,150),(0,100),(0,50),(0,8)],1.5),
   **flow('c','c_refill',[(-72,150),(-72,119),(-65,102),(-48,95),(-25,95),(-4,95)],1.8),**flow('c','c_refill_up',[(0,99),(0,120),(0,140)],1.5)},
 'steps':[drv(.3,.6,'c_plug_low_j','0 deg','Draw a line'),chg(.9,.2,'c_flow',opacity=1),
  drv(1,4,'c_arm_small_j','6 mm'),chg(1,4,'c_henna_small',scale=[1,1,.25]),drv(1,4.4,'c_skin_j','-22 mm'),chg(1,4,'c_line',scale=[1,1,1]),
  chg(5,.2,'c_flow',opacity=0),drv(5,.4,'c_plug_low_j','90 deg'),chg(5,.4,'c_tail',scale=[1,1,1]),
  drv(7,.6,'c_plug_top_j','90 deg','Refill the small syringe'),chg(7.6,.2,'c_refill',opacity=1),chg(7.6,.2,'c_refill_up',opacity=1),
  drv(7.7,3.5,'c_arm_small_j','40 mm'),chg(7.7,3.5,'c_henna_small',scale=[1,1,round(40/24,4)]),
  drv(7.7,3.5,'c_arm_big_j','30.3 mm'),chg(7.7,3.5,'c_henna_big',scale=[1,1,round(30.3/34,4)]),
  chg(11.2,.2,'c_refill',opacity=0),chg(11.2,.2,'c_refill_up',opacity=0),drv(11.4,.6,'c_plug_top_j','0 deg')],
 'electronics':{'sensors':{'top':{'joint':'c_plug_top_j'},'low':{'joint':'c_plug_low_j'}},'loop':{'fill':'top > 70 deg','feed':'top < 20 deg','open':'low < 20 deg'},'outputs':[
  mark('c','Big syringe',-82,165,'stores most of the henna'),mark('c','Small syringe',3,182,'thin, so it meters finely'),
  mark('c','Top tap',-12,95,'joins big to small: REFILLING','fill'),mark('c','Top tap',-12,95,'joins small to tip','feed'),
  mark('c','Low tap',-12,49,'OPEN: drawing','open'),mark('c','Low tap',-12,49,'SHUT','not(open)')]},
 'expect':['joint of c_plug_top_j under 5 deg','joint of c_plug_low_j over 80 deg']})
# ---- E
S.append({'title':'E Twisting-rotor pump','duration':'8 s','camera':cam('e',-20,118,400),
 'props':{**line('e','e_line',-22,39),**line('e','e_tail',17,5,True),**flow('e','e_flow',[(-58,150),(-58,113),(-51,97),(-34,90),(-10,90)],1.8),**flow('e','e_flow_low',[(0,36),(0,20),(0,8)],1.6)},
 'steps':[drv(.6,4,'e_orbit_j','-684 deg','Draw a line'),chg(.6,.2,'e_flow',opacity=1),chg(.6,.2,'e_flow_low',opacity=1),drv(.6,4,'e_plunger_j','34 mm'),chg(.6,4,'e_henna',scale=[1,1,.85]),chg(.6,4,'e_spring',scale=[1,1,round((75-34-6.2)/(75-40-6.2),4)]),
  drv(.6,4.5,'e_skin_j','-22 mm'),chg(.6,4,'e_line',scale=[1,1,1]),chg(4.6,.2,'e_flow',opacity=0),chg(4.6,.2,'e_flow_low',opacity=0),chg(4.6,.5,'e_tail',scale=[1,1,1])],
 'electronics':{'outputs':[mark('e','Feed syringe',-68,155,'a spring pushes henna toward the pump'),mark('e','Motor',0,135,'only turns the rotor',y=-24),
  mark('e','Rotor',-14,62,'each turn carries pockets of henna down'),mark('e','Tip',-4,12,'flow depends on rotor speed')]},
 'expect':[]})
def zoom(t,T,c): return {'t':f'{t} s','for':f'{T} s','camera':c}
WIDE={k:sc['camera'] for sc,k in zip(S,'abce')}
S[0]['steps']+=[zoom(3.6,1,cam('a',4,42,150)),zoom(6.6,1,WIDE['a'])]
S[1]['steps']+=[zoom(3.6,1,cam('b',8,40,130)),zoom(7,1,WIDE['b'])]
S[3]['steps']+=[zoom(1.2,1,cam('e',0,62,190)),zoom(5.6,1,WIDE['e'])]
for sc,k in zip(S,'abce'):
    hide=[chg(0,.05,n,opacity=0) for n in names if not n.startswith(k+'_')]
    sc['steps']=hide+sc['steps']
T={'title':'Try it','about':'Illustrated, not simulated: the line, the plunger travel and the rotor speed are exaggerated so you can see them.','show':'world','format':'4.163','physics':8,'result':'illustrated',
 'scaleProp':False,'design':{'fixed':True,'flexible':flex},'joints':joints,'scenes':S}
json.dump(T,open(HERE+'/project/try_it.tab.txt','w'),indent=1,ensure_ascii=False)
