import cv2,numpy as np,sys
D='%s.MOV'  # run from the folder holding the videos
def frame(name,t):
    c=cv2.VideoCapture(D%name);c.set(1,int(t*c.get(5)));return cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2GRAY)
# templates from the shaped clip, centred, still
ref=frame('IMG_8434',116.8)
TIP=ref[60:330,880:1230]          # load cell + tip housing
HOOK=ref[720:900,1120:1300]       # hook block
def sub(r,x,y):
    dx=dy=0.0
    if 0<x<r.shape[1]-1:
        l,m,rr=r[y,x-1],r[y,x],r[y,x+1];den=l-2*m+rr; dx=0.5*(l-rr)/den if den else 0
    if 0<y<r.shape[0]-1:
        l,m,rr=r[y-1,x],r[y,x],r[y+1,x];den=l-2*m+rr; dy=0.5*(l-rr)/den if den else 0
    return x+dx,y+dy
for name in sys.argv[1:]:
    c=cv2.VideoCapture(D%name);fps=c.get(5);out=[]
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        r=cv2.matchTemplate(g[0:500,500:1600],TIP,cv2.TM_CCOEFF_NORMED);_,ts,_,tl=cv2.minMaxLoc(r)
        tx,ty=sub(r,*tl);tx+=500
        r2=cv2.matchTemplate(g[550:1080,700:1700],HOOK,cv2.TM_CCOEFF_NORMED);_,hs,_,hl=cv2.minMaxLoc(r2)
        hx,hy=sub(r2,*hl);hx+=700;hy+=550
        out.append((len(out)/fps,tx,ty,ts,hx,hy,hs))
    np.savetxt(f'ab/{name}.csv',np.array(out),delimiter=',',fmt='%.3f',header='t,tx,ty,tscore,hx,hy,hscore')
    print(name,len(out))
