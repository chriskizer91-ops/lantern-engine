"""the film laid out flat, for looking at movement: every drawn picture with its second, the shot and the sounds that fall on it.
   OUT=folder python3 sheets.py FROM TO out_prefix [seconds per sheet 2] [every nth drawn picture 1] [columns 6]"""
from film import *
from PIL import Image,ImageDraw,ImageFont
SOUND=[('KICK',KICK),('DEEP',[t for a,b in KNOCK2 for t in(b,)]),('stairs',[t for q in TUMBLE for t in q if t]),('shove',[t for q in SHOVE for t in q]),('run',list(RUNUP)+list(RUNUP2)),('tune',list(TUNE)+list(TUNE2)+list(TUNE3)),('cry',CRY),('yelp',YELP),('VOICE',list(VOICE)+list(VOICE2)),('knock',TAPS),('ticks',RATTLE)]
def make(a,b,pre,per=2.,nth=1,cols=6,w=320):
    every=int(os.environ.get('EVERY','1'))*nth;h=round(w*9/16);F=ImageFont.truetype(HERE+'/../../fonts/cg600.ttf',17);L=shots();o=[];t=a
    while t<b-1e-6:
        e=min(t+per,b);K=[k for k in range(math.ceil(t*FPS),math.ceil(e*FPS)) if k%every==0];rows=max(1,math.ceil(len(K)/cols));S=Image.new('RGB',(cols*(w+4),rows*(h+26)),(16,15,18));d=ImageDraw.Draw(S)
        for i,k in enumerate(K):
            T=k/FPS;s=[s for s in L if s.a*FPS-1e-6<=k<s.b*FPS-1e-6];x=(i%cols)*(w+4);y=(i//cols)*(h+26)
            if not s:continue
            g=[f'{OUT}/{s[0].name}/{j:05d}.jpg' for j in(k,k-1)];g=[q for q in g if os.path.exists(q)]
            if g:S.paste(Image.open(g[0]).convert('RGB').resize((w,h)),(x,y))
            new=k-every<s[0].a*FPS-1e-6;snd=[n for n,Q in SOUND if any(T-1e-6<=q<T+every/FPS-1e-6 for q in Q)];d.text((x+2,y+h+2),f'{T:.2f}'+(' CUT '+s[0].name if new else '')+('  *'+' '.join(snd) if snd else ''),font=F,fill=(255,170,90) if new else (120,220,255) if snd else (190,190,190))
        f=f'{pre}{t:06.2f}.jpg';S.save(f,quality=82);o.append(f);t=e
    return o
if __name__=='__main__':
    q=sys.argv[1:];print('\n'.join(make(float(q[0]),float(q[1]),q[2],*(float(x) if i==0 else int(x) for i,x in enumerate(q[3:])))))
