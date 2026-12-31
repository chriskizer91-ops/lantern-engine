"""small fast tries for the place of the camera: python3 moontry.py out.jpg back,off,turn,fov,liftx,lifty,roll …"""
import sys,cv2,tifffile
from moonview import *
import moon
D='/home/user/lantern-engine/one_drop/data/earthscene/';H=tifffile.imread(D+'ldem_16_uint.tif');C=tifffile.imread(D+'lroc_color_16bit_srgb_4k.tif')[...,:3];o=[]
for a in sys.argv[2:]:
    b,f,t,v,lx,ly,r=map(float,a.split(','));f=off_for(b,f);c=view(b,f,t,v,(lx,ly),r,640,268);print(a,numbers(c));R=(c.rays(1)@MF.T).reshape(-1,3);I,T,S=moon.render(H,C,MF@(c.eye-MP),R,MF@unit(SP-MP),MF@unit(-MP),0.,1.6,1.9);I=I.reshape(268,640,3)
    d=c.rays(1);e=unit(-c.eye);ang=np.degrees(np.arccos(np.clip(d@e,-1,1)));rad=math.degrees(math.asin(6371/np.linalg.norm(c.eye)));m=(ang<rad)&(T.reshape(268,640)<0)
    # a plain half-lit ball for the Earth
    p=d*np.linalg.norm(c.eye);b_=(c.eye@d.reshape(-1,3).T).reshape(268,640);q=np.maximum(b_**2-(c.eye@c.eye-6371**2),0);tt=-b_-np.sqrt(q);P=(c.eye+d*tt[...,None])/6371;I[m]=(np.maximum(P@unit(SP),0)[...,None]*np.array([.35,.42,.55]))[m]
    j=(film(I,1.0)*255).astype(np.uint8).copy();cv2.putText(j,a,(6,262),0,.4,(110,110,110),1);o.append(j)
cv2.imwrite(sys.argv[1],(np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o)//2*2,2)]))[...,::-1])
