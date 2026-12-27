"""the whole film, picture by picture, into a folder. Stopped? The same command carries on where it left off.
   python3 film/render.py out/film            everything (about two hours on four processors)
   python3 film/render.py out/film --shots 3,9    only those shots (delete their pictures first to redo them)
   python3 film/render.py out/look --fast         small and rough, four a second, for looking at the movement"""
import sys,os,time,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
FPS=film.FPS; out=sys.argv[1]; fast='--fast' in sys.argv; pick=[int(a) for a in sys.argv[sys.argv.index('--shots')+1].split(',')] if '--shots' in sys.argv else range(len(film.CUT)-1); os.makedirs(out,exist_ok=True)
F=film.Film(.45 if fast else 1.,True,(640,272) if fast else (film.W,film.H)); step=6 if fast else 1; name=lambda i: f'{out}/{i:05d}.jpg'; pool=ThreadPoolExecutor(1); jobs=[]; t0=time.time(); done=0
def save(fin,i,*a):
    y=fin(*a,seed=i); y=(np.clip(y[:,:,::-1],0,1)*255+np.random.default_rng(i).random(y.shape,np.float32)).clip(0,255).astype(np.uint8); cv2.imwrite(name(i)+'.part.jpg',y,[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(name(i)+'.part.jpg',name(i))
for n in pick:
    a,b=film.CUT[n],film.CUT[n+1]; I=[i for i in range(int(np.ceil(a*FPS-1e-6)),int(np.ceil(b*FPS-1e-6))) if i%step==0]; todo=[i for i in I if not os.path.exists(name(i))]
    if not todo: continue
    F.last=None; i0=todo[0]; tn=time.time()
    if not fast:   # settle the light before the first picture that is kept
        for k in range(7): F.light(max(i0/FPS-(7-k)*.25/FPS,a),seed=i0*17+901+k,clean=None)
    for i in range(i0,todo[-1]+1,step):
        T=i/FPS; d=.25/FPS; c0,c1=F.camat(max(T-d,a)),F.camat(min(T+d,b-1e-4)); x,aux=F.light(T,seed=i*17+3,clean=2 if fast else 1,**(dict(keep=0,half=0) if fast else {}))
        while len(jobs)>2: jobs.pop(0).result()
        if not os.path.exists(name(i)): jobs.append(pool.submit(save,F.later(),i,x,aux,c0,c1)); done+=1
    print(f'shot {n}: {len(todo)} pictures, {(time.time()-tn)/len(todo):.2f} s each, {(time.time()-t0)/60:.1f} min in',flush=True)
for j in jobs: j.result()
print('all done',done,'pictures',round((time.time()-t0)/60,1),'min',flush=True)
