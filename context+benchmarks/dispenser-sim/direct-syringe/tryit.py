import json, os, re
HERE=os.path.dirname(os.path.abspath(__file__)); Z0=16
mm=lambda v:f'{round(v,3)} mm'
W=lambda x,z,y=-14:[mm(x),mm(y),mm(z+Z0)]
def drv(t,T,j,to,b=None):
    s={'t':f'{t} s','for':f'{T} s','drive':j,'to':to,'hold':'999 s'}
    if b: s['button']=b
    return s
chg=lambda t,T,n,**k:{'t':f'{t} s','for':f'{T} s','change':n,**k}
cam=lambda x,z,span,a='16 deg',b='9 deg':{'from':[a,b],'at':W(x,z,0),'span':mm(span)}
zoom=lambda t,T,c:{'t':f'{t} s','for':f'{T} s','camera':c}
def mark(n,x,z,txt,when=None,y=-14):
    m={'mark':n,'at':W(x,z,y),'text':txt}
    if when: m['when']=when
    return m
def line(name,x0,L): return {name:{'on':'skin','at':[mm(x0),0,'0.35 mm'],'scale':[0.01,1,1],'shapes':[{'tube':[[0,0,0],[mm(L*.5),0,0],[mm(L),0,0]],'d':'1.8 mm','color':'#5f3713','finish':'matte','ghost':True}]}}
m={'friction':'8 N','sound':'motor'}; p={'friction':'6 N','sound':'plain'}
joints={'lift_j':{'friction':'5 N','sound':'plain'},'carriage_j':m,'screw_j':{'friction':'0.3 N·m','sound':'plain'},'end_knob_j':p,'clamp_knob_j':p,'toe_j':{'friction':'0.05 N·m','sound':'plain'},'syringe_j':p,'plunger_j':p,'tip_j':p,'skin_j':{'friction':'15 N','start':'22 mm','sound':'plain'}}
names=re.findall(r'use (\w+) = part',open(HERE+'/project/main.asm.txt').read())
WIDE=cam(14,95,340)
def pump(t,T,a,b):    # carriage a to b mm; screw turns once per 1 mm
    return [drv(t,T,'carriage_j',mm(b)),drv(t,T,'screw_j',f'{round(-(40-b)*360)} deg'),chg(t,T,'henna',scale=[1,1,round(max(b,.05)/40,4)])]
S=[]
up='carriage_j > 0'
S.append({'title':'Draw and stop','duration':'11 s','camera':WIDE,'props':{**line('l1',-22,20),**line('l2',4,16)},
 'steps':[*pump(.4,3,40,36),drv(.4,3,'skin_j','2 mm','Draw a line'),chg(.4,3,'l1',scale=[1,1,1]),
  *pump(3.5,.4,36,37.2),chg(3.5,.4,'henna_end',scale=[1,1,.35]),zoom(2.2,1,cam(4,34,130)),
  drv(4.2,1.4,'skin_j','-4 mm'),*pump(5.8,.4,37.2,36),chg(5.8,.4,'henna_end',scale=[1,1,1]),
  *pump(6.2,2.6,36,33),drv(6.2,2.6,'skin_j','-20 mm'),chg(6.2,2.6,'l2',scale=[1,1,1]),
  *pump(8.9,.4,33,34.2),chg(8.9,.4,'henna_end',scale=[1,1,.35]),zoom(9.3,1,WIDE)],
 'electronics':{'sensors':{'push':{'joint':'carriage_j'}},'loop':{},'outputs':[
  mark('Motor',33,58,'turns the screw',y=-26),mark('Blue pusher',20,156,'moves down to draw, and up a little to stop'),
  mark('Syringe',-10,80,'5 ml of henna, right above the tip'),mark('Tip',-4,12,'pulling back lifts the henna off the skin')]},
 'expect':['joint of carriage_j under 35 mm']})
out=[drv(1.8,1.2,'syringe_j','85 mm'),drv(1.8,1.2,'plunger_j','85 mm')]
S.append({'title':'Blocked tip','duration':'7 s','camera':cam(28,176,120,'-24 deg','20 deg'),'joints':{'carriage_j':{**m,'start':'20 mm'}},
 'steps':[chg(0,.05,'henna',scale=[1,1,.5]),drv(.6,2.4,'screw_j','-720 deg','Block the tip'),drv(1,2,'lift_j','1.5 mm'),
  *[chg(1,2,f'limit_spring_{i}',scale=[1,1,.915]) for i in '12'],drv(4,1.2,'screw_j','0 deg'),drv(4,1.2,'lift_j','0 mm'),*[chg(4,1.2,f'limit_spring_{i}',scale=[1,1,1]) for i in '12']],
 'electronics':{'sensors':{'up':{'joint':'lift_j'}},'loop':{'trip':'up > 0.5 mm'},'outputs':[
  mark('Two springs',12,212,'hold the orange plate down with about 34 N'),mark('Stop switch',33,182,'lets go when the plate lifts about 0.2 mm, so the motor stops',y=-26),mark('Screw',33,160,'climbs because the pusher cannot move')]},
 'expect':['joint of lift_j under 0.2 mm']})
S.append({'title':'Refill','duration':'11 s','camera':cam(6,98,330,'-32 deg','16 deg'),
 'joints':{'carriage_j':{**m,'start':'2 mm'}},
 'steps':[chg(0,.05,'henna',scale=[1,1,.05]),drv(.4,.5,'clamp_knob_j','1 mm','Swap the syringe'),drv(.4,.5,'end_knob_j','1 mm'),drv(1,.6,'toe_j','90 deg'),*out,
  chg(3.2,.3,'barrel',opacity=0),chg(3.2,.3,'marks',opacity=0),chg(3.2,.3,'plunger',opacity=0),chg(3.2,.3,'rubber',opacity=0),chg(3.2,.3,'tip',opacity=0),chg(3.2,.3,'henna',opacity=0),chg(3.2,.3,'henna_tip',opacity=0),chg(3.2,.3,'henna_end',opacity=0),
  drv(3.7,1.8,'carriage_j','40 mm'),drv(3.7,1.8,'screw_j','6840 deg'),chg(4.6,.5,'henna',scale=[1,1,1]),
  *[chg(5.8,.4,n,opacity=1) for n in('barrel','marks','plunger','rubber','tip','henna','henna_tip','henna_end')],
  drv(6.6,1.3,'syringe_j','0 mm'),drv(6.6,1.3,'plunger_j','0 mm'),drv(8.1,.6,'toe_j','0 deg'),drv(8.8,.5,'clamp_knob_j','0 mm'),drv(8.8,.5,'end_knob_j','0 mm')],
 'electronics':{'sensors':{'toe':{'joint':'toe_j'},'car':{'joint':'carriage_j'}},'loop':{'loose':'toe > 45 deg','empty':'car < 20 mm'},'outputs':[
  mark('Two knobs',-20,120,'loosen them by hand',y=-10),mark('Syringe',-12,62,'slide the empty one out, then a full one in',y=-20),mark('Motor',33,58,'raises the pusher by itself',y=-26)]},
 'expect':['joint of syringe_j under 1 mm','joint of carriage_j over 39 mm']})
S.append({'title':'Wash','duration':'8 s','camera':cam(6,76,400,'-32 deg','14 deg'),
 'joints':{'carriage_j':{**m,'start':'2 mm'}},
 'steps':[chg(0,.05,'henna',scale=[1,1,.05]),chg(0,.05,'skin',opacity=0),drv(.4,.5,'clamp_knob_j','1 mm','Take it apart'),drv(.4,.5,'end_knob_j','1 mm'),drv(1,.6,'toe_j','90 deg'),*out,
  drv(3.3,1,'tip_j','14 mm'),drv(4.4,1.8,'carriage_j','44 mm'),drv(4.4,1.8,'screw_j','7560 deg'),
  chg(6,.5,'henna',opacity=0),chg(6,.5,'henna_tip',opacity=0),chg(6,.5,'henna_end',opacity=0)],
 'electronics':{'outputs':[mark('Plunger',-14,140,'pull it all the way out by hand and wash it',y=-85),mark('Syringe',-14,70,'rinse between refills, new one for each person',y=-95),
  mark('Tip',-8,4,'new one for each person',y=-90),mark('Holder',50,130,'never touches henna, just wipe it',y=-14)]},
 'expect':['joint of syringe_j over 80 mm','joint of tip_j over 13 mm']})
T={'title':'Try it','about':'Illustrated, not simulated: movements are exaggerated. The real pull-back is well under 1 mm.','show':'world','format':'4.163','physics':8,'result':'illustrated',
 'scaleProp':False,'design':{'fixed':True,'flexible':names},'joints':joints,'scenes':S}
json.dump(T,open(HERE+'/project/try_it.tab.txt','w'),indent=1,ensure_ascii=False)
