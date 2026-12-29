import math, random, wave, array, subprocess, os
R=48000; N=int((29.4/1.1)*R); b=[0.0]*N; random.seed(3)
def add(t,dur,fn,amp):
    s=int(t*R)
    for n in range(int(dur*R)):
        if 0<=s+n<N: b[s+n]+=amp*fn(n/R,n/R/dur)
def whoosh(t):
    st=[0.0]
    def f(x,p):
        k=0.02+0.12*math.sin(math.pi*p)
        st[0]+=k*(random.uniform(-1,1)-st[0]); return st[0]*math.sin(math.pi*p)**2
    add(t-.25,.55,f,0.22)
def chime(t,freq): add(t,1.0,lambda x,p:(math.sin(math.tau*freq*x)+.4*math.sin(math.tau*freq*2*x))*math.exp(-x*5),0.045)
for s,fr in zip([2.88,5.92,8.4,12.16,15.6,19.76,22.0,26.32],[659,440,523,587,784,523,659,880]):
    whoosh(s/1.1); chime(s/1.1,fr)
v=1.04/1.1
add(v,.9,lambda x,p:math.sin(math.tau*(520*x-260*x*x))*math.exp(-x*3.5),0.13)
whoosh(v+.2)
for n in range(N):  # quiet space pad
    x=n/R; fade=min(1,x/1.5,(N/R-x)/1.5)
    b[n]+=0.012*fade*(math.sin(math.tau*110*x)+math.sin(math.tau*164.8*x)+.6*math.sin(math.tau*220.5*x))*(.8+.2*math.sin(x*.9))
with wave.open("fx.wav","wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(R)
    w.writeframes(array.array("h",[int(max(-1,min(1,v))*32767) for v in b]).tobytes())
f="What if the Sun vanished.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-i",f,"-i","fx.wav","-filter_complex","[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","tmp.mp4"],check=True)
os.rename("tmp.mp4",f)
