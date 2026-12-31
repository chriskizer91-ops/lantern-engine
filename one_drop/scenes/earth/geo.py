"""where things are: map ↔ satellite pixels ↔ Earth-fixed axes, and the Sun and Moon of that moment in Earth-fixed axes"""
import sys,glob,math,numpy as np
sys.path[:0]=['/home/user/lantern-engine/one_drop','/home/user/lantern-engine/one_drop/scenes/earth']
from kit import V,AUPOS,FIXED,KM_AU,unit
S='/home/user/lantern-engine/one_drop/data/earth/';D='/home/user/lantern-engine/one_drop/data/earthscene/'
SUN=FIXED.T@unit(AUPOS['sun']-AUPOS['earth']);MOONKM=FIXED.T@((AUPOS['moon']-AUPOS['earth'])*KM_AU);MOON=unit(MOONKM);UP=FIXED.T@V['up'];NORTH=FIXED.T@V['north'];EAST=FIXED.T@V['east']
gm=lambda k:glob.glob(D+('GLOBCOMPLIR*' if k=='LW' else 'GLOBCOMPVIS*'))[0]
def ll(lat,lon):
    a,o=np.radians(lat),np.radians(lon);c=np.cos(a);return np.stack([c*np.cos(o),c*np.sin(o),np.sin(a)],-1)
def abi(lat,lon,h,lon0,n):
    """latitude, longitude, height km → pixel (x,y) in a full-disc picture n x n of GOES-R"""
    a=6378.137;b=6356.75231414;Hs=35786.023+a;e2=1-(b/a)**2;p=np.radians(lat);l=np.radians(lon-lon0);sp,cp=np.sin(p),np.cos(p);N=a/np.sqrt(1-e2*sp*sp);X=(N+h)*cp*np.cos(l);Y=(N+h)*cp*np.sin(l);Z=(N*(1-e2)+h)*sp
    sx=Hs-X;d=np.sqrt(sx*sx+Y*Y+Z*Z);y=np.arctan2(Z,sx);x=np.arcsin(Y/d);ok=(sx*X-Y*Y-(a/b)**2*Z*Z)>0;s=56e-6*5424/n;c=(n-1)/2;return x/s+c,c-y/s,ok
def satpos(lon0):return 42164.16*np.array([math.cos(math.radians(lon0)),math.sin(math.radians(lon0)),0.])
def vza(lat,lon,lon0):
    n=ll(lat,lon);v=satpos(lon0)-6371*n;return np.degrees(np.arccos(np.clip((v*n).sum(-1)/np.linalg.norm(v,axis=-1),-1,1)))
if __name__=='__main__':
    print('sun over',np.degrees(np.arcsin(SUN[2])),np.degrees(np.arctan2(SUN[1],SUN[0])),'moon over',np.degrees(np.arcsin(MOON[2])),np.degrees(np.arctan2(MOON[1],MOON[0])));print(abi(np.array([0,35.68]),np.array([-75.2,-83.395]),0,-75.,5424),vza(35.68,-83.395,-75.))
