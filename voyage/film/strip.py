# strip.py OUT W COLS DIR a b [step]: pictures a..b of a shot side by side, numbered
import sys
from PIL import Image, ImageDraw
out,W,C,d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6])
st=int(sys.argv[7]) if len(sys.argv)>7 else 1
ns=list(range(a,b+1,st)); H=W*1088//2560
s=Image.new('RGB',(W*C,H*((len(ns)+C-1)//C)))
for i,n in enumerate(ns):
    im=Image.open(f'{d}/{n:05d}.jpg').resize((W,H),Image.LANCZOS); ImageDraw.Draw(im).text((6,4),str(n),fill=(255,255,0))
    s.paste(im,(W*(i%C),H*(i//C)))
s.save(out,quality=90)
