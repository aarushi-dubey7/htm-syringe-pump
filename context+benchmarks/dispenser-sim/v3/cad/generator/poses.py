import subprocess,json,re,sys
from concurrent.futures import ThreadPoolExecutor as T
cad='/root/.cache/cad.23758d'; mx=dict(d1=62,d2=62,d3=70)
def go(a):
    d,p=a
    r=subprocess.run([cad,'model.build',f'/home/claude/cad/{d}/project',json.dumps({'pose':p})],capture_output=True,text=True).stdout
    o=[l for l in r.split('\n') if l.startswith('OVERLAPS') and 'thickMm |' not in l and not('paste_tube' in l and('fitting' in l or 'spigot' in l)) and '[]' not in l and not('pod_water_fitting' in l) and not('pod_bottle' in l and 'pod_cone' in l)]
    return d,p,[re.sub(r'OVERLAPS (bodies: )?','',x)[:90] for x in o]
J=[]
for d in mx:
    for b in(-14,190):
        for h in(-125,125):
            for l in(-50,50): J.append((d,dict(beam_slide=f'{b} mm',head_slide=f'{h} mm',lift_slide=f'{mx[d]} mm',lean=f'{l} deg')))
    for l in(-50,50):
        for ro in(-50,50):
            for z in (5,15,25): J.append((d,dict(beam_slide='80 mm',head_slide=f'{(-45 if l>0 else 45)} mm',lift_slide=f'{z} mm',lean=f'{l} deg',roll=f'{ro} deg')))
with T(4) as e:
    for d,p,o in e.map(go,J):
        if o: print(d,list(p.values()),o)
print('poses',len(J))
