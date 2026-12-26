# another painter altogether: numpy only. Reads the saved triangles and paints them from a new side.
import numpy as np, json, base64, io, sys
from PIL import Image
D='/tmp/claude-0/s/342291951561/scratchpad/witches/export/'
def load(k):
    M=json.load(open(D+k+'_meta.json'));P=json.load(open(D+k+'_pics.json'));P={a:np.asarray(Image.open(io.BytesIO(base64.b64decode(b.split(',')[1]))).convert('RGBA'),np.float32)/255 for a,b in P.items()}
    F=np.fromfile(D+k+'_frame.bin',np.float32).reshape(-1,6);S=open(D+k+'_static.bin','rb').read();o=0;f=0;out=[]
    for m in M:
        v=F[f:f+m['v']];f+=m['v']
        if m['i']: idx=np.frombuffer(S,np.uint32,m['i'],o).reshape(-1,3);o+=m['i']*4
        else: idx=np.arange(m['v']).reshape(-1,3)
        uv=np.frombuffer(S,np.float32,m['v']*2,o).reshape(-1,2);o+=m['v']*8;out.append((m,v,idx,uv))
    return out,P
def paint(k,cam,look,H=816,W=800,fov=30):
    parts,P=load(k);cam=np.array(cam,float);look=np.array(look,float);z=(cam-look);z/=np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x);f=H/2/np.tan(np.radians(fov/2))
    zb=np.full(H*W,1e9);cb=np.zeros((H*W,3));cb[:]=(.36,.34,.42);L=np.array([-.6,.5,.6]);L/=np.linalg.norm(L);rng=np.random.default_rng(1);bad=0;nt=0;amax=0
    for m,v,idx,uv in parts:
        if m['transparent'] and m['opacity']<.3: continue
        a,b,c=v[idx[:,0],:3],v[idx[:,1],:3],v[idx[:,2],:3];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;nt+=len(idx);bad+=int((~np.isfinite(ar)).sum());amax=max(amax,ar.max()*1e4)
        d=np.linalg.norm(a-cam,axis=1);n=np.clip(ar*(f/d)**2*3,1,400).astype(int);t=np.repeat(np.arange(len(idx)),n);r1=np.sqrt(rng.random(len(t)));r2=rng.random(len(t));w=np.stack([1-r1,r1*(1-r2),r1*r2],1)
        I=idx[t];p=(v[I,:3]*w[...,None]).sum(1);nr=(v[I,3:]*w[...,None]).sum(1);U=(uv[I]*w[...,None]).sum(1);col=np.tile(np.array(m['color'],np.float32),(len(t),1));al=np.ones(len(t))
        def samp(T,U):
            h,wd=T.shape[:2];q=U*np.array(m['rep'][:2]) if m['rep'] else U;s=q[:,0];tt=q[:,1]
            if m['rep'] and m['rep'][2]==1002: s=np.abs((s%2+2)%2-1);s=1-s;tt=np.abs((tt%2+2)%2-1);tt=1-tt
            elif m['rep'] and m['rep'][2]==1001: s=np.clip(s,0,.9999);tt=np.clip(tt,0,.9999)
            else: s=s%1;tt=tt%1
            if not m['rep'] or m['rep'][3]: tt=1-tt
            return T[np.clip((tt*h).astype(int),0,h-1),np.clip((s*wd).astype(int),0,wd-1)]
        if m['map']: T=samp(P[m['map']],U);col=col*T[:,:3]**2.2;al=al*T[:,3]
        if m['alpha']: al=al*samp(P[m['alpha']],U)[:,1]
        keep=al>(m['alphaTest'] or (.35 if m['transparent'] else .0));p,nr,col=p[keep],nr[keep],col[keep]
        r=p-cam;X=r@x;Y=r@y;Z=-(r@z);u=(W/2+X/Z*f).astype(int);w2=(H/2-Y/Z*f).astype(int);ok=(u>=0)&(u<W)&(w2>=0)&(w2<H)&(Z>.05);pix=w2[ok]*W+u[ok];Z=Z[ok];nr=nr[ok];col=col[ok]
        nl=nr/np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-6);vd=(cam-p[ok]);vd/=np.linalg.norm(vd,axis=1,keepdims=True);nl*=np.sign((nl*vd).sum(1))[:,None];li=.45+1.6*np.clip(nl@L,0,1);c3=col*li[:,None]
        o=np.argsort(-Z,kind='stable');pix,Z,c3=pix[o],Z[o],c3[o];better=Z<zb[pix];pix,Z,c3=pix[better],Z[better],c3[better];zb[pix]=Z;cb[pix]=c3
    return (np.clip(cb,0,1)**(1/2.2)*255).astype(np.uint8).reshape(H,W,3),dict(tris=nt,not_finite=bad,biggest_cm2=round(float(amax),1),verts=sum(m['v'] for m,*_ in parts))
if __name__=='__main__':
    ims=[]
    for k,c in (('io',(-2.6,.9,3.6)),('kore',(-2.6,.9,3.6))): im,st=paint(k,c,(0,.95,0));ims.append(im);print(k,st)
    Image.fromarray(np.concatenate(ims,1)).save('/tmp/claude-0/s/342291951561/scratchpad/witches/keep_replay_numpy.jpg',quality=90)
