"""plants, leaves and stones for Honeysuckle Woods, built point by point, plus the helpers that hand them to Blender"""
import bpy,numpy as np,math,os
SC='/home/user/lantern-engine/one_drop/data/scans/';DW='/home/user/lantern-engine/one_drop/data/woods/';pi=math.pi
# ------------------------------------------------------------------ meshes
def mesh(n,V,F,uv=None,col=None,mat=None,smooth=True,link=None):
    """V (n,3), F (m,3 or 4), uv (n,2) and col (n,3 linear) per point"""
    me=bpy.data.meshes.new(n);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);k=F.shape[1];me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if uv is not None:me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel())
    if col is not None:c=np.ones((len(V),4),np.float32);c[:,:3]=col;me.attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',c.ravel())
    me.update(calc_edges=True);o=bpy.data.objects.new(n,me)
    if mat:me.materials.append(mat)
    if link:link.objects.link(o)
    return o
def grid(nu,nv,wrap=False,off=0):
    """faces of a grid of nu x nv points (v runs fastest)"""
    a=np.arange(nu*nv).reshape(nu,nv);b=np.concatenate([a,a[:,:1]],1) if wrap else a;return np.stack([b[:-1,:-1],b[1:,:-1],b[1:,1:],b[:-1,1:]],-1).reshape(-1,4)+off
class Bag:
    """pieces collected into one mesh"""
    def __init__(s):s.V=[];s.F=[];s.U=[];s.C=[];s.n=0
    def add(s,V,F,uv=None,col=(1,1,1)):
        V=np.asarray(V,float).reshape(-1,3);s.V.append(V);s.F.append(np.asarray(F)+s.n);s.U.append(np.zeros((len(V),2)) if uv is None else np.asarray(uv,float).reshape(-1,2));s.C.append(np.broadcast_to(np.asarray(col,float),V.shape));s.n+=len(V);return s
    def out(s,n,mat,link=None):return mesh(n,np.concatenate(s.V),np.concatenate(s.F),np.concatenate(s.U),np.concatenate(s.C),mat,link=link)
def frames(P):
    """a turning-free frame along the line P: ahead, side, up"""
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12;a=np.array([0,0,1.]) if abs(T[0,2])<.9 else np.array([1.,0,0]);A=np.zeros_like(P)
    for i in range(len(P)):a=a-T[i]*(a@T[i]);a/=np.linalg.norm(a)+1e-12;A[i]=a
    return T,np.cross(T,A),A
def tube(P,r,k=8,col=(1,1,1)):
    """a round stem along P, r thick. → V,F,uv"""
    P=np.asarray(P,float);T,B,A=frames(P);r=np.broadcast_to(np.asarray(r,float),(len(P),));f=np.linspace(0,2*pi,k,endpoint=False);V=P[:,None]+r[:,None,None]*(np.cos(f)[None,:,None]*A[:,None]+np.sin(f)[None,:,None]*B[:,None]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    return V.reshape(-1,3),grid(len(P),k,True),np.stack([np.repeat(f[None]/(2*pi),len(P),0),np.repeat(L[:,None],k,1)],-1).reshape(-1,2)
def curve(P,n):
    """smooth line through a few points (Catmull-Rom)"""
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);t=np.linspace(0,len(P)-1-1e-9,n);i=t.astype(int);f=(t-i)[:,None];a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def turn(ax,a):
    ax=np.asarray(ax,float)/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def facing(z,x=None,r=None):
    """rotation whose third column is z (the leaf's upper face) and whose second is near x (where its tip points)"""
    z=np.asarray(z,float);z=z/np.linalg.norm(z);y=np.asarray(x,float);y=y-z*(y@z);y/=np.linalg.norm(y)+1e-12;return np.stack([np.cross(y,z),y,z],1)
# ------------------------------------------------------------------ one leaf
def wide(kind,t):
    s=np.sin
    if kind=='tulip':return np.interp(t,[0,.05,.16,.27,.36,.5,.62,.78,.9,1],[.10,.30,.42,.50,.36,.27,.26,.34,.40,.30])
    if kind=='maple':return np.interp(t,[0,.06,.16,.30,.42,.50,.62,.70,.85,1],[.08,.26,.34,.52,.34,.28,.33,.18,.08,.0])
    if kind=='oak':return .30*np.maximum(s(pi*t**.75),0)**.6*(1+.38*np.sign(s(2*pi*4*t+.6))*np.abs(s(2*pi*4*t+.6))**.6)
    if kind=='beech':return .31*np.maximum(s(pi*np.clip(t,0,1)**.82),0)**.85
    if kind=='round':return .46*np.maximum(s(pi*np.clip(t,0,1)**.9),0)**.62
    if kind=='long':return .15*np.maximum(s(pi*np.clip(t,0,1)**.8),0)**.75
def leaf(kind,L,r,nt=13,ns=7,curl=.0,bend=.0,crumple=.0,stalk=0.):
    """a leaf lying in xy, tip along +y, face up. → V,F,uv"""
    t=np.linspace(0,1,nt);S=np.linspace(-1,1,ns);T,s=np.meshgrid(t,S,indexing='ij');w=wide(kind,t)[:,None]*(1+.05*np.sin(t[:,None]*r.uniform(3,6)+r.uniform(0,6)+s*r.uniform(-.8,.8)))*(1+.012*r.normal(0,1,(nt,ns)));x=s*w;y=T.copy()
    if kind=='tulip':y=y+.15*np.abs(s)*T**5-.05*T**5
    if kind=='maple':y=y+.16*np.abs(s)*np.exp(-((T-.3)/.12)**2)+.10*np.abs(s)*np.exp(-((T-.62)/.08)**2)
    z=curl*(x*x)*1.5+.09*np.abs(x)*(1 if curl>=0 else -1)
    if crumple:z=z+crumple*sum(r.normal(0,1)/k*np.sin(k*4*x+r.uniform(0,6))*np.sin(k*3.3*y+r.uniform(0,6)) for k in(1,1.7,2.6))
    a=bend*y;Y=np.where(abs(bend)>1e-3,np.sin(a)/(bend if abs(bend)>1e-3 else 1),y);Z=np.where(abs(bend)>1e-3,(1-np.cos(a))/(bend if abs(bend)>1e-3 else 1),0);V=np.stack([x,Y-z*np.sin(a),Z+z*np.cos(a)],-1).reshape(-1,3)*L;V[:,1]+=stalk
    return V,grid(nt,ns),np.stack([s*.5+.5,T],-1).reshape(-1,2)
# ------------------------------------------------------------------ materials
def _nt(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();m.cycles.emission_sampling='NONE';return m,t,(lambda k,**a:_new(t,k,a)),t.links.new
def _new(t,k,a):
    n=t.nodes.new('ShaderNode'+k)
    for q,v in a.items():
        if q.startswith('i_'):n.inputs[int(q[2:]) if q[2:].isdigit() else q[2:].replace('_',' ')].default_value=v
        else:setattr(n,q,v)
    return n
AIR=dict(k=.05,cold=(.10,.105,.19),warm=(1.45,1.10,.74),sun=(0,1,0))
def air_group():
    """mist for rays the camera does not send itself (mirror images in water, light bounced around): the further, the more of the mist's own light"""
    g=bpy.data.node_groups.get('air')
    if g:return g
    g=bpy.data.node_groups.new('air','ShaderNodeTree');g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader');N=lambda k,**a:_new(g,k,a);L=g.links.new
    i=g.nodes.new('NodeGroupInput');o=g.nodes.new('NodeGroupOutput');lp=N('LightPath');m=N('Math',operation='MULTIPLY',i_1=-AIR['k']);L(lp.outputs['Ray Length'],m.inputs[0]);e=N('Math',operation='EXPONENT');L(m.outputs[0],e.inputs[0]);q=N('Math',operation='SUBTRACT',i_0=1.);L(e.outputs[0],q.inputs[1]);c=N('Math',operation='SUBTRACT',i_0=1.);L(lp.outputs['Is Camera Ray'],c.inputs[1]);f=N('Math',operation='MULTIPLY');L(q.outputs[0],f.inputs[0]);L(c.outputs[0],f.inputs[1])
    ge=N('NewGeometry');d=N('VectorMath',operation='DOT_PRODUCT');L(ge.outputs['Incoming'],d.inputs[0]);d.inputs[1].default_value=[-x for x in AIR['sun']];r=N('MapRange',i_1=.2,i_2=1.,i_3=0.,i_4=1.);L(d.outputs['Value'],r.inputs[0]);p=N('Math',operation='POWER',i_1=1.3);L(r.outputs[0],p.inputs[0]);mx=N('Mix',data_type='RGBA');L(p.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(*AIR['cold'],1);mx.inputs[7].default_value=(*AIR['warm'],1);em=N('Emission');L(mx.outputs[2],em.inputs[0]);ms=N('MixShader');L(f.outputs[0],ms.inputs[0]);L(i.outputs[0],ms.inputs[1]);L(em.outputs[0],ms.inputs[2]);L(ms.outputs[0],o.inputs[0]);return g
def finish(t,L,sh,disp=None):
    a=t.nodes.new('ShaderNodeGroup');a.node_tree=air_group();o=t.nodes.new('ShaderNodeOutputMaterial');L(sh,a.inputs[0]);L(a.outputs[0],o.inputs['Surface'])
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def find(folder,*keys):
    d=SC+folder+'/textures/'
    for f in sorted(os.listdir(d)):
        if all(k in f for k in keys):return d+f
def leafy(n,base,t,L,N,trans=.5,rough=.38,wet=.55,normal=None,warm=(1.35,1.15,.45),alpha=None,rtex=None):
    """something thin: light falls on it, through it, and glints off its wet skin"""
    df=N('BsdfDiffuse');L(base,df.inputs[0]);tc=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(base,tc.inputs[6]);tc.inputs[7].default_value=(*warm,1);tr=N('BsdfTranslucent');L(tc.outputs[2],tr.inputs[0]);m=N('MixShader',i_0=trans);L(df.outputs[0],m.inputs[1]);L(tr.outputs[0],m.inputs[2]);g=N('BsdfAnisotropic',i_1=rough);g.inputs[0].default_value=(1,1,1,1)
    if rtex:mr=N('Math',operation='MULTIPLY',i_1=rough*1.6);L(rtex,mr.inputs[0]);L(mr.outputs[0],g.inputs[1])
    ge=N('NewGeometry');dt=N('VectorMath',operation='DOT_PRODUCT');L(ge.outputs['Incoming'],dt.inputs[0]);L(normal if normal else ge.outputs['Normal'],dt.inputs[1]);ab=N('Math',operation='ABSOLUTE');L(dt.outputs['Value'],ab.inputs[0]);om=N('Math',operation='SUBTRACT',i_0=1.);L(ab.outputs[0],om.inputs[1]);pw=N('Math',operation='POWER',i_1=4.5);L(om.outputs[0],pw.inputs[0]);sc=N('Math',operation='MULTIPLY_ADD',i_1=.55,i_2=.045);L(pw.outputs[0],sc.inputs[0]);fm=N('Math',operation='MULTIPLY',i_1=wet*1.6);L(sc.outputs[0],fm.inputs[0]);m2=N('MixShader');L(fm.outputs[0],m2.inputs[0]);L(m.outputs[0],m2.inputs[1]);L(g.outputs[0],m2.inputs[2])
    if normal:
        for q in(df,tr,g):L(normal,q.inputs['Normal'])
    s=m2.outputs[0]
    if alpha:tp=N('BsdfTransparent');ma=N('MixShader');L(alpha,ma.inputs[0]);L(tp.outputs[0],ma.inputs[1]);L(s,ma.inputs[2]);s=ma.outputs[0]
    finish(t,L,s)
def vary(N,L,c,h=.03,s=.25,v=.5,base=(.5,1.,1.)):
    """every copy a little different: hue, strength and brightness"""
    o=N('ObjectInfo');H=N('HueSaturation');L(c,H.inputs['Color'])
    for q,(b,a,k) in zip(('Hue','Saturation','Value'),((base[0],h,1.),(base[1],s,7.13),(base[2],v,3.71))):m=N('Math',operation='MULTIPLY',i_1=k);L(o.outputs['Random'],m.inputs[0]);f=N('Math',operation='FRACT');L(m.outputs[0],f.inputs[0]);r=N('MapRange',i_1=0.,i_2=1.,i_3=b-a,i_4=b+a);L(f.outputs[0],r.inputs[0]);L(r.outputs[0],H.inputs[q])
    return H.outputs[0]
def scanleaf(n,folder,key='',uv='UVMap',base=(.5,1.,1.),trans=.5,rough=.4,wet=.5,warm=(1.35,1.15,.45),v=.35,h=.02,alphakey='alpha'):
    m,t,N,L=_nt(n);u=N('Attribute',attribute_name=uv)
    def tx(k,data):
        p=find(folder,key,k)
        if not p:return None
        i=N('TexImage');i.image=img(p,data);L(u.outputs[1],i.inputs[0]);return i.outputs[0]
    c=tx('diff',False);nm=N('NormalMap',i_0=.8);no=tx('nor_gl',True);L(no,nm.inputs[1]);leafy(n,vary(N,L,c,h=h,s=.15,v=v*base[2],base=base),t,L,N,trans,rough,wet,nm.outputs[0],warm,tx(alphakey,True),tx('rough',True));return m
def colleaf(n,trans=.5,rough=.35,wet=.5,warm=(1.3,1.15,.5),v=.3,h=.02,veins=0.,base=(.5,1.,1.)):
    """leaf coloured by its own points ('Col'), with veins drawn from uv"""
    m,t,N,L=_nt(n);a=N('Attribute',attribute_name='Col');c=a.outputs[0]
    if veins:
        u=N('UVMap',uv_map='UVMap');x=N('SeparateXYZ');L(u.outputs[0],x.inputs[0]);d=N('Math',operation='SUBTRACT',i_1=.5);L(x.outputs[0],d.inputs[0]);ab=N('Math',operation='ABSOLUTE');L(d.outputs[0],ab.inputs[0]);k=N('Math',operation='MULTIPLY_ADD',i_1=-.55);L(ab.outputs[0],k.inputs[0]);L(x.outputs[1],k.inputs[2]);w=N('Math',operation='MULTIPLY',i_1=52.);L(k.outputs[0],w.inputs[0]);s=N('Math',operation='SINE');L(w.outputs[0],s.inputs[0]);r=N('MapRange',i_1=.82,i_2=1.,i_3=0.,i_4=1.);L(s.outputs[0],r.inputs[0]);mr=N('MapRange',i_1=.012,i_2=.035,i_3=1.,i_4=0.);L(ab.outputs[0],mr.inputs[0]);mx=N('Math',operation='MAXIMUM');L(r.outputs[0],mx.inputs[0]);L(mr.outputs[0],mx.inputs[1]);f=N('Math',operation='MULTIPLY',i_1=veins);L(mx.outputs[0],f.inputs[0]);q=N('Mix',data_type='RGBA');L(f.outputs[0],q.inputs[0]);L(c,q.inputs[6]);q.inputs[7].default_value=(.30,.33,.12,1);c=q.outputs[2]
    leafy(n,vary(N,L,c,h=h,s=.12,v=v*base[2],base=base),t,L,N,trans,rough,wet,None,warm);return m
def plain(n,rough=.6,wet=.2,v=.2):
    m,t,N,L=_nt(n);a=N('Attribute',attribute_name='Col');leafy(n,vary(N,L,a.outputs[0],h=.01,s=.1,v=v),t,L,N,0.,rough,wet);return m
# ------------------------------------------------------------------ scattering
def scatter(name,col,P,R,S,I,link):
    """copies of the things in collection col: places P (n,3), turns R (n,3 euler), sizes S (n), which one I (n)"""
    n=len(P);me=bpy.data.meshes.new(name);me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel());me.attributes.new('rot','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(R,np.float32).ravel());S=np.asarray(S,np.float32);S=S if S.ndim==2 else np.repeat(S[:,None],3,1);me.attributes.new('scl','FLOAT_VECTOR','POINT').data.foreach_set('vector',S.ravel());me.attributes.new('idx','INT','POINT').data.foreach_set('value',np.asarray(I,np.int32));o=bpy.data.objects.new(name,me);link.objects.link(o)
    g=bpy.data.node_groups.new('gn_'+name,'GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new;a=N('NodeGroupInput');b=N('NodeGroupOutput');c=N('GeometryNodeCollectionInfo');c.inputs['Collection'].default_value=col;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True;i=N('GeometryNodeInstanceOnPoints');i.inputs['Pick Instance'].default_value=True;L(a.outputs[0],i.inputs['Points']);L(c.outputs[0],i.inputs['Instance'])
    for k,d,s in(('idx','INT','Instance Index'),('rot','FLOAT_VECTOR','Rotation'),('scl','FLOAT_VECTOR','Scale')):q=N('GeometryNodeInputNamedAttribute');q.data_type=d;q.inputs[0].default_value=k;L(q.outputs[0],i.inputs[s])
    L(i.outputs[0],b.inputs[0]);o.modifiers.new('gn','NODES').node_group=g;return o
def euler(M):
    """rotation matrices (n,3,3) → euler xyz"""
    M=np.asarray(M);y=-np.arcsin(np.clip(M[:,2,0],-1,1));return np.stack([np.arctan2(M[:,2,1],M[:,2,2]),y,np.arctan2(M[:,1,0],M[:,0,0])],1)
def onto(Nr,spin,lean=None):
    """turns that stand things up along the directions Nr (n,3), spun by spin (n)"""
    z=Nr/np.linalg.norm(Nr,axis=1,keepdims=True);a=np.stack([np.cos(spin),np.sin(spin),0*spin],1);x=a-z*(a*z).sum(1,keepdims=True);x/=np.linalg.norm(x,axis=1,keepdims=True);return euler(np.stack([x,np.cross(z,x),z],2))
def col(name,scene=True,hide=False):
    c=bpy.data.collections.new(name)
    if scene:bpy.context.scene.collection.children.link(c)
    return c
