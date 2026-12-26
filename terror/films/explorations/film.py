"""four explorations: a short moving scene for each place his story could go.
   python3 film.py list · still name:second,second … · go [hiccups oneblock bigone ice] · join NAME out.mp4"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../bitcrushed_terror']
os.environ.setdefault('OUT',os.path.realpath(HERE+'/../..')+'/out/explorations')
from kit import *
from scenes4 import FILMS
from sign import Sign
SRC=os.environ.get('SRC',OUT)      # where the pictures are, if not beside the music
def shot(n,T):
    for S in FILMS[n]:
        if S.a-1e-6<=T<S.b:return S
    return FILMS[n][-1]
def picture(sh,T,size=SIZE,spp=None):cam=sh.draw(T);sh.w.S.time=T;x=sh.w.shot(cam,*size,spp or SPP,seed=1,lit=None if getattr(sh,'whole_light',0) else (size[0]//2,size[1]//2));return grade(x,sh.ex,grain=0.)
def stage(n):
    if n=='ice':from lake import lake;return lake()
    w=cast(world());nest_blocks(w);return w
def nest_blocks(w):
    """the smallest blocks only exist where the first film needed them. cut some more for the moss where the One Block lives (kept after the first time)"""
    from place import DATA,D,p,f32;from scenes4 import nest;c0=nest().g(0,.25);f=f'{DATA}/cut_1_nest.npz'
    if os.path.exists(f):z=np.load(f);c,E=z['c'],z['E'];w.cubes(1,c);D.wood_putcE(w.w,1,p(f32(E)))
    else:
        a,b=c0-[.45,.22,.45],c0+[.45,.30,.45];c=np.concatenate([w.blk[1],w.voxels(1,tuple(a),tuple(b),.4)]);w.cubes(1,c);w.bakecubes(1,20,2);E=np.zeros((len(c),54),np.float32);D.wood_getcE(w.w,1,p(E));np.savez(f,c=c,E=E)
    w.blk[1]=c;w.commit()
def end(n):return FILMS[n][-1].b
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'list'
    if c=='list':
        for n,L in FILMS.items():
            for S in L:print(f'{n:9s} {S.name:9s} {S.a:5.2f} – {S.b:5.2f}   {S.__doc__}')
    elif c=='still':
        W_={};V={};I=[]
        for q in sys.argv[2:]:
            n,_,t=q.partition(':');k=n=='ice'
            if k not in W_:W_[k]=stage(n)
            for T in [float(x) for x in t.split(',')] if t else np.linspace(.3,end(n)-.4,9):
                S=shot(n,T);v=V.setdefault((n,S.name),S(W_[k]));t0=time.time();im=picture(v,T,(800,450),3);print(n,S.name,round(T,2),f'{time.time()-t0:.1f}s',flush=True);cv2.putText(im,f'{n} {S.name} {T:.2f}',(10,440),0,.6,(255,255,255),2,16);I.append(im)
        while len(I)%3:I.append(np.zeros_like(I[0]))
        os.makedirs(OUT,exist_ok=True);save(OUT+'/stills.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),88)
    elif c=='go':
        for n in sys.argv[2:] or FILMS:
            w=stage(n);d=f'{OUT}/{n}';os.makedirs(d,exist_ok=True);V={};t0=time.time();m=0
            for i in range(0,math.ceil(end(n)*FPS-1e-6),int(os.environ.get('EVERY','1'))):
                f=f'{d}/{i:05d}.jpg'
                if os.path.exists(f):continue
                S=shot(n,i/FPS);im=picture(V.setdefault(S.name,S(w)),i/FPS);save(f+'.part.jpg',im,96);os.rename(f+'.part.jpg',f);m+=1
            print(n,m,'pictures drawn',f'{time.time()-t0:.0f}s',flush=True);del w
    elif c=='join':   # pictures and music, then the credit while the last picture goes dark
        n,out=sys.argv[2:4];Z=Sign(*SIZE);T1=end(n);tail=1.7;N_=math.ceil(T1*FPS-1e-6);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SIZE[0]}x{SIZE[1]}','-r',str(FPS),'-i','-','-i',f'{OUT}/{n}.wav','-af',f'apad=pad_dur={tail}','-t',str(T1+tail),'-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF','17'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart',out],stdin=subprocess.PIPE);step=int(os.environ.get('EVERY','1'))
        for i in range(math.ceil((T1+tail)*FPS-1e-6)):
            j=min(i,N_-1)//step*step;im=cv2.cvtColor(cv2.imread(f'{SRC}/{n}/{j:05d}.jpg'),cv2.COLOR_BGR2RGB);T=i/FPS
            if im.shape[1]!=SIZE[0]:im=cv2.resize(im,SIZE,interpolation=cv2.INTER_LANCZOS4)
            if T<.35:im=cv2.convertScaleAbs(im,alpha=ss(0,.35,T))
            if T>T1-.4:im=Z.on(im,T,T1-.05,T1+tail-.05)
            if T>T1+tail-.7:im=cv2.convertScaleAbs(im,alpha=1-ss(T1+tail-.7,T1+tail-.08,T))
            p.stdin.write(im.tobytes())
        p.stdin.close();p.wait();print('made',out)
