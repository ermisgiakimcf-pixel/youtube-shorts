src=open("big.py").read()
pre=src[:src.index("def make_ground")]
pre=pre.replace("SP=1.1","SP=1.0").replace('starts=[x/SP for x in (0,2.96,7.68,11.68,13.68,15.92,21.28,23.84)]\nEND=27.8/SP','J2=json.load(open("bh.json"));starts=J2["starts"];END=J2["end"]')
exec(pre)
HEAD=["NO OXYGEN\nfor 5 seconds?","Breathing?\nYou're FINE","Air pressure\n-21%","Your ears\nPOP","Every fire\ngoes OUT","Engines\nSTALL","Ozone shield\nGONE","Buildings\ncrumble?","MYTH!","It all\ncomes BACK","Would you\nNOTICE?","FOLLOW\nfor more!"]
def sky(top,bot):
    s=np.linspace(0,1,H)[:,None,None]; c=(1-s)*np.array(top)+s*np.array(bot)
    return Image.fromarray(np.broadcast_to(c,(H,W,3)).astype(np.uint8).copy())
def fire(d,x,y,s,t,a):
    if a<=.03: return
    for col,k in [((255,90,20),1),((255,170,30),.68),((255,240,150),.38)]:
        h=s*k*a; w=s*.55*k*a; wob=math.sin(t*7+k*9)*w*.3
        d.polygon([(x-w,y-h*.35),(x-w*.5,y-h),(x-w*.15,y-h*.75),(x+wob,y-h*1.8),(x+w*.4,y-h*.9),(x+w*.8,y-h*1.15),(x+w,y-h*.35),(x+w*.6,y),(x-w*.6,y)],fill=col)
def face(d,x,y,r,puff=False):
    d.ellipse([x-r,y-r,x+r,y+r],fill=(240,196,160))
    for sx in (-1,1):
        d.ellipse([x+sx*r-r*.17,y-r*.25,x+sx*r+r*.17,y+r*.25],fill=(225,170,135))
        d.ellipse([x+sx*r*.36-16,y-r*.2-16,x+sx*r*.36+16,y-r*.2+16],fill=(40,40,50))
        if puff: d.ellipse([x+sx*r*.5-r*.3,y+r*.1,x+sx*r*.5+r*.3,y+r*.6],fill=(245,160,140))
    d.line([x-r*.22,y+r*.48,x+r*.22,y+r*.48],fill=(120,60,60),width=16)
def car(d,x,y):
    d.rounded_rectangle([x-200,y-90,x+200,y],35,fill=(200,50,50)); d.polygon([(x-110,y-88),(x-60,y-170),(x+80,y-170),(x+140,y-88)],fill=(170,40,40))
    d.polygon([(x-85,y-95),(x-48,y-152),(x+68,y-152),(x+110,y-95)],fill=(150,200,240))
    for dx in (-120,120): d.ellipse([x+dx-52,y-42,x+dx+52,y+62],fill=(20,20,24)); d.ellipse([x+dx-22,y-12,x+dx+22,y+32],fill=(180,180,190))
def plane(d,x,y):
    c=(225,230,240); d.rounded_rectangle([x-210,y-32,x+210,y+32],32,fill=c); d.polygon([(x-40,y),(x-130,y+150),(x-60,y+150),(x+70,y)],fill=c); d.polygon([(x-40,y),(x-110,y-120),(x-60,y-120),(x+50,y)],fill=c); d.polygon([(x-190,y),(x-230,y-110),(x-180,y-110),(x-120,y)],fill=c)
def dam(d,shake=0):
    x=shake; d.polygon([(100+x,1180),(220+x,720),(860+x,720),(980+x,1180)],fill=(168,166,158))
    for n in range(1,5): d.line([220+x+n*128,720,200+x+n*170-80,1180],fill=(140,138,132),width=8)
    d.rectangle([200+x,695,880+x,725],fill=(190,188,180))
def frame(now):
    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1); t=max(0,now-starts[i])*.82; D=(starts+[END])[i+1]-starts[i]; p=min(1,max(0,now-starts[i])/D); cx,cy=540,900; tm=now*.82
    if i==0:
        im=BG.copy(); r=285+20*p; earth(im,cx,cy,r,.4,spin=tm*.35); d=ImageDraw.Draw(im); rr=random.Random(4)
        for n in range(16):
            a=rr.random()*math.tau; q=(tm*.3+rr.random())%1; R_=r+20+q*100; x=cx+R_*math.cos(a); y=cy+R_*math.sin(a)*.95
            d.text((x,y),"O\u2082",font=font(int(58*(1-q*.5))),fill=(150,220,255),anchor="mm")
    elif i==1:
        im=sky((20,50,110),(90,160,220)); d=ImageDraw.Draw(im); face(d,cx,900,220+14*p,True)
        d.text((cx,1190),str(min(5,int(p*6)))+"s",font=font(110),fill=(255,255,255),anchor="mm",stroke_width=7,stroke_fill=(0,0,0))
    elif i==2:
        im=sky((12,20,50),(50,90,150)); d=ImageDraw.Draw(im); d.pieslice([230,720,850,1340],180,360,fill=(240,240,245))
        for n in range(11):
            a=math.pi+n*math.pi/10; d.line([cx+250*math.cos(a),1030+250*math.sin(a),cx+295*math.cos(a),1030+295*math.sin(a)],fill=(30,30,40),width=10)
        v=1-.21*min(1,p*1.8); a=math.pi+v*math.pi*.85; d.line([cx,1030,cx+240*math.cos(a),1030+240*math.sin(a)],fill=(220,40,40),width=20); d.ellipse([cx-34,996,cx+34,1064],fill=(30,30,40))
        d.text((cx,1130),str(int(v*100+.5))+"%",font=font(96),fill=(255,255,255),anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    elif i==3:
        im=sky((8,12,40),(120,180,230)); mountains(im,.8); d=ImageDraw.Draw(im); face(d,cx,1080-330*min(1,p*1.3),150)
        y=1080-330*min(1,p*1.3)
        for sx in (-1,1):
            for n in range(3):
                q=(tm*1.3+n/3)%1; R_=40+q*110; x=cx+sx*165; d.arc([x-R_,y-R_,x+R_,y+R_],*((-50,50) if sx>0 else (130,230)),fill=(255,214,10),width=12)
        d.text((cx,1180),"+2,000 m",font=font(80),fill=(255,255,255),anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    elif i==4:
        im=sky((10,12,26),(40,30,40)); d=ImageDraw.Draw(im); a=max(0,1-max(0,p-.45)*3)
        glow(im,cx,1000,460,(255,120,30),.55*a); d=ImageDraw.Draw(im)
        for x0,s in [(260,150),(540,250),(820,170)]:
            d.line([x0-110,1140,x0+110,1180],fill=(90,55,35),width=44); d.line([x0-110,1180,x0+110,1140],fill=(110,70,45),width=44)
            fire(d,x0,1150,s,tm+x0,a)
            if a<.7:
                for n in range(5):
                    q=(tm*.5+n/5)%1; r_=18+40*q; yy=1100-q*380; xx=x0+math.sin(q*6+n)*30; g=int(130-80*q); d.ellipse([xx-r_,yy-r_,xx+r_,yy+r_],fill=(g,g,g+8))
    elif i==5:
        im=sky((60,110,190),(190,210,235)); d=ImageDraw.Draw(im); slow=1-math.exp(-3*p)
        plane(d,150+450*slow,640+170*max(0,p-.4)); d.rectangle([0,1150,W,H],fill=(45,45,52))
        for n in range(8): d.rectangle([n*160,1200,n*160+80,1215],fill=(230,230,230))
        car(d,120+380*slow,1100)
        for x,y in [(250+450*slow,840),(720,1000)]:
            if p>.35: d.text((x,y),"STALL",font=font(70),fill=(220,30,30),anchor="mm",stroke_width=6,stroke_fill=(255,255,255))
    elif i==6:
        im=BG.copy(); flare(im,120,640,90); a=max(0,1-p*1.7)
        earth(im,660,950,250,.4,spin=tm*.3); o=Image.new("RGBA",(W,H)); g=ImageDraw.Draw(o)
        g.ellipse([360,650,960,1250],outline=(90,230,210,int(230*a)),width=34); im.paste(o,(0,0),o); d=ImageDraw.Draw(im)
        for n in range(7):
            q=(tm*.8+n/7)%1; x=190+q*320; y=670+q*200+n*22-60; d.line([x,y,x+70,y+42],fill=(200,120,255),width=11)
        d.text((900,1180),"UV",font=font(90),fill=(200,120,255),anchor="mm",stroke_width=6,stroke_fill=(0,0,0))
    elif i in (7,8):
        im=sky((40,80,150),(230,170,120)); mountains(im,.6); d=ImageDraw.Draw(im)
        dam(d,int(math.sin(tm*40)*14) if i==7 else 0)
        if i==7: d.text((cx,900),"?",font=font(int(260+40*math.sin(tm*5))),fill=(255,214,10),anchor="mm",stroke_width=10,stroke_fill=(0,0,0))
        else:
            q=min(1,p*4); r_=int(140*(1.6-.6*q)); d.line([cx-r_,950,cx-r_*.3,950+r_*.7,cx+r_,950-r_*.7],fill=(40,210,90),width=50,joint="curve")
    elif i==9:
        im=BG.copy(); earth(im,cx,cy,270,.4,spin=tm*.35); d=ImageDraw.Draw(im); rr=random.Random(7)
        for n in range(22):
            a=rr.random()*math.tau; R_=520-230*min(1,p*1.4)+rr.random()*40; d.text((cx+R_*math.cos(a),cy+R_*math.sin(a)),"O\u2082",font=font(52),fill=(150,220,255),anchor="mm")
    elif i==10:
        im=sky((20,50,110),(90,160,220)); d=ImageDraw.Draw(im); face(d,cx,920,220+20*p)
        d.text((830,660),"?",font=font(220),fill=(255,214,10),anchor="mm",stroke_width=9,stroke_fill=(0,0,0))
    else:
        im=BG.copy(); earth(im,cx,cy,260+20*p,.4,spin=tm*.3)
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
    for n in range(12):
        a_=starts[n]; b_=(starts+[END])[n+1]
        sheet.paste(frame(a_+(b_-a_)*.7).resize((540,960)),((n%4)*540,(n//4)*960))
    sheet.save("m2.jpg");sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","tmp.mp4"],stdin=subprocess.PIPE)
for n in range(int(END*FPS)): p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp.mp4","silent.mp4")
