"""look at key pictures of the wood quickly: python3 seewood.py out.png <file.npz> [<file.npz> …]  (surface light only, no mist, with the film's look)"""
import sys;sys.path[:0]=['/home/user/lantern-engine/one_drop/parts/P1','/home/user/lantern-engine/one_drop/scenes/woods','/home/user/lantern-engine/one_drop'];import surf,film,cv2,numpy as np
if __name__=='__main__':
    o=[]
    for f in sys.argv[2:]:c,a,z,p=surf.load(f);o.append(film.look(c+ (1-a[...,None])*np.array([.35,.28,.24]),surf.K['ev'],1.45,1.27,bloom=0,vignette=0)[...,::-1])
    cv2.imwrite(sys.argv[1],np.hstack(o) if len({i.shape for i in o})==1 else o[0])
