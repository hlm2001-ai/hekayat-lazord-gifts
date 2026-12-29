import cv2,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as P
F=[cv2.imread(f'k13/{i:03d}.png') for i in range(1,74)];N=cv2.imread('n13.png')
g=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
h3=lambda M:np.vstack([M,[0,0,1]])
C=np.array([610,525,1.]);z=np.load('q13.npz');V=z['Q'].copy();am=lambda p:np.hstack([p[:4].reshape(2,2),(p[4:]-p[:4].reshape(2,2)@C[:2])[:,None]]);A=am(z['a'])
x=np.arange(73)
for c in range(6):
    v=V[:,c];w=np.pad(v,3,'edge')
    s=2. if c<4 else .7; kk=np.exp(-np.arange(-3,4)**2/(2*s*s));V[:,c]=np.convolve(w,kk/kk.sum(),'valid')
def TM(v,s=None):
    a=v[0]*np.cos(v[1]);b=v[0]*np.sin(v[1]);L=np.array([[a,-b],[b,a]]);t=v[2:]-L@C[:2];return np.hstack([L,t[:,None]])
poly=np.array([(578,488),(580,507),(576,511),(575,516),(577,521),(576,526),(577,532),(579,535),(577,540),(579,545),(580,547),(579,551),(582,555),(586,556),(587,560),(588,567),(592,570),(605,572),(620,572),(634,569),(645,575),(655,579),(660,580),(670,586),(680,592),(690,599),(691,585),(690,570),(687,555),(684,548),(681,546),(677,545),(672,536),(666,524),(662,515),(658,513),(650,510),(645,505),(646,490),(647,487),(642,482),(625,479.5),(612,479),(595,480),(582,483)])
m=np.zeros((5120,2880),np.uint8);cv2.fillPoly(m,[np.int32(poly*4)],255)
m=cv2.GaussianBlur(cv2.resize(m,(720,1280),interpolation=3).astype(np.float32)/255,(0,0),.7)
os.makedirs('o13f',exist_ok=True)
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32)
# lengthen the wrist so that it reaches into the original sleeve
u=xx.copy()
D=24.;t=np.clip((xx-652)/(688+D-652),0,1);src=652+t*(688-652);src=np.where(xx>652,np.where(xx>688+D,xx-D,src),xx)
N=cv2.remap(N,src.astype(np.float32),(yy+5*t).astype(np.float32),cv2.INTER_LANCZOS4)
m=cv2.remap(m,src.astype(np.float32),(yy+5*t).astype(np.float32),cv2.INTER_LINEAR)
BT=np.load('trk13.npz')['body'];bp=np.array([610,520,1.])
def bodyM():
    j=np.arange(73);q=np.einsum('nij,j->ni',BT,bp);sc=np.hypot(BT[:,0,0],BT[:,1,0]);ro=np.arctan2(BT[:,1,0],BT[:,0,0])
    ok=np.isfinite(sc)&(np.abs(sc-1)<.04)&(np.abs(ro)<.02);o=[]
    for v in (sc,ro,q[:,0],q[:,1]):
        c=np.polyfit(j[ok],v[ok],3);r=np.abs(v-np.polyval(c,j));k=ok&(r<=np.nanmedian(r[ok])*3);o.append(np.polyval(np.polyfit(j[k],v[k],3),j))
    return np.array(o).T
BV=bodyM();print('body end',BV[-1].round(3))
def SM(v,c):
    a=v[0]*np.cos(v[1]);b=v[0]*np.sin(v[1]);L=np.array([[a,-b],[b,a]]);return np.hstack([L,(v[2:]-L@c[:2])[:,None]])
clean=np.ones((1280,720),np.float32);cv2.fillPoly(clean,[np.array([(560,465),(655,465),(662,495),(690,515),(700,532),(720,538),(720,660),(560,660)],np.int32)],0)
cup=np.zeros((1280,720),np.uint8);cv2.fillPoly(cup,[np.array([(575,484),(600,476),(630,476),(650,484),(645,520),(637,574),(612,577),(585,573)],np.int32)],1)
cup=cv2.dilate(cup,np.ones((5,5)))
def comp(i):
    f=F[i];M=am(V[i]);W=(h3(M)@h3(A))[:2];W0=W
    inv=cv2.invertAffineTransform(M);X=inv[0,0]*xx+inv[0,1]*yy+inv[0,2];Y=inv[1,0]*xx+inv[1,1]*yy+inv[1,2]
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);H,Sa,Va=cv2.split(h)
    skin=((H<16)&(Sa>95)&(Va>105)).astype(np.uint8);skin|=((H<14)&(Sa>68)&(Va>90)&(X>682)&(Y>584)&(Y<612)).astype(np.uint8)
    zone=((X>628)&(X<722)&(Y>484)&(Y<625)).astype(np.uint8)
    old=cv2.dilate(cv2.morphologyEx(skin*zone,cv2.MORPH_CLOSE,np.ones((5,5))),np.ones((7,7)))
    raw=cv2.morphologyEx(skin*zone,cv2.MORPH_CLOSE,np.ones((5,5)))
    side=(X>694)&(Y>530)&(Y<601)
    slv=side&(raw==0);old[slv]=0;keep=slv
    a=cv2.warpAffine(m,W,(720,1280),flags=cv2.INTER_LINEAR)
    sm=cv2.GaussianBlur(slv.astype(np.float32),(0,0),.7);a=a*(1-sm)
    x0,x1=560,720;y0,y1=380,660
    # keep cup pixels out of the inpaint source: fill cup+hand together
    hole=((old>0)|((a>.05)&~keep)).astype(np.uint8)*255
    pl=f.copy();pl[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],hole[y0:y1,x0:x1],5,cv2.INPAINT_TELEA)
    B1=SM(BV[i],bp);wf=cv2.warpAffine(F[0],B1,(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);wc=cv2.GaussianBlur(cv2.warpAffine(clean,B1,(720,1280),borderValue=1),(0,0),2)[...,None]
    wc=wc*np.clip((684-X)/10,0,1)[...,None]
    pl=pl*(1-wc)+wf*wc
    oa=cv2.GaussianBlur((old>0).astype(np.float32),(0,0),.8)[...,None]
    b=pl*oa+f*(1-oa)
    w=cv2.warpAffine(N,W,(720,1280),flags=cv2.INTER_LANCZOS4).astype(np.float32);a=a[...,None]
    o=np.clip(w*a+b*(1-a),0,255).astype(np.uint8);cv2.imwrite(f'o13f/{i+1:03d}.png',o);return o
with P(4) as e: O=list(e.map(comp,range(73)))
r=lambda x:cv2.resize(x[410:630,510:720],None,fx=2.3,fy=2.3,interpolation=3)
J=[O[i-1] for i in (1,10,14,18,24,31,37,43,50,56,64,73)]
cv2.imwrite('v13.png',np.vstack([np.hstack([r(f) for f in J[i:i+4]]) for i in(0,4,8)]))

r=lambda x:cv2.resize(x[430:610,570:720],None,fx=4,fy=4.,interpolation=3)
J=[O[i-1] for i in (1,16,30,43,50,73)]
cv2.imwrite('w13.png',np.vstack([np.hstack([r(f) for f in J[i:i+3]]) for i in(0,3)]))
D=[float(np.abs(O[i].astype(int)-O[i-1])[430:640,540:].mean()) for i in range(1,73)];D0=[float(np.abs(F[i].astype(int)-F[i-1])[430:640,540:].mean()) for i in range(1,73)]
print('max diff new/old',max(D),max(D0),'worst ratio',max(a/b for a,b in zip(D,D0)))
