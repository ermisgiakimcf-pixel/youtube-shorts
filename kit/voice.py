from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json, subprocess
k=Kokoro("/tmp/tts/kokoro-v1.0.onnx","/tmp/tts/voices-v1.0.bin")
S=["What if oxygen vanished for five seconds?",
"Don't worry about breathing. You can easily hold your breath that long.",
"But the air would suddenly lose a fifth of its pressure.",
"Your ears would pop hard, like shooting two kilometers up into the sky in an instant.",
"Every fire on Earth would go out.",
"Car engines would choke, and jet engines would flame out.",
"The ozone layer is made of oxygen, so our sun shield would disappear too.",
"And those videos saying buildings would crumble?",
"That's a myth. The oxygen in concrete is locked inside it.",
"Then, everything comes back.",
"Would you even notice?",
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
