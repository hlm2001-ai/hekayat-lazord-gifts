# Matches the mosquito (Episode 01) and the goat (Episode 03) to their earlier voices.
import subprocess,numpy as np
SR=48000;R='/home/user/hekayat-lazord-gifts/';OUT=R+'ep4-reel/public/audio/'
def load(p,af='anull'):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
B=((60,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000))
def stats(x):
    m=x.mean(1)[::3];r=SR/3;o=[]
    for i in range(0,len(m)-1280,320):
        s=m[i:i+1280]-m[i:i+1280].mean()
        if s.std()<.03:continue
        c=np.correlate(s,s,'full')[1279:]/(s@s);t=c[36:276].max()
        if t<.45:continue
        k=next((j for j in range(36,276) if c[j]>.88*t and c[j]>=c[j-1] and c[j]>=c[j+1]),0)
        if k:o.append(r/k)
    X=abs(np.fft.rfft(m))**2;f=np.fft.rfftfreq(len(m),1/r)
    return np.percentile(o or [0],[50,25,75]).round(),np.array([10*np.log10(X[(f>=a)&(f<b)].sum()/X.sum()) for a,b in B]).round(1)
def make(src,ref,p1,p2,out,extra=''):
    pre=f'rubberband=pitch={p1}:formant=preserved:pitchq=quality,rubberband=pitch={p2}:formant=shifted:pitchq=quality'
    grit='asplit=2[a][b];[b]volume=9dB,asoftclip=type=tanh,highpass=f=180,lowpass=f=3200,volume=-12dB[c];[a][c]amix=inputs=2:normalize=0,aecho=0.9:0.5:38|71:0.12|0.07'
    x=load(src);tgt=stats(ref)[1];eq=np.zeros(6)
    for _ in range(3):
        g=','.join(f'equalizer=f={(a*b)**.5:.0f}:t=o:w=1.1:g={v:.1f}' for (a,b),v in zip(B,eq))
        y=load(src,f'{pre},{g},{grit}');eq=np.clip(eq+.7*(tgt-stats(y)[1]),-9,9)
    n=min(len(x),len(y));y=y[:n];lag=0
    e=lambda z:np.convolve(np.abs(z[:n].mean(1)),np.ones(480)/480,'same')[::48]
    a,b=e(x)-e(x).mean(),e(y)-e(y).mean();c=np.correlate(b,a,'full');mid=len(a)-1;lag=c[mid-150:mid+150].argmax()-150
    y=np.roll(y,-lag*48,0);y=y*x.std()/y.std();y=np.tanh(y/.95)*.95
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',OUT+out],input=y.astype(np.float32).tobytes(),check=True)
    print(out,'lag',lag,'new',*stats(y),'\n   ref',*stats(ref))
cut=lambda p,a,b:load(R+p)[int(a*SR):int(b*SR)]
if __name__=='__main__':
    make(R+'episode-04/clips/clip-10-tulip.mp4',cut('mosquito-reel/public/clips/clip-2b.mp4',.5,4),.73,.66,'mosquito-10t.wav')
    ref=np.concatenate([cut(f'farm-reel/public/audio/goat-{n}.wav',a,b) for n,a,b in(('05',.6,2.7),('08',.2,4.7),('21',3.4,6.6))])
    make(R+'episode-04/clips/clip-07b.mp4',ref,1,.93,'goat-07.wav')
