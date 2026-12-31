import numpy as np,sys,place as P0,sunlit
z=np.load(sys.argv[1])['z'].astype(float);R=P0.look()
for q in sys.argv[2:]:
    x,y=map(int,q.split(','));d=np.median(z[y-1:y+2,x-1:x+2]);p=P0.EYE+d*((x-960)/P0.FPX*R[0]+(402-y)/P0.FPX*R[1]+R[2]);v,h=sunlit.vis((p+[0,0,.1])[None]);sh=np.array([P0.SUN[0],P0.SUN[1]])/np.hypot(*P0.SUN[:2]);print(q,'at',p.round(2),'land',float(P0.land(p[0],p[1])).__round__(2),'lit',v[0],'aside',round(float(p[:2]@np.array([-sh[1],sh[0]])),2),'blocked by',(p+P0.SUN*h.max()).round(1))
