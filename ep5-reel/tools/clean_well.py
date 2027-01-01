# 15c: a passer-by with a broken hand drifts in by the well; keep that corner as it is before he enters.
import cv2,numpy as np,sys
T=sys.argv[1];K=7;P=cv2.imread(f'{T}/g2/{K:02d}.png').astype(np.float32);H,W=P.shape[:2]
def purple(a):
    a=cv2.GaussianBlur(a,(0,0),1);b,g,r=a[...,0],a[...,1],a[...,2]
    m=((r-g>12)&(b-g>2)&(r<150)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))
    n,l,s,_=cv2.connectedComponentsWithStats(m);o=np.zeros_like(m)
    for i in range(1,n):
        if s[i,4]>20000:o[l==i]=1
    return cv2.dilate(cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((9,9))),np.ones((7,7)))
Z=np.zeros((H,W),np.uint8);cv2.fillPoly(Z,[np.int32([(0,500),(176,500),(176,858),(0,858)])],1)
pp=purple(P);g=lambda a:np.float32(cv2.cvtColor(a.astype(np.uint8),6))[50:380,0:330]
for i in range(8,61):
    p=f'{T}/g2/{i:02d}.png';a=cv2.imread(p).astype(np.float32);(dx,dy),_=cv2.phaseCorrelate(g(P),g(a))
    (px,_),r=cv2.phaseCorrelate(np.float32(cv2.cvtColor(P.astype(np.uint8),6))[400:650,150:215],np.float32(cv2.cvtColor(a.astype(np.uint8),6))[400:650,150:215]);dx=px if r>.5 and abs(px)<3 else dx
    Q=cv2.warpAffine(P,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=(Z&(1-pp)&(1-purple(a))).astype(np.float32);m[:,0:6]=m[:,6:7]
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5)),borderValue=1),(0,0),2)[...,None]
    cv2.imwrite(p,np.clip(a*(1-m)+Q*m,0,255).astype(np.uint8))
