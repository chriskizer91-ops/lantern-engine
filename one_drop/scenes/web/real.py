"""the real galaxies around us: 2MRS (Huchra 2012, version 2.4, with its list of extra redshifts), groups by Lambert 2020, distances corrected with Cosmicflows-4 (Tully 2023).
gives data/web/real.npz: p (Mpc from the Sun, ICRS axes), MK, main (in the complete sample), gid, sig (group speed spread), type, jk (colour), ba, r (size kpc)"""
import os,sys,numpy as np,pandas as pd;from astropy.io import fits;from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(HERE+'/../../data/web');G=D+'/gh/';H0=75.
sph=lambda ra,de:np.stack([np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))],-1)
def gal2icrs(l,b):
    from astropy.coordinates import SkyCoord;import astropy.units as u;c=SkyCoord(l=l*u.deg,b=b*u.deg,frame='galactic').icrs;return sph(c.ra.deg,c.dec.deg)
def make():
    R=G+'2mass2dome-master/2mass_catalogue/';a=fits.getdata(R+'catalog/2mrs_1175_done.fits');b=fits.getdata(R+'extra/2mrs_extra_done.fits');f=lambda k:np.concatenate([np.asarray(a[k]),np.asarray(b[k])]);main=np.r_[np.ones(len(a),bool),np.zeros(len(b),bool)]
    ID=np.char.strip(f('TMID').astype(str));_,u=np.unique(ID,return_index=True);u=np.sort(u);ID=ID[u];main=main[u];g=lambda k:f(k)[u]
    n=sph(g('RA').astype(float),g('DEC').astype(float));v=g('V').astype(float);dip=gal2icrs(264.021,48.253);v=v+369.82*n@dip;K=g('MKTC').astype(float);K=np.where((K<0)|(K>20),g('MKC').astype(float),K)
    T=pd.read_csv(G+'2MRS_GroupCatalog_Dash-master/Table1.csv',skipinitialspace=True);M=pd.read_csv(G+'2MRS_GroupCatalog_Dash-master/Table3.csv',skipinitialspace=True);M.columns=[c.strip() for c in M.columns];T.columns=[c.strip() for c in T.columns]
    d=dict(zip(M['2MASS ID'].astype(str).str.strip(),M['Group ID'].astype(int)));gid=np.array([d.get(i,0) for i in ID]);print('galaxies',len(ID),'main',main.sum(),'in groups',(gid>0).sum(),'groups',len(T))
    gr=T.set_index('Group_ID');nG=sph(T.Ra.values,T.Dec.values);vG=T.V_cmb.values;sG=T.Dispersion.values;rG=np.maximum(T.R200.values,.25)
    # galaxies of the extra list that sit inside a known group
    t=cKDTree(nG);j=np.where(gid==0)[0];mx=.12
    for k,c in zip(j,t.query_ball_point(n[j],mx)):
        if not c:continue
        c=np.array(c);th=np.linalg.norm(nG[c]-n[k],axis=1)*np.maximum(vG[c],300)/H0;ok=(th<1.3*rG[c])&(np.abs(v[k]-vG[c])<np.maximum(2.5*sG[c],200))
        if ok.any():c=c[ok];gid[k]=T.Group_ID.values[c[np.argmin(th[ok]/rG[c])]]
    print('in groups with extras',(gid>0).sum());vs=v.copy();m=gid>0;vs[m]=gr.V_cmb.reindex(gid[m]).values
    keep=(vs>150)|(gid>0);vs=np.maximum(vs,60)
    # flows: Cosmicflows-4 groups with measured distances say how much of the speed is not expansion
    c4=pd.read_csv(G+'cosmic-void-phase-drift-main/data/external/cf4_groups_dist_le_150mpc.csv');n4=gal2icrs(c4.GLON.values,c4.GLAT.values);d4=c4.Dist.values/(1+c4.Vcmb.values/299792.);w=1/((d4*H0*c4.e_DMzp.values*.4605)**2+200.**2);pv=c4.Vcmb.values-H0*d4;ok=(np.abs(pv)<2500)&(c4.Vcmb>200);n4,d4,w,pv,v4=n4[ok],d4[ok],w[ok],pv[ok],c4.Vcmb.values[ok]
    t4=cKDTree(n4*(v4/H0)[:,None]);s=n*(vs/H0)[:,None];pec=np.zeros(len(n));U,inv=np.unique(np.round(s,3),axis=0,return_inverse=True);pu=np.zeros(len(U))
    dd,ii=t4.query(U,k=60);sc=np.maximum(6.,dd[:,12:13]);W=w[ii]*np.exp(-.5*(dd/sc)**2);pu=(W*pv[ii]).sum(1)/(W.sum(1)+1/300.**2);pec=pu[inv.ravel()];far=np.clip((vs-9000)/4000,0,1);pec*=1-far
    z=np.maximum(vs-pec,40)/299792.458;dist=299792.458/H0*(z-.225*z*z)
    # very near: take the measured distance of the group itself
    near=vs<3500;dn,jn=t4.query(s[near],k=1);q=dn<1.5;ix=np.where(near)[0][q];gq=c4.Ngal.values[ok][jn[q]]>=5;dist[ix[gq]]=d4[jn[q][gq]]
    # fingers of god: a member keeps its place on the sky, its depth is drawn from the true (round) size of the group
    r=np.random.default_rng(5);dG=pd.Series(dist[m]).groupby(gid[m]).median();dist[m]=dG.reindex(gid[m]).values;c=np.array([n[gid==k].mean(0) for k in dG.index]);c/=np.linalg.norm(c,axis=1)[:,None];C=pd.DataFrame(c,index=dG.index);R_=np.linalg.norm(n[m]-C.reindex(gid[m]).values,axis=1)*dist[m];rs=pd.Series(R_).groupby(gid[m]).median().reindex(gid[m]).values
    dist[m]+=r.normal(0,1,m.sum())*np.clip(.55*rs+.45*R_,.05,2.2);dist=np.maximum(dist,.5)
    MK=K-5*np.log10(dist*(1+vs/299792.)*1e5);J=g('MJTC').astype(float)-g('MKTC').astype(float);ty=np.char.strip(g('TYPE').astype(str));T_=np.array([int(x[:2]) if x[:2].strip('-').strip().isdigit() else 99 for x in ty])
    rk=10**np.clip(g('RISO').astype(float),0,4)*dist*1e3/206265;sig=np.zeros(len(n));sig[m]=gr.Dispersion.reindex(gid[m]).values
    k=keep&(dist<400);np.savez(D+'/real.npz',p=(n*dist[:,None])[k].astype(np.float32),MK=MK[k].astype(np.float32),K=K[k].astype(np.float32),main=main[k],gid=gid[k],sig=sig[k].astype(np.float32),T=T_[k],jk=np.clip(J[k],.3,1.6).astype(np.float32),ba=np.asarray(g('BA'),np.float32)[k],r=rk[k].astype(np.float32),ra=g('RA')[k].astype(float),dec=g('DEC')[k].astype(float),b=g('GLAT')[k].astype(np.float32),name=np.char.strip(g('CATID').astype(str))[k]);print('kept',k.sum())
if __name__=='__main__':
    make();z=np.load(D+'/real.npz');p=z['p'];
    for nm,ra,de,dd in(('Virgo',187.7,12.4,16.5),('Fornax',54.6,-35.5,20),('Centaurus',192.2,-41.3,40),('Perseus',49.95,41.5,68.7),('Coma',194.95,27.98,95),('Norma',243.6,-60.9,68),('Hydra',159.2,-27.5,54),('A262',28.2,36.1,65.5),('Hercules',241.3,17.7,142),('Shapley',202,-31.5,200)):
        q=sph(ra,de);s=np.linalg.norm(p,axis=1);m=(p@q/s>np.cos(np.radians(2.5)));h=np.histogram(s[m],bins=np.arange(0,260,5));i=np.argmax(h[0]);print(f'{nm:10s} known {dd:6.1f}  peak of galaxies at {h[1][i]+2.5:.0f} Mpc ({h[0][i]})')
