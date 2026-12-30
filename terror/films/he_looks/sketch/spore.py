exec(open('/tmp/claude-0/s/937269759220/scratchpad/quality/h2.py').read())
def spores(starts,N=26000,seed=3,fall=.42,t=0.,wide=1.):
    """dust that pours from under each shelf, falls, curls and drifts: places and how far along each speck is"""
    r=np.random.default_rng(seed);L=[];per=N//len(starts)
    for i,(p0,R) in enumerate(starts):
        a=(r.random(per)-.5)*2.6;q=np.sqrt(r.random(per))*R*.92;b=p0+(q*np.cos(a))[:,None]*n0+(q*np.sin(a))[:,None]*s0;u=(r.random(per)+t*.12)%1.;s=u**1.15*fall
        w1=2*np.pi*(s/.16+i*.37+t*.05);k=(s/.30)**1.5*wide
        d=(np.sin(w1+a*1.3)*.045*k+.10*k*(s/.42))[:,None]*s0+((np.cos(w1*.8+a)*.040+.035)*k)[:,None]*n0+(-s+.012*np.sin(w1*1.7+a*2))[:,None]*A([0,1.,0])
        d+=r.normal(size=(per,3))*(.0012+.010*k)[:,None];L.append(np.c_[b+d+A([0,-.012,0]),u])
    return np.concatenate(L)
def dust(x,cam,P,Lp,col=(1.,.72,.34),amt=1.,W=None):
    """put the specks into a finished light picture: only where the lamp reaches them, softer when out of focus"""
    Hh,W=x.shape[:2];e,X,Y,Z=[A(cam[i:i+3],float) for i in(0,3,6,9)];tw,lens,foc=float(cam[12]),float(cam[13]),float(cam[14]);d=P[:,:3]-e;z=d@Z;ok=z>.03;d,z,u=d[ok],z[ok],P[ok,3];Q=P[ok,:3]
    lit=w.sees(Q,np.broadcast_to(A(Lp),Q.shape))>.999;vis=w.sees(np.broadcast_to(e,Q.shape),Q)>.995;k=lit&vis;d,z,u,Q=d[k],z[k],u[k],Q[k]
    px=(d@X/z/tw+1)*W/2;py=Hh/2-d@Y/z/tw*W/2;v=Q-A(Lp);v/=np.linalg.norm(v,axis=1,keepdims=True);c=-(d/np.linalg.norm(d,axis=1,keepdims=True)*v).sum(1);g=.55;ph=(1-g*g)/(1+g*g-2*g*c)**1.5
    br=lens*np.abs(1/z-1/foc)*W/2/tw;out=np.zeros((Hh,W),np.float32)
    lay=[(0,1.2),(1.2,3),(3,7),(7,99)]
    for a,b in lay:
        m=(br>=a)&(br<b)&(px>=0)&(px<W-1)&(py>=0)&(py<Hh-1);im=np.zeros((Hh,W),np.float32)
        if not m.any():continue
        ix,iy=px[m],py[m];x0,y0=ix.astype(int),iy.astype(int);fx,fy=ix-x0,iy-y0;val=(ph[m]*np.minimum(1,u[m]*14)*(1-u[m])**.8*(.30/z[m])**2).astype(np.float32)
        for ox,oy,q in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):np.add.at(im,(y0+oy,x0+ox),val*q)
        sg=max(.7*W/1280,(a+min(b,12))/2*.55);out+=cv2.GaussianBlur(im,(0,0),sg)
    out=out*(W/1280)**2;veil=cv2.GaussianBlur(out,(0,0),5*W/1280);print('lit specks',int(k.sum()),'of',len(ok),'max',out.max(),flush=True)
    return x+(out*.45+veil*1.1)[...,None]*np.float32(col)*amt
