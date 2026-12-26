"""Bitcrushed Terror.   python3 film.py list · still name:second ... · go [names] · join out.mp4
   the song crushes the sound, so the film crushes the world. pictures are drawn first (go), then the editing table puts in the punches (join)."""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from kit import *
from scenes import ALL as SHOTS
def times(S):return [k/FPS for k in range(math.ceil(S.a*FPS-1e-6),math.ceil(S.b*FPS-1e-6))]
def picture(sh,T,size=SIZE,spp=None):
    cam=sh.draw(sh.step(T));sh.w.S.time=T;x=sh.w.shot(cam,*size,spp or sh.spp or SPP,seed=1,lit=LIT if size[0]>1000 else (size[0]//2,size[1]//2));return grade(x,sh.ex,grain=0.)
def stage(tw):
    if tw:from tower import tworld;return tworld()
    return cast(world())
def pick(names):return [S for S in SHOTS if not names or S.name in names or ('tower' in names and getattr(S,'place','')=='tower') or ('hollow' in names and getattr(S,'place','')!='tower')]
def go(names):
    todo=pick(names)
    for tw in(False,True):
        L=[S for S in todo if (getattr(S,'place','')=='tower')==tw]
        if not L:continue
        w=stage(tw)
        for S in sorted(L,key=lambda S:names.index(S.name) if S.name in names else 0):
            sh=S(w);d=f'{OUT}/{S.name}';os.makedirs(d,exist_ok=True);old=None;t=time.time();n=0
            for T in times(S)[::int(os.environ.get('EVERY','1'))]:
                f=f'{d}/{round(T*FPS):05d}.jpg';k=round(float(sh.step(T)),4)
                if old and old[0]==k:
                    if not os.path.exists(f):os.link(old[1],f)
                    continue
                if not os.path.exists(f):save(f+'.part.jpg',picture(sh,T),96);os.rename(f+'.part.jpg',f);n+=1
                old=(k,f)
            print(S.name,len(times(S)),'pictures,',n,f'drawn, {time.time()-t:.0f}s',flush=True)
        del w
# ---------------------------------------------------------------- the editing table
BLOW=dict([(1.92,.6),(3.70,.5),(3.97,.6),(4.24,.7),(4.38,.8),(6.01,1.3),(6.96,.7),(7.51,.8),(7.65,.5),(7.83,.8),(8.01,.8),(8.19,.7),(8.47,.9),(8.74,.7),(24.15,.5),(24.28,.5),(24.42,.6),(24.55,.6),(24.69,.7),(24.83,.8),(24.97,.9),(25.10,1.),(25.24,.8),(25.93,1.),(26.61,.25),(27.02,.3),(27.43,.3),(27.84,.35),(29.20,.35),(29.47,.35),(30.56,1.6),(30.96,.9),(31.39,.9),(31.80,.9),(32.05,.2),(33.16,1.1),(33.42,.8),(34.19,.25),(34.38,.35)])
for _n,_k,_at in(('print',.5,'HITS'),('cap',.4,'HITS'),('crystal',.7,'HITS'),('hops',.3,'L'),('leap',.45,'HITS'),('turn',.4,'HITS'),('grow',1.,'HITS'),('giant',1.2,'HITS'),('kaiju',1.2,'HITS'),('memory',.35,'CUTS'),('show',.5,'BR'),('change',.32,'HITS'),('heal',.6,'HITS'),('green',.5,'HITS'),('mend',.12,'ON'),('climb',.7,'HITS'),('skull',.6,'HITS'),('dance',.2,'L')):
    for _S in SHOTS:
        if _S.name==_n:BLOW.update({t:_k for t in getattr(_S,_at) if _S.a-.01<=t<_S.b})
for _a,_b,_k,_g in((8.77,10.51,.35,.3),(17.46,23.95,.5,.3),(69.84,72.02,.22,.35),(72.02,75.84,.35,.35),(84.57,87.30,.18,.4)):BLOW.update({t:_k for t in strong(_a,_b,.9,_g)})
BLOW.update({17.20:.5,61.12:2.2,78.57:.6,81.84:.5,82.39:.6,82.66:.6,83.07:.6,83.35:.7,83.75:.7,84.03:.6,84.40:.5,96.02:.6,96.44:1.1,110.50:.4,113.36:.4})
# rings of bent light: when, where it starts, how fast, how strong
RING=[(6.01,.30,.62,1.5,1.),(30.555,.50,.50,1.25,.8),(52.38,.50,.55,1.3,.8),(61.12,.66,.70,1.1,1.),(91.66,.68,.45,.8,.45),(96.44,.45,.50,1.2,.8),(97.81,.47,.80,1.1,.6),(110.50,.52,.60,1.1,.4)]
CUT=[(0.,124.64)];GAP=.60;TAIL=3.2;SIGN=(124.15,127.75)      # the name comes up as the light goes out
_BT=sorted(BLOW)
def table(E,im,T):
    t,u,_=last(T,_BT);k=BLOW.get(t,0.)*math.exp(-u/.075) if t is not None else 0.;j=np.random.default_rng(int(T*FPS)).uniform(-1,1,2);q=dict(zoom=1+.050*k,shake=tuple(j*9*k),split=7.5*k,at=(.5,.52))
    for t,x,y,v,s in RING:
        if t<=T<t+.7:q['rings']=[(x,y,.05+v*(T-t),.09,45*s*math.exp(-(T-t)*4),.18*s*math.exp(-(T-t)*5))]
    if 72.02<=T<73.65:q['gain']=float(mix(1.,.70,ss(72.3,73.2,T)))   # sunlit leaves race past here: too bright, and it counts as flashing
    return E(im,q)
def join(out,crf=17):
    from edit import Edit;from sign import Sign
    W,Hh=SIZE;Z=Sign(W,Hh);E=Edit(W,Hh);n=0;f=[]
    a='';m=[]
    for k,(x,y) in enumerate(CUT):a+=f'[1:a]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={y-x-.02}:d=0.02,apad=pad_dur={GAP if k<len(CUT)-1 else TAIL}[s{k}];';m.append(f'[s{k}]')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{Hh}','-r',str(FPS),'-i','-','-i',SONG,'-filter_complex',a+''.join(m)+f'concat=n={len(CUT)}:v=0:a=1[o]','-map','0:v','-map','[o]','-c:v','libx264','-crf',str(crf),'-preset','slow','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE);black=np.zeros((Hh,W,3),np.uint8)
    for c,(x,y) in enumerate(CUT):
        for i in range(math.ceil(x*FPS-1e-6),math.ceil(y*FPS-1e-6)):
            T=i/FPS;S=[S for S in SHOTS if S.a*FPS-1e-6<=i<S.b*FPS-1e-6];g=f'{OUT}/{S[0].name}/{i:05d}.jpg' if S else ''
            if S and os.path.exists(g):
                im=cv2.cvtColor(cv2.imread(g),cv2.COLOR_BGR2RGB);im=table(E,im,T);r=np.random.default_rng(i);gr=cv2.resize(r.integers(0,6,(Hh//2,W//2),dtype=np.uint8),(W,Hh),interpolation=cv2.INTER_LINEAR);im=cv2.subtract(cv2.add(im,cv2.merge([gr]*3)),(2,2,2,0))
            else:im=black
            p.stdin.write(Z.on(im,T,*SIGN).tobytes())
        end=c==len(CUT)-1;i0=math.ceil(y*FPS-1e-6)
        for i in range(i0,i0+round((TAIL if end else GAP)*FPS)):p.stdin.write((Z.on(black,i/FPS,*SIGN) if end else black).tobytes())
    p.stdin.close();p.wait();print('made',out)
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'list'
    if c=='list':
        for S in SHOTS:print(f'{S.name:9s} {S.a:6.2f} – {S.b:6.2f}   {len(times(S)):3d} pictures   {S.__doc__}')
    elif c=='go':go(sys.argv[2:])
    elif c=='join':join(sys.argv[2])
    elif c=='still':
        # name:second  or  name (three moments)
        Q=[]
        for q in sys.argv[2:]:
            n,_,t=q.partition(':');S=[S for S in SHOTS if S.name==n][0];Q+=[(S,float(x)) for x in t.split(',')] if t else [(S,S.a+(S.b-S.a)*f) for f in(.12,.5,.88)]
        V={};P={};I=[]
        for S,T in Q:
            tw=getattr(S,'place','')=='tower'
            if tw not in P:P[tw]=stage(tw)
            if S.name not in V:V[S.name]=S(P[tw])
            t=time.time();im=picture(V[S.name],T,(800,450),3);print(S.name,round(T,2),f'{time.time()-t:.1f}s',flush=True);cv2.putText(im,f'{S.name} {T:.2f}',(10,440),0,.6,(255,255,255),2,16);I.append(im)
        while len(I)%3:I.append(np.zeros_like(I[0]))
        save(OUT+'/stills.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),88)
