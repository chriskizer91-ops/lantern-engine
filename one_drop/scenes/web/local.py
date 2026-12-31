"""our own neighbourhood in the simulation: find the ripples of the young universe that grow, under gravity, into the galaxies we really see around us.
python3 local.py fit [rounds]   → data/web/local_lin.npy (128^3)      python3 local.py run N NG  → data/web/local384_pos.npy
box: 400 Mpc, home at (140,200,200), first axis points to Andromeda (the camera's side)"""
import sys,os,json,time,math,numpy as np;import pm
from pm import D,TH;L=400.;HOME=np.array([140.,200.,200.]);F=json.load(open(pm.HERE+'/../../facts.json'));e1=np.array(F['m31']);e1/=np.linalg.norm(e1);e2=np.cross([0,0,1.],e1);e2/=np.linalg.norm(e2);e3=np.cross(e1,e2);B=np.stack([e1,e2,e3])   # box = HOME + B @ icrs
tobox=lambda p:HOME+p@B.T
from scipy.special import gammaincc,exp1
def schechter(Mlim,Ms=-24.05):x=10**(-.4*(np.asarray(Mlim)-Ms));return exp1(np.maximum(x,1e-9))
MREF=-21.6
def select(d):
    """share of all galaxies brighter than MREF that the survey sees at distance d"""
    return schechter(np.minimum(11.75-5*np.log10(np.maximum(d,.1)*1e5),MREF))/schechter(MREF)
def smooth(g,R,n):
    K=pm.kgrid(n,L);return pm.irf(pm.rf(g)*np.exp(-.5*R*R*(K[0]**2+K[1]**2+K[2]**2)),n)
def cic(x,w,n):
    g=np.zeros(n**3);y=np.mod(x,L)*(n/L);i=np.floor(y).astype(int);f=y-i
    for a in range(8):o=[(a>>2)&1,(a>>1)&1,a&1];j=[(i[:,d]+o[d])%n for d in range(3)];ww=w*np.prod([f[:,d] if o[d] else 1-f[:,d] for d in range(3)],0);g+=np.bincount((j[0]*n+j[1])*n+j[2],ww,n**3)
    return g.reshape(n,n,n).astype(np.float32)
def target(n,R):
    z=np.load(D+'/real.npz');p=z['p'].astype(float);d=np.linalg.norm(p,axis=1);k=z['main']&(z['MK']<MREF)&(d>2);p,d=p[k],d[k];x=tobox(p);ok=((x>0)&(x<L)).all(1);x,d=x[ok],d[ok];w=1/np.maximum(select(d),.004)
    c=(np.arange(n)+0.)*L/n;G=np.stack(np.meshgrid(c,c,c,indexing='ij'),-1)-HOME;r=np.linalg.norm(G,axis=-1);from kit import V;gn,gc=np.array(F['galactic_north']),np.array(F['galactic_centre']);q=G@B;b=np.degrees(np.arcsin(np.clip(q@gn/np.maximum(r,.1),-1,1)));l=np.abs(np.degrees(np.arctan2(q@np.cross(gn,gc),q@gc)));mask=(np.abs(b)>np.where(l<30,8.,5.5))
    edge=np.min(np.minimum(G+HOME,L-G-HOME),-1);mask=(mask&(edge>6)&(r<270)).astype(np.float32);nb=.0083
    m=smooth(mask,R,n);g=smooth(cic(x,w,n)*mask,R,n)/(L/n)**3;S=np.maximum(select(np.maximum(r,2)),.004);ne=nb*S*(4*np.pi)**1.5*R**3
    inner=(r<110)&(m>.9);nb_=g[inner].mean()/1.0;rho=g/np.maximum(m,.3)/nb_;W=np.where(m>.5,(m-.5)*2,0)*1/(1+1.0/ne);W*=np.clip((edge-6)/20,0,1);print('mean density of galaxies per Mpc3 within 110 Mpc',nb_,'weights: r=50',W[(abs(r-50)<5)&(m>.95)].mean(),'r=150',W[(abs(r-150)<5)&(m>.95)].mean(),'r=220',W[(abs(r-220)<5)&(m>.95)&(edge>30)].mean())
    return rho,W.astype(np.float32),r
def fit(rounds=26,n=128,R=5.,seed=21):
    rho,W,r=target(n,R);yT=np.log(np.maximum(rho,.04))/1.15;w0=W>.75;d=pm.linear(n,L,seed);K=pm.kgrid(n,L);kk=np.sqrt(K[0]**2+K[1]**2+K[2]**2);k0,P0=pm.power();Pt=np.interp(np.maximum(kk,1e-3),k0,P0)*n**6/L**3;bins=np.geomspace(.02,2.,14);jb=np.digitize(kk.ravel(),bins);t=time.time();best=-1
    q=np.stack(np.meshgrid(*[np.arange(n)*L/n]*3,indexing='ij'),-1)
    for it in range(rounds+1):
        x,p=pm.start(d,n,L,.06);x,p=pm.evolve(x,p,n,L,2*n,.06,10,None);y=np.log(np.maximum(smooth(cic(x.astype(float),np.ones(len(x)),n),R,n),.03))
        # the target keeps its own average: compare shapes
        off=(W*(yT-y)).sum()/W.sum();res=W*(yT-y-np.clip(off,-.1,.1));a,b=yT[w0]-yT[w0].mean(),y[w0]-y[w0].mean();cc=(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum());print(f'round {it} agreement {cc:.3f} rms miss {np.sqrt((res[w0]**2).mean()):.3f} spread real {a.std():.2f} ours {b.std():.2f} {time.time()-t:.0f}s',flush=True)
        if cc>best:best=cc;np.save(D+'/local_lin.npy',d)
        if it==rounds:break
        rl=np.empty(len(x),np.float32);g=np.zeros((n,n,n+2),np.float32);g[:,:,:n]=res;pm.C.sample(np.ascontiguousarray((x*(n/L)).astype(np.float32)),len(x),g,n,rl)
        d=d+(.75 if it<12 else .5)*pm.rf(smooth(rl.reshape(n,n,n),2.5,n))
        a=np.bincount(jb,(np.abs(d)**2/Pt).ravel(),15)/np.maximum(np.bincount(jb,minlength=15),1);f=np.clip(a,.05,20)**-.5;f[0]=np.clip(f[0],.8,1.2);d*=f[jb].reshape(d.shape).astype(np.float32);d[0,0,0]=0
    print('best agreement',best)
def run(N,ng,seed=33):
    d=np.load(D+'/local_lin.npy');n=128;hi=pm.linear(N,L,seed)
    m=54;i=np.r_[0:m,-m+1:0];j=np.arange(m);hi[np.ix_(i,i,j)]=d[np.ix_(i,i,j)]*(N/n)**3
    x,p=pm.start(hi,N,L,.04);del hi,d;x,p=pm.evolve(x,p,N,L,ng,.04,32,lambda s:print(s,flush=True));np.save(f'{D}/local{N}_pos.npy',x);json.dump(dict(L=L,N=N,ng=ng,seed=seed,steps=32,a0=.04),open(f'{D}/local{N}.json','w'))
if __name__=='__main__':
    sys.path.insert(0,os.path.abspath(pm.HERE+'/../..'))
    if sys.argv[1]=='fit':fit(int((sys.argv+[26])[2]))
    else:run(int(sys.argv[2]),int(sys.argv[3]))
