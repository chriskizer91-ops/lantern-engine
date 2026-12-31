"""look at every big knot of the simulated universe from all sides and find the view whose threads leave near 20, 95, 160, 235, 310 degrees"""
import sys,json,time,numpy as np;from lib import *
WANT=np.array([20,95,160,235,310.]);NA=72
def views(n=300):
    i=np.arange(n)+.5;c=1-2*i/n;a=np.pi*(1+5**.5)*i;s=np.sqrt(1-c*c);z=np.stack([s*np.cos(a),s*np.sin(a),c],1);u=np.where(np.abs(z[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]);x=np.cross(z,u);x/=np.linalg.norm(x,axis=1)[:,None];return z,x,np.cross(x,z)            # ahead, right, up
def score(h):
    """h (rings, NA): light round the knot. returns best score, roll (degrees), profile"""
    a=h/np.maximum(h.mean(1,keepdims=True),1e-9);k=np.array([.25,.5,.25]);a=sum(k[j]*np.roll(a,j-1,1) for j in range(3));c=np.clip(np.log2(np.maximum(a,.2)),-1.3,1.6);best=(-9,)
    ang=(np.arange(NA)+.5)*360/NA-180;gap=(WANT+np.roll(WANT+0,-1)+np.array([0,0,0,0,360]))/2%360
    for r in range(NA):
        at=lambda T:c[:,np.round((T-r*5+180)/5-.5).astype(int)%NA]
        t=at(WANT);g=.5*at(gap)+.25*at(gap-12)+.25*at(gap+12);w=np.array([1,1.2,1.2,1,.7][:len(h)]);w/=w.sum();T=(w[:,None]*t).sum(0);G=(w[:,None]*g).sum(0);s=T.mean()+1.*T.min()-G.mean()-.4*G.max()
        if s>best[0]:best=(s,r*5,T,G)
    return best
if __name__=='__main__':
    name=sys.argv[1];I=json.load(open(f'{D}/{name}.json'));L=I['L'];x=np.load(f'{D}/{name}_pos.npy',mmap_mode='r');rho=np.load(f'{D}/{name}_rho.npy',mmap_mode='r');H=np.load(f'{D}/{name}_halos.npz');o=np.argsort(-H['M'])[:int(sys.argv[2])]
    r=np.random.default_rng(1);k=np.where(np.asarray(rho)>4)[0];k=np.sort(r.choice(k,min(len(k),6_000_000),False));y=np.asarray(x[k]);w=np.clip(np.asarray(rho[k]),0,60)**.5;print('points',len(y),flush=True)
    NV=int((sys.argv+[300])[3]);z,X,Y=views(NV);RU=np.concatenate([X,Y],1).astype(np.float32);re=np.array([6,12,20,31,45,62],np.float32);out=[];t=time.time()
    from scipy.spatial import cKDTree;tr=cKDTree(np.mod(y,L*.9999999),boxsize=L)
    for q,h in enumerate(o):
        c=H['p'][h];j=np.array(tr.query_ball_point(c%L,75.));d=y[j]-c;d-=L*np.round(d/L);d=d.astype(np.float32);ww=(w[j]*np.exp(-.5*((d**2).sum(1)/45.**2))).astype(np.float32);b=np.empty((len(z),len(re)-1,NA),np.float32);W.rings(d,ww,len(d),RU,len(z),re,len(re)-1,NA,b)
        for v in range(len(z)):s=score(b[v]);out.append((s[0],int(h),v,s[1],*s[2],*s[3]))
        if q%20==0:print(q,time.time()-t,max(out)[:4],flush=True)
    out=np.array(sorted(out,key=lambda a:-a[0])[:4000]);np.save(f'{D}/{name}_seek{NV}.npy',out)
    seen=[]
    if NV>300:
        for h in o:
            b=[a for a in out if a[1]==h][:4]
            for a in b:print(f'{a[0]:.2f} {h},{int(a[2])},{a[3]:.0f}  M {H["M"][h]:.1e}',np.round(a[4:9],2),np.round(a[9:14],2))
        sys.exit()
    for a in out:
        if int(a[1]) in seen:continue
        seen.append(int(a[1]));h=int(a[1]);print(f'score {a[0]:.2f} halo {h} M {H["M"][h]:.2e} rank {np.where(o==h)[0][0]} view {int(a[2])} roll {a[3]:.0f} threads',np.round(a[4:9],2),'gaps',np.round(a[9:14],2))
        if len(seen)>=24:break
