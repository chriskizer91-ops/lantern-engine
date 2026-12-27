"""The film's skies, small enough for a phone. They are made already and lie in skies/; to make them again (needs numpy, Pillow and a C compiler, a quarter of an hour):
   python3 drive/sky/make.py stars moon day-10 day-7 day-4.5 day-2 day0.7 day4 day12plain day35plain day78plain dusk ember blue --small --game ;  python3 drive/salt-pan/pack.py
Every sky of out/skies/game becomes a picture of 2048x512 whose colours are written as logarithms (skies/<name>.webp), and skies/light.json holds what it takes to read them back and the
light that belongs to each (sun, sky, fog, exposure), as the film uses it. Reading one dot:   c = exp2(lo + px/255*(hi-lo))   for red, green and blue apart.
Picture layout: x is the direction all round, the middle column looks at the sun; y runs from the horizon (row 0) to straight up, elevation = (y/512)^2 * 90 degrees.
How much of the stars shows through the clouds is a grey picture of its own: gap-stars.webp, gap-moon.webp.
The far land (a volcano and low islands, as in the film) is not in the skies, because the skies turn with the sun: land.webp is the lowest 5 degrees all round, 2048x120, the same two
rules for x and y. Red: how much of the dot is land. Green: how much of the land's own colour comes through the haze (the rest is the sky's colour at the horizon). Blue: how much light its face gets."""
import json,os,sys
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(HERE,'..','..','out','skies','game');OUT=os.path.join(HERE,'skies');W,H=2048,512
NAMES=['stars','moon','day-10','day-7','day-4.5','day-2','day0.7','day4','day12plain','day35plain','day78plain','dusk','ember','blue']
os.makedirs(OUT,exist_ok=True);L={};rng=np.random.default_rng(1);total=0
for n in NAMES:
    J=json.load(open(f'{SRC}/{n}.json'));a=np.fromfile(f'{SRC}/{n}.bin',np.float16).reshape(J['h'],J['w'],4).astype(np.float32);a=a.reshape(H,J['h']//H,W,J['w']//W,4).mean((1,3))
    q=np.log2(np.maximum(a[...,:3],1e-5));lo=np.percentile(q,.02,(0,1));hi=np.percentile(q,99.98,(0,1));u=np.clip((q-lo)/(hi-lo),0,1)*255
    f=f'{OUT}/{n}.webp';Image.fromarray(np.clip(u+rng.random(u.shape),0,255).astype(np.uint8)).save(f,quality=90,method=6);b=np.asarray(Image.open(f).convert('RGB'),np.float32);back=np.exp2(lo+b/255*(hi-lo));e=np.abs(np.log2(back/np.exp2(np.clip(q,lo,hi))))
    if n in('stars','moon'):Image.fromarray((np.clip(a[...,3],0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/gap-{n}.webp',quality=85,method=6)
    L[n]=dict(lo=[round(float(x),4) for x in lo],hi=[round(float(x),4) for x in hi],**{k:v for k,v in J.items() if k not in('w','h','name','spp','marks')});s=os.path.getsize(f);total+=s;print(f'{n:12s} {s/1e3:6.0f} KB   off by {100*(2**float(e.mean())-1):.1f}% on average, {100*(2**float(np.percentile(e,99))-1):.0f}% at worst (99 of 100 dots)')
sys.path.insert(0,os.path.join(HERE,'..','sky'));import make as M
C=M.C=M.build();C.noise_make();T=M.LAND();m=int(np.sqrt(5/90)*H);q=np.zeros((m*2,W*2,5),np.float32);C.range_make(M.P(q),W*2,H*2,m*2,M.P(np.ascontiguousarray(T)),len(T),M.P(M.rgb(0,1,0)));k,t,nl,up=[q[...,i] for i in range(4)]
e=(((np.arange(m*2)+.5)/(H*2))**2*np.pi/2)[:,None];y=np.maximum(np.tan(e)*t+t*t/(2*7325),.01);tau=t/95*.75/y*(1-np.exp(-y/.75))+t/600;b=lambda x:np.clip(x.reshape(m,2,W,2).mean((1,3))*255+.5,0,255).astype(np.uint8)
Image.fromarray(np.dstack([b(k),b(np.exp(-tau)*(k>0)),b(np.clip(up,0,1)*(k>0))])).save(f'{OUT}/land.webp',quality=92,method=6);print('land',m,'rows')
for k,f in (('evening',['dusk','ember','blue','stars']),('morning',['stars','day-10','day-7','day-4.5','day-2','day0.7','day4','day12plain','day35plain','day78plain'])):L['_'+k]=f
json.dump(L,open(f'{OUT}/light.json','w'),indent=1);print(f'{total/1e6:.2f} MB in all')
