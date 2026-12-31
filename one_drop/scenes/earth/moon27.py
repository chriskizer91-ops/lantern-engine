"""the northern part (above 20 N) of NASA's finest Moon colour map (27360 x 13680, 0.4 km), row by row over the net, the rest from the 8k map → data/earthscene/moon_col.npy, 8 bit"""
import struct,numpy as np,cv2,tifffile,imagecodecs,sys
from concurrent.futures import ThreadPoolExecutor
from get import *
U='https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a004700/a004720/lroc_color_16bit_srgb.tif';W,H=27360,13680;ROWS=int(H*70/180)
def rng(a,b):
    for k in range(6):
        try:r=S.get(U,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},timeout=300);r.raise_for_status();assert len(r.content)==b-a;return r.content
        except Exception as e:print('again',e,flush=True)
    raise SystemExit('net')
h=rng(0,140000);n=struct.unpack('<H',h[8:10])[0];tag={}
for i in range(n):t,ty,c,v=struct.unpack('<HHII',h[10+12*i:22+12*i]);tag[t]=(ty,c,v)
print({k:v for k,v in tag.items() if k<350});q=lambda t:np.frombuffer(h[tag[t][2]:tag[t][2]+tag[t][1]*(4 if tag[t][0]==4 else 2)],'<u4' if tag[t][0]==4 else '<u2').astype(np.int64);off,cnt=q(273),q(279)
p=D+'/moon_col.npy';O=np.lib.format.open_memmap(p+'.part','w+',np.uint8,(H,W,3));c=tifffile.imread(D+'/../moon/color_8k.tif')[...,:3]
for y in range(ROWS,H,760):
    y1=min(H,y+760);a=int(y*4096/H)-2;b=min(4096,int(y1*4096/H)+3);yy=((np.arange(y,y1)+.5)*4096/H-.5-a).astype(np.float32);xx=((np.arange(W)+.5)*8192/W-.5).astype(np.float32);O[y:y1]=cv2.remap((c[a:b]/257).astype(np.uint8),np.broadcast_to(xx[None],(y1-y,W)),np.broadcast_to(yy[:,None],(y1-y,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def job(y):
    y1=min(ROWS,y+40);a,b=off[y],off[y1-1]+cnt[y1-1];d=rng(a,b)
    for r in range(y,y1):x=np.frombuffer(imagecodecs.lzw_decode(d[off[r]-a:off[r]-a+cnt[r]]),'<u2');O[r]=(x.reshape(W,3)//257).astype(np.uint8)
    return y1
with ThreadPoolExecutor(3) as P:
    for y in P.map(job,range(0,ROWS,40)):
        if y%400==0:print(y,'of',ROWS,flush=True)
O.flush();os.replace(p+'.part',p);print('done')
