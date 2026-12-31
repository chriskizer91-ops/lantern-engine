"""step 2: the measurements → maps of the whole Earth (10800 x 5400, 3.7 km), with the air taken out.
   the satellite saw: light from the ground or cloud, dimmed by the air, plus the glow of the air itself. we compute the air for the satellite's own place and undo it.
   python3 maps.py day | ir     (goes through heavy.py: 5 GB)"""
import sys,numpy as np,cv2,netCDF4,math
from geo import *
import os
W=int(os.environ.get('MW',10800));H=W//2;BL=H//20                   # MW=3600: a small set for quick tries
mp=lambda n:f'{D}{n}_{W}.npy'
def grid(y0,y1):
    la=90-(np.arange(y0,y1)+.5)*180/H;lo=-180+(np.arange(W)+.5)*360/W;return np.broadcast_to(la[:,None],(y1-y0,W)),np.broadcast_to(lo[None],(y1-y0,W))
def sample(img,lat,lon,h,lon0):
    x,y,ok=abi(lat,lon,h,lon0,img.shape[0]);v=cv2.remap(img,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0);return v,ok
def step_ir():
    """temperature seen in the heat window → cloud height and moonlit cloud whiteness, from three sources, blended by how steeply each looks"""
    a=np.load(D+'g19_ir.npy').astype(np.float32);b=np.load(D+'g18_ir.npy').astype(np.float32);G=netCDF4.Dataset(gm('LW'))['data'][0]
    T=np.zeros((H,W),np.float32);B=np.zeros((H,W),np.float32);ws=np.zeros((H,W),np.float32)
    for y in range(0,H,BL):
        la,lo=grid(y,y+BL);w0=np.full(la.shape,1e-6,np.float32);t=np.full(la.shape,0,np.float32);q=np.zeros(la.shape,np.float32)
        for im,l0 in((a,-75.),(b,-137.)):
            v,ok=sample(im[0],la,lo,0.,l0);c,_=sample(im[1],la,lo,0.,l0);m=vza(la,lo,l0);w=np.where(ok&(v>150),np.clip((80-m)/12,0,1)**2*(np.clip((90-m)/60,.05,1)**2)+1e-9,0).astype(np.float32);t+=w*v;q+=w*np.where(c>150,c-v,0);w0+=w
        T[y:y+BL]=t/w0;B[y:y+BL]=q/w0;ws[y:y+BL]=w0
    np.save(mp('map_T'),T.astype(np.float16));np.save(mp('map_B'),B.astype(np.float16));np.save(mp('map_Tw'),ws.astype(np.float16))
import air
from numba import njit,prange
HS=np.array([0.,3.,7.,12.])
def merc(a,lat,lon):
    """the world mosaic of heat / light pictures (3000 x 5000, +-72.7 deg) at these places"""
    m=lambda q:np.log(np.tan(np.pi/4+np.radians(q)/2));y=(m(72.71541)-m(np.clip(lat,-80,80)))/(m(72.71541)-m(-72.73677))*2999;x=(lon+180.0004)/.072;b=np.concatenate([a,a[:,:2]],1);return cv2.remap(b.astype(np.float32),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=-1)
def step_height():
    T=np.load(mp('map_T')).astype(np.float32);w=np.load(mp('map_Tw')).astype(np.float32);c=np.asarray(netCDF4.Dataset(gm('LW'))['data'][0]);g=np.where(c>176,418-c,(660-c)/2.).astype(np.float32);g[c<1]=290
    la,lo=grid(0,H);m=np.where(np.abs(la)<72.5,merc(g,la,lo),-1);ok=(w>1e-3)&(m>0);print('mosaic minus GOES',np.percentile((m-T)[ok],[5,50,95]))
    k=np.clip(w/.03,0,1);T=np.where(m>0,T*k+(1-k)*m,np.where(w>1e-3,T,0));f=W//360;t=T.reshape(H//f,f,W//f,f).transpose(0,2,1,3).reshape(H//f,W//f,-1);ref=np.percentile(np.where(t>150,t,np.nan),92,axis=2);ref=np.where(np.isfinite(ref),ref,265.).astype(np.float32);ref=np.maximum(cv2.dilate(ref,np.ones((7,7))),255);ref=cv2.GaussianBlur(cv2.copyMakeBorder(ref,0,0,20,20,cv2.BORDER_WRAP),(0,0),3)[:,20:-20];r=cv2.resize(ref,(W,H),interpolation=cv2.INTER_LINEAR)
    h=np.clip((r-T-4)/6.5,0,17);h[T<150]=2.;np.save(mp('map_h'),h.astype(np.float16));np.save(mp('map_Tall'),T.astype(np.float16));np.save(mp('map_ref'),r.astype(np.float16))
@njit(parallel=True,cache=True)
def seen(n,eye,sun,hs,A):
    """for places n (m,3) seen from eye: air light and transparency down to each height"""
    m=len(n);k=len(hs);c=len(A[2]);P=np.zeros((m,k,c),np.float32);T=np.zeros((m,k,c),np.float32)
    for i in prange(m):
        l=np.empty(c);q=np.empty(c)
        for j in range(k):
            r=6371.+hs[j];p=n[i]*r;d=p-eye;e=np.sqrt((d**2).sum());d=d/e
            if -(d*n[i]).sum()<.02:continue
            air.march(p-d*3000.,d,sun,r,A,l,q,40);P[i,j]=l;T[i,j]=q
    return P,T
def tables(lon0,lam,alb=.1,haze=.04,step=.5):
    h,w=int(180/step),int(360/step);la=90-(np.arange(h)+.5)*step;lo=-180+(np.arange(w)+.5)*step;A=air.build(lam,haze=haze,alb=alb);P,T=seen(ll(np.repeat(la,w),np.tile(lo,h)),satpos(lon0),SUN,HS,A);return P.reshape(h,w,len(HS),-1),T.reshape(h,w,len(HS),-1)
@njit(parallel=True,cache=True)
def undo(V,P,T,h,y0,step,LG):
    """measured → leaving the ground. V (c,rows,W)"""
    c,R_,W_=V.shape;hh,ww=P.shape[:2]
    for y in prange(R_):
        fy=min(max((y0+y+.5)*(180/H)/step-.5,0.),hh-1.001);a=int(fy);u=fy-a
        for x in range(W_):
            fx=(x+.5)*(360/W)/step-.5;b=int(np.floor(fx));v=fx-b;b0=b%ww;b1=(b+1)%ww;z=h[y,x];j=0
            while j<2 and z>HS[j+1]:j+=1
            q=min(max((z-HS[j])/(HS[j+1]-HS[j]),0.),1.)
            for k in range(c):
                p=0.;t=0.
                for jj,wj in((j,1-q),(j+1,q)):
                    p+=wj*((P[a,b0,jj,k]*(1-v)+P[a,b1,jj,k]*v)*(1-u)+(P[a+1,b0,jj,k]*(1-v)+P[a+1,b1,jj,k]*v)*u);t+=wj*((T[a,b0,jj,k]*(1-v)+T[a,b1,jj,k]*v)*(1-u)+(T[a+1,b0,jj,k]*(1-v)+T[a+1,b1,jj,k]*v)*u)
                LG[k,y,x]=(V[k,y,x]-p)/t if t>.05 else -9.
def step_day():
    V=np.load(D+'g19_vis.npy').astype(np.float32);h=np.load(mp('map_h'),mmap_mode='r');P,T=tables(-75.,[640.,470.,865.]);np.savez(D+'g19_air.npz',P=P,T=T);O=np.lib.format.open_memmap(mp('map_g19'),'w+',np.float16,(3,H,W));wt=np.lib.format.open_memmap(mp('map_g19w'),'w+',np.float16,(H,W))
    for y in range(0,H,BL):
        la,lo=grid(y,y+BL);z=np.array(h[y:y+BL],np.float32);S=np.stack([sample(v,la,lo,cv2.GaussianBlur(z,(0,0),2.*W/10800+.01),-75.)[0] for v in V]);L=np.zeros_like(S);undo(S,P,T,z,y,.5,L);O[:,y:y+BL]=L;wt[y:y+BL]=np.clip((81.5-vza(la,lo,-75.))/7,0,1);print(y,flush=True)
def lin(a):a=a.astype(np.float32)/255;return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def step_clear():
    """clean ground from NASA's Blue Marble (July) → whiteness at 470 550 640 nm, city lights from the Black Marble, water"""
    import tifffile;b=cv2.imread(S+'bluemarble_july.jpg',cv2.IMREAD_REDUCED_COLOR_2)[...,::-1];b=cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA) if b.shape[1]!=W else b;np.save(mp('map_bm'),b)
    a=tifffile.imread(D+'BlackMarble_2016_3km_geo.tif').astype(np.float32);s=np.maximum(a[...,0]-.62*np.minimum(a[...,2],75)-3,0)/206;s=np.clip(s,0,1);g=cv2.GaussianBlur(s**2,(0,0),5);s=s**2*(.40+22*g**1.7);s=cv2.resize(s,(W,H),interpolation=cv2.INTER_AREA);np.save(mp('map_city'),s.astype(np.float16));print('lights',s.max(),np.percentile(s[s>.01],[50,90,99]))
sst=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def step_merge():
    """one map of the light that left the ground and the clouds at that moment, from every source, and what the night side is made of → tex_<W>.npy (16 bit)"""
    from polar import st
    rd=lambda n:np.load(mp(n),mmap_mode='r');g,gw,hh,bm,T,Bt,ref,city=[rd('map_'+n) for n in('g19','g19w','h','bm','Tall','B','ref','city')];vm=np.asarray(netCDF4.Dataset(gm('VIS'))['data'][0]).astype(np.float32);Pm,Tm=tables(0.,[640.]);Pm,Tm=Pm[:,:,:,0].mean(2),Tm[:,:,:,0].mean(2)
    pol=[]
    for s_ in('n20a','n21a','n20b','n21','n20'):                                   # laid over each other, the nearest in time on top, every edge faded over 160 km
        a=np.load(D+f'polar_{s_}.npz')['a'];n=np.maximum(a[0],1e-9);c=(a[0]>0).astype(np.uint8);c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));e=np.clip(cv2.distanceTransform(c,cv2.DIST_L2,5)/40,0,1);L=np.where(a[0]>0,(a[1]/n/.01442-a[2]/n)/np.maximum(a[3]/n,.2),0);bad=(a[0]<=0)|(L<0);g1=np.where(bad,0,1).astype(np.float32);L=np.where(bad,cv2.GaussianBlur((L*g1).astype(np.float32),(0,0),2.5)/(cv2.GaussianBlur(g1,(0,0),2.5)+1e-4),L);pol.append((L.astype(np.float32),e.astype(np.float32)))
    a=sum(L*(e>0) for L,e in pol);b=sum((e>0).astype(np.float32) for L,e in pol);k=lambda q,s_:cv2.GaussianBlur(q.astype(np.float32),(0,0),s_);far=(k(a,18)+.02*k(a,80))/(k(b,18)+.02*k(b,80)+1e-6);pol.insert(0,(far,np.ones(far.shape,np.float32)))      # last resort near the pole: the light round about, smeared
    lam=[470.,550.,640.];A=air.build(lam,haze=.04,alb=.1);mus=np.linspace(-.12,1,400);hs=np.array([0.,2,5,9,14]);E=np.stack([air.groundlight(np.full(400,z),mus,A) for z in hs])      # sunlight on level ground
    dif=np.zeros_like(E)
    for k,z in enumerate(hs):
        for j,m in enumerate(mus):
            o=np.empty(3);air.msL(A[1],6371.+z,m,o);dif[k,j]=o*1.6
    E=E+dif;O=np.lib.format.open_memmap(D+f'tex_{W}.npy','w+',np.uint16,(H,W,9));bmcloud=np.array([.88,.90,.92])
    for y in range(0,H,BL):
        la,lo=grid(y,y+BL);n=ll(la,lo);mu=(n@SUN).astype(np.float32);h=np.array(hh[y:y+BL],np.float32);G=np.array(g[:,y:y+BL],np.float32);w=np.array(gw[y:y+BL],np.float32);w=np.where(G[0]>-5,w,0);b=np.array(bm[y:y+BL]);l=lin(b);sea=sst(b[...,2].astype(np.float32)-1.5*b[...,0],2,14)*sst(-b.max(-1).astype(np.float32),-120,-80)
        clr=np.stack([l[...,2],l[...,1],l[...,0]],-1)*.62;deep=np.array([.030,.012,.003],np.float32);clr=clr*(1-sea[...,None])+(deep+np.maximum(clr-np.array([.055,.02,.006]),0)*.8)*sea[...,None];clr=np.minimum(clr,.6)
        # light arriving, at the height of whatever is on top
        j=np.clip((mu+.12)/1.12*399,0,398.99);a=j.astype(int);f=(j-a)[...,None];zi=np.clip(np.interp(h,hs,np.arange(5)),0,3.999);z0=zi.astype(int);zf=(zi-z0)[...,None];Eg=((E[z0,a]*(1-f)+E[z0,a+1]*f)*(1-zf)+(E[z0+1,a]*(1-f)+E[z0+1,a+1]*f)*zf).astype(np.float32)
        # the other two sources give one colour (red light): split it into cloud and ground
        v=merc(vm,la,lo);z=((la-90)/-.5-.5).astype(np.float32),((lo+180)/.5-.5).astype(np.float32);p=cv2.remap(Pm,z[1],z[0],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);t=cv2.remap(Tm,z[1],z[0],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);met=np.maximum(((np.maximum(v,0)/255)**2-p)/np.maximum(t,.3),0);east=(lo>40);edge=sst(180-lo,2,25);met=np.where(east,np.maximum((np.maximum(v,0)/255)**2-.045*np.clip(mu*3,0,1),0)/.72,met);wm=np.where(v>=0,1.,0)*sst(-la,-72.3,-68)*np.where(east,.6*edge,sst(lo,-28.4,-27.5)*sst(-vza(la,lo,0.),-80,-72))
        X,Y=st(la,lo);pl=0;den=0
        for k_,(L,e) in enumerate(pol):q=cv2.remap(L,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR);c=cv2.remap(e,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR);c=c*c*(3-2*c);pl=pl*(1-c)+q*c;den=den*(1-c)+c if k_ else 0*c
        wp=np.maximum(den*sst(la,50,58),sst(la,70,73));rs=1-w;om=wm*rs;rs=rs-om;op=wp*rs;rs=rs-op
        # nothing saw it: cloud from its coldness
        tt=np.array(T[y:y+BL],np.float32);cold=np.where(tt>150,np.clip((ref[y:y+BL]-tt-6)/38,0,1)**.8,.55);guess=(clr[...,2]*(1-cold)+.7*cold)*Eg[...,2];red=(met*om+pl*op+guess*rs)/np.maximum(om+op+rs,1e-6);rho=red/np.maximum(Eg[...,2],.004);k=np.clip((rho-clr[...,2])/(.75-clr[...,2]),0,1.25)[...,None]
        tone=np.array([1.05,1.02,1.],np.float32)*np.minimum(k,1)+np.array([.93,.98,1.],np.float32)*(1-np.minimum(k,1));one=np.maximum((clr*(1-np.minimum(k,1))+.80*k)*tone*np.maximum(Eg[...,2:],.0),0);one*=np.clip(red/np.maximum(one[...,2],1e-4),0,1.6)[...,None]
        gb,gr,gv=G[1],G[0],G[2];gg=.45*gr+.10*gv+.45*gb;three=np.stack([gb,np.maximum(gg,.0),gr],-1);day=three*w[...,None]+one*(1-w[...,None]);day=np.maximum(day,0)*sst(mu,-.125,-.07)[...,None]
        # what the Moon shines on
        rf=np.array(ref[y:y+BL],np.float32);t_=np.array(T[y:y+BL],np.float32);t_=np.where(t_>150,t_,rf-14);hi=.80*(1-np.exp(-(np.maximum(rf-t_-7,0)/26)**1.35));b_=np.array(Bt[y:y+BL],np.float32);low=sst(-b_,1.0,3.2)*sst(t_,258,268)*np.where(sea>.3,1.,.55)*.55;kk=np.maximum(hi,low)[...,None];gl=clr.mean(-1,keepdims=True);moonw=(gl+(clr-gl)*.55)*(1-kk/.8)+bmcloud*kk
        rn=gr/np.maximum(Eg[...,2],.01);cl=np.where(w>.5,sst(rn,.05,.20),sst(rho,.06,.22));wat=sea*(1-cl)
        enc=lambda q:np.clip(np.sqrt(np.clip(q,0,1.6)/1.6)*65535,0,65535).astype(np.uint16);O[y:y+BL,:,0:3]=enc(day);O[y:y+BL,:,3]=np.clip(h/17*65535,0,65535);O[y:y+BL,:,4:7]=enc(moonw);O[y:y+BL,:,7]=enc(np.minimum(np.array(city[y:y+BL],np.float32)/12.5,1.6));O[y:y+BL,:,8]=wat*65535
    O.flush()
if __name__=='__main__':globals()['step_'+sys.argv[1]]()
