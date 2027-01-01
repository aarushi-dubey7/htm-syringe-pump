"""Makes the three folders for the rerun with the shape as drawn (about 10 mm of soft tube below the valve; lean bearings
4.5, 12 or 16 mm apart). Written afterwards from the recorded commands. Run it in simulation/bridal:
  python prec3/make_drawn_shape.py
  for s in 4.5 12 16; do python prec3/drive3.py prec3_$s; done
"""
import shutil
from pathlib import Path
B=Path(__file__).resolve().parent.parent
for s in ('4.5','12','16'):
    d=B/f'prec3_{s}'; d.mkdir(exist_ok=True)
    for f in (B/'prec3').glob('*.py'): shutil.copy(f,d)
    t=(d/'prec3.py').read_text()
    for a,b in [('VALVES = (15,30,50)','VALVES = (10,15,30)'),('PIVOT_SPAN = 12.',f'PIVOT_SPAN = {s}'),("('after',3,50)","('after',3,10)"),
                ("('50_old_tune',50,False)","('30_old_tune',30,False)"),('RUNS = 64','RUNS = 32')]:
        assert t.count(a)==1,a; t=t.replace(a,b)
    (d/'prec3.py').write_text(t)
