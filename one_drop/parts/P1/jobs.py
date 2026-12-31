"""writes parts/P1/jobs.txt (what the helper sessions draw) and needs.txt (what they need for it).   python3 parts/P1/jobs.py
   the moments of the key pictures are evenly spaced in how much the picture grows. a useful coarse set (every fourth) comes first, then the ones between"""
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
if __name__=='__main__':
    J=[flora(0.,'P',8,16),flora(0.,'BFN',8,16)]                                                                         # the first two and a half seconds rest on this one: more rays
    J+=[flora(T,'PBFN') for T in order([T for T in FLORA if T<11.5])]                                                   # sent off first; everything after this is only ever added at the end
    if 'far' in sys.argv:
        g=lambda L,n:[L[i:i+n] for i in range(0,len(L),n)];A=[T for T in FLORA if 11.5<=T<16.2];B=[T for T in FLORA if 16.2<=T<22.6];C=[T for T in FLORA if T>=22.6]
        J+=[flora(t,'PBFN') for t in g(order(A),2)]+[flora(t,'PM',4,16) for t in g(order(B),3)]+[flora(t,'P',4,24) for t in g(order(C),4)]
    open(ME+'/jobs.txt','w').write('# name | command, run in one_drop | minutes on 4 processors | gigabytes | result files\n'+'\n'.join(J)+'\n')
    n=['parts/P1/N/'+x for x in('dew.pkl.gz','plant.pkl.gz','drop_raw.npz','off.json','lines.npz')]+sorted(os.path.relpath(p,H+'/data') for d in('maps','moth') for p in glob.glob(f'{H}/data/parts/P1/N/{d}/*'));open(ME+'/needs.txt','w').write('\n'.join(n)+'\n')
    print(len(J),'jobs',sum(float(j.split('|')[2]) for j in J),'minutes; needs',len(n),'files',sum(os.path.getsize(H+'/data/'+p) for p in n)/1e6,'MB');print('\n'.join(J[:4]))
