# real confocal photographs of fly nerve cells (Janelia FlyLight, only to LOOK at)
import requests,re,sys,cv2,numpy as np
S=requests.Session();S.headers['User-Agent']='film-stills-script';B='https://janelia-flylight-imagery.s3.amazonaws.com/'
def ls(p,d='/',n=1000):
    t=S.get(B,params={'list-type':2,'prefix':p,'delimiter':d,'max-keys':n},timeout=60).text;return re.findall(r'<Prefix>([^<]+)</Prefix>',t)[1:],re.findall(r'<Key>([^<]+)</Key>',t)
k=[]
for rel in ['Gen1 MCFO/']:
    p,_=ls(rel);print(len(p),p[:3])
    for q in p[5:200:25]:
        _,f=ls(q);f=[x for x in f if x.endswith('mip.png')];print(q,len(f),[x.split('/')[-1] for x in f[:2]]);k+=[x for x in f if '40x' in x or '63x' in x][:1]
I=[]
for x in k[:6]:
    a=cv2.imdecode(np.frombuffer(S.get(B+x,timeout=60).content,np.uint8),1);print(x,a.shape);I.append(cv2.resize(a,(900,int(900*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)[:900])
h=max(i.shape[0] for i in I);I=[np.pad(i,((0,h-i.shape[0]),(0,0),(0,0))) for i in I];
while len(I)%3:I.append(I[0]*0)
cv2.imwrite('flylight.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
