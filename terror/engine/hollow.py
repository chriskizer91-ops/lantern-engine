"""places taken out of his pages, packed small: the Honeysuckle Hollow and the Honeysuckle Tower.
   python3 engine/hollow.py unpack          both, into places/ready (about 280 MB).   unpack hollow / unpack tower: one of them
   python3 engine/hollow.py pack FOLDER NAME    FOLDER is what tools/hollow_from_page.mjs took out of a page"""
import sys,os,json,numpy as np,cv2,io,lzma
HERE=os.path.dirname(os.path.abspath(__file__))+'/..';PK=HERE+'/places/packed/';RD=HERE+'/places/ready/'
def pack(d,name='hollow'):
    PK=HERE+'/places/packed/'+name;os.makedirs(PK,exist_ok=True);J=json.load(open(d+'/scene.json'));json.dump(J,open(PK+'/scene.json','w'));out={}
    for o in J['objs']:
        i=o['id'];rd=lambda e,k:np.fromfile(f'{d}/m{i}.{e}',np.float32).reshape(-1,k)
        v=rd('3p',3);lo=v.min(0);sz=(v.max(0)-lo)+1e-9;out[f'{i}p']=np.round((v-lo)/sz*65535).astype(np.uint16);out[f'{i}b']=np.r_[lo,sz].astype(np.float32)
        if o['has']['n']:n=rd('3n',3);out[f'{i}n']=np.round(np.clip(n,-1,1)*127).astype(np.int8)
        if o['has']['c']:out[f'{i}c']=rd('3c',3).astype(np.float16)
        if o['has']['u']:u=rd('2u',2);a=u.min(0);z=(u.max(0)-a)+1e-9;out[f'{i}u']=np.round((u-a)/z*65535).astype(np.uint16);out[f'{i}w']=np.r_[a,z].astype(np.float32)
        f=np.fromfile(f'{d}/m{i}.i',np.uint32).astype(np.int32);out[f'{i}i']=np.diff(f,prepend=0)
        if o['inst']:out[f'{i}m']=np.fromfile(f'{d}/m{i}.im',np.float32)
        if os.path.exists(f'{d}/m{i}.ic'):out[f'{i}t']=np.fromfile(f'{d}/m{i}.ic',np.float32)
    # each kind of number together, so it squeezes well; pieces under 40 MB
    for e in 'pncuibwmt':
        A={k:v for k,v in out.items() if k[-1]==e}
        if A:
            b=io.BytesIO();np.savez(b,**{k:(v.T.copy() if v.ndim==2 else v) for k,v in A.items()});open(f'{PK}/{e}.npz.xz','wb').write(lzma.compress(b.getvalue(),preset=6))
    k=0
    while os.path.exists(f'{d}/t{k}.png'):cv2.imwrite(f'{PK}/t{k}.webp',cv2.imread(f'{d}/t{k}.png',-1),[cv2.IMWRITE_WEBP_QUALITY,101 if name=='hollow' and k in(4,13) else 95]);k+=1
def unpack(name='hollow'):
    PK=HERE+'/places/packed/'+name;rd=os.environ.get('INTO',RD+name)
    if os.path.exists(rd+'/scene.json'):return rd
    os.makedirs(rd,exist_ok=True);J=json.load(open(PK+'/scene.json'));out={}
    for e in 'pncuibwmt':
        f=f'{PK}/{e}.npz.xz'
        if os.path.exists(f):z=np.load(io.BytesIO(lzma.decompress(open(f,'rb').read())));out.update({k:(z[k].T if z[k].ndim==2 else z[k]) for k in z.files})
    for o in J['objs']:
        i=o['id'];wr=lambda e,a:np.ascontiguousarray(a,np.float32).tofile(f'{rd}/m{i}.{e}');b=out[f'{i}b'];wr('3p',out[f'{i}p']/65535.*b[3:]+b[:3])
        if f'{i}n' in out:n=out[f'{i}n']/127.;wr('3n',n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9))
        if f'{i}c' in out:wr('3c',out[f'{i}c'])
        if f'{i}u' in out:w=out[f'{i}w'];wr('2u',out[f'{i}u']/65535.*w[2:]+w[:2])
        np.cumsum(out[f'{i}i'],dtype=np.int64).astype(np.uint32).tofile(f'{rd}/m{i}.i')
        if o['inst']:out[f'{i}m'].astype(np.float32).tofile(f'{rd}/m{i}.im')
        if f'{i}t' in out:out[f'{i}t'].astype(np.float32).tofile(f'{rd}/m{i}.ic')
    k=0
    while os.path.exists(f'{PK}/t{k}.webp'):cv2.imwrite(f'{rd}/t{k}.png',cv2.imread(f'{PK}/t{k}.webp',-1),[cv2.IMWRITE_PNG_COMPRESSION,1]);k+=1
    json.dump(J,open(rd+'/scene.json','w'));return rd
if __name__=='__main__':
    if sys.argv[1]=='pack':pack(*sys.argv[2:4])
    else:[print(unpack(n)) for n in(sys.argv[2:] or ['hollow','tower'])]
