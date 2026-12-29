s=open("moon3.py").read()
S='''S=[("sun","What if the Sun\\nVANISHED?",""),("wait","You wouldn't know\\nfor 8 MINUTES",""),("black","Total\\nDARKNESS",""),("moon","The Moon goes\\nDARK too",""),("fly","Earth FLIES\\nAWAY",""),("ice","It starts to\\nFREEZE",""),("tree","No more\\nFOOD from plants",""),("vent","But life could\\nSURVIVE here",""),("end","Would YOU survive?","")]
'''
s=S+s[s.index("A=[]") if "A=[]" in s else 0:] if False else s
s=s.replace("def frame(now):",S+'''def flare(im,cx,cy,r,a=1):
    if a<=0: return
    glow(im,cx,cy,r*2.6,(255,130,20),.85*a,inner=r*.8)
    g=Image.new("RGBA",(W,H));d=ImageDraw.Draw(g);d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,205,80,int(255*a)));im.paste(g,(0,0),g)
    glow(im,cx,cy,r*1.15,(255,250,215),.9*a)
def frame(now):''')
a=s.index("    i=max(k for k,s0");b=s.index("    d=ImageDraw.Draw(im)\n    pop=")
body='''    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1)
    k,head_,_=S[i];t=max(0,now-starts[i]);D=(starts+[END])[i+1]-starts[i];p=min(1,t/D)
    im=BG.copy();d=ImageDraw.Draw(im);cx,cy=540,900
    if k=="sun":
        v=max(0,now-T_[4]);f=max(0,1-v/.45)
        if f>0: flare(im,cx,cy,(230+now*12)*f+1,1)
        else: d.text((cx,cy),"?",font=font(420),fill=(255,255,255),anchor="mm")
        if 0<v<.6: glow(im,cx,cy,100+v*800,(255,230,180),1-v/.6)
    elif k=="wait":
        earth(im,cx,cy-60,200,.4,spin=now*.5)
        left=int(500*(1-p));d.text((cx,1200),f"{left//60}:{left%60:02d}",font=font(130),fill=(255,255,255),anchor="mm")
    elif k=="black":
        im=Image.blend(BG,Image.new("RGB",(W,H),(0,0,0)),min(1,p*2.5));d=ImageDraw.Draw(im)
        if p<.3: flare(im,cx,cy,120*(1-p/.3)+1,1-p/.3)
    elif k=="moon":
        dim=min(.93,p*1.3);glow(im,cx,cy,400,(130,150,210),.35*(1-dim),inner=240);moon(im,cx,cy,260,dim)
    elif k=="fly":
        d.ellipse([cx-390,cy-220,cx+390,cy+220],outline=(60,72,110),width=3)
        x=cx-60+p*520;y=cy+220-p*470
        d.line([cx-60,cy+220,x,y],fill=(255,214,10),width=8);earth(im,x,y,95-30*p,.4,spin=now)
    elif k=="ice":
        earth(im,cx,cy-50,250,.4,spin=now*.3)
        fr=min(1,p*1.5);o=Image.new("RGB",(W,H),(190,225,255));m=Image.new("L",(W,H),0);ImageDraw.Draw(m).ellipse([cx-250,cy-300,cx+250,cy+200],fill=int(175*fr));im.paste(o,(0,0),m)
        d=ImageDraw.Draw(im)
        for n in range(90):
            fx=(n*137+now*40*(1+n%3))%W;fy=(n*263+now*160*(1+n%2))%H;d.ellipse([fx,fy,fx+7,fy+7],fill=(225,240,255))
    elif k=="tree":
        mountains(im,.45);d=ImageDraw.Draw(im);rr=__import__("random").Random(4)
        def br(x,y,ang,L,n):
            x2,y2=x+L*math.sin(ang),y-L*math.cos(ang);d.line([x,y,x2,y2],fill=(150,135,125),width=n*5)
            if n>1:
                for q in (-.55,.5): br(x2,y2,ang+q+rr.uniform(-.2,.2),L*.74,n-1)
        br(540,1230,0,190,6)
        for n in range(24):
            lx=300+(n*97)%500;ly=750+(n*59+now*170)%500;d.ellipse([lx,ly,lx+22,ly+12],fill=(150,100,40))
    elif k=="vent":
        yy=np.linspace(0,1,H)[:,None,None];g=(1-yy)*np.array([4,42,66])+yy*np.array([1,6,14])
        im=Image.fromarray(np.broadcast_to(g,(H,W,3)).astype(np.uint8).copy());d=ImageDraw.Draw(im)
        for x,top,w in [(300,900,90),(620,780,120),(850,1020,70)]:
            glow(im,x,top,190,(255,110,30),.75)
            d=ImageDraw.Draw(im);d.polygon([(x-w*.35,top),(x+w*.35,top),(x+w,1270),(x-w,1270)],fill=(34,27,30))
            for n in range(16):
                q=(now*.5+n/16)%1;bx=x+math.sin(n*2+now*2)*50*q;by=top-q*360;r_=4+q*14
                d.ellipse([bx-r_,by-r_,bx+r_,by+r_],outline=(90,150,170),width=3)
        d.rectangle([0,1270,W,H],fill=(14,14,20))
    else:
        earth(im,cx,cy,250,.4,spin=now*.3)
        o=Image.new("L",(W,H),0);ImageDraw.Draw(o).ellipse([cx-245,cy-245,cx+245,cy+245],fill=165);im.paste((2,4,14),(0,0),o)
'''
s=s[:a]+body+s[b:]
s=s.replace("if i<5 else font(84)","if i<8 else font(84)")
# narration timing
c=s.index('W_="');e=s.index("assert len(W_)")
s=s[:c]+'''import json
J=json.load(open("words.json"));W_=[x[0] for x in J];T_=[x[1] for x in J]
'''+s[e:]
s=s.replace("starts=[x/SP for x in (0,3.52,9.92,16,21.92,26.8)]","starts=[x/SP for x in (0,2.88,5.92,8.4,12.16,15.6,19.76,22.0,26.32)]").replace("END=30.6/SP","END=29.4/SP").replace("What if the Moon vanished.mp4","What if the Sun vanished.mp4")
s=s.replace('enumerate([.6,2.3,7,13,18,23,28,30/1.1])','enumerate([.6,4,6.5,10,12.5,16,19.5,23])')
open("sun.py","w").write(s)
x=open("sfx.py").read().replace("27.8*R","(29.4/1.1)*R").replace("[3.52,9.92,16,21.92,26.8],[659,587,523,784,880]","[2.88,5.92,8.4,12.16,15.6,19.76,22.0,26.32],[659,440,523,587,784,523,659,880]").replace("v=2.24/1.1","v=1.04/1.1").replace("What if the Moon vanished.mp4","What if the Sun vanished.mp4")
open("sfxsun.py","w").write(x)
