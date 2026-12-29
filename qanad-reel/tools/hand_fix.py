import cv2,numpy as np
F=[cv2.imread(f'k6/{i:03d}.png') for i in range(1,122)];W=np.load('W.npy')[:68].copy()
# smooth jitter: near-static holds share one transform (animation is on twos)
P=[]
for A in W: P.append([np.degrees(np.arctan2(A[1,0],A[0,0])),*(A@[290,595,1])])
P=np.array(P);Q=P.copy();i=0
while i<68:
    j=i+1
    while j<68 and np.abs(P[j,1:]-P[i:j,1:].mean(0)).max()<1.3: j+=1
    Q[i:j]=np.median(P[i:j],0);i=j
def skin(f):
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);return cv2.inRange(h,(2,85,95),(18,240,255))
N=np.float32(cv2.imread('f06e.png'))
g=cv2.cvtColor(N.astype(np.uint8),cv2.COLOR_BGR2GRAY)
s=skin(N.astype(np.uint8));s[:, :185]=0;s[:,357:]=0;s[:540]=0;s[648:]=0
s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((7,7)))
n,l,st,_=cv2.connectedComponentsWithStats(s);s=np.uint8(l==1+np.argmax(st[1:,4]))*255
c,_=cv2.findContours(s,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);s[:]=0;cv2.drawContours(s,c,-1,255,-1)
s=cv2.dilate(s,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))   # keep the ink outline
al=cv2.GaussianBlur(np.float32(s)/255,(0,0),.7)
R=(slice(470,740),slice(140,420))
def oldmask(f):
    m=skin(f);z=np.zeros_like(m);z[500:690,150:385]=m[500:690,150:385]
    z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((5,5)))
    n,l,st,ce=cv2.connectedComponentsWithStats(z);k=1+np.argmax(st[1:,4]);return np.uint8(l==k)*255
O=[oldmask(f) for f in F[:68]]
ell=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def bright(f): return np.uint8(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)>105)*255
for i in range(68):
    f=np.float32(F[i]);th,cx,cy=Q[i];t=np.radians(th);a,b=np.cos(t),np.sin(t)
    A=np.float32([[a,-b,cx-(a*290-b*595)],[b,a,cy-(b*290+a*595)]])
    na=cv2.warpAffine(al,A,(720,1280),flags=cv2.INTER_CUBIC);na=np.clip(na,0,1)
    pre=cv2.warpAffine(N*al[...,None],A,(720,1280),flags=cv2.INTER_CUBIC)
    # clean plate from nearest frames where these pixels are free of hand and sleeve
    od=cv2.dilate(O[i],ell(9));plate=f.copy();need=od>0
    zone=need[R];pl=plate[R];have=~zone
    for d in range(1,68):
        for j in (i-d,i+d):
            if 0<=j<68 and not have.all():
                bad=cv2.dilate(cv2.bitwise_or(O[j],bright(F[j])),ell(9))[R]>0
                u=(~have)&(~bad);pl[u]=F[j][R][u];have|=u
    if not have.all():
        h=np.uint8(~have)*255;pl[:]=cv2.inpaint(np.uint8(pl),h,3,cv2.INPAINT_TELEA)
    if i>=43:  # she shifts in her seat here, so borrow only from this frame's own surroundings
        rest=np.uint8(need&(na<.02))*255
        src=np.uint8(f);src[(na>=.02)]=0
        hole=np.uint8(need|(cv2.dilate(np.uint8(na>.02),ell(5))>0))*255
        plate=np.float32(cv2.inpaint(np.uint8(f),hole,3,cv2.INPAINT_TELEA))
    # stay with the original drawing at the wrist, where the hand meets the cuff
    yy,xx=np.mgrid[0:1280,0:720];Ai=cv2.invertAffineTransform(A);lx=Ai[0,0]*xx+Ai[0,1]*yy+Ai[0,2]
    w=np.float32(od)/255*np.clip((326-lx)/6,0,1);w=cv2.GaussianBlur(w,(0,0),1)[...,None]
    r=f*(1-w)+plate*w
    fade=np.clip((346-lx)/7,0,1)
    r=r*(1-(na*fade)[...,None])+pre*fade[...,None]
    cv2.imwrite(f'k6o/{i+1:03d}.png',np.uint8(np.clip(r,0,255)))
import shutil
for i in (69,70): shutil.copy('k6o/068.png',f'k6o/{i:03d}.png')
for i in range(71,122): shutil.copy(f'k6/{i:03d}.png',f'k6o/{i:03d}.png')
I=lambda i:cv2.imread(f'k6o/{i:03d}.png')
cv2.imwrite('hcs.png',np.vstack([np.hstack([cv2.resize(I(i)[480:720,150:420],(540,480),interpolation=cv2.INTER_CUBIC) for i in r]) for r in((1,9,11,14),(18,28,34,40),(44,46,50,55),(60,64,68,70))]))
