"""one picture of the whole film: a frame of every shot, its time, and a few plain words.   OUT=folder python3 overview.py out.jpg [columns]
   the frame is the one in BEST (seconds), or the middle of the shot. the words are the first line of the shot's docstring, or WORDS."""
from film import *
from PIL import Image,ImageDraw,ImageFont
try:from words import BEST,WORDS
except ImportError:BEST,WORDS={},{}
def make(out,cols=4,w=480):
    L=shots();h=round(w*9/16);cap=62;pad=10;rows=math.ceil(len(L)/cols);S=Image.new('RGB',(cols*(w+pad)+pad,rows*(h+cap+pad)+pad+70),(16,15,18));d=ImageDraw.Draw(S);fd='/home/user/lantern-engine/data/fonts/';ff=[f'{r}/{f}' for r,_,fs in os.walk(fd) for f in fs if f.lower().endswith(('ttf','otf'))] if os.path.exists(fd) else [];n=ROOT+'/fonts/cg600.ttf';F=lambda z:ImageFont.truetype(n if os.path.exists(n) else ff[0],z);d.text((pad+4,16),'8-BIT EVASION   ·   every shot, in order',font=F(34),fill=(240,236,228));miss=0
    for i,s in enumerate(L):
        x=pad+(i%cols)*(w+pad);y=70+pad+(i//cols)*(h+cap+pad);t=BEST.get(s.name,(s.a+s.b)/2);k=round(t*FPS);g=[f'{OUT}/{s.name}/{j:05d}.jpg' for j in(k,k-1,k+1,k-2,k+2)];g=[q for q in g if os.path.exists(q)]
        if g:S.paste(Image.open(g[0]).convert('RGB').resize((w,h),Image.LANCZOS),(x,y))
        else:miss+=1
        q_=round(s.a,1);m=f'{int(q_//60)}:{q_%60:04.1f}';d.text((x+4,y+h+4),m,font=F(20),fill=(255,150,130));wd=WORDS.get(s.name) or (s.__doc__ or '').strip().split('. ')[0].split('\n')[0];f=F(20);X=x+70;Y=y+h+4;line=''
        for q in wd.split():
            if d.textlength(line+' '+q,font=f)>w-(X-x)-6:
                d.text((X,Y),line,font=f,fill=(222,218,210));line='';Y+=26
                if Y>y+h+cap-14:break
            line=(line+' '+q).strip()
        else:d.text((X,Y),line,font=f,fill=(222,218,210))
    S.save(out,quality=88);print(out,S.size,len(L),'shots, missing',miss)
if __name__=='__main__':make(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 4)
