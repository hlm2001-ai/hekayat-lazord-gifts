import subprocess,sys
old=[('v4t',0,181),('v4B',0,655),('v4f',0,15),('v4B',670,892),('w1',0,265),('x14',0,96),('w1',361,585),('x16',0,78),('w2',0,316),('x19',0,96),('w2',412,710),('w3',0,77),('w4',0,60),('w5',0,145),('xR',0,98),('w4',362,724)]
new=[(f'y{r.split("-")[0]}',*map(int,r.split('-'))) for r in '62-157 506-599 679-774 775-846 919-1002 1003-1132 1182-1277 1278-1433 1511-1657 2148-2219 2356-2445 2523-2582 2728-2753 2826-2931 3054-3125'.split()]+[('xt19',2052,2147),('z2583',2583,2634),('z2707',2707,2753)]
T=[];
for n,a,b in old:T+=[(n,i) for i in range(a,b)]
assert len(T)==3188,len(T)
for n,a,b in new:
    for i in range(a,b+1):T[i]=(n,i-a)

def pieces(a,b):
    P=[]
    for n,i in T[a:b]:
        if P and P[-1][0]==n and P[-1][2]==i:P[-1][2]=i+1
        else:P.append([n,i,i+1])
    return P
OUT='/home/user/hekayat-lazord-gifts/ep5-reel/out'
def build(name,groups,wav):
    I=[];G='';k=0;S=''
    for j,g in enumerate(groups):             # each group: list of pieces at 24 fps, or a 30 fps file
        C=''
        if isinstance(g,str):I+=['-i',g];G+=f'[{k}:v]settb=1/30,setpts=N[g{j}];';k+=1;S+=f'[g{j}]';continue
        for n,a,b in g:I+=['-i',f'{n}.mp4'];G+=f'[{k}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[s{k}];';C+=f'[s{k}]';k+=1
        G+=f'{C}concat=n={len(g)}:v=1,fps=30,settb=1/30,setpts=N[g{j}];';S+=f'[g{j}]'
    f=G+f'{S}concat=n={len(groups)}:v=1,scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[{k}:a]volume=0.8dB,alimiter=limit=0.84:level=false[a]'
    subprocess.run(['ffmpeg','-v','error','-y',*I,'-i',wav,'-filter_complex',f,*'-map [v] -map [a] -r 30 -c:v libx264 -preset veryfast -crf 16 -maxrate 20M -bufsize 40M -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart'.split(),name],cwd=OUT,check=True);print(name,'ok')
W='/tmp/claude-0/s/217989862932/scratchpad/ep5/v4/p2/'
if sys.argv[1]=='1':build('HLMVERSE-E05-Part-01.mp4',[pieces(0,1434),'cliff.mp4',pieces(3126,3188)],W+'part1.wav')
else:build('HLMVERSE-E05-Part-02.mp4',[[['opening',0,257]]+pieces(1602,3188)],W+'part2.wav')
