from kokoro_onnx import Kokoro
import soundfile as sf, subprocess
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
t="What if you fell into a black hole? Your feet would be pulled much harder than your head. You would stretch like spaghetti. Would you jump in?"
for n,v,l in [("A","am_michael","en-us"),("B","am_onyx","en-us"),("C","bm_george","en-gb")]:
    a,sr=k.create(t,voice=v,speed=1.1,lang=l); sf.write("x.wav",a,sr)
    subprocess.run(["ffmpeg","-y","-v","error","-i","x.wav","-af","loudnorm=I=-14:TP=-1.5",f"/home/claude/short/Voice {n}.mp3"],check=True)
    print(n,len(a)/sr)
