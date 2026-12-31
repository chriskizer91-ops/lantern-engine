"""puts Honeysuckle Woods together from the parts → data/woods/woods.blend        python3 build.py"""
import bpy,sys,os,numpy as np,math,cv2,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grow import *;from grow import _nt;import place as P0;from place import land,normal,stream,half,water,mossy,fbm,noise,smooth,SUN,FLOWER,EYE
from scipy.ndimage import map_coordinates,gaussian_filter
AIR.update(sun=tuple(SUN));rng=np.random.default_rng;t0=time.time()
bpy.ops.wm.open_mainfile(filepath=DW+'parts.blend');S=bpy.context.scene;VL=bpy.context.view_layer
G=bpy.data.node_groups['air']
LIB={c.name[2:]:c for c in bpy.data.collections if c.name.startswith('P_')}
for c in LIB.values():
    lc=VL.layer_collection.children.get(c.name)
    if lc:lc.exclude=True
W_=col('woods');M={m.name:m for m in bpy.data.materials};say=lambda *a:print(*a,f'{time.time()-t0:.0f}s',flush=True)
def put(name,part,p,rot,s,i=None,seed=0):
    """scatter part copies; i None = any"""
    n=len(p)
    if not n:return
    k=len(LIB[part].objects);scatter(name,LIB[part],p,rot,s,rng(seed+5).integers(0,k,n) if i is None else i,W_)
def spin(n,seed,tilt=.0):r=rng(seed);return np.stack([r.normal(0,1,n)*tilt,r.normal(0,1,n)*tilt,r.uniform(0,2*pi,n)],1)
# ------------------------------------------------------------------ bark
BARK={}
def bark(n):
    if n not in BARK:
        z=np.load(DW+f'bark_{n}.npz');h=z['h'].astype(np.float32);c=z['c'].astype(np.float32);r=rng(len(n)+9);H,Wd=h.shape
        q=gaussian_filter(r.normal(0,1,(H//4+1,Wd//4+1)).astype(np.float32),(34,3.4));q/=q.std();q2=gaussian_filter(r.normal(0,1,q.shape).astype(np.float32),(20,2.));q2/=q2.std();old=np.minimum(np.abs(q),1.1)/1.1*.75+np.minimum(np.abs(q2),1.)*.25;old=cv2.resize(old,(Wd,H),interpolation=cv2.INTER_CUBIC)      # old furrows: a net of long valleys
        BARK[n]=(h,c,old)
        hs=np.clip((h-.5)*3.2,-1,1);lum=np.clip(c*(1.02+.55*hs[...,None]),0,1);s=np.where(lum<=.0031308,lum*12.92,1.055*lum**(1/2.4)-.055);cv2.imwrite(DW+f'bark_{n}.jpg',(np.clip(s,0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,94]);cv2.imwrite(DW+f'bark_{n}_h.png',(np.clip(h,0,1)*255).astype(np.uint8))
    return BARK[n]
MM=.0015;MAC=2.4
def barkmat(n):
    k='bark_'+n
    if k in M:return M[k]
    m,t,N,L=_nt(k);u=N('UVMap',uv_map='UVMap');i=N('TexImage');i.image=img(DW+f'bark_{n}.jpg');L(u.outputs[0],i.inputs[0]);hi=N('TexImage');hi.image=img(DW+f'bark_{n}_h.png',True);L(u.outputs[0],hi.inputs[0])
    a=N('Attribute',attribute_name='Col');sp=N('SeparateColor');L(a.outputs[0],sp.inputs[0])                                                       # red: moss, green: light or dark, blue: wet
    q=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(i.outputs[0],q.inputs[6]);cg=N('CombineColor');[L(sp.outputs[1],cg.inputs[j]) for j in range(3)];L(cg.outputs[0],q.inputs[7]);g=N('NewGeometry');n1=N('TexNoise',i_Scale=95.,i_Detail=5.,i_Roughness=.65);L(g.outputs['Position'],n1.inputs['Vector']);n2=N('TexNoise',i_Scale=6.,i_Detail=8.,i_Roughness=.7);L(g.outputs['Position'],n2.inputs['Vector'])
    mc=N('Mix',data_type='RGBA');L(n1.outputs[0],mc.inputs[0]);mc.inputs[6].default_value=(.003,.0065,.0012,1);mc.inputs[7].default_value=(.080,.095,.014,1);ad=N('Math',operation='MULTIPLY_ADD',i_1=1.25);L(sp.outputs[0],ad.inputs[0]);k2=N('Math',operation='SUBTRACT',i_1=.62);L(n2.outputs[0],k2.inputs[0]);L(k2.outputs[0],ad.inputs[2]);hb=N('Math',operation='MULTIPLY_ADD',i_1=.5);L(hi.outputs[0],hb.inputs[0]);h0=N('Math',operation='SUBTRACT',i_1=.25);L(ad.outputs[0],h0.inputs[0]);L(h0.outputs[0],hb.inputs[2]);mk=N('MapRange',i_1=.30,i_2=.52);L(hb.outputs[0],mk.inputs[0])
    n3=N('TexNoise',i_Scale=3.2,i_Detail=7.,i_Roughness=.7);L(g.outputs['Position'],n3.inputs['Vector']);wr=N('MapRange',i_1=.40,i_2=.62);L(n3.outputs[0],wr.inputs[0]);tn=N('Mix',data_type='RGBA');L(wr.outputs[0],tn.inputs[0]);tn.inputs[6].default_value=(1.02,.82,.64,1);tn.inputs[7].default_value=(1.05,1.08,1.05,1);mp=N('Mapping');L(g.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1,1,.38);n4=N('TexNoise',i_Scale=170.,i_Detail=5.,i_Roughness=.75);L(mp.outputs[0],n4.inputs['Vector']);gr=N('MapRange',i_1=.30,i_2=.70,i_3=.35,i_4=1.65);L(n4.outputs[0],gr.inputs[0]);q2=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(q.outputs[2],q2.inputs[6]);L(gr.outputs[0],q2.inputs[7]);qt=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(q2.outputs[2],qt.inputs[6]);L(tn.outputs[2],qt.inputs[7]);c=N('Mix',data_type='RGBA');L(mk.outputs[0],c.inputs[0]);L(qt.outputs[2],c.inputs[6]);L(mc.outputs[2],c.inputs[7]);P=N('BsdfPrincipled');L(c.outputs[2],P.inputs['Base Color']);ro=N('MapRange',i_1=0.,i_2=1.,i_3=.85,i_4=.55);L(sp.outputs[2],ro.inputs[0]);P.inputs['Specular IOR Level'].default_value=.35;rm=N('Mix',data_type='FLOAT',i_3=.8);L(mk.outputs[0],rm.inputs[0]);L(ro.outputs[0],rm.inputs[2]);L(rm.outputs[0],P.inputs['Roughness'])
    b=N('Bump',i_0=1.,i_1=.012);hm=N('Mix',data_type='FLOAT');L(mk.outputs[0],hm.inputs[0]);ha=N('Math',operation='MULTIPLY_ADD',i_1=.55);L(n4.outputs[0],ha.inputs[0]);L(hi.outputs[0],ha.inputs[2]);L(ha.outputs[0],hm.inputs[2]);L(n1.outputs[0],hm.inputs[3]);L(hm.outputs[0],b.inputs['Height']);L(b.outputs[0],P.inputs['Normal']);finish(t,L,P.outputs[0]);M[k]=m;return m
def lobes(th,seed,n):
    r=rng(seed);a=np.linspace(0,2*pi,n,endpoint=False)+r.normal(0,.55/n*3,n);w=r.uniform(.16,.30,n);h=r.uniform(.45,1.1,n);d=(th[...,None]-a+pi)%(2*pi)-pi;return (h*np.exp(-(d/w)**2)).max(-1),a,h
def trunk(name,kind,r0,top,seed,du,dz,flare=.75,lam=.42,depth=.042,lean=(0,0),z0=-.5,nl=7,at=(0,0),moss=1.,back=None,zfine=None,shade=1.,marks=()):
    """a great old trunk standing at `at`. du,dz: size of the net. back: how coarse the side away from the camera may be"""
    h,c,old=bark(kind);r=rng(seed);n=max(24,int(2*pi*r0/du));th=np.linspace(0,2*pi,n,endpoint=False)-pi
    if back:
        d=np.where(np.abs(th)<2.05,1.,back);d=np.convolve(np.r_[d,d,d],np.ones(9)/9,'same')[n:2*n];q=np.cumsum(1/d);m=int(q[-1]);th=np.interp(np.linspace(q[0],q[-1],m,endpoint=False),q,th);n=m
    z=np.arange(z0,min(top,zfine or top),dz);z=np.r_[z,np.arange(z[-1]+dz*4,top,.25)] if zfine and top>zfine else z
    Th,Z=np.meshgrid(th,z,indexing='ij');lo,la,lh=lobes(Th,seed,nl);zz=np.maximum(Z,0);f=flare*r0*(np.exp(-zz/lam)*(.18+.82*lo)+.16*np.exp(-zz/(lam*3.2)));f=f+np.minimum(Z,0)*-.8*lo*r0
    body=r0*(1-.012*zz)*(1+.030*np.sin(2*Th+r.uniform(0,6)+.3*zz)+.022*np.sin(3*Th+r.uniform(0,6)-.4*zz)+.014*np.sin(5*Th+zz*.5))
    U_=lambda t:(t+pi)*r0
    H,Wd=h.shape;U=(Th+pi)*r0+r.uniform(0,2);wob=.05*np.sin(zz*1.3+r.uniform(0,6))+.03*np.sin(zz*3.1);px=((U+wob)/MM);py=(Z-z0+r.uniform(0,.3))/MM;extra=0*Th;dim=0*Th+1;calm=0*Th+1
    for kd,t_,z_,w_,h_ in marks:                                                                                                                 # what a long life leaves on a trunk: knots the furrows flow around, a healed cleft, a place where the bark has come off
        dx=((Th-t_)*r0+.02*np.sin(zz*9+t_*7))/w_;dy=(Z-z_)/h_;q=np.exp(-dx*dx-dy*dy);rr=np.sqrt(dx*dx+dy*dy)
        if kd=='knot':px=px-1.15*w_*dx*np.exp(-.8*(dx*dx+dy*dy))/MM;extra=extra+.42*w_*q+.07*w_*np.sin(rr*11+1.3*np.arctan2(dy,dx))*np.exp(-(rr/1.0)**4)-.16*w_*np.exp(-(dx/.16)**2-(dy/.5)**2);dim=dim*(1-.35*np.exp(-(dx/.16)**2-(dy/.5)**2))
        if kd=='cleft':k_=np.exp(-np.abs(dy)**5);b_=.16+.30*(1-dy*dy).clip(0,1)*(1+.35*np.sin(Z*23+t_*9)*np.sin(Z*9));extra=extra+k_*(-1.25*w_*np.exp(-(dx/b_)**4)+.50*w_*np.exp(-((np.abs(dx)-b_-.42)/.34)**2));dim=dim*(1-.88*k_*np.exp(-(dx/b_)**4));px=px-.7*w_*np.sign(dx)*np.exp(-np.abs(dx)*1.1)*k_/MM
        if kd=='bare':e_=np.exp(-(np.maximum(0,np.maximum(np.abs(dx+.30*np.sin(Z*8)+.16*np.sin(Z*31)),np.abs(dy+.12*np.sin(dx*5+1)))-.72)/.10)**2);calm=calm*(1-.93*e_);extra=extra-.030*e_+.010*e_*np.sin(U_(Th)*38+1.5*np.sin(Z*4));dim=dim*(1+.75*e_)
    px=np.abs((px+Wd)%(2*Wd-2)-Wd+1);py=np.abs((py+H)%(2*H-2)-H+1);sm=lambda A:map_coordinates(A,[py,px],order=1,mode='nearest')
    hb=sm(h)-.5;big=map_coordinates(gaussian_filter(h,2.2),[np.abs((py/MAC+410+H)%(2*H-2)-H+1),np.abs((px/MAC+900+Wd)%(2*Wd-2)-Wd+1)],order=1)-.5;flat=lambda q,k:np.where(q>0,k*(1-np.exp(-q/k)),q);bg=flat(big+.02,.045);ol=sm(old)                 # the same bark twice: once at its own size, once much bigger, for the deep old furrows between flat ridges
    disp=depth*(3.4*bg+.95*flat(hb,.10)+.16*(ol-.75))*calm;R=body+f+disp+extra;cav=np.clip(1.0+(4.2*np.minimum(bg,.03)+1.1*np.minimum(hb,.12))*calm,.10,1.25)*dim
    cx=at[0]+lean[0]*zz+.05*np.sin(zz*.45+seed);cy=at[1]+lean[1]*zz+.04*np.sin(zz*.38+seed*2);a=Th-pi/2;V=np.stack([cx+R*np.cos(a),cy+R*np.sin(a),Z+float(land(*at,False))],-1)
    north=math.radians(90+90-0)                                                                                                                  # moss likes the shaded north side: to the camera's left, a little behind it
    nd=np.array([-math.sin(math.radians(P0.THETA+68.24)),math.cos(math.radians(P0.THETA+68.24))]);no=np.cos(a)*nd[0]+np.sin(a)*nd[1];ms=np.clip(.42*(no*.5+.5)+.55*np.exp(-zz/.8)+.42*fbm(Th*r0*1.6,zz*.7,seed%50,4)+.10-.05*zz,0,1)*moss
    cl=np.stack([ms,(1+.40*fbm(Th*r0*.9,zz*.35,seed%50+3,3))*cav*shade,np.clip(.35+.6*np.exp(-zz/.6)+.5*fbm(Th*r0*2,zz*.5,seed%50+7,3),0,1)],-1)
    uv=np.stack([px*0+((U+wob)/MM)/Wd,1-((Z-z0)/MM)/H],-1);uv[...,0]=px/Wd;uv[...,1]=1-py/H
    o=mesh(name,V.reshape(-1,3),grid(n,len(z),False),uv.reshape(-1,2),cl.reshape(-1,3),barkmat(kind),link=W_);F=np.stack([np.arange(len(z)-1)+(n-1)*len(z),np.arange(len(z)-1),np.arange(1,len(z)),np.arange(1,len(z))+(n-1)*len(z)],1)
    me=o.data;k=len(me.polygons)*4                                                                                                               # close the ring
    o2=mesh(name+'_seam',V[[-1,0]].reshape(-1,3),grid(2,len(z)),uv[[-1,-1]].reshape(-1,2),cl[[-1,0]].reshape(-1,3),barkmat(kind),link=W_);return dict(o=o,V=V,a=a,z=z,th=th,moss=ms,la=la,lh=lh,r0=r0,at=np.array(at),lean=lean,seam=o2)
def surface(T,th,z):
    """point and outward direction on a trunk at angle th (0 = towards the camera), height z"""
    i=np.searchsorted(T['th'],th).clip(1,len(T['th'])-2);j=np.searchsorted(T['z'],z).clip(1,len(T['z'])-2);k=4;V=T['V'];iu=np.minimum(i+k,len(T['th'])-1);il=np.maximum(i-k,0);ju=np.minimum(j+k,len(T['z'])-1);jl=np.maximum(j-k,0);n=np.cross(V[iu,j]-V[il,j],V[i,ju]-V[i,jl]);n/=np.linalg.norm(n,axis=-1,keepdims=True);return V[i,j],n
def root(name,kind,P,r,seed,du=.008,moss=.9):
    """a root lying on the ground along P, r thick"""
    h,c,old=bark(kind);R=rng(seed);P=np.asarray(P);T,B,A=frames(P);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(10,int(2*pi*r.mean()/du));f=np.linspace(0,2*pi,n+1);H,Wd=h.shape;x0,y0=R.integers(0,Wd-900),R.integers(0,H-10);Fm,Lm=np.meshgrid(f,L);px=(x0+Fm/(2*pi)*2*pi*r.mean()/MM)%(Wd-1);py=np.abs((y0+Lm/MM+H)%(2*H-2)-H+1);hb=map_coordinates(h,[py,px],order=1)-.5;hb=hb*np.minimum(1,np.minimum(Fm,2*pi-Fm)/.4);RR=r[:,None]*(1+.16*np.sin(2*Fm+Lm*5+seed)+.10*np.sin(3*Fm-Lm*9)+.10*np.sin(Lm*11+Fm)+.35*fbm(Lm*4,Fm*.8,seed%60+3,3))+.026*hb*np.clip(r[:,None]/.05,.3,1);D=np.cos(Fm)[...,None]*A[:,None]+np.sin(Fm)[...,None]*B[:,None];V=P[:,None]+RR[...,None]*D;ms=np.clip(.25+.75*D[...,2]+.6*fbm(Lm*2.5,Fm,seed%60,4),0,1)*moss;cl=np.stack([ms,.8+0*ms,.7+0*ms],-1);uv=np.stack([px/Wd,1-py/H],-1);mesh(name,V.reshape(-1,3),grid(len(L),n+1),uv.reshape(-1,2),cl.reshape(-1,3),barkmat(kind),link=W_);return V,D,ms
exec(open(os.path.dirname(os.path.abspath(__file__))+'/scene.py').read())
