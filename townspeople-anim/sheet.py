import sys,glob,os
from PIL import Image,ImageDraw,ImageFont
src,view,out,step,title=sys.argv[1:6]; fs=sorted(glob.glob(os.path.join(src,view+'_*.png'))); w=int(sys.argv[6]) if len(sys.argv)>6 else 300
ims=[Image.open(f).convert('RGB') for f in fs]; h=round(ims[0].height*w/ims[0].width); cols=7; rows=-(-len(ims)//cols); top=44
S=Image.new('RGB',(cols*w,rows*h+top),(24,38,42)); d=ImageDraw.Draw(S); F=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s)
d.text((12,8),title,font=F(20),fill=(240,235,220))
for i,m in enumerate(ims):
    x,y=i%cols*w,top+i//cols*h; S.paste(m.resize((w-2,h-2),Image.LANCZOS),(x,y)); d.text((x+8,y+4),str(round(i*float(step))),font=F(22),fill=(255,240,200))
S.save(out)
