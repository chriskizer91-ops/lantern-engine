"""opens the game's one page and takes out the village, Io, the paintings and the folk, as plain numbers"""
import re,gzip,base64,json,os,struct,functools,numpy as np,cv2
from paths import *
G=os.path.join(B,'game'); os.makedirs(G,exist_ok=True)
PARTS=('io','P_village','imgs','faces','rules','js')
def unpack():
    if all(os.path.exists(f'{G}/{k}.bin') for k in PARTS): return
    s=open(GAME,encoding='utf8').read()
    for k in PARTS:
        m=re.search(r'<script id="%s"[^>]*>'%k,s); b=s[m.end():s.index('</script>',m.end())]
        try: d=gzip.decompress(base64.b64decode(b))
        except Exception: d=b.encode()
        open(f'{G}/{k}.bin','wb').write(d)
unpack()
b64=lambda s,t: np.frombuffer(base64.b64decode(s),t)
@functools.cache
def village(): return json.load(open(f'{G}/P_village.bin'))
@functools.cache
def pictures(): return {**{k:v for k,v in json.load(open(f'{G}/imgs.bin')).items() if isinstance(v,str) and v.startswith('data:')},**village()['imgs']}
def picture(k):
    a=cv2.imdecode(np.frombuffer(base64.b64decode(pictures()[k].split(',')[1]),np.uint8),-1)
    return cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA) if a.shape[2]==4 else a[:,:,::-1].copy()
def fine(k): return os.path.exists(f'{B}/big/{k}_a.npy')
@functools.cache
def rough(k): a=picture(k); return cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
def big(k): return np.load(f'{B}/big/{k}.npy',mmap_mode='r') if os.path.exists(f'{B}/big/{k}.npy') else rough(k)[:,:,:3]
def bigalpha(k): return np.load(f'{B}/big/{k}_a.npy',mmap_mode='r') if fine(k) else rough(k)[:,:,3]
def ground():
    w=village()['world']; n=w['HN']; return b64(w['h'],'<u2').reshape(n,n)/65535*(w['hmax']-w['hmin'])+w['hmin']
def walls():
    m=village()['world']['mesh']; v=b64(m['v'],np.uint8).reshape(-1,20); f=lambda a,b,t: v[:,a:b].copy().view(t)
    return dict(P=f(0,6,'<i2')/m['sc'],kind=f(6,8,'<i2').ravel(),N=f(8,11,'i1')/127.,UV=f(12,16,'<i2')/512.,L=v[:,16:20]/255.,F=b64(m['i'],'<u4').reshape(-1,3).copy())
def plants():
    w=village()['world']; d=b64(w['inst']['d'],np.uint8).reshape(-1,18)
    return dict(P=d[:,:6].copy().view('<i2').reshape(-1,3)/1500.,S=d[:,6:10].copy().view('<u2').reshape(-1,2)/3000.,name=[w['names'][i] for i in d[:,10]],flip=d[:,11],rot=d[:,12].view('i1')/40.,sway=d[:,13]/1000.,col=(d[:,14:17]/255.)**2*3,mode=d[:,17])
def glb(path):
    """a 3D model file: its json and a reader for its lists of numbers"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); D=b[20+n+8:]
    T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; W={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); w=W[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or t.itemsize*w; c=a['count']
        r=np.lib.stride_tricks.as_strided(np.frombuffer(D,np.uint8,count=st*(c-1)+t.itemsize*w,offset=o),(c,t.itemsize*w),(st,1)).copy().view(t).reshape(c,w)
        if a.get('normalized'): r=np.maximum(r/float(np.iinfo(t).max),-1)
        return r[:,0] if w==1 else r
    def img(i): v=J['bufferViews'][J['images'][i]['bufferView']]; o=v.get('byteOffset',0); return cv2.imdecode(np.frombuffer(D[o:o+v['byteLength']],np.uint8),-1)
    return J,acc,img
def cloakrule():
    """how her cloak makes room for an arm, and where her hands end. Both are read out of the game when this runs; nothing of it is kept here"""
    import ast,re; ns={'np':np}
    for n in ast.parse(open(f'{V3}/io/source/glb.py',encoding='utf8').read()).body:
        if isinstance(n,ast.FunctionDef) and n.name in('smooth','tuck'): exec(compile(ast.Module([n],[]),'glb.py','exec'),ns)
    v=[float(x) for x in re.search(r'\.set\(k\?([-.\d]+):([-.\d]+),k\?([-.\d]+):([-.\d]+),k\?([-.\d]+):([-.\d]+)\)\.applyQuaternion',open(f'{G}/js.bin',encoding='utf8').read()).groups()]; return ns['tuck'],{'L':np.array(v[1::2]),'R':np.array(v[0::2])}
def rigpage():
    """a bare page with only Io's own code on it, so she can be walked and posed without the game"""
    f=os.path.join(B,'rig','page.html'); os.makedirs(os.path.dirname(f),exist_ok=True)
    if not os.path.exists(f):
        js=open(f'{G}/js.bin',encoding='utf8').read(); js=js[:js.index('var Wf=')]+'\nwindow.X={V3:q,ut,Xr,C,Rt,je,In,Bt,gn,At,yt,Jn,Rg,VM,Hf,zn};\n})();'
        io=open(f'{G}/io.bin',encoding='utf8').read(); open(f,'w',encoding='utf8').write('<!DOCTYPE html><meta charset=utf-8><body><canvas id=c></canvas><script id="io" type="text/plain">'+io+'</script><script>'+js.replace('</script>','<\\/script>')+'</script>')
    return f
