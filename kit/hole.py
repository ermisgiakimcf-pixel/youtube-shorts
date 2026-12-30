src=open("big.py").read()
pre=src[:src.index("def make_ground")]
pre=pre.replace("SP=1.1","SP=1.0").replace('starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]\nEND=27.8/SP','J2=json.load(open("bh.json"));starts=J2["starts"];END=J2["end"]')
exec(pre)
bh=open("/home/claude/youtube-shorts/kit/bh.py").read()
exec(bh[bh.index("def astro"):bh.index("def frame")])
def wt(sent,word):
    a=starts[sent]; return next(t for w,t,_ in J if t>=a-.05 and w.lower().startswith(word))
# cutaway Earth
def make_cut(n=900):
    P,al=sphere(n); x,y=P[...,0],P[...,1]; r=np.sqrt(x*x+y*y)
    nz=vnoise(np.dstack([x,y,np.zeros_like(x)]),6,4.0)-.5
    rr=r+nz*.025
    col=np.zeros((n,n,3),np.float32)
    def band(lo,hi,c0,c1):
        m=(rr>=lo)&(rr<hi); q=np.clip((rr-lo)/(hi-lo),0,1)[...,None]
        col[m]=(np.array(c0)*(1-q)+np.array(c1)*q)[m]
    band(-1,.19,(255,255,225),(255,225,120))
    band(.19,.55,(255,190,50),(230,100,20))
    band(.55,.75,(190,60,20),(155,45,25))
    band(.75,.955,(135,45,30),(90,45,38))
    band(.955,.985,(75,58,45),(105,85,60))
    band(.985,3,(40,110,190),(110,180,255))
    col+=nz[...,None]*np.array([80,55,30])
    return img(col,al)
CUT=make_cut()
def cut(im,cx,cy,R_,tun=1.0):
    glow(im,cx,cy,R_*1.16,(60,130,255),.55,inner=R_*.97)
    c=CUT.resize((int(2*R_),)*2,Image.LANCZOS); im.paste(c,(int(cx-R_),int(cy-R_)),c)
    glow(im,cx,cy,R_*.5,(255,200,80),.5)
    d=ImageDraw.Draw(im); w=max(8,int(R_*.06)); y1=cy-R_+2*R_*tun
    d.rectangle([cx-w,cy-R_-4,cx+w,y1],fill=(8,8,14))
    for s in (-1,1): d.line([cx+s*w,cy-R_-4,cx+s*w,y1],fill=(200,220,255),width=4)
# inside the tunnel: rock walls scrolling past
def make_wall():
    yy,xx=np.mgrid[0:960,0:270].astype(np.float32)
    a=yy/960*math.tau
    P=np.dstack([xx/70,np.cos(a)*2.2,np.sin(a)*2.2]).astype(np.float32)
    n=vnoise(P,6,1.2); c=np.clip(1-np.abs(vnoise(P+7,5,1.0)-.5)*22,0,1)
    return n,c
WN,WC=make_wall()
def tunnel(scroll,heat):
    s=int(scroll)%960
    n=np.roll(WN,-s,0); c=np.roll(WC,-s,0)
    x=(np.arange(270)*4-540).astype(np.float32)
    half=290
    dist=np.clip((np.abs(x)-half)/250,0,1)
    base=np.array([70,48,40])*(1-heat)+np.array([150,45,15])*heat
    rgb=base+(n[...,None]-.5)*130+c[...,None]*np.array([255,130,30])*heat
    rgb=rgb*(1-.65*dist[None,:,None])
    inside=np.abs(x)<half
    q=(x/half)**2
    dark=np.array([8,9,18])+q[:,None]*np.array([22,28,48])+q[:,None]*heat*np.array([60,15,0])
    rgb[:,inside]=dark[inside][None]
    edge=np.abs(np.abs(x)-half)<9
    rgb[:,edge]=(170,195,225)
    im=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    d=ImageDraw.Draw(im)
    for k in range(5):
        y=(k*420-scroll*4)%2100-90
        d.rectangle([250,y,830,y+12],fill=(90,120,170))
    return im
def streaks(d,tm,speed,n=26):
    rr=random.Random(9)
    for k in range(n):
        x=270+rr.random()*540; L=40+rr.random()*220*speed; y=(rr.random()*2400-tm*(500+1800*speed))%2400-200
        d.line([x,y,x,y+L],fill=(150,180,230),width=4)
def txt(d,xy,s,size,fill=(255,255,255)):
    d.multiline_text(xy,s,font=font(size),fill=fill,anchor="mm",align="center",stroke_width=7,stroke_fill=(0,0,0))
def arrow(d,x0,y0,x1,y1,col=(255,214,10),w=26):
    a=math.atan2(y1-y0,x1-x0); d.line([x0,y0,x1-30*math.cos(a),y1-30*math.sin(a)],fill=col,width=w)
    d.polygon([(x1+14*math.cos(a),y1+14*math.sin(a)),(x1-60*math.cos(a-.6),y1-60*math.sin(a-.6)),(x1-60*math.cos(a+.6),y1-60*math.sin(a+.6))],fill=col)
def icehole(now):
    im=BG.copy(); d=ImageDraw.Draw(im)
    d.ellipse([-500,880,1580,2900],fill=(205,225,245))
    rr=random.Random(3)
    for k in range(220):
        x=rr.random()*W; y=930+rr.random()*900; r=rr.random()*14+3
        d.ellipse([x-r*2,y-r*.5,x+r*2,y+r*.5],fill=(180,205,235) if k%2 else (240,248,255))
    d.ellipse([250,975,830,1165],fill=(120,150,190)); d.ellipse([272,992,808,1148],fill=(6,8,16))
    glow(im,540,1085,150,(255,120,30),.35+.08*math.sin(now*3))
    return im
def fade_stars(now): return BG.copy()

def s_hook(now,t,p):
    im=BG.copy(); R_=380+45*p; cut(im,540,900,R_)
    e=p*p*.6+p*.4
    place(im,astro(.5-.14*p),540,900-R_-80+(R_*.75)*e,180+8*math.sin(now*3))
    return im
def s_globe(now,t,p):
    im=BG.copy(); r=300+40*p; earth(im,540,900,r,0,spin=now*.22); d=ImageDraw.Draw(im)
    q=min(1,p*1.6); y0=900-r-60
    for k in range(int(q*24)):
        y=y0+k*(2*r+120)/24; d.line([540,y,540,y+18],fill=(255,214,10),width=14)
    txt(d,(770,900-r-40),"N",72); txt(d,(770,900+r+10),"S",72)
    return im
def s_shield(now,t,p):
    im=tunnel(now*40,.15+.6*p); d=ImageDraw.Draw(im)
    for s in (-1,1):
        x=540+s*(262-10*p); d.rounded_rectangle([x-24,520,x+24,1200],20,fill=(60,200,230))
        for k in range(3):
            y=640+k*220+10*math.sin(now*5+k); arrow(d,540+s*520,y,540+s*320,y,(255,90,40),18)
    place(im,astro(.6+.06*p),540,880+15*math.sin(now*2),0)
    d=ImageDraw.Draw(im); txt(d,(540,1190),"NO AIR",70,(130,225,255))
    return im
def s_fall(now,t,p):
    sp=p*p*.8+.2; im=tunnel(now*120+260*p*p*4,.1+.3*p); d=ImageDraw.Draw(im); streaks(d,now,sp*.6)
    place(im,astro(.8-.15*p),540+25*math.sin(now*1.7),650+300*p,180+10*math.sin(now*2))
    return im
def s_core(now,t,p):
    im=BG.copy(); R_=480+260*min(1,p*1.6); cut(im,540,940,R_)
    glow(im,540,940,R_*.34,(255,230,140),.55+.15*math.sin(now*6))
    place(im,astro(.3),540,620+120*p,180)
    d=ImageDraw.Draw(im); txt(d,(540,1180),"~5,200\u00b0C",110,(255,240,200))
    return im
def s_sun(now,t,p):
    im=BG.copy(); d=ImageDraw.Draw(im)
    def sun(x,y,r):
        glow(im,x,y,r*1.7,(255,130,20),.9,inner=r*.8)
        n=int(2*r); yy,xx=(np.mgrid[0:n,0:n]+.5)/n*2-1; q=np.sqrt(xx*xx+yy*yy)
        u=np.asarray(Image.fromarray((np.clip((TX[:512,:512]-.5)*2.2+.5,0,1)*255).astype(np.uint8)).resize((n,n)),np.float32)/255
        z=np.sqrt(np.clip(1-q*q,0,1))[...,None]
        o=img(np.array([235,90,10])+z*np.array([20,130,70])+(u[...,None]-.5)*np.array([60,110,60]),np.clip((1-q)*n/8,0,1)); im.paste(o,(int(x-r),int(y-r)),o)
    sun(540,720,190+25*p); cut(im,540,1090,140)
    d=ImageDraw.Draw(im)
    return im
def s_speed(now,t,p):
    im=tunnel(now*330,.75); d=ImageDraw.Draw(im); streaks(d,now,1.0,40)
    place(im,astro(.55),540+8*math.sin(now*30),790+6*math.sin(now*23),180)
    d=ImageDraw.Draw(im); v=int(28000*min(1,p*1.7)//100*100)
    d.rounded_rectangle([170,1040,910,1220],40,fill=(10,12,24),outline=(255,214,10),width=8)
    txt(d,(540,1130),f"{v:,}+ km/h",92)
    return im
def s_zero(now,t,p):
    im=BG.copy(); R_=430+40*p; cut(im,540,890,R_); glow(im,540,890,210,(255,255,255),.6); d=ImageDraw.Draw(im)
    pul=18*math.sin(now*5)
    for k in range(8):
        a=k*math.tau/8+math.pi/8
        arrow(d,540+135*math.cos(a),890+135*math.sin(a),540+(285+pul)*math.cos(a),890+(285+pul)*math.sin(a),(120,230,255),22)
    place(im,astro(.42),540,890,now*22)
    d=ImageDraw.Draw(im); txt(d,(540,1200),"pull = 0",96)
    return im
def s_back(now,t,p):
    im=BG.copy(); R_=420+35*p; cut(im,540,890,R_); e=1-(1-p)**2
    y=890+R_*.15+R_*.65*e; place(im,astro(.36),540,y,180)
    d=ImageDraw.Draw(im); arrow(d,720,y+40,720,y-230)
    txt(d,(280,y),"slower...",64)
    return im
def s_timer(now,t,p):
    im=BG.copy(); R_=300; cut(im,540,930,R_); q=min(1,p*1.15)
    y=930-R_+2*R_*(1-math.cos(math.pi*q))/2; place(im,astro(.28),540,y,180)
    d=ImageDraw.Draw(im); m=38*q; txt(d,(540,520+40),f"{int(m):02d}:{int(m%1*60):02d}",150)
    return im
def s_arrive(now,t,p):
    im=icehole(now); e=1-(1-min(1,p*1.6))**3
    place(im,astro(.7),540,1090-330*e+8*math.sin(now*2),4*math.sin(now*2))
    d=ImageDraw.Draw(im); txt(d,(540,560),"SOUTH POLE",84,(150,220,255))
    return im
def s_grab(now,t,p):
    im=icehole(now); slip=p*p*40
    place(im,astro(.7),760-20*p,830+slip,-22-10*math.sin(now*4))
    d=ImageDraw.Draw(im); arrow(d,560,780,720,940+slip)
    txt(d,(300,720),"GRAB!",110,(255,90,60))
    return im
def s_yoyo(now,t,p):
    im=BG.copy(); R_=420; cut(im,540,890,R_)
    y=890+R_*math.cos(math.pi*2.0*p*.9)
    place(im,astro(.36),540,y,180 if math.sin(math.pi*1.8*p)>0 else 0)
    d=ImageDraw.Draw(im); arrow(d,850,600,850,1180); arrow(d,850,1180,850,600)
    return im
def s_ask(now,t,p):
    im=tunnel(now*25,.35+.2*p); d=ImageDraw.Draw(im)
    place(im,astro(.75-.25*p),540,720+200*p,180+14*math.sin(now*2))
    d=ImageDraw.Draw(im); txt(d,(830,620),"?",230,(255,214,10))
    return im
def s_end(now,t,p):
    im=BG.copy(); cut(im,540,900,330+30*p)
    place(im,astro(.3),540+430*math.cos(now*1.4),900+430*math.sin(now*1.4),-math.degrees(now*1.4))
    return im
B=[(0,"Jump THROUGH\nthe EARTH?",s_hook),
 (starts[1],"A tunnel:\nPole to POLE",s_globe),
 (wt(1,"tunnel")+1.3,"Airless and\nheat proof",s_shield),
 (starts[2],"You FALL\nfaster & faster",s_fall),
 (starts[3],"Past the\nCORE",s_core),
 (wt(3,"hot"),"Hot as the\nSUN'S surface",s_sun),
 (starts[4],"Faster than the\nSPACE STATION",s_speed),
 (wt(4,"and"),"Gravity at\nthe center: ZERO",s_zero),
 (starts[5],"Now it pulls\nyou BACK",s_back),
 (starts[6],"About 38\nMINUTES",s_timer),
 (wt(6,"you"),"The OTHER\nSIDE!",s_arrive),
 (starts[7],"Grab the\nEDGE",s_grab),
 (wt(7,"fall"),"Or fall\nALL the way back",s_yoyo),
 (starts[8],"Would you\nJUMP?",s_ask),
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
    x=540-d.textlength(" ".join(W_[j] for j in g),font=f)/2
    for j in g:
        d.text((x,1340),W_[j],font=f,fill=(255,214,10) if j==on else (255,255,255),anchor="lm",stroke_width=8,stroke_fill=(0,0,0))
        x+=d.textlength(W_[j]+" ",font=f)
    d.rectangle([0,0,int(W*now/END),14],fill=(255,214,10))
    return im
json.dump([b[0] for b in B],open("beats.json","w"))
ends=[b[0] for b in B][1:]+[END]
print(END,[round(e-b[0],1) for b,e in zip(B,ends)])
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(2700,2880))
    for n,b in enumerate(B):
        sheet.paste(frame(b[0]+(ends[n]-b[0])*.65).resize((540,960)),((n%5)*540,(n//5)*960))
    sheet.save("m2.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","silent_bh.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
