"""is anything ever over his eyes? goes through every second picture of the film without painting it.
   python3 eyes.py [A|B|C | shot names]      says from when to when less than 60 of 100 of an eye that looks at us can be seen, and what for a picture is the worst"""
from pops import *
def look(S,st,every=2):
    s=st.shot(S);O=[]
    for T in times(S,every):
        w=s.w;w.mood('morning',**w.q['sky']);w.fr=w.fr0;w.gaps(GAPS.get((w.letter,w.now),[]));w.S.time=T;C=np.asarray(s.draw(T),float);w=s.w;P=w.P
        if P is None:O.append((T,(1.,1.),0));continue
        e=seen(w,np.asarray(C,np.float32));xy=[scr(C,P.out(P.body(E+A([0,0,.036])))) for E in EYE];O.append((T,tuple(e),sum(bool((p>-.02).all() and (p<1.02).all()) for p in xy)))
    return O
if __name__=='__main__':
    if sys.argv[1:2]==['read']:          # python3 eyes.py read FOLDER: what the drawing itself wrote down
        R=sorted((float(l.split()[1]),l.split()[0],float(l.split()[2]),float(l.split()[3])) for l in open(sys.argv[2]+'/eyes.txt'));run=[]
        for T,n,a,b in R+[(9e9,'',1.,1.)]:
            bad=min([x for x in(a,b) if x>=0] or [1.])<.6
            if run and (not bad or n!=run[0][1]):m=min(run,key=lambda r:min(x for x in r[2:] if x>=0));print(f'{m[1]:10s} {run[0][0]:7.2f} – {run[-1][0]:7.2f}  worst {m[0]:7.2f}: left {m[2]:.2f} right {m[3]:.2f}');run=[]
            if bad:run.append((T,n,a,b))
        print(len(R),'pictures');sys.exit()
    q=sys.argv[1:];L=order([S for S in shots() if not q or S.name in q or S.wood in q]);st=Stages(blocks='wild1' in [S.name for S in L]);t0=time.time()
    for S in L:
        try:O=look(S,st)
        except Exception as e:print(S.name,'could not be followed:',type(e).__name__,e,flush=True);continue
        print(f'   {S.name}: {len(O)} pictures looked at, {time.time()-t0:.0f}s',flush=True)
        run=[]
        for T,e,n in O+[(9e9,(1.,1.),2)]:
            if min([x for x in e if x>=0] or [1.])<.6 or n<2 and n>0:run.append((T,e,n))
            elif run:
                b=min(run,key=lambda r:min([x for x in r[1] if x>=0] or [1.]));print(f'{S.name:10s} {run[0][0]:7.2f} – {run[-1][0]:7.2f}  worst {b[0]:7.2f}: left {b[1][0]:.2f} right {b[1][1]:.2f}, eyes in the picture {b[2]}',flush=True);run=[]
    print('done:',len(L),'shots,',round(time.time()-t0),'s')
