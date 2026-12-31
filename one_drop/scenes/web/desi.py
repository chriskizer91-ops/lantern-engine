"""how real is our simulated web? the clumping of its galaxies beside the clumping of real DESI galaxies (projected correlation, free of speed smearing).
python3 desi.py   → numbers on screen and data/web/desi_check.json"""
import sys,json,time,numpy as np;from numba import njit,prange;from lib import *;from astropy.io import fits
Om=.3153;zg=np.linspace(0,.6,3001);Ez=np.sqrt(Om*(1+zg)**3+1-Om);Dg=np.concatenate([[0],np.cumsum(.5*(1/Ez[1:]+1/Ez[:-1])*np.diff(zg))])*299792.458/67.36
@njit(parallel=True,cache=True)
def pairs(a,b,wa,wb,start,cell,lo,nc,edges,pmax,npi):
    """a: points, b sorted into cells. counts in (rp,pi); line of sight = middle of the pair"""
    nb=len(edges)-1;T=16;H=np.zeros((T,nb,npi));R=cell;e2=edges**2
    for t in prange(T):
        for i in range(t,len(a),T):
            x=a[i];c0=int((x[0]-lo[0])/R);c1=int((x[1]-lo[1])/R);c2=int((x[2]-lo[2])/R)
            for u in range(max(0,c0-1),min(nc[0],c0+2)):
                for v in range(max(0,c1-1),min(nc[1],c1+2)):
                    for w in range(max(0,c2-1),min(nc[2],c2+2)):
                        q=(u*nc[1]+v)*nc[2]+w
                        for j in range(start[q],start[q+1]):
                            d0=b[j,0]-x[0];d1=b[j,1]-x[1];d2=b[j,2]-x[2];s2=d0*d0+d1*d1+d2*d2
                            if s2<1e-10 or s2>R*R:continue
                            l0=b[j,0]+x[0];l1=b[j,1]+x[1];l2=b[j,2]+x[2];ll=l0*l0+l1*l1+l2*l2;p=abs(d0*l0+d1*l1+d2*l2)/np.sqrt(ll)
                            if p>=pmax:continue
                            r2=s2-p*p
                            if r2<e2[0] or r2>=e2[nb]:continue
                            k=0
                            while r2>=e2[k+1]:k+=1
                            H[t,k,int(p/pmax*npi)]+=wa[i]*wb[j]
    return H.sum(0)
def count(a,wa,b,wb,edges,pmax=40.,npi=20):
    cell=np.sqrt(pmax**2+edges[-1]**2)+1e-3;lo=np.minimum(a.min(0),b.min(0))-1;nc=((np.maximum(a.max(0),b.max(0))-lo)/cell).astype(np.int64)+1;i=((b-lo)/cell).astype(np.int64);k=(i[:,0]*nc[1]+i[:,1])*nc[2]+i[:,2];o=np.argsort(k);s=np.searchsorted(k[o],np.arange(nc.prod()+1));return pairs(a,b[o],wa,wb[o],s,cell,lo,nc,edges,pmax,npi)
E_=np.geomspace(.5,25,12);PM=40.
def wp(d,wd,r,wr):
    f=wd.sum()/wr.sum();DD=count(d,wd,d,wd,E_);DR=count(d,wd,r,wr,E_)*f;RR=count(r[:len(r)//2],wr[:len(r)//2],r[len(r)//2:],wr[len(r)//2:],E_)*4*f*f;x=(DD-2*DR+RR)/np.maximum(RR,1);return 2*x.sum(1)*PM/20
def main():
    rg=np.random.default_rng(4);out={};Z1,Z2=.12,.20
    h=fits.open(D+'/desi_ngc.fits',memmap=True)[1].data;z=np.asarray(h['Z']);ra=np.asarray(h['RA']);de=np.asarray(h['DEC']);fr=np.asarray(h['flux_r_dered']);w=np.asarray(h['WEIGHT']);box=(ra>120)&(ra<270)&(de>-8)&(de<12)
    Dc=lambda z:np.interp(z,zg,Dg);M=22.5-2.5*np.log10(np.maximum(fr,1e-9))-5*np.log10(Dc(z)*(1+z)*1e5)-1.0*z;s=box&(z>Z1)&(z<Z2)&(M<-21.6);sh=box&(z>.24)&(z<.45);print('real DESI galaxies',s.sum(),'mask points',sh.sum())
    sph=lambda ra,de:np.stack([np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))],-1)
    A=(np.radians(150)*(np.sin(np.radians(12))-np.sin(np.radians(-8))));vol=A/3*(Dc(Z2)**3-Dc(Z1)**3);nd=w[s].sum()/vol;print('density upper bound',nd)
    d=(sph(ra[s],de[s])*Dc(z[s])[:,None]);wd=w[s].astype(float);j=np.where(sh)[0];j=rg.choice(j,min(len(j),6*s.sum()),False);u=rg.random(len(j));dr=(Dc(Z1)**3+u*(Dc(Z2)**3-Dc(Z1)**3))**(1/3);r=sph(ra[j],de[j])*dr[:,None];wr=w[j].astype(float)
    k=rg.permutation(len(d))[:60000];d,wd=d[k],wd[k];m=rg.permutation(len(r))[:300000];r,wr=r[m],wr[m];t=time.time();a=wp(d,wd,r,wr);print('real',np.round(a,1),time.time()-t,flush=True)
    G=np.load(f'{D}/web384_gals.npz');L=600.
    for n in(.0007,):
        o=np.argsort(-G['L'])[:int(n*L**3)];p=G['p'][o].astype(float);print('ours: faintest',G['L'][o[-1]]);q=p+np.array([0,0,1e5]);q=q[rg.permutation(len(q))[:120000]];R=rg.random((400000,3))*L+np.array([0,0,1e5]);b=wp(q,np.ones(len(q)),R,np.ones(len(R)));print('ours',np.round(b,1),time.time()-t)
    rp=np.sqrt(E_[1:]*E_[:-1]);json.dump(dict(rp_Mpc=rp.tolist(),desi=a.tolist(),ours=b.tolist(),n_desi=int(s.sum())),open(D+'/desi_check.json','w'));print(' rp  real ours ratio');[print(f'{x:6.2f} {y:7.1f} {v:7.1f} {v/y:5.2f}') for x,y,v in zip(rp,a,b)]
main()
