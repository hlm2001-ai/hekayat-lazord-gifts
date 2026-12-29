import cv2,numpy as np
N=cv2.imread('n13c.png');O=cv2.imread('n13.png')
h=cv2.cvtColor(N,cv2.COLOR_BGR2HSV)
skin=((h[...,1]>112)&(h[...,2]>130)).astype(np.uint8)
g=cv2.cvtColor(N,cv2.COLOR_BGR2GRAY)
sk=((h[...,0]<13)&(h[...,1]>118)&(h[...,2]>150)).astype(np.uint8)
sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((3,3)));sk=cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((3,3)));cn,_=cv2.findContours(sk,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(sk,cn,-1,1,-1);near=cv2.dilate(sk,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
F=N.astype(np.float32);T=F.copy()
xs=np.arange(720)
top=cv2.GaussianBlur(F[494:499].mean(0)[None],(0,0),2)[0]       # clean row above the logo
col=cv2.GaussianBlur(F[:,588:592].mean(1)[:,None],(0,0),2)[:,0]  # clean column left of it
for y in range(498,549): T[y]=top*col[y]/top[590]
z=np.zeros(g.shape,np.float32);z[499:548,593:632]=1
z=cv2.GaussianBlur(z,(0,0),1.2);z[near>0]=0;z=cv2.GaussianBlur(z,(0,0),.5);z[sk>0]=0
# keep the soft shade under each finger
sh=1-.13*cv2.GaussianBlur(np.roll(near,2,0).astype(np.float32),(0,0),1.5)
base=np.clip(T*sh[...,None]*z[...,None]+F*(1-z[...,None]),0,255).astype(np.uint8)
ring=(near>0)&(sk==0);b2=np.zeros(ring.shape,bool);b2[499:547,593:628]=True;ring&=b2
B=base.astype(np.float32);S1=h[...,1]
txt=np.zeros(ring.shape,bool);txt[532:543,606:630]=True
bad=ring&((g<118)|((S1<75))|txt)
B[bad]=np.array([78,108,152.])*.6+T[bad]*.4
inn=(sk>0)&b2&(g<112)&(S1<150);B[inn]=np.array([85,130,205.])
soft=cv2.GaussianBlur(B,(0,0),.7);w=cv2.GaussianBlur((bad|inn).astype(np.float32),(0,0),.8)[...,None];w=np.clip(w*1.3,0,1);B=soft*w+B*(1-w)
base=np.clip(B,0,255).astype(np.uint8)
# logo as a darkness ratio, from the clean cup
y0,y1,x0,x1=500,547,594,632
c=O[y0:y1,x0:x1].astype(np.float32);bg=cv2.morphologyEx(c,cv2.MORPH_CLOSE,np.ones((15,15)));bg=cv2.GaussianBlur(bg,(0,0),3)
r=np.clip(c/bg,0,1);r=np.where(r>.93,1,r);r[:25,24:]=1
s=.79;S=4;big=cv2.resize(base[460:620,560:720],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)
lr=cv2.resize(r,None,fx=s*S,fy=s*S,interpolation=cv2.INTER_CUBIC);lr=np.clip(lr,0,1)
cx,cy=597.4,525;H,W=lr.shape[:2];X=int((cx-560)*S-W/2);Y=int((cy-460)*S-H/2)
big[Y:Y+H,X:X+W]*=lr
sm=cv2.resize(big,(160,160),interpolation=cv2.INTER_AREA)
R=base.copy();reg=np.zeros(g.shape,np.float32);reg[Y//S+460-1:(Y+H)//S+462,X//S+560-1:(X+W)//S+562]=1
reg[near>0]=0;reg=reg[460:620,560:720][...,None]
R[460:620,560:720]=np.clip(sm*reg+base[460:620,560:720]*(1-reg),0,255)
cv2.imwrite('n13d.png',R);cv2.imwrite('l13.png',np.hstack([cv2.resize(a[470:585,565:715],None,fx=6,fy=6,interpolation=2) for a in(base,R)]))
