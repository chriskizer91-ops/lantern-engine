"""which polar-satellite pieces saw the Arctic around 11:15 UTC on 7 July 2026? reads only the headers (range requests)"""
import io,json,h5py,re,sys
from concurrent.futures import ThreadPoolExecutor
from get import *
class RF(io.RawIOBase):
    def __init__(s,u,size):s.u,s.n,s.p,s.c=u,size,0,{}
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def blk(s,i,B=1<<18):
        if i not in s.c:s.c[i]=requests.get(s.u,headers={'User-Agent':'film-stills-script','Range':f'bytes={i*B}-{min(s.n,(i+1)*B)-1}'},timeout=60).content
        return s.c[i]
    def readinto(s,b):
        B=1<<18;n=min(len(b),s.n-s.p);o=0
        while o<n:
            i,r=divmod(s.p,B);q=s.blk(i)[r:r+n-o];b[o:o+len(q)]=q;o+=len(q);s.p+=len(q)
        return n
def head(k):
    b,key,z=k;u=f'https://{b}.s3.amazonaws.com/{key}'
    try:
        f=h5py.File(RF(u,z),'r');g=f['Data_Products/VIIRS-DNB-GEO/VIIRS-DNB-GEO_Gran_0'].attrs;q=lambda n:float(g[n].ravel()[0]);return dict(b=b,key=key,size=z,t=re.search(r't(\d{7})',key)[1],n=q('North_Bounding_Coordinate'),s=q('South_Bounding_Coordinate'),e=q('East_Bounding_Coordinate'),w=q('West_Bounding_Coordinate'),glat=[float(x) for x in g['G-Ring_Latitude'].ravel()],glon=[float(x) for x in g['G-Ring_Longitude'].ravel()],day=str(g['N_Day_Night_Flag'].ravel()[0]) if 'N_Day_Night_Flag' in g else '')
    except Exception as e:return dict(key=key,err=str(e))
L=[]
for sat in('n20','n21','snpp'):
    b=f'noaa-nesdis-{sat}-pds'
    for k,z in ls(b,'VIIRS-DNB-GEO/2026/07/07/'):
        t=re.search(r'_t(\d{4})',k)[1]
        if '0940'<=t<='1330':L.append((b,k,z))
print(len(L))
with ThreadPoolExecutor(8) as P:R=list(P.map(head,L))
json.dump(R,open(D+'/viirs_geo.json','w'))
for r in R:
    if 'err' in r:print(r['key'][-60:],r['err'][:60])
    elif r['n']>62:print(r['b'][13:16],r['t'][:4],f"{r['s']:.0f}..{r['n']:.0f} {r['w']:.0f}..{r['e']:.0f}",r['size']//1000000)
