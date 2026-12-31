from scene import *
zf=135.;cam=view(q,19,288,zf,52);d=ann();d=d[d.somaLocation.notna()];P=np.stack(d.somaLocation.values)*.008;x,y,z=cam.see(P);k=(z>60)&(z<420)&(x>-60)&(x<W+60)&(y>-60)&(y<H+60);d=d[k].assign(x=x[k].round(),y=y[k].round(),dz=(z[k]-zf).round());t=pd.read_pickle(D+'/table.pkl').set_index('bodyId');d['mb']=(d.bodyId.map(t.mesh)/1e6).round(1);d=d[['bodyId','type','x','y','dz','mb']];d.to_pickle(D+'/somas_seen.pkl');print(len(d));print(np.histogram(d.dz,[-80,-40,-20,-8,8,20,40,80,150,300]))
I=np.zeros((804,1920,3),np.uint8)
for r in d.sort_values('dz',ascending=False).itertuples():
    c=(255,255,255) if abs(r.dz)<8 else (60,60,255) if r.dz<0 else (255,int(max(60,200-r.dz)),40);cv2.circle(I,(int(r.x),int(r.y)),int(3*cam.f/(r.dz+zf)),c,-1 if abs(r.dz)<20 else 1,cv2.LINE_AA)
    if abs(r.dz)<25:cv2.putText(I,str(r.bodyId),(int(r.x)+12,int(r.y)),0,.4,(0,255,255),1)
cv2.imwrite(D+'/try/somas.png',I)
