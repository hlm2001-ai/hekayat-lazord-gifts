import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
def gr(im):
    im=cv2.GaussianBlur(im.astype(np.float32),(0,0),1.0);gx=cv2.Sobel(im,5,1,0);gy=cv2.Sobel(im,5,0,1);m=np.sqrt(gx*gx+gy*gy);return np.minimum(m,120)
I=[gr(cv2.imread(f'k13/{i:03d}.png',0)) for i in range(1,74)];n=gr(cv2.imread('n13.png',0))
C=np.array([610.,525.]);P=np.load('p13.npy')
mk=np.zeros((1280,720),np.uint8)
for pl in ([(577,484),(582,520),(586,560),(588,568),(600,572),(612,573),(625,572),(633,569)],[(577,484),(590,480),(612,478),(634,480),(647,485),(634,492),(612,495),(590,492),(577,484)],[(586,559),(612,562),(634,559)]):
    cv2.polylines(mk,[np.array(pl,np.int32)],False,255,7)
cv2.rectangle(mk,(596,502),(630,545),255,-1)
mn=mk.copy();mn[505:523,617:660]=0
def mp(p,X): return X@np.array([[p[0],p[1]],[p[2],p[3]]]).T+p[4:]
def cost(p,X,R,g):
    q=mp(p,X).astype(np.float32);v=cv2.remap(g,q[None,:,0],q[None,:,1],1)[0]
    r=R-R.mean();v=v-v.mean();return float((r*v).sum()/np.sqrt((r*r).sum()*(v*v).sum()+1e-6))
def opt(ref,g,m,p0):
    ys,xs=np.nonzero(m);X=np.stack([xs,ys],1)-C;R=ref[ys,xs];best=None
    def des(p,S,st,lo):
        c=cost(p,X,R,g)
        while st>lo:
            im=False
            for d in S:
                for e in(-1,1):
                    q=p+e*st*d;z=cost(q,X,R,g)
                    if z>c+1e-6:p,c,im=q,z,True
            if not im:st/=2
        return p,c
    k=1/35.
    S=[np.array(v,float) for v in([0,0,0,0,1,0],[0,0,0,0,0,1],[k,0,0,k,0,0],[0,-k,k,0,0,0])]
    AF=S+[np.array(v,float) for v in([k,0,0,0,0,0],[0,0,0,k,0,0],[0,k,0,0,0,0])]
    for dx in(-3,0,3):
        for s in(0,.02):
            q=p0+np.array([s,0,0,s,dx,0]);r=des(q,S,2.,.2)
            if best is None or r[1]>best[1]:best=r
    return des(best[0],AF,.5,.06)
a,ca=opt(n,I[0],mn,np.array([1,0,0,1,610,525.]));print('still',a.round(3),round(ca,3))
def f(i):
    s=np.interp(i,[0,8,20,45,72],[1,1.003,1.02,1.035,1.047]);return opt(I[0],I[i],mk,np.array([s,0,0,s,P[i,2],P[i,3]]))
with E(4) as e:r=list(e.map(f,range(73)))
Q=np.array([x for x,_ in r]);c=np.array([y for _,y in r]);np.set_printoptions(suppress=True,linewidth=150)
print('min',c.min().round(3));print(np.c_[np.arange(1,74),Q.round(3),c.round(2)][::6]);np.savez('q13.npz',a=a,Q=Q)
