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
def frame(now):
    i=max(k for k,s0 in enumerate(starts) if now>=s0-.1)
    k,head_,_=S[i];t=max(0,now-starts[i]);D=(starts+[END])[i+1]-starts[i];p=t/D
    im=Image.new("RGB",(W,H),(8,10,32));d=ImageDraw.Draw(im)
    for x,y,s_ in stars: d.ellipse([x,y,x+s_,y+s_],fill=(150,160,200))
    pop=1+.18*max(0,1-t/.2)
    d.multiline_text((540,370),head_,font=font(int(92*pop)) if i<5 else font(84),fill=(255,214,10),anchor="mm",align="center",spacing=24)
    cx,cy=540,900
    if i==0:
        v=max(0,now-T_[6])
        if v<.5:
            r=280*(1-v/.5);sh=14*math.sin(now*40) if now>1 else 0
            moon(d,cx+sh,cy,max(1,r))
        else:
            d.text((cx,cy),"?",font=font(420),fill=(255,255,255),anchor="mm")
        if .0<v<.6:
            rr=100+v*900;d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=(255,255,255),width=14)
    elif k=="dark":
        moon(d,cx,cy,230)
        o=Image.new("RGB",(520,520),(8,10,32));m=Image.new("L",(520,520),0)
        ImageDraw.Draw(m).ellipse([25,25,495,495],fill=int(237*min(1,p*1.6)))
        im.paste(o,(cx-260,cy-260),m)
    elif k=="tide":
        amp=110-75*min(1,p*1.5)
        d.polygon([(x,cy+amp*math.sin(x/110+t*3)) for x in range(0,W+20,20)]+[(W,1180),(0,1180)],fill=(35,110,200))
    elif k=="tilt": earth(d,cx,cy,230,0.4+0.45*min(1,p*2)*math.sin(t*3))
    elif k=="orbit":
        d.ellipse([cx-110,cy-110,cx+110,cy+110],fill=(255,180,40))
        d.ellipse([cx-390,cy-260,cx+390,cy+260],outline=(120,130,180),width=5)
        earth(d,cx+390*math.cos(t*1.6),cy+260*math.sin(t*1.6),65)
    else: moon(d,cx,cy,260+12*math.sin(t*3))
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
