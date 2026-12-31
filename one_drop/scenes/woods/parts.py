"""the box of parts for the woods: every leaf, flower, fern, mushroom and stone once → data/woods/parts.blend"""
import bpy,sys,os,numpy as np,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grow import *
bpy.ops.wm.read_factory_settings(use_empty=True);R=np.random.default_rng;C={}
def coll(n):C[n]=col('P_'+n);return C[n]
def bring(folder,names,mats,link,scale=1.,limit=None,keepz=True):
    """scans: objects by name, their skins swapped for mine. mats: one material, or a dict by a word in the old name"""
    out=[]
    with bpy.data.libraries.load(SC+f'{folder}/{folder}.blend') as(a,b):b.objects=[n for n in names if n in a.objects]
    for i,o in enumerate(b.objects):
        for m in list(o.modifiers):o.modifiers.remove(m)
        o.parent=None;o.location=(0,0,0);o.rotation_euler=(0,0,0);o.scale=(1,1,1)
        if scale!=1:o.data.transform(__import__('mathutils').Matrix.Scale(scale,4))
        for k,m in enumerate(o.data.materials):o.data.materials[k]=mats if not isinstance(mats,dict) else next((v for q,v in mats.items() if q in m.name),list(mats.values())[0])
        o.hide_render=False;o.hide_viewport=False;o.hide_set if 0 else None;o.name=f'{link.name}_{len(link.objects):03d}';link.objects.link(o);out.append(o)
        if limit and len(o.data.polygons)>limit:m=o.modifiers.new('d','DECIMATE');m.ratio=limit/len(o.data.polygons)
    return out
# ------------------------------------------------------------------ skins
M={}
M['fern']=scanleaf('fern','fern_02',base=(.485,1.3,.85),trans=.55,wet=.35)
M['fir']=scanleaf('fir','fir_sapling_medium',key='twigs',base=(.50,.95,.55),trans=.35,wet=.4,warm=(1.2,1.1,.5))
M['rhodo']=scanleaf('rhodo','pachira_aquatica_01',key='leaves',base=(.49,1.05,.80),trans=.30,wet=.42,rough=.36)
for k,f in dict(shrub1='shrub_01',nettle='nettle_plant',celandine='celandine_01',weed='weed_plant_02',sorrel='shrub_sorrel_01',grass='grass_medium_02',shrub4='shrub_04').items():M[k]=scanleaf(k,f,base=(.492,1.15,.80),trans=.5,wet=.4)
M['moss']=scanleaf('moss','moss_01',base=(.535,.95,.62),trans=.45,wet=.2,rough=.55)
def solid(n,folder,key='',tint=(1,1,1),rough=1.,moss=0.,wet=False,nscale=1.):
    """scanned stone or wood; moss grows where it faces up; dark and shiny near the water (z below .1)"""
    m,t,N,L=_nt2(n);u=N('Attribute',attribute_name='UVMap')
    def tx(k,d):
        p=find(folder,key,k)
        if not p:return None
        i=N('TexImage');i.image=img(p,d);L(u.outputs[1],i.inputs[0]);return i.outputs[0]
    c=tx('diff',False);q=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(c,q.inputs[6]);q.inputs[7].default_value=(*tint,1);c=q.outputs[2];nm=N('NormalMap',i_0=nscale);L(tx('nor_gl',True),nm.inputs[1]);P=N('BsdfPrincipled');rg=N('Math',operation='MULTIPLY',i_1=rough);L(tx('rough',True),rg.inputs[0]);r=rg.outputs[0]
    if moss:
        g=N('NewGeometry');z=N('SeparateXYZ');L(g.outputs['Normal'],z.inputs[0]);ns=N('TexNoise',i_Scale=3.1,i_Detail=10.,i_Roughness=.74);tc=N('NewGeometry');L(tc.outputs['Position'],ns.inputs['Vector']);a=N('Math',operation='MULTIPLY_ADD',i_1=.70,i_2=moss-1.0);L(z.outputs[2],a.inputs[0]);b=N('Math',operation='ADD');L(a.outputs[0],b.inputs[0]);L(ns.outputs[0],b.inputs[1]);mr=N('MapRange',i_1=.33,i_2=.52);L(b.outputs[0],mr.inputs[0]);n2=N('TexNoise',i_Scale=60.,i_Detail=6.);L(tc.outputs['Position'],n2.inputs['Vector']);cr=N('Mix',data_type='RGBA');L(n2.outputs[0],cr.inputs[0]);cr.inputs[6].default_value=(.003,.007,.0012,1);cr.inputs[7].default_value=(.085,.098,.015,1);mx=N('Mix',data_type='RGBA');L(mr.outputs[0],mx.inputs[0]);L(c,mx.inputs[6]);L(cr.outputs[2],mx.inputs[7]);c=mx.outputs[2];rm=N('Mix',data_type='FLOAT',i_3=.85);L(mr.outputs[0],rm.inputs[0]);L(r,rm.inputs[2]);r=rm.outputs[0];bp=N('Bump',i_0=.9,i_1=.02);h=N('Math',operation='MULTIPLY');L(mr.outputs[0],h.inputs[0]);ha=N('Math',operation='ADD',i_1=.6);L(n2.outputs[0],ha.inputs[0]);L(ha.outputs[0],h.inputs[1]);L(h.outputs[0],bp.inputs['Height']);L(nm.outputs[0],bp.inputs['Normal']);nn=bp.outputs[0]
    else:nn=nm.outputs[0]
    if wet:
        g=N('NewGeometry');z=N('SeparateXYZ');L(g.outputs['Position'],z.inputs[0]);w=N('MapRange',i_1=-.30,i_2=-.16,i_3=1.,i_4=0.);L(z.outputs[2],w.inputs[0]);k=N('Mix',data_type='RGBA',blend_type='MULTIPLY');L(w.outputs[0],k.inputs[0]);L(c,k.inputs[6]);k.inputs[7].default_value=(.35,.35,.38,1);c=k.outputs[2];rm=N('Mix',data_type='FLOAT',i_3=.12);L(w.outputs[0],rm.inputs[0]);L(r,rm.inputs[2]);r=rm.outputs[0]
    L(c,P.inputs['Base Color']);L(r,P.inputs['Roughness']);L(nn,P.inputs['Normal']);finish(t,L,P.outputs[0]);return m
from grow import _nt as _nt2
M['stone1']=solid('stone1','rock_moss_set_01',tint=(.42,.47,.55),rough=.75,moss=.42,wet=True);M['stone2']=solid('stone2','rock_moss_set_02',tint=(.60,.60,.62),rough=.75,moss=.40,wet=True)
M['log']=solid('log','dead_tree_trunk_02',tint=(.36,.33,.32),rough=.9,moss=.55);M['stump']=solid('stump','tree_stump_01',tint=(.55,.55,.5),rough=.8,moss=.50);M['twig']=solid('twig','dry_branches_medium_01',tint=(.40,.36,.33),rough=.8,moss=.12);M['debris']=solid('debris','bark_debris_01',tint=(.42,.38,.36),rough=.8,moss=.10)
# ------------------------------------------------------------------ scans
bring('fern_02',['fern_02_a','fern_02_b','fern_02_c','fern_02_d'],M['fern'],coll('fern'))
bring('fir_sapling_medium',[f'fir_sapling_medium_{k}_LOD0' for k in'abc'],dict(twigs=M['fir'],branches=plain('firwood',.7,.2) if 0 else M['twig']),coll('fir'))
bring('fir_sapling_medium',['fir_sapling_medium_twigs_a_LOD0','fir_sapling_medium_twigs_b_LOD0','fir_sapling_medium_twigs_c_LOD0','fir_sapling_medium_twigs_tips_d_LOD0'],M['fir'],coll('firtwig'))
bring('pachira_aquatica_01',[f'pachira_aquatica_01_leaves_{k}' for k in'abcd'],M['rhodo'],coll('rhodo'))
h=coll('herb');bring('shrub_01',[f'shrub_01_{k}_LOD0' for k in'abcde'],M['shrub1'],h);bring('nettle_plant',['nettle_plant_tall_a_LOD0','nettle_plant_medium_a_LOD0','nettle_plant_small_a_LOD0'],M['nettle'],h);bring('celandine_01',['celandine_01_a_LOD0','celandine_01_b_LOD0'],M['celandine'],h);bring('weed_plant_02',['weed_plant_02_a_LOD0','weed_plant_02_b_LOD0'],M['weed'],h);bring('shrub_04',['shrub_04_a_LOD0','shrub_04_d_LOD0'],M['shrub4'],h)
bring('shrub_sorrel_01',[f'shrub_sorrel_01_{k}' for k in'cdeghijk'],M['sorrel'],coll('sorrel'));bring('grass_medium_02',[f'grass_medium_02_{k}' for k in'cde'],M['grass'],coll('grass'))
s=coll('stone');bring('rock_moss_set_01',[f'rock_moss_set_01_rock0{k}' for k in(1,2,3,4,5,6)],M['stone1'],s);bring('rock_moss_set_02',['rock_moss_set_02_rock07','rock_moss_set_02_rock08','rock_moss_set_02_rock09','rock_moss_set_02_rock10','rock_moss_set_02_rock11','rock_moss_set_02_rock12','rock_moss_set_02_rock13'],M['stone2'],s)
for o in s.objects:                                                                # every stone one metre long, standing on its middle
    me=o.data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);a=v.min(0);b=v.max(0);v=(v-[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]])/max(b[0]-a[0],b[1]-a[1]);me.vertices.foreach_set('co',v.ravel());me.update()
l=coll('log');bring('dead_tree_trunk_02',['dead_tree_trunk_02_LOD1'],M['log'],l);bring('tree_stump_01',['tree_stump_01'],M['stump'],coll('stump'))
bring('dry_branches_medium_01',[f'dry_branches_medium_01_{k}' for k in'abc'],M['twig'],coll('twig'));bring('bark_debris_01',[f'bark_debris_01_{k}_LOD3' for k in'abcd'],M['debris'],coll('debris'))
# ------------------------------------------------------------------ moss cushions: the scanned strands, a hundred and more to a patch
with bpy.data.libraries.load(SC+'moss_01/moss_01.blend') as(a,b):b.objects=[f'moss_01_{k}_LOD0' for k in'abcdefghij']+['moss_01_tall_a_LOD0','moss_01_tall_b_LOD0']
def raw(o):
    me=o.data;me.calc_loop_triangles();v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);t=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);lt=np.zeros(len(t),np.int32);me.loop_triangles.foreach_get('loops',lt);u=np.zeros(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);return v.reshape(-1,3)[t],np.arange(len(t)).reshape(-1,3),u.reshape(-1,2)[lt]
S=[raw(o) for o in b.objects];r=R(5);c=coll('moss')
for k in range(6):
    B=Bag();n=170;p=r.normal(0,.042,(n,2)) if k<4 else r.uniform(-.09,.09,(n,2))*[1,.7]
    for q in p:v,f,u=S[r.integers(len(S)) if r.random()<.6 else r.integers(3)];d=np.linalg.norm(q)/.09;a=turn([0,0,1],r.uniform(0,6.28))@np.eye(3);tilt=turn([-q[1],q[0]+1e-6,0],d*.7);w=v@(tilt@a).T*r.uniform(.8,1.5);B.add(w+[q[0],q[1],.012*max(0,1-d*d)],f,u)
    B.out(f'P_moss_{k:03d}',M['moss'],c)
# ------------------------------------------------------------------ dead leaves, petals
m,t,N,L=_nt2('litter');o=N('ObjectInfo');cr=N('ValToRGB');e=cr.color_ramp;pal=[(0,(.020,.011,.007)),(.22,(.045,.022,.012)),(.45,(.085,.042,.020)),(.62,(.125,.070,.035)),(.78,(.075,.050,.034)),(.9,(.16,.085,.025)),(1,(.055,.028,.016))]
while len(e.elements)<len(pal):e.elements.new(.5)
for q,(x,c3) in zip(e.elements,pal):q.position=x;q.color=(*c3,1)
L(o.outputs['Random'],cr.inputs[0]);u=N('UVMap',uv_map='UVMap');ns=N('TexNoise',i_Scale=7.,i_Detail=6.);ad=N('VectorMath',operation='ADD');L(u.outputs[0],ad.inputs[0]);L(o.outputs['Random'],ad.inputs[1]);L(ad.outputs[0],ns.inputs['Vector']);mr=N('MapRange',i_1=.3,i_2=.7,i_3=.45,i_4=1.5);L(ns.outputs[0],mr.inputs[0]);mu=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(cr.outputs[0],mu.inputs[6]);L(mr.outputs[0],mu.inputs[7]);x=N('SeparateXYZ');L(u.outputs[0],x.inputs[0]);d=N('Math',operation='SUBTRACT',i_1=.5);L(x.outputs[0],d.inputs[0]);ab=N('Math',operation='ABSOLUTE');L(d.outputs[0],ab.inputs[0]);k=N('Math',operation='MULTIPLY_ADD',i_1=-.55);L(ab.outputs[0],k.inputs[0]);L(x.outputs[1],k.inputs[2]);w=N('TexWave',i_Scale=2.6) if 0 else N('Math',operation='MULTIPLY',i_1=50.);L(k.outputs[0],w.inputs[0]);si=N('Math',operation='SINE');L(w.outputs[0],si.inputs[0]);po=N('MapRange',i_1=.7,i_2=1.,i_3=0.,i_4=1.);L(si.outputs[0],po.inputs[0]);bp=N('Bump',i_0=.25,i_1=.0006);L(po.outputs[0],bp.inputs['Height']);leafy('litter',mu.outputs[2],t,L,N,.18,.42,.55,bp.outputs[0],(1.2,.9,.6));M['litter']=m
r=R(11);c=coll('litter');k=0
for kind,n,(a,b) in(('tulip',5,(.09,.14)),('oak',4,(.10,.15)),('beech',4,(.06,.10)),('maple',4,(.08,.12)),('beech',2,(.04,.06))):
    for _ in range(n):v,f,u=leaf(kind,r.uniform(a,b),r,21,9,curl=r.uniform(-1.1,1.7),bend=r.uniform(-1.1,1.3),crumple=r.uniform(.02,.05));v[:,1]-=v[:,1].mean();v[:,2]-=np.percentile(v[:,2],25);B=Bag();B.add(v,f,u);P=np.array([[0,v[:,1].min(),0],[r.uniform(-.01,.01),v[:,1].min()-.03,.004]]);q=tube(curve(P,4),.0008,4);B.add(*q);B.out(f'P_litter_{k:03d}',M['litter'],c);k+=1
M['petal']=colleaf('petal',trans=.45,rough=.5,wet=.35,warm=(1.1,1.,1.),v=.35,h=.02);r=R(12);c=coll('petal')
for k in range(8):
    vio=k<5;v,f,u=leaf('round',r.uniform(.013,.019) if vio else r.uniform(.012,.016),r,6,5,curl=r.uniform(.5,2),bend=r.uniform(-.6,.9),crumple=.05);w=u[:,1:2];cc=(np.array([.40,.24,.62])*(1-w)+np.array([.62,.48,.80])*w) if vio else (np.array([.80,.42,.05])*(1-w)+np.array([.85,.60,.12])*w);mesh(f'P_petal_{k:03d}',v,f,u,cc,M['petal'],link=c)
# ------------------------------------------------------------------ the yellow honeysuckle, Lonicera flava
M['honey']=colleaf('honey',trans=.55,rough=.32,wet=.5,warm=(1.12,1.0,.7),v=.12,h=.008);M['hleaf']=colleaf('hleaf',trans=.45,rough=.42,wet=.32,warm=(1.45,1.25,.4),v=.25,h=.012,veins=.35);M['stem']=plain('stem',.6,.25,.2)
def trumpet(r,L=.024,op=1.):
    """one flower: a slim tube along +z, four upper lobes curled back, one lower lobe, five stamens and the style"""
    B=Bag();P=curve([[0,0,0],[0,.0008,L*.5],[0,.0030,L]],9);g=np.linspace(0,1,9);v,f,u=tube(P,.0011+.0013*g**1.6,8);tc=np.array([.90,.50,.035]);lc=np.array([.97,.70,.07]);B.add(v,f,u,tc*(1-u[:,1:2]/L*.5)+lc*(u[:,1:2]/L*.5));E=P[-1]
    if op<.3:                                                                                           # still a bud
        v,f,u=tube(curve([E,E+[0,.001,.004],E+[0,.0025,.009]],7),np.array([.0024,.0031,.0034,.0033,.0028,.0018,.0003]),8);B.add(v,f,u,[.86,.36,.035]);return B
    def lobe(az,w,l,back):
        q,f,u=leaf('long',1.,r,8,5);x=q[:,0]*w/.15*.5;s=q[:,1];a=.35+back*s*op;y=np.cumsum(np.r_[0,np.full(7,l/7)]*0+0);y=np.sin(np.minimum(a,2.6))*0;ss=np.linspace(0,1,8);an=.25+back*ss*op;py=np.r_[0,np.cumsum(np.sin((an[1:]+an[:-1])/2)*l/7)];pz=np.r_[0,np.cumsum(np.cos((an[1:]+an[:-1])/2)*l/7)];Y=np.repeat(py,5)+.0022;Z=np.repeat(pz,5);X=x;c,d=math.cos(az),math.sin(az);V=np.stack([X*c-Y*d,X*d+Y*c,Z-.4*x*x/.004],1)+E-[0,0,.001];B.add(V,f,u,lc*(.8+.35*u[:,1:2]))
    for a in(-.62,-.21,.21,.62):lobe(a,.0052,.0105,1.7)
    lobe(pi,.0050,.0130,2.3)
    for i in range(6):
        a=-.7+i*.28;l=.013+.004*(i==3)+r.normal(0,.0012);q=curve([E-[0,0,.003],E+[math.sin(a)*.003,-.001,l*.45],E+[math.sin(a)*.0065,-.0045+r.normal(0,.001),l]],8);v,f,u=tube(q,.00030,4);B.add(v,f,u,[.85,.62,.10]);v,f,u=tube(q[-1]+np.outer(np.linspace(-1,1,5),[.0014,.0004,.0002]),np.array([.0002,.0006,.0007,.0006,.0002]),5);B.add(v,f,u,[.80,.47,.05])
    return B
def head(r,n=14,op=1.):
    """a head of flowers sitting in its round leaf. up = +z"""
    B=Bag();G=Bag();a0=r.uniform(0,6)
    for i in range(n):
        up=i>=n*.6;az=a0+i*2.4;po=(r.uniform(.25,.6) if up else r.uniform(.85,1.35));o=op if r.random()<.75 else .1;F=trumpet(r,r.uniform(.021,.027),o);D=np.array([math.sin(po)*math.cos(az),math.sin(po)*math.sin(az),math.cos(po)]);u=np.array([0,0,1.]);y=u-D*(D@u);y/=np.linalg.norm(y);T=np.stack([np.cross(y,D),y,D],1);s=r.uniform(.9,1.1)
        for v,f,uv,c in zip(F.V,F.F,F.U,F.C):pass
        V=np.concatenate(F.V)*s;B.add(V@T.T+D*.003+[0,0,.004+.004*up],np.concatenate([q if q.shape[1]==4 else q for q in F.F]),np.concatenate(F.U),np.concatenate(F.C))
    q=np.linspace(0,1,9);th=np.linspace(0,2*pi,28,endpoint=False);rr=(.031+.005*np.cos(2*th)+r.normal(0,.0006,28));X=q[:,None]*rr*np.cos(th);Y=q[:,None]*rr*np.sin(th)*.92;Z=.010*q[:,None]**2*(1+.35*np.cos(2*th+.5))-.001;uv=np.stack([.5+.5*q[:,None]*np.sin(th),np.abs(q[:,None]*np.cos(th))],-1).reshape(-1,2);G.add(np.stack([X,Y,Z],-1).reshape(-1,3),grid(9,28,True),uv,np.array([.075,.125,.045])*(1+.1*r.normal(0,1,(252,1))));return B,G
def pair(r,L,G,at,T):
    """two leaves across from each other"""
    for s in(1,-1):
        v,f,u=leaf('round',L*r.uniform(.85,1.1),r,11,7,curl=r.uniform(.2,.7),bend=r.uniform(-.9,.15),crumple=.012,stalk=.003);G.add((v@(turn([0,0,1],pi/2*s)@turn([1,0,0],r.uniform(.1,.6))).T if 0 else v@(turn([0,0,1],(0 if s>0 else pi)+r.normal(0,.15))@turn([1,0,0],r.uniform(.0,.45))).T)@T.T+at,f,u,np.array([.060,.115,.038])*r.uniform(.8,1.25))
def shoot(name,P,r,hd=1,Lf=.05,gap=.055,link=None,rad=.0019,n=14,start=.06,op=1.,big=1.):
    """a young shoot along P with pairs of leaves and a head of flowers at its end"""
    P=curve(P,max(12,int(len(P)*12)));B=Bag();G=Bag();S=Bag();s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];S.add(*tube(P,np.linspace(rad*1.35,rad*.8,len(P)),7),[.13,.085,.045]);T,_,_=frames(P);q=start;k=0
    while q<s[-1]-.02:
        i=int(np.searchsorted(s,q));D=T[min(i,len(T)-1)];a=k*pi/2+r.normal(0,.3);y=np.array([math.cos(a),math.sin(a),.0]);y=y-D*(y@D);y/=np.linalg.norm(y);pair(r,Lf*(1-.35*q/s[-1])*r.uniform(.65,1.2),G,P[i],np.stack([np.cross(y,D),y,D],1));q+=gap*r.uniform(.7,1.5);k+=1
    if hd:H,G2=head(r,n,op);H.V=[v*big for v in H.V];G2.V=[v*big for v in G2.V];D=T[-1];y=np.array([1.,0,0]);y=y-D*(y@D);y/=np.linalg.norm(y);K=np.stack([np.cross(y,D),y,D],1);[X.add(np.concatenate(Y.V)@K.T+P[-1],np.concatenate(Y.F),np.concatenate(Y.U),np.concatenate(Y.C)) for X,Y in((B,H),(G,G2))]
    out=[]
    for X,k,m in((B,'f','honey'),(G,'l','hleaf'),(S,'s','stem')):
        if X.V:out.append((np.concatenate(X.V),np.concatenate(X.F),np.concatenate(X.U),np.concatenate(X.C),m))
    V=np.concatenate([o[0] for o in out]);F=[];b=0;mi=[]
    for i,o in enumerate(out):F.append(o[1]+b);b+=len(o[0]);mi+=[i]*len(o[1])
    ob=mesh(name,V,np.concatenate(F),np.concatenate([o[2] for o in out]),np.concatenate([o[3] for o in out]),link=link);[ob.data.materials.append(M[o[4]]) for o in out];ob.data.polygons.foreach_set('material_index',np.array(mi,np.int32));return ob
if __name__=='__main__':
    r=R(3);c=coll('honey')                                                                                # short shoots for all over the vine: 0-3 in flower, 4-7 only leaves
    for k in range(9):
        l=r.uniform(.16,.34);p=[[0,0,0],[l*.45,r.normal(0,.02),l*.18],[l*.85,r.normal(0,.04),l*(.25 if k<5 else -.05)+r.normal(0,.03)]];p=p if k>4 else p+[[l*.98,p[-1][1],p[-1][2]+.045]];shoot(f'P_honey_{k:03d}',p,r,hd=k<5,link=c,op=1. if k<4 else .1,n=r.integers(11,16),Lf=r.uniform(.045,.06))
    # ------------------------------------------------------------------ American wisteria
    M['wist']=colleaf('wist',trans=.55,rough=.5,wet=.25,warm=(1.12,.95,1.1),v=.16,h=.012);M['wleaf']=colleaf('wleaf',trans=.55,rough=.42,wet=.4,warm=(1.5,1.25,.35),v=.25,h=.012);r=R(21);c=coll('wist')
    def raceme(r,L,n):
        """a hanging bunch of pea flowers, from z=0 down"""
        B=Bag();ax=curve([[0,0,0],[r.normal(0,.012),r.normal(0,.012),-L*.5],[r.normal(0,.018),r.normal(0,.018),-L]],24);B.add(*tube(ax,np.linspace(.0014,.0005,24),5),[.12,.10,.05])
        for i in range(n):
            t=((i+r.random())/n)**.9;A=ax[int(t*23)];az=i*2.4+r.normal(0,.3);open_=np.clip((1.02-t)*3.2,.18,1);s=(.0105+.0055*open_)*r.uniform(.88,1.12)*(1-.30*t);el=r.uniform(-.55,.15)-.25*t;D=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]);pd=(.018*(1-.72*t)+.002)*r.uniform(.8,1.15);p=A+D*pd;B.add(*tube(np.stack([A,A+D*pd*.6+[0,0,.001],p]),.00045,3),[.22,.14,.22]);u=np.array([0,0,1.])+r.normal(0,.12,3);y=u-D*(D@u);y/=np.linalg.norm(y);x=np.cross(y,D);T=np.stack([x,y,D],1);age=1-t;cb=np.array([.60,.50,.78])*(.8+.35*age)+np.array([.10,.09,.05])*age;ck=np.array([.36,.23,.58])*(.85+.3*age)
            g=np.linspace(-1,1,5);h=np.linspace(0,1,5);X,Y=np.meshgrid(g,h);w=np.sqrt(np.clip(1-(1.7*Y-.8)**2*.95,0,1));bx=X*w*s*.62*open_+X*w*s*.25*(1-open_);by=Y*s*1.25-.1*s;bz=.25*s+(1-open_)*.5*s-open_*.55*s*Y**1.6-.30*s*(X*w)**2;V=np.stack([bx,by,bz],-1).reshape(-1,3);cc=np.repeat((cb*r.uniform(.82,1.15))[None],25,0);f0=(np.exp(-((Y-.18)/.13)**2-(X/.45)**2)).reshape(-1,1);cc=cc*(1-f0*.8)+np.array([.62,.60,.26])*f0*.8;B.add(V@T.T+p,grid(5,5),None,cc)
            for sg in(-1,1):X2,Y2=np.meshgrid(np.linspace(0,1,3),np.linspace(0,1,4));V=np.stack([sg*s*(.10+.16*np.sin(pi*Y2))*(.4+X2),-s*(.05+.55*X2*np.sin(pi*np.clip(Y2,.05,1))**.6)+.08*s,s*(.15+.85*Y2)],-1).reshape(-1,3);B.add(V@T.T+p,grid(4,3),None,ck)
        return B
    for k in range(6):raceme(r,r.uniform(.12,.21),int(r.uniform(46,64))).out(f'P_wist_{k:03d}',M['wist'],c)
    c=coll('wistleaf')
    for k in range(4):
        B=Bag();l=r.uniform(.16,.26);ax=curve([[0,0,0],[l*.5,r.normal(0,.01),.015],[l,r.normal(0,.03),-.05]],16);B.add(*tube(ax,.0009,4),[.07,.09,.03]);T,_,_=frames(ax)
        for i in range(2,15,3):
            for s in(1,-1):v,f,u=leaf('beech',r.uniform(.045,.065),r,8,5,curl=.4,bend=r.uniform(-.7,-.1),crumple=.01);B.add(v@(turn([0,0,1],-pi/2+s*r.uniform(.95,1.25))@turn([1,0,0],r.uniform(-.35,.1))).T+ax[i],f,u,np.array([.070,.125,.030])*r.uniform(.8,1.25))
        v,f,u=leaf('beech',.062,r,8,5,curl=.4,bend=-.4);B.add(v@turn([0,0,1],-pi/2).T+ax[-1],f,u,[.075,.13,.03]);B.out(f'P_wistleaf_{k:03d}',M['wleaf'],c)
    # ------------------------------------------------------------------ fly agarics
    M['cap']=colleaf('cap',trans=.12,rough=.42,wet=.30,v=.10,h=.006);M['gill']=colleaf('gill',trans=.30,rough=.6,wet=.10,warm=(1.1,1.,.85),v=.06,h=.0);r=R(8);c=coll('agaric')
    def agaric(r,rad,H,fl):
        """rad radius of the cap, H height, fl: 0 still a ball … 1 flat"""
        A=Bag();G=Bag();na=72;th=np.linspace(0,2*pi,na,endpoint=False);w=1+.035*np.cos(2*th+r.uniform(0,6))+.02*np.cos(3*th+r.uniform(0,6))+.008*np.cos(7*th+r.uniform(0,6));q=np.linspace(0,1,20);h=rad*(1.05-.72*fl);prof=lambda s:(np.sin(s*pi/2)**(.95),np.cos(s*pi/2)**(1.25-.35*fl));R0,Z0=prof(q);X=R0[:,None]*rad*w*np.cos(th);Y=R0[:,None]*rad*w*np.sin(th);Z=Z0[:,None]*h*(1+.0*th)+.01*rad*np.cos(2*th+1)*R0[:,None];V=np.stack([X,Y,Z],-1).reshape(-1,3);e=np.repeat(R0[:,None],na,1).reshape(-1,1);cc=np.array([.235,.024,.009])*(1-e**5)+np.array([.36,.105,.020])*e**5;cc=cc*(1+.12*np.sin(5*V[:,:1]/rad+1)*np.cos(6*V[:,1:2]/rad));A.add(V,grid(20,na,True),None,cc)
        n=int(70+60*fl);k=np.arange(n)+.5;s=np.sqrt(k/n)*.97;a=k*2.399+r.normal(0,.25,n)
        for i in range(n):                                                                                 # the white specks: torn bits of veil
            if r.random()<.55:continue
            u=np.arcsin(min(s[i],1))/(pi/2);rr,zz=prof(np.array([u]));p=np.array([rr[0]*rad*math.cos(a[i]),rr[0]*rad*math.sin(a[i]),zz[0]*h]);nr=np.array([p[0]/rad**2,p[1]/rad**2,p[2]/h**2+1e-6]);nr/=np.linalg.norm(nr);x=np.cross(nr,[0,1,.1]);x/=np.linalg.norm(x);T=np.stack([x,np.cross(nr,x),nr],1);sz=rad*r.uniform(.028,.075)*(1-.45*s[i]);g=np.linspace(0,2*pi,7,endpoint=False);o=r.uniform(.6,1.3,7);v=np.concatenate([np.stack([np.cos(g)*o*sz,np.sin(g)*o*sz,-.15*sz+0*g],1),np.stack([np.cos(g)*o*sz*.75,np.sin(g)*o*sz*.75,sz*r.uniform(.35,.7,7)],1),np.stack([np.cos(g)*.12*sz,np.sin(g)*.12*sz,sz*.6+0*g],1)]);G.add(v@T.T+p,grid(3,7,True),None,np.array([.74,.68,.56])*r.uniform(.85,1.1))
        ng=140;t2=np.repeat(np.linspace(0,2*pi,ng,endpoint=False),2);t2=np.linspace(0,2*pi,ng*2,endpoint=False);q=np.linspace(.12,.985,6);W=np.interp(t2,np.r_[th,2*pi],np.r_[w,w[0]]);zz=-.02*h+.10*rad*(np.sin(q*pi)[:,None])*(1-1.6*(np.arange(ng*2)%2));V=np.stack([q[:,None]*rad*W*np.cos(t2),q[:,None]*rad*W*np.sin(t2),zz+.0*q[:,None]],-1).reshape(-1,3);G.add(V,grid(6,ng*2,True),None,[.78,.73,.62])
        sr=rad*(.165+.09*(1-fl))+.003;P=curve([[r.normal(0,.12)*rad,r.normal(0,.12)*rad,-H],[r.normal(0,.04)*rad,0,-H*.5],[0,0,.0]],22);g=np.linspace(0,1,22);R1=sr*(1+.75*np.exp(-(g/.12)**2)-.12*g);v,f,u=tube(P,R1,20);G.add(v,f,u,np.array([.80,.76,.66])*(1-.45*np.exp(-u[:,1:2]/(.07*H)))*(1+.10*np.sin(u[:,:1]*2*pi*9+3*np.sin(u[:,1:2]*60))));z0=-H*.30;v=[]
        for j,(a1,b1) in enumerate(((1.0,0),(1.18,-.12),(1.48,-.95),(1.45,-1.0))):v.append(np.stack([np.cos(th)*sr*a1*(1+.04*np.cos(7*th+np.sin(2*th))*(j>1)),np.sin(th)*sr*a1*(1+.04*np.cos(7*th+np.sin(2*th))*(j>1)),0*th+z0+b1*sr*1.7],1))
        G.add(np.concatenate(v),grid(4,na,True),None,[.78,.74,.63]);return A,G
    for k,(ra,H,fl) in enumerate(((.050,.165,.80),(.040,.145,.50),(.030,.115,.22),(.021,.060,.05),(.056,.185,1.0))):
        A,G=agaric(r,ra,H,fl);V=[np.concatenate(X.V)+[0,0,H] for X in(A,G)];F=[np.concatenate(A.F),np.concatenate(G.F)+len(V[0])];o=mesh(f'P_agaric_{k:03d}',np.concatenate(V),np.concatenate(F),None,np.concatenate([np.concatenate(A.C),np.concatenate(G.C)]),link=c);o.data.materials.append(M['cap']);o.data.materials.append(M['gill']);o.data.polygons.foreach_set('material_index',np.r_[np.zeros(len(F[0]),np.int32),np.ones(len(F[1]),np.int32)])
    # ------------------------------------------------------------------ young trees of the shade: tulip tree, maple, beech; branches in flat layers
    M['green']=colleaf('green',trans=.55,rough=.36,wet=.45,warm=(1.55,1.3,.30),v=.3,h=.014,veins=.22);r=R(31);c=coll('spray')
    def spray(r,L,kind,sz,dens=1.):
        """a flat layer of leaves on a branch that grows along +x and droops"""
        B=Bag();S=Bag();dr=r.uniform(.05,.22);ax=curve([[0,0,0],[L*.35,r.normal(0,.05)*L,.05*L],[L*.7,r.normal(0,.08)*L,.02*L-dr*.2*L],[L,r.normal(0,.1)*L,-dr*L]],30);S.add(*tube(ax,np.linspace(.006,.0012,30)*L,6),[.06,.045,.032]);T,_,_=frames(ax)
        def twig(P,D,l,d):
            n=8;e=P+D*l;q=curve([P,P+D*l*.5+[0,0,.03*l],e+[0,0,-.10*l]],n);S.add(*tube(q,np.linspace(.0022,.0007,n)*(L if L>.6 else 1),4),[.07,.055,.035]);t,_,_=frames(q);m=max(2,int(l/(sz*.62)*dens))
            for i in range(m+1):
                f=(i+.6)/(m+1) if i<m else 1.;k=min(n-1,int(f*(n-1)));sg=1 if i%2 else -1;a=math.atan2(t[k,1],t[k,0])+(sg*r.uniform(.6,1.25) if i<m else r.normal(0,.3));up=np.array([r.normal(0,.28),r.normal(0,.28),1]);tip=np.array([math.cos(a),math.sin(a),r.uniform(-.55,.0)]);v,ff,u=leaf(kind,sz*r.uniform(.6,1.15),r,12,7,curl=r.uniform(.1,.7),bend=r.uniform(-.75,.1),crumple=.012,stalk=sz*.35);B.add(v@facing(up,tip).T+q[k],ff,u,np.array([.062,.120,.022])*r.uniform(.7,1.35)*[r.uniform(.85,1.25),1,1])
        for i in range(3,30,3 if L>.7 else 4):
            for s in((1,-1) if r.random()<.6 else (r.choice([1,-1]),)):l=L*.42*math.sin(pi*min(1,(i/29)*.8+.2))**.8*r.uniform(.6,1.1)+.04;a=math.atan2(T[i,1],T[i,0])+s*r.uniform(.65,1.05);twig(ax[i],np.array([math.cos(a),math.sin(a),r.uniform(-.1,.12)]),l,0)
        twig(ax[-1],T[-1],L*.12+.05,0);V=[np.concatenate(X.V) for X in(B,S)];F=[np.concatenate(B.F),np.concatenate(S.F)+len(V[0])];return V,F,[np.concatenate(X.U) for X in(B,S)],[np.concatenate(X.C) for X in(B,S)]
    for k,(L,kd,sz) in enumerate(((1.1,'maple',.085),(1.3,'tulip',.105),(.9,'beech',.075),(1.0,'maple',.075),(1.4,'beech',.085),(.8,'tulip',.09),(.6,'beech',.07),(1.2,'maple',.095))):
        V,F,U,K=spray(r,L,kd,sz);o=mesh(f'P_spray_{k:03d}',np.concatenate(V),np.concatenate(F),np.concatenate(U),np.concatenate(K),link=c);o.data.materials.append(M['green']);o.data.materials.append(M['stem']);o.data.polygons.foreach_set('material_index',np.r_[np.zeros(len(F[0]),np.int32),np.ones(len(F[1]),np.int32)])
    for k,cc in C.items():print(k,len(cc.objects),sum(len(o.data.polygons) for o in cc.objects))
    bpy.data.libraries.write(DW+'parts.blend',set(C.values()),fake_user=True,path_remap='ABSOLUTE') if 0 else (setattr(bpy.context.preferences.filepaths,'save_version',0),bpy.ops.wm.save_as_mainfile(filepath=DW+'parts.blend',compress=False))
