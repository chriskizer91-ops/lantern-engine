"""one piece, or many in a row, as a film.

   python3 lantern.py pieces                                     what is there
   python3 lantern.py piece sand song.mp3                        one piece for the whole song
   python3 lantern.py programme song.mp3 --pieces ink,sand,land  one after another; they change on a new part of the song
   python3 lantern.py loop sand song.mp3 --bars 4                a few bars whose end runs into their beginning: plays for ever without a seam (no sound)
   python3 lantern.py cover sand song.mp3 --title "…"            one large still (3000 x 3000) of the best moment, or of --at 62.5

for both:  --shape tall     wide (film), square, or tall (phone)          --draft      small and quick
           --stills 12      only pictures, one contact sheet              --from 30 --to 45    only a part
           --title "…"      words over the start                          --phone      also a small copy
           --set name=value a wish for the piece (see the top of its file; may be given more than once)
           --seed 3         another version           --bpm 92 --meter 3   if it hears the wrong speed
           --notes song.mid the notes as written, if there is a MIDI file (song.mid beside song.mp3 is found by itself; --late 0.2 shifts it)
           --join melt      how one piece becomes the next: melt late dark iris dust sweep bright cut"""
import sys,os,json,hashlib,argparse,multiprocessing as mp
from kit import *
SIZE=dict(wide=(1920,1080),square=(1080,1080),tall=(1080,1920));DRAFT=dict(wide=(960,540),square=(720,720),tall=(540,960))
# ── from one piece to the next.  A and B are light, u goes 0..1
def melt(A,B,u,**_):u=ss(0,1,u);return A*(1-u)+B*u
def late(A,B,u,**_):
    """A opens by itself, and shows what B is; B takes over only at the end"""
    m=ss(.52,1,u);return A*(1-m)+B*m
def dark(A,B,u,**_):return A*(1-ss(0,.48,u))**2 if u<.5 else B*ss(.52,1,u)**2
def bright(A,B,u,**_):
    """A drowns in its own light, whitest exactly on the change, and B comes out of it.  slow, so it is a sunrise and not a flash"""
    k=math.sin(math.pi*min(max(u,0),1))**2;m=ss(.50,.64,u);X=A*(1-m)+B*m;g=cv2.GaussianBlur(cv2.resize(X,(48,27),interpolation=cv2.INTER_AREA),(0,0),7);return X*(1+1.5*k)+cv2.resize(g,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_CUBIC)*2.5*k
def _edge(A,B,d,w,col):
    """B where d<0, A where d>0, and a rim of light between"""
    m=np.clip(.5-d/w,0,1);m=(m*m*(3-2*m))[...,None];r=np.exp(-(d/(w*.8))**2)[...,None];return A*(1-m)+B*m+r*col
def iris(A,B,u,at=(.5,.5),col=(.9,.75,.5),**_):
    H,W=A.shape[:2];x,y=np.meshgrid(np.arange(W,dtype=np.float32)-at[0]*W,np.arange(H,dtype=np.float32)-at[1]*H);R=math.hypot(max(at[0],1-at[0])*W,max(at[1],1-at[1])*H);u=ss(0,1,u);return _edge(A,B,np.sqrt(x*x+y*y)/R-u*1.12+.06,.05,np.array(col,np.float32)*.5*math.sin(math.pi*u))
def sweep(A,B,u,col=(.9,.8,.6),**_):
    H,W=A.shape[:2];x,y=np.meshgrid(np.linspace(0,1,W,dtype=np.float32),np.linspace(0,1,H,dtype=np.float32));u=ss(0,1,u);return _edge(A,B,x*.8+y*.2-u*1.16+.08,.08,np.array(col,np.float32)*.5*math.sin(math.pi*u))
def dust(A,B,u,col=(1.,.42,.10),seed=1,**_):
    """A is eaten away like paper by an ember, B is behind it"""
    H,W=A.shape[:2];w=min(W,960);n=clouds(w,round(w*H/W),2.6,at=(seed*7.3,seed*3.1),octaves=6,gain=.52);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC);d=n-(-1.45+2.9*ss(0,1,u));k=math.sin(math.pi*min(max(u,0),1));e=lambda a,b:np.clip((d-a)/(b-a),0,1)[...,None]
    m=1-e(-.012,.012);char=.25+.75*e(.02,.30);return A*(1-m)*char+B*m+(np.exp(-(d/.022)**2)[...,None]*2.2+np.exp(-np.abs(d)/.07)[...,None]*.22)*np.array(col,np.float32)*min(k*2.5,1)
def cut(A,B,u,**_):return A if u<.5-1e-6 else B
JOINS=dict(melt=melt,late=late,dark=dark,bright=bright,iris=iris,sweep=sweep,dust=dust,cut=cut)
EYE=dict(ex=1.,bloom=.10,sat=1.,toe=.012,grain=.010,vig=.18)
class Programme:
    """acts: [dict(piece='sand', a=0, b=30, join='melt', over=1.5, title='…', how={…})].  to the renderer this is a film like any other.
    open=2: the piece begins twice as bright as it is, and settles over a few seconds.   letters=120: how large the title is, y=.8 how low
    stage=[0,200]: the piece believes it is on stage for that long, though only a..b is shown; so it can leave and come back further on in its own story"""
    def __init__(s,H,acts,W=OW,H_=OH,seed=7,fps=FPS,fade=(.6,1.6)):
        s.H=H;s.W,s.H_=W,H_;s.fps=fps;s.seed=seed;s.fade=fade;s.acts=[dict(q) for q in sorted(acts,key=lambda q:q['a'])];s.first=s.acts[0]['a'];s.total=s.acts[-1]['b'];s.live={}
        for i,q in enumerate(s.acts):q.setdefault('join','melt');q.setdefault('over',1.4 if i else 0.);q.setdefault('how',{});q['over']=0. if i==0 else min(q['over'],.8*(q['b']-q['a']),.8*(s.acts[i-1]['b']-s.acts[i-1]['a']))
        for i,q in enumerate(s.acts):q['on']=q['a']-q['over']/2;q['off']=q['b']+(s.acts[i+1]['over']/2 if i+1<len(s.acts) else 0.)
        s.SH=[dict(a=q['a'],b=q['b'],n=f"{i}:{q['piece']}",f=None) for i,q in enumerate(s.acts)]
    def act(s,i):
        """the piece of act i, built when it is first needed.  only two are kept, so a long programme does not fill the memory"""
        if i not in s.live:
            for k in [k for k in s.live if isinstance(k,int) and abs(k-i)>1]:del s.live[k]
            q=s.acts[i];s.live[i]=make(q['piece'],s.H,s.W,s.H_,*(q.get('stage') or (q['on'],q['off'])),q.get('seed',s.seed),**q['how'])
        return s.live[i]
    def light(s,T):
        """(light, how to look at it) at second T, joins and words included"""
        i=max([k for k,q in enumerate(s.acts) if q['a']<=T+1e-6] or [0]);q=s.acts[i];j=None
        if q['over'] and T<q['a']+q['over']/2:j=i;i-=1
        elif i+1<len(s.acts) and T>s.acts[i+1]['a']-s.acts[i+1]['over']/2:j=i+1
        T=float(T);lit=lambda i,L:L*(1+(s.acts[i]['open']-1)*math.exp(-max(T-s.acts[i]['a'],0)/2.2)) if s.acts[i].get('open') else L
        A=s.act(i);L=lit(i,A.light(T));e={**EYE,**A.eye_at(T)}
        if j is not None:
            B=s.act(j);M=lit(j,B.light(T));g={**EYE,**B.eye_at(T)};n=s.acts[j];u=(T-(n['a']-n['over']/2))/n['over'];L=JOINS[n['join']](L*e.pop('ex'),M*g.pop('ex'),u,seed=j);w=ss(.2,.8,u);e={k:mix(v,g[k],w) for k,v in e.items()};e['ex']=1.
        for q in s.acts:
            if q.get('title') and q['on']<=T<q['a']+7:
                t0=q['a']+q['over']/2+.3;al=ss(t0,t0+1.1,T)*(1-ss(t0+3.6,t0+5.,T))
                if al>0:
                    k=('words',q['title'],q.get('by'))
                    if k not in s.live:m=words(s.W,s.H_,[(q['title'],'cg500',q.get('letters',86),.025)]+([(q['by'],'cg500i',46,.012)] if q.get('by') else []),q.get('y',.80));sh=cv2.GaussianBlur(m,(0,0),s.W/70);s.live[k]=(m[...,None],np.clip(sh*3.2,0,.72)[...,None])
                    m,sh=s.live[k];L=L*(1-sh*al)*(1-m*al)+m*al*np.array(q.get('ink',(1.,.93,.80)),np.float32)*.95/e['ex']
        return L,e
    def picture(s,T):
        L,e=s.light(T);f=ss(s.first-.001,s.first+s.fade[0],T)*(1-ss(s.total-s.fade[1],s.total-.04,T));return develop(L,fade=f,seed=round(T*s.fps),**e)
    def rehearse(s,workers=None):
        """the pieces that remember are walked through once, side by side, before the drawing starts"""
        import importlib
        L=pieces();old=lambda n:n in L and importlib.import_module(n).PIECE.memory
        todo=[i for i,q in enumerate(s.acts) if old(q['piece']) or any(isinstance(v,str) and old(v) for v in q['how'].values())]
        if not todo:return
        n=workers or os.cpu_count() or 1;p=min(n,len(todo));c=mp.get_context('spawn')
        with c.Pool(p,_quiet,(max(1,n//p),)) as pool:list(pool.imap_unordered(_rehearse,[(s.H.path,s.how_heard,s.acts[i],s.W,s.H_,s.seed) for i in todo]))
    how_heard={}
def _quiet(n):os.environ['LANTERN_THREADS']=str(n);threads(n)
def _rehearse(a):
    path,hear,q,W,H_,seed=a;make(q['piece'],Score.open(path,**hear),W,H_,*(q.get('stage') or (q['on'],q['off'])),q.get('seed',seed),**q['how']).rehearse(say=True)
def split(H,names,a=0.,b=None,join='melt'):
    """share a song out between pieces: about as long each, but always changing on a bar, and on a new part of the song if one is near"""
    b=b if b is not None else H.seconds;n=len(names);C=[a];parts=[q['start'] for q in H.M['sections']];bars=list(H.bars)
    for k in range(1,n):
        t=a+(b-a)*k/n;r=(b-a)/n*.38;p=[x for x in parts if abs(x-t)<r and x>C[-1]+2] or [x for x in bars if abs(x-t)<r and x>C[-1]+2] or [t];C.append(min(p,key=lambda x:abs(x-t)))
    C.append(b);return [dict(piece=m,a=C[i],b=C[i+1],join=join) for i,m in enumerate(names)]
class Loop:
    """seconds a..b of a programme for ever: near the end, the moment just before a comes up through the picture, so the last picture runs into the first"""
    def __init__(s,F,a,b,over):s.F,s.a,s.b,s.over=F,a,b,over;s.fps=F.fps;s.total=b-a;s.SH=[dict(a=0.,b=s.total,n='loop',f=None)]
    def picture(s,t):
        t=t%s.total;L,e=s.F.light(s.a+t);u=ss(s.total-s.over,s.total,t)
        if u>0:M,g=s.F.light(s.a+t-s.total);L=L*(e.pop('ex')*(1-u))+M*(g.pop('ex')*u);e={k:mix(v,g[k],u) for k,v in e.items()};e['ex']=1.
        return develop(L,seed=round(t*s.fps),**e)
    def rehearse(s,workers=None):s.F.rehearse(workers)
def open_plan(plan):
    H=Score.open(plan['song'],**plan.get('hear',{}));W,Y=(int(x) for x in os.environ.get('LANTERN_SIZE',f'{OW}x{OH}').split('x'));F=Programme(H,plan['acts'],W,Y,plan.get('seed',7));F.how_heard=plan.get('hear',{});return Loop(F,*plan['loop']) if plan.get('loop') else F
def round_trip(H,start,bars):
    """a whole number of bars that suits a loop: from where it was asked for, else round the biggest moment.  (a, b, how long the end and the beginning overlap)"""
    B=[t for t in H.bars if t<=H.seconds];one=H.one*H.M['meter'];n=max(int(bars),1);L=n*one;x=min(1.2,.35*L);B=[t for t in B if t>=x+.05 and t+L<=H.seconds] or [min(x+.05,max(H.seconds-L,0.))]
    t=start if start is not None else H.biggest()-L*.4;i=min(range(len(B)),key=lambda k:abs(B[k]-t));a=float(B[i]);j=[t for t in H.bars if t>a+.1];b=float(j[n-1]) if len(j)>=n and abs(j[n-1]-a-L)<.35*one else a+L
    k=max(round((b-a)*FPS),2)/FPS;return a,a+k,x                 # a whole number of pictures
def value(v):
    try:return json.loads(v)
    except ValueError:return v
def tag_of(plan,H):
    """the name of the folder for finished parts: another wish, a new mix under the old name, or any changed code, and it is another folder"""
    k=json.dumps(plan,sort_keys=True)+os.path.basename(getattr(H,'kept',''))
    for d in(HERE,HERE+'/../engine'):k+=''.join(hashlib.md5(open(f'{d}/{f}','rb').read()).hexdigest() for f in sorted(os.listdir(d)) if f.endswith(('.py','.c')))
    return hashlib.md5(k.encode()).hexdigest()[:8]
def main(argv):
    if argv[0]=='pieces':
        import importlib
        for n in pieces():c=importlib.import_module(n).PIECE;print(f'  {n:10s} {c.plain}')
        return
    p=argparse.ArgumentParser(prog='lantern.py '+argv[0],add_help=False);p.add_argument('what');p.add_argument('names',nargs='*');[p.add_argument('--'+k) for k in('pieces','acts','title','by','out','join','notes')];p.add_argument('--shape',default='square' if argv[0]=='cover' else 'wide',choices=list(SIZE));[p.add_argument('--'+k,action='store_true') for k in('draft','phone')];[p.add_argument('--'+k,type=float) for k in('from','to','bpm','late','at')];[p.add_argument('--'+k,type=int) for k in('stills','meter','workers','bars','size')];p.add_argument('--seed',type=int,default=7);p.add_argument('--crf',type=float,default=19);p.add_argument('--set',action='append',default=[]);g=p.parse_args(argv)
    if len(g.names)!=(1 if g.what=='programme' else 2):raise SystemExit(__doc__)
    snd=os.path.abspath(g.names[-1])
    if not os.path.exists(snd):raise SystemExit('there is no file '+snd)
    size=(DRAFT if g.draft or g.stills else SIZE)[g.shape];hear={k:v for k,v in(('bpm',g.bpm),('meter',g.meter),('late',g.late),('notes',g.notes and os.path.abspath(g.notes))) if v};H=Score.open(snd,**hear);a=getattr(g,'from') or 0.;b=min(g.to or 1e9,H.seconds);names=[g.names[0]] if g.what!='programme' else (g.pieces or ','.join(pieces())).split(',')
    acts=json.load(open(g.acts)) if g.acts else split(H,names,a,b,g.join or 'melt');how={k:value(v) for k,v in(x.split('=',1) for x in g.set)}
    for q in acts:q['how']={**q.get('how',{}),**how}
    if g.what=='cover':
        t=g.at if g.at is not None else min(H.biggest()+.35,H.seconds-.5);W,Y=SIZE[g.shape];k=(g.size or dict(square=3000).get(g.shape,3840))/max(W,Y);W,Y=round(W*k),round(Y*k);threads(os.cpu_count() or 1);o=g.out or f'{OUT}/{os.path.splitext(os.path.basename(snd))[0]}';F=Programme(H,acts,W,Y,seed=g.seed);F.rehearse();L,e=F.light(t)
        if g.title:m=words(W,Y,[(g.title,'cg500',118,.03)]+([(g.by,'cg500i',58,.015)] if g.by else []),.835,gap=.80);sh=np.clip(cv2.GaussianBlur(m,(0,0),W/60)*3,0,.8)[...,None];m=m[...,None];L=L*(1-sh)*(1-m)+m*np.array([1.,.93,.80],np.float32)*.95/e['ex']
        print('cover:',save(f'{o}/cover {g.names[0]} {t:.1f}.png',develop(L,seed=1,**{**e,'grain':.004})));return
    if g.what=='loop':
        size=(DRAFT if g.draft else SIZE)[g.shape];q=round_trip(H,getattr(g,'from'),g.bars or 4);acts[0].update(a=max(q[0]-q[2]-14,0.),b=min(q[1]+1.,H.seconds));plan=dict(kind='pieces',song=snd,acts=acts,seed=g.seed,hear=hear,loop=q);import render;o=g.out or f'{OUT}/{os.path.splitext(os.path.basename(snd))[0]}/loops';tag=tag_of(plan,H)
        nm=f'{g.names[0]} {g.shape} {q[0]:.0f}s'+(' draft' if g.draft else '');f=render.film(plan,f'{o}/{tag}',f'{size[0]}x{size[1]}',g.crf if not g.draft else 23,None,None,g.workers,nm);r=f'{o}/{nm}.mp4';os.replace(f,r);print(f'loop: {r}, {q[1]-q[0]:.2f} seconds, plays round and round');return
    if g.title:acts[0]['title']=g.title;acts[0]['by']=g.by
    plan=dict(kind='pieces',song=snd,acts=acts,seed=g.seed,hear=hear);tag=tag_of(plan,H)
    n=os.path.splitext(os.path.basename(snd))[0];nm=(g.names[0] if g.what=='piece' else 'programme')+('' if g.shape=='wide' else ' '+g.shape);o=g.out or f'{OUT}/{n}/{nm}';os.makedirs(o,exist_ok=True);F=Programme(H,acts,*size,seed=g.seed);F.how_heard=hear
    if g.stills:
        threads(os.cpu_count() or 1);T=[a+(b-a)*(k+.5)/g.stills for k in range(g.stills)];I=[]
        for t in T:u=F.picture(t);cv2.putText(u,f'{int(t)//60}:{t%60:04.1f}',(16,u.shape[0]-16),0,.7,(255,255,255),2,16);I.append(u)
        print('see',save(o+'/stills.jpg',sheet(I,3 if g.shape!='tall' else 6,640 if g.shape!='tall' else 320)));return
    import render;span=(F.first,F.total) if F.first>0 or F.total<H.seconds-.05 else None
    f=render.film(plan,f'{o}/{tag}',f'{size[0]}x{size[1]}',g.crf if not g.draft else 23,snd,span,g.workers,f'{n} - {nm}'+(' draft' if g.draft else '')+(f' {span[0]:g}-{span[1]:g}' if span else ''));q=f'{o}/{os.path.basename(f)}';os.replace(f,q);print('film:',q);g.phone and render.phone(q)
