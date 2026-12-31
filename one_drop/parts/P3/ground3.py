"""the land north of the flower, which 04 never saw but which comes into the picture when the camera looks straight down: made with the functions of scenes/land/build.py from the same maps.
   N: 20 m with trees, 90 x 40 km · C: the far land of 04, run on 90 km to the north · f_s: the valley mist, thinning out before its map ends.   python3 ../../heavy.py 2.5 2 -- python3 ground3.py"""
import sys;from path import *
if __name__=="__main__":import land3;import build as BD,cv2;from lib import *
O=film.HERE+'/data/parts/P3/';dN=(-45000.,-52000.,20.,4500,2010);k=1000;dC=(-150000.,-20000.-90.*k,90.,3400,3000+k)
if __name__=='__main__':
    x0,y0,d,nx,ny=dC;h=BD.cut(x0,y0,d,nx,ny,'h',BD.heights('far')).astype(np.float32);c=BD.cut(x0,y0,d,nx,ny,'c',BD.colours('far'),cv2.INTER_LINEAR)/1e4;f=np.clip(((c[...,3]-c[...,0])/(c[...,3]+c[...,0]+1e-6)-.45)/.2,0,1)[...,None];c=c[...,:3]*(1-f)+f*c[...,:3]*np.array([.60,.98,.72])
    np.save(O+'C_c.npy',BD.pack(c));h-=BD.drops(x0,y0,d,nx,0,ny);np.save(O+'C_h.npy',h);np.save(O+'C_v.npy',sweep_vis(h,d,8.));np.save(O+'C_a.npy',np.full(h.shape,235,np.uint8));print('C',h.shape,h[:k].min(),h[:k].max())
    o=np.load(G.D+'C_h.npy');print('same as before where they overlap:',np.abs(o-h[k:]).max());C_h=h
    x0,y0,d,nx,ny=dN;h=BD.cut(x0,y0,d,nx,ny,'h',BD.heights('mid')).astype(np.float32);c=BD.clean(BD.relight(BD.summer(x0,y0,d,nx,0,ny),h,d,1.),h,d);f=BD.forest(c);hc=np.clip(f*18*4*(1-.35*np.clip((h-1500)/400,0,1)),0,255).astype(np.uint8)
    np.save(O+'N_c.npy',BD.pack(c));np.save(O+'N_hc.npy',hc);q=BD.openness(cv2.resize(h,(nx//2,ny//2),interpolation=cv2.INTER_AREA),40.);np.save(O+'N_a.npy',(cv2.resize(q,(nx,ny))*255).astype(np.uint8));h-=BD.drops(x0,y0,d,nx,0,ny);np.save(O+'N_h.npy',h);h=h+hc*.25*.8
    e=[]
    for t in T0:S=sweep(C_h,dC[2],t);i=(x0-dC[0])/dC[2];j=(y0+np.arange(ny)*d-dC[1])/dC[2];e.append(cv2.remap(S,np.full((ny,1),i,np.float32),j.astype(np.float32)[:,None],cv2.INTER_LINEAR)[:,0].astype(np.float32).copy())
    np.save(O+'N_v.npy',sweep_vis(h,d,0.,*e));print('N',h.shape,h.min(),h.max(),'forest',f.mean())
    # the mist: nothing changes where 04 can see (y > -5.5 km)
    import fogbuild as FB
    s=np.load(G.D+'F_s.npy');y=(FB.Y0+np.arange(FB.NY)*FB.DD)[:,None];n=FB.fbm(s.shape,60,77,4,.6);w=np.clip((y+10600+1500*n)/3200,0,1);w=np.where(y>-5600,1,w);np.save(O+'F_s.npy',np.ascontiguousarray((s*w*w*(3-2*w)).astype(np.float32)));print('mist',s.mean(),(s*w).mean())
    import subprocess;subprocess.run([sys.executable,'frame.py','land'],env=dict(os.environ,MINUTES='7.5'))      # the turn in the queue is long: go on with the slow step at once
