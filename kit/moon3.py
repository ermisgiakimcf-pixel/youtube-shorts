import math, subprocess, sys, wave, array, random, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,R=1080,1920,30,16000
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font=lambda s:ImageFont.truetype(F,s)
S=[("moon","What if the Moon\nVANISHED?","What happens if the Moon suddenly vanished?"),
 ("dark","Nights get\nDARK","First, the night gets much darker. Many animals that hunt by moonlight would struggle."),
 ("tide","Tides SHRINK","Next, the tides shrink to about a third of their size, because only the Sun is pulling them."),
 ("tilt","Earth could\nWOBBLE","Over millions of years, Earth's tilt could wobble far more, scrambling the seasons."),
 ("orbit","No, we don't\nfly away","But we would not fly off into space. The Sun keeps us in orbit."),
 ("moon","Would you miss it?","So, would you miss the Moon? Tell me in the comments.")]
random.seed(1);stars=[(random.randrange(W),random.randrange(H),random.randint(2,5)) for _ in range(140)]
def wrap(d,s,f):
    out=[""]
    for w in s.split():
        t=(out[-1]+" "+w).strip()
        if d.textlength(t,font=f)<=860: out[-1]=t
        else: out.append(w)
    return out
def moon(d,x,y,r):
    d.ellipse([x-r,y-r,x+r,y+r],fill=(222,222,214))
    for ox,oy,c in [(-.3,-.3,.22),(.35,.1,.28),(-.2,.45,.13)]:
        d.ellipse([x+(ox-c)*r,y+(oy-c)*r,x+(ox+c)*r,y+(oy+c)*r],fill=(180,180,176))
def earth(d,x,y,r,tilt=0):
    d.ellipse([x-r,y-r,x+r,y+r],fill=(45,120,215))
    for ox,oy,c in [(-.3,-.2,.35),(.35,.3,.28),(.2,-.5,.18)]:
        d.ellipse([x+(ox-c)*r,y+(oy-c)*r,x+(ox+c)*r,y+(oy+c)*r],fill=(70,170,100))
    dx,dy=math.sin(tilt)*r*1.5,math.cos(tilt)*r*1.5
    if tilt: d.line([x-dx,y+dy,x+dx,y-dy],fill=(255,255,255),width=12)

SP=1.1
W_="What happens if the Moon suddenly vanished? First, the night gets much darker. Many animals that hunt by moonlight would struggle. Next, the tides shrink to about a third of their size, because only the Sun is pulling them. Over millions of years, Earth's tilt could wobble far more, scrambling the seasons. But we would not fly off into space. The Sun keeps us in orbit. So, would you miss the Moon? Tell me in the comments.".split()
T_=[0,.28,.8,.96,1.2,1.68,2.24,3.52,4.28,4.4,4.72,5.12,5.44,6.56,7.04,7.36,7.52,7.76,8,8.56,8.72,9.92,10.64,10.8,11.28,11.68,11.88,12.12,12.36,12.56,12.64,12.88,13.76,14,14.28,14.48,14.8,14.96,15.28,16,16.32,16.8,16.96,17.72,18.12,18.4,18.64,19.12,19.44,20.08,20.68,20.8,21.92,22.24,22.4,22.56,22.88,23.2,23.36,23.6,24.56,24.8,25.12,25.36,25.52,25.8,26.8,27.44,27.64,27.76,27.96,28.08,28.96,29.12,29.24,29.32,29.44]
assert len(W_)==len(T_),(len(W_),len(T_))
T_=[x/SP for x in T_]
G=[];cur=[]
for j,w in enumerate(W_):
    cur.append(j)
    if len(cur)==3 or w[-1] in ".?,": G.append(cur);cur=[]
if cur: G.append(cur)
starts=[x/SP for x in (0,3.52,9.92,16,21.92,26.8)]
END=30.6/SP

import numpy as np
rng=np.random.default_rng(5)
def vnoise(P,oct=6,f=1.6):
    T=rng.random((64,64,64)).astype(np.float32); out=0; amp=.5
    for o in range(oct):
        Q=P*f*2**o+o*7.3; I=np.floor(Q).astype(int); F=Q-I; F=F*F*(3-2*F); I%=64; J=(I+1)%64
        x0,y0,z0=I[...,0],I[...,1],I[...,2];x1,y1,z1=J[...,0],J[...,1],J[...,2];fx,fy,fz=F[...,0],F[...,1],F[...,2]
        L=lambda a,b,t:a+(b-a)*t
        v=L(L(L(T[x0,y0,z0],T[x1,y0,z0],fx),L(T[x0,y1,z0],T[x1,y1,z0],fx),fy),L(L(T[x0,y0,z1],T[x1,y0,z1],fx),L(T[x0,y1,z1],T[x1,y1,z1],fx),fy),fz)
        out=out+amp*v; amp*=.5
    return out
def sphere(n):
    y,x=(np.mgrid[0:n,0:n]+.5)/n*2-1; r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1))
    return np.dstack([x,y,z]).astype(np.float32), np.clip((1-np.sqrt(r2))*n/2,0,1)
def img(rgb,al): return Image.fromarray(np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8),"RGBA")
LD=np.array([-.55,-.4,.73]);LD=LD/np.linalg.norm(LD)
def moon_tex(n=700):
    P,al=sphere(n)
    h=vnoise(P,7,2.2); mare=np.clip((vnoise(P+3,4,1.2)-.5)*6,0,1)
    alb=150+120*(h-.5)-55*mare
    cr=np.zeros(h.shape,np.float32)
    for k,(cnt,lo,hi) in enumerate([(14,.09,.2),(70,.035,.08),(260,.012,.03)]):
        for _ in range(cnt):
            c=rng.normal(size=3);c/=np.linalg.norm(c);c[2]=abs(c[2]);R_=rng.uniform(lo,hi)
            q=np.linalg.norm(P-c,axis=2)/R_
            cr+=np.where(q<1,(q*q-.75)*.9,np.exp(-((q-1)*4)**2)*.25)*R_**.5
    gy,gx=np.gradient(cr*n/55+h*n/200)
    N_=P.copy();N_[...,0]-=gx*.5;N_[...,1]-=gy*.5;N_/=np.linalg.norm(N_,axis=2,keepdims=True)
    lit=np.clip(N_@LD,0,1)**.8*1.15+.04
    v=(alb+cr*60)*lit
    return img(np.dstack([v*1.02,v,v*.95]),al)
MOON=moon_tex()
def moon(im,x,y,r,dim=0):
    m=MOON.resize((max(2,int(2*r)),)*2,Image.LANCZOS)
    if dim:
        m.putalpha(m.getchannel("A").point(lambda v:int(v*(1-dim))))
    im.paste(m,(int(x-r),int(y-r)),m)
EP,EA=sphere(460)
def earth_maps():
    lon=np.linspace(0,2*np.pi,1024,endpoint=False);lat=np.linspace(-np.pi/2,np.pi/2,512)
    LO,LA=np.meshgrid(lon,lat)
    P=np.dstack([np.cos(LA)*np.cos(LO),np.sin(LA),np.cos(LA)*np.sin(LO)])
    h=vnoise(P,7,1.7);det=vnoise(P+9,5,5);cl=vnoise(P*np.array([1,2.6,1])+4,6,2.4)
    land=(h>.52)[...,None]
    sea=np.array([12,48,105])+np.clip((h-.4)*8,0,1)[...,None]*np.array([8,40,45])
    dry=np.clip((det-.45)*5,0,1)[...,None]
    gr=np.array([40,92,45])*(1-dry)+np.array([158,128,80])*dry
    gr=gr*(.75+det*.55)[...,None]
    c=np.where(land,gr,sea)
    ice=np.clip((np.abs(LA)+det*.3-1.33)*9,0,1)[...,None];c=c*(1-ice)+235*ice
    cc=np.clip((cl-.52)*4.5,0,1)[...,None];return c*(1-cc)+245*cc
EM=earth_maps()
def earth(im,x,y,r,tilt=0,spin=0,axis=False):
    c,s_=math.cos(tilt),math.sin(tilt)
    X=EP[...,0]*c+EP[...,1]*s_;Y=-EP[...,0]*s_+EP[...,1]*c;Z=EP[...,2]
    u=((np.arctan2(Z,X)+spin)/(2*np.pi)*1024).astype(int)%1024
    v=np.clip((np.arcsin(np.clip(Y,-1,1))/np.pi+.5)*511,0,511).astype(int)
    lit=np.clip(EP@LD,0,1)[...,None]*1.2+.05
    rim=((1-EP[...,2])**2.5)[...,None]
    rgb=EM[v,u]*lit+rim*np.array([70,150,255])*np.clip(lit+.2,0,1)
    d=ImageDraw.Draw(im)
    if axis:
        dx,dy=math.sin(tilt)*r*1.45,math.cos(tilt)*r*1.45
        d.line([x-dx,y+dy,x+dx,y-dy],fill=(200,215,255),width=8)
    glow(im,x,y,r*1.18,(60,130,255),.5,inner=r*.96)
    e=img(rgb,EA).resize((int(2*r),)*2,Image.LANCZOS);im.paste(e,(int(x-r),int(y-r)),e)
def glow(im,x,y,R_,col,power,inner=0):
    n=int(2*R_);yy,xx=np.mgrid[0:n,0:n]-n/2;q=np.sqrt(xx*xx+yy*yy)
    a=np.clip((R_-q)/(R_-inner),0,1)**2*power
    g=Image.new("RGB",(n,n),col);im.paste(g,(int(x-n/2),int(y-n/2)),Image.fromarray((a*255).astype(np.uint8)))
def space():
    yy,xx=np.mgrid[0:H,0:W]
    P=np.dstack([xx/600,yy/600,np.zeros((H,W))]).astype(np.float32)
    n1=np.clip(vnoise(P,6,1.3)-.45,0,1)[...,None];n2=np.clip(vnoise(P+5,6,1.0)-.48,0,1)[...,None]
    c=np.array([4,6,18])+n1*np.array([70,45,120])+n2*np.array([20,80,110])
    for cnt,b in [(2600,90),(500,170),(70,255)]:
        ys=rng.integers(0,H-3,cnt);xs=rng.integers(0,W-3,cnt);sz=2 if b<255 else 3
        for a_,b_ in zip(ys,xs): c[a_:a_+sz,b_:b_+sz]=b*rng.uniform(.6,1)
    return Image.fromarray(np.clip(c,0,255).astype(np.uint8))
BG=space()
TX=vnoise(np.dstack([*np.meshgrid(np.arange(512)/512*14,np.arange(512)/512*14),np.zeros((512,512))]),4,1.0).astype(np.float32)
TX=np.concatenate([TX,TX[::-1]],0);TX=np.concatenate([TX,TX[:,::-1]],1)
def sea(im,t,amp,top=930):
    hh=H-top;yy,xx=np.mgrid[0:hh//2,0:W//2]*2.0
    depth=(yy+25)/hh
    u=(xx-540)/(depth*4+.35); v=260/depth
    def samp(a,b): return TX[b.astype(int)%1024,a.astype(int)%1024]
    w=samp(u*.35+t*14,v*.9+t*40)+samp(u*.8-t*25,v*.5-t*18)-.94
    w=np.clip(w*3.2,-1,1)*np.clip(depth*5,0,1)
    path=np.exp(-((xx-540+w*25)/(45+yy*.28))**2)*np.clip(w*1.8+.35,0,1)
    base=np.array([7,24,46])+w[...,None]*np.array([9,27,42])*amp+np.clip(1-depth*3,0,1)[...,None]*np.array([50,28,30])
    rgb=base+path[...,None]*np.array([255,165,85])
    s_=img(rgb,np.clip(yy/24,0,1)).resize((W,hh),Image.BICUBIC);im.paste(s_,(0,top),s_)
def mountains(im,glowv):
    d=ImageDraw.Draw(im)
    for layer,(base,amp,col) in enumerate([(1080,150,(42,62,108)),(1170,120,(22,34,62)),(1270,90,(8,14,28))]):
        pts=[(x,base-amp*abs(math.sin(x/170+layer*2))-25*math.sin(x/47+layer)-10*math.sin(x/13)) for x in range(0,W+12,12)]
        d.polygon(pts+[(W,H),(0,H)],fill=tuple(int(c*(.45+.55*glowv)) for c in col))
def frame(now):
    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1)
    k,head_,_=S[i];t=max(0,now-starts[i]);D=(starts+[END])[i+1]-starts[i];p=t/D
    im=BG.copy();d=ImageDraw.Draw(im)
    cx,cy=540,890
    if i==0:
        v=max(0,now-T_[6])
        if v<.5:
            r=(300+now*8)*(1-v/.5);sh=14*math.sin(now*40) if now>1 else 0
            if r>2: glow(im,cx+sh,cy,r*1.5,(150,160,200),.35,inner=r*.95);moon(im,cx+sh,cy,r)
        else:
            d.text((cx,cy),"?",font=font(420),fill=(255,255,255),anchor="mm")
        if 0<v<.6:
            glow(im,cx,cy,100+v*800,(255,240,220),1-v/.6)
    elif k=="dark":
        dim=min(1,p*1.6)
        glow(im,cx,cy-60,420,(130,150,210),.4*(1-dim)+.01,inner=170)
        moon(im,cx,cy-60,190,dim);mountains(im,1-dim)
    elif k=="tide":
        glow(im,540,930,420,(255,140,70),.8);ImageDraw.Draw(im).ellipse([440,840,640,1040],fill=(255,215,150))
        sea(im,t,2.2-1.7*min(1,p*1.5))
    elif k=="tilt": earth(im,cx,cy,250,0.4+0.45*min(1,p*2)*math.sin(t*3),spin=now*.6,axis=True)
    elif k=="orbit":
        d.ellipse([cx-390,cy-250,cx+390,cy+250],outline=(90,105,150),width=3)
        ex,ey=cx+390*math.cos(t*1.6),cy+250*math.sin(t*1.6)
        if math.sin(t*1.6)<0: earth(im,ex,ey,75,.4,spin=now)
        glow(im,cx,cy,300,(255,150,30),.9,inner=90);ImageDraw.Draw(im).ellipse([cx-105,cy-105,cx+105,cy+105],fill=(255,225,130));glow(im,cx,cy,120,(255,255,230),.8)
        if math.sin(t*1.6)>=0: earth(im,ex,ey,75,.4,spin=now)
    else:
        r=270+t*14;glow(im,cx,cy,r*1.5,(150,160,200),.4,inner=r*.95);moon(im,cx,cy,r)
    d=ImageDraw.Draw(im)
    pop=1+.18*max(0,1-t/.2)
    d.multiline_text((540,370),head_,font=font(int(92*pop)) if i<5 else font(84),fill=(255,214,10),anchor="mm",align="center",spacing=24,stroke_width=6,stroke_fill=(0,0,0))
    on=max(j for j in range(len(W_)) if now>=T_[j])
    g=next(g for g in G if on in g)
    f=font(76)
    while d.textlength(" ".join(W_[j] for j in g),font=f)>920: f=font(f.size-2)
    x=540-d.textlength(" ".join(W_[j] for j in g),font=f)/2
    for j in g:
        d.text((x,1360),W_[j],font=f,fill=(255,214,10) if j==on else (255,255,255),anchor="lm",stroke_width=6,stroke_fill=(0,0,0))
        x+=d.textlength(W_[j]+" ",font=f)
    d.rectangle([0,0,int(W*now/END),14],fill=(255,214,10))
    return im
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(2160,1920))
    for n,t in enumerate([.6,2.3,7,13,18,23,28,30/1.1]):
        sheet.paste(frame(min(t,END-.05)).resize((540,960)),((n%4)*540,(n//4)*960))
    sheet.save("m2.jpg");sys.exit()
a=sys.argv[2]
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i",a,"-map","0:v","-map","1:a","-af",f"atempo={SP},loudnorm=I=-14:TP=-1.5,apad","-ar","48000","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart","tmp.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp.mp4","What if the Moon vanished.mp4")
