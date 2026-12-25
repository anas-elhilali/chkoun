"""raw/*.wav -> game/audio. Trims, levels, splits footsteps, makes seamless loops."""
import numpy as np, subprocess, sys, wave
from pathlib import Path
R=44100
here=Path(__file__).parent; raw=here/"raw"; out=here.parent/"harbour/game/audio"; out.mkdir(exist_ok=True)
# name: (loudness of the loudest 50 ms in dB, longest length in s)
FX=dict(ui_click=(-24,.35),parcel_pickup=(-20,1.2),parcel_deliver=(-18,2.2),shot=(-9,1.8),gun_drop=(-16,1.6),gun_pickup=(-20,.8),
 body_fall=(-16,.9),whistle=(-17,1.0),counter=(-21,1.2),spice_puff=(-19,1.6),clothes=(-21,1.0),cheer=(-19,4.0),gasp=(-20,1.8),
 heart_lost=(-18,1.4),guard_sting=(-15,2.0),round_win=(-15,4.5),round_lose=(-17,3.6))
BEDS=dict(ambience_market=(-30,3),ambience_sea=(-31,3),music_menu=(-22,4),music_round=(-24,4))
def read(p,ch):
    b=subprocess.run(["ffmpeg","-v","error","-i",str(p),"-f","f32le","-ac",str(ch),"-ar",str(R),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,"<f4").reshape(-1,ch).astype(float)
def env(x,ms=5):
    n=int(R*ms/1000); m=np.abs(x).max(1); k=len(m)//n
    return m[:k*n].reshape(k,n).max(1),n
def db(v):return 20*np.log10(max(v,1e-9))
def loud(x,ms=50):
    n=int(R*ms/1000); k=max(1,len(x)//n)
    return db(np.sqrt((x[:k*n]**2).reshape(k,-1).mean(1)).max()) if len(x)>=n else db(np.sqrt((x**2).mean()))
def fade(x,a,b):
    a=int(a*R);b=min(int(b*R),len(x)); x=x.copy()
    x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]**1.5
    return x
def soft(x,top=.89):
    # only peaks above the knee are rounded off
    k=.7*top; a=np.abs(x); y=np.where(a>k,k+(top-k)*np.tanh((a-k)/(top-k)),a); return np.sign(x)*y
def write(n,x):
    with wave.open(str(out/(n+".wav")),"wb") as w:
        w.setnchannels(x.shape[1]);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes())
def trim(x,floor=-42):
    e,n=env(x); on=np.where(e>e.max()*10**(floor/20))[0]
    return x[max(0,on[0]*n-int(.004*R)):(on[-1]+1)*n]
def report(n,x,note=""):
    print(f"{n:16s} {len(x)/R:6.2f}s  peak {db(np.abs(x).max()):6.1f}  loudest50ms {loud(x):6.1f}  avg {db(np.sqrt((x**2).mean())):6.1f} {note}")
def calm(x,over=8):
    # sudden bangs in a background track are pulled down to a little above its usual level
    h=int(.02*R); k=len(x)//h; r=np.sqrt((x[:k*h]**2).reshape(k,-1).mean(1))+1e-9
    top=np.median(r)*10**(over/20); g=np.minimum(1,top/r)
    g=np.array([g[max(0,i-3):i+6].min() for i in range(k)]); g=np.convolve(np.pad(g,4,mode="edge"),np.ones(9)/9,"valid")
    return x*np.interp(np.arange(len(x)),np.arange(k)*h+h/2,g)[:,None]
def crack(x):
    # the generated shot is nearly all low boom: thin that out and add a short snap with a wall echo
    f=np.fft.rfft(x[:,0]); q=np.fft.rfftfreq(len(x),1/R); f*=.35+.65*np.clip((q-60)/240,0,1); low=np.fft.irfft(f,len(x)); low/=np.abs(low).max()
    rng=np.random.default_rng(3); t=np.arange(len(x))/R; z=np.convolve(rng.normal(size=len(x)),[.5,.3,-.2,-.1],"same"); z/=np.abs(z).max()
    hit=z*np.exp(-t*38)
    for d,a in [(.085,.16),(.15,.10),(.24,.05)]:
        j=int(d*R); hit[j:]+=a*(z*np.exp(-t*16))[:-j]
    return (low*.6+hit*.9)[:,None]
missing=[]
for n,(want,limit) in FX.items():
    p=raw/(n+".wav")
    if not p.exists():missing.append(n);continue
    x=read(p,1); x=x-x.mean()
    if np.abs(x).max()<.003:missing.append(n+" (silent)");continue
    x=trim(x)[:int(limit*R)]
    if n=="shot":x=crack(x)
    x=fade(x,.002,min(.25,len(x)/R*.35))
    x=soft(x*10**((want-loud(x))/20)); write(n,x); report(n,x)
p=raw/"steps_stone.wav"
if p.exists():
    x=read(p,1); x=x-x.mean(); e,n=env(x); found=[]; i=0
    order=np.argsort(-e)
    for j in order:
        if e[j]<e.max()*.28:break
        if all(abs(j-f)*n/R>.26 for f in found):found.append(int(j))
    found.sort(); k=0
    for f in found:
        a=max(0,f*n-int(.03*R)); y=x[a:a+int(.26*R)]
        if len(y)<int(.2*R) or k>=8:continue
        y=fade(y,.004,.1); y=soft(y*10**((-20-loud(y))/20)); write("step" if k==0 else f"step_{k}",y); report(f"step {k}",y); k+=1
    if k<3:missing.append("steps (only %d found)"%k)
else:missing.append("steps_stone")
for n,(want,cross) in BEDS.items():
    p=raw/(n+".wav")
    if not p.exists():missing.append(n);continue
    x=trim(read(p,2),-50)
    # generated tracks often fade in/out: cut to the steady part before looping
    s=int(R*.5); k=len(x)//s; r=np.sqrt((x[:k*s]**2).reshape(k,-1).mean(1)); ok=np.where(r>np.median(r)*.45)[0]
    x=x[ok[0]*s:(ok[-1]+1)*s]; c=int(cross*R)
    note=""
    if n.startswith("amb"):x=calm(x)
    if n.startswith("music"):
        # find the loop length where the end best matches the start, so the beat carries over
        h=441; m=np.abs(x).mean(1); m=m[:len(m)//h*h].reshape(-1,h).mean(1); o=np.maximum(np.diff(m,prepend=m[0]),0)
        w=400; head=o[:w]-o[:w].mean(); best=(-9,0)
        for q in range(int(len(o)*.5),len(o)-w):
            t=o[q:q+w]-o[q:q+w].mean(); v=(head@t)/(np.linalg.norm(head)*np.linalg.norm(t)+1e-9)
            if v>best[0]:best=(v,q)
        L=best[1]*h; note=f"loop match {best[0]:.2f}"
    else:L=len(x)-c
    c=min(c,len(x)-L); t=np.linspace(0,np.pi/2,c)[:,None]
    y=x[:L].copy(); y[:c]=x[:c]*np.sin(t)+x[L:L+c]*np.cos(t)
    y=soft(y*10**((want-db(np.sqrt((y**2).mean())))/20)); write(n,y); report(n,y,note)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(out/(n+".wav")),"-c:a","libvorbis","-q:a","5",str(out/(n+".ogg"))],check=True); (out/(n+".wav")).unlink()
print("MISSING",missing)
