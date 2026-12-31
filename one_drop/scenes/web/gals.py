"""galaxies for a simulated box: one in the middle of every halo, companions where matter is dense, small ones strung along the threads.
python3 gals.py NAME [per_Mpc3]  → data/web/NAME_gals.npz : p (Mpc), L (1 = a galaxy like ours, L*), red (0 blue … 1 gold), rho"""
import sys,json,time,numpy as np;from lib import *
def lum(r,n,lo,hi,al=-1.15):
    """n draws of a Schechter law between lo and hi L*"""
    x=np.geomspace(lo,hi,400);f=x**al*np.exp(-x);c=np.concatenate([[0],np.cumsum(.5*(f[1:]+f[:-1])*np.diff(x))]);return np.interp(r.random(n)*c[-1],c,x)
def make(name,dens=.02,seed=2,lo=.02):
    I=json.load(open(f'{D}/{name}.json'));L=I['L'];x=np.load(f'{D}/{name}_pos.npy',mmap_mode='r');rho=np.load(f'{D}/{name}_rho.npy');H=np.load(f'{D}/{name}_halos.npz');M=H['M'].astype(float);r=np.random.default_rng(seed);V=L**3;mp=float(H['mp']);h=L/I['N']
    k=M>1.4e12;M=M[k];Lc=np.where(M<1e13,.18*(M/1e12)**.9,1.43*(M/1e13)**.33)*10**(r.normal(0,.14,len(M)));pc=H['p'][k];print('middle galaxies',len(M),len(M)/V)
    n=int(dens*V)-len(M)
    # companions follow the matter in dense places; small galaxies follow the threads. chance for a particle ∝ min(rho,60)^.35 above the average, falling fast in the empty places
    w=np.where(rho>2,1.15-.65*np.clip(np.log10(np.maximum(rho,1e-3)/10)/1.8,0,1),.55*np.maximum(rho/2,0)**1.1).astype(np.float32);c=np.cumsum(w,dtype=np.float64);j=np.searchsorted(c,np.sort(r.random(n))*c[-1]);ps=np.asarray(x[np.unique(j)]);
    j,cnt=np.unique(j,return_counts=True);j=np.repeat(j,cnt);ps=np.asarray(x[j])+r.normal(0,.35*h*np.clip(rho[j],.3,30)[:,None]**(-1/3),(len(j),3)).astype(np.float32);rs=rho[j]
    hi=np.clip(.12*np.maximum(rs,.01)**.4,.06,1.3);u=r.random(len(j));x0=np.geomspace(lo,4,300);f=x0**-1.15*np.exp(-x0);cf=np.concatenate([[0],np.cumsum(.5*(f[1:]+f[:-1])*np.diff(x0))]);ls=np.interp(u*np.interp(hi,x0,cf),cf,x0)
    rc=np.empty(len(pc),np.float32);t=json.load(open(f'{D}/{name}.json'));rc=np.clip(M/mp/ (4/3*np.pi*(2*H['r'][k]/h)**3),5,400).astype(np.float32)
    p=np.concatenate([pc,ps]).astype(np.float32);l=np.concatenate([Lc,ls]).astype(np.float32);ro=np.concatenate([np.maximum(rc,(M/3e12)**.8*8),rs]).astype(np.float32);redp=np.clip(.12+.26*np.log10(np.maximum(ro,.1))+.12*np.log10(np.maximum(l,.01)),.05,.95);u=r.random(len(p));red=np.where(u<redp,r.beta(6,2,len(p)),r.beta(2,5,len(p))).astype(np.float32)
    np.savez(f'{D}/{name}_gals.npz',p=np.mod(p,L),L=l,red=red,rho=ro);print('galaxies',len(p),'per Mpc3',len(p)/V,'brighter than L*',(l>1).sum()/V)
if __name__=='__main__':make(sys.argv[1],float((sys.argv+[.02])[2]))
