import sys
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1];cols=int(sys.argv[2]);w=int(sys.argv[3]);fs=sys.argv[4:]
ims=[]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
for f in fs:
    im=Image.open(f).convert('RGB');full=im.size
    im=im.resize((w,round(w*im.height/im.width)),Image.LANCZOS)
    c=Image.new('RGB',(w,im.height+24),(0,0,0));c.paste(im,(0,24));ImageDraw.Draw(c).text((4,1),f.split('/')[-1]+'  %dx%d'%full,fill=(255,255,0),font=F);ims.append(c)
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=[max(i.height for i in r) for r in rows]
s=Image.new('RGB',(w*cols,sum(H)));y=0
for r,h in zip(rows,H):
    for k,i in enumerate(r):s.paste(i,(k*w,y))
    y+=h
s.save(out,quality=92);print(out,s.size)
