"""makes every file the two stills need, from the web, in order. about 25 minutes, mostly downloads.   python3 prepare.py"""
import subprocess as sp,sys,os
r=lambda *a:sp.run([sys.executable,*a],check=True)
if __name__=='__main__':
    os.makedirs('/home/user/lantern-engine/one_drop/data/galaxies/work',exist_ok=True)
    r('sources.py','M101');r('pairs.py','N628','N1300','N1566','N1672','N4254','N4535','N1433')
    # NGC 1300: the Hubble outreach picture is laid on the sky wrongly in the archive (turned by about 45 degrees), so take the raw Hubble pictures instead
    from pairs import *
    n='N1300';ra,de,D,i,pa,R=G[n];R0=20.;N=int(2*R0/PX/.8);pc=19.0*1e3/206264.806;a=PX/pc*.8
    b=np.stack([hips(q,ra,de,N*a/3600,N,N)[::-1] for q in ('CDS/P/HST/I','CDS/P/HST/V','CDS/P/HST/B')],-1);b[~np.isfinite(b)|(b==0)]=np.nan;b=b-np.nanpercentile(b,2,axis=(0,1));b=b/np.nanpercentile(b,99.8,axis=(0,1))
    n2=int(2*R/PX);t=(np.arange(n2)+.5-n2/2)*PX;X,Y=np.meshgrid(t,t);p=np.radians(pa);Yc=Y*np.cos(np.radians(i));E=X*np.sin(p)-Yc*np.cos(p);Nn=X*np.cos(p)+Yc*np.sin(p);k=1/(PX*.8);o=np.load(DD+'pair_N1300.npy');o[...,:3]=cv2.remap(b.astype(np.float32),(-E*k+N/2-.5).astype(np.float32),(-Nn*k+N/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(np.nan,)*3);np.save(DD+'pair_N1300.npy',o)
    r('strips.py');r('-c',"from strips import field;field('N1433')");r('mw_maps.py');r('arms.py');r('m31_maps.py')
    f=DD+'gc_cat.txt'
    if not os.path.exists(f):open(f,'wb').write(S.get('https://raw.githubusercontent.com/bersavosh/GC_cat/master/gc_cat.txt',timeout=60).content)
    # the real hot, bright stars within 3500 parsecs
    from milkyway import to_gal,stars;p,M,c=stars();d=np.linalg.norm(p,axis=1);k=(d<3500)&(M<-3.5)&(c[:,2]>c[:,0]);q=to_gal(p[k]/1000);np.save(DD+'real_ob.npy',np.c_[q,10**(-.4*(M[k]-4.83))/1e9,c[k]])
