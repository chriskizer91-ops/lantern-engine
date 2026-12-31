"""python3 finish.py: the light kept in data/galaxies/work (M5 = still 09, A5 = still 10) → out/09_milky_way, out/10_local_group"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
w=DATA+'/galaxies/work/';develop(np.load(w+'M5.npy'),'09_milky_way',exposure=3.4,contrast=1.22);develop(np.load(w+'A5.npy'),'10_local_group',exposure=3.2,contrast=1.22)
