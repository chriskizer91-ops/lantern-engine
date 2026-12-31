"""how far everything in still 03 is (mean of its 40 passes) → data/parts/P1/still03.npz    python3 stillkey.py"""
import sys,glob,numpy as np;H='/home/user/lantern-engine/one_drop';F=sorted(glob.glob(H+'/data/woods/pass_y/*.npz'));d=0
for f in F:z=np.load(f);m,q=z['m'].astype(np.float32),np.minimum(z['z'].astype(np.float32),110);d=d+np.where(m<.9*q,q,np.minimum(m,110))/len(F)      # the mean distance is wrong where the moss lets a ray fall through
np.savez(H+'/data/parts/P1/still03.npz',z=d.astype(np.float32));print(len(F),d.min(),d.max())
