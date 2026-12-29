s=open("big.py").read()
a=s.index('S=[("intro"'); b=s.index("def flare")
s=s[:a]+'''S=[("intro","What if Earth\\nSTOPPED spinning?",""),("eq","1,600 km/h\\nat the equator",""),("stop","The ground stops.\\nYOU don't",""),("fly","Everything flies\\nEAST",""),("wind","MONSTER\\nwinds",""),("day","1 day =\\n1 YEAR",""),("end","FOLLOW\\nfor more!","")]
'''+s[b:]
import re
a=s.index("starts=[x/SP"); b=s.index("\n",a); s=s[:a]+"starts=[x/SP for x in (0,3.28,7.84,10.4,12.8,15.68,22.24)]"+s[b:]
s=s.replace("END=27.8/SP","END=24.6/SP")
a=s.index('    if k=="intro":'); b=s.index("    d=ImageDraw.Draw(im)\n    pop=")
body='''    def arrow(x0,x1,y,col=(255,214,10),w=14):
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
'''
s=s[:a]+body+s[b:]
a=s.index('os.rename("tmp_big.mp4"'); s=s[:a]+'os.rename("tmp_big.mp4","silent_earth.mp4")\n'+s[a+len('os.rename("tmp_big.mp4","silent_big.mp4")\n'):]
s=s.replace('enumerate([2,5.5,8.8,11.9,13.5,18.6,20.5,23])','enumerate([1.5,4,8.2,10.5,12.6,17.8,19,21])')
open("earth.py","w").write(s)
x=open("sfxbig.py").read()
x=x.replace("(27.8/1.1)*R","(24.6/1.1)*R").replace("[2.96,7.68,11.68,13.68,15.92,21.28,23.84],[659,587,523,440,392,523,880]","[3.28,7.84,10.4,12.8,15.68,22.24],[659,523,587,440,523,880]").replace("whoosh(1.2/1.1+.2)","whoosh(1.76/1.1)").replace("silent_big.mp4","silent_earth.mp4").replace("What if the Sun was 10x bigger.mp4","What if Earth stopped spinning.mp4")
open("sfxearth.py","w").write(x)
