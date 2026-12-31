"""every far galaxy that falls into the frame of 11, once: place in the picture, depth, brightness, colour, real or not, and how crowded its surroundings are (2.5 Mpc). python3 near11.py → data/web/f11_list.npz"""
import sys;from look11 import *;from scipy.ndimage import map_coordinates
def crowd(p,L=400.,n=256,R=2.5):
    k=np.random.default_rng(1).random(len(p))<1.;g=LO.cic(p[k],np.ones(k.sum()),n);g=LO.smooth(g,R,n);g/=g.mean();return map_coordinates(g,(np.mod(p,L)*(n/L)).T,order=1,mode='wrap').astype(np.float32)
if __name__=='__main__':
    P=lambda k,v:v;cam=camera(1920);G=galaxies();Q=swarm(P);c=crowd(G['p']);x,y,z=cam.see(G['p']);i=0;o=[]
    from scipy.spatial import cKDTree
    for g in(G,Q):
        x,y,z=cam.see(g['p']);d=z/cam.d;m=(d>.02)&(d<1.7)&(np.abs(x-960)<1040)&(np.abs(y-402)<470);cr=c[m] if g is G else np.full(m.sum(),30,np.float32);o.append([x[m],y[m],d[m],g['L'][m],g['red'][m],g['real'][m],cr,np.full(m.sum(),g is Q)])
    o=[np.concatenate(q) for q in zip(*o)];np.savez(D+'/f11_list.npz',**{k:(v.astype(np.float32) if v.dtype!=bool else v) for k,v in zip('x y d L red real crowd added'.split(),o)});print(len(o[0]),'in frame',o[5].sum(),'real; crowd',np.percentile(o[6],[5,25,50,75,95,99]))
