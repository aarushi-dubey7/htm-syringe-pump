"""How firm is the answer? Share of flawed lines for three ideas of 'flawed', and the spread between batches of 250 fillings."""
import sys,json,numpy as np
D={}
for l in open(sys.argv[1]): s,k,i,r=json.loads(l); D.setdefault(k,{})[i]=(np.array(r['o']),r)
for k,d in D.items():
    f=lambda ids,a,b:100*np.mean(np.concatenate([(abs(d[i][0][:,0])>a)|(abs(d[i][0][:,1])>a)|(d[i][0][:,2]>a)|(abs(d[i][0][:,4])>b) for i in ids]))
    al=sorted(d); print('%-8s flawed %%: strict %.1f, normal %.1f, loose %.1f'%(k,f(al,.5,1.),f(al,1.,1.5),f(al,1.5,2.5)),'| batches',[round(f(al[j::4],1.,1.5),1) for j in range(4)],
      '| why: start %.1f end %.1f tail %.1f blob %.1f gap %.1f'%tuple(100*np.mean(np.concatenate([g(d[i][0]) for i in al])) for g in (lambda o:abs(o[:,0])>1,lambda o:abs(o[:,1])>1,lambda o:o[:,2]>1,lambda o:o[:,4]>1.5,lambda o:o[:,4]<-1.5)),
      '| fillings with over 30%% bad lines: %.1f%%'%(100*np.mean([f([i],1.,1.5)>30 for i in al])),'| force 50/95/max %.0f %.0f %.0f N'%tuple(np.percentile([d[i][1]['N'] for i in al],[50,95,100])))
