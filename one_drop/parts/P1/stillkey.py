"""still 03's own 40 passes as one key picture without mist (it carries the blur of its lens): data/parts/P1/still03.npz    python3 stillkey.py"""
import sys,glob,numpy as np;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/parts/P1',H];import mix,path as WAY,mist as M
c=WAY.at(WAY.T3);c=dict(c,eye=WAY.EYE3,R=WAY.R3,tan=WAY.TAN[2]);F=sorted(glob.glob(mix.DW+'pass_y/*.npz'));o=a=n=d=dm=0
for f in F:
    z=np.load(f);dep=np.minimum(z['m'],z['z']).astype(np.float32);L={k:z[k].astype(np.float32) for k in('sun','sky','fill','rim','air')};o=o+mix.surface(L,dep,c)/len(F);a=a+z['alb'].astype(np.float32)/255*np.where(dep>94,0,1)[...,None]/len(F);n=n+z['nor'].astype(np.float32)/127/len(F);w=1/np.maximum(dep,.3);d=d+w/len(F);dm=dm+np.minimum(dep,110)/len(F)
q=M.denoise(o,a,n);np.savez(H+'/data/parts/P1/still03.npz',c=np.asarray(q).astype(np.float16),z=dm.astype(np.float32),zi=(1/d).astype(np.float32));print(len(F),q.shape,q.mean())
