"""the small moth upside down inside the drop: part 1's own drawing of it (parts/P1/frame.py as in the rough film), kept here so that this part stands alone. moth_at(T) and beat(T) are set by garden.py"""
import math,numpy as np,cv2;OUT='/home/user/lantern-engine/one_drop/data/parts/P8/';_P={};TINT=np.array([.93,1.,.88],np.float32);moth_at=beat=None
def wings(T):
    if 'mo' not in _P:z=np.load(OUT+'tinymoth.npz');_P['mo']=z['c'].astype(np.float32);_P['ms']=float(z['size'])
    C=_P['mo'];o=0
    for j in range(4):u=(beat(T+j/4*.5/24)%1)*12;i=int(u);k=u-i;o=o+(C[i]*(1-k)+C[(i+1)%12]*k)/4
    return o
def moth_in_drop(T):
    """picture (premultiplied) in the drop's own fine grid"""
    if 'dr' not in _P:z=np.load(OUT+'dropdirs.npz');V=z['c'][...,:3]*2-1;ok=(z['c'][...,3]>.99)&(np.linalg.norm(V,axis=-1)>.9);_P['dr']=(V/np.maximum(np.linalg.norm(V,axis=-1,keepdims=True),1e-6),ok,float(z['x0']),float(z['y0']),float(z['k']))
    V,ok,*_=_P['dr'];P=moth_at(T);D=np.linalg.norm(P);m=P/D;k=V@m;t=D/np.maximum(k,.05);Q=V*t[...,None]-P;x=np.cross(m,[0,0,1.]);x/=np.linalg.norm(x);u=np.cross(x,m);C=wings(T);n=C.shape[0];s=n/_P['ms'];X=(n/2-(Q@x)*s-.5).astype(np.float32);Y=(n/2-(Q@u)*s-.5).astype(np.float32);C=C*np.append(TINT,1).astype(np.float32)
    O=cv2.remap(C,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);O[~ok|(k<.2)]=0;return O*.96
