import subprocess,json,re,sys
from concurrent.futures import ThreadPoolExecutor as T
cad='/root/.cache/cad.23758d'; mx=dict(head=90,d1=66,d2=66,d3=70)
def go(a):
    d,p=a
    r=subprocess.run([cad,'model.build',f'/home/claude/cad/{d}/project',json.dumps({'pose':p})],capture_output=True,text=True).stdout
    o=[l for l in r.split('\n') if l.startswith('OVERLAPS') and 'thickMm |' not in l and l.strip()!='OVERLAPS []' and 'press_servo' not in l and not('paste_tube' in l and('fitting' in l or 'spigot' in l))]
    return d,p,[re.sub(r'OVERLAPS (bodies: )?','',x)[:90] for x in o]
J=[]
import math
for d in sys.argv[1:]:
    for W in (38,45):
        for sg in (1,-1):
            for rel in (70,90):
                ro=rel-50; x=W*math.cos(math.radians(ro)); z=13.5+W*math.sin(math.radians(ro))
                for b in (30,90,150):
                    J.append((d,dict(beam_slide=f'{b} mm',head_slide=f'{sg*(x+47.5):.1f} mm',lift_slide=f'{z-22.1+1:.1f} mm',lean=f'{-sg*50} deg',roll=f'{-sg*ro} deg')))
with T(4) as e:
    for d,p,o in e.map(go,J):
        if o: print(d,list(p.values()),o)
print('poses',len(J))
