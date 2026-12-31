"""where things are in the Local Group. vectors in ICRS axes, kpc from the Sun"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
def radec(ra,de,d=1.):a,b=np.radians(ra),np.radians(de);return np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)*np.asarray(d)[...,None]
D31=780.;PA,INC=38.,77.
M=radec(10.6847,41.2687);E_=unit(np.cross([0,0,1],M));N_=np.cross(M,E_)
A_=np.cos(np.radians(PA))*N_+np.sin(np.radians(PA))*E_                    # along the long axis, north-east end
B_=np.cos(np.radians(PA-90))*N_+np.sin(np.radians(PA-90))*E_              # across, north-west: the near side
C_=np.cos(np.radians(INC))*B_-np.sin(np.radians(INC))*M                  # in the disc, towards the near side
NN=np.cross(A_,C_);NN*=np.sign(NN@M)                                       # out of the disc, on the side away from us
AND=np.stack([A_,C_,NN]);P31=M*D31
def to_and(p):return (np.asarray(p)-P31)@AND.T
if __name__=='__main__':
    print('det',np.linalg.det(AND),'M31 dir vs facts deg',np.degrees(np.arccos(M@V['m31'])),'up angle',np.degrees(np.arccos(V['up']@M)))
    for s in (760,780,800,820,850):print(s,'on the straight-up line, in Andromeda axes (long, near side, up out of disc):',np.round(to_and(V['up']*s),1))
    print('Milky Way direction from Andromeda',np.round(-M@AND.T,3))
