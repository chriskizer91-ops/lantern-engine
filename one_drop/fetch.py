"""python3 fetch.py scan jacaranda_tree 2k      a free scan from Poly Haven (CC0): Blender file and its pictures → data/scans/<name>/<name>.blend
python3 fetch.py texture bark_willow 4k        its pictures → data/scans/<name>/
python3 fetch.py sky misty_pines 4k            → data/scans/<name>.hdr
python3 fetch.py photos "Lonicera flava" 12    real photographs to LOOK AT (iNaturalist) → data/ref/<name>.jpg, one sheet. never use them in the film: they belong to the people who took them"""
import sys,os,requests,cv2,numpy as np;D=os.path.dirname(os.path.abspath(__file__))+'/data';S=requests.Session();S.headers['User-Agent']='film-stills-script'
def get(u,p):
    if not(os.path.exists(p) and os.path.getsize(p)):
        os.makedirs(os.path.dirname(p),exist_ok=True);r=S.get(u,timeout=300);r.raise_for_status();open(p+'.part','wb').write(r.content);os.replace(p+'.part',p)
    return p
def scan(n,res='2k'):
    j=S.get('https://api.polyhaven.com/files/'+n,timeout=60).json()['blend'];b=j.get(res) or j[sorted(j)[0]];b=b['blend'];p=get(b['url'],f'{D}/scans/{n}/{n}.blend');[get(x['url'],f'{D}/scans/{n}/{k}') for k,x in b.get('include',{}).items()];return p
def texture(n,res='4k'):
    j=S.get('https://api.polyhaven.com/files/'+n,timeout=60).json();o=[]
    for k,q in j.items():
        if k in('blend','gltf','mtlx','usd','fbx') or not isinstance(q,dict):continue
        r=q.get(res) or q.get('2k')
        if r:e='jpg' if 'jpg' in r else 'png' if 'png' in r else None
        if r and e:o.append(get(r[e]['url'],f'{D}/scans/{n}/{k}.{e}'))
    return o
def sky(n,res='4k'):return get(S.get('https://api.polyhaven.com/files/'+n,timeout=60).json()['hdri'][res]['hdr']['url'],f'{D}/scans/{n}.hdr')
def photos(q,n=12,size='large'):
    t=S.get('https://api.inaturalist.org/v1/taxa',params=dict(q=q,per_page=1),timeout=30).json()['results'][0]['id'];r=S.get('https://api.inaturalist.org/v1/observations',params=dict(taxon_id=t,photos='true',quality_grade='research',order_by='votes',per_page=n,photo_license='cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa'),timeout=60).json()['results'];I=[]
    for o in r:
        try:a=cv2.imdecode(np.frombuffer(S.get(o['photos'][0]['url'].replace('square',size),timeout=60).content,np.uint8),1);k=min(640/a.shape[1],480/a.shape[0]);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);b=np.zeros((480,640,3),np.uint8);b[:a.shape[0],:a.shape[1]]=a;I.append(b)
        except Exception as e:print('skip',e)
    while len(I)%3:I.append(np.zeros((480,640,3),np.uint8))
    p=f"{D}/ref/{q.replace(' ','_')}.jpg";os.makedirs(D+'/ref',exist_ok=True);cv2.imwrite(p,np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]));return p
if __name__=='__main__':a=sys.argv[1:];print({'scan':scan,'texture':texture,'sky':sky,'photos':lambda q,n=12:photos(q,int(n))}[a[0]](*a[1:]))
