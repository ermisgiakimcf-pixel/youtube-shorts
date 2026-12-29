import math, subprocess, sys, wave, struct
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font=lambda s:ImageFont.truetype(F,s)
S=[ # seconds, bg, accent, kind, headline, detail
 (2.5,(18,16,40),(255,214,10),"q","4 facts that\nsound FAKE","(they're all real)"),
 (4.5,(70,18,60),(255,90,120),"heart","An octopus has\n3 HEARTS","two just pump blood\nthrough the gills"),
 (4.5,(60,40,20),(222,160,90),"cube","Wombats poop\nCUBES","their intestines\nshape them"),
 (4.5,(8,52,66),(90,220,230),"shark","Sharks are older\nthan TREES","by tens of millions\nof years"),
 (4.5,(20,16,50),(255,150,50),"venus","On Venus, a spin\nbeats a YEAR","one turn: 243 Earth days\none orbit: 225"),
 (2.5,(18,16,40),(255,214,10),"q","Which one got\nyou?","comment 1, 2, 3 or 4")]
def icon(d,k,c,cx,cy,t):
    b=1+0.05*math.sin(t*7)
    def heart(x,y,r):
        pts=[(x+r*16*math.sin(a)**3/16, y-r*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16) for a in [i*math.tau/90 for i in range(90)]]
        d.polygon(pts,fill=c)
    if k=="heart":
        for dx,dy,r in [(-240,40,100),(0,-30,160),(240,40,100)]: heart(cx+dx,cy+dy,r*b)
    elif k=="cube":
        s=150*b;o=80
        d.polygon([(cx-s,cy-s+o/2),(cx+s-o,cy-s+o/2),(cx+s-o,cy+s),(cx-s,cy+s)],fill=c)
        d.polygon([(cx-s,cy-s+o/2),(cx-s+o,cy-s-o/2),(cx+s,cy-s-o/2),(cx+s-o,cy-s+o/2)],fill=(245,195,130))
        d.polygon([(cx+s-o,cy-s+o/2),(cx+s,cy-s-o/2),(cx+s,cy+s-o),(cx+s-o,cy+s)],fill=(160,108,55))
    elif k=="shark":
        x=cx+30*math.sin(t*2)
        d.polygon([(x-200,cy+120),(x-20,cy-60),(x+120,cy-190),(x+110,cy-20),(x+210,cy+120)],fill=c)
        for i in range(-4,5):
            d.ellipse([x+i*100-80,cy+90,x+i*100+80,cy+170],fill=(30,110,135))
    elif k=="venus":
        r=190*b;d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c)
        for i,(ox,oy,cr) in enumerate([(-60,-70,45),(70,30,60),(-40,90,30)]):
            d.ellipse([cx+ox-cr,cy+oy-cr,cx+ox+cr,cy+oy+cr],fill=(225,120,35))
        a=t*1.3;d.ellipse([cx+290*math.cos(a)-22,cy+90*math.sin(a)-22,cx+290*math.cos(a)+22,cy+90*math.sin(a)+22],fill=(255,255,255))
    else:
        d.text((cx,cy),"?",font=font(int(380*b)),fill=c,anchor="mm")
def text(d,s,y,size,fill):
    while max(d.textlength(l,font=font(size)) for l in s.split("\n"))>880: size-=2
    d.multiline_text((540,y),s,font=font(size),fill=fill,anchor="mm",align="center",spacing=24)
def frame(i,t,total):
    dur,bg,c,k,head,det=S[i]
    im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
    p=min(1,t/0.25);slide=int((1-p)**3*120)
    if 0<i<5: text(d,f"#{i}",260,90,c)
    text(d,head,520+slide,100,(255,255,255))
    icon(d,k,c,540,960,t)
    if i==0 or t>0.9: text(d,det,1370,60,c)
    d.rectangle([0,0,int(W*total),16],fill=c)
    return im
T=sum(s[0] for s in S)
if sys.argv[1]=="preview":
    sheet=Image.new("RGB",(1620,1920))
    for i in range(6): sheet.paste(frame(i,1.5,.5).resize((540,960)),((i%3)*540,(i//3)*960))
    sheet.save("preview.jpg");sys.exit()
R=44100;a=[0.0]*int(T*R);start=0
for i,s in enumerate(S):
    for n in range(int(.2*R)):
        a[int(start*R)+n]+=0.35*math.sin(math.tau*(660+i*60)*n/R)*math.exp(-n/R*25)
    start+=s[0]
notes=[220,262,330,392]
for n in range(len(a)):
    x=n/R; f=notes[int(x*4)%4]
    a[n]+=0.08*math.sin(math.tau*f*x)*math.exp(-(x*4%1)*4)
with wave.open("a.wav","wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(R)
    w.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in a))
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i","a.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-shortest","tmp.mp4"],stdin=subprocess.PIPE)
start=0
for i,s in enumerate(S):
    for n in range(int(s[0]*FPS)):
        t=n/FPS;p.stdin.write(frame(i,t,(start+t)/T).tobytes())
    start+=s[0]
p.stdin.close()
assert p.wait()==0
import os;os.rename("tmp.mp4","4 facts that sound fake.mp4")
