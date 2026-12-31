"""downloads and listings for the Earth and Moon stills. files land in data/earthscene"""
import sys,os,re,requests
D='/home/user/lantern-engine/one_drop/data/earthscene';os.makedirs(D,exist_ok=True)
S=requests.Session();S.headers['User-Agent']='film-stills-script'
def ls(bucket,prefix,delim=None):
    o=[];tok=None
    while 1:
        p={'list-type':2,'prefix':prefix}
        if delim:p['delimiter']=delim
        if tok:p['continuation-token']=tok
        t=S.get(f'https://{bucket}.s3.amazonaws.com/',params=p,timeout=60).text
        o+=[(k,int(z)) for k,z in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',t)]+[(k,0) for k in re.findall(r'<CommonPrefixes><Prefix>([^<]+)',t)]
        m=re.search(r'<NextContinuationToken>([^<]+)',t)
        if not m:return o
        tok=m[1]
def get(u,p=None):
    p=p or f"{D}/{u.split('/')[-1]}"
    if not os.path.exists(p):
        with S.get(u,stream=True,timeout=600) as r:
            r.raise_for_status()
            with open(p+'.part','wb') as f:
                for c in r.iter_content(1<<20):f.write(c)
        os.replace(p+'.part',p)
    return p
if __name__=='__main__':
    for u in sys.argv[1:]:print(get(u))
