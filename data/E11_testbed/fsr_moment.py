import sys, pandas as pd, numpy as np
for f in sys.argv[1:]:
    df=pd.read_csv(f)
    # static holds: boom & ext unchanged over 1 s windows, motors stopped
    df['mv']=(df[['m1','m2','m3','m4']].abs().sum(axis=1)>0)
    w=50
    segs=[]
    i=0
    n=len(df)
    while i+w<n:
        s=df.iloc[i:i+w]
        if (not s.mv.any()) and s.boom.max()-s.boom.min()<0.6 and s.ext.max()-s.ext.min()<0.5 and (s.state!='FAULT').all():
            segs.append(s); i+=w
        else: i+=10
    R=[]
    for s in segs:
        b=np.radians(s.boom.mean()); e=s.ext.mean(); L=s.load.mean()
        r=(288+e)*np.cos(b)-35.8
        R.append(dict(boom=s.boom.mean(),ext=e,load=L,M=L*r/1000,swing=s.swing.mean(),**{c:s[c].mean() for c in ['fsr1','fsr2','fsr3','fsr4']}))
    R=pd.DataFrame(R)
    R=R[(R.load>-0.05)]
    print(f, 'holds',len(R), 'load %.2f-%.2f'%(R.load.min(),R.load.max()), 'M %.3f-%.3f kg.m'%(R.M.min(),R.M.max()), 'swing %.1f-%.1f'%(R.swing.min(),R.swing.max()))
    for c in ['fsr1','fsr2','fsr3','fsr4']:
        r_=np.corrcoef(R.M,R[c])[0,1]; k=np.polyfit(R.M,R[c],1)[0]
        print(f'  {c}: r={r_:+.2f} slope={k:+.0f} counts per kg.m  range {R[c].min():.0f}-{R[c].max():.0f}')
    R['front']=R.fsr1+R.fsr2; R['rear']=R.fsr3+R.fsr4
    for a,b_ in [('fsr1','fsr4'),('fsr2','fsr3'),('fsr1','fsr3'),('fsr2','fsr4'),('fsr1','fsr2'),('fsr3','fsr4')]:
        d=R[a]-R[b_]; print(f'  {a}-{b_}: r={np.corrcoef(R.M,d)[0,1]:+.2f}')
    import os; R.round(3).to_csv(os.path.basename(f).replace('.csv','_fsrholds.csv'),index=False)
