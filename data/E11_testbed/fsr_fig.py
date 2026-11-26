import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'font.family':'serif'})
fig,ax=plt.subplots(figsize=(4.2,3.0))
for f,lab,col,mk in [('lift_20261120_165019_fsrholds.csv','Pass 1 (50 to 0 mm)','#1f5fa8','o'),('lift_20261120_164212_fsrholds.csv','Pass 2 (0 to 50 mm)','#c2552b','^')]:
    R=pd.read_csv(f)
    d=(R.fsr1+R.fsr2)-(R.fsr3+R.fsr4)
    d=d-d[R.load<0.02].median()
    k,b=np.polyfit(R.M,d,1); r=np.corrcoef(R.M,d)[0,1]
    res=d-(k*R.M+b)
    print(f,len(R),'slope %.0f counts/kg.m r %.3f  rms res %.0f  ext %.0f-%.0f boom %.1f-%.1f loaded holds %d'%(k,r,res.std(),R.ext.min(),R.ext.max(),R.boom.min(),R.boom.max(),(R.load>0.1).sum()))
    ax.scatter(R.M,d,s=8,marker=mk,color=col,alpha=.6,label=f'{lab}, r = {r:.2f}',linewidths=0)
    x=np.linspace(0,R.M.max(),10); ax.plot(x,k*x+b,color=col,lw=1)
ax.set_xlabel('Load moment about the slew axis (kg m)'); ax.set_ylabel('Front minus rear FSR (counts)')
ax.legend(frameon=False,fontsize=8); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('fsr_moment.pdf'); fig.savefig('fsr_moment.png',dpi=150)
