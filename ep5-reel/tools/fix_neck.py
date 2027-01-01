# 15b: a few in-between frames have an orange neck; bring it back to the skin tone of the clean frame.
import cv2,numpy as np,sys
T=sys.argv[1]
for i,k,(x,y),(kx,ky) in((14,16,(784,574),(794,624)),(17,16,(794,667),(794,624)),(21,20,(807,807),(800,774)),(22,20,(810,850),(800,774)),(18,20,(794,700),(800,774)),(13,12,(784,534),(784,500))):
    p=f'{T}/f2/{i:02d}.png';im=cv2.imread(p);K=cv2.imread(f'{T}/f2/{k:02d}.png')
    n=K[ky+45:ky+72,kx-45:kx-15].reshape(-1,3).astype(float);ref=np.median(n[(n[:,2]-n[:,0]>50)],0)
    s=(slice(y+15,y+105),slice(x-75,x+55));a=im[s].astype(np.float32);d=a[...,2]-a[...,0]
    w=np.clip((d-118)/22,0,1)*(a[...,2]>95);yy=np.arange(90)[:,None];w*=np.clip((yy-4)/10,0,1)
    w=cv2.GaussianBlur(cv2.dilate(w.astype(np.float32),np.ones((5,5))),(0,0),1.6)[...,None]
    g=a@np.array([.114,.587,.299],np.float32);gr=ref@np.array([.114,.587,.299]);o=ref*np.clip(.55+.45*g/gr,.6,1.12)[...,None]
    im[s]=np.clip(a*(1-w)+o*w,0,255);cv2.imwrite(p,im);print(i,ref.round(),int(w.sum()))
