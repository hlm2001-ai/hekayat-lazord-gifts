import cv2,numpy as np,subprocess
src='/home/user/hekayat-lazord-gifts/episode-04/clips/clip-08.mp4';out='/home/user/hekayat-lazord-gifts/ep4-reel/public/clips/clip-08.mp4'
c=cv2.VideoCapture(src);S='/tmp/claude-0/s/217989862932/scratchpad/ep4/f/'
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 24 -i - -i {src} -map 0:v -map 1:a -vf scale=1080:1920:flags=lanczos+accurate_rnd:out_color_matrix=bt709,cas=0.45 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p -g 12 -c:a aac -b:a 256k {out}'.split(),stdin=subprocess.PIPE)
i=0;th=[]
while 1:
    ok,x=c.read()
    if not ok:break
    r=x[490:665,296:520].astype(int);mx,mn=r.max(2),r.min(2)
    m=((mn>62)&((mx-mn)<0.42*mx)).astype(np.uint8)
    skin=((r[...,2]>105)&(r[...,2]-r[...,0]>42)).astype(np.uint8)
    skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    near=cv2.dilate(skin,np.ones((7,7),np.uint8));m[near>0]=0
    k=np.zeros(x.shape[:2],np.uint8);k[490:665,296:520]=cv2.dilate(m,np.ones((7,7),np.uint8))*(1-near)*255
    y=cv2.inpaint(x,k,4,cv2.INPAINT_TELEA)
    if i%9==0: th.append(np.hstack([x[440:740,240:540],y[440:740,240:540]]))
    p.stdin.write(y.tobytes());i+=1
p.stdin.close();p.wait();print(i)
cv2.imwrite(S+'cl8.png',np.vstack([np.hstack(th[j:j+3]) for j in(0,3,6)]))
