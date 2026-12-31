"""the main conversation looks after the pieces of a film that several conversations draw.

python3 pieces.py BOX plan HELPERS [SECONDS A:B:SECONDS …]   shares the pictures out. SECONDS a picture usually takes, A:B:SECONDS a slow stretch
python3 pieces.py BOX check                                  what is there, what is missing, who was last heard of when
python3 pieces.py BOX same A [A …]                           did everybody draw these test pictures alike? (each helper draws the pieces A A+1)
python3 pieces.py BOX join SONG OUT.mp4 [CRF]                all pictures in order, with the song (or - for none)

BOX is the folder of the drop box (a clone). Where two pieces hold the same picture, the newer one
counts: that is how a stretch is drawn again. Pieces of one picture are tests and never get into the film."""
import sys,os,re,subprocess,time
from fractions import Fraction
import numpy as np,cv2
def git(*a,**k):return subprocess.run(['git','-C',BOX,*a],capture_output=True,check=True,**k).stdout
def conf():
    if not os.path.exists(BOX+'/film.conf'):sys.exit(f'{BOX} has no film.conf: is that the drop box?')
    t=open(BOX+'/film.conf').read()
    def g(n):
        m=re.search(rf'^{n}=["\']?([\d./]+)',t,re.M)
        return Fraction(m[1]) if m else sys.exit(f'film.conf must say {n}, for example {n}=24')
    return g('FPS'),int(g('FIRST')),int(g('LAST'))
def pieces():
    """every uploaded piece as (first, behind the last, file, helper, when). fetched once, and again when it was drawn again"""
    git('fetch','-q','--prune','origin','+refs/heads/helper-*:refs/remotes/origin/helper-*');d=BOX+'/out/pieces';os.makedirs(d,exist_ok=True);L=[]
    for b in git('for-each-ref','--format=%(refname:lstrip=3)','refs/remotes/origin/helper-*').decode().split():
        for l in git('ls-tree',f'origin/{b}','pieces/').decode().splitlines():
            h,f=l.split()[2:4];m=re.search(r'p(\d+)_(\d+)\.mkv$',f)
            if not m:continue
            o=f'{d}/{b}_{h[:12]}_{m[0]}'
            if not os.path.exists(o):
                with open(o+'.part','wb') as q:q.write(git('cat-file','blob',h))
                os.rename(o+'.part',o)
            L.append((int(m[1]),int(m[2]),o,b,int(git('log','-1','--format=%ct',f'origin/{b}','--',f))))
    return L
def count(f):return int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(',') or 0)
def runs(n):
    o=[]
    for i in n:
        if o and o[-1][1]==i:o[-1][1]=i+1
        else:o.append([i,i+1])
    return [tuple(x) for x in o]
def check():
    fps,A,Z=conf();L=pieces();bad=[(o,count(o),z-a) for a,z,o,*_ in L if count(o)!=z-a];have=set()
    for a,z,*_ in L:have|=set(range(a,z)) if z-a>1 else set()
    miss=runs([i for i in range(A,Z) if i not in have]);print(f'{Z-A-sum(b-a for a,b in miss)} of {Z-A} pictures. missing: {miss or "nothing"}')
    for b in sorted({p[3] for p in L}):t=int(git('log','-1','--format=%ct','origin/'+b));print(f'  {b}: {sum(p[3]==b and p[1]-p[0]>1 for p in L)} pieces, the last one {(time.time()-t)/60:.0f} minutes ago')
    twice={}
    for i in range(A,Z):
        w=[x[3] for x in sorted((x for x in L if x[0]<=i<x[1] and x[1]-x[0]>1),key=lambda x:x[4])]
        if len(w)>1:twice.setdefault(' then '.join(w),[]).append(i)
    for w,n in twice.items():print(f'  drawn more than once, the last one counts: {runs(n)} {w}')
    for o,n,m in bad:print('WRONG LENGTH',o,n,'instead of',m)
    return L,not miss and not bad
def plan(n,sec=25.,slow=()):
    """pieces of about half an hour each. slow stretches cost more, so everybody gets the same time, not the same number of pictures"""
    fps,A,Z=conf();c=np.full(Z-A,float(sec))
    for a,b,t in slow:
        if not A<=a<b<=Z:sys.exit(f'the slow stretch {a}:{b} is not a part of the film, {A} to {Z}')
        c[a-A:b-A]=t
    total=c.sum();print(f'{Z-A} pictures, {total/3600:.1f} hours on one machine, about {total/n/3600:.1f} on {n}')
    m=max(1,round(total/n/1800));s=np.cumsum(c);cut=[0]+[int(np.argmin(abs(s-total*j/(n*m))))+1 for j in range(1,n*m)]+[Z-A]      # m pieces for everybody
    W=[[(a+A,b+A,c[a:b].sum()) for a,b in zip(cut[k*m:(k+1)*m],cut[k*m+1:]) if a<b] for k in range(n)];t=[sum(p[2] for p in w) for w in W]
    for k in range(n):print(f'helper-{k+1}  {t[k]/3600:.1f} hours   bash work.sh helper-{k+1} '+' '.join(f'{a} {b}' for a,b,_ in W[k]))
def frame(f,i):
    C=cv2.VideoCapture(f);g=None
    for _ in range(i+1):ok,g=C.read()
    return g
def same(which):
    L=pieces();good=True
    for i in which:
        q=[(b,frame(o,0)) for a,z,o,b,_ in L if (a,z)==(i,i+1)]
        if len(q)<2:print(i,'drawn by',[b for b,_ in q],'only: nothing to compare');good=False;continue
        for b,g in q[1:]:
            d=np.abs(g.astype(int)-q[0][1]);ok=d.mean()<.5 and d.max()<40;good&=ok;print(i,q[0][0],'and',b,'LIKE EACH OTHER' if ok else 'DIFFERENT',f'(difference {d.mean():.2f}, at most {d.max()} of 255)')
    return good
def join(song,out,crf=16):
    L,whole=check();fps,A,Z=conf()
    if not whole:sys.exit('not everything is there yet')
    if song!='-' and not os.path.isfile(song):sys.exit(f'there is no song {song}')
    if not os.path.isdir(os.path.dirname(os.path.abspath(out))):sys.exit(f'there is no folder for {out}')
    C={};p=None;last=None;steps=[]
    for i in range(A,Z):
        a,z,o,*_=max((x for x in L if x[0]<=i<x[1] and x[1]-x[0]>1),key=lambda x:x[4])
        if o not in C or C[o][1]!=i-a:C={k:v for k,v in C.items() if v[2]>i};C[o]=[cv2.VideoCapture(o),i-a,z];C[o][0].set(cv2.CAP_PROP_POS_FRAMES,i-a)
        ok,g=C[o][0].read();assert ok,(o,i);C[o][1]+=1
        if p is None:
            h,w=g.shape[:2];snd=[] if song=='-' else ['-i',song];p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-',*snd,'-map','0:v',*(['-map','1:a','-c:a','aac','-b:a','320k'] if snd else []),'-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-t',f'{float((Z-A)/fps):.4f}','-movflags','+faststart',out],stdin=subprocess.PIPE)
        if g.shape[:2]!=(h,w):sys.exit(f'{o} has another size than the pieces before it')
        s=cv2.resize(g,(320,180),interpolation=cv2.INTER_AREA).astype(np.float32);steps.append((i,0. if last is None else float(np.abs(s-last[0]).mean()),last is not None and last[1]!=o));last=(s,o);p.stdin.write(g.tobytes())
    p.stdin.close();assert p.wait()==0,'ffmpeg failed'
    print('joins (how much changes there, against the pictures beside it):')
    for k in range(2,len(steps)-1):
        i,v,j=steps[k]
        if j:n=max((steps[k-1][1]+steps[k+1][1])/2,.5);print(f'  {i}  {v:.1f} against {n:.1f}',' LOOK HERE' if v>1.6*n else '')
    print('made',out,count(out),'pictures')
if __name__=='__main__':
    if len(sys.argv)<3+{'plan':1,'same':1,'join':2}.get((sys.argv+['',''])[2],0):sys.exit(__doc__)
    BOX,what,r=os.path.abspath(sys.argv[1]),sys.argv[2],sys.argv[3:]
    if what=='plan':plan(int(r[0]),float(r[1]) if len(r)>1 else 25.,[(int(a),int(b),float(t)) for a,b,t in (x.split(':') for x in r[2:])])
    elif what=='check':check()
    elif what=='same':sys.exit(0 if same([int(x) for x in r]) else 1)
    elif what=='join':join(r[0],r[1],int(r[2]) if len(r)>2 else 16)
    else:sys.exit(__doc__)
