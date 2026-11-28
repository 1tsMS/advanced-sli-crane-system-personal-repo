import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1])
a=np.loadtxt('mov/track2.csv',delimiter=',')
ok,f0=c.read();g0=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY)
tx0,ty0=int(a[0,1]),int(a[0,2])
T=g0[ty0-120:ty0+120,tx0-140:tx0+140]  # tip housing patch
c.set(1,0);res=[]
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    r=cv2.matchTemplate(g[0:600],T,cv2.TM_CCOEFF_NORMED)
    _,mv,_,ml=cv2.minMaxLoc(r);x,y=ml
    # subpixel parabola
    dx=dy=0
    if 0<x<r.shape[1]-1: l,m_,rr=r[y,x-1],r[y,x],r[y,x+1];dx=0.5*(l-rr)/(l-2*m_+rr)
    if 0<y<r.shape[0]-1: l,m_,rr=r[y-1,x],r[y,x],r[y+1,x];dy=0.5*(l-rr)/(l-2*m_+rr)
    res.append((x+dx,y+dy,mv))
np.save('mov/tip.npy',np.array(res))
r=np.array(res);print(r[:,2].min(),r[:,0].min(),r[:,0].max())
