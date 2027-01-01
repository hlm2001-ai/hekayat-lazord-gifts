# Hang the farakha on a clip: follows the collar, swings like a real pendulum, casts a soft shadow.
import cv2,numpy as np,subprocess,sys
def load(p):
    c=cv2.VideoCapture(p);F=[]
    while 1:
        ok,f=c.read()
        if not ok:return F
        F.append(f)
A=cv2.imread('farakha.png',-1).astype(np.float32);A[...,:3]*=A[...,3:]/255  # premultiplied
def track(F,box):
    g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F];m=np.zeros_like(g[0]);x0,y0,x1,y1=box;m[y0:y1,x0:x1]=255
    cl=cv2.createCLAHE(4,(16,16));g=[cl.apply(x) for x in g]
    p0=cv2.goodFeaturesToTrack(g[0],150,.01,8,mask=m);M=[np.array([[1,0,0],[0,1,0]],float)];p=p0.copy()
    for i in range(1,len(F)):
        q,st,_=cv2.calcOpticalFlowPyrLK(g[i-1],g[i],p,None,winSize=(31,31),maxLevel=4)
        # re-anchor on the first frame so that the position never drifts
        q,st,_=cv2.calcOpticalFlowPyrLK(g[0],g[i],p0,q.copy(),winSize=(31,31),maxLevel=1,flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        k=st.ravel()==1;T,_=cv2.estimateAffinePartial2D(p0[k],q[k],ransacReprojThreshold=2);M.append(T);p=cv2.transform(p0,T).astype(np.float32)
    return np.array(M)
def smooth(a,s):
    k=int(4*s);q=np.pad(a,((k,k),)+((0,0),)*(a.ndim-1),'edge');w=np.exp(-np.arange(-k,k+1)**2/(2*s*s));w/=w.sum()
    return np.stack([np.tensordot(w,q[i:i+2*k+1],(0,0)) for i in range(len(a))])
def run(src,dst,box,anchor,length,rest=0.,wind=0.,tint=(1,1,1),show=()):
    F=load(src);M=track(F,box)
    an=np.array([m[:,:2]@np.array(anchor)+m[:,2] for m in M]);sc=np.array([np.hypot(m[0,0],m[1,0]) for m in M]);ro=np.array([np.arctan2(m[1,0],m[0,0]) for m in M])
    an=smooth(an,1.);sc=smooth(sc,3.);ro=smooth(ro,2.)
    # two-link damped pendulum driven by the collar's own acceleration
    acc=np.gradient(np.gradient(an,axis=0),axis=0)*576;th=ph=rest;dt=1/24/8;w1=w2=0.;S=[]
    Lp=length*1.0;G=Lp*55  # natural swing about 0.85 s
    for i in range(len(F)):
        t=i/24;wd=wind*(.5+.5*np.sin(t*9)+.3*np.sin(t*15+1))+.012*np.sin(t*2.3)
        for _ in range(8):
            f=-(G*np.sin(th-rest*.6)+acc[i,0]*np.cos(th)*1.6)/Lp+wd*55
            w1+=(f-7*w1)*dt;th+=w1*dt
            w2+=(-120*(ph-th)-9*w2)*dt;ph+=w2*dt
        S.append((th,ph))
    out=[]
    for i,f in enumerate(F):
        H=length*sc[i];k=H/930;th,ph=S[i];x,y=an[i];R=int(H*1.25)+12
        x0,y0=max(int(x-R),0),max(int(y-20),0);x1,y1=min(int(x+R),f.shape[1]),min(int(y+R),f.shape[0])
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));X=X-x;Y=Y-y
        vs=np.linspace(-.05,1.1,232);an_v=th+(ph-th)*np.clip(vs,0,1)*1.3
        dx=np.concatenate([[0],np.cumsum(np.sin(an_v[1:])*np.diff(vs))])*H;dy=np.concatenate([[0],np.cumsum(np.cos(an_v[1:])*np.diff(vs))])*H
        z=np.interp(0,vs,np.arange(232));dx-=np.interp(z,np.arange(232),dx);dy-=np.interp(z,np.arange(232),dy)
        v=Y/H
        for _ in range(6):
            a=np.interp(v,vs,an_v);v=np.clip(v+((X-np.interp(v,vs,dx))*np.sin(a)+(Y-np.interp(v,vs,dy))*np.cos(a))/H,-.05,1.1)
        a=np.interp(v,vs,an_v);u=(X-np.interp(v,vs,dx))*np.cos(a)-(Y-np.interp(v,vs,dy))*np.sin(a)
        # 1 screen pixel covers 1/k drawing pixels: filter first, then sample
        B=cv2.GaussianBlur(A,(0,0),.42/k);s=cv2.remap(B,(u/k+210).astype(np.float32),(v*930+14).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
        al=s[...,3:]/255;r=f[y0:y1,x0:x1].astype(np.float32)
        o=H/205;sh=cv2.GaussianBlur(cv2.warpAffine(al[...,0],np.float32([[1,0,6*o],[0,1,5*o]]),(al.shape[1],al.shape[0])),(0,0),2.0*o)[...,None]
        lum=(r/255);r=r*(1-sh*np.array([.10,.17,.17],np.float32))
        q=s[...,:3]*np.array(tint,np.float32)[::-1]+r*(1-al);g=f.copy();g[y0:y1,x0:x1]=np.clip(q,0,255).astype(np.uint8);out.append(g)
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {f.shape[1]}x{f.shape[0]} -r 24 -i - -c:v libx264 -crf 9 -preset veryfast -pix_fmt yuv420p {dst}'.split(),stdin=subprocess.PIPE)
    for g in out:p.stdin.write(g.tobytes())
    p.stdin.close();p.wait();print(dst,len(out),'drift',np.ptp(an,0).round(1),'swing',np.degrees(np.ptp(np.array(S),0)).round(1))
    return out
if __name__=='__main__':
    o=run('../19ad.mp4','t19.mp4',(200,600,620,980),(286.7,681.8),200,tint=(1,1,1))
    cv2.imwrite('../z.jpg',np.hstack([cv2.resize(o[i][480:1080,80:680],(800,800)) for i in(0,36)]))
    cv2.imwrite('../z2.jpg',np.vstack([np.hstack([o[i][600:960,180:480] for i in range(a,a+48,8)]) for a in(0,48)]))
