import cv2,numpy as np
S=cv2.imread('src14.png').astype(np.float32)
# extend chocolate under the bite so the base stays round
fill=np.zeros(S.shape[:2],np.uint8);cv2.fillPoly(fill,[np.array([(478,190),(505,190),(530,178),(552,168),(548,196),(520,214),(478,222)])],255)
fl=cv2.GaussianBlur(fill.astype(np.float32)/255,(0,0),2)[...,None];S=S*(1-fl)+np.array([18,24,62],np.float32)*fl
P=np.array([(340,51),(355,41),(375,32),(400,24),(430,18),(455,16),(500,19),(535,29),(555,41),(568,57),(575,72),(579,84),(572,100),(565,118),(562,140),(558,165),(550,196),(520,214),(478,223),(462,229),(440,229),(420,230),(400,233),(382,229),(374,221),(382,214),(360,215),(335,211),(315,203),(308,193),(318,183),(318,181),(302,176),(298,167),(306,158),(312,154),(303,146),(305,138),(318,134),(321,105),(328,75)])
m=np.zeros(S.shape[:2],np.uint8);cv2.fillPoly(m,[P*16],255,cv2.LINE_AA,4)
X0,Y0,X1,Y1=292,10,586,238
S=S[Y0:Y1,X0:X1];M=m[Y0:Y1,X0:X1].astype(np.float32)/255
def paste(f,cx,by,w,h,flip=False,gain=(1,1,1),keep=None):
    s=(S*M[...,None]);a=M
    if flip:s=s[:,::-1];a=a[:,::-1]
    H,W=f.shape[:2];sw,sh=w/S.shape[1],h/S.shape[0]
    sg=.38/sw;s=cv2.GaussianBlur(np.ascontiguousarray(s),(0,0),sg);a=cv2.GaussianBlur(np.ascontiguousarray(a),(0,0),sg)
    k=4;A=np.array([[sw*k,0,(cx-w/2)*k],[0,sh*k,(by-h)*k]],np.float32)
    x0,y0=max(0,int(cx-w)),int(by-h-12);x1,y1=int(cx+w),int(by+14)
    A[0,2]-=x0*k;A[1,2]-=y0*k;sz=((x1-x0)*k,(y1-y0)*k)
    s=cv2.warpAffine(np.ascontiguousarray(s),A,sz,flags=cv2.INTER_AREA);a=cv2.warpAffine(np.ascontiguousarray(a),A,sz,flags=cv2.INTER_AREA)
    d=(x1-x0,y1-y0);s=cv2.resize(s,d,interpolation=cv2.INTER_AREA);a=cv2.resize(a,d,interpolation=cv2.INTER_AREA)
    s=s*np.array(gain,np.float32)
    r=f[y0:y1,x0:x1].astype(np.float32);kp=(1-keep[y0:y1,x0:x1]) if keep is not None else np.ones(a.shape,np.float32)
    sh_=np.zeros(a.shape,np.float32);cv2.ellipse(sh_,(int(cx-x0),int(by-y0-3)),(int(w*.47),int(h*.10)),0,0,360,1,-1);sh_=cv2.GaussianBlur(sh_,(0,0),1.5)*.3*kp
    r=r*(1-sh_[...,None]);a=(a*kp)[...,None];r=s*kp[...,None]+r*(1-a)
    f[y0:y1,x0:x1]=np.clip(r,0,255).astype(np.uint8)
# lamp stays in front
L=np.zeros((1280,720),np.uint8)
cv2.fillPoly(L,[np.array([(271,745),(318,745),(321,830),(268,830)])*16],255,cv2.LINE_AA,4)
dome=[(225,741)]+[(292+67*np.cos(t),741-60*np.sin(t)) for t in np.linspace(np.pi,0,40)]+[(345,745),(318,748),(270,748),(240,745)]
cv2.fillPoly(L,[(np.array(dome)*16).astype(int)],255,cv2.LINE_AA,4)
L=cv2.GaussianBlur(L.astype(np.float32)/255,(0,0),.7)
F=[cv2.imread(f'f17/{i:03d}.png') for i in range(1,74)]
T=F[0][740:792,472:534];x=0;tr=[]
for i,f in enumerate(F):
    # accept only leftward moves; ambiguous blurred frames get interpolated
    a=max(-140,x-60);r=cv2.matchTemplate(f[734:806,472+a:534+x+2],T,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(r)
    if v>.62:x=a+l[0];tr.append((i,x,l[1]-6,v))
print([(i,a,b,round(v,2)) for i,a,b,v in tr if i<40])
I=[t[0] for t in tr];dx=np.interp(range(73),I,[t[1] for t in tr]);dy=np.interp(range(73),I,[t[2] for t in tr])
for i,f in enumerate(F):
    q=-dx[i]/134;g=(1.0,1.02+.1*q,1.05+.35*q)
    paste(f,462+dx[i],791+dy[i]*.75,90,62,True,g,L);cv2.imwrite(f'o17/{i+1:03d}.png',f)
G=[cv2.imread(f'f18/{i:03d}.png') for i in range(1,122)]
Tb=G[120][540:582,30:76];tt=[];px=None
for i in range(120,-1,-1):
    f=G[i];best=(-1,)
    for sc in np.arange(.68,1.03,.01):
        t=cv2.resize(Tb,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        ox,oy=(28,530) if px is None else (int(px[0])-12,int(px[1])-10);ox=max(ox,0)
        r=cv2.matchTemplate(f[oy:oy+t.shape[0]+20,ox:ox+t.shape[1]+24],t,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,ox+l[0],oy+l[1],sc)
    px=best[1:];tt.append((i,)+best)
tt=np.array(tt[::-1]);print(np.round(tt[::15],2))
from numpy import convolve
def sm(v,n=7):return convolve(np.pad(v,n//2,'edge'),np.ones(n)/n,'valid')
sc=sm(tt[:,4]);cx=sm(tt[:,2]+tt[:,4]*22);by=sm(tt[:,3]+tt[:,4]*38)
for i,f in enumerate(G):
    paste(f,cx[i]-2*sc[i],by[i]+1,62*sc[i],50*sc[i],False,(.75,.8,.85));cv2.imwrite(f'o18/{i+1:03d}.png',f)
im=lambda d,i:cv2.imread(f'{d}/{i:03d}.png')
cv2.imwrite('r17.png',np.vstack([np.hstack([cv2.resize(im('o17',i)[700:830,200:560],(720,260),interpolation=cv2.INTER_CUBIC) for i in q]) for q in((1,14),(16,17),(18,19),(20,21),(22,23),(26,73))]))
cv2.imwrite('r18.png',np.vstack([np.hstack([cv2.resize(im('o18',i)[480:620,0:220],(660,420),interpolation=cv2.INTER_CUBIC) for i in q]) for q in((1,30),(60,75),(90,121))]))
