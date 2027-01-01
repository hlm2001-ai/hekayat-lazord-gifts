# Shots 15b/15c: in fast motion only every 4th generated frame has clean heads.
# The frames between are repaired with the clean heads before and after, morphed and placed on the real head position.
import cv2,numpy as np,sys
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
T=sys.argv[1]                     # holds f/ (15b frames) and g/ (15c frames); writes f2/ g2/
def sh(p,dx,dy):return [(x+dx,y+dy) for x,y in p]
M0=[(90,92),(145,63),(215,75),(246,125),(238,165),(212,190),(185,240),(155,265),(85,232),(78,170),(76,130)]
# clean frame: (crop centre, outline in 1.5x crop coordinates)
HER={0:((367,360),[(155,97),(200,112),(222,165),(212,215),(170,260),(128,240),(104,195),(112,125)]),
4:((367,394),[(155,97),(202,112),(224,165),(214,218),(172,262),(128,240),(106,195),(112,125)]),
8:((367,500),[(170,92),(205,110),(222,165),(212,215),(170,258),(128,235),(106,190),(120,120)]),
12:((374,684),[(170,60),(208,85),(222,135),(212,185),(170,228),(125,205),(102,160),(115,92)]),
16:((394,874),[(180,78),(218,98),(228,148),(216,200),(175,242),(132,218),(108,170),(122,108)]),
20:((407,994),[(190,112),(225,130),(232,185),(218,235),(180,278),(135,245),(106,195),(135,140)]),
24:((420,1041),[(180,108),(225,128),(230,182),(212,232),(172,268),(128,250),(98,205),(115,140)]),
28:((427,994),[(180,82),(216,100),(222,152),(210,205),(175,248),(125,245),(95,195),(105,115)]),
32:((416,914),[(205,78),(238,100),(244,150),(232,205),(195,250),(145,255),(112,200),(130,118)]),
36:((410,834),[(205,55),(246,75),(252,128),(240,185),(205,228),(150,235),(125,175),(145,90)])}
HIM={0:((767,300),M0),4:((770,327),sh(M0,-4,5)),8:((770,384),sh(M0,5,7)),12:((784,500),sh(M0,3,-17)),16:((794,624),sh(M0,5,-3)),
20:((800,774),[(98,85),(150,57),(220,65),(253,115),(250,155),(232,180),(205,262),(172,287),(92,250),(86,170),(82,135)]),
24:((817,917),[(100,70),(150,40),(225,58),(260,105),(258,145),(234,165),(218,235),(190,270),(95,262),(85,180),(84,130)]),
28:((834,967),[(90,70),(140,30),(205,38),(255,90),(252,145),(232,165),(222,215),(185,262),(90,260),(78,195),(78,130)]),
32:((816,910),[(88,60),(140,20),(205,30),(255,85),(250,135),(234,160),(220,210),(180,256),(90,240),(78,185),(76,120)]),
36:((810,850),[(78,45),(125,8),(195,10),(245,70),(245,105),(222,120),(205,180),(170,228),(100,215),(80,140),(70,100)])}
HIM2={4:((791,874),[(115,110),(170,55),(245,58),(305,110),(318,185),(290,245),(250,280),(200,300),(115,300),(92,250),(108,190),(110,145)]),
8:((818,829),[(78,125),(135,62),(210,65),(270,115),(292,180),(265,245),(225,280),(170,312),(90,310),(62,265),(75,200),(76,155)]),
12:((832,723),[(72,110),(130,52),(205,55),(265,105),(284,165),(258,230),(215,265),(165,295),(75,295),(48,250),(62,190),(68,145)]),
16:((841,605),[(78,115),(135,57),(210,60),(270,110),(294,175),(262,240),(220,275),(165,305),(65,305),(34,265),(58,195),(72,150)]),
20:((857,536),[(76,110),(135,57),(210,62),(268,112),(290,170),(258,235),(215,265),(165,295),(65,295),(54,255),(66,190),(72,145)]),
24:((860,483),[(82,130),(140,78),(215,80),(275,130),(298,190),(265,255),(225,285),(170,315),(75,315),(60,270),(72,210),(78,165)])}
def full(k):(c,p)=k;return np.array([(c[0]-110+x/1.5,c[1]-110+y/1.5) for x,y in p],np.float32)
def sim(a,b):return cv2.estimateAffinePartial2D(a,b,method=cv2.LMEDS)[0] if 0 else umeyama(a,b)
def umeyama(a,b):
    ma,mb=a.mean(0),b.mean(0);A,B=a-ma,b-mb;n=(A**2).sum()
    c=(A*B).sum()/n;s=(A[:,0]*B[:,1]-A[:,1]*B[:,0]).sum()/n
    R=np.array([[c,-s],[s,c]]);return np.hstack([R,(mb-R@ma)[:,None]])
def register(src,dst,poly,M0,grow):
    """refine poly->dst placement; clipped error so the damaged face is ignored"""
    c=poly.mean(0);v=cv2.GaussianBlur;S=v(src,(0,0),2).astype(np.float32);D=v(dst,(0,0),2).astype(np.float32)
    m=np.zeros(src.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(poly)],1);m=cv2.dilate(m,np.ones((grow,grow),np.uint8))
    ys,xs=np.nonzero(m);q=np.random.default_rng(0).permutation(len(xs))[:3500];P=np.stack([xs[q],ys[q]],1).astype(np.float32);V=S[ys[q],xs[q]]
    def mat(p):
        k=(1+p[2]/250);a=p[3]/120;R=k*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@M0[:,:2];t=M0[:,:2]@c+M0[:,2]+np.array(p[:2])
        return np.hstack([R,(t-R@c)[:,None]])
    def cost(p):
        Q=(P@mat(p)[:,:2].T+mat(p)[:,2]).astype(np.float32);U=cv2.remap(D,Q[:,0][None],Q[:,1][None],1,borderMode=cv2.BORDER_REPLICATE)[0]
        return np.minimum(np.abs(U-V).sum(1),90).mean()+.02*(p[2]**2+p[3]**2)
    g=min(((cost((x,y,0,0)),x,y) for x in range(-20,21,5) for y in range(-50,51,5)))
    r=minimize(cost,[g[1],g[2],0,0],method='Nelder-Mead',options=dict(initial_simplex=np.array([[g[1],g[2],0,0],[g[1]+4,g[2],0,0],[g[1],g[2]+4,0,0],[g[1],g[2],3,0],[g[1],g[2],0,3]]),maxiter=250))
    return mat(r.x),r.fun,r.x
def repair(im,frames,K,i,grow,feather):
    a=max(k for k in K if k<i);b=min(k for k in K if k>i);s=(i-a)/(b-a);A,B=full(K[a]),full(K[b]);C=A*(1-s)+B*s
    h,w=im.shape[:2];W=[];O=[];info=[]
    for k,pl in((a,A),(b,B)):
        M,f,x=register(frames[k],im,pl,umeyama(pl,C),grow);info.append((round(f),x.round(1).tolist()))
        W.append(cv2.warpAffine(frames[k],M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));O.append(pl@M[:,:2].T+M[:,2])
    cx,cy=np.int32((O[0]+O[1]).mean(0)/2);x0,y0=max(cx-150,0),max(cy-160,0);sl=(slice(y0,cy+160),slice(x0,cx+150))
    p,q=W[0][sl],W[1][sl];G=lambda z:cv2.cvtColor(z,cv2.COLOR_BGR2GRAY)
    F=lambda u,v:cv2.GaussianBlur(cv2.DISOpticalFlow_create(2).calc(G(u),G(v),None),(0,0),2.5)
    ab,ba=F(p,q),F(q,p);Y,X=np.mgrid[0:p.shape[0],0:p.shape[1]].astype(np.float32)
    R=lambda z,f,t:cv2.remap(z,X+f[...,0]*t,Y+f[...,1]*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    P,Q=R(p,ba,s),R(q,ab,1-s)
    t=np.clip((s-.5)/.3+.5,0,1);mix=P*(1-t)+Q*t                 # short cross-fade keeps the eyes crisp
    m=np.zeros((h,w),np.float32);poly=O[0]*(1-s)+O[1]*s;hull=np.int32(poly)
    cv2.fillPoly(m,[hull],1.);m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),feather)[sl][...,None]
    o=im.copy();o[sl]=np.clip(im[sl]*(1-m)+mix*m,0,255);return o,info
def job(a):
    d,i,tr=a;cv2.setNumThreads(1);R=lambda j:cv2.imread(f'{T}/{d}/{j:02d}.png');im=R(i);out=[]
    for name in tr:
        K,g,f={'HER':(HER,45,3.5),'HIM':(HIM,15,2.5),'HIM2':(HIM2,13,2.5)}[name]
        if i in K or not min(K)<i<max(K):continue
        im,inf=repair(im,{k:R(k) for k in K if abs(k-i)<5},K,i,g,f);out.append((name,inf))
    cv2.imwrite(f'{T}/{d}2/{i:02d}.png',im);return d,i,out
if __name__=='__main__':
    import os
    for d in'fg':os.makedirs(f'{T}/{d}2',exist_ok=True)
    J=[('f',i,('HER','HIM')) for i in range(37)]+[('g',i,('HIM2',) if 5<i<23 else ()) for i in range(52)]
    with ProcessPoolExecutor(4) as e:
        for r in e.map(job,J):
            if r[2]:print(r)
