src=open("big.py").read()
pre=src[:src.index("def make_ground")]
pre=pre.replace("SP=1.1","SP=1.0").replace('starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]\nEND=27.8/SP','J2=json.load(open("bh.json"));starts=J2["starts"];END=J2["end"]')
exec(pre)
HEAD=["What if you fell into\na BLACK HOLE?","The stars\nBEND","Gravity pulls\nyour FEET","SPAGHETTI\nyou","From outside:\nyou FADE","For you:\ntime is NORMAL","The EVENT\nHORIZON","Not even\nLIGHT","Would you\nJUMP in?","FOLLOW\nfor more!"]
NZ=TX
def hole(im,cx,cy,Rs,t,ring_only=False):
    S_=int(Rs*4.6); n=540
    yy,xx=(np.mgrid[0:n,0:n]+.5)/n*2-1; xx=xx*2.3; yy=yy*2.3
    r=np.sqrt(xx*xx+yy*yy); th=np.arctan2(yy,xx)
    def disk(x,y):
        rr=np.sqrt(x*x+(y/.26)**2); a=np.arctan2(y/.26,x)
        u=((a/(2*np.pi)*1024*1+t*260/np.maximum(rr,1))).astype(int)%1024
        v=(rr*260).astype(int)%1024
        nz=np.clip((NZ[v,u//1]-.25)*1.9,0,1)
        band=np.clip((rr-1.25)*4,0,1)*np.clip((2.25-rr)*1.6,0,1)
        return band*(.45+.75*nz)*(1.15-.35*np.clip(x,-1.6,1.6)/1.6)
    front=disk(xx,yy)*(yy>0); back=disk(xx,yy)*(yy<=0)*(r>1.03)
    # light from the far side of the disk, bent over and under the hole
    arc=np.exp(-((r-1.28)/.17)**2)*(.55+.45*NZ[(r*400).astype(int)%1024,((th/(2*np.pi)*1024+t*90).astype(int))%1024])
    arc=arc*np.where(yy<0,1.0,.35)
    photon=np.exp(-((r-1.04)/.028)**2)
    I=np.clip(back+arc+front,0,1.4); al=np.clip(I*1.3+photon,0,1)
    hot=np.clip(I-.55,0,1)[...,None]
    col=np.array([255,135,35])+hot*np.array([0,150,190])
    rgb=col*np.clip(I[...,None]*1.15,0,1)+photon[...,None]*np.array([255,225,170])
    shadow=(r<1.0)&(front<.05)
    rgb[shadow]=0; al=np.where(shadow,1,al)
    glow(im,cx,cy,Rs*2.6,(255,110,20),.35,inner=Rs)
    o=img(rgb,al).resize((S_,S_),Image.BICUBIC); im.paste(o,(int(cx-S_/2),int(cy-S_/2)),o)
BGA=np.asarray(BG)
def lensed(cx,cy,Re,t):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); dx=x-cx; dy=y-cy; r2=dx*dx+dy*dy+1
    k=1-Re*Re/r2; a=t*.05; c,s=math.cos(a),math.sin(a)
    X=(dx*c-dy*s)*k+cx; Y=(dx*s+dy*c)*k+cy
    return Image.fromarray(BGA[Y.astype(int)%H,X.astype(int)%W])
def astro(size,col=(235,238,245),alpha=1.0):
    a=Image.new("RGBA",(300,420));d=ImageDraw.Draw(a);c=col+(255,);g=tuple(int(v*.6) for v in col)+(255,)
    d.rounded_rectangle([75,150,225,285],45,fill=g)
    d.rounded_rectangle([95,140,205,290],40,fill=c)
    for x0,y0,x1,y1 in [(105,170,40,240),(195,170,262,225),(125,275,105,385),(175,275,198,385)]:
        d.line([x0,y0,x1,y1],fill=c,width=42); d.ellipse([x1-21,y1-21,x1+21,y1+21],fill=c)
    d.ellipse([88,40,212,162],fill=c); d.ellipse([105,62,197,140],fill=(30,50,90,255)); d.ellipse([120,74,145,94],fill=(150,200,255,255))
    if alpha<1: a.putalpha(a.getchannel("A").point(lambda v:int(v*alpha)))
    return a.resize((max(2,int(300*size)),max(2,int(420*size))),Image.LANCZOS)
def place(im,a,x,y,ang=0):
    a=a.rotate(ang,expand=True,resample=Image.BICUBIC); im.paste(a,(int(x-a.width/2),int(y-a.height/2)),a)
def frame(now):
    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1); t=max(0,now-starts[i]); D=(starts+[END])[i+1]-starts[i]; p=min(1,t/D); cx,cy=540,900
    z=1+.07*p
    if i==0:
        im=lensed(cx,830,230*z,now); hole(im,cx,830,230*z,now)
        place(im,astro(.55-.2*p),250+170*p,1140-160*p,-30-50*p)
    elif i==1:
        Rs=150+110*p; im=lensed(cx,cy,Rs*1.7,now*4); hole(im,cx,cy,Rs,now)
    elif i==2:
        im=BG.copy(); hole(im,cx,1500,330*z,now); d=ImageDraw.Draw(im)
        place(im,astro(1.1),cx,800,180)
        def arrow(y0,y1,w,hw):
            d.line([780,y0,780,y1],fill=(255,214,10),width=w); d.polygon([(780,y1+hw),(780-hw,y1-4),(780+hw,y1-4)],fill=(255,214,10))
        L=1+.12*math.sin(t*8); arrow(620,660,10,20); arrow(900,900+150*L,30,52)
        d.text((880,650),"head",font=font(44),fill=(255,255,255),anchor="mm"); d.text((900,980),"feet",font=font(44),fill=(255,255,255),anchor="mm")
    elif i==3:
        im=BG.copy(); hole(im,cx,1550,340*z,now)
        e=p*p*(3-2*p); a=astro(1.0).rotate(180)
        a=a.resize((max(26,int(300*(1-.86*e))),int(420+520*e)),Image.LANCZOS); im.paste(a,(int(cx-a.width/2),int(520+40*e)),a)
    elif i==4:
        im=lensed(720,1000,300,now); hole(im,720,1000,190,now); d=ImageDraw.Draw(im)
        slow=1-math.exp(-2.2*p); q=max(0,(p-.25)/.75)
        col=(235,int(238-190*min(1,p*1.5)),int(245-205*min(1,p*1.5)))
        place(im,astro(.42,col,1-.85*q),230+270*slow,640+200*slow,-40)
        d.rounded_rectangle([60,1100,330,1180],40,fill=(70,90,130)); d.ellipse([140,1060,250,1140],fill=(150,200,240))
        d.text((195,1220),"observer",font=font(40),fill=(255,255,255),anchor="mm")
    elif i==5:
        im=BG.copy(); hole(im,cx,1520,300,now); d=ImageDraw.Draw(im)
        place(im,astro(.6),250,860,15*math.sin(t*1.5))
        d.ellipse([560,640,940,1020],fill=(245,245,250),outline=(255,214,10),width=14)
        for n in range(12):
            an=n*math.tau/12; d.line([750+150*math.cos(an),830+150*math.sin(an),750+172*math.cos(an),830+172*math.sin(an)],fill=(30,30,40),width=8)
        for L,an,w in [(130,math.floor(t*2)*math.tau/12-math.pi/2,12),(95,-.6,18)]:
            d.line([750,830,750+L*math.cos(an),830+L*math.sin(an)],fill=(30,30,40),width=w)
    elif i==6:
        Rs=250+110*p; im=lensed(cx,cy,Rs*1.6,now); hole(im,cx,cy,Rs,now); d=ImageDraw.Draw(im)
        for n in range(24):
            a0=n*15+now*25; d.arc([cx-Rs,cy-Rs,cx+Rs,cy+Rs],a0,a0+8,fill=(255,60,60),width=12)
        q=min(1,p*1.6); place(im,astro(.3*(1-.7*q)),200+(cx-200)*q,620+(cy-620)*q,-60-200*q)
    elif i==7:
        im=BG.copy(); hole(im,cx,cy,300,now); d=ImageDraw.Draw(im)
        pts=[]
        for n in range(int(60*min(1,p*1.8))+2):
            q=n/61; rr=560*(1-q)+40; an=math.pi*1.1+q*q*5.2
            pts.append((cx+rr*math.cos(an),cy+rr*math.sin(an)))
        d.line(pts,fill=(120,220,255),width=18,joint="curve"); x,y=pts[-1]; d.ellipse([x-22,y-22,x+22,y+22],fill=(255,255,255))
    elif i==8:
        Rs=220+170*p*p; im=lensed(cx,cy,Rs*1.7,now*3); hole(im,cx,cy,Rs,now)
        place(im,astro(.3),230+90*p,560+90*p,-40)
    else:
        im=lensed(cx,cy,330,now); hole(im,cx,cy,210,now)
    d=ImageDraw.Draw(im); head_=HEAD[i]
    pop=1+.18*max(0,1-t/.2) if i else 1
    d.multiline_text((540,350),head_,font=font(int(80*pop)),fill=(255,214,10),anchor="mm",align="center",spacing=24,stroke_width=8,stroke_fill=(0,0,0))
    on=max(j for j in range(len(W_)) if now>=T_[j])
    g=next(g for g in G if on in g)
    f=font(76)
    while d.textlength(" ".join(W_[j] for j in g),font=f)>920: f=font(f.size-2)
    x=540-d.textlength(" ".join(W_[j] for j in g),font=f)/2
    for j in g:
        d.text((x,1330),W_[j],font=f,fill=(255,214,10) if j==on else (255,255,255),anchor="lm",stroke_width=6,stroke_fill=(0,0,0))
        x+=d.textlength(W_[j]+" ",font=f)
    d.rectangle([0,0,int(W*now/END),14],fill=(255,214,10))
    return im
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(2160,2880))
    for n in range(10):
        a_=starts[n]; b_=(starts+[END])[n+1]
        sheet.paste(frame(a_+(b_-a_)*.7).resize((540,960)),((n%4)*540,(n//4)*960))
    sheet.save("m2.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","tmp_bh.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp_bh.mp4","silent_bh.mp4")
