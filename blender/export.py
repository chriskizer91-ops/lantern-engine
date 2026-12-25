"""turn one rendered place into textures the game can relight"""
from post import *
import zlib,os
from PIL import Image
from scipy.ndimage import distance_transform_edt
def webp(a,p,q,gray=False):Image.fromarray(a).save(p,'WEBP',quality=q,method=5)
G=2.4
def enc(L,M,G):return (np.clip(L/M,0,1)**(1/G)*255+.5+(np.random.default_rng(1).random(L.shape,np.float32)-.5)*.0).astype(np.uint8)
def main(n,W,q=91):
    os.makedirs('web',exist_ok=True);J,D,L,alb,nrm=get(n,W)
    if 'garl' in L:L['tree']=L['tree']+L.pop('garl')*.46;J['groups'].remove('garl')
    H=D['Combined.A'].shape[0];S=W/2560;out=dict(name=n,W=W,H=H,layers={});al=np.clip(D['Combined.A'],0,1);tot=0
    zk=[k for k in D if k.startswith('Depth')][0];Z=np.where(D[zk]>9e3,1e5,D[zk]).astype(np.float32)
    # planar depth -> keep as distance along the view axis
    big={'night':1.}
    for g in J['groups']:
        A=L[g];mx=A.max(-1);thr=.0011 if g in('night','aur','dawn') else .0009;m=mx>thr
        ys=np.where(m.sum(1)>W*.004)[0];xs=np.where(m.sum(0)>H*.004)[0]
        if len(ys)==0:continue
        al8=lambda v,lim,up:min(lim,-(-v//8)*8) if up else v//8*8
        y0,y1,x0,x1=al8(ys[0],H,0),al8(ys[-1]+1,H,1),al8(xs[0],W,0),al8(xs[-1]+1,W,1)
        if g in('night','dawn'):x0=y0=0;x1=W;y1=H
        C=A[y0:y1,x0:x1];M=float(np.clip(np.percentile(C.max(-1),99.93 if g not in('night','aur') else 99.99)*1.15,.02,14.));k={'night':1.,'dawn':1.,'aur':.5}.get(g,.75);sz=(max(8,round((x1-x0)*k)),max(8,round((y1-y0)*k)));C=cv2.resize(C,sz,interpolation=cv2.INTER_AREA) if k<1 else C
        p=f'web/{n}_{g}.webp';g_=float(np.clip(np.log(M/.0008)/np.log(255/13),2.2,3.6));webp(enc(C,M,g_),p,q if g!='night' else q+3);b=os.path.getsize(p);tot+=b;out['layers'][g]=dict(M=M,g=g_,box=[x0/W,y0/H,x1/W,y1/H],size=list(sz),bytes=b)
    webp((al*255+.5).astype(np.uint8),f'web/{n}_alpha.webp',84);h2=(W//2,H//2)
    webp((np.sqrt(np.clip(cv2.resize(alb,h2,interpolation=cv2.INTER_AREA),0,1))*255+.5).astype(np.uint8),f'web/{n}_alb.webp',84);nn=cv2.resize(nrm,h2,interpolation=cv2.INTER_AREA);Rm=np.array(J['M'])[:3,:3]@np.diag([1,1,-1.]);nn=(nn@Rm.T).astype(np.float32);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-6;webp(((nn*.5+.5)*255+.5).astype(np.uint8),f'web/{n}_nrm.webp',88)
    # depth: 12-bit log distance, half size, predictor + deflate
    z=Z[::2,::2][:h2[1],:h2[0]];z=np.where(cv2.resize(al,h2,interpolation=cv2.INTER_AREA)<.35,1e5,z);lo,hi=1.2,6000.;q12=np.where(z>9e4,4095,np.clip(np.log(np.maximum(z,lo)/lo)/np.log(hi/lo)*4000,0,4000)).astype(np.int32);ok=q12<4095
    q12=np.where(q12<4095,q12,4095);a=np.zeros_like(q12);a[:,1:]=q12[:,:-1];b_=np.zeros_like(q12);b_[1:]=q12[:-1];c=np.zeros_like(q12);c[1:,1:]=q12[:-1,:-1];pr=np.where(c>=np.maximum(a,b_),np.minimum(a,b_),np.where(c<=np.minimum(a,b_),np.maximum(a,b_),a+b_-c));r=q12-pr;r=np.where(r>=0,r*2,-r*2-1).astype(np.uint16)
    raw=(r&255).astype(np.uint8).tobytes()+(r>>8).astype(np.uint8).tobytes();zz=zlib.compress(raw,9);open(f'web/{n}_depth.bin','wb').write(zz);out['depth']=[h2[0],h2[1],lo,hi]
    # how much of every light reaches the ground, on the walking grid
    hg=J['height'];N=hg['n'];hz=np.array(hg['z'],float).reshape(N,N);X,Y=np.meshgrid(hg['x0']+np.arange(N)*hg['step'],hg['y0']+np.arange(N)*hg['step']);
    X,Y=X.T,Y.T  # stored x first
    Mx=np.array(J['M']);R=Mx[:3,:3];t=Mx[:3,3];P=np.stack([X,Y,hz],-1)-t;c=P@R;d=-c[...,2];f=H/2/np.tan(np.radians(J['fov'])/2);px=W/2+c[...,0]/np.maximum(d,.1)*f;py=H/2-c[...,1]/np.maximum(d,.1)*f
    vis=(d>1.5)&(px>4)&(px<W-5)&(py>4)&(py<H-5);ix=np.clip(px,0,W-1).astype(int);iy=np.clip(py,0,H-1).astype(int);zs=Z[iy,ix];vis&=np.abs(zs-d)<.09*d+.12;print(n,'ground cells seen',int(vis.sum()));lum=np.array([.25,.6,.15]);sg=max(1.,3*S);gr={}
    for g in J['groups']:
        E=cv2.GaussianBlur((L[g]/np.maximum(alb,.08)).astype(np.float32),(0,0),sg);C=E[iy,ix];w=np.where(vis,C@lum,np.nan);ii=distance_transform_edt(~vis,return_distances=False,return_indices=True);w=w[ii[0],ii[1]];w=cv2.GaussianBlur(w.astype(np.float32),(0,0),.7);mx=float(np.percentile(w,99.8))+1e-6
        m=vis&(w>mx*.05);cl=C[m].mean(0) if m.sum()>3 else np.ones(3);cl=cl/(cl@lum+1e-9);gr[g]=dict(m=mx,c=[round(float(v),3) for v in cl],d=np.round(np.clip(w/mx,0,1)**(1/G)*255).astype(int).reshape(-1).tolist())
    out['grid']=gr;J2={k:v for k,v in J.items()};J2['hz']=np.round(hz*100).astype(int).reshape(-1).tolist();J2['height']={k:v for k,v in hg.items() if k!='z'};out.update({k:v for k,v in J2.items() if k not in('W','H')});json.dump(out,open(f'web/{n}.json','w'),separators=(',',':'))
    al_=sum(os.path.getsize('web/'+f) for f in os.listdir('web') if f.startswith(n+'_') or f==n+'.json');print(n,'total KB',al_//1024,{g:(round(v['M'],3),v['size'],v['bytes']//1024) for g,v in out['layers'].items()},'depth',len(zz)//1024)
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
