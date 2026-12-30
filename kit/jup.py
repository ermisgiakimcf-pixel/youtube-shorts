import math,sys,os,json,random,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
src=open("big.py").read()
pre=src[:src.index("def make_ground")]
pre=pre.replace("SP=1.1","SP=1.0").replace('starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]\nEND=27.8/SP','J2=json.load(open("bh.json"));starts=J2["starts"];END=J2["end"]')
exec(pre)
# Jupiter texture: latitude bands with turbulence and a red spot
def jup_map():
    lon=np.linspace(0,2*np.pi,2048,endpoint=False);lat=np.linspace(-np.pi/2,np.pi/2,1024)
    LO,LA=np.meshgrid(lon,lat)
    P=np.dstack([np.cos(LA)*np.cos(LO),np.sin(LA),np.cos(LA)*np.sin(LO)]).astype(np.float32)
    n=vnoise(P*np.array([1,3,1]),6,2.5); n2=vnoise(P*np.array([1,5,1])+5,6,4)
    y=np.sin(LA)+(n-.5)*.14+(n2-.5)*.05
    xs=[-1,-.82,-.66,-.55,-.44,-.34,-.24,-.13,-.04,.07,.17,.27,.37,.48,.6,.75,1]
    cs=[(110,100,100),(135,115,105),(190,170,150),(150,115,95),(225,205,175),(170,120,85),(238,225,200),(232,210,175),(245,235,215),(222,190,150),(168,108,75),(232,215,188),(185,145,112),(215,198,172),(155,130,115),(125,112,108),(108,100,102)]
    c=np.stack([np.interp(y,xs,[q[k] for q in cs]) for k in range(3)],-1)
    c+=((n2-.5)*75)[...,None]
    # great red spot
    dl=(LO-1.9)/.30; dt=(np.sin(LA)-.33)/.11; q=np.sqrt(dl*dl+dt*dt)+(n2-.5)*.5
    swirl=.5+.5*np.sin(q*16+np.arctan2(dt,dl)*2)
    m=np.clip((1.1-q)*3,0,1)[...,None]
    c=c*(1-m)+(np.array([190,85,55])+swirl[...,None]*np.array([30,30,22]))*m
    return np.clip(c,0,255)
JM=jup_map()
SP_,SA_=sphere(900)
def jupiter(im,x,y,r,spin=0):
    X,Y,Z=SP_[...,0],SP_[...,1],SP_[...,2]
    u=((np.arctan2(Z,X)+spin)/(2*np.pi)*2048).astype(int)%2048
    v=np.clip((np.arcsin(np.clip(Y,-1,1))/np.pi+.5)*1023,0,1023).astype(int)
    lit=(np.clip(SP_@LD,0,1)**.7*1.1+.08)[...,None]
    rgb=JM[v,u]*lit
    glow(im,x,y,r*1.14,(230,180,120),.45,inner=r*.96)
    e=img(rgb,SA_).resize((int(2*r),)*2,Image.LANCZOS);im.paste(e,(int(x-r),int(y-r)),e)
def grad(stops):
    ys=[s[0] for s in stops]
    a=np.arange(H)
    c=np.stack([np.interp(a,ys,[s[1][k] for s in stops]) for k in range(3)],-1)
    return Image.fromarray(np.broadcast_to(c[:,None,:],(H,W,3)).astype(np.uint8).copy())
# soft cloud layer textures
def cloud_tex(seed,sx,sy,thr):
    yy,xx=np.mgrid[0:H//2,0:W].astype(np.float32)*1.0
    P=np.dstack([xx/sx,yy/sy,np.full(xx.shape,seed*3.1,np.float32)]).astype(np.float32)
    n=vnoise(P+seed,6,1.0)
    return Image.fromarray((np.clip((n-thr)*4.2,0,1)*255).astype(np.uint8))
CL=[cloud_tex(1,240,90,.42),cloud_tex(2,300,120,.46),cloud_tex(3,190,80,.46)]
def cloud(im,k,y,col,shift,alpha=1.0,zoom=1.0):
    t=CL[k]; tt=Image.new("L",(t.width*2,t.height)); tt.paste(t,(0,0)); tt.paste(t.transpose(Image.FLIP_LEFT_RIGHT),(t.width,0)); t=tt; w2=int(W*zoom*2); h2=int(H//2*zoom*1.15)
    m=t.resize((w2,h2),Image.BILINEAR)
    fade=np.sin(np.linspace(0,math.pi,h2))**.7*alpha
    m=Image.fromarray((np.asarray(m)*fade[:,None]).astype(np.uint8))
    lay=Image.new("RGB",(w2,h2),col)
    x=-int(shift%w2)
    for xx in (x,x+w2): im.paste(lay,(xx,int(y-h2/2)),m)
def capsule(im,x,y,s,ang,fire=0,now=0,chute=False,squeeze=0):
    o=Image.new("RGBA",(600,900)); d=ImageDraw.Draw(o)
    if chute:
        for k,sx in enumerate((-190,-95,0,95,190)): d.line([300,560,300+sx,230-(0 if k%2 else 20)],fill=(235,235,240,255),width=5)
        d.pieslice([80,60,520,420],180,360,fill=(235,110,40,255))
        for k in range(1,6,2): d.pieslice([80,60,520,420],180+k*30,210+k*30,fill=(245,245,245,255))
    w=int(120*(1-.35*squeeze)); hh=int(150*(1-.15*squeeze))
    d.polygon([(300-w*.45,690-hh),(300+w*.45,690-hh),(300+w,690),(300-w,690)],fill=(200,205,215,255))
    d.chord([300-w,640,300+w,745],0,180,fill=(105,70,50,255))
    d.ellipse([268,590,332,654],fill=(35,60,110,255),outline=(255,255,255,255),width=6)
    d.ellipse([280,600,300,620],fill=(170,210,255,255))
    if squeeze>.4:
        for a,b in [((300-w*.8,660),(285,630)),((285,630),(305,615)),((300+w*.7,650),(320,672))]: d.line([a,b],fill=(30,30,40,255),width=7)
    o=o.resize((int(600*s),int(900*s)),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC,center=None)
    im.paste(o,(int(x-o.width/2),int(y-o.height/2)),o)
def txt(d,xy,s,size,fill=(255,255,255)):
    d.multiline_text(xy,s,font=font(size),fill=fill,anchor="mm",align="center",stroke_width=7,stroke_fill=(0,0,0))
def astro(im,x,y,s,ang):
    a=Image.new("RGBA",(300,420));d=ImageDraw.Draw(a);c=(240,242,250,255);g=(140,150,170,255)
    d.rounded_rectangle([75,150,225,285],45,fill=g); d.rounded_rectangle([95,140,205,290],40,fill=c)
    for x0,y0,x1,y1 in [(105,170,40,110),(195,170,262,225),(125,275,90,380),(175,275,215,370)]:
        d.line([x0,y0,x1,y1],fill=c,width=42); d.ellipse([x1-21,y1-21,x1+21,y1+21],fill=c)
    d.ellipse([88,40,212,162],fill=c); d.ellipse([105,62,197,140],fill=(30,50,90,255)); d.ellipse([120,74,145,94],fill=(150,200,255,255))
    a=a.resize((int(300*s),int(420*s)),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(a,(int(x-a.width/2),int(y-a.height/2)),a)
def wt(sent,word):
    a=starts[sent]; return next(t for w,t,_ in J if t>=a-.05 and w.lower().startswith(word))
def s_hook(now,t,p):
    im=BG.copy(); jupiter(im,620,1130,620+45*p,spin=-.55+now*.07)
    astro(im,250+55*p,640+90*p,.62-.1*p,25+25*p); return im
def s_ground(now,t,p):
    im=BG.copy(); jupiter(im,540,880,330+55*p,spin=-.6+now*.1)
    d=ImageDraw.Draw(im)
    if p>.25: txt(d,(540,1160),"NO SURFACE",80,(255,120,100))
    return im
def s_gas(now,t,p):
    im=grad([(0,(120,80,60)),(900,(215,170,120)),(1920,(110,60,40))])
    for k,(y,c) in enumerate([(620,(245,225,190)),(950,(190,130,90)),(1280,(240,215,175))]): cloud(im,k,y,c,now*(40+25*k),1,1.1+.1*p)
    d=ImageDraw.Draw(im)
    r=random.Random(3)
    for n in range(14):
        x=r.randrange(80,1000); y=520+r.randrange(0,720)+math.sin(now*1.3+n)*18; s=34+r.randrange(26)
        d.ellipse([x-s,y-s,x+s,y+s],outline=(255,255,255),width=5)
        d.text((x,y),"H\u2082" if n%3 else "He",font=font(int(s*.8)),fill=(255,255,255),anchor="mm")
    return im
def s_meteor(now,t,p):
    im=BG.copy(); jupiter(im,540,2250,1150,spin=now*.05)
    x=880-520*p; y=520+420*p
    for k in range(60,0,-1):
        q=k/60; r_=14+90*(1-q); xx=x+q*520+math.sin(now*30+k)*6; yy=y-q*420
        o=Image.new("L",(int(r_*2),)*2); ImageDraw.Draw(o).ellipse([0,0,r_*2-1,r_*2-1],fill=int(150*(1-q)))
        im.paste((255,int(230-170*q),int(120-110*q)),(int(xx-r_),int(yy-r_)),o)
    glow(im,x,y,230,(255,150,40),.9,inner=60)
    capsule(im,x+20,y-90,.55,-50)
    d=ImageDraw.Draw(im)
    if p>.4: txt(d,(360,1200),"100,000+ mph",80,(255,190,90))
    return im
def s_clouds(now,t,p):
    im=grad([(0,(60,110,170)),(800,(205,200,190)),(1920,(140,100,75))])
    cloud(im,0,640-160*p,(245,238,225),now*22); cloud(im,1,1150-260*p,(232,215,190),now*38)
    capsule(im,540+25*math.sin(now*1.2),760+90*p,.9,6*math.sin(now*1.2),chute=True)
    cloud(im,2,1560-380*p,(250,244,230),now*60,.95,1.15)
    d=ImageDraw.Draw(im)
    if p>.45: txt(d,(810,620),"below\n-100\u00b0C",56,(190,230,255))
    return im
def bolt(d,x,y0,y1,seed):
    r=random.Random(seed); pts=[(x,y0)]
    while pts[-1][1]<y1: pts.append((pts[-1][0]+r.randrange(-70,75),pts[-1][1]+r.randrange(40,100)))
    d.line(pts,fill=(150,180,255),width=20,joint="curve"); d.line(pts,fill=(255,255,255),width=8,joint="curve")
    d.line([pts[3],(pts[3][0]+120,pts[3][1]+90),(pts[3][0]+140,pts[3][1]+200)],fill=(200,215,255),width=6)
def s_storm(now,t,p):
    im=grad([(0,(28,24,40)),(900,(105,80,75)),(1920,(40,25,25))])
    cloud(im,1,520,(95,85,110),now*30,1,1.2); cloud(im,0,1250,(120,90,85),now*55)
    ph=int(t/.8); fl=(t%.8)<.18
    if fl:
        im=Image.blend(im,Image.new("RGB",(W,H),(170,180,235)),.3)
        bolt(ImageDraw.Draw(im),[300,780,520,860,230,640][ph%6],500,1220,ph)
    capsule(im,560+40*math.sin(now*3),900,.55,14*math.sin(now*2.4),chute=True)
    cloud(im,2,480,(70,60,85),now*80,.85)
    return im
def s_wind(now,t,p):
    im=grad([(0,(120,70,50)),(900,(200,140,95)),(1920,(75,40,30))])
    for k,c in enumerate([(235,205,165),(150,95,65),(225,185,140)]): cloud(im,k,560+340*k,c,now*(420+170*k),1,1.3)
    d=ImageDraw.Draw(im); r=random.Random(5)
    for n in range(45):
        x=(r.random()*1600-now*(900+r.random()*900))%1600-260; y=480+r.random()*780
        d.line([x,y,x+90+r.random()*200,y-6],fill=(255,240,215),width=3+n%4)
    capsule(im,700-260*p,860+30*math.sin(now*7),.65,-34+6*math.sin(now*6),chute=True)
    return im
def s_dark(now,t,p):
    q=min(1,p*1.1); m=lambda a,b:tuple(int(a[k]*(1-q)+b[k]*q) for k in range(3))
    im=grad([(0,m((190,130,80),(3,2,4))),(900,m((150,85,50),(20,6,6))),(1920,m((80,35,22),(120,32,8)))])
    cloud(im,1,900-200*p,m((200,150,100),(45,14,12)),now*30)
    glow(im,540,880,260,(255,200,140),.35*q,inner=30)
    capsule(im,540,800+120*p,.75,4*math.sin(now),chute=True)
    d=ImageDraw.Draw(im)
    h_=int(90+560*q); d.rounded_rectangle([90,520,150,1200],30,outline=(255,255,255),width=6)
    d.rounded_rectangle([102,1188-h_,138,1188],18,fill=(255,80,40))
    d.ellipse([72,1165,168,1261],fill=(255,80,40),outline=(255,255,255),width=6)
    return im
def probe(im,x,y,s,ang):
    o=Image.new("RGBA",(600,760)); d=ImageDraw.Draw(o)
    for sx in (-190,-95,0,95,190): d.line([300,470,300+sx,220],fill=(225,230,240,255),width=4)
    d.pieslice([80,60,520,400],180,360,fill=(240,240,245,255))
    for k in (1,3): d.pieslice([80,60,520,400],180+k*36,216+k*36,fill=(235,110,40,255))
    d.chord([170,410,430,650],0,180,fill=(120,85,55,255)); d.rounded_rectangle([200,465,400,545],28,fill=(215,175,85,255))
    d.line([250,465,235,420],fill=(230,230,235,255),width=9); d.line([350,465,370,425],fill=(230,230,235,255),width=9)
    o=o.resize((int(600*s),int(760*s)),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC)
    im.paste(o,(int(x-o.width/2),int(y-o.height/2)),o)
def s_nasa(now,t,p):
    im=BG.copy(); jupiter(im,540,2150,1100,spin=.6+now*.04)
    probe(im,540+30*math.sin(now),730+250*p,1.05-.15*p,7*math.sin(now*1.1))
    d=ImageDraw.Draw(im); txt(d,(540,1140),"Galileo probe, 1995",62,(150,210,255)); return im
def s_timer(now,t,p):
    im=grad([(0,(30,16,14)),(900,(95,50,30)),(1920,(30,10,6))]); cloud(im,0,1150,(130,80,50),now*45)
    probe(im,540,780+60*p,.85,9*math.sin(now*2))
    q=min(1,p*1.5); d=ImageDraw.Draw(im)
    if p>.75 and int(now*8)%2: txt(d,(540,1140),"SIGNAL LOST",90,(255,80,70))
    else: txt(d,(540,1140),f"{int(58*q):02d} min",120,(255,214,10))
    return im
def arrows(d,cx,cy,dist):
    for a in (0,180,45,135,225,315):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
        P=lambda r,o=0:(cx+c*r-s*o,cy+s*r+c*o)
        d.line([P(dist+150),P(dist+45)],fill=(255,70,60),width=30)
        d.polygon([P(dist),P(dist+65,48),P(dist+65,-48)],fill=(255,70,60))
def s_crush(now,t,p):
    im=grad([(0,(14,6,8)),(900,(70,25,14)),(1920,(20,6,4))]); cloud(im,1,900,(100,45,25),now*25)
    q=min(1,p*1.4); sh=math.sin(now*45)*7*q
    capsule(im,540+sh,760,1.25,sh*.3,squeeze=q)
    d=ImageDraw.Draw(im); arrows(d,540,880,330-120*q)
    txt(d,(540,1180),"pressure keeps RISING",60,(255,190,120))
    return im
def s_ocean(now,t,p):
    im=grad([(0,(12,6,10)),(940,(80,35,30)),(1920,(5,10,20))])
    glow(im,540,940,520,(150,110,200),.5,inner=40)
    sea(im,now*2.0,1.5,top=930)
    d=ImageDraw.Draw(im)
    txt(d,(540,640+12*math.sin(now*2)),"LIQUID\nHYDROGEN",88,(150,220,255))
    d.polygon([(540,900),(490,815),(590,815)],fill=(150,220,255))
    return im
def s_ask(now,t,p):
    im=BG.copy(); jupiter(im,540,1000,400+50*p,spin=-.5+now*.08); astro(im,210+40*p,620+30*p,.45,-20+15*p)
    d=ImageDraw.Draw(im); txt(d,(540,1000),"?",int(280+20*math.sin(now*3)),(255,214,10)); return im
def s_end(now,t,p):
    im=BG.copy(); jupiter(im,540,880,300+30*p,spin=now*.12); return im
def s_fire(now,t,p):
    im=grad([(0,(20,8,20)),(900,(110,45,25)),(1920,(200,120,70))]); cloud(im,0,1350,(235,200,160),now*120)
    z=1+.15*p; sh=math.sin(now*40)*5
    r=random.Random(int(now*15)); d=ImageDraw.Draw(im)
    for n in range(50):
        x=540+r.gauss(0,150); y=300+r.random()*650; d.line([x,y,x+(x-540)*.12,y-60-r.random()*140],fill=(255,150+r.randrange(100),60),width=4+r.randrange(8))
    glow(im,540+sh,930,420*z,(255,100,20),.9,inner=80); glow(im,540+sh,980,230*z,(255,235,170),.95,inner=60)
    capsule(im,540+sh,720,1.15*z,4*math.sin(now*9))
    return im
def s_shield(now,t,p):
    im=grad([(0,(15,20,45)),(900,(120,130,160)),(1920,(200,170,140))]); cloud(im,1,1250-100*p,(240,230,210),now*40)
    z=1+.1*p
    glow(im,540,930,330*z,(255,140,50),.55*(1-p),inner=120)
    capsule(im,540,720+40*p,1.35*z,5*math.sin(now*1.5))
    d=ImageDraw.Draw(im); d.line([800,1120,640,990],fill=(120,230,255),width=10)
    txt(d,(830,1170),"heat shield",54,(120,230,255))
    return im
B=[(0,"What if you fell\ninto JUPITER?",s_hook),
 (starts[1],"NO ground\nto land on",s_ground),
 (wt(1,"jupiter"),"Mostly\nGAS",s_gas),
 (starts[2],"Like a\nMETEOR",s_meteor),
 (wt(2,"glowing"),"Burning\nHOT",s_fire),
 (starts[3],"Heat shield\nSAVES you?",s_shield),
 (wt(3,"drift"),"FREEZING\nclouds",s_clouds),
 (starts[4],"Giant\nLIGHTNING",s_storm),
 (wt(4,"winds"),"Monster\nWINDS",s_wind),
 (starts[5],"Darker...\nHOTTER",s_dark),
 (starts[6],"NASA sent\na PROBE",s_nasa),
 (wt(6,"it"),"Under\n1 HOUR",s_timer),
 (starts[7],"CRUSHING\npressure",s_crush),
 (wt(7,"before"),"An ocean of\nHYDROGEN",s_ocean),
 (starts[8],"Would you\ntake the PLUNGE?",s_ask),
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
json.dump({"beats":[b[0] for b in B]},open("beats.json","w"))
print(END,[round(e-b[0],1) for b,e in zip(B,ends)])
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(2700,3840))
    for n,b in enumerate(B):
        sheet.paste(frame(b[0]+(ends[n]-b[0])*.7).resize((540,960)),((n%5)*540,(n//5)*960))
    sheet.resize((1500,2133)).save("m2.jpg");frame(.2).save("hook.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","silent_bh.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
