from scene import *
S=swc(MAIN);P=S[:,:3].astype(float);par=S[:,4].astype(int);st,nb,el,dn,tot=K.prep(P,par) if 0 else __import__('knots').prep(P,par);import knots as K
hub=P[584];T=np.array([22.5,97.5,175.5,229.5,307.5])
for R in (10,18,28,40):
    A=K.leave(P,S[:,3].astype(float),par,st,nb,el,dn,tot,584,float(R),45.);print(R);c=view(hub,19,288-6,135,52)
    for a in A:u=a[:3];print('  ang %6.1f tilt %5.2f r %.2f beyond %.0f'%(np.degrees(np.arctan2(u@c.R[1],u@c.R[0]))%360,-(u@c.R[2]),a[3],a[4]))
# centre of the knot itself: middle of the thick part
