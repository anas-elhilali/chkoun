#!/bin/bash
# present.sh : contact sheets per clip and the labelled, joined video, from the frames in _work/demo
cd "$(dirname "$0")"; P=/c/Users/anasl/anaconda3/python.exe; mkdir -p sheets
$P - <<'PY'
import os
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor as T
seq=[('idle',120,'Idle'),('look_around',96,'Look around'),('start',17,'Start'),('walk',40,'Walk (approved)'),('stop',36,'Stop'),('turn_left',26,'Turn left'),('turn_right',28,'Turn right'),('caught',84,'Caught')]
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s); D='_work/demo/'; w,h=240,343; top=46; jobs=[]; t=0; label={}
for n,N,name in seq:
    for i in range(t,t+N): label[i]=name
    if n!='walk':
        for v in('front','side'): jobs.append((n,min(N,70) if n=='caught' else N,name,v,t))
    t+=N
def sheet(j):
    n,N,name,v,t0=j; fr=list(range(0,N,3)); c=8; S=Image.new('RGB',(c*w,-(-len(fr)//c)*h+top),(24,38,42)); d=ImageDraw.Draw(S); d.text((12,8),f'Townsperson {name.lower()}, {v} view. Every 3rd frame of {N} at 30 fps',font=F(20),fill=(240,235,220))
    for i,f in enumerate(fr):
        x,y=i%c*w,top+i//c*h; S.paste(Image.open(f'{D}{v}_{t0+f:03d}.png').convert('RGB').resize((w-2,h-2),Image.LANCZOS),(x,y)); d.text((x+7,y+3),str(f),font=F(20),fill=(255,240,200))
    S.save(f'sheets/{n}_{v}.png')
os.makedirs('_work/demo_v',exist_ok=True)
def frame(i):
    I=[Image.open(f'{D}{v}_{i:03d}.png').convert('RGB') for v in('side','front','three')]; a,b=I[0].size; S=Image.new('RGB',(a*3,b+44),(24,38,42)); [S.paste(m,(k*a,44)) for k,m in enumerate(I)]
    ImageDraw.Draw(S).text((14,6),label[i],font=F(24),fill=(255,240,200)); S.save(f'_work/demo_v/{i:03d}.png',compress_level=1)
with T(8) as p: list(p.map(sheet,jobs)); list(p.map(frame,range(t)))
PY
ffmpeg -v error -y -framerate 30 -i _work/demo_v/%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart all_clips_joined.mp4
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv all_clips_joined.mp4; ls sheets
