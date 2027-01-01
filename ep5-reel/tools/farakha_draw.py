# The farakha: one transparent drawing, proportions measured on the reference photo (x2).
import random,math,subprocess
random.seed(11)
W,H=420,960;cx=210
OUT="#7d7276";IN="#b9aeb3";SH="#d6ccd1";MID="#e9e2e5";HI="#fffdfd"
def sm(p):
    d=f"M{p[0][0]:.1f},{p[0][1]:.1f}"
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];e=p[min(i+2,len(p)-1)]
        d+=f" C{b[0]+(c[0]-a[0])/6:.1f},{b[1]+(c[1]-a[1])/6:.1f} {c[0]-(e[0]-b[0])/6:.1f},{c[1]-(e[1]-b[1])/6:.1f} {c[0]:.1f},{c[1]:.1f}"
    return d
BL=[(cx-15,120),(cx-46,175),(cx-60,262),(cx-50,360),(cx-24,448)];BR=[(cx+15,120),(cx+40,170),(cx+57,255),(cx+55,350),(cx+24,448)]
bl=sm(BL)+" L"+sm(BR[::-1])[1:]+" Z"
L=[(cx-22,505),(cx-62,590),(cx-104,730),(cx-138,872)];R=[(cx+22,505),(cx+58,585),(cx+110,725),(cx+146,862)]
# soft uneven hem made of little locks of thread
hem=[];n=9
for i in range(n):
    a=i/n;b=(i+1)/n;f=lambda t:(cx-138+284*t,872-10*t+30*math.sin(math.pi*t))
    (xa,ya),(xb,yb)=f(a),f(b);m=random.uniform(.35,.7);d=random.uniform(8,20)
    hem.append((xa,ya,xa+(xb-xa)*m,(ya+yb)/2+d,xb,yb))
sk=sm(L)+"".join(f" Q{h[2]:.1f},{h[3]:.1f} {h[4]:.1f},{h[5]:.1f}" for h in hem)+" L"+sm(R[::-1])[1:]+" Z"
s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><clipPath id="b"><path d="{bl}"/></clipPath><clipPath id="k"><path d="{sk}"/></clipPath></defs>'
s+=f'<path d="M{cx-9},14 C{cx-12},60 {cx-7},90 {cx-9},130 L{cx+9},130 C{cx+11},90 {cx+6},60 {cx+9},14 Z" fill="{MID}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
def lock(t0,t1,y0,ytop,spread,y1,col,op=1):
    return f'<path d="M{cx+t0*20:.0f},{y0} C{cx+t0*52:.0f},{y0+110} {cx+t0*spread*.78:.0f},{y0+230} {cx+t0*spread:.0f},{y1} L{cx+t1*spread:.0f},{y1} C{cx+t1*spread*.78:.0f},{y0+230} {cx+t1*52:.0f},{y0+110} {cx+t1*20:.0f},{y0} Z" fill="{col}" opacity="{op}"/>'
s+=f'<path d="{sk}" fill="{HI}"/><g clip-path="url(#k)">'
s+=lock(.5,1.1,500,0,142,930,SH)+lock(.12,.3,500,0,142,930,MID)+lock(-.48,-.3,500,0,142,930,MID)+lock(-1.1,-.82,500,0,142,930,MID)+lock(-.08,.02,500,0,142,930,SH,.7)
s+=f'<path d="M{cx-60},500 h125 v30 C{cx+40},590 {cx+16},560 {cx},588 C{cx-14},552 {cx-40},580 {cx-60},530 Z" fill="{SH}"/>'
for i in range(26):
    t=(i+.5)/26*2-1+random.uniform(-.03,.03);long=i%3==0
    y0=512 if long else random.uniform(560,700);y1=random.uniform(868,905) if i%2 else random.uniform(700,820)
    g=lambda y:cx+t*(20+122*((y-505)/375)**.85 if y>505 else 20)
    ym=(y0+y1)/2;s+=f'<path d="M{g(y0):.0f},{y0:.0f} Q{g(ym)+random.uniform(-3,3):.0f},{ym:.0f} {g(y1):.0f},{y1:.0f}" fill="none" stroke="{IN}" stroke-width="{random.choice((3,3.5,4.5))}" stroke-linecap="round"/>'
s+=f'</g><path d="{sk}" fill="none" stroke="{OUT}" stroke-width="5.5" stroke-linejoin="round"/>'
for x,y,dx in((cx-96,886,-8),(cx-20,906,-3),(cx+62,900,6),(cx+120,880,9)):s+=f'<path d="M{x},{y-14} q{dx/2},12 {dx},26" fill="none" stroke="{OUT}" stroke-width="3.5" stroke-linecap="round"/>'
s+=f'<path d="{bl}" fill="{HI}"/><g clip-path="url(#b)"><path d="M{cx+12},110 C{cx+30},210 {cx+36},330 {cx+8},460 L{cx+90},460 L{cx+90},110 Z" fill="{SH}"/><path d="M{cx-80},400 Q{cx},440 {cx+80},395 V470 H{cx-80} Z" fill="{MID}"/>'
for t in(-.72,-.45,-.2,.08,.32,.58,.8):
    s+=f'<path d="M{cx+t*13:.0f},{random.uniform(128,160):.0f} C{cx+t*66:.0f},215 {cx+t*66+random.uniform(-4,4):.0f},330 {cx+t*22:.0f},{random.uniform(405,446):.0f}" fill="none" stroke="{IN}" stroke-width="3.5" stroke-linecap="round"/>'
s+=f'</g><path d="{bl}" fill="none" stroke="{OUT}" stroke-width="5.5"/>'
s+=f'<path d="M{cx-27},448 Q{cx},440 {cx+27},448 L{cx+25},508 Q{cx},518 {cx-25},508 Z" fill="{MID}" stroke="{OUT}" stroke-width="5"/>'
for y in(464,480,496):s+=f'<path d="M{cx-23},{y} q23,7 46,0" stroke="{IN}" stroke-width="3.5" fill="none"/>'
s+='</svg>'
open('farakha.svg','w').write(s)
subprocess.run(['node','r.js'],check=True)
