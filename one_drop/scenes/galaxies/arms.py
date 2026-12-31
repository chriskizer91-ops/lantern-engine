"""how far every place in the disc is from every arm (kpc, outer side positive), from the same arm lines as the maps.   python3 arms.py → data/galaxies/mw_arms.npy (5 arms, 900, 900, 2): distance, kpc along the arm"""
import numpy as np
from mw_maps import arm_fields,ARMS,DD
if __name__=='__main__':
    F=arm_fields();o=np.stack([np.stack([np.where((F[k][0]>50)|F[k][3],99,F[k][0]),np.where(F[k][0]>50,0,F[k][1]/F[k][2])],-1) for k in ARMS]);np.save(DD+'mw_arms.npy',o.astype(np.float16));print(o.shape,[round(float(F[k][2]),1) for k in ARMS])
