from lens import *;from cells import *;import time,knots as K
def view(node,v,ro,dist,fov):
    r=np.radians(ro);x=np.cos(r)*K.X[v]-np.sin(r)*K.Y[v];y=np.sin(r)*K.X[v]+np.cos(r)*K.Y[v];return Cam(node+K.Z[v]*dist,node,y,fov)
if __name__=='__main__':
    pal=ramp([(0,(.10,.05,.28)),(.35,(.28,.12,.50)),(.6,(.85,.42,.25)),(.8,(1.2,.72,.22)),(1,(1.6,1.15,.5))]);O=[]
    for b,k,v,ro in [(10481,1930,0,144),(10206,584,19,288),(10241,113,561,288),(10584,100,380,234),(10387,2249,667,186),(10206,65,699,144)]:
        c=skin(b,.16);P=c['P'];r=c['r'];q=swc(b)[k,:3].astype(float);heat=np.clip(np.log(r/.15)/np.log(3/.15),0,1);S=dict(P=P,N=c['N'],a=c['a'],r=r,heat=(heat*255).astype(np.uint8),emi=(.05+.9*heat**2).astype(np.float32))
        i=np.random.default_rng(0).choice(len(P),min(len(P),200000));G=lightgrid(P[i],pal[S['heat'][i]]*S['emi'][i,None]*c['a'][0]*len(P)/2e5*.02,P.min(0)-10,P.max(0)+10,4.)
        cam=view(q,v,ro,180,55);I,al,n=look(cam,S,G,pal,180,cam.f*18,scale=.5,rim=.25,mu=.35);print(b,len(P),I.max());O.append(develop(I,None,exposure=.8))
    cv2.imwrite(D+'/try/s.jpg',np.vstack([np.hstack(O[i:i+2]) for i in(0,2,4)])[...,::-1])
