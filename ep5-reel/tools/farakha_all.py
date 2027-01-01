import cv2,numpy as np,subprocess,sys,json
from grid import C,P
A=cv2.imread('farakha.png',-1).astype(np.float32);A[...,:3]*=A[...,3:]/255
# sheet positions of the attachment point -> clip pixels
def g(sheet,name,i,X,Y):
    last,w,gs=C[name];k=sorted(gs);s=1932/2000 if sheet<4 else 1.;cx=np.interp(i,k,[gs[j][0] for j in k]);cy=np.interp(i,k,[gs[j][1] for j in k])
    x0=int(np.clip(cx-w/2,0,1088-w));y0=int(np.clip(cy-w/2,0,1920-w));c=400*s
    return x0+(X%c)/c*w,y0+(Y%c)/c*w
K={'02':(0,[(0,137,113),(24,505,126),(48,934,122),(71,1306,142),(95,1730,166)],90),
'06':(0,[(0,72,632),(23,487,632),(46,890,638),(70,1285,638),(93,1680,638)],250),
'08':(0,[(0,160,964),(24,558,982),(48,956,990),(71,1346,983),(95,1729,976)],{0:62,95:80}),
'09':(0,[(0,158,1358),(18,552,1350),(36,940,1362),(53,1352,1357),(71,1745,1362)],138),
'10b':(0,[(0,205,1745),(21,575,1766),(42,962,1757),(62,1372,1748),(83,1715,1752)],205),
'11':(1,[(0,176,184),(17,600,254),(34,947,205),(52,1293,135),(69,1726,217)],62),
'12a':(1,[(0,77,572),(15,494,570),(30,893,570),(44,1279,570),(59,1669,570)],255),
'12c':(1,[(0,157,948),(9,545,903),(18,918,938),(26,1335,1045),(35,1755,925)],118),
'13':(1,[(0,174,1340),(15,558,1340),(30,922,1368),(44,1336,1361),(59,1752,1361)],47),
'13b':(1,[(0,153,1748),(15,590,1816),(30,990,1738),(44,1380,1712),(59,1722,1773)],92),
'14b':(2,[(0,117,213),(22,507,156),(45,913,165),(68,1307,179),(90,1715,213)],{0:90,22:82,45:72,68:65,90:58}),
'15b':(2,[(0,194,655),(9,566,534),(18,937,582),(26,1365,768),(35,1722,625)],54),
'15c':(2,[(0,170,1032),(14,541,1022),(27,929,1020),(40,1317,1013),(54,1745,993)],78),
'16a':(2,[(0,122,1352),(14,484,1345),(28,858,1345),(41,1249,1344),(55,1656,1348)],61),
'19bp':(2,[(0,130,1766),(18,518,1770),(36,890,1768),(53,1291,1768),(71,1700,1783)],102),
'20p':(3,[(0,127,207),(22,502,247),(44,937,283),(67,1313,274),(89,1722,285)],158),
'21b':(3,[(0,172,672),(15,540,678),(30,938,678),(44,1306,678),(59,1713,663)],88),
'R1b':(3,[(0,190,1402),(6,512,1468),(12,905,1403),(19,1348,1449),(25,1736,1408)],86),
'23a':(3,[(0,130,1752),(12,520,1750),(24,887,1751),(37,1225,1753),(49,1606,1752)],97),
'23b':(4,[(0,110,223),(14,520,224),(28,896,224),(41,1286,224),(55,1680,228)],218),
'24a':(4,[(0,125,592),(18,528,588),(36,950,632),(53,1327,697),(71,1711,645)],65)}
try:X=json.load(open('extra.json'))   # {clip:{"keys":{frame:[x,y]},"wind":..,"rest":..,"hide":[[a,b]],"width":..,"occ":{frame:[[x,y]..]}}}
except FileNotFoundError:X={}
def smooth(a,s):
    k=int(4*s)+1;q=np.pad(a,((k,k),)+((0,0),)*(a.ndim-1),'edge');w=np.exp(-np.arange(-k,k+1)**2/(2*s*s));w/=w.sum()
    return np.stack([np.tensordot(w,q[i:i+2*k+1],(0,0)) for i in range(len(a))])
def occl(r,H):
    h=cv2.cvtColor(r,cv2.COLOR_BGR2HSV);hu,s,v=h[...,0].astype(int),h[...,1],h[...,2]
    skin=(hu>2)&(hu<19)&(s>75)&(v>70);dark=(v<78)|(((hu>160)|(hu<4))&(s>75)&(v<135))
    m=cv2.morphologyEx((skin|dark).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    n,l,st,_=cv2.connectedComponentsWithStats(m);o=np.zeros_like(m)
    for q in range(1,n):
        if st[q,4]>max(40,H*H*.012) and min(st[q,2],st[q,3])>H*.09:o[l==q]=1
    return cv2.GaussianBlur(cv2.dilate(o,np.ones((3,3))).astype(np.float32),(0,0),.8)
def run(n):
    sh,keys,ln=K[n];x=X.get(n,{});last=x.get('last',C[n][0]);c=cv2.VideoCapture(P%n);F=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        F.append(f)
    N=last+1;kk={i:g(sh,n,i,a,b) for i,a,b in keys};kk.update({int(i):v for i,v in x.get('keys',{}).items() if v});
    for i,v in x.get('keys',{}).items():
        if not v:kk.pop(int(i),None)
    ks=sorted(kk);kv=np.array([kk[i] for i in ks],float)
    base=np.stack([np.interp(range(N),ks,kv[:,j]) for j in(0,1)],1)
    ln=ln if isinstance(ln,dict) else {0:ln};lk=sorted(ln);LN=np.interp(range(N),lk,[ln[j] for j in lk])*x.get('scale',1)
    cl=cv2.createCLAHE(3,(8,8));G=[cl.apply(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)) for f in F[:N]]
    # follow the chest between the measured points: forward and backward from each one, blended
    def step(i,j,p):
        L=LN[i];m=np.zeros_like(G[0]);x0,x1=int(p[0]-L*.8),int(p[0]+L*1.3);y0,y1=int(p[1]-L*.12),int(p[1]+L*1.4);m[max(y0,0):max(y1,0),max(x0,0):max(x1,0)]=255
        m[cv2.dilate((occl(F[i],L)>.3).astype(np.uint8),np.ones((9,9)))>0]=0
        q=cv2.goodFeaturesToTrack(G[i],120,.005,4,mask=m)
        if q is None or len(q)<6:return None
        r,s,_=cv2.calcOpticalFlowPyrLK(G[i],G[j],q,None,winSize=(25,25),maxLevel=4);b,s2,_=cv2.calcOpticalFlowPyrLK(G[j],G[i],r,None,winSize=(25,25),maxLevel=4)
        ok=(s.ravel()==1)&(s2.ravel()==1)&(np.linalg.norm(b-q,axis=2).ravel()<1)
        if ok.sum()<6:return None
        d=(r-q)[ok].reshape(-1,2);return np.median(d,0)
    an=base.copy();miss=0
    if not x.get('notrack'):
        for a,b in zip(ks[:-1],ks[1:]):
            f=[kk[a]];bk=[kk[b]]
            lin=(np.array(kk[b])-kk[a])/(b-a)
            for i in range(a,b):
                d=step(i,i+1,f[-1]);miss+=d is None;f.append(np.array(f[-1])+(lin if d is None else d))
            for i in range(b,a,-1):
                d=step(i,i-1,bk[-1]);bk.append(np.array(bk[-1])-(lin if d is None else -d))
            bk=bk[::-1];w=np.linspace(0,1,b-a+1)[:,None];an[a:b+1]=np.array(f)*(1-w)+np.array(bk)*w
            e=np.linalg.norm(f[-1]-np.array(kk[b]));print(f'  {n} {a}-{b} drift {e:.0f}px',end='')
    print(' miss',miss);an=smooth(an,x.get('sm',.8))
    acc=np.gradient(np.gradient(smooth(an,1.2),axis=0),axis=0)*576;L0=LN.mean();rest=x.get('rest',0);wind=x.get('wind',0)
    th=ph=rest;w1=w2=0;dt=1/192;S=[]
    for i in range(-24,N):
        t=i/24;a=acc[max(i,0)] if i>=0 else np.zeros(2);wd=wind*(.6*np.sin(t*11)+.4*np.sin(t*19+1))+.012*np.sin(t*2.3)
        for _ in range(8):
            w1+=(-55*np.sin(th-rest)-np.clip(a[0]/L0*.45,-25,25)*np.cos(th)+wd*55-7*w1)*dt;th=np.clip(th+w1*dt,-.9,.9);w2+=(-120*(ph-th)-10*w2)*dt;ph+=w2*dt
        if i>=0:S.append((th,ph))
    wx=x.get('width',1.);cols=[]
    for i in range(N):
        H=LN[i];a,b=an[i];r=F[i][max(int(b+H*.1),0):int(b+H),max(int(a-H*.3),0):int(a+H*.3)].reshape(-1,3).astype(float)
        br=r[(r.min(1)>120)&(r.max(1)-r.min(1)<70)];cols.append(np.median(br,0) if len(br)>50 else np.full(3,np.nan))
    cols=np.array(cols);
    for j in range(3):
        k=~np.isnan(cols[:,j]);cols[:,j]=np.interp(range(N),np.where(k)[0],cols[k,j]) if k.any() else 228
    cols=smooth(cols,1.5);out=[];hid=x.get('hide',[])
    for i in range(N):
        f=F[i]
        H=LN[i];k=H/930;th,ph=S[i];px,py=an[i];R=int(H*1.25)+12
        x0,y0=max(int(px-R),0),max(int(py-R*.4),0);x1,y1=min(int(px+R),f.shape[1]),min(int(py+R),f.shape[0])
        op=1.
        for u in hid:
            if u[0]<=i<=u[1]:op=0.
        if op==0:out.append(f.copy());continue
        XX,YY=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));XX=XX-px;YY=YY-py
        vs=np.linspace(-.05,1.1,232);av=th+(ph-th)*np.clip(vs,0,1)*1.3
        dx=np.concatenate([[0],np.cumsum(np.sin(av[1:])*np.diff(vs))])*H;dy=np.concatenate([[0],np.cumsum(np.cos(av[1:])*np.diff(vs))])*H
        z=np.interp(0,vs,np.arange(232));dx-=np.interp(z,np.arange(232),dx);dy-=np.interp(z,np.arange(232),dy);v=YY/H
        for _ in range(6):
            a=np.interp(v,vs,av);v=np.clip(v+((XX-np.interp(v,vs,dx))*np.sin(a)+(YY-np.interp(v,vs,dy))*np.cos(a))/H,-.05,1.1)
        a=np.interp(v,vs,av);u=((XX-np.interp(v,vs,dx))*np.cos(a)-(YY-np.interp(v,vs,dy))*np.sin(a))/wx
        B=cv2.GaussianBlur(A,(0,0),.42/k);s=cv2.remap(B,(u/k+210).astype(np.float32),(v*930+14).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
        r=f[y0:y1,x0:x1];oc=occl(r,H)
        for fr,pl in x.get('occ',{}).items():
            lo,hi=map(int,fr.split('-'))
            if lo<=i<=hi:
                q=np.zeros(r.shape[:2],np.float32);cv2.fillPoly(q,[np.int32([[a-x0,b-y0] for a,b in pl])],1.);oc=np.maximum(oc,cv2.GaussianBlur(q,(0,0),1))
        vis=(1-oc)[...,None];fl=x.get('flash',{});fk=sorted(map(int,fl));fa=np.interp(i,fk,[fl[str(q)] for q in fk]) if fk else 0;s=s*vis*(1-fa);al=s[...,3:]/255;r=r.astype(np.float32)
        o=H/205;sh=cv2.GaussianBlur(cv2.warpAffine(al[...,0],np.float32([[1,0,6*o],[0,1,5*o]]),(al.shape[1],al.shape[0])),(0,0),max(2.0*o,.7))[...,None]*vis
        r=r*(1-sh*np.array([.10,.17,.17],np.float32))
        tint=np.clip(cols[i]/np.array([230,228,232.]),.35,1.07).astype(np.float32)
        gg=f.copy();gg[y0:y1,x0:x1]=np.clip(s[...,:3]*tint+r*(1-al),0,255).astype(np.uint8);out.append(gg)
    out+=F[N:]
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1088x1920 -r 24 -i - -c:v libx264 -threads 2 -crf 8 -preset veryfast -pix_fmt yuv420p {n}.t.mp4'.split(),stdin=subprocess.PIPE)
    for q in out:p.stdin.write(q.tobytes())
    p.stdin.close();p.wait()
    # review strip: 12 crops that follow the chest
    r=[]
    for i in np.linspace(0,last,x.get('rev',12)).round().astype(int):
        w=int(LN[i]*2.3);a,b=an[i];x0=int(np.clip(a-w*.4,0,1088-w));y0=int(np.clip(b-w*.3,0,1920-w));q=cv2.resize(out[i][y0:y0+w,x0:x0+w],(230,230),interpolation=cv2.INTER_AREA if w>230 else cv2.INTER_CUBIC);cv2.putText(q,f'{n}:{i}',(4,222),0,.5,(0,0,255),1);r.append(q)
    cv2.imwrite(f'S_{n}.jpg',np.hstack(r))
if __name__=='__main__':
    for n in sys.argv[1:]:run(n)
