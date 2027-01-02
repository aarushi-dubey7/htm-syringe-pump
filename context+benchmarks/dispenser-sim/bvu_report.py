"""Summary of bowden_vs_upright.py: middle values with 95% confidence ranges (bootstrap over fillings, pairs kept together)."""
import sys,json,numpy as np
D={}
for f in sys.argv[1:]:
    for l in open(f): s,k,i,r=json.loads(l); D.setdefault(s,{}).setdefault(k,{})[i]=r
rg=np.random.default_rng(0)
def ci(fn,*x):
    n=len(x[0]); b=[fn(*[y[j] for y in x]) for j in (rg.integers(0,n,n) for _ in range(1000))]; return '%.2f (%.2f..%.2f)'%(fn(*x),*np.percentile(b,[2.5,97.5]))
M=dict(line_error=lambda r:r['s'],start=lambda r:np.median(np.abs([x[0] for x in r['o']])),end=lambda r:np.median(np.abs([x[1] for x in r['o']])),tail=lambda r:np.median([x[2] for x in r['o']]),
 start_blob=lambda r:np.median(np.abs([x[4] for x in r['o']])),worst_tail=lambda r:max(x[2] for x in r['o']),bad_ends_pct=lambda r:100*np.mean([abs(x[0])>1 or abs(x[1])>1 or x[2]>1 or abs(x[4])>1.5 for x in r['o']]),width=lambda r:r['w'],force=lambda r:r['N'])
for s,d in D.items():
    ids=sorted(set.intersection(*[set(v) for v in d.values()])); print('\n==',s,len(ids),'fillings,',sum(len(d[k][i]['o']) for k in d for i in ids),'lines'); ks=sorted(d,key=lambda k:k!='upright')
    for m,g in M.items():
        v=[np.array([g(d[k][i]) for i in ids]) for k in ks]; c=np.mean if m=='bad_ends_pct' else np.median
        print('%-13s'%m,'\n              '.join('%-8s %s, 95%%: %.2f'%(k,ci(c,x),np.percentile(x,95)) for k,x in zip(ks,v)),end='')
        if 'upright' in d: u=v[ks.index('upright')]; [print(' | upright beats',k,'in',ci(lambda a,b:100*np.mean(a<b),u,w),'%',end='') for k,w in zip(ks,v) if k!='upright' and m in('line_error','bad_ends_pct')]
        print()
