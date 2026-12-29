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
import json
J=json.load(open("words.json"));W_=[x[0] for x in J];T_=[x[1] for x in J]
assert len(W_)==len(T_),(len(W_),len(T_))
T_=[x/SP for x in T_]
G=[];cur=[]
for j,w in enumerate(W_):
    cur.append(j)
    if len(cur)==3 or w[-1] in ".?,": G.append(cur);cur=[]
if cur: G.append(cur)
starts=[x/SP for x in (0,3.28,7.84,10.4,12.8,15.68,22.24)]
END=24.6/SP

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
S=[("intro","What if Earth\nSTOPPED spinning?",""),("eq","1,600 km/h\nat the equator",""),("stop","The ground stops.\nYOU don't",""),("fly","Everything flies\nEAST",""),("wind","MONSTER\nwinds",""),("day","1 day =\n1 YEAR",""),("end","FOLLOW\nfor more!","")]
def flare(im,cx,cy,r,a=1):
    if a<=0: return
    glow(im,cx,cy,r*2.6,(255,130,20),.85*a,inner=r*.8)
    g=Image.new("RGBA",(W,H));d=ImageDraw.Draw(g);d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,205,80,int(255*a)));im.paste(g,(0,0),g)
    glow(im,cx,cy,r*1.15,(255,250,215),.9*a)
def make_ground():
    hh=H-1050; yy,xx=np.mgrid[0:hh//2,0:W//2]*2.0
    depth=(yy+60)/hh; u=(xx-540)/(depth*2.2+.35)/260; v=2.2/(depth+.12)
    P=np.dstack([u,v,np.zeros_like(u)]).astype(np.float32)
    n=vnoise(P+11,5,1.1); d2=vnoise(P*3+2,4,1.0)
    crack=np.clip(1-np.abs(n-.5)*28,0,1)*np.clip(depth*3,0,1)
    base=np.array([40,23,16])+(d2[...,None]-.5)*85
    up=lambda z:np.asarray(Image.fromarray(np.clip(z,0,255).astype(np.uint8)).resize((W,hh),Image.BICUBIC),np.float32)
    return None,up(base),up(np.dstack([crack*255]*3))/255
GROUND=make_ground()
def frame(now):
    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1)
    k,head_,_=S[i];t=max(0,now-starts[i]);D=(starts+[END])[i+1]-starts[i];p=min(1,t/D)
    im=BG.copy();d=ImageDraw.Draw(im);cx,cy=540,900
    def sun(x,y,r):
        flare(im,x,y,r)
        n=int(2*r); tx=Image.fromarray((np.clip((TX[:512,:512]-.5)*2.2+.5,0,1)*255).astype(np.uint8)).resize((n,n))
        u=np.asarray(tx,np.float32)/255; yy,xx=(np.mgrid[0:n,0:n]+.5)/n*2-1; q=np.sqrt(xx*xx+yy*yy)
        z=np.sqrt(np.clip(1-q*q,0,1))[...,None]
        rgb=np.array([235,90,10])+z*np.array([20,130,70])+(u[...,None]-.5)*np.array([60,110,60])
        o=img(rgb,np.clip((1-q)*n/8,0,1)); im.paste(o,(int(x-r),int(y-r)),o)
    def horizon(heat,water=0):
        sky=np.linspace(0,1,H)[:,None,None]
        g=(1-sky)*np.array([60,12,6])+sky*np.array([255,140,40])
        return Image.fromarray(np.broadcast_to(g,(H,W,3)).astype(np.uint8).copy())
    def ground(glow_):
        gy,a_,c_=GROUND
        rgb=a_+c_*np.array([255,115,15])*glow_
        im.paste(Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)),(0,1050))
    def arrow(x0,x1,y,col=(255,214,10),w=14):
        d.line([x0,y,x1,y],fill=col,width=w); d.polygon([(x1+40,y),(x1-5,y-32),(x1-5,y+32)],fill=col)
    def land(shift):
        g=ImageDraw.Draw(im)
        sky=np.linspace(0,1,H)[:,None,None]; c=(1-sky)*np.array([20,40,90])+sky*np.array([240,140,80])
        im.paste(Image.fromarray(np.broadcast_to(c,(H,W,3)).astype(np.uint8).copy()))
        mountains(im,.4); g=ImageDraw.Draw(im); g.rectangle([0,1250,W,H],fill=(20,16,18))
    if k=="intro":
        sp=now*2.5 if now<T_[5] else T_[5]*2.5
        earth(im,cx,cy,280,.4,spin=sp,axis=True)
    elif k=="eq":
        earth(im,cx,cy,280,0,spin=now*3)
        d=ImageDraw.Draw(im); d.arc([cx-340,cy-60,cx+340,cy+60],0,180,fill=(255,214,10),width=10)
        arrow(cx-200,cx+170,cy+130)
    elif k=="stop":
        land(0); d=ImageDraw.Draw(im)
        x=250+min(1,p*1.2)*560; y=1190-math.sin(min(1,p*1.2)*math.pi)*260
        d.ellipse([x-28,y-110,x+28,y-54],fill=(255,255,255)); d.line([x,y-55,x-35,y],fill=(255,255,255),width=16)
        for dx,dy in [(-75,-10),(25,-55),(-95,35),(-40,55)]: d.line([x-20,y-25,x+dx,y+dy],fill=(255,255,255),width=14)
        for n in range(5): d.line([x-280+n*12,y-130+n*32,x-110,y-130+n*32],fill=(255,214,10),width=7)
    elif k=="fly":
        land(0); d=ImageDraw.Draw(im); rr=random.Random(9)
        for n in range(40):
            q=(rr.random()+t*rr.uniform(.5,1.1))%1; x=q*1300-100; y=rr.uniform(600,1220)-math.sin(q*3)*80
            r_=rr.uniform(14,46); an=t*rr.uniform(3,8)+n
            d.polygon([(x+r_*math.cos(an+j*math.tau/4)*(1+.4*(j%2)),y+r_*math.sin(an+j*math.tau/4)) for j in range(4)],fill=rr.choice([(92,70,55),(130,120,110),(60,80,60),(170,120,70)]))
    elif k=="wind":
        earth(im,cx,cy,280,.4,spin=1.0)
        d=ImageDraw.Draw(im); rr=random.Random(3)
        for n in range(60):
            q=(rr.random()+t*rr.uniform(.8,1.6))%1; x=q*1500-300; y=rr.uniform(580,1230); L=rr.uniform(80,230)
            d.line([x,y,x+L,y-L*.05],fill=(215,232,255),width=rr.randint(3,8))
    elif k=="day":
        a_=p*math.tau*1.0
        flare(im,cx,cy,110)
        d=ImageDraw.Draw(im); d.ellipse([cx-360,cy-260,cx+360,cy+260],outline=(90,105,160),width=4)
        x=cx+360*math.cos(a_); y=cy+260*math.sin(a_)
        earth(im,x,y,80,0,spin=1.0)
        sh=Image.new("L",(W,H),0); g=ImageDraw.Draw(sh)
        ang=math.degrees(math.atan2(y-cy,x-cx)); g.pieslice([x-80,y-80,x+80,y+80],ang-90,ang+90,fill=170)
        im.paste((2,4,14),(0,0),sh); d=ImageDraw.Draw(im)
        if now>=18.68/SP: d.text((cx,1260),"6 months light + 6 months dark",font=font(50),fill=(255,255,255),anchor="mm",stroke_width=5,stroke_fill=(0,0,0))
    else:
        earth(im,cx,cy,270,.4,spin=now*.6)
    d=ImageDraw.Draw(im)
    pop=1+.18*max(0,1-t/.2)
    d.multiline_text((540,370),head_,font=font(int(84*pop)) if i<8 else font(84),fill=(255,214,10),anchor="mm",align="center",spacing=24,stroke_width=6,stroke_fill=(0,0,0))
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
    for n,t in enumerate([1.5,4,8.2,10.5,12.6,17.8,19,21]):
        sheet.paste(frame(min(t,END-.05)).resize((540,960)),((n%4)*540,(n//4)*960))
    sheet.save("m2.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","tmp_big.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp_big.mp4","silent_earth.mp4")
