from scene import *
zf=135.;cam=view(q,19,288,zf,52);ap=cam.f*13;C=Crowd();a=C.see(cam,zf,ap,12,520);L=pd.read_pickle(D+'/seen.pkl');L['score']=L.near*.15+L.big+.02*L.back
def thumb(b,w=384,h=161,I=None):
    k=np.where(a['b']==b)[0];k=k[a['par'][k]>=0];x,y,z=cam.see(a['P'][k]);u,v,_=cam.see(a['P'][a['par'][k]]);s=w/W;I=np.zeros((h,w,3),np.uint8) if I is None else I
    for i in np.argsort(-z):
        d=z[i]-zf;c=(255,255,255) if abs(d)<8 else (60,60,255) if d<0 else (255,int(max(60,200-d*2)),40);t=max(1,int(round(2*a['r'][k[i]]*cam.f/z[i]*s)));cv2.line(I,(int(x[i]*s),int(y[i]*s)),(int(u[i]*s),int(v[i]*s)),c,t,cv2.LINE_AA)
    return I
if __name__=='__main__':
    for n,Q in enumerate([L.nlargest(40,'big'),L[(L.big<60)].nlargest(200,'near').iloc[::5]]):
        T=[]
        for b,ty in zip(Q.b,Q.ty):I=thumb(b);cv2.putText(I,f'{b} {ty}',(4,14),0,.45,(0,255,255),1,cv2.LINE_AA);I[-1]=90;I[:,-1]=90;T.append(I)
        cv2.imwrite(f'{D}/try/sheet{n}.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,40,5)]))
