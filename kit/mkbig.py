import json
words="""What:0 if:.24 the:.36 Sun:.56 was:.88 ten:1.2 times:1.52 bigger?:2 If:2.96 it:3.08 stayed:3.2 just:3.6 as:3.84 hot,:4.08 it:4.72 would:4.88 look:5.08 ten:5.36 times:5.6 wider:6.08 in:6.48 our:6.6 sky.:6.72 And:7.68 it:7.8 would:7.92 blast:8.08 Earth:8.72 with:9 one:9.2 hundred:9.52 times:9.92 more:10.4 energy.:10.64 The:11.68 ice:11.84 caps:12.08 would:12.48 vanish.:12.8 The:13.68 oceans:13.84 would:14.4 boil:14.64 away.:14.96 The:15.92 ground:16.2 could:16.48 pass:16.64 five:17.12 hundred:17.52 degrees:17.84 Celsius,:18.32 hot:19.36 enough:19.52 to:19.84 melt:20 lead.:20.32 Nothing:21.28 on:21.76 the:21.88 surface:22 would:22.48 survive.:22.64 So,:23.84 still:24.56 want:24.8 a:24.92 bigger:25 Sun?:25.28 Tell:26 me:26.2 in:26.28 the:26.4 comments.:26.48"""
json.dump([[a,float(b),0] for a,b in (w.rsplit(":",1) for w in words.split())],open("words.json","w"))
s=open("sun.py").read()
a=s.index('S=[("sun"'); b=s.index("def flare")
s=s[:a]+'''S=[("intro","What if the Sun was\\n10x BIGGER?",""),("wide","10x WIDER\\nin our sky",""),("energy","100x MORE\\nenergy",""),("ice","Ice caps\\nVANISH",""),("boil","Oceans\\nBOIL AWAY",""),("ground","Over 500°C\\nmelts LEAD",""),("dead","Nothing\\nSURVIVES",""),("end","Still want a\\nBIGGER Sun?","")]
'''+s[b:]
s=s.replace("starts=[x/SP for x in (0,2.88,5.92,8.4,12.16,15.6,19.76,22.0,26.32)]","starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]").replace("END=29.4/SP","END=27.8/SP")
a=s.index('    if k=="sun":'); b=s.index("    d=ImageDraw.Draw(im)\n    pop=")
body='''    def sun(x,y,r):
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
        yy,xx=np.mgrid[0:H-1050,0:W]
        c=TX[(yy*3)%1024,(xx*1)%1024]; d2=TX[(yy*2+300)%1024,(xx*2+500)%1024]
        crack=np.clip(1-np.abs(c-.5)*16,0,1)[...,None]
        rgb=np.array([38,22,16])+(d2[...,None]-.5)*60+crack*np.array([255,110,10])*glow_
        im.paste(Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)),(0,1050))
    if k=="intro":
        g=min(1,max(0,now-T_[5])/.8); g=g*g*(3-2*g)
        sun(cx,cy,40+280*g)
    elif k=="wide":
        im=Image.new("RGB",(W,H),(20,40,80))
        sky=np.linspace(0,1,H)[:,None,None]; c=(1-sky)*np.array([30,60,120])+sky*np.array([255,150,80])
        im=Image.fromarray(np.broadcast_to(c,(H,W,3)).astype(np.uint8).copy())
        g=min(1,p*1.8); sun(cx,860,35+320*g); mountains(im,.3)
    elif k=="energy":
        sun(60,880,330)
        d=ImageDraw.Draw(im)
        for n in range(26):
            q=(now*.9+n/26)%1; yo=(n*53%360)-180
            x=400+q*380; y=880+yo*(1-q*.6)
            d.line([x,y,x+55,y-yo*.08],fill=(255,190,60),width=7)
        earth(im,850,880,120,.4,spin=now*.5)
        glow(im,800,880,170,(255,110,20),.7*p)
    elif k=="ice":
        earth(im,cx,cy,280,.4,spin=now*.4)
        o=Image.new("L",(W,H),0); m=ImageDraw.Draw(o); r_=110*(1-min(1,p*1.2))
        if r_>2:
            m.ellipse([cx-r_*1.5,cy-275,cx+r_*1.5,cy-275+r_*1.1],fill=255)
            m.ellipse([cx-r_*1.3,cy+275-r_,cx+r_*1.3,cy+275],fill=255)
        im.paste((240,248,255),(0,0),o); glow(im,cx,cy,340,(255,90,20),.55*p,inner=200)
    elif k=="boil":
        im=horizon(1); sun(cx,720,230); sea(im,now*2.5,1.4)
        d=ImageDraw.Draw(im)
        for n in range(60):
            q=(now*.6+n*.137)%1; x=(n*193)%W+math.sin(now*3+n)*20; y=1500-q*560; r_=6+q*40
            o=Image.new("L",(int(r_*2),)*2,0); ImageDraw.Draw(o).ellipse([0,0,r_*2,r_*2],fill=int(90*(1-q)))
            im.paste((235,225,220),(int(x-r_),int(y-r_)),o)
    elif k=="ground":
        im=horizon(1); sun(cx,800,270); ground(.4+.6*p)
        d=ImageDraw.Draw(im)
        if now>=19.36/SP:
            m=min(1,(now-19.36/SP)/1.2)
            h_=150*(1-m*.8); w_=90+170*m
            d.ellipse([cx-w_,1215-w_*.2,cx+w_,1215+w_*.2],fill=(150,158,170))
            d.rounded_rectangle([cx-90,1215-h_,cx+90,1215],radius=20+int(20*m) if h_>50 else 10,fill=(170,178,190))
            d.text((cx,1275),"LEAD",font=font(48),fill=(255,255,255),anchor="mm",stroke_width=4,stroke_fill=(0,0,0))
    elif k=="dead":
        im=horizon(1); sun(cx,820,300); ground(1)
    else:
        sun(cx-60,860,300); earth(im,860,1130,80,.4,spin=now*.4)
'''
s=s[:a]+body+s[b:]
s=s.replace("if i<8 else font(84)","")  if False else s
a=s.index("a=sys.argv[2]")
s=s[:a]+'''p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart","tmp_big.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp_big.mp4","silent_big.mp4")
'''
s=s.replace('enumerate([.6,4,6.5,10,12.5,16,19.5,23])','enumerate([2,5.5,8.8,11.9,13.5,18.6,20.5,23])')
open("big.py","w").write(s)
