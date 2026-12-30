# Deepens and roughens the goat's lines, leaving other voices untouched.
import subprocess,numpy as np,re
SR=48000;TARGET=86
# second pitch step, formants kept, for lines that were shouted high
EXTRA={'15b':.78}
LINES={'05':(0,.78,2.6),'08':(0,.32,4.62),'15b':(2.05,2.3,5.4),'21':(3.42,3.5,6.56)}
def load(p,af=None):
    a=['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
def f0(x,a,b):
    m=x[int(a*SR):int(b*SR)].mean(1)[::3];r=SR//3;o=[]
    for i in range(0,len(m)-800,320):
        s=m[i:i+800]-m[i:i+800].mean();c=np.correlate(s,s,'full')[799:]
        if s.std()<.05:continue
        lo,hi=r//220,r//58;k=lo+c[lo:hi].argmax()
        if c[k]>.5*c[0]:o.append(r/k)
    return np.median(o) if o else 0
rms=lambda x,a,b:x[int(a*SR):int(b*SR)].std()
for c,(cut,a,b) in LINES.items():
    src=f'../clips/clip-{c}.mp4';x=load(src);p0=f0(x,a,b);r=float(np.clip(TARGET/p0,.66,.84))
    pre=f'rubberband=pitch={EXTRA[c]}:formant=preserved:pitchq=quality,' if c in EXTRA else ''
    y=load(src,pre+f'rubberband=pitch={r:.3f}:formant=shifted:pitchq=quality,asplit=2[a][b];[b]volume=9dB,asoftclip=type=tanh,highpass=f=180,lowpass=f=2800,volume=-11dB[c];[a][c]amix=inputs=2:normalize=0,bass=g=4:f=105,aecho=0.9:0.5:38|71:0.14|0.08')
    n=min(len(x),len(y));x,y=x[:n].copy(),y[:n]
    e=lambda z:np.convolve(np.abs(z[int(a*SR):int(b*SR)].mean(1)),np.ones(480)/480,'same')[::48]
    ex,ey=e(x)-e(x).mean(),e(y)-e(y).mean();lag=np.correlate(ey,ex,'full').argmax()-(len(ex)-1)
    y=np.roll(y,-lag*48,0);y=y*rms(x,a,b)/rms(y,a,b)
    w=np.clip((np.arange(n)/SR-cut)/.06+(1 if cut==0 else 0),0,1)[:,None]
    z=x*(1-w)+y*w;z=np.tanh(z*1.0/.95)*.95 if abs(z).max()>.95 else z
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',f'goat/{c}.wav'],input=z.astype(np.float32).tobytes(),check=True)
    print(c,f'pitch {p0:.0f}->{f0(z,a,b):.0f} ratio {r:.2f} lag {lag}ms')
