from path import *
t=np.arange(85.6,126.6,1/24);A=[]
for T in t:
    p=pose(T);c=camera(p,960,402);e=c.see((-c.eye)[None],far=True);m=c.see((MP-c.eye)[None],far=True);s=c.see((SP-c.eye)[None],far=True);a=math.asin(min(.9999,RM/p['L']));ez=unit(-c.eye);mz=unit(MP-c.eye);sep=math.acos(np.clip(ez@mz,-1,1));lim=c.f*(sep-a)  # px under the Earth, roughly
    A.append([c.f*math.tan(math.asin(RE/p['D'])),c.f*math.tan(min(a,1.5)),e[0][0],e[1][0],lim,s[0][0] if s[2][0]>0 else np.nan,s[1][0] if s[2][0]>0 else np.nan,p['fov'],p['S']/RS]+list(p['R'].ravel())+list(p['sat']/RS))
A=np.array(A);R=A[:,9:18].reshape(-1,3,3);turn=[math.degrees(math.acos(np.clip((np.trace(R[i+1]@R[i].T)-1)/2,-1,1)))*24 for i in range(len(t)-1)]
v=np.linalg.norm(np.diff(A[:,18:21],axis=0),axis=1)*24;L_=lambda y:np.log10(np.maximum(y,1e-9));D_=lambda y:np.append(np.diff(y)*24,np.nan)
def panel(name,ys,lo,hi,W=1600,H=170):
    I=np.full((H,W,3),18,np.uint8);X=lambda q:((q-85)/(127.5-85)*W);cl=[(80,200,255),(255,180,80),(120,255,120),(200,120,255)]
    for q in range(86,128,2):cv2.line(I,(int(X(q)),0),(int(X(q)),H),(45,45,45),1);cv2.putText(I,str(q),(int(X(q))+2,H-4),0,.35,(130,130,130),1)
    if lo<0<hi:y0=int(H-(0-lo)/(hi-lo)*H);cv2.line(I,(0,y0),(W,y0),(70,70,70),1)
    for i,(n,y) in enumerate(ys):
        Y=H-(np.asarray(y)-lo)/(hi-lo)*H;cv2.putText(I,n,(6+230*i,14),0,.42,cl[i],1)
        for j in range(len(t)-1):
            if np.isfinite(Y[j]) and np.isfinite(Y[j+1]) and -2000<Y[j]<2000 and -2000<Y[j+1]<2000:cv2.line(I,(int(X(t[j])),int(Y[j])),(int(X(t[j+1])),int(Y[j+1])),cl[i],1,cv2.LINE_AA)
    cv2.putText(I,f'{lo}..{hi}',(W-110,14),0,.4,(160,160,160),1);return I
P=[panel('',[('log10 Earth r px',L_(A[:,0])),('log10 Moon r px',L_(A[:,1]))],-1,3.5),panel('',[('Earth size rate /s',D_(np.log(A[:,0]))),('Moon size rate',D_(np.log(A[:,1])))],-4,.3),
 panel('',[('Earth size rate /s, close',D_(np.log(A[:,0])))],-.12,.02),panel('',[('Earth x-480',A[:,2]-480),('Earth y-201',A[:,3]-201)],-100,30),panel('',[('gap px',A[:,4]-A[:,0]),('Moon edge y',A[:,3]+A[:,4])],-20,420),
 panel('',[('Sun x',A[:,5]),('Sun y',A[:,6])],-20,1000),panel('',[('Sun px/s',np.abs(D_(A[:,5])))],0,700),panel('',[('turn deg/s',np.append(turn,np.nan))],0,8),panel('',[('fov',A[:,7])],0,90),panel('',[('speed RS/s',np.append(v,np.nan)),('from Saturn RS',A[:,8])],0,8)]
cv2.imwrite(HERE+'/data/parts/P4/curves.png',np.vstack(P))
