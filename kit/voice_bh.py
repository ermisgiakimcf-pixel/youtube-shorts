from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json, subprocess
k=Kokoro("/tmp/tts/kokoro-v1.0.onnx","/tmp/tts/voices-v1.0.bin")
S=["What if you fell into a black hole?",
"First, you'd see the stars bend and twist around a perfect circle of darkness.",
"Then gravity would start to pull your feet much harder than your head.",
"You would stretch, thinner and thinner, like spaghetti.",
"To anyone watching from far away, you'd seem to slow down, turn red, and slowly fade out.",
"But for you, time would feel completely normal.",
"And once you cross the edge, called the event horizon, nothing can ever get you out.",
"Not even light.",
"Would you jump in?",
"Follow for more videos like this."]
out=[];words=[];starts=[];t=0
for s in S:
    a,sr=k.create(s,voice="am_michael",speed=0.9,lang="en-us")
    nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-int(.03*sr)):nz[-1]+int(.06*sr)]
    d=len(a)/sr;ws=s.split();wt=[len(w)+2+(4 if w[-1] in ",.?" else 0) for w in ws];c=0;starts.append(round(t,2))
    for w,x in zip(ws,wt):
        words.append([w,round(t+c/sum(wt)*d,2),round(t+(c+x)/sum(wt)*d,2)]);c+=x
    out+=[a,np.zeros(int(.22*sr),a.dtype)];t+=d+.22
sf.write("bh.wav",np.concatenate(out),sr)
json.dump(words,open("words.json","w"));json.dump({"starts":starts,"end":round(t+.5,2)},open("bh.json","w"))
print(t,starts)
