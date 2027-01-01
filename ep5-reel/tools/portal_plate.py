# Empty portal background from shot 14: the couple is replaced by the light of the vortex,
# then the footage is slowed down with optical flow to last through the end cards.
import cv2,numpy as np,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
T=sys.argv[1]; OUT=sys.argv[2]; TEST=len(sys.argv)>3
P={49:[(440,430),(360,480),(300,600),(210,680),(20,1010),(40,1120),(140,1270),(270,1340),(310,1480),(420,1500),(620,1430),(690,1290),(740,1360),(840,1310),(880,1170),(985,1060),(960,990),(850,760),(890,560),(940,400),(890,300),(800,300),(740,370),(680,320),(600,360),(550,470)],
65:[(440,520),(370,570),(330,680),(230,790),(60,930),(15,1060),(45,1140),(80,1220),(200,1280),(300,1350),(360,1500),(440,1520),(580,1470),(660,1300),(740,1340),(830,1300),(850,1230),(935,1115),(900,1040),(800,830),(840,620),(890,490),(840,400),(760,420),(710,470),(660,440),(590,470),(540,560)],
81:[(470,620),(400,670),(370,770),(270,860),(80,960),(50,1050),(90,1180),(190,1310),(270,1350),(330,1450),(390,1540),(450,1540),(570,1495),(650,1340),(710,1360),(800,1300),(870,1130),(830,1050),(750,900),(840,690),(865,600),(810,510),(740,545),(700,545),(640,530),(590,570),(550,640)]}
W,H=1080,1920; A,B=49,84
def sdf(p):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(p)],1)
    return cv2.distanceTransform(m,2,5)-cv2.distanceTransform(1-m,2,5)
D={k:sdf(v) for k,v in P.items()}
def mask(i):
    a,b=(49,65) if i<65 else (65,81);t=min(1,(i-a)/(b-a));return D[a]*(1-t)+D[b]*t+30
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def fill_low(im,w):                      # pull-push: surrounding colours flow smoothly into the hole
    L=[(im*w[...,None],w)]
    while min(L[-1][1].shape)>4:L.append(tuple(cv2.pyrDown(a) for a in L[-1]))
    c=L[-1][0]/np.maximum(L[-1][1],1e-4)[...,None]
    for a,ww in L[-2::-1]:
        c=cv2.pyrUp(c,dstsize=(ww.shape[1],ww.shape[0]));k=np.clip(ww,0,1)[...,None];c=c*(1-k)+a/np.maximum(ww,1e-4)[...,None]*k
    return c
# The vortex itself is the portal of shot 15b, unrolled into a full disc (the part behind the man comes from the opposite side).
def disc():
    im=cv2.imread(f'{T}/d19.png').astype(np.float32);n=1440
    th,r=np.meshgrid(np.arange(n)/n*2*np.pi,np.linspace(0,1,400));S=lambda q:cv2.remap(im,(690+315*r*np.cos(q)).astype(np.float32),(525+318*r*np.sin(q)).astype(np.float32),cv2.INTER_CUBIC)
    a,b=S(th),S(th+np.pi);d=np.degrees(th)
    k=np.clip(np.minimum(d-5,172-d)/22,0,1)*np.clip((r-.36)/.06,0,1)
    return a*(1-k[...,None])+b*k[...,None]
DISC=disc()
CX,CY,RX,RY=560,965,560,660
R=np.sqrt(((X-CX)/RX)**2+((Y-CY)/RY)**2);TH=np.arctan2((Y-CY)/RY,(X-CX)/RX)
def swirl(rot):
    t=np.hstack([DISC,DISC[:,:4]]).astype(np.float32)
    return cv2.remap(t,((TH/(2*np.pi)+rot)%1*1440).astype(np.float32),(R*399).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def plate(i):
    im=cv2.imread(f'{T}/v/{i:03d}.png').astype(np.float32);d=mask(i)
    w=(cv2.GaussianBlur((d<14).astype(np.float32),(0,0),3)>.99).astype(np.float32)
    low=cv2.GaussianBlur(fill_low(im,w),(0,0),10)
    k=np.clip((1.0-R)/.3,0,1)[...,None]*.92;c=low*(1-k)+swirl(-(i-A)*.004)*k
    a=np.maximum(np.clip((d+14)/44,0,1),np.clip((.93-R)/.22,0,1));a=(a*a*(3-2*a))[...,None]
    return np.clip(im*(1-a)+c*a,0,255).astype(np.uint8)
if TEST:
    cv2.imwrite(OUT,np.hstack([cv2.resize(plate(i),(540,960),interpolation=3) for i in(49,65,84)]));sys.exit()
cv2.setNumThreads(1)
with ThreadPoolExecutor(4) as e:F=list(e.map(plate,range(A,B+1)))
def flow(j):
    g=[cv2.cvtColor(cv2.resize(F[q],(540,960),interpolation=3),cv2.COLOR_BGR2GRAY) for q in(j,j+1)]
    f=lambda a,b:cv2.resize(cv2.GaussianBlur(cv2.DISOpticalFlow_create(2).calc(a,b,None),(0,0),3),(W,H))*2
    return f(g[0],g[1]),f(g[1],g[0])
with ThreadPoolExecutor(4) as e:V=list(e.map(flow,range(len(F)-1)))
N=210
def out(n):
    p=n/(N-1)*(len(F)-1.001);j=int(p);t=p-j;a,b=V[j]
    r=lambda im,f,s:cv2.remap(im,X+f[...,0]*s,Y+f[...,1]*s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return np.clip(r(F[j],b,t)*(1-t)+r(F[j+1],a,1-t)*t,0,255).astype(np.uint8)
pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p {OUT}'.split(),stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as e:
    for s in range(0,N,16):
        for o in e.map(out,range(s,min(N,s+16))):pr.stdin.write(o.tobytes())
pr.stdin.close();pr.wait();print('ok',N)
