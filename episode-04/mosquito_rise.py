"""Shot 09: the mosquito rises slowly from behind the husband, using a per-frame matte."""
import subprocess, numpy as np, cv2, sys
from concurrent.futures import ThreadPoolExecutor
R='/home/user/hekayat-lazord-gifts/'; SRC=R+'ep4-reel/public/clips/clip-09c.mp4'; OUT=R+'ep4-reel/public/clips/clip-09d.mp4'
W,H,FPS=1080,1920,24; START=2.35; RISE=1.45
raw=subprocess.run(f'ffmpeg -v error -i {SRC} -f rawvideo -pix_fmt bgr24 -'.split(),capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
# Cut the mosquito from its flat blue background.
m=cv2.imread(R+'mosquito-reel/images/mosquito.png').astype(np.float32); h,w=m.shape[:2]
yy,xx=np.mgrid[0:h,0:w]/np.float32(h); A=np.stack([np.ones_like(xx),xx,yy,xx*yy,xx**2,yy**2],-1)
edge=np.zeros((h,w),bool); edge[:, :12]=edge[:, -12:]=edge[:12]=edge[-12:]=True
bg=np.stack([A@np.linalg.lstsq(A[edge],m[...,c][edge],rcond=None)[0] for c in range(3)],-1)
d=np.linalg.norm(m-bg,axis=2); a=np.clip((d-14)/26,0,1); a=cv2.GaussianBlur(a,(3,3),0)
solid=cv2.morphologyEx((a>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7))); a=np.maximum(a,solid*(d>7))
fg=np.clip((m-bg*(1-a[...,None]))/np.maximum(a[...,None],.15),0,255)
crop=slice(0,1330); fg,a=fg[crop],a[crop]
k=.60; fg=cv2.resize(fg*a[...,None],None,fx=k,fy=k,interpolation=cv2.INTER_AREA); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
mh,mw=a.shape
# Matte of the couple around the area she passes through.
X0,X1,Y0,Y1=300,1080,0,900
def matte(i):
    s=cv2.resize(fr[i][Y0:Y1,X0:X1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    g=np.full(s.shape[:2],cv2.GC_PR_BGD,np.uint8)
    P=lambda pts:np.array([[(x-X0)/2,(y-Y0)/2] for x,y in pts],np.int32)
    cv2.fillPoly(g,[P([(300,140),(480,160),(490,330),(480,560),(560,600),(560,900),(300,900)])],cv2.GC_PR_FGD)
    cv2.fillPoly(g,[P([(510,520),(560,430),(640,400),(760,410),(840,520),(880,700),(1000,840),(1040,900),(480,900)])],cv2.GC_PR_FGD)
    cv2.fillPoly(g,[P([(300,190),(440,190),(440,400),(400,520),(420,620),(500,680),(500,900),(300,900)])],cv2.GC_FGD)
    cv2.fillPoly(g,[P([(560,560),(620,460),(740,470),(800,600),(850,900),(520,900)])],cv2.GC_FGD)
    g[:60,(500-X0)//2:]=cv2.GC_BGD; g[:140,(860-X0)//2:]=cv2.GC_BGD
    cv2.setRNGSeed(1); cv2.grabCut(s,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
    b=((g==1)|(g==3)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(b); b=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(1-b)
    for j in range(1,n):
        if st[j,4]<1500: b[l==j]=1
    b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3)))
    return cv2.GaussianBlur(cv2.resize(b.astype(np.float32),(X1-X0,Y1-Y0),interpolation=cv2.INTER_CUBIC),(5,5),0)
idx=[i for i in range(len(fr)) if i/FPS>=START]
with ThreadPoolExecutor(4) as ex: mats=np.array(list(ex.map(matte,idx)))
for n,i in enumerate(idx):
    mt=np.median(mats[max(0,n-2):n+3],axis=0)
    p=min(1,(i/FPS-START)/RISE); e=p*p*(3-2*p)
    cx=640+7*np.sin(n*2.1); top=int(620-640*e+5*np.sin(n*1.3)); left=int(cx-mw*.62)
    lay=np.zeros((H,W,3),np.float32); al=np.zeros((H,W),np.float32)
    y0,y1=max(0,top),min(H,top+mh); x0,x1=max(0,left),min(W,left+mw)
    lay[y0:y1,x0:x1]=fg[y0-top:y1-top,x0-left:x1-left]; al[y0:y1,x0:x1]=a[y0-top:y1-top,x0-left:x1-left]
    hide=np.ones((H,W),np.float32); hide[Y0:Y1,X0:X1]=mt; vis=1-np.clip(hide,0,1); al*=vis
    glow=cv2.GaussianBlur(np.maximum(lay[...,2]-1.8*lay[...,1]-60,0)*vis,(0,0),16)
    f=fr[i].astype(np.float32)*(1-al[...,None])+lay*vis[...,None]*.92
    f[...,2]+=glow*1.1; fr[i]=np.clip(f,0,255).astype(np.uint8)
subprocess.run(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i {SRC} -map 0:v -map 1:a -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 12 -preset fast -g 12 -pix_fmt yuv420p -c:a copy {OUT}'.split(),input=fr.tobytes(),check=True)
