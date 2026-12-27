"""which pictures to draw, the same words as page.js:  python3 shots/ID.py [--W 1920 --H 816 --n 3 --every 1 --from 0 --to 9 --at 0,1.5 --part 0/2 --out out/draft]
   for k,s,file in frames('e2'): …draw second s of the shot (picture k of the film)…; save(file,array)     pictures that exist are skipped"""
import sys,os,json,math,numpy as np
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=json.load(open(HERE+'/clock.json'));KEY=C['key'];FPS=C['fps']
o=dict(W=1920,H=816,n=3,every=1,out='out/draft',part='0/1');_a=sys.argv[1:]
for i in range(0,len(_a)-1,2):o[_a[i].lstrip('-')]=_a[i+1]
W,H,N=int(o['W']),int(o['H']),int(o['n'])
def shot(id):return next(k for k in C['shots'] if k['id']==id)
def frames(id):
    c=shot(id);O=os.path.join(HERE,o['out'],id);os.makedirs(O,exist_ok=True)
    if 'at' in o:P=[round((c['a']+float(s))*FPS) for s in o['at'].split(',')]
    else:P=[f for f in range(c['f0'],c['f1'],int(o['every'])) if float(o.get('from',-1))<=f/FPS-c['a']<float(o.get('to',1e9))]
    i,n=map(int,o['part'].split('/'));P=P[len(P)*i//n:len(P)*(i+1)//n]
    for f in P:
        q=f'{O}/{f:05d}.jpg'
        if not os.path.exists(q):yield f,f/FPS-c['a'],q
def save(file,im):
    from PIL import Image
    im=np.asarray(im);im=im if im.dtype==np.uint8 else (im.clip(0,255)+.5).astype(np.uint8);t=file+f'.{os.getpid()}.tmp';Image.fromarray(im).save(t,'JPEG',quality=95,subsampling=0);os.replace(t,file);print('drew',file,flush=True)
