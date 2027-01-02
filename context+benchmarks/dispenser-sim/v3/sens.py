"""Which unknown matters most: rank correlation between each input and the line error, design 2 and 1. Also valve sizing."""
from sim3 import *; from scipy.stats import spearmanr; import sys
r=json.load(open('res3_0123.json'))
for n in('1 Syringe + pull-back tap','2 Syringe + turning tap','3 Cone in water jar + pull-back tap'):
    raw=[x for k in r if k.startswith(n) for x in r[k][1]['_raw']]; ks=list(raw[0][0]); print(n,len(raw))
    for lab,j in(('overall error',1),('start dot',4)):
        y=[x[j] for x in raw]; c={k:spearmanr([x[0][k] for x in raw],y)[0] for k in ks}; print('  ',lab,' '.join(f'{k}={v:+.2f}' for k,v in sorted(c.items(),key=lambda t:-abs(t[1]))[:6]))
