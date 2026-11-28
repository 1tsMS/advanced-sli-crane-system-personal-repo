import cv2,numpy as np,sys
from scipy.signal import butter,filtfilt
c=cv2.VideoCapture(sys.argv[1]);W=[]
while True:
    ok,f=c.read()
    if not ok: break
    h=cv2.cvtColor(f[930:1000],cv2.COLOR_BGR2HSV)
    m=(h[...,1]<45)&(h[...,2]>150)
    cols=np.nonzero(m.mean(0)>0.5)[0]
    W.append((cols.min(),cols.max()) if len(cols) else (np.nan,np.nan))
W=np.array(W,float);np.save('mov/label.npy',W)
t=np.arange(len(W))/30;wd=W[:,1]-W[:,0]
a=np.load('mov/s.npy') if False else None
d=np.loadtxt('mov/track2.csv',delimiter=',');tp=np.load('mov/tip.npy')
s=(d[:,3]-tp[:,0])*30/134
lp=lambda x:filtfilt(*butter(2,0.3,'low',fs=30),x)
m=(t>34)&(t<61)
x1=lp(wd)[m];x2=lp(s)[m]
print('label width px range',np.nanmin(wd),np.nanmax(wd))
print('corr(label width, slow sway)',np.corrcoef(x1-x1.mean(),x2-x2.mean())[0,1])
lc=lp((W[:,0]+W[:,1])/2-tp[:,0])[m]
print('corr(label centre-tip, slow sway)',np.corrcoef(lc-lc.mean(),x2-x2.mean())[0,1], 'label centre p2p px',lc.max()-lc.min())
