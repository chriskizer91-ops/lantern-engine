import sys,time;from grade12 import *;import json
def rows(o,far,near,floor_n=.0,floor_f=.0):
    zm=.5*(ZED[1:]+ZED[:-1]);f=fog(zm,far,near);f=f+(1-f)*np.where(zm<1,floor_n*np.exp(-(1-zm)/.35),floor_f*np.exp(-(zm-1)/.35));return f
def lay(o,f,al,cap=110,cols=None):
    """matter → light: columns × rho^al, per density bin with its own colour and sharpness"""
    nl,nb,h,w=o.shape;zm=.5*(ZED[1:]+ZED[:-1]);rb=np.exp(B0+DB*np.arange(nb));amp=np.minimum(rb,cap)**al;I=np.zeros((h,w,3),np.float32)
    for b in range(1,nb):
        A=np.zeros((h,w),np.float32)
        for l in range(nl):
            if f[l]<.004:continue
            a=o[l,b].astype(np.float32);d=max(0,(.80-zm[l]))*16
            if d>.4:a=cv2.GaussianBlur(a,(0,0),d)
            A+=a*np.float32(f[l])
        sg=[0,3.,1.6,.8,0,0,0][b]
        if sg:A=cv2.GaussianBlur(A,(0,0),sg)
        I+=A[...,None]*(amp[b]*cols[b]).astype(np.float32)
    return I
if __name__=='__main__':
    n=sys.argv[1];o=np.load(f'{D}/{n}_cube.npy',mmap_mode='r');M=json.load(open(HERE+'/match.json'))['view'];cam=camera(M['halo'],M['view'],M['roll'],o.shape[-1],wide=M['wide_Mpc'],nv=M['nv']);t=time.time()
    f=rows(o,.085,.095,.06,.05);print(f.round(2));C=np.stack([VIOL,VIOL,VIOL,VIOL,.6*VIOL+.4*ROSE,.35*ROSE+.65*GOLD,GOLD])
    g=lay(o,f,.55,cols=C*np.array([0,.05,.45,1,1,1,1])[:,None]);print('gas',np.percentile(g[...,1],[1,25,50,75,90,99,99.9]).round(1),time.time()-t);np.save(f'{D}/{n}_g.npy',g.astype(np.float32));s=grains(cam,far=.10,near=.12);np.save(f'{D}/{n}_s.npy',s);print('grains',np.percentile(s[...,1],[1,25,50,75,90,99,99.9]),time.time()-t)
