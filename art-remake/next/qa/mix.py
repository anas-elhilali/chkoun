import wave,numpy as np,re,sys
w=wave.open("qa/mix.wav");r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),"<i2").reshape(-1,w.getnchannels())/32768;m=x.mean(1);h=r//20
L=lambda a,b:20*np.log10(np.sqrt((m[int(a*r):int(b*r)][: (int((b-a)*r)//h)*h].reshape(-1,h)**2).mean(1))+1e-7)
marks=[(a,float(b)) for a,b in re.findall(r"MARK (\S+) ([\d.]+)",open("qa/mix.txt").read())]
print("peak dB",round(20*np.log10(abs(x).max()+1e-9),1),"length",round(len(x)/r,1))
for (n,a),(_,b) in zip(marks,marks[1:]):
    v=L(a,min(b,len(x)/r));print(f"{n:15s} loudest {v.max():6.1f}  middle {np.median(v):6.1f}")
