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
A=[]
for i,(k,h,say) in enumerate(S):
    open("s.txt","w").write(say)
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","flite=textfile=s.txt:voice=slt","-ar",str(R),"-ac","1",f"v{i}.wav"],check=True)
    with wave.open(f"v{i}.wav") as w: A.append(array.array("h",w.readframes(w.getnframes())))
D=[math.ceil((len(a)/R+0.4)*FPS) for a in A]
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
def frame(i,n):
    k,head,say=S[i];t=n/FPS;p=n/D[i]
    im=Image.new("RGB",(W,H),(8,10,32));d=ImageDraw.Draw(im)
    for x,y,s in stars: d.ellipse([x,y,x+s,y+s],fill=(150,160,200))
    d.multiline_text((540,370),head,font=font(96),fill=(255,214,10),anchor="mm",align="center",spacing=24)
    cx,cy=540,900
    if k=="moon":
        r=260+12*math.sin(t*3);moon(d,cx,cy,r)
    elif k=="dark":
        v=max(0,1-p*1.6)
        moon(d,cx,cy,230)
        o=Image.new("RGB",(520,520),(8,10,32));m=Image.new("L",(520,520),0)
        ImageDraw.Draw(m).ellipse([25,25,495,495],fill=int(255*(1-v)*0.93))
        im.paste(o,(cx-260,cy-260),m)
    elif k=="tide":
        amp=110-75*min(1,p*1.5)
        pts=[(x,cy+amp*math.sin(x/110+t*3)) for x in range(0,W+20,20)]
        d.polygon(pts+[(W,1180),(0,1180)],fill=(35,110,200))
    elif k=="tilt": earth(d,cx,cy,230,0.4+0.45*min(1,p*2)*math.sin(t*3))
    else:
        d.ellipse([cx-110,cy-110,cx+110,cy+110],fill=(255,180,40))
        d.ellipse([cx-390,cy-260,cx+390,cy+260],outline=(120,130,180),width=5)
        earth(d,cx+390*math.cos(t*1.6),cy+260*math.sin(t*1.6),65)
    # captions follow the voice, a few words at a time
    w=say.split();g=[" ".join(w[j:j+4]) for j in range(0,len(w),4)]
    total=sum(map(len,g));q=min(.999,t/(len(A[i])/R))*total;acc=0
    for c in g:
        acc+=len(c)
        if acc>q: break
    d.multiline_text((540,1360),"\n".join(wrap(d,c,font(68))),font=font(68),fill=(255,255,255),anchor="mm",align="center",stroke_width=5,stroke_fill=(0,0,0),spacing=20)
    return im
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(1620,1920))
    for i in range(6): sheet.paste(frame(i,int(D[i]*.7)).resize((540,960)),((i%3)*540,(i//3)*960))
    sheet.save("moon.jpg");sys.exit()
audio=array.array("h")
for a,n in zip(A,D): audio+=a; audio+=array.array("h",[0])*(n*R//FPS-len(a))
with wave.open("m.wav","wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes(audio.tobytes())
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i","m.wav","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest","tmp.mp4"],stdin=subprocess.PIPE)
for i in range(6):
    for n in range(D[i]): p.stdin.write(frame(i,n).tobytes())
p.stdin.close();assert p.wait()==0
os.rename("tmp.mp4","What if the Moon vanished.mp4")
print(sum(D)/FPS)
