import sys,os,json
d=sys.argv[1]; sys.path.insert(0,os.path.abspath(d)); 
import prec3
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    jobs=[('small',False,32,prec3.SEED),('medium',False,32,prec3.SEED),('medium',True,32,prec3.SEED)]
    with ProcessPoolExecutor(3) as ex: out=dict(zip(['small back','medium back','medium front'],ex.map(prec3.study,jobs)))
    json.dump(out,open(d+'/mini.json','w'),default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x))
    rows=[(n+'/'+k,v) for n,b in out.items() for k,v in prec3.flat({n:b}) if 0] 
    def walk(p,n):
        for k,v in n.items():
            if isinstance(v,dict): walk(p+'/'+str(k),v)
            elif 'after' in p and 'fine' not in k and isinstance(v,(int,float)) and any(s in k for s in('p95','sigma')): print(d,p,k,round(v,3))
    for n,b in out.items(): walk(n,b)
