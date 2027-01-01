"""How far does one fill go? Line and filled-area paste per hand side, plus waste in each fluid path."""
import numpy as np
r=np.random.default_rng(3); n=100000
hand=r.normal(150,20,n)*100            # one side of hand+fingers, mm2
cover=r.uniform(.20,.50,n)             # share of skin covered by paste (bridal: dense)
h=r.uniform(.3,.6,n)                   # paste height mm
shape=np.pi/4
per=hand*cover*h*shape/1000            # mL
purge=.3
print('mL per side p5/50/95',np.percentile(per,[5,50,95]).round(2))
a=.6*.4*np.pi/4
for v in (3,5,10,20): print(v,'mL: line m',round(v*.9/a,1),'hours at 6 mm/s',round(v*.9*1000/a/6/3600,2),'sides p5/p50',np.percentile((v*.95-purge)/per,[5,50]).round(1))
print('draw time per side h p50/p95',np.percentile(per*1000/a/6/3600,[50,95]).round(2))
for L,d in((80,2),(150,2),(300,2),(600,2),(600,3)): print('tube waste mL',L,d,round(np.pi*d*d/4*L/1000,2))
print('bubble: 0.1 mL of air at the tip = gap mm of line',round(100/a))
for ty in(50,120,280): print('largest bubble held by yield stress (mm)',ty,round(6*ty/(1100*9.81)*1000,0),'under 15 g swing',round(6*ty/(1100*9.81*15)*1000,1))
