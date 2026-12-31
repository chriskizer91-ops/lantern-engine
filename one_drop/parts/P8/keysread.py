import sys,numpy as np;from path import *
K_=HERE+'/data/parts/P8/'
def key(run,leg,H):
    """light (h,w,3), place (h,w,3) in film millimetres, thing (h,w), turned the right way round"""
    import kit;f=f'{K_}{run}/{name(leg,H)}';I=kit.exr(f+'.exr')[:,::-1].copy();z=np.load(f+'.npz');P=z['P'][:,::-1]*np.array([-1,1,1],np.float32);return I,P.copy(),z['I'][:,::-1].copy()
