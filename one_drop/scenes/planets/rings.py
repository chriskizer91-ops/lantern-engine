"""Saturn's rings from real Cassini colour scans (PIA11142 sunlit side, PIA08389 unlit side): colour, brightness and thickness against distance from Saturn.
   radius grid: 5 km steps, km from Saturn's centre. writes data/planets/rings.npz"""
import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop')
from kit import *
D=DATA+'/planets'
R0,R1,DR=66000.,143000.,5.
def prof(name,row,px,km):
    a=cv2.imread(f'{D}/ref/{name}.jpg').astype(np.float32)[...,::-1];p=np.median(a[row-14:row+15],0)/255
    p=np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4);r=np.arange(R0,R1,DR);x=np.interp(r,km,px);i=np.arange(len(p));q=np.stack([np.interp(x,i,p[:,k]) for k in range(3)],1)
    lo=km[0]-(px[0])*6.2;q[r<km[0]-60]*=0.;return r,q
def build():
    # known edges (French et al. 2017, km): C inner 74490, Maxwell gap 87342/87610, B inner 91975, B outer 117570, A inner 122050, Encke 133423/133746, Keeler 136487/136522, A outer 136770, F 140220
    r,L=prof('PIA11142',720,[1143,3281,3325,8100,10558,10606,11022,11028,11064,11632],[74490,87342,87610,117570,133423,133746,136487,136522,136770,140220])
    r,U=prof('PIA08389',560,[441,2463,2505,3209,7254,9772,9824,10259,10264,10305,10899],[74490,87342,87610,91975,117570,133423,133746,136487,136522,136770,140220])
    l=L.mean(1);u=U.mean(1)
    # thickness (optical depth) from the two sides: thin rings are bright from behind, thick ones dark
    mu,mu0=math.sin(math.radians(20)),math.sin(math.radians(13));t=np.geomspace(1e-3,8,4000)
    IR=mu0/(mu+mu0)*(1-np.exp(-t*(1/mu+1/mu0)));IT=mu0/(mu-mu0)*(np.exp(-t/mu)-np.exp(-t/mu0));q=np.log(IT/IR)
    rat=np.log(np.maximum(u,1e-4)/np.maximum(l,1e-4));return r,L,U,rat,(t,q)
if __name__=='__main__':
    r,L,U,rat,(t,q)=build();s=lambda a,b:(r>a)&(r<b)
    Z=dict(Cin=(78500,84000),plate=(89000,89900),Cout=(90300,91900),B1=(92500,98500),B2=(99500,104000),B3=(104500,110000),B4=(110500,116500),CD=(118300,119800),CDout=(120700,121900),Ain=(122400,124500),Amid=(125000,132500),Aout=(134000,136400))
    for k,(a,b) in Z.items():print(k,'lit',L[s(a,b)].mean(0).round(3),'unlit',U[s(a,b)].mean(0).round(3),'ratio',round(float(np.median(rat[s(a,b)])),2),'tau K=1',round(float(np.interp(-np.median(rat[s(a,b)]),-q,t)),3))
