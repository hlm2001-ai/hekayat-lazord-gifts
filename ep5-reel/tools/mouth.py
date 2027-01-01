# locate the open mouth (dark red inside plus teeth) near hand-read positions
import cv2,numpy as np
P='/home/user/hekayat-lazord-gifts/ep5-reel/public/clips/clip-v%s.mp4'
def load(n):
    c=cv2.VideoCapture(P%n);F=[]
    while 1:
        ok,f=c.read()
        if not ok:return F
        F.append(f)
z=560/230;y=220/230
G={'22c2':([(0,88,103),(5,88,103),(11,80,93),(16,75,88),(20,75,98),(22,78,112),(24,83,112),(26,87,99),(29,72,86),(33,67,72),(36,75,69),(40,75,69),(41,80,74),(42,88,91),(43,100,113),(44,105,129),(47,120,134),(50,130,125),(55,150,123),(60,140,123),(66,137,126),(72,135,125)],250,520,z,73,95),
'R1bt':([(0,135,147),(2,135,143),(3,120,153),(5,105,173),(6,100,188),(7,98,188),(8,102,177),(9,105,163),(10,115,147),(11,122,132),(13,135,123),(14,140,128),(15,148,138),(16,155,150),(17,150,165),(18,155,178),(19,155,165),(20,155,153),(21,150,145),(22,145,135),(23,140,135),(25,128,136)],700,400,y,26,30)}
def find(f,gx,gy,R):
    x0,y0=int(gx-R),int(gy-R);q=f[y0:y0+2*R,x0:x0+2*R];H=cv2.cvtColor(q,cv2.COLOR_BGR2HSV);hu,s,v=[H[...,i].astype(int) for i in(0,1,2)]
    Y,X=np.mgrid[:2*R,:2*R]-R;near=(X*X+Y*Y)<R*R
    core=((((hu>168)|(hu<4))&(s>80)&(v>35))&near).astype(np.uint8);core=cv2.morphologyEx(core,cv2.MORPH_OPEN,np.ones((3,3)))
    n,l,st,_=cv2.connectedComponentsWithStats(core);k=1+int(np.argmax(st[1:,4]));core=(l==k).astype(np.uint8)
    teeth=((s<85)&(v>165)&near).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(teeth);d=cv2.dilate(core,np.ones((7,7)));m=core.copy()
    for i in range(1,n):
        if st[i,4]>R*R*.004 and st[i,4]<R*R*.6 and (d&(l==i)).sum()>R*.15:m|=(l==i).astype(np.uint8)
    e=max(3,R//8)|1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(e,e)));return m,x0,y0
def track(n):
    K,bx,by,sc,N,R=G[n];F=load(n);k=[a[0] for a in K];o=[]
    for i in range(N):
        gx=bx+np.interp(i,k,[a[1] for a in K])*sc;gy=by+np.interp(i,k,[a[2] for a in K])*sc
        m,x0,y0=find(F[i],gx,gy,R);p=cv2.findNonZero(m).reshape(-1,2).astype(float);c=p.mean(0);C=np.cov((p-c).T);w,V=np.linalg.eigh(C)
        o.append((c[0]+x0,c[1]+y0,m,x0,y0,len(p)))
    return F,o
if __name__=='__main__':
    for n in G:
        F,o=track(n);r=[];R=G[n][5]
        for i,(cx,cy,m,x0,y0,a) in enumerate(o):
            q=F[i][y0:y0+2*R,x0:x0+2*R].copy();q=cv2.resize(q,(220,220));k=cv2.findContours(cv2.resize(m,(220,220),interpolation=0),0,2)[0];cv2.drawContours(q,k,-1,(0,255,0),1);cv2.putText(q,f'{i} {a}',(3,14),0,.5,(255,0,0),1);r.append(q)
        while len(r)%11:r.append(r[0]*0)
        cv2.imwrite(f'{n}_m.jpg',np.vstack([np.hstack(r[k:k+11]) for k in range(0,len(r),11)]))
