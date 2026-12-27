"""The lights in the field. Each of the song's four chords makes the field stand and swing in its own figure, the way sand shows it on a sounding plate:
the lights are shaken off the places that move and come to rest where it is still. So what you see is a drawing of the stillness.
python3 lights.py  →  build/lights.npy (15 a second, from T0 to T1)"""
import numpy as np,os,sys,clock
HERE=os.path.dirname(os.path.abspath(__file__));T0,T1,FPS=92.,252.,15;N=46000;RP,RI=17.,75.
Z=np.load(HERE+'/heard.npz')
# chord: how many-fold, and its notes as (semitones above the root, angular order, strength)
FOLD=(12,8,10,14);TONES=((0,3,7,12),(0,4,7,12),(0,4,7,12),(0,3,7,12));ROOT=(1,4,9,6)
def figure(k,r,th,t,w,deep=1.):
    """how the field swings at a place, and which way it changes: chord k, w = strength of root, third, fifth, octave"""
    n=FOLD[k];base=2*np.pi/30*2**(((ROOT[k]-1)%12)/36.);u=np.zeros_like(r);ur=u.copy();ut=u.copy()
    for j,(s,m) in enumerate(zip(TONES[k],(0,n,n,2*n))):
        ka=base*2**(s/12.)*deep;ph=(.0,1.1,2.6,.4)[j]+.22*np.sin(t*.31+j*2+k);a=ka*(r-RP)+ph;c,q=np.cos(a),np.sin(a);tw=(0,.0030,-.0036,.0018)[j]*np.sin(t*.11+j*.5+1);b=m*(th+tw*(r-RP));cc,sc=np.cos(b),np.sin(b);u+=w[j]*c*cc;ur-=w[j]*(ka*q*cc+c*sc*m*tw);ut-=w[j]*m*c*sc
    return u,ur,ut/np.maximum(r,1)
def main():
    g=np.random.default_rng(4);r=np.sqrt(g.uniform(RP**2,RI**2,N));a=g.uniform(0,2*np.pi,N);p=np.stack([r*np.cos(a),r*np.sin(a)],1).astype('f4');life=g.uniform(0,1,N).astype('f4');span=g.uniform(9,18,N).astype('f4')
    low,mid,al=[Z[k].astype('f4') for k in('low','mid','all')];slow=np.convolve(al,np.ones(24)/24,'same');kick=np.clip(low-np.convolve(low,np.ones(30)/30,'same'),0,1);notes=Z['notes'].astype('f4');CH=Z['chords'];n=int((T1-T0)*FPS);out=np.lib.format.open_memmap(HERE+'/build/lights.tmp.npy','w+','f2',(n,N,3));dt=1/30.;W=np.array([.6,1.,.9,.5]);kk=0;vis=np.zeros(4)
    for f in range(n*2):
        t=T0+f*dt;i=min(int(t*60),len(al)-1);k=int(CH[np.searchsorted(CH[:,0],t,'right')-1][1]);nn=notes[min(int(t*30),len(notes)-1)]
        s=np.array([max(nn[(ROOT[k]+x-9)%12+12*o] for o in range(1,5) if (ROOT[k]+x-9)%12+12*o<67) for x in TONES[k][:3]]);s=.35+.9*s/(s.max()+1e-3);W+=(np.r_[s*[.62,1.15,1.0],.30+.35*float(np.clip(mid[i],0,1))]-W)*.05;deep=clock.deep(t);rp=clock.pool(t)
        r=np.hypot(p[:,0],p[:,1])+1e-4;th=np.arctan2(p[:,1],p[:,0]);u,ur,ut=figure(k,r,th,t,W,deep);g2=ur*ur+ut*ut+.0035
        E=float(np.clip(slow[i]*1.25-.10,0,1));calm=float(np.clip((t-140)/12,0,1));go=E*(.25+.75*calm)*3.2
        dr=-u*ur/g2;dq=-u*ut/g2;m=np.sqrt(dr*dr+dq*dq)+1e-6;lim=np.minimum(m,2.6)/m;dr*=lim*go;dq*=lim*go
        er=np.stack([p[:,0]/r,p[:,1]/r],1);et=np.stack([-er[:,1],er[:,0]],1);v=er*dr[:,None]+et*dq[:,None]
        # wandering like fireflies when nothing holds them; a tremble on every low drum
        wx=np.sin(p[:,1]*.11+t*.23+life*3)+np.sin(p[:,1]*.29-t*.31+p[:,0]*.07),np.sin(p[:,0]*.13-t*.19+life*5)+np.sin(p[:,0]*.23+t*.27);v+=np.stack(wx,1)*(.22+.5*(1-calm))*(1-.75*E*calm)
        v+=g.normal(size=(N,2)).astype('f4')*(np.minimum(np.abs(u),1)*E*2.2+kick[i]*3.0*E+.15)[:,None]
        gm=np.sqrt(ur*ur+ut*ut)+1e-4;tn=(er*(-ut/gm)[:,None]+et*(ur/gm)[:,None]);v+=tn*(g.normal(size=N)*9.*np.clip(1-np.abs(u)*3,0,1)*E*calm)[:,None]
        p+=(v*dt).astype('f4');r=np.hypot(p[:,0],p[:,1]);f_=np.where(r<rp+.4,(rp+.4)/r,np.where(r>RI,RI/r,1));p*=f_[:,None].astype('f4')
        life+=dt/span;d=np.where(life>=1)[0]
        if len(d):life[d]-=1;q=np.sqrt(g.uniform(RP**2,RI**2,len(d)));a=g.uniform(0,2*np.pi,len(d));p[d,0]=q*np.cos(a);p[d,1]=q*np.sin(a)
        if f%2==0:h=np.minimum(life*6,(1-life)*6).clip(0,1);out[f//2,:,:2]=p;out[f//2,:,2]=h
    out.flush();os.replace(HERE+'/build/lights.tmp.npy',HERE+'/build/lights.npy');print('lights ready',out.shape)
_M=None
def at(T,n=N):
    """x z strength of the first n lights at T"""
    global _M
    if _M is None:_M=np.load(HERE+'/build/lights.npy',mmap_mode='r')
    q=np.clip((T-T0)*FPS,0,len(_M)-1.001);i=int(q);f=q-i;a=np.array(_M[i,:n],'f4');b=np.array(_M[i+1,:n],'f4');far=np.abs(a[:,:2]-b[:,:2]).max(1)>3;c=a+(b-a)*f;c[far]=(a if f<.5 else b)[far];return c
if __name__=='__main__':main()
