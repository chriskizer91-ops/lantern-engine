"""real heights of the Moon's far north, one point every 118 m: NASA LRO / LOLA, Global LDEM 118 m (Mar 2014), kept by the USGS. public domain.
   reads only the rows from 90 N down to 54 N over the net (1.7 GB pass through, .85 GB stay): east-west crowding near the pole smoothed to the same 118 m, every second column kept → data/parts/P4/lola.npy, half metres above 1737.4 km, int16. carries on where it stopped"""
import numpy as np,requests,os,json,sys,time
from concurrent.futures import ThreadPoolExecutor
import scipy.fft as sf
U='https://asc-pds-services.s3.us-west-2.amazonaws.com/mosaic/Lunar_LRO_LOLA_Global_LDEM_118m_Mar2014.tif';O='/home/user/lantern-engine/one_drop/data/parts/P4/lola.npy';W,H=92160,46080;ROWS=9216;S=requests.Session()
def rng(a,b):
    for k in range(8):
        try:
            r=S.get(U,headers={'Range':f'bytes={a}-{b-1}','User-Agent':'film-stills-script'},timeout=120);r.raise_for_status();assert len(r.content)==b-a;return r.content
        except Exception as e:print('again',str(e)[:80],flush=True);time.sleep(2*k)
    raise SystemExit('net')
row=lambda y:738233+y*W*2                                                                    # (from the label beside the file: start byte, whole rows, half metres, first column at 180 W)
if not os.path.exists(O):np.lib.format.open_memmap(O,'w+',np.int16,(ROWS,W//2)).flush();json.dump([],open(O+'.done','w'))
A=np.lib.format.open_memmap(O,'r+');D=set(json.load(open(O+'.done')))
def job(y):
    a=np.frombuffer(rng(row(y),row(y)+64*W*2),'<i2').reshape(64,W).astype(np.float32);return y,a
f=sf.rfftfreq(W).astype(np.float32);t0=time.time()
def put(y,a):
    la=90-(np.arange(y,y+64)+.5)*180/H;s=.62/np.maximum(np.cos(np.radians(la)),1e-4);F=sf.rfft(a,axis=1)*np.exp(-2*(np.pi*f[None]*np.minimum(s,9000)[:,None])**2);F=F*np.exp(1j*np.pi*f)[None]      # half a column on: middle of each pair
    A[y:y+64]=np.clip(sf.irfft(F,W,axis=1)[:,::2]*1.,-32768,32767).round()
Y=[y for y in range(0,ROWS,64) if y not in D]
with ThreadPoolExecutor(4) as P:
    for i in range(0,len(Y),4):
        for y,a in P.map(job,Y[i:i+4]):put(y,a);D.add(y)
        A.flush();json.dump(sorted(D),open(O+'.done','w'))
        if i%16==0:print(len(D)*64,'of',ROWS,round(time.time()-t0),'s',a.min(),a.max(),flush=True)
print('done')
