"""How far apart two neighbouring lines drift, by how often the camera looks. Simulated, not measured.
Reuses the hand model of the heavier-head retest (drift with a 5-30 s period, 0.3 mm still, 1.0 mm restless, 0.6 hold-down).
Base spreads 0.256 and 0.160 mm are fitted to that study. Run: python3 look_interval.py (needs numpy)."""
import numpy as np
r=np.random.default_rng(3);N=400000
T=r.uniform(5,30,N)
# same hand model as prec3: sinusoid drift, period 5-30 s, per-axis rms = .6*rms/sqrt3; two neighbouring lines, each with its own look
def k(stroke,gap):
    age=gap+r.uniform(0,stroke,N)
    return np.mean(2*(1-np.cos(2*np.pi*age/T)))   # variance of drift since the look, unit rms
print('check long window k=%.2f (fit from report 2.0)'%k(60,0))
for st,gap in ((60,0),(10,1),(5,1),(3,1),(2,.5),(1,.5)):
    kk=k(st,gap);o=[]
    for B in (.256,.160):
        for rms in (.3,1.):
            o.append('%.2f'%np.sqrt(B*B+2*(.6*rms)**2/3*kk))
    print(st,gap,'fresh error each look: normal %s restless %s | shared error: normal %s restless %s'%tuple(o))
# live tracking: each correction arrives L seconds late. The retest's own live results (0.160 still, 0.192 restless) used pictures about 0.45 s old
late=lambda L: np.mean(2*(1-np.cos(2*np.pi*L/T)))
for L in (.3,.45,.6,.8,1.,1.4):
    print('live, %.2f s late: still %.3f restless %.3f'%((L,)+tuple(np.sqrt(b*b+2*(.6*rms)**2/3*(late(L)-late(.45))) for b,rms in ((.160,.3),(.192,1.)))))
