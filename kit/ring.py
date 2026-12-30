import math,sys,os,json,random,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
src=open("big.py").read()
pre=src[:src.index("def make_ground")]
pre=pre.replace("SP=1.1","SP=1.0").replace('starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]\nEND=27.8/SP','J2=json.load(open("bh.json"));starts=J2["starts"];END=J2["end"]')
exec(pre)
rr=random.Random(4)
# radial ring profile, radius in planet radii
PR=np.linspace(0,4,4000)
dens=np.zeros_like(PR)
noise=np.interp(PR,np.linspace(0,4,170),[rr.random() for _ in range(170)])
noise2=np.interp(PR,np.linspace(0,4,620),[rr.random() for _ in range(620)])
for lo,hi,a in [(1.28,1.52,.45),(1.55,2.0,1.0),(2.09,2.35,.75)]:
    dens=np.where((PR>=lo)&(PR<=hi),a*np.clip(np.minimum(PR-lo,hi-PR)*40,0,1),dens)
dens*=.45+.75*noise*.7+.35*noise2
dens=np.clip(dens,0,1)
RC=np.array([205,180,145])+((noise-.5)*90)[:,None]*np.array([1,.9,.7])+((noise2-.5)*60)[:,None]
def ring_layer(S_,R,tilt,half,shadow=True):
    y,x=np.mgrid[0:S_,0:S_].astype(np.float32)-S_/2
    v=y/tilt; q=np.sqrt(x*x+v*v)/R
    a=np.interp(q,PR,dens)*(.93)
    a=a*((y>0) if half=="front" else (y<=0))
    rgb=np.stack([np.interp(q,PR,RC[:,k]) for k in range(3)],-1)
    if shadow and half=="back":
        sh=np.clip((1.08-np.abs(x-v*.35)/R)*8,0,1)*(v<0); rgb=rgb*(1-.75*sh[...,None])
    return img(rgb,a)
def ringed(im,cx,cy,R,tilt=.3,ang=-14,spin=0,winter=0):
    S_=int(R*5)&~1
    lay=Image.new("RGBA",(S_,S_))
    lay.alpha_composite(ring_layer(S_,R,tilt,"back"))
    pl=Image.new("RGB",(S_,S_)); earth(pl,S_/2,S_/2,R,0,spin=spin)
    m=Image.new("L",(S_*2,S_*2)); ImageDraw.Draw(m).ellipse([S_-2*R,S_-2*R,S_+2*R,S_+2*R],fill=255); m=m.resize((S_,S_),Image.LANCZOS)
    if winter>0:
        sm=Image.new("L",(S_,S_)); d=ImageDraw.Draw(sm)
        d.pieslice([S_/2-R,S_/2-R*1.05,S_/2+R,S_/2+R*.2],180,360,fill=int(215*winter)); sm=sm.filter(ImageFilter.GaussianBlur(R*.09))
        pl=Image.composite(Image.new("RGB",(S_,S_),(4,8,30)),pl,sm)
    p=pl.convert("RGBA"); p.putalpha(m); lay.alpha_composite(p)
    lay.alpha_composite(ring_layer(S_,R,tilt,"front"))
    lay=lay.rotate(ang,resample=Image.BICUBIC)
    glow(im,cx,cy,R*1.18,(60,130,255),.45,inner=R*.97)
    im.paste(lay,(int(cx-S_/2),int(cy-S_/2)),lay)
def sky(top,bot,hz=1200):
    s=np.clip(np.arange(H)/hz,0,1)[:,None,None]
    c=(1-s)*np.array(top)+s*np.array(bot)
    return Image.fromarray(np.broadcast_to(c,(H,W,3)).astype(np.uint8).copy())
def stars(im,a=1.0,seed=2):
    d=ImageDraw.Draw(im); r=random.Random(seed)
    for _ in range(420):
        x,y=r.randrange(W),r.randrange(1100); b=r.random()
        c=im.getpixel((x,y)); col=tuple(int(c[k]+(255-c[k])*b*a) for k in range(3))
        s=1 if b<.9 else 3; d.ellipse([x-s,y-s,x+s,y+s],fill=col)
def arch(im,cx,cy,Ro,squash,bright=1.0,hz=1220,tint=(1,1,1)):
    # rings seen from the ground: concentric bands centred below the horizon
    hw,hh=W//2,H//2
    y,x=np.mgrid[0:hh,0:hw].astype(np.float32)*2
    q=np.sqrt((x-cx)**2+((y-cy)/squash)**2)/Ro*2.35
    a=np.interp(q,PR,dens)*np.clip((hz-y)/260+.12,0,1)*(y<hz)
    rgb=np.stack([np.interp(q,PR,RC[:,k])*tint[k] for k in range(3)],-1)*1.18
    lay=img(rgb,np.clip(a*bright,0,1)).resize((W,H),Image.BICUBIC)
    g=lay.filter(ImageFilter.GaussianBlur(22)); g.putalpha(g.getchannel("A").point(lambda v:int(v*.55)))
    im.paste(g,(0,0),g); im.paste(lay,(0,0),lay)
def hills(im,shade=1.0,snow=False,house=True,hz=1190,lights=1.0):
    d=ImageDraw.Draw(im)
    cols=[(46,58,82),(27,36,52),(12,17,26)]
    if snow: cols=[(150,170,200),(190,208,232),(228,238,250)]
    for layer,(base,amp) in enumerate([(hz+20,100),(hz+130,75),(hz+270,55)]):
        pts=[(x,base-amp*abs(math.sin(x/190+layer*2.2))-18*math.sin(x/53+layer)) for x in range(0,W+12,12)]
        d.polygon(pts+[(W,H),(0,H)],fill=tuple(int(c*shade) for c in cols[layer]))
    r=random.Random(8)
    for k in range(34):
        x=r.randrange(0,W); yb=1420+r.randrange(0,330); s=50+(yb-1420)*.28
        tc=(30,52,56) if snow else (6,11,16)
        d.polygon([(x,yb-s*1.7),(x-s*.45,yb),(x+s*.45,yb)],fill=tc)
    if house:
        x,y=800,1345
        d.rectangle([x-70,y-60,x+70,y+30],fill=(20,18,26)); d.polygon([(x-90,y-60),(x,y-130),(x+90,y-60)],fill=(235,242,250) if snow else (12,10,16))
        for wx in (-40,14): d.rectangle([x+wx,y-35,x+wx+28,y-5],fill=(int(255*lights),int(196*lights),90))
def person(im,x,y,s=1.0,col=(4,6,10)):
    d=ImageDraw.Draw(im)
    d.ellipse([x-34*s,y-250*s,x+34*s,y-182*s],fill=col)
    d.rounded_rectangle([x-48*s,y-184*s,x+48*s,y-70*s],30*s,fill=col)
    for sx in (-1,1): d.line([x+sx*22*s,y-80*s,x+sx*36*s,y],fill=col,width=int(34*s))
def txt(d,xy,s,size,fill=(255,255,255)):
    d.multiline_text(xy,s,font=font(size),fill=fill,anchor="mm",align="center",stroke_width=7,stroke_fill=(0,0,0))
def wt(sent,word):
    a=starts[sent]; return next(t for w,t,_ in J if t>=a-.05 and w.lower().startswith(word))
def s_hook(now,t,p):
    im=sky((14,16,58),(255,128,72)); stars(im,.7)
    arch(im,540,1330-25*p,790+90*p,.93,1.15)
    hills(im,.95); person(im,330,1590,1.15)
    return im
def s_globe(now,t,p):
    im=BG.copy(); ringed(im,540,880,215+40*p,.22+.1*p,-16,spin=now*.22); return im
def s_line(now,t,p):
    im=sky((12,30,80),(250,160,110)); stars(im,.5)
    z=1+.25*p
    for wdt,al in [(130,35),(80,60),(46,120)]:
        o=Image.new("L",(W,H)); ImageDraw.Draw(o).polygon([(540-wdt*z*.12,1200),(540-wdt*z*.5,0),(540+wdt*z*.5,0),(540+wdt*z*.12,1200)],fill=al)
        im.paste((255,225,185),(0,0),o.filter(ImageFilter.GaussianBlur(18)))
    for off,w_,c in [(-20,5,(190,165,135)),(-7,13,(255,238,205)),(9,9,(240,215,175)),(22,4,(175,150,125))]:
        ImageDraw.Draw(im).polygon([(540+off*z*.15-1,1200),(540+off*z-w_*z/2,0),(540+off*z+w_*z/2,0),(540+off*z*.15+1,1200)],fill=c)
    sea(im,now*1.6,.9,top=1190); person(im,540,1620,1.0)
    d=ImageDraw.Draw(im); txt(d,(270,800),"EQUATOR",70,(150,220,255))
    return im
def s_arch(now,t,p):
    im=sky((30,90,170),(190,215,240)); arch(im,620-90*p,1420,760+80*p,.85+.06*p,1.0,tint=(1.02,1,.97))
    hills(im,1.6); return im
def s_wide(now,t,p):
    im=sky((6,8,30),(52,60,110)); stars(im,1); z=1+.1*p
    arch(im,200+60*p,1380,930*z,.7,1.1,tint=(.92,.95,1.05)); hills(im,.8); return im
def s_cycle(now,t,p):
    day=.5+.5*math.cos(p*math.tau*1.0)
    mix=lambda a,b:tuple(int(a[k]*(1-day)+b[k]*day) for k in range(3))
    im=sky(mix((5,7,26),(60,140,225)),mix((40,45,90),(200,228,250))); 
    if day<.5: stars(im,1-2*day)
    arch(im,540,1330,830,.9,1.05)
    d=ImageDraw.Draw(im)
    a=math.pi*(1+((p*1.6+.1)%1)); sx,sy=540+470*math.cos(a),1100+560*math.sin(a)
    col=(255,224,110) if day>.5 else (225,230,240)
    glow(im,sx,sy,130,col,.7,inner=40); d=ImageDraw.Draw(im); d.ellipse([sx-52,sy-52,sx+52,sy+52],fill=col)
    hills(im,.6+.9*day,lights=1-day*.6)
    d=ImageDraw.Draw(im); txt(d,(540,1130),"DAY" if day>.5 else "NIGHT",90)
    return im
def s_compare(now,t,p):
    a=sky((1,2,8),(8,10,22)); stars(a,.8,5); hills(a,.3,house=False)
    b=sky((24,34,80),(110,120,170)); stars(b,.5,5); arch(b,800,1330,720,.9,1.25); hills(b,1.25,house=False)
    cut_=int(W*(.66-.42*min(1,p*1.3)))
    im=b; im.paste(a.crop((0,0,cut_,H)),(0,0)); d=ImageDraw.Draw(im); d.line([cut_,0,cut_,H],fill=(255,214,10),width=10)
    person(im,540,1630,1.0)
    d=ImageDraw.Draw(im)
    if cut_>260: txt(d,(cut_/2,700),"NOW",70)
    txt(d,((cut_+W)/2,560),"RINGS",70,(255,230,180))
    return im
def s_shadow(now,t,p):
    im=BG.copy(); ringed(im,540,880,270+20*p,.34,-15,spin=now*.12,winter=min(1,p*1.7))
    d=ImageDraw.Draw(im)
    if p>.35: txt(d,(540,1190),"RING SHADOW",70,(130,200,255))
    return im
def s_snow(now,t,p):
    im=sky((20,34,64),(130,155,190)); arch(im,480,1350,800+40*p,.9,.75,tint=(.85,.93,1.1)); hills(im,.9,snow=True)
    d=ImageDraw.Draw(im); r=random.Random(6)
    for k in range(230):
        x=(r.random()*W+40*math.sin(now+k))%W; y=(r.random()*1900+now*(90+r.random()*150))%1900; s=2+r.random()*6
        d.ellipse([x-s,y-s,x+s,y+s],fill=(240,247,255))
    v=int(-5-20*min(1,p*1.6)); txt(d,(250,720),f"{v}\u00b0C",110,(150,210,255))
    return im
def rock(d,x,y,r,seed,ang=0):
    q=random.Random(seed)
    pts=[(x+math.cos(ang+k*math.tau/9)*r*(.65+.5*q.random()),y+math.sin(ang+k*math.tau/9)*r*(.65+.5*q.random())) for k in range(9)]
    g=90+q.randrange(70); d.polygon(pts,fill=(g+18,g,g-18)); d.polygon(pts[2:6]+[(x,y)],fill=(g-40,g-52,g-62))
def sat(im,x,y,s,ang):
    o=Image.new("RGBA",(520,200)); d=ImageDraw.Draw(o)
    for x0 in (10,330):
        d.rectangle([x0,60,x0+180,140],fill=(30,70,170,255),outline=(200,215,240,255),width=5)
        for k in range(1,6): d.line([x0+k*30,60,x0+k*30,140],fill=(150,180,235,255),width=3)
    d.line([190,100,330,100],fill=(200,200,210,255),width=10); d.rounded_rectangle([210,50,310,150],14,fill=(225,185,70,255)); d.ellipse([235,135,285,185],fill=(235,235,240,255))
    o=o.resize((int(520*s),int(200*s)),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(o,(int(x-o.width/2),int(y-o.height/2)),o)
def debris(im,now,speed,n=110):
    d=ImageDraw.Draw(im); q=random.Random(12)
    for k in range(n):
        r_=5+q.random()**3*46; x=(q.random()*1400+now*speed*(.5+r_/40))%1400-160; y=900+(q.random()-.5)*430+(x-540)*-.18
        rock(d,x,y,r_,k,now*(q.random()-.5)*2)
def closeup():
    im=BG.copy(); earth(im,540,2050,900,0,spin=1.3)
    for off,c,w_ in [(-170,(120,100,80),60),(-60,(180,155,125),130),(110,(150,128,105),90),(220,(100,85,70),40)]:
        o=Image.new("L",(W,H)); ImageDraw.Draw(o).line([-100,1015+off,1180,785+off],fill=150,width=w_)
        im.paste(c,(0,0),o.filter(ImageFilter.GaussianBlur(14)))
    return im
CL=closeup()
def s_sat(now,t,p):
    im=CL.copy(); debris(im,now,150); sat(im,180+340*p,560+260*p,.85,-18+8*math.sin(now*2))
    return im
def s_boom(now,t,p):
    im=CL.copy(); debris(im,now,150)
    cx,cy=540,870
    glow(im,cx,cy,120+330*min(1,p*2.5),(255,160,40),max(0,1-p*.9),inner=20); d=ImageDraw.Draw(im); q=random.Random(21)
    e=1-(1-p)**2
    for k in range(60):
        a=q.random()*math.tau; dist=(60+q.random()*520)*e; x=cx+dist*math.cos(a); y=cy+dist*math.sin(a)
        c=[(225,185,70),(30,70,170),(200,200,210),(255,140,40)][k%4]; s=6+q.random()*26; an=a+now*4
        d.polygon([(x+s*math.cos(an),y+s*math.sin(an)),(x+s*math.cos(an+2.3),y+s*math.sin(an+2.3)),(x+s*.6*math.cos(an+4),y+s*.6*math.sin(an+4))],fill=c)
    if t<.18: im=Image.blend(im,Image.new("RGB",(W,H),(255,230,180)),.7*(1-t/.18))
    return im
def s_moon(now,t,p):
    im=BG.copy(); earth(im,330,1050,230,.4,spin=now*.3)
    e=p*p*(3-2*p); x,y=900-200*e,560+210*e; r=115+55*e
    d=ImageDraw.Draw(im)
    for k in range(9):
        a=k/9+now*.8%1/9; d.line([x+(r+30)*.9-a*20,y-r*.9-a*20,x+(r+80),y-r-50],fill=(120,160,220),width=6)
    moon(im,x,y,r)
    return im
def crack(d,x,y,r,p):
    q=random.Random(31)
    for k in range(7):
        a=q.random()*math.tau; px,py=x,y; pts=[(px,py)]
        for j in range(1,int(2+6*p)):
            L=r*j/7; aa=a+(q.random()-.5)*.6; pts.append((x+L*math.cos(aa),y+L*math.sin(aa)))
        d.line(pts,fill=(255,150,50),width=int(5+9*p))
def s_crack(now,t,p):
    im=BG.copy(); earth(im,230,1180,260,.4,spin=now*.3)
    x,y=660+6*math.sin(now*40)*p,760+6*math.cos(now*33)*p; r=240
    glow(im,x,y,r*1.6,(255,110,30),.6*p,inner=r*.8); moon(im,x,y,r); crack(ImageDraw.Draw(im),x,y,r,min(1,p*1.2))
    d=ImageDraw.Draw(im)
    for k in range(int(26*p)):
        a=2.4+(k%9-4)*.13; dist=r+((k*47+now*180)%330); rock(d,x+dist*math.cos(a),y+dist*math.sin(a),8+k%5*5,k)
    return im
def s_spread(now,t,p):
    im=BG.copy(); cx,cy,R=540,900,200
    ringed(im,cx,cy,R,.3,-15,spin=now*.2)
    d=ImageDraw.Draw(im); q=random.Random(17); e=min(1,p*1.3)
    ca,sa=math.cos(math.radians(15)),math.sin(math.radians(15))
    for k in range(240):
        a0=-.8+(q.random()-.5)*.5; a=a0+(q.random()-.5)*math.tau*e+now*.6; rad=R*(2.35+q.random()*.35)
        X=rad*math.cos(a); Y=rad*math.sin(a)*.3
        if Y<0 and abs(X)<R: continue
        rock(d,cx+X*ca-Y*sa,cy+X*sa+Y*ca,3+q.random()*14*(1.2-e*.5),k,now)
    return im
def s_ask(now,t,p):
    a=sky((2,4,16),(30,36,70)); stars(a,1,9); arch(a,540,1330,790+70*p,.93,1.15); hills(a,.8); person(a,540,1590,1.3)
    d=ImageDraw.Draw(a); txt(d,(540,1040),"?",int(220+20*math.sin(now*4)),(255,214,10))
    return a
def s_end(now,t,p):
    im=BG.copy(); ringed(im,540,880,230+25*p,.3,-16,spin=now*.3); return im
B=[(0,"What if Earth\nhad RINGS?",s_hook),
 (starts[1],"Around the\nEQUATOR",s_globe),
 (wt(1,"thin"),"A thin\nbright LINE",s_line),
 (starts[2],"A GIANT\nARCH",s_arch),
 (wt(2,"giant"),"Glowing\nacross the sky",s_wide),
 (starts[3],"They NEVER\nset",s_cycle),
 (starts[4],"BRIGHTER\nnights",s_compare),
 (starts[5],"A huge\nSHADOW",s_shadow),
 (wt(5,"making"),"Colder\nWINTERS",s_snow),
 (starts[6],"Satellites in\nDANGER",s_sat),
 (wt(6,"smashed"),"SMASH!",s_boom),
 (starts[7],"Moon too\nCLOSE?",s_moon),
 (wt(7,"earth"),"Gravity TEARS\nit apart",s_crack),
 (wt(7,"into"),"MORE\nrings",s_spread),
 (starts[8],"Would you\nTRADE?",s_ask),
 (starts[9],"FOLLOW\nfor more!",s_end)]
def frame(now):
    i=max(k for k,b in enumerate(B) if now>=b[0]-.1)
    s0,head,fn=B[i]; e=B[i+1][0] if i+1<len(B) else END
    t=max(0,now-s0); p=min(1,t/(e-s0))
    im=fn(now,t,p); d=ImageDraw.Draw(im)
    pop=1+.18*max(0,1-t/.2) if i else 1
    d.multiline_text((540,330),head,font=font(int(80*pop)),fill=(255,214,10),anchor="mm",align="center",spacing=24,stroke_width=8,stroke_fill=(0,0,0))
    on=max([j for j in range(len(W_)) if now>=T_[j]] or [0])
    g=next(g for g in G if on in g)
    f=font(76)
    while d.textlength(" ".join(W_[j] for j in g),font=f)>860: f=font(f.size-2)
    x=520-d.textlength(" ".join(W_[j] for j in g),font=f)/2
    for j in g:
        d.text((x,1340),W_[j],font=f,fill=(255,214,10) if j==on else (255,255,255),anchor="lm",stroke_width=8,stroke_fill=(0,0,0))
        x+=d.textlength(W_[j]+" ",font=f)
    d.rectangle([0,0,int(W*now/END),14],fill=(255,214,10))
    return im
ends=[b[0] for b in B][1:]+[END]
json.dump({"beats":[b[0] for b in B],"boom":wt(6,"smashed"),"crack":wt(7,"earth")},open("beats.json","w"))
print(END,[round(e-b[0],1) for b,e in zip(B,ends)])
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(2160,3840))
    for n,b in enumerate(B):
        sheet.paste(frame(b[0]+(ends[n]-b[0])*.7).resize((540,960)),((n%4)*540,(n//4)*960))
    sheet.resize((1440,2560)).save("m2.jpg");frame(.2).save("hook.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","silent_bh.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
