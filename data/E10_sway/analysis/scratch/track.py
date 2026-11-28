import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);fps=c.get(5)
out=[]
while True:
    ok,f=c.read()
    if not ok: break
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    # cyan tip housing
    m=cv2.inRange(h,(80,80,80),(105,255,255))
    ys,xs=np.nonzero(m[:250])
    tx=np.median(xs) if len(xs)>500 else np.nan
    ty=np.median(ys) if len(xs)>500 else np.nan
    # dark hook block: dark pixels in band below tip, above box, near tip x
    band=f[270:380]
    g=cv2.cvtColor(band,cv2.COLOR_BGR2GRAY)
    d=(g<90).astype(np.uint8)
    if not np.isnan(tx):
        x0=int(max(0,tx-200));x1=int(min(f.shape[1],tx+200))
        d[:, :x0]=0;d[:,x1:]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(d)
    if n>1:
        k=1+np.argmax(st[1:,4]);hx=cen[k][0];area=st[k,4]
    else: hx=np.nan;area=0
    out.append((len(out)/fps,tx,ty,hx,area))
a=np.array(out);np.savetxt('track.csv',a,delimiter=',',header='t,tip_x,tip_y,hook_x,area',fmt='%.3f')
print(len(a),np.nanmin(a[:,4]),np.nanmedian(a[:,4]))
