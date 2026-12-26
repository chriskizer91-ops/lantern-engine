"""every cut: the last picture before it and the first after it, side by side.   OUT=folder python3 joins.py out_prefix"""
from film import *
from PIL import Image,ImageDraw,ImageFont
def make(pre,cols=3,w=300,per=24):
    L=shots();h=round(w*9/16);F=ImageFont.truetype(HERE+'/../../fonts/cg600.ttf',17);G=lambda s:sorted(os.listdir(f'{OUT}/{s.name}'))
    for p in range(0,len(L)-1,per):
        Q=list(zip(L,L[1:]))[p:p+per];S=Image.new('RGB',(cols*(2*w+16),math.ceil(len(Q)/cols)*(h+28)),(16,15,18));d=ImageDraw.Draw(S)
        for i,(a,b) in enumerate(Q):
            x=(i%cols)*(2*w+16);y=(i//cols)*(h+28)
            for j,(s,g) in enumerate(((a,[q for q in G(a) if q.endswith('.jpg')][-1]),(b,[q for q in G(b) if q.endswith('.jpg')][0]))):S.paste(Image.open(f'{OUT}/{s.name}/{g}').convert('RGB').resize((w,h)),(x+j*(w+2),y))
            d.text((x+2,y+h+2),f'{a.name}  |  {b.a:.2f}  |  {b.name}',font=F,fill=(255,190,120))
        S.save(f'{pre}{p//per}.jpg',quality=84);print(f'{pre}{p//per}.jpg')
if __name__=='__main__':make(sys.argv[1])
