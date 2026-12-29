import cv2,numpy as np,os
F=[cv2.imread(f'k15/{i:03d}.png') for i in range(1,74)];N=cv2.imread('n15.png')
T=np.load('trk15.npz')['plate'].copy()
for j in range(2): T[:,j]=T[:,j]
# align still to frame 1 (plate + cuff)
g=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
S=cv2.SIFT_create(6000);k,d=S.detectAndCompute(N,None);k1,d1=S.detectAndCompute(F[0],None)
q=[a for a,b in cv2.BFMatcher().knnMatch(d,d1,k=2) if a.distance<.7*b.distance and k[a.queryIdx].pt[1]>420]
A,_=cv2.estimateAffinePartial2D(np.float32([k[a.queryIdx].pt for a in q]),np.float32([k1[a.trainIdx].pt for a in q]),ransacReprojThreshold=1.5)
print('still->f1',A.round(3).tolist(),len(q))
# region in still coords: sleeve+hand+table around
m=np.zeros((1280,720),np.float32)
cv2.fillPoly(m,[np.array([(-400,330),(105,330),(150,425),(205,505),(262,540),(274,625),(262,646),(200,658),(100,684),(50,716),(-400,716)],np.int32)],1.)
m=cv2.GaussianBlur(m,(0,0),5)
# colour match on table/sleeve ring
h3=lambda M:np.vstack([M,[0,0,1]])
os.makedirs('o15f',exist_ok=True)
Nb=cv2.copyMakeBorder(N,0,0,200,0,cv2.BORDER_REPLICATE);mb=cv2.copyMakeBorder(m,0,0,200,0,cv2.BORDER_REPLICATE)
sh=np.array([[1,0,-200],[0,1,0],[0,0,1.]])
for i,f in enumerate(F):
    M=(h3(T[i])@h3(A)@sh)[:2]
    w=cv2.warpAffine(Nb,M,(720,1280),flags=cv2.INTER_LANCZOS4).astype(np.float32);a=cv2.warpAffine(mb,M,(720,1280))[...,None]
    s=np.hypot(T[i][0,0],T[i][1,0])
    if s>1.1: w=np.clip(w+.5*(s-1)*2*(w-cv2.GaussianBlur(w,(0,0),1.5)),0,255)
    cv2.imwrite(f'o15f/{i+1:03d}.png',np.clip(w*a+f*(1-a),0,255).astype(np.uint8))
G=[cv2.imread(f'o15f/{i:03d}.png') for i in(1,12,22,24,26,27,28,30,34,45,60,73)]
cv2.imwrite('v15.png',np.vstack([np.hstack([cv2.resize(x[380:760,0:380],(480,480),interpolation=3) for x in G[r:r+4]]) for r in(0,4,8)]))
