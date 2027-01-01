# move the jaw with the recorded voice: lower teeth, lip and chin slide up over the open mouth
import cv2,numpy as np,subprocess,sys
from mouth import track,load,G
A='/home/user/hekayat-lazord-gifts/ep5-reel/public/audio/'
# hand-read in the crops: upper teeth top (x,y), lower teeth bottom (x,y), half width, tilt
L={'22c2':(190/219,{0:(115,85,95,163,59,16),11:(118,70,98,150,59,16),22:(122,68,100,160,61,16),26:(108,92,92,176,60,16),30:(110,67,93,157,60,14),33:(120,65,97,166,62,13),40:(112,61,95,160,62,13),44:(115,72,90,150,57,18),51:(112,79,92,166,58,18),55:(108,75,86,160,59,18),66:(115,98,92,176,58,18),72:(112,98,90,184,58,18)}),
'R1bt':(60/220,{i:(*v,68,5) for i,v in enumerate([(105,75,110,150),(110,82,105,155),(104,97,100,172),(105,80,105,155),(105,78,110,150),(115,85,110,150),(112,85,115,158),(110,85,110,158),(110,82,110,152),(110,85,115,160),(105,88,110,168),(110,90,110,160),(110,82,110,158),(110,85,110,158),(110,75,110,150),(110,88,110,158),(110,85,110,160),(110,96,110,165),(115,80,115,138),(105,85,110,165),(108,85,100,165),(110,82,110,162),(107,85,110,160),(104,75,110,147),(102,78,105,147),(116,85,110,163)])})}
def voice(w,n,off=0):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+w,'-ac','1','-ar','24000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768.
    a=np.pad(a,(2000,40000));e=[]
    for i in range(n):
        k=2000+(i+off)*1000;q=a[max(k-250,0):k+1250];e.append(np.sqrt((q*q).mean()))
    e=np.array(e);g=np.percentile(e,92);N=len(e)
    loc=np.array([e[max(0,i-4):i+5].max() for i in range(N)]);lo=np.array([e[max(0,i-3):i+4].min() for i in range(N)])
    r=np.clip((e-lo*.75)/(loc-lo*.75+1e-6),0,1)            # syllable: local rise and fall
    o=np.clip(loc/g,0,1)**.6*(.25+.75*r);o[e<g*.10]=0
    s=np.convolve(np.pad(o,1,'edge'),[.15,.7,.15],'valid');return np.clip(.17+.83*s,0,1)
def warp(f,c,a,h,tl,th,o):
    """c: point on the face line at the lower teeth; tl rows measured from there (down = +)"""
    d=h*(1-o)*.93
    if d<.6:return f
    L=max(2.3*d,1.5*h);R=int(3.4*h+2*a);x0,y0=max(int(c[0]-R),0),max(int(c[1]-R),0);x1,y1=min(int(c[0]+R),f.shape[1]),min(int(c[1]+R),f.shape[0])
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));X=X-c[0];Y=Y-c[1];cs,sn=np.cos(th),np.sin(th);s=X*cs+Y*sn;t=-X*sn+Y*cs
    u=np.clip(np.abs(s)/a,0,1)
    edge=-h*.50*(1-np.sqrt(1-u*u))-h*.17*np.sqrt(1-u*u)         # top of the lower teeth
    def D(q):
        w=np.clip((q+h*.45)/(h*.75),0,1);w=w*w*(3-2*w);hw=a*(1.03+1.15*w);v=np.clip(1-(s/hw)**2,0,1);p=v**(.5+1.0*w)
        z=np.clip((q-h*.85)/L,0,1);y=np.clip(q/(h*.85),0,1);return d*p*(1-.42*y*y*(3-2*y))*(1-z*z*(3-2*z))
    q=t+d
    for _ in range(14):q=t+D(q)
    m=np.clip((q-edge)/1.6+.5,0,1)*((u<1)|(q>-h*.5));m=m.astype(np.float32)[...,None]
    dt=q-t;mx=(X+c[0]-dt*sn).astype(np.float32);my=(Y+c[1]+dt*cs).astype(np.float32)
    j=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);b=f[y0:y1,x0:x1].astype(np.float32)
    g=f.copy();g[y0:y1,x0:x1]=np.clip(j*m+b*(1-m),0,255).astype(np.uint8);return g
def geom(n):
    sc,K=L[n];Kg,bx,by,S,N,R=G[n];k=[q[0] for q in Kg];ks=sorted(K);out=[]
    for i in range(N):
        gx=int(bx+np.interp(i,k,[q[1] for q in Kg])*S-R);gy=int(by+np.interp(i,k,[q[2] for q in Kg])*S-R)
        v=[np.interp(i,ks,[K[j][m] for j in ks]) for m in range(6)];th=np.radians(v[5]);lx,ly=v[2],v[3]
        h=((v[0]-lx)*np.sin(th)*-1+(v[1]-ly)*np.cos(th))*-1
        out.append([gx+lx*sc,gy+ly*sc,v[4]*sc,h*sc,th])
    return np.array(out)
def refine(n,F,g):
    # lock the keyed lower-teeth point to the real teeth seen in each frame
    _,o=track(n);off=np.full(len(g),np.nan)
    for i,(cx,cy,m,x0,y0,a) in enumerate(o):
        x,y,hw,h,th=g[i];Y,X=np.nonzero(m);s=(X+x0-x)*np.cos(th)+(Y+y0-y)*np.sin(th);t=-(X+x0-x)*np.sin(th)+(Y+y0-y)*np.cos(th);q=t[np.abs(s)<hw*.45]
        if len(q)>20:off[i]=np.percentile(q,98.5)
    return off
if __name__=='__main__':
    for n,segs in (('22c2',[('h22a.wav',0,52,0),('h22b.wav',52,21,0)]),('R1bt',[('h22b.wav',0,26,21)])):
        F=load(n);g=geom(n);off=refine(n,F,g);print(n,np.round(off,1).tolist());lim=12 if n=='22c2' else 3
        ok=np.abs(off)<lim;off=np.where(ok,off,np.interp(range(len(off)),np.where(ok)[0],off[ok])) 
        op=np.ones(len(F))
        for w,st,ln,o in segs:op[st:st+ln]=voice(w,ln,o)
        print(np.round(op[:len(g)],2).tolist());out=[];r=[]
        for i,f in enumerate(F):
            if i<len(g):
                x,y,a,h,th=g[i];k=off[i];c=(x-k*np.sin(th),y+k*np.cos(th));q=warp(f,c,a,h,0,th,op[i]);out.append(q);R=int(h*2.1);X0,Y0=int(c[0]-R),int(c[1]-h*.5-R*.9);z=cv2.resize(q[Y0:Y0+2*R,X0:X0+2*R],(220,220));cv2.putText(z,f'{i} {op[i]:.2f}',(3,14),0,.5,(255,0,0),1);r.append(z)
            else:out.append(f)
        while len(r)%11:r.append(r[0]*0)
        cv2.imwrite(f'{n}_j.jpg',np.vstack([np.hstack(r[k:k+11]) for k in range(0,len(r),11)]))
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1088x1920 -r 24 -i - -c:v libx264 -crf 8 -preset veryfast -pix_fmt yuv420p {n}.j.mp4'.split(),stdin=subprocess.PIPE)
        for q in out:p.stdin.write(q.tobytes())
        p.stdin.close();p.wait()
