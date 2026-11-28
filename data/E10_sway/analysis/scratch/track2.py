import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);fps=c.get(5)
hx,hy=985,650;out=[]
while True:
    ok,f=c.read()
    if not ok: break
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    cy=cv2.inRange(hsv[:500],(80,80,80),(105,255,255))
    n,l,st,cen=cv2.connectedComponentsWithStats(cy)
    k=1+np.argmax(st[1:,4]); tx,ty=cen[k]
    y0,x0=int(hy-130),int(hx-160)
    br=cv2.inRange(hsv[y0:y0+260,x0:x0+320],(5,50,40),(25,200,170))
    mids=[];ws=[];rows=[]
    for y in range(br.shape[0]):
        xs=np.nonzero(br[y])[0]
        if len(xs)>90 and xs.max()-xs.min()>100 and len(xs)>0.85*(xs.max()-xs.min()):
            mids.append((xs.min()+xs.max())/2);ws.append(xs.max()-xs.min());rows.append(y)
    if len(mids)>20:
        hx=x0+np.median(mids);hy=y0+np.median(rows);w=np.median(ws)
    else: w=np.nan
    out.append((len(out)/fps,tx,ty,hx,hy,w,len(mids)))
a=np.array(out);np.savetxt('mov/track2.csv',a,delimiter=',',header='t,tx,ty,hx,hy,w,nrows',fmt='%.3f')
print(len(a),np.nanmedian(a[:,5]),np.nanstd(a[:,5]),np.sum(np.isnan(a[:,5])),a[:,6].min())
