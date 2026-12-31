"""does the finished simulation really hold the real clusters? compares it with the real galaxy map, and lists the known clusters"""
import sys,os;sys.path.insert(0,os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'))
import numpy as np;from local import *;n=128;x=np.load(D+'/local384_pos.npy',mmap_mode='r');x=np.asarray(x[::23]).astype(float)
for R in(4.,6.,8.):
    rho,W,r=target(n,R);y=np.log(np.maximum(smooth(cic(x,np.ones(len(x)),n),R,n)/len(x)*n**3,.03));yT=np.log(np.maximum(rho,.04));w=W>.7;print('smoothing',R,'Mpc: agreement',np.corrcoef(yT[w],y[w])[0,1].round(3),'cells',w.sum())
g=smooth(cic(x,np.ones(len(x)),n),3.,n)/len(x)*n**3;sph=lambda ra,de:np.array([np.cos(np.radians(de))*np.cos(np.radians(ra)),np.cos(np.radians(de))*np.sin(np.radians(ra)),np.sin(np.radians(de))])
for nm,ra,de,dd in(('Virgo',187.7,12.4,16.5),('Centaurus',192.2,-41.3,42),('Perseus',49.95,41.5,65),('A262',28.2,36.1,63),('N507',20.8,33.3,63),('Coma',194.95,27.98,95),('Norma',243.6,-60.9,62),('Hydra',159.2,-27.5,50),('A1367',176.1,19.9,91),('Shapley',202,-31.5,195),('Ophiuchus',258.1,-23.4,115)):
    p=tobox((sph(ra,de)*dd)[None])[0]*n/L;i=np.round(p).astype(int);s=4
    if (i<0).any() or (i>=n).any():print(nm,'outside the box');continue
    q=g[np.ix_(*[np.arange(a-s,a+s+1)%n for a in i])];j=np.unravel_index(np.argmax(q),q.shape);print(f'{nm:10s} density in the simulation {g[tuple(i%n)]:5.1f} x average, peak nearby {q.max():5.1f} at {np.linalg.norm((np.array(j)-s)*L/n):.0f} Mpc')
