# what stands where. run by build.py. everything the eye sees is decided here
R_=P0.look();MASTER=11
def inview(p,m=140,zmin=.5,zmax=1e9):x,y,d=P0.see(p,R_);return (d>zmin)&(d<zmax)&(x>-m)&(x<P0.W+m)&(y>-m)&(y<P0.H+m)
def ground(x,y):return np.stack([x,y,land(x,y)],-1)
# ------------------------------------------------------------------ the ground
MUSH=np.array([.68,.40]);_mossy=mossy;mossy=lambda x,y:np.maximum(_mossy(x,y),.95*np.exp(-(((x-MUSH[0])/.42)**2+((y-MUSH[1]+.10)/.40)**2)**2))                       # a cushion of moss for the mushrooms
def groundmat():
    m,t,N,L=_nt('ground');g=N('NewGeometry');sep=N('SeparateXYZ');L(g.outputs['Position'],sep.inputs[0])
    def tx(n,k,s,data=False,off=0.):
        mp=N('Mapping');L(g.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/s,1/s,1/s);mp.inputs['Rotation'].default_value=(0,0,off);mp.inputs['Location'].default_value=(off,off*.7,0);i=N('TexImage');i.image=img(DW+f'tex/{n}/{k}.jpg',data);L(mp.outputs[0],i.inputs[0]);return i.outputs[0]
    def mul(c,v):q=N('Mix',data_type='RGBA',blend_type='MULTIPLY',i_0=1.);L(c,q.inputs[6]);q.inputs[7].default_value=(*v,1);return q.outputs[2]
    a=mul(tx('forest_leaves_03','Diffuse',2.3),(.50,.42,.40));b=mul(tx('dry_decay_leaves','Diffuse',2.1,off=1.),(.17,.15,.16));n0=N('TexNoise',i_Scale=1.1,i_Detail=6.);L(g.outputs['Position'],n0.inputs['Vector']);r0=N('MapRange',i_1=.42,i_2=.58);L(n0.outputs[0],r0.inputs[0]);c=N('Mix',data_type='RGBA');L(r0.outputs[0],c.inputs[0]);L(a,c.inputs[6]);L(b,c.inputs[7]);c=c.outputs[2]
    at=N('Attribute',attribute_name='Col');sp=N('SeparateColor');L(at.outputs[0],sp.inputs[0])                                                     # red: moss, green: wet mud, blue: free
    n1=N('TexNoise',i_Scale=70.,i_Detail=6.,i_Roughness=.7);L(g.outputs['Position'],n1.inputs['Vector']);mc=N('Mix',data_type='RGBA');L(n1.outputs[0],mc.inputs[0]);mc.inputs[6].default_value=(.004,.009,.0015,1);mc.inputs[7].default_value=(.070,.095,.014,1);n2=N('TexNoise',i_Scale=7.,i_Detail=8.,i_Roughness=.7);L(g.outputs['Position'],n2.inputs['Vector']);ad=N('Math',operation='ADD');L(sp.outputs[0],ad.inputs[0]);L(n2.outputs[0],ad.inputs[1]);mk=N('MapRange',i_1=.88,i_2=1.08);L(ad.outputs[0],mk.inputs[0]);c2=N('Mix',data_type='RGBA');L(mk.outputs[0],c2.inputs[0]);L(c,c2.inputs[6]);L(mc.outputs[2],c2.inputs[7])
    pb=mul(tx('ganges_river_pebbles','Diffuse',1.3),(.16,.14,.13));c3=N('Mix',data_type='RGBA');L(sp.outputs[1],c3.inputs[0]);L(c2.outputs[2],c3.inputs[6]);L(pb,c3.inputs[7]);P=N('BsdfPrincipled');L(c3.outputs[2],P.inputs['Base Color']);ro=N('MapRange',i_1=0.,i_2=1.,i_3=.55,i_4=.16);L(sp.outputs[1],ro.inputs[0]);rm=N('Mix',data_type='FLOAT',i_3=.85);L(mk.outputs[0],rm.inputs[0]);L(ro.outputs[0],rm.inputs[2]);L(rm.outputs[0],P.inputs['Roughness'])
    hm=N('Mix',data_type='FLOAT');L(mk.outputs[0],hm.inputs[0]);L(tx('forest_leaves_03','Displacement',2.3,True),hm.inputs[2]);L(n1.outputs[0],hm.inputs[3]);b=N('Bump',i_0=1.,i_1=.02);L(hm.outputs[0],b.inputs['Height']);L(b.outputs[0],P.inputs['Normal']);finish(t,L,P.outputs[0]);return m
GM=groundmat()
def patch(n,x0,x1,y0,y1,d,hole=None):
    x=np.arange(x0,x1+d*.5,d);y=np.arange(y0,y1+d*.5,d);X,Y=np.meshgrid(x,y,indexing='ij');Z=land(X,Y)
    if hole:Z=np.where((X>hole[0]+.4)&(X<hole[1]-.4)&(Y>hole[2]+.4)&(Y<hole[3]-.4),Z-.6,Z)
    e=np.abs(X-stream(Y))-half(Y);c=np.stack([mossy(X,Y),smooth(.32,.0,Z-water(Y)),0*X],-1);F=grid(len(x),len(y))[:,::-1];mesh(n,np.stack([X,Y,Z],-1).reshape(-1,3),F,None,c.reshape(-1,3),GM,link=W_)
patch('land_near',-7,8,-8.8,14,.03);patch('land_far',-60,60,-30,95,.25,(-7,8,-8.8,14))
def watermat():
    m,t,N,L=_nt('water');g=N('NewGeometry');mp=N('Mapping');L(g.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1.,.55,1.);n=N('TexNoise',i_Scale=5.,i_Detail=3.);L(mp.outputs[0],n.inputs['Vector']);b=N('Bump',i_0=.35,i_1=.010);L(n.outputs[0],b.inputs['Height']);gl=N('BsdfAnisotropic',i_1=.03);L(b.outputs[0],gl.inputs['Normal']);tr=N('BsdfTransparent');tr.inputs[0].default_value=(.32,.27,.20,1);fr=N('Fresnel',i_0=1.333);L(b.outputs[0],fr.inputs['Normal']);mx=N('MixShader');L(fr.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(gl.outputs[0],mx.inputs[2]);finish(t,L,mx.outputs[0]);return m
WM=watermat()
for k,(a,b) in enumerate(((-14,6.6),(6.6,14.5),(14.5,40))):
    y=np.arange(a,b+.01,.2);w=1.9;X=np.stack([stream(y)-w,stream(y)+w],1);V=np.stack([X,np.repeat(y[:,None],2,1),np.repeat(water(np.minimum(y,b-.05))[:,None],2,1)],-1);mesh(f'water{k}',V.reshape(-1,3),grid(len(y),2)[:,::-1],mat=WM,link=W_)
say('ground')
# ------------------------------------------------------------------ the great trunks
T0=trunk('hero','tulip',.82,13.,41,.0042,.0042,flare=.62,lam=.40,depth=.062,lean=(-.012,.02),at=(-1.55,.20),back=5.,zfine=3.6,nl=7,marks=(('knot',.55,2.30,.10,.17),('knot',-.62,1.55,.075,.09),('knot',.05,3.05,.06,.07),('cleft',.30,.98,.075,.46),('bare',-.16,2.20,.10,.30),('bare',.86,1.42,.06,.17)));say('hero trunk')
TR=dict(right=trunk('right','old',.62,13.,8,.007,.007,flare=.6,depth=.040,lean=(.03,.0),at=(4.55,4.6),back=5.,zfine=4.6,moss=.72),left=trunk('left','hemlock',.50,13.,15,.008,.008,flare=.55,depth=.028,lean=(-.02,.01),at=(-4.7,5.8),back=5.,zfine=4.8),mid=trunk('mid','old',.47,13.,23,.009,.009,flare=.55,depth=.040,lean=(.012,0),at=(-.12,9.2),back=5.,zfine=5.));say('trunks')
far=col('P_far');LIB['far']=far
for k,(kd,r0) in enumerate((('old',.42),('hemlock',.36),('tulip',.55),('hemlock',.30))):
    T=trunk(f'far{k}',kd,r0,17.,60+k,.018,.02,flare=.55,depth=.035,lean=(rng(k).normal(0,.02),rng(k+9).normal(0,.02)),at=(0,0),zfine=7.)
    for o in(T['o'],T['seam']):W_.objects.unlink(o)
    z0=float(land(0,0,False));o=T['o'];v=T['V'].copy();v[...,2]-=z0;T['o'].data.vertices.foreach_set('co',v.astype(np.float32).ravel());o.name=f'P_far_{k:03d}';far.objects.link(o)
VL.layer_collection.children['P_far'].exclude=True
# ------------------------------------------------------------------ lanes for the light: along each of them nothing may stand that would keep the low sun from what it must reach
sh=np.array([SUN[0],SUN[1]])/np.hypot(*SUN[:2]);sp=np.array([-sh[1],sh[0]]);RISE=SUN[2]/math.hypot(SUN[0],SUN[1])
LANES=[(-.30,.68,.1),(-2.62,.50,0.),(-4.35,.45,1.9),(3.10,.35,.1),(-7.7,.4,.2)]                                                              # (how far to the side, half as wide, lowest thing to light)
def stands_in_light(x,y,w,h):q=np.array([x,y]);al=q@sh;ac=q@sp;return al>.5 and any(abs(ac-c)<w+lw and z+al*RISE<h for c,lw,z in LANES)
at_sun=lambda al,ac:al*sh+ac*sp
glade=lambda x,y,m=0.:(y>10.5)&(.070-m<(x-EYE[0])/(y-EYE[1]))&((x-EYE[0])/(y-EYE[1])<.160+m)                      # an open lane in the wood, right of the middle: only mist in it, and far behind it the Tower
r=rng(MASTER);pts=[(-1.55,.2,1.6),(4.55,4.6,1.6),(-4.7,5.8,1.4),(-.12,9.2,1.4)];FT=[]
def try_tree(x,y,s,gap,rad=.42):
    if(abs(x-float(stream(y)))<1.3 and y<45) or glade(x,y,.42*s/(y+8.7)*1.6+.004):return
    q=np.array([x,y]);al=q@sh;ac=q@sp
    if any((x-a)**2+(y-b)**2<(gap+c)**2 for a,b,c in pts) or stands_in_light(x,y,rad*s,17) or(al>40 and -11<ac<7):return                                       # beyond 40 m towards the sun the wood is open
    pts.append((x,y,.6));FT.append((x,y,s))
for al,ac,s_ in((13,-1.42,.75),(24,-1.60,.9),(17,-1.75,.5),(31,-1.48,1.),(20,-3.50,.6),(11.5,-5.55,.8),(27,-5.7,1.5),(15,4.35,1.2),(9.5,2.1,.8),(22,1.4,1.2),(30,.95,1.1),(26,5.9,1.4),(18,-6.7,.8),(33,-9.2,1.5),(12,5.6,1.5),(17,7.2,1.6),(23,4.4,1.7),(29,-3.55,1.),(37,-1.5,1.1),(36,3.9,1.5),(9.,1.55,1.3),(14,.95,1.1)):x,y=at_sun(al,ac);pts.append((x,y,.6));FT.append((x,y,s_))      # these cut the light into beams
for _ in range(1500):
    y=9+66*r.random()**.8;x=(y+9)*r.uniform(-.62,.56);try_tree(x,y,float(np.clip(r.lognormal(-.08,.38),.5,1.9)),1.7+y*.018)
    if len(FT)>100:break
FT=np.array(FT);n=len(FT);p=ground(FT[:,0],FT[:,1]);p[:,2]-=.05;put('far_trunks','far',p,spin(n,3,.018),np.stack([FT[:,2],FT[:,2],0*FT[:,2]+1.],1),seed=4);say('forest',n)
# ------------------------------------------------------------------ stones
r=rng(5);q=[]
for _ in range(900):
    y=r.uniform(-3.5,16);d=r.choice([-1,1])*half(y)*r.uniform(.55,1.45);s=float(np.clip(r.lognormal(-1.45,.55),.10,.75));x=float(stream(y))+d
    if all((x-a)**2+(y-b)**2>(.42*(s+c))**2 for a,b,c in q):q.append((x,y,s))
    if len(q)>110:break
for y,sg in((6.7,0),(6.55,-.55),(6.8,.5),(14.4,.1),(14.6,-.6)):q.append((float(stream(y))+sg,y,.55+.2*r.random()))
q+=[(3.35,1.6,1.05),(2.9,-.9,.75),(4.2,2.6,.8),(-.15,3.1,.62),(3.6,8.4,1.2),(.6,1.9,.34)];q=np.array(q);p=ground(q[:,0],q[:,1]);p[:,2]-=q[:,2]*r.uniform(.12,.24,len(q));SZ=np.stack([q[:,2]*r.uniform(.8,1.2,len(q)),q[:,2]*r.uniform(.8,1.2,len(q)),q[:,2]*r.uniform(.55,.95,len(q))],1);put('stones','stone',p,spin(len(q),6,.16),SZ,seed=7);STONES=q
# the step between the two pools is a row of stones, not a ruler
rd=rng(905);n=17;x=float(stream(6.6))+np.linspace(-1.35,1.35,n)+rd.normal(0,.05,n);y=6.52+rd.normal(0,.13,n);z=rd.uniform(.26,.58,n);p_=ground(x,y);p_[:,2]=np.maximum(p_[:,2]-.05,-.50)+rd.uniform(-.05,.06,n);put('dam','stone',p_,spin(n,906,.22),np.stack([z*rd.uniform(.8,1.3,n),z*rd.uniform(.7,1.1,n),z*rd.uniform(.6,.95,n)],1),seed=907)
ST=[]
def on_stones(seed):
    r=rng(seed);rot=spin(len(STONES),6,.16);k=np.where((STONES[:,2]>.42)&inview(p,200))[0];ob=list(LIB['stone'].objects);ob.sort(key=lambda o:o.name);ix=rng(12).integers(0,len(ob),len(STONES));PP=[];NN=[]
    import mathutils
    for i in k:
        me=ob[ix[i]].data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);nv=np.zeros_like(v);me.vertices.foreach_get('normal',nv);M_=np.array(mathutils.Euler(rot[i].tolist()).to_matrix());v=(v.reshape(-1,3)*SZ[i])@M_.T+p[i];nn=(nv.reshape(-1,3)/SZ[i])@M_.T;nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;q=np.where((nn[:,2]>.45)&(v[:,2]>water(v[:,1])+.08))[0];g=fbm(v[q,0]*2.6,v[q,1]*2.6,71,4);q=q[g>r.uniform(-.25,.25,len(q))];m=int(min(len(q),900*STONES[i,2]**2));q=r.choice(q,m,replace=False);PP.append(v[q]);NN.append(nn[q])
    return np.concatenate(PP),np.concatenate(NN)
r=rng(15);n=2600;y=r.uniform(-3.,13,n);x=stream(y)+r.normal(0,1,n)*half(y)*.75;k=np.hypot(x-.8,y-6.2)>.5;x,y=x[k],y[k];n=len(x);SP_,SN_=on_stones(16);m=len(SP_);put('stones_moss','moss',SP_-SN_*.004,onto(SN_+[0,0,.3],r.uniform(0,6.28,m)),r.uniform(.45,.9,m),seed=17);say('moss on stones',m);j=r.choice(m,min(m,70),replace=False);put('stones_leaves','litter',SP_[j]+SN_[j]*.02,onto(SN_[j]+r.normal(0,.2,(len(j),3)),r.uniform(0,6.28,len(j))),r.uniform(.7,1.1,len(j)),seed=18)
put('pebbles','stone',ground(x,y)-[0,0,.004],spin(n,16,.6),r.lognormal(-3.2,.5,n).clip(.015,.12),seed=17)
# ------------------------------------------------------------------ a fallen trunk over the stream, a stump, dead wood
a=ground(np.array([.75]),np.array([7.4]))[0];put('log','log',np.array([[2.35,7.4,.12]]),np.array([[.9,.05,.42]]),np.array([1.15]),[0]);put('stump','stump',ground(np.array([-3.3]),np.array([3.4]))-[0,0,.06],np.array([[0,0,1.]]),np.array([.8]),[0])
r=rng(25);n=130;y=r.uniform(-4,12,n);x=r.uniform(-6,6,n);k=np.abs(x-stream(y))>half(y)*.7;x,y=x[k],y[k];n=len(x);p=ground(x,y);p[:,2]+=.015;put('twigs','twig',p,spin(n,26,.10)+[0,0,0],r.uniform(.35,1.1,n),seed=27)
n=240;y=r.uniform(-4,12,n);x=r.uniform(-6,6,n);k=(np.abs(x-stream(y))>half(y))&(np.hypot(x-.8,y-6.2)>.7);x,y=x[k],y[k];put('debris','debris',ground(x,y)+[0,0,.006],spin(len(x),29,.12),r.uniform(.2,.6,len(x)),seed=28)
# ------------------------------------------------------------------ roots of the great tree
r=rng(33)
for k,(la,lh) in enumerate(zip(T0['la'],T0['lh'])):
    a=la-pi/2;st=T0['r0']*(1+.45*lh);L_=r.uniform(.9,2.3)*(.6+.5*lh);m=36;s=np.linspace(0,1,m);am=a+np.cumsum(r.normal(0,.05,m))+.25*np.sin(s*3+r.uniform(0,6))*s;x=T0['at'][0]+st*math.cos(a)*.86+np.cumsum(np.cos(am))*L_/m;y=T0['at'][1]+st*math.sin(a)*.86+np.cumsum(np.sin(am))*L_/m;rr=((.105*lh+.03)*(1-s)**.9+.010)*(1+.22*np.sin(s*17+k*2)*np.sin(s*7+k));z=land(x,y)+rr*(.30-1.45*s**1.2)+.11*(1-s)**3+.03*np.sin(s*11+k)*s;RV,RD,RM=root(f'root{k}','tulip',np.stack([x,y,z],1),rr,40+k,moss=.95);kk=(RD[...,2]>.35)&(RM>r.uniform(.25,.75,RM.shape))&(r.random(RM.shape)<.5);put(f'root{k}_moss','moss',RV[kk]-RD[kk]*.006,onto(RD[kk]+[0,0,.4],r.uniform(0,6.28,kk.sum())),r.uniform(.4,.8,kk.sum()),seed=700+k)
say('roots')
# ------------------------------------------------------------------ moss that stands up: ground, roots of the trunks, stones, log
r=rng(51);n=60000;y=-4.5+17*r.random(n)**1.25;x=r.uniform(-6.5,6.5,n);k=(mossy(x,y)>r.uniform(.35,1.,n))&(np.abs(x-stream(y))>half(y)*1.05)&inview(ground(x,y),60);x,y=x[k][:15000],y[k][:15000];n=len(x);put('moss_ground','moss',ground(x,y)-[0,0,.004],onto(normal(x,y),r.uniform(0,6.28,n)),r.uniform(.7,1.5,n)*(1+.03*np.maximum(y,0)),seed=52);say('moss',n)
def moss_on(T,n,seed,s=(.45,.95),zmax=3.4,a=.42,b=.85,flat=1.,wide=1.9):
    """tufts of moss lying on the bark: many small flat ones; a…b how gently it thins out"""
    r=rng(seed);th=r.uniform(-wide,wide,n);z=r.random(n)**1.6*zmax;i=np.searchsorted(T['th'],th).clip(1,len(T['th'])-2);j=np.searchsorted(T['z'],z).clip(1,len(T['z'])-2);k=T['moss'][i,j]>r.uniform(a,b,n);p,nn=surface(T,th[k],z[k]);m=k.sum();nn=nn+[0,0,.35];q=r.uniform(*s,m)*(.6+.4*np.clip((T['moss'][i,j][k]-a)/(b-a),0,1));put(T['o'].name+'_moss','moss',p-nn*.006,onto(nn,r.uniform(0,6.28,m)),np.stack([q,q,q*flat],1),seed=seed+1);say('moss on',T['o'].name,m)
moss_on(T0,20000,61,(.35,.75),a=.45,b=1.05,flat=.75);moss_on(TR['right'],9000,62,(.35,.75),a=.45,b=1.05,flat=.7);moss_on(TR['left'],5000,63,(.7,1.2));moss_on(TR['mid'],22000,64,(.28,.62),zmax=5.,a=.30,b=1.10,flat=.55)
# ------------------------------------------------------------------ fallen leaves and petals
r=rng(71);n=90000;y=-5+19*r.random(n)**1.15;x=r.uniform(-7,7,n);wet=np.abs(x-stream(y))<half(y);keep=np.where(wet,r.random(n)<.03,r.random(n)<1-.72*mossy(x,y)-.22*np.exp(-(((x-MUSH[0])/.36)**2+((y-MUSH[1]+.12)/.38)**2)**2));k=keep&inview(ground(x,y),60);x,y=x[k][:30000],y[k][:30000];n=len(x);p=ground(x,y);w=np.abs(x-stream(y))<half(y)*.98;p[:,2]=np.where(p[:,2]<water(y),water(y)+.002,p[:,2]+r.uniform(.004,.028,n));E_=onto(normal(x,y)+r.normal(0,.22,(n,3))*np.where(p[:,2:]<water(y)[:,None]+.01,0,1),r.uniform(0,6.28,n));put('litter','litter',p,E_,r.uniform(.65,1.15,n)*np.where(w,rng(906).uniform(.30,.62,n),1),seed=72);say('leaves',n)
r=rng(81);n=620;cx=np.r_[r.normal(3.0,1.5,n*2//3),r.normal(-.5,2.6,n-n*2//3)];cy=np.r_[r.normal(2.2,2.,n*2//3),r.uniform(-4,9,n-n*2//3)];p=ground(cx,cy);iw=p[:,2]<water(cy);p[:,2]=np.where(iw,water(cy)+.003,p[:,2]+r.uniform(.012,.04,n));k=inview(p,30)&~(iw&(r.random(n)<.75));i=r.integers(0,5,n);put('petals','petal',p[k],spin(n,82,.35)[k]*np.where(iw[k][:,None],[.05,.05,1],1),r.uniform(.8,1.25,n)[k],i[k]);n=170;a=r.uniform(0,6.28,n);d=np.abs(r.normal(0,.42,n));p=ground(.05+d*np.cos(a),d*np.sin(a)-.05);p[:,2]+=.02;put('petals_gold','petal',p,spin(n,83,.4),r.uniform(.8,1.1,n),r.integers(5,8,n))
# ------------------------------------------------------------------ ferns and small green things
r=rng(91);F_=[(-3.05,-1.2,1.0),(-2.55,-2.2,1.15),(-3.6,-.2,1.1),(.95,.35,.72),(2.75,.55,.9),(3.3,-.3,1.),(2.6,3.2,.9),(-2.95,1.8,.95),(-3.8,2.4,1.15),(3.7,3.4,1.05),(.55,3.6,.8),(.2,4.9,.9),(-1.1,3.9,.9)];F_=np.array(F_);n=420;y=r.uniform(-3.4,17,n);x=r.uniform(-9,9,n);k=(np.abs(x-stream(y))>half(y)*1.15)&(fbm(x*.5,y*.5,31,3)>-.02)&((x-T0['at'][0])**2+(y-T0['at'][1])**2>1.7)&(((x-.1)**2+(y+.3)**2)>.8);x=np.r_[F_[:,0],x[k]];y=np.r_[F_[:,1],y[k]];s=np.r_[F_[:,2],r.uniform(.45,1.15,k.sum())];n=len(x);put('ferns','fern',ground(x,y)-[0,0,.02],spin(n,92,.12),s,np.where(s>.75,r.integers(1,3,n),r.choice([0,3],n)));say('ferns',n)
n=5200;y=13+52*r.random(n)**1.3;x=(y+9)*r.uniform(-.55,.55,n);k=(np.abs(x-stream(y))>half(y)*1.2)&(fbm(x*.22,y*.22,35,3)>-.08);x,y=x[k],y[k];n=len(x);put('ferns_far','fern',ground(x,y)-[0,0,.03],spin(n,192,.15),r.uniform(.6,1.5,n)*(1+.008*y),r.integers(0,4,n));say('far ferns',n);n=420;y=16+50*r.random(n);x=(y+9)*r.uniform(-.55,.55,n);k=(np.abs(x-stream(y))>1.6)&(fbm(x*.16,y*.16,37,3)>.02)&~glade(x,y,.01);x,y=x[k],y[k];n=len(x);p=ground(x,y);p[:,2]+=r.uniform(-.2,.5,n);put('rhodo_far','rhodo',p,spin(n,193,.3),r.uniform(.7,1.5,n),seed=194)
n=2600;y=-3.6+17*r.random(n);x=r.uniform(-8,8,n);k=(np.abs(x-stream(y))>half(y)*1.08)&(fbm(x*.8,y*.8,41,3)>.02);x,y=x[k],y[k];n=len(x);put('herbs','herb',ground(x,y)-[0,0,.01],spin(n,94,.15),r.uniform(.5,1.15,n),seed=95)
n=9000;y=-3.6+13*r.random(n)**1.3;x=r.uniform(-7,7,n);k=(np.abs(x-stream(y))>half(y)*1.02)&(fbm(x*1.1,y*1.1,45,3)>.10);x,y=x[k],y[k];n=len(x);put('sorrel','sorrel',ground(x,y)-[0,0,.004],spin(n,97,.15),r.uniform(.8,1.7,n),seed=98)
n=700;y=-3.6+13*r.random(n)**1.3;x=r.uniform(-7,7,n);k=(np.abs(x-stream(y))>half(y)*.95)&(fbm(x*.7,y*.7,48,3)>.1);x,y=x[k],y[k];put('grass','grass',ground(x,y)-[0,0,.01],spin(len(x),99,.1),r.uniform(.35,.8,len(x)),seed=100)
# ------------------------------------------------------------------ rhododendron: dark walls of leathery leaves
def thicket(name,c,rx,ry,n,hgt,seed):
    r=rng(seed);a=r.uniform(0,6.28,n);d=r.random(n)**.5;x=c[0]+rx*d*np.cos(a);y=c[1]+ry*d*np.sin(a);h=hgt*(1-.75*d**2)*r.uniform(.1,1,n)**.7;p=ground(x,y);p[:,2]+=h-.25;k=np.abs(x-stream(y))>half(y)*1.1;put(name,'rhodo',p[k],spin(n,seed+1,.35)[k],r.uniform(.55,1.05,n)[k],seed=seed+2)
thicket('rh1',(6.6,8.6),2.4,2.6,70,2.3,101);thicket('rh2',(-7.6,11.),2.6,2.2,55,1.35,104);thicket('rh3',(5.6,17.),3.,2.4,60,2.8,107);thicket('rh4',(-2.6,17.5),2.2,2.,40,2.0,110);thicket('rh5',(11.,14.),3,3,60,3.,113)
# ------------------------------------------------------------------ young hemlocks, young broad-leaved trees
HM=np.array([(6.9,12.5,.62),(-4.2,16.6,.45),(3.1,19.,.62),(-2.0,24.,.9),(9.5,21.,1.),(-11.,20.,.9),(6.,30.,1.1),(-6.5,33.,1.15),(1.2,38.,1.1),(14.,33.,1.1),(-15.,31.,1.1),(10.,42.,1.2),(-1.,50.,1.3),(-12.,47.,1.3)]);HM=np.array([q for q in HM if not glade(q[0],q[1],1.5*q[2]/(q[1]+8.7)) and not stands_in_light(q[0],q[1],1.7*q[2],8.*q[2])]);HM=np.concatenate([HM,[(*at_sun(13.,6.6),.8),(*at_sun(19,5.2),1.1),(*at_sun(30,7.),1.3),(*at_sun(34,1.4),1.0)]]);p=ground(HM[:,0],HM[:,1]);p[:,2]-=.1;put('hemlocks','fir',p,spin(len(HM),121,.03),HM[:,2],np.arange(len(HM))%3)
SAP=[(-6.1,6.9,4.0),(2.9,11.5,4.6),(-1.6,13.2,5.),(7.8,6.6,4.5),(-9.2,7.9,4.6),(4.6,14.8,5.),(-9.6,14.,5.5),(1.,22.,6.),(8.2,25.,6.),(-5.,25.,6.),(-14.,25.,6.5),(4.,34.,7.),(-9.,40.,7.),(15.,27.,6.5),(12.5,38.,7.),(0.,44.,8.),(-18.,38.,8.),(20.,40.,8.)]
def saplings(name,L_,seed,per=(16,30)):
    r=rng(seed);pp=[];ee=[];ss=[];ii=[]
    for k,(x,y,h) in enumerate(L_):
        z=float(land(x,y));m=12;c=curve([[x,y,z-.1],[x+r.normal(0,.12),y+r.normal(0,.12),z+h*.5],[x+r.normal(0,.35),y+r.normal(0,.3),z+h]],m);v,f,u=tube(c,np.linspace(.006*h,.0012*h,m),8);mesh(f'{name}_stem{k}',v,f,u,np.tile([[.07,.06,.05]],(len(v),1)),M['stem'],link=W_);n=r.integers(*per)
        for t in np.sort(r.uniform(.22,1,n)):
            i=min(m-1,int(t*(m-1)));a=r.uniform(0,6.28);dn=r.uniform(-.35,.12);D=np.array([math.cos(a)*math.cos(dn),math.sin(a)*math.cos(dn),math.sin(dn)]);u=np.array([0,0,1.])-D*D[2];u/=np.linalg.norm(u);pp.append(c[i]);ee.append(np.stack([D,np.cross(u,D),u],1));ss.append((1.15-.65*t)*h/4.6*r.uniform(.8,1.25));ii.append((k*3+r.integers(3))%8)
    put(name,'spray',np.array(pp),euler(np.array(ee)),np.array(ss),np.array(ii));say(name,len(pp))
SAP=[q for q in SAP if not glade(q[0],q[1],.9/(q[1]+8.7)) and not stands_in_light(q[0],q[1],.75,q[2])];saplings('saplings',SAP,131)
r=rng(141);pp=[];ee=[];ss=[]                                                                                                                             # leaves high up on the sun's side, outside the picture: they break the upper light into many thin rays
for _ in range(900):
    al=r.uniform(12,38);ac=r.uniform(-11,8);x,y=at_sun(al,ac);up=r.uniform(1.9,8.5)
    if noise(ac*.42+5.3,up*.40,3)+.30*noise(ac*1.3,up*1.2,4)<(-.14 if ac<1.6 else -.05) or(x>-(y+9)*.50 and up+al*RISE<5.5) or(abs(ac+.04)<.95 and up<2.5) or(-5.1<ac<-3.6 and up<4.4 and r.random()<.6):continue
    a=r.uniform(0,6.28);D=np.array([math.cos(a),math.sin(a),r.uniform(-.3,.1)]);D/=np.linalg.norm(D);u=np.array([0,0,1.])-D*D[2];u/=np.linalg.norm(u);pp.append([x,y,up+al*RISE]);ee.append(np.stack([D,np.cross(u,D),u],1));ss.append(r.uniform(.9,1.9))
put('sunside','spray',np.array(pp),euler(np.array(ee)),np.array(ss),seed=143);say('sunside',len(pp))
r=rng(147);pp=[];ee=[];ss=[]                                                                                                                             # treetops over the far part, above the picture: they cut the light in the open lane into shafts
for _ in range(3000):
    x=r.uniform(-34,1);y=r.uniform(20,66);lo=2.3+(y+8.7)*.0835+1.6;z=lo+r.uniform(0,9.)
    q=np.array([x,y]);al=q@sh;ac=q@sp;v_=z-RISE*al
    if noise(ac*.20+1.7,v_*.26,13)+.30*noise(ac*.7,v_*.8,14)<-.13 or(al<40 and -8<ac<5) or(abs(ac+.04)<1.2 and v_<2.8) or(abs(ac+2.62)<1. and v_<1.6) or(abs(ac-3.1)<1. and v_<1.6) or(-5.1<ac<-3.6 and v_<4.4 and r.random()<.6):continue
    a=r.uniform(0,6.28);D=np.array([math.cos(a),math.sin(a),r.uniform(-.3,.1)]);D/=np.linalg.norm(D);u=np.array([0,0,1.])-D*D[2];u/=np.linalg.norm(u);pp.append([x,y,z]);ee.append(np.stack([D,np.cross(u,D),u],1));ss.append(r.uniform(1.2,2.4))
put('treetops','spray',np.array(pp),euler(np.array(ee)),np.array(ss),seed=148);say('treetops',len(pp))
SL=[(*at_sun(al,ac),h) for al,ac,h in((9.,-1.5,2.2),(12.,-1.6,3.),(15.,-3.55,3.6),(10.,4.4,3.4),(16.,1.3,4.5),(19.,-5.6,4.5))];saplings('sunside2',SL,142,(8,14))
# ------------------------------------------------------------------ the honeysuckle: it climbs the great trunk (in front of it from the lower right to the upper left, as honeysuckle does) and leans out into the light
r=rng(151);hz=np.linspace(-.05,3.7,260)
def climb(th0,turns,seed,z=hz):
    r=rng(seed);th=th0+turns*2*pi*(z-z[0])/(z[-1]-z[0])+.16*np.sin(z*2.3+r.uniform(0,6))+.06*np.sin(z*6.+r.uniform(0,6));th=(th+pi)%(2*pi)-pi;p,n=surface(T0,th,z);p=p+n*.012;k=np.ones(9)/9;p=np.stack([np.convolve(np.pad(p[:,j],4,'edge'),k,'valid') for j in range(3)],1);return p,n,th
VP=[]
for k,(a,t,w) in enumerate(((1.80,-.42,.0085),(.75,-.30,.0065),(1.95,-.17,.005))):
    p,n,th=climb(a,t,160+k);b=np.abs(np.diff(th,prepend=th[0]))>1;c0=0
    for e in list(np.where(b)[0])+[len(p)]:
        if e-c0>8:v,f,u=tube(p[c0:e],w*np.linspace(1.15,.75,e-c0)*(1+.18*np.sin(np.arange(e-c0)*.9)),8);mesh(f'vine{k}_{c0}',v,f,u,np.tile([[.115,.080,.050]],(len(v),1)),M['stem'],link=W_)
        c0=e
    VP.append((p,n,th))
pp=[];ee=[];ss=[];ii=[]
for k,(p,n,th) in enumerate(VP):
    for i in range(6,len(p)-2,(3,4,2)[k]):
        if abs(th[i])>2.3 or r.random()<(.25,.25,.12)[k]:continue
        t=np.array([0,0,1.])*r.uniform(.1,1)+n[i]*r.uniform(.25,1.)+np.cross(n[i],[0,0,1])*r.normal(0,.9);t/=np.linalg.norm(t);u=n[i]+[0,0,.4];u=u-t*(u@t);u/=np.linalg.norm(u);pp.append(p[i]);ee.append(np.stack([t,np.cross(u,t),u],1));ss.append(r.uniform(.65,1.15));ii.append(r.integers(5,9) if r.random()<.84 or p[i][2]<.7 else r.integers(0,5))
put('honeysuckle','honey',np.array(pp),euler(np.array(ee)),np.array(ss),np.array(ii));say('honeysuckle',len(pp))
sys.argv=sys.argv[:1];import importlib.util as iu;src=open(os.path.dirname(os.path.abspath(__file__))+'/parts.py').read();ns=dict(np=np,math=math,M=M,bpy=bpy);exec('from grow import *',ns);exec('def trumpet'+src.split('def trumpet')[1].split("if __name__")[0],ns)
A=VP[0][0][int(np.argmin(np.abs(VP[0][0][:,2]-.98)))];Ff=FLOWER-np.array([0,0,.012]);ns['shoot']('hero_shoot',[A,A+[.20,-.10,.16],[-.34,-.17,1.45],[-.13,-.07,1.425],Ff-[.022,-.004,.055],Ff],rng(162),hd=1,Lf=.066,gap=.105,link=W_,rad=.0021,n=16,start=.10,big=.84);M['honey_hero']=colleaf('honey_hero',trans=.62,rough=.34,wet=.4,warm=(1.10,1.10,.85),v=.02,h=.0,base=(.512,.95,1.22));bpy.data.objects['hero_shoot'].data.materials[0]=M['honey_hero']            # the flower we come from: a little yellower than the others
B_=[A+[.12,-.06,.10]];ns['shoot']('side_shoot',[B_[0],B_[0]+[.22,-.12,.02],B_[0]+[.40,-.18,-.10],B_[0]+[.47,-.20,-.05]],rng(163),hd=1,op=.1,Lf=.05,gap=.07,link=W_,rad=.0017,n=9,start=.08);ns['shoot']('side_shoot2',[A+[.05,-.02,.05],A+[.12,-.12,.32],A+[.24,-.20,.55]],rng(164),hd=0,Lf=.055,gap=.07,link=W_,rad=.0018,start=.08)
for l_ in M['honey'].node_tree.links:                                                                                                                    # all others a little quieter
    if l_.to_socket.name=='Value' and l_.to_node.bl_idname=='ShaderNodeHueSaturation':l_.from_node.inputs[3].default_value=.50;l_.from_node.inputs[4].default_value=.78
# ------------------------------------------------------------------ wisteria: old limbs above the picture, curtains of flowers below them
def curtain(name,P,n,seed,drop=(.25,1.25),w=.05,s=1.,leaves=.55):
    r=rng(seed);c=curve(P,80);v,f,u=tube(c,w*np.linspace(1.,.45,80)*(1+.08*np.sin(np.arange(80)*.5)),10);mesh(name+'_limb',v,f,u,np.tile([[.075,.060,.048]],(len(v),1)),M['stem'],link=W_);A=[];B=[];C=[];D=[];a2=[];b2=[];c2=[];d2=[]
    for k in range(n):
        q=c[r.integers(80)]+[r.normal(0,.12),r.normal(0,.22),0];l=r.uniform(*drop)*(.45+.75*r.random());m=max(6,int(l/.06));e=q+[r.normal(0,.10),r.normal(0,.10),-l];h=curve([q,(q+e)/2+[r.normal(0,.05),r.normal(0,.05),0],e],m);v,f,u=tube(h,np.linspace(.0035,.0012,m),5);mesh(f'{name}_v{k}',v,f,u,np.tile([[.10,.075,.05]],(len(v),1)),M['stem'],link=W_)
        for i in range(1,m):
            if r.random()<.46*(.5+i/m) or i==m-1:A.append(h[i]);B.append([r.normal(0,.16),r.normal(0,.16),r.uniform(0,6.28)]);C.append(s*r.uniform(.75,1.2));D.append(r.integers(6))
            if r.random()<leaves*(1.1-.8*i/m):a2.append(h[i]);b2.append([r.normal(0,.3),r.uniform(-.2,.7),r.uniform(0,6.28)]);c2.append(r.uniform(.8,1.3));d2.append(r.integers(4))
    put(name+'_f','wist',np.array(A),np.array(B),np.array(C),np.array(D));put(name+'_l','wistleaf',np.array(a2),np.array(b2),np.array(c2),np.array(d2));say(name,len(A),len(a2))
curtain('wis1',[(5.0,4.3,3.65),(3.9,3.6,3.70),(2.9,3.2,3.62),(1.7,3.1,3.75)],84,171,(.45,1.65),.055)
curtain('wis2',[(4.7,4.4,3.3),(5.8,3.0,3.5),(6.6,2.0,3.6)],36,172,(.35,1.3),.05)
curtain('wis3',[(-4.4,5.6,4.4),(-3.6,5.2,4.35),(-2.4,5.6,4.5)],26,173,(.35,1.25),.045)
curtain('wis4',[(3.5,12.8,4.9),(4.8,13.,4.8),(6.4,13.2,5.)],44,174,(.5,1.9),.05)
# ------------------------------------------------------------------ fly agarics, one small family
g=np.array([(0,0,1.,4,.10),(.17,.10,.95,0,-.08),(-.13,.12,1.,1,.05),(.085,-.15,1.,2,.12),(-.17,-.09,1.,3,.0)])+[.66,.45,0,0,0];p=ground(g[:,0],g[:,1]);p[:,2]-=.004;put('agarics','agaric',p,np.stack([g[:,4],-g[:,4]*.7,g[:,0]*40],1),g[:,2],g[:,3].astype(int))
r=rng(191);n=420;x=MUSH[0]+r.normal(0,.21,n);y=MUSH[1]-.05+r.normal(0,.20,n);k=np.abs(x-stream(y))>half(y)*1.02;x,y=x[k],y[k];n=len(x);put('mush_moss','moss',ground(x,y)-[0,0,.006],onto(normal(x,y),r.uniform(0,6.28,n)),r.uniform(.35,.75,n),seed=192)
# ------------------------------------------------------------------ the pale gap: far trees standing in the mist, thin dark crowns of young ones along the slope that hides the Tower's foot
def by_px(px,y):d=(np.asarray(px,float)[...,None]-960)/P0.FPX*R_[0]+(402-250)/P0.FPX*R_[1]+R_[2];return EYE[0]+d[...,0]/d[...,1]*(y-EYE[1])
r=rng(201);q=np.array([(1137,58,1.05,1),(1151,83,.95,3),(1169,92,.8,0),(1306,88,1.0,1),(1322,64,.9,3),(1349,78,1.3,0),(1383,56,1.2,1)]);x=by_px(q[:,0],q[:,1]);p=ground(x,q[:,1]);p[:,2]-=.1;put('gap_trunks','far',p,spin(len(q),202,.022),np.stack([q[:,2],q[:,2],0*q[:,2]+1.],1),q[:,3].astype(int))
q=np.array([(1112,54,.62),(1139,70,.82),(1158,86,.50),(1304,84,.55),(1324,72,.85),(1347,60,.90),(1181,90,.30),(1203,93,.21),(1229,91,.26),(1257,92,.21),(1284,89,.36),(1216,80,.14),(1246,76,.15)]);x=by_px(q[:,0],q[:,1]);p=ground(x,q[:,1]);p[:,2]-=.1;put('gap_firs','fir',p,spin(len(q),203,.04),q[:,2],np.arange(len(q))%3)
print('fir height',[round(o.dimensions[2],2) for o in LIB['fir'].objects]);n=170;y=r.uniform(46,94,n);x=by_px(r.uniform(1100,1400,n),y);p=ground(x,y);p[:,2]+=r.uniform(-.35,.25,n);put('gap_bushes','rhodo',p,spin(n,204,.3),r.uniform(.7,1.6,n),seed=205)

# ------------------------------------------------------------------ light
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));S.collection.objects.link(sun);import mathutils;sun.rotation_euler=mathutils.Vector(tuple(-SUN)).to_track_quat('-Z','Y').to_euler();sun.data.energy=1.;sun.data.angle=math.radians(.53);sun.data.color=(1,1,1);sun.lightgroup='sun'
def lamp(name,kind,group,energy,at=None,to=None,size=1.,on=(),blockers=None,ang=.53):
    l=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,l);S.collection.objects.link(o);l.energy=energy;l.color=(1,1,1);o.lightgroup=group
    if kind=='SUN':l.angle=math.radians(ang);o.rotation_euler=sun.rotation_euler
    else:l.shape='DISK';l.size=size;o.location=at;o.rotation_euler=mathutils.Vector(tuple(np.array(to)-np.array(at))).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False
    c=bpy.data.collections.new(name+'_on');[c.objects.link(bpy.data.objects[q]) for q in on if q in bpy.data.objects];o.light_linking.receiver_collection=c
    if blockers is not None:b=bpy.data.collections.new(name+'_by');[b.objects.link(bpy.data.objects[q]) for q in blockers if q in bpy.data.objects];o.light_linking.blocker_collection=b
    return o
VN=[o.name for o in W_.objects if o.name.startswith(('vine','honeysuckle','hero_shoot','side_shoot','root'))]
lamp('open_right','AREA','fill',330.,(.9,3.1,5.6),(4.45,4.5,1.3),2.6,('right','right_seam','right_moss'))                                               # the bright mist and the open sky over the stream, seen by the right-hand trunk
lamp('open_left','AREA','fill',235.,(-5.6,-4.2,5.2),(-1.9,-.3,1.2),2.6,['hero','hero_seam','hero_moss']+VN);lamp('open_mid','AREA','fill',190.,(2.6,3.6,6.2),(.0,8.9,2.6),2.4,('mid','mid_seam','mid_moss'))
lamp('open_mush','AREA','fill',9.,(-.35,-2.1,1.9),(.68,.40,.12),1.1,('agarics','mush_moss')).data.color=(1.05,.95,.70)
lamp('edge','SUN','rim',1.,on=('right','right_seam','right_moss'),blockers=('right','right_moss','sunside','treetops','wis1_l','wis1_f'))                  # the sun's edge on the right-hand trunk: the trees that would keep it off are left out of this one light
lamp('edge_left','SUN','rim',.42,on=['hero','hero_seam','hero_moss'],blockers=('hero','hero_moss','left','sunside','sunside2','treetops','honeysuckle','wis3_l','wis3_f'))      # and, weaker, on the great trunk
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=lambda k,**a:__import__('grow')._new(t,k,a);L=t.links.new;tc=N('TexCoord');mp=N('Mapping');L(tc.outputs['Generated'],mp.inputs[0]);mp.inputs['Rotation'].default_value=(0,0,math.radians(120));e=N('TexEnvironment');e.image=img(SC+'whipple_creek_regional_park_04.hdr');L(mp.outputs[0],e.inputs[0]);bg=N('Background',i_1=1.);L(e.outputs[0],bg.inputs[0]);o=N('OutputWorld');L(bg.outputs[0],o.inputs[0]);w.lightgroup='sky';w.cycles_visibility.camera=False
for g_ in('sun','sky','fill','rim'):VL.lightgroups.add(name=g_)
VL.update();bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all if 0 else None;bpy.ops.wm.save_as_mainfile(filepath=DW+os.environ.get('BLEND','woods.blend'),compress=False);say('saved')
