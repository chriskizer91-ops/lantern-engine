"""writes parts/P1/jobs.txt (what the helper sessions draw) and needs.txt (what they need for it).   python3 parts/P1/jobs.py
   the moments of the key pictures are evenly spaced in how much the picture grows. a useful coarse set (every fourth) comes first, then the ones between"""
import sys
if 'force' not in sys.argv:sys.exit('jobs.txt is being drawn by the helpers; its rays and minutes were changed by hand after the first results (fewer rays, true times). this program would write the old ones again. add the word force if that is wanted')
import os,sys,math,glob,numpy as np;H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));ME=H+'/parts/P1';sys.path[:0]=[ME,H]
import path as W
_t=np.arange(0,28.65,.005);_lw=np.array([math.log(W.at(x)['w']) for x in _t]);_ld=np.array([math.log(W.at(x)['d']) for x in _t])
def times(a,b,step,l=_lw):
    m=(_t>=a-1e-9)&(_t<=b+1e-9);t,v=_t[m],l[m];n=max(1,round((v[-1]-v[0])/step));return [round(float(np.interp(q,v,t)),2) for q in np.linspace(v[0],v[-1],n+1)]
def order(T):return T[::4]+T[2::4]+T[1::2]
FLORA=times(2.75,14.1,.065)+times(14.1,24.,.06)[1:]+times(24.,27.6,.09)[1:]
f=lambda T,l:f'parts/P1/f/flora/{l}{round(T*1000):05d}.exr'
fit=lambda T,*P:float(np.interp(T,*zip(*P)))                                                                          # minutes on 4 processors, from pictures measured here on 2
def flora(T,layers,passes=3,spp=16):
    """one job: one moment, or a few neighbouring ones"""
    TT=T if isinstance(T,list) else [T];k=passes*spp/48;m=.7+sum(dict(P=fit(T,(0,5.3),(6,4.6),(9,2.6),(14.1,1.0),(28.6,.6)),B=fit(T,(0,2.6),(6,2.4),(14.1,.6)),F=fit(T,(0,1.6),(6,1.),(14.1,.5)),N=fit(T,(0,.8),(14.1,.5)),M=.8)[l]*k+.3 for l in layers for T in TT)
    return f"flora_{layers}{round(TT[0]*1000):05d} | python3 parts/P1/flora.py {','.join(map(str,TT))} layers={layers} w=1920 passes={passes} spp={spp} out=flora | {m:.1f} | 9 | {' '.join(f(T,l) for T in TT for l in layers)}"
# ---- the wood: jobs_wood.txt and needs2.txt. they go into jobs.txt only when the coordinator has sent the files (never written there from here)
w=lambda T,l:f'parts/P1/f/wood/{l}{round(T*1000):05d}.exr'
RATE=144e3*60;AREA=2074*868                                                                                            # rays a minute on 4 processors (measured here on 2: a tenth of the picture at 48 rays in 101 to 122 s)
def wood(TT,ls,spp,w_=1920):
    share=dict(F=1.,T=.17,I=.22,W=.16,H=.08);px=AREA*(w_/1920)**2;m=.4+sum(.35+px*spp*share[l]/RATE for l in ls for T in TT);return f"wood_{ls}{round(TT[0]*1000):05d} | python3 parts/P1/woodkeys.py {ls} {','.join(map(str,TT))} w={w_} spp={spp} out=wood | {m:.1f} | 8 | {' '.join(w(T,l) for T in TT for l in ls)}"
g=lambda L,n:[L[i:i+n] for i in range(0,len(L),n)]
ALL=times(15.6,28.6,.045,_ld)                                                                                          # the layers near the lens: ivy, trunk, wisteria
BACK=[14.4,15.4]+[T for T in ALL if T<24.2][::2]+[T for T in ALL if T>=24.2]                                           # the wood behind them, soft at first: half as many
if __name__=='__main__' and 'wood' in sys.argv:
    J=[]
    for T in order(BACK):J.append(wood([T],'F',24,1280) if T<17.6 else wood([T],'F',24 if T<21.5 else 36 if T<24.2 else 48 if T<26.5 else 64))
    K=[wood(t,l,48) for l,t0,t1 in(('I',16.3,18.),('TI',18.,20.6),('TIW',20.6,25.),('TIWH',25.,99)) for t in g(order([T for T in ALL if t0<=T<t1]),3 if l!='I' else 5)]
    n=0;O=[]                                                                                                           # mixed, so that a useful set of all layers comes first
    while J or K:O+=J[:max(1,round(len(J)/max(1,len(K))))];del J[:max(1,round(len(J)/max(1,len(K))))];O+=K[:1];del K[:1]
    open(ME+'/jobs_wood.txt','w').write('# to be added at the end of jobs.txt after the file in needs2.txt has been sent\n'+'\n'.join(O)+'\n');open(ME+'/needs2.txt','w').write('parts/P1/f/woods.blend\n')
    q=[x for j in O for x in j.split('|')[4].split()];assert len(q)==len(set(q)) and len({j.split('|')[0] for j in O})==len(O);print(len(O),'jobs',round(sum(float(j.split('|')[2]) for j in O)),'minutes, longest',max(float(j.split('|')[2]) for j in O),'pictures',len(q),'F',len(BACK));print('\n'.join(x[:170] for x in O[:9]));sys.exit()
if __name__=='__main__':
    J=[flora(0.,'P',8,16),flora(0.,'BFN',8,16)]                                                                         # the first two and a half seconds rest on this one: more rays
    J+=[flora(T,'PBFN') for T in order([T for T in FLORA if T<11.5])]                                                   # sent off first; everything after this is only ever added at the end
    if 'far' in sys.argv:
        g=lambda L,n:[L[i:i+n] for i in range(0,len(L),n)];A=[T for T in FLORA if 11.5<=T<16.2];B=[T for T in FLORA if 16.2<=T<22.6];C=[T for T in FLORA if T>=22.6]
        J+=[flora(t,'PBFN') for t in g(order(A),2)]+[flora(t,'PM',4,16) for t in g(order(B),3)]+[flora(t,'P',4,24) for t in g(order(C),4)]
    open(ME+'/jobs.txt','w').write('# name | command, run in one_drop | minutes on 4 processors | gigabytes | result files\n'+'\n'.join(J)+'\n')
    n=['parts/P1/N/'+x for x in('dew.pkl.gz','plant.pkl.gz','drop_raw.npz','off.json','lines.npz')]+sorted(os.path.relpath(p,H+'/data') for d in('maps','moth') for p in glob.glob(f'{H}/data/parts/P1/N/{d}/*'));open(ME+'/needs.txt','w').write('\n'.join(n)+'\n')
    print(len(J),'jobs',sum(float(j.split('|')[2]) for j in J),'minutes; needs',len(n),'files',sum(os.path.getsize(H+'/data/'+p) for p in n)/1e6,'MB');print('\n'.join(J[:4]))
