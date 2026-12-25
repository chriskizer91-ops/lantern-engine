import bpy, numpy as np, math, time, os
from mathutils import Matrix, Vector
rng=np.random.default_rng(7)
TAU=2*np.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';return s
# ───────── noise ─────────
def _h(ix,iy,iz=0,seed=0):
    n=(ix.astype(np.int64)*374761393+iy.astype(np.int64)*668265263+np.int64(iz if np.isscalar(iz) else 0)*2147483647+(iz.astype(np.int64)*1440670441 if not np.isscalar(iz) else 0)+seed*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff;n=((n^(n>>16))*2246822519)&0xffffffff
    return ((n^(n>>15))&0xffffff)/16777216.0
def vn2(x,y,seed=0):
    ix=np.floor(x);iy=np.floor(y);u=x-ix;v=y-iy;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10)
    a=_h(ix,iy,0,seed);b=_h(ix+1,iy,0,seed);c=_h(ix,iy+1,0,seed);d=_h(ix+1,iy+1,0,seed)
    return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v
def fbm2(x,y,o=5,seed=0,gain=.5):
    s=0;a=.5;t=0
    for i in range(o):
        s=s+a*vn2(x,y,seed+i);t+=a;a*=gain;x,y=x*1.62-y*1.18+13.7,x*1.18+y*1.62+5.1
    return s/t
def vn3(x,y,z,seed=0):
    ix=np.floor(x);iy=np.floor(y);iz=np.floor(z);u=x-ix;v=y-iy;w=z-iz;f=lambda t:t*t*(3-2*t);u=f(u);v=f(v);w=f(w);r=0
    for dz in(0,1):
        a=_h(ix,iy,iz+dz,seed);b=_h(ix+1,iy,iz+dz,seed);c=_h(ix,iy+1,iz+dz,seed);d=_h(ix+1,iy+1,iz+dz,seed)
        r=r+(a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v)*((1-w) if dz==0 else w)
    return r
def fbm3(p,o=4,seed=0):
    s=0;a=.5;t=0;x,y,z=p[:,0],p[:,1],p[:,2]
    for i in range(o):s=s+a*vn3(x,y,z,seed+i);t+=a;a*=.5;x,y,z=x*2.03+3.1,y*2.03+7.7,z*2.03+1.9
    return s/t
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
# ───────── mesh ─────────
def mesh(name,V,F,mat=None,smooth=True,attrs=None,link=True,mats=None,mi=None):
    V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);m=bpy.data.meshes.new(name);k=F.shape[1]
    m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel())
    m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    try:m.polygons.foreach_set('loop_total',np.full(len(F),k,np.int32))
    except Exception:pass
    if mi is not None:m.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    m.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
    for n,a in (attrs or {}).items():
        a=np.asarray(a,np.float32);at=m.attributes.new(n,'FLOAT','POINT');at.data.foreach_set('value',a)
    m.update();m.validate(clean_customdata=False) if False else None
    for x in (mats or ([mat] if mat else [])):m.materials.append(x)
    o=bpy.data.objects.new(name,m)
    if link:bpy.context.scene.collection.objects.link(o)
    return o
class B:  # batch builder with per-face materials
    def __init__(s):s.V=[];s.F=[];s.M=[];s.n=0;s.A=[]
    def add(s,V,F,mi=0,a=0):
        V=np.asarray(V,float);F=np.asarray(F,int)
        if F.shape[1]==3:F=np.c_[F,F[:,2]]
        s.V.append(V);s.F.append(F+s.n);s.M.append(np.full(len(F),mi));s.A.append(np.full(len(V),a,float) if np.isscalar(a) else a);s.n+=len(V)
    def obj(s,name,mats,smooth=True,link=True):
        V=np.concatenate(s.V);F=np.concatenate(s.F);M=np.concatenate(s.M);tri=F[:,2]==F[:,3]
        # keep quads as quads, triangles as triangles
        lt=np.where(tri,3,4);ls=np.r_[0,np.cumsum(lt)[:-1]];mask=np.ones(F.shape,bool);mask[tri,3]=False;vi=F[mask]
        m=bpy.data.meshes.new(name);m.vertices.add(len(V));m.vertices.foreach_set('co',V.astype(np.float32).ravel());m.loops.add(len(vi));m.loops.foreach_set('vertex_index',vi.astype(np.int32))
        m.polygons.add(len(F));m.polygons.foreach_set('loop_start',ls.astype(np.int32));m.polygons.foreach_set('material_index',M.astype(np.int32));m.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
        at=m.attributes.new('a','FLOAT','POINT');at.data.foreach_set('value',np.concatenate(s.A).astype(np.float32));m.update()
        for x in mats:m.materials.append(x)
        o=bpy.data.objects.new(name,m)
        if link:bpy.context.scene.collection.objects.link(o)
        return o
def grid(U,Vn):  # faces of a U×V vertex grid
    i=np.arange(U*Vn).reshape(U,Vn);return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
def tube(P,R,n=8,cap=True,tw=0):
    P=np.asarray(P,float);R=np.broadcast_to(np.asarray(R,float),(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    up=np.array([.13,.21,.97]) if abs(T[0,2])<.9 else np.array([1,.1,.05]);Vs=[]
    for k in range(len(P)):
        s=np.cross(T[k],up);s/=np.linalg.norm(s)+1e-9;u=np.cross(s,T[k]);up=u;a=np.arange(n)/n*TAU+tw*k
        Vs.append(P[k]+R[k]*(np.cos(a)[:,None]*s+np.sin(a)[:,None]*u))
    V=np.concatenate(Vs);i=np.arange(len(P)*n).reshape(len(P),n);j=np.roll(i,-1,1);F=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
    if cap:
        c0=len(V);V=np.r_[V,P[:1],P[-1:]];F=np.r_[F,np.stack([np.full(n,c0),j[0],i[0],i[0]],-1),np.stack([np.full(n,c0+1),i[-1],j[-1],j[-1]],-1)]
    return V,F
def box(c,s,rot=None,bev=0):
    X=np.array([[x,y,z] for z in(-1,1) for y in(-1,1) for x in(-1,1)],float)*np.asarray(s)/2
    F=np.array([[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]])
    if rot is not None:X=X@np.asarray(rot).T
    return X+np.asarray(c),F
def rotz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def roty(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def ico(n):
    import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1);V=np.array([v.co for v in bm.verts]);F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();return V,F
_ico={}
def stone(seed,sub=4,cuts=11,flat=.75,rough=.035):
    if sub not in _ico:_ico[sub]=ico(sub)
    V,F=_ico[sub];V=V.copy();r=np.random.default_rng(seed)
    for k in range(cuts):
        n=r.normal(size=3);n[2]*=.8;n/=np.linalg.norm(n);d=.60+r.random()*.32;h=V@n;over=np.maximum(h-d,0);V-=np.outer(over*.93,n)
    V*=1+(fbm3(V*2.2+seed*3.3,4,seed)-.5)[:,None]*.22;V*=1+(fbm3(V*9+seed,4,seed+9)-.5)[:,None]*rough*2;V[:,2]*=flat
    return V,F
# ───────── materials ─────────
MAT={}
SSS=0.
COVER=.46
def nodes(name):
    m=bpy.data.materials.new(name)
    try:m.use_nodes=True
    except Exception:pass
    t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');MAT[name]=m;return m,t,out
def N(t,k,**kw):
    n=t.nodes.new('ShaderNode'+k)
    for a,b in kw.items():
        if a.startswith('i_'):
            key=a[2:].replace('_',' ');s=[x for x in n.inputs if x.name.lower()==key.lower()]
            (s[0] if s else n.inputs[int(key)]).default_value=b
        else:setattr(n,a,b)
    return n
def ramp(t,fac,stops):
    r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1) if len(c)==3 else c
    t.links.new(fac,r.inputs[0]);return r.outputs[0]
def bump(t,h,st=.3,d=.02,nrm=None):
    b=N(t,'Bump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=d;t.links.new(h,b.inputs['Height'])
    if nrm:t.links.new(nrm,b.inputs['Normal'])
    return b.outputs[0]
def noise(t,scale,detail=5,rough=.55,vec=None,dist=0):
    n=N(t,'TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist
    if vec is not None:t.links.new(vec,n.inputs['Vector'])
    return n.outputs[0]
def pos(t,obj=False,scale=(1,1,1),rot=(0,0,0)):
    c=N(t,'TexCoord');m=N(t,'Mapping');m.inputs['Scale'].default_value=scale;m.inputs['Rotation'].default_value=rot;t.links.new(c.outputs['Object'] if obj else N(t,'NewGeometry').outputs['Position'],m.inputs[0]);return m.outputs[0]
def princ(t,out,**kw):
    p=N(t,'BsdfPrincipled')
    for k,v in kw.items():p.inputs[k.replace('_',' ')].default_value=v
    t.links.new(p.outputs[0],out.inputs[0]);return p
def mixc(t,f,a,b,mode='MIX'):
    m=t.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode;ins=[i for i in m.inputs if i.type=='RGBA'];fa=m.inputs[0]
    for s,v in((fa,f),(ins[0],a),(ins[1],b)):
        if isinstance(v,(tuple,list)):s.default_value=(*v,1) if len(v)==3 else v
        elif isinstance(v,(int,float)):s.default_value=v
        else:t.links.new(v,s)
    return [o for o in m.outputs if o.type=='RGBA'][0]
def math_(t,op,a,b=0,c=None):
    m=N(t,'Math',operation=op)
    for i,v in enumerate((a,b)+((c,) if c is not None else ())):
        if isinstance(v,(int,float)):m.inputs[i].default_value=v
        else:t.links.new(v,m.inputs[i])
    return m.outputs[0]
def snowcap(t,base,rough,amt=.5,scale=3,nz=None):  # dust the tops of things with snow
    g=N(t,'NewGeometry');s=N(t,'SeparateXYZ');t.links.new(g.outputs['Normal'],s.inputs[0]);n=noise(t,scale,6);k=math_(t,'ADD',s.outputs[2],math_(t,'MULTIPLY',math_(t,'SUBTRACT',n,.5),1.1));f=ramp(t,k,[(1-amt-.06,(0,0,0)),(1-amt+.06,(1,1,1))]);return mixc(t,f,base,(.80,.86,.93)),f
def materials():
    # snow: soft, with light bleeding through it
    m,t,o=nodes('snow');P=pos(t);p=princ(t,o,Roughness=.62,Specular_IOR_Level=.30,Subsurface_Weight=SSS,Subsurface_Scale=.055)
    p.inputs['Subsurface Radius'].default_value=(.55,.80,1.0);n=noise(t,.35,5,.5,P);t.links.new(ramp(t,n,[(.3,(.80,.855,.93)),(.7,(.87,.905,.955))]),p.inputs['Base Color'])
    h=math_(t,'ADD',math_(t,'MULTIPLY',noise(t,26,6,.62,P),.55),math_(t,'MULTIPLY',noise(t,170,4,.7,P),.45));t.links.new(bump(t,h,.42,.016),p.inputs['Normal'])
    m,t,o=nodes('snowt');p=princ(t,o,Roughness=.65,Specular_IOR_Level=.25,Subsurface_Weight=SSS*.8,Subsurface_Scale=.04);p.inputs['Base Color'].default_value=(.84,.89,.95,1);p.inputs['Subsurface Radius'].default_value=(.55,.8,1.);P=pos(t,True);t.links.new(bump(t,noise(t,60,5,.65,P),.5,.02),p.inputs['Normal'])
    # needles
    m,t,o=nodes('needle');p=princ(t,o,Roughness=.48,Specular_IOR_Level=.4);i=N(t,'ObjectInfo');a=N(t,'Attribute',attribute_name='a');c=ramp(t,i.outputs['Random'],[(0,(.018,.045,.030)),(.5,(.026,.066,.034)),(1,(.040,.074,.030))]);t.links.new(mixc(t,a.outputs['Fac'],c,(.12,.17,.17)),p.inputs['Base Color'])
    # bark
    m,t,o=nodes('bark');P=pos(t,True,(1,1,.16));p=princ(t,o,Roughness=.9,Specular_IOR_Level=.2);n=noise(t,9,8,.68,P,.6);b,f=snowcap(t,ramp(t,n,[(.30,(.022,.015,.011)),(.55,(.085,.058,.041)),(.75,(.17,.125,.095))]),None,.28,5);t.links.new(b,p.inputs['Base Color']);t.links.new(bump(t,n,.9,.06),p.inputs['Normal'])
    # log walls, planks
    for nm,dark,mid,lite,sc in(('log',(.045,.024,.012),(.155,.080,.036),(.30,.17,.085),(1,1,1)),('plank',(.055,.032,.019),(.17,.098,.052),(.31,.20,.115),(1,1,1)),('oldwood',(.05,.042,.036),(.13,.108,.09),(.24,.205,.175),(1,1,1))):
        m,t,o=nodes(nm);a=N(t,'Attribute',attribute_name='grain',attribute_type='GEOMETRY');P0=pos(t,True);p=princ(t,o,Roughness=.72,Specular_IOR_Level=.3);mp=N(t,'Mapping');mp.inputs['Scale'].default_value=(.55,9,9);t.links.new(P0,mp.inputs[0]);i=N(t,'Attribute',attribute_name='a')
        ad=N(t,'VectorMath',operation='ADD');t.links.new(mp.outputs[0],ad.inputs[0]);cb=N(t,'CombineXYZ');t.links.new(math_(t,'MULTIPLY',i.outputs['Fac'],37.),cb.inputs[0]);t.links.new(math_(t,'MULTIPLY',i.outputs['Fac'],91.),cb.inputs[1]);t.links.new(cb.outputs[0],ad.inputs[1])
        n=noise(t,2.4,9,.66,ad.outputs[0],1.4);w=noise(t,.8,3,.5,P0);c=ramp(t,n,[(.28,dark),(.50,mid),(.74,lite)]);c=mixc(t,math_(t,'MULTIPLY',w,.55),c,dark);c=mixc(t,math_(t,'MULTIPLY',i.outputs['Fac'],.35),c,mid);b,f=snowcap(t,c,None,.16,7);t.links.new(b,p.inputs['Base Color']);t.links.new(bump(t,n,.75,.02),p.inputs['Normal'])
    m,t,o=nodes('endgrain');P=pos(t,True);p=princ(t,o,Roughness=.8);n=noise(t,14,6,.6,P);t.links.new(ramp(t,n,[(.3,(.13,.075,.038)),(.7,(.36,.235,.13))]),p.inputs['Base Color']);t.links.new(bump(t,n,.6,.01),p.inputs['Normal'])
    m,t,o=nodes('stone');i=N(t,'ObjectInfo');P=pos(t);p=princ(t,o,Roughness=.83,Specular_IOR_Level=.3);a=N(t,'Attribute',attribute_name='a');n=noise(t,5,9,.65,P);c=ramp(t,n,[(.28,(.045,.046,.052)),(.52,(.135,.135,.142)),(.76,(.26,.255,.25))]);c=mixc(t,math_(t,'MULTIPLY',a.outputs['Fac'],.5),c,(.16,.125,.095));b,f=snowcap(t,c,None,.30,4);t.links.new(b,p.inputs['Base Color']);t.links.new(bump(t,noise(t,22,8,.7,P),.6,.03),p.inputs['Normal'])
    m,t,o=nodes('mortar');p=princ(t,o,Roughness=.95);p.inputs['Base Color'].default_value=(.10,.095,.09,1)
    m,t,o=nodes('iron');p=princ(t,o,Roughness=.42,Metallic=.85);p.inputs['Base Color'].default_value=(.045,.042,.045,1);P=pos(t,True);t.links.new(bump(t,noise(t,60,4,.6,P),.35,.004),p.inputs['Normal'])
    m,t,o=nodes('shingle');i=N(t,'Attribute',attribute_name='a');P=pos(t,True,(14,2.2,2.2));p=princ(t,o,Roughness=.82);n=noise(t,2,8,.65,P);c=ramp(t,n,[(.3,(.035,.027,.024)),(.7,(.15,.11,.085))]);t.links.new(mixc(t,math_(t,'MULTIPLY',i.outputs['Fac'],.6),c,(.055,.046,.045)),p.inputs['Base Color']);t.links.new(bump(t,n,.6,.015),p.inputs['Normal'])
    m,t,o=nodes('ice');p=princ(t,o,Roughness=.09,IOR=1.31,Transmission_Weight=.82);p.inputs['Base Color'].default_value=(.80,.92,.98,1);P=pos(t);t.links.new(bump(t,noise(t,18,3,.5,P),.35,.02),p.inputs['Normal'])
    for nm,c in(('red',(.42,.022,.018)),('cloth',(.55,.43,.27)),('greenleaf',(.03,.095,.035)),('gold',(.65,.40,.10)),('blue',(.05,.10,.20)),('white',(.72,.70,.66)),('straw',(.52,.37,.15)),('door',(.075,.16,.17))):
        m,t,o=nodes(nm);p=princ(t,o,Roughness=.7 if nm!='gold' else .3,Metallic=1. if nm=='gold' else 0.);p.inputs['Base Color'].default_value=(*c,1);P=pos(t,True);t.links.new(bump(t,noise(t,40,5,.6,P),.4,.006),p.inputs['Normal'])
def emit(name,col,st):
    m,t,o=nodes(name);e=N(t,'Emission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=st;t.links.new(e.outputs[0],o.inputs[0]);return m
# ───────── firs ─────────
def needles(P,D,Up,L,Wd,seed):  # thin blades, two triangles each
    r=np.random.default_rng(seed);n=len(P);D=D/np.linalg.norm(D,axis=1)[:,None];S=np.cross(D,r.normal(size=(n,3)));S/=np.linalg.norm(S,axis=1)[:,None]+1e-9
    L=L*(.75+.5*r.random(n))[:,None];a=P-S*Wd*.5;b=P+S*Wd*.5;m1=P+D*L*.55+S*Wd*.42;m2=P+D*L*.55-S*Wd*.42;t=P+D*L
    V=np.stack([a,b,m1,t,m2],1).reshape(-1,3);k=np.arange(n)*5;F=np.concatenate([np.stack([k,k+1,k+2,k+4],-1),np.stack([k+4,k+2,k+3,k+3],-1)])
    A=np.tile([0,0,.0,.35,.0],n);return V,F,A
def frond(name,L,seed,snow=1.,dens=1.):
    r=np.random.default_rng(seed);b=B();droop=.10+.10*r.random();zc=lambda y:-droop*(y/L)**1.7*L+.05*L*np.sin(y/L*2.6)
    ys=np.linspace(0,L,14);wob=r.normal(size=2)*.03;xc=lambda y:L*(wob[0]*np.sin(y/L*4)+wob[1]*np.sin(y/L*9))
    b.add(*tube(np.c_[xc(ys),ys,zc(ys)],np.linspace(.017,.003,14)*L/2+.002,6),0)
    NP=[];ND=[];seg=[];nt=int(19*(L/2)**.6)
    def twig(p0,d,l,lvl):
        k=max(3,int(l/.05));t=np.linspace(0,1,k);dn=np.array([0,0,-1.]);P=p0+np.outer(t*l,d)+np.outer((t**2)*l*(.16+.12*r.random()),dn);b.add(*tube(P,np.linspace(.0045,.0012,k)*(1.3 if lvl==0 else .8),4,False),0);seg.append((P,l))
        m=int(l/.0105*dens);tt=np.sort(r.random(m));q=np.stack([np.interp(tt,t,P[:,i]) for i in range(3)],1);dr=np.gradient(P,axis=0);dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-9;dd=np.stack([np.interp(tt,t,dr[:,i]) for i in range(3)],1)
        a=r.random(m)*TAU;s=np.cross(dd,dn);s/=np.linalg.norm(s,axis=1)[:,None]+1e-9;u=np.cross(s,dd);side=np.cos(a)[:,None]*s*1.2+np.abs(np.sin(a))[:,None]*u*.75;NP.append(q);ND.append(dd*.75+side);return P,d,l
    for i in range(nt):
        u=(i+.6)/nt
        for sd in(-1,1):
            y=L*(.10+.88*u)+r.normal()*.02*L;l=L*(.44*(1-u)**.75*min(1,u*5+.35)+.06)*(.8+.4*r.random());ang=math.radians(48+r.normal()*7);d=np.array([sd*math.sin(ang),math.cos(ang),-.02+r.normal()*.05]);p0=np.array([xc(y),y,zc(y)]);P,d,l=twig(p0,d,l,0)
            for j in range(int(l/.095)):
                v=(j+.7)/max(1,int(l/.095));
                for s2 in(-1,1):
                    q=P[min(len(P)-1,int(v*len(P)))];a2=math.atan2(d[0],d[1])+s2*math.radians(44+r.normal()*8);ll=l*(.40*(1-v)+.07)*(.8+.4*r.random())
                    if ll>.035:twig(q,np.array([math.sin(a2),math.cos(a2),d[2]-.05]),ll,1)
    P=np.concatenate(NP);D=np.concatenate(ND);V,F,A=needles(P,D,None,.036,.0024,seed);b.add(V,F,1,A);
    # a second layer of needles hanging under the twigs
    k=r.random(len(P))<.55;V,F,A=needles(P[k]+np.array([0,0,-.004]),D[k]*.6+np.array([0,0,-.75]),None,.040,.0022,seed+5);b.add(V,F,1,A*0);o=b.obj(name,[MAT['bark'],MAT['needle']],False,False)
    # snow lying on it: raster the twigs, blur, and let it pile
    res=.013 if L>1.5 else .010;W=.62*L;nx=int(2*W/res);ny=int(1.08*L/res);R=np.zeros((ny,nx),np.float32);Z=np.zeros((ny,nx),np.float32);Zw=np.zeros((ny,nx),np.float32)
    import cv2
    for S,l in seg:
        ix=(S[:,0]+W)/res;iy=S[:,1]/res+2
        for k in range(len(S)-1):cv2.line(R,(int(ix[k]),int(iy[k])),(int(ix[k+1]),int(iy[k+1])),1.,3);cv2.line(Z,(int(ix[k]),int(iy[k])),(int(ix[k+1]),int(iy[k+1])),float(S[k,2])+10,3)
    M=(Z>0).astype(np.float32);k=max(3,int(.12/res)|1);Mb=cv2.GaussianBlur(M,(k,k),0);Zb=cv2.GaussianBlur(Z,(k,k),0)/np.maximum(Mb,1e-6)-10;Zb[Mb<.03]=0;k=int(.06/res)|1;De=cv2.GaussianBlur(R,(k,k),0);yy,xx=np.mgrid[0:ny,0:nx];X=xx*res-W;Y=(yy-2)*res
    cl=fbm2(X/.13+seed,Y/.13,3,seed);br=fbm2(X/.36+seed*2,Y/.36,2,seed+3);f=De+(cl-.5)*1.1+(br-.5)*1.5-.25*np.abs(X)/L;f[Mb<.10]=-9;th=np.quantile(f[De>.15],1-COVER*snow);H=np.clip((f-th)/.42,0,1)**.55*(.022+.085*snow*np.clip(cl*1.9-.45,0,1.2))*(.7+.3*min(1.5,L));H=cv2.GaussianBlur(H.astype(np.float32),(5,5),0);on=H>.0045
    top=np.stack([X,Y,Zb+H+.004],-1);bot=np.stack([X,Y,Zb-.004-.25*H],-1);idx=-np.ones(on.shape,int);idx[on]=np.arange(on.sum());q=on[:-1,:-1]&on[1:,:-1]&on[1:,1:]&on[:-1,1:]
    ft=np.stack([idx[:-1,:-1][q],idx[:-1,1:][q],idx[1:,1:][q],idx[1:,:-1][q]],-1);n0=on.sum()
    if len(ft)>10:
        VV=np.r_[top[on],bot[on]];FF=np.r_[ft,ft[:,::-1]+n0];sn=mesh(name+'_s',VV,FF,MAT['snowt'],True,link=False)
    else:sn=None
    return o,sn
def firs():
    G={};t=time.time()
    for i in range(4):G['L%d'%i]=frond('fL%d'%i,2.7,10+i,1.15)
    for i in range(3):G['S%d'%i]=frond('fS%d'%i,1.25,30+i,1.0,1.15)
    for i in range(2):G['T%d'%i]=frond('fT%d'%i,.62,50+i,.8,1.3)
    print('fronds',round(time.time()-t,1),'s',sum(len(a.data.polygons)+(len(b.data.polygons) if b else 0) for a,b in G.values()),'faces');return G
def fir(G,name,H,seed,wide=1.,bare=.10,snowy=1.):
    """one tree as a collection of placed branches"""
    r=np.random.default_rng(seed);c=bpy.data.collections.new(name);tz=np.linspace(-.5,H,26);b=B();ph=r.random()*9;P=np.c_[.05*np.sin(tz*.5+ph)*tz/H,.05*np.cos(tz*.43+ph)*tz/H,tz];Rr=H*.0165*(1-np.clip(tz,0,H)/H)**.8+.012;Rr[:3]*=np.array([1.6,1.35,1.12]);V,F=tube(P,Rr,18);V[:,:2]+=(fbm3(V*np.array([5,5,1.1])+seed,4,seed)-.5)[:,None]*.05*np.sign(V[:,:2]);b.add(V,F,0);tr=b.obj(name+'_t',[MAT['bark']],True,False);c.objects.link(tr)
    z=H*bare;k=0
    while z<H*.985:
        u=(z-H*bare)/(H*(1-bare));l=H*.235*wide*((1-u)**.82)*(.55+.45*min(1,u*7+.25))+.16;n=int(5+r.random()*2.5) if u<.9 else 4;a0=r.random()*TAU
        for i in range(n):
            a=a0+i/n*TAU+r.normal()*.16;ll=l*(.72+.5*r.random());kind='L' if ll>1.75 else 'S' if ll>.75 else 'T';key=kind+str(r.integers({'L':4,'S':3,'T':2}[kind]));base={'L':2.7,'S':1.25,'T':.62}[kind];s=ll/base;pitch=math.radians(-13+44*u**1.6+r.normal()*5-6*(1-u));zz=z+r.normal()*.10
            M=Matrix.Translation((0,0,zz))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(r.normal()*.12,4,'Y')@Matrix.Diagonal((s*(1 if r.random()<.5 else -1)*(1.12-.1*u),s,s*(1.0+.15*r.random()),1))
            for q in G[key]:
                if q is None or (q.name.endswith('_s') and r.random()>snowy):continue
                o=bpy.data.objects.new(q.name,q.data);o.matrix_world=M;c.objects.link(o)
        z+=(.23+.30*(1-u))*(H/14)**.35*(.8+.4*r.random());k+=1
    # the tip
    for i in range(3):
        o=bpy.data.objects.new('tip',G['T0'][0].data);o.matrix_world=Matrix.Translation((0,0,H*.965))@Matrix.Rotation(i*2.1,4,'Z')@Matrix.Rotation(math.radians(72),4,'X')@Matrix.Diagonal((.7,.9,.8,1));c.objects.link(o)
    return c
def place(c,x,y,z=0,rot=0,s=1.,coll=None):
    o=bpy.data.objects.new(c.name+'_i',None);o.instance_type='COLLECTION';o.instance_collection=c;o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4);(coll or bpy.context.scene.collection).objects.link(o);return o
# ───────── light and camera ─────────
def light(kind,p,col,W,size=.05,group='',rot=None,sx=None,sy=None):
    d=bpy.data.lights.new('l',kind);d.energy=W;d.color=col;o=bpy.data.objects.new('l_'+group,d);o.location=p
    if kind=='AREA':d.shape='RECTANGLE';d.size=sx;d.size_y=sy
    elif kind in('POINT','SPOT'):d.shadow_soft_size=size
    elif kind=='SUN':d.angle=size
    if rot is not None:o.rotation_euler=rot
    o.lightgroup=group;bpy.context.scene.collection.objects.link(o);return o
def group(n):
    vl=bpy.context.view_layer
    if n not in [g.name for g in vl.lightgroups]:g=vl.lightgroups.add();g.name=n
def camera(p,target,fov,W,H):
    s=bpy.context.scene;c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=p;d=Vector(target)-Vector(p);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.angle_y=math.radians(fov);c.clip_end=9000;c.clip_start=.05;s.camera=o;s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;return o
