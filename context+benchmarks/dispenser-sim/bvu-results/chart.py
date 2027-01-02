import json,numpy as np,collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=collections.defaultdict(lambda:collections.defaultdict(list))
for f in('final_main.jsonl','final_sc.jsonl','final_back.jsonl'):
    for l in open(f):
        s,k,i,r=json.loads(l); D[s][k].append(100*np.mean([abs(x[0])>1 or abs(x[1])>1 or x[2]>1 or abs(x[4])>1.5 for x in r['o']]))
D['back02']['tap']=D['normal']['tap']; D['back02']['ideal']=D['normal']['ideal']   # the Bowden pump never pulls back
rows=[('normal','Normal, with a test strip (1,000 fillings)'),('setting','Henna stiffens when it sits still'),('bubble','Big air bubble in the syringe (0.4 mL)'),('thick','Very thick henna'),('no_strip','No test strip'),('sticky','Plunger sticks (up to 0.5 mm)'),('back02','Plunger returns about 0.02 mm off'),('lumpy','Very lumpy henna')]
K=[('upright','Upright pump','#1f6fb2'),('tap','Bowden, turning tap','#c9711a'),('ideal','Bowden, perfect valve (not designed yet)','#e3b98a')]
fig,ax=plt.subplots(figsize=(11,7.6)); h=.26
for j,(k,n,c) in enumerate(K):
    for i,(s,_) in enumerate(rows):
        v=np.mean(D[s][k]); ax.barh(i+(j-1)*h,v,h*.92,color=c,label=n if i==0 else None); ax.text(v+.8,i+(j-1)*h,'%.0f%%'%v,va='center',fontsize=10,color='#333')
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[1] for r in rows],fontsize=11); ax.invert_yaxis(); ax.set_xlim(0,105); ax.set_xticks([])
for s in('top','right','bottom'): ax.spines[s].set_visible(False)
ax.tick_params(length=0); fig.suptitle('Lines with a flaw: shorter bars are better',x=.02,ha='left',fontsize=17,fontweight='bold')
ax.legend(loc='upper center',bbox_to_anchor=(.35,1.08),ncol=3,frameon=False,fontsize=10.5)
fig.text(.02,.012,'Flaw = a start, an end or a tail more than 1 mm off, or 1.5 mm of line too much or too little henna at the start.\nSimulated with assumed henna, 300 mm tube. Bad cases: 100 fillings each. Nothing has been built or measured.',fontsize=9.5,color='#555')
fig.subplots_adjust(left=.34,right=.97,top=.88,bottom=.09); fig.savefig('chart.png',dpi=170); fig.savefig('/mnt/project-files/dispenser/bowden-vs-upright.png',dpi=170)
