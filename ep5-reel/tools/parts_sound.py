# sound design for the two parts; speech and effects come from the finished episode mix
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;R='/home/user/hekayat-lazord-gifts/ep5-reel/';O='/tmp/claude-0/s/217989862932/scratchpad/ep5/v4/p2/'
def L(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def W(p,a):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',O+p],input=a.astype(np.float32).tobytes(),check=True)
def flt(a,lo=None,hi=None):
    if lo:a=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi:a=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
g=np.random.default_rng(5);n=lambda s:int(round(s*SR));N=lambda s:g.standard_normal((n(s),2))
def env(s,pts):return np.interp(np.arange(n(s))/SR,[p[0] for p in pts],[p[1] for p in pts])[:,None]
def add(d,a,t,v=1.):
    i=n(t);k=min(len(a),len(d)-i);d[i:i+k]+=a[:k]*v
def boom(s=2.2,f0=78,f1=30):
    t=np.arange(n(s))/SR;f=f1+(f0-f1)*np.exp(-t*7);b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.3)
    b=np.tanh(1.8*b)[:,None]*[1,1];return b*.55+flt(N(s),60,900)*np.exp(-t*9)[:,None]*.35
def riser(s):
    a=N(s);o=np.zeros_like(a);B=12
    for b in range(B):                       # noise band climbing to the cut
        c=250*2**(b*5.2/B);w=np.exp(-((np.linspace(0,1,len(a))-(b+.5)/B)*B/1.6)**2);o+=flt(a,c*.8,c*1.5)*w[:,None]
    return o/np.abs(o).max()*np.linspace(0,1,len(a))[:,None]**2
def whoosh(s=.45):
    a=flt(N(s),350,3800);x=np.linspace(0,1,len(a));return a/np.abs(a).max()*(np.sin(np.pi*x**.7)**2)[:,None]
def hall(a,s=2.8):
    t=np.arange(n(s))/SR;ir=flt(N(s),200,3200)*np.exp(-t*2.3)[:,None];r=np.stack([fftconvolve(a[:,c],ir[:,c]) for c in(0,1)],1);return r/np.abs(r).max()
x=L('out/x.mp3');F=SR//24
def mono_peak(a):return np.abs(a).max()
# --- part 1
c=1434*F;tail=7.0;logo=x[3126*F:3188*F]
m=np.zeros((c+n(tail),2));m[:c]=x[:c];k=n(.012);m[c-k:c]*=np.linspace(1,0,k)[:,None]
add(m,riser(1.9),1434/24-1.9,.30)
scr=x[1410*F:1434*F];add(m,hall(scr),1434/24-.02,.34)            # the scream keeps echoing in the dark
add(m,boom(2.6),1434/24,.95)
for t,v in((.55,.07),(2.68,.07),(4.02,.05)):add(m,whoosh(.6),1434/24+t,v)
air=flt(N(tail),40,220);add(m,air/np.abs(air).max()*env(tail,[(0,0),(1,.10),(6,.10),(6.9,0)]),1434/24)
W('part1.wav',np.concatenate([m,logo]))
# --- part 2
D=257;o=np.zeros((D*F,2));cut=[0,15,28,45]
v=L('public/audio/vortex.mp3');q=v[n(1.9):n(5.2)];add(o,q*env(len(q)/SR,[(0,0),(.25,1),(2.5,1),(3.0,.0)]),0,3.0)
for f in cut[1:]:add(o,whoosh(.4),f/24-.2,.16)
add(o,boom(1.0,70,38),0,.45);add(o,boom(1.2),28/24,.5);add(o,boom(1.,90,40),45/24,.45)
s=x[1407*F:1434*F].copy();s[:n(.05)]*=np.linspace(0,1,n(.05))[:,None];s[-n(.03):]*=np.linspace(1,0,n(.03))[:,None];add(o,s,45/24,1.)
add(o,riser(1.6),72/24-1.6,.30)
gate=n(.05);e=n(72/24);o[e:e+gate]*=np.linspace(1,0,gate)[:,None];o[e+gate:]=0          # everything stops on the flash
LA=77/24;fall=L('public/audio/fall.wav')[n(1.25):];add(o,fall*env(len(fall)/SR,[(0,0),(.15,0),(.35,1),(2.95,1)]),LA,1.)
w=v[n(2.2):n(3.5)];add(o,w*env(len(w)/SR,[(0,0),(.4,1),(1.0,1),(1.28,0)]),LA,1.1)
# the place wakes up: wind, then birds, then people, ending exactly on the episode's own ambience
A=L('public/audio/amb80.mp3');T=D*F-n(LA);ph=(n(7.0)-T)%len(A);a=np.take(A,np.arange(ph,ph+T),axis=0,mode='wrap')*.8
hi=flt(a,2000);lo=a-hi;s=T/SR
wind=flt(N(s),90,520);wind/=np.abs(wind).max();tt=np.arange(T)/SR
bed=hi*env(s,[(0,0),(2.0,0),(3.2,2.0),(s-1,2.0),(s,1)])+lo*env(s,[(0,0),(3.0,0),(5.2,1),(s,1)])+wind*(.6+.4*np.sin(tt*1.7))[:,None]*env(s,[(0,0),(1.3,0),(2.3,.075),(5,.06),(s-.05,0),(s,0)])
add(o,bed,LA)
W2=165/24;add(o,boom(2.4,62,28),W2+24/24,.34);add(o,whoosh(1.1),W2+.45,.05)
W('part2.wav',np.concatenate([o,x[1602*F:3188*F]]))
for p in('part1.wav','part2.wav'):
    print(p,subprocess.run(f'ffmpeg -v info -nostats -i {O+p} -af volume=0.8dB,ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout.split())
