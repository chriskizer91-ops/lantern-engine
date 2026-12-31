"""the vine that comes from the great trunk, passes under the flower and climbs the twig: its line at every distance (the same sums as extension() in plantkeys.py), so that between two key pictures it is moved, not melted.   python3 vine.py → data/parts/P1/vine.npz"""
import sys,os,math,json,numpy as np;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/parts/P1',H];OUT=H+'/data/parts/P1/';import path as WAY
from scipy.interpolate import splprep,splev
MI=np.array([-1.,1,1]);A3=np.array([-.765,.33,.99]);_V=None
def line(d):
    """260 points in the wood's metres, from the twig to the trunk, when the camera is d metres from the drop"""
    global _V
    if _V is None:z=np.load(OUT+'vine.npz');_V=(z['v0'],z['vt'])
    v0,vt=_V;w2=lambda X:(np.asarray(X,float)-WAY.DROP)*1000*MI;m=float(WAY.ss(math.log(1.1),math.log(5.5),math.log(d)));mix=lambda a,b:np.array(a,float)*(1-m)+np.array(b,float)*m
    B=[w2(q) for q in(A3,A3+[.20,-.10,.16],mix((-.36,-.17,1.435),(-.34,-.17,1.45)),mix((-.14,-.065,1.352),(-.13,-.07,1.425)),mix((-.01,-.01,1.322),(-.035,-.02,1.432)))]+[v0+vt*42+np.array([0,0,-6*(1-m)]),v0]
    t,_=splprep(np.array(B).T,s=0,k=3);C=np.stack(splev(np.linspace(0,1,260),t),1)[::-1];l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);C=np.stack([np.interp(np.linspace(0,l[-1],260),l,C[:,j]) for j in range(3)],1)
    wv=np.linspace(0,1,260);C=C+np.stack([0*wv,2.2*np.sin(wv*47)+13*np.sin(wv*15+.5),2.6*np.sin(wv*39+1)+13*np.sin(wv*19+2.2)*np.minimum(1,wv*3)],1)*np.minimum(1,wv*12)[:,None]*np.minimum(1,(1-wv)*12)[:,None];return C*MI/1000+WAY.DROP
if __name__=='__main__':
    import pickle;P=pickle.load(open(H+'/data/flower/plant_c.pkl','rb'));OFF=np.array(json.load(open(H+'/data/flower/off.json')));L=P['vine']+OFF;v=L[0]-L[4];np.savez(OUT+'vine.npz',v0=L[0],vt=v/np.linalg.norm(v));print(L[0],line(1.).shape,line(1.)[[0,60,130,200,259]].round(3))
