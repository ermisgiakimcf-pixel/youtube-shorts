import math, random, wave, array, subprocess, os
R=48000; N=int((27.8/1.1)*R); b=[0.0]*N; random.seed(3)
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
for s,fr in zip([2.96,7.68,11.68,13.68,15.92,21.28,23.84],[659,587,523,440,392,523,880]):
    whoosh(s/1.1); chime(s/1.1,fr)
whoosh(1.2/1.1+.2)
for n in range(N):  # quiet space pad
    x=n/R; fade=min(1,x/1.5,(N/R-x)/1.5)
    b[n]+=0.012*fade*(math.sin(math.tau*110*x)+math.sin(math.tau*164.8*x)+.6*math.sin(math.tau*220.5*x))*(.8+.2*math.sin(x*.9))
with wave.open("fx.wav","wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(R)
    w.writeframes(array.array("h",[int(max(-1,min(1,v))*32767) for v in b]).tobytes())
import sys
subprocess.run(["ffmpeg","-y","-v","error","-i","silent_big.mp4","-i",sys.argv[1],"-i","fx.wav","-filter_complex","[1:a]atempo=1.1,loudnorm=I=-14:TP=-1.5,aresample=48000,apad[v];[v][2:a]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.9[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","What if the Sun was 10x bigger.mp4"],check=True)
