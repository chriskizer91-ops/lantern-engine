"""real photographs to look at (iNaturalist), never used in the film.  python3 ref.py "Actias luna" 60 page -> sheets in data/moth/ref"""
import sys,requests,cv2,numpy as np,concurrent.futures as cf,json
D='/home/user/lantern-engine/one_drop/data/moth/ref/';S=requests.Session();S.headers['User-Agent']='film-stills-script'
q=sys.argv[1];n=int(sys.argv[2]);pg=int(sys.argv[3]) if len(sys.argv)>3 else 1
t=S.get('https://api.inaturalist.org/v1/taxa',params=dict(q=q,per_page=1),timeout=30).json()['results'][0]['id']
r=S.get('https://api.inaturalist.org/v1/observations',params=dict(taxon_id=t,photos='true',order_by='votes',per_page=n,page=pg,term_id=1,term_value_id=2),timeout=90).json()['results']
P=[p['url'] for o in r for p in o['photos'][:6]];print(len(P))
def g(u):
    try:return cv2.imdecode(np.frombuffer(S.get(u.replace('square','small'),timeout=60).content,np.uint8),1)
    except Exception as e:return None
I=list(cf.ThreadPoolExecutor(12).map(g,P));k=q.replace(' ','_')+f'_{pg}';json.dump(P,open(D+k+'.json','w'))
T=[]
for i,a in enumerate(I):
    b=np.zeros((150,200,3),np.uint8)
    if a is not None:
        s=min(200/a.shape[1],150/a.shape[0]);a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);b[:a.shape[0],:a.shape[1]]=a
    cv2.putText(b,str(i),(2,147),0,.5,(0,255,255),1);T.append(b)
for s in range(0,len(T),80):
    L=T[s:s+80];L+=[np.zeros((150,200,3),np.uint8)]*(-len(L)%10);cv2.imwrite(D+f'{k}_s{s//80}.jpg',np.vstack([np.hstack(L[i:i+10]) for i in range(0,len(L),10)]));print(D+f'{k}_s{s//80}.jpg')
