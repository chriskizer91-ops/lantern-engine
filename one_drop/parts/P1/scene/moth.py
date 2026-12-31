"""the luna moth, put into any Blender scene. build(o) with o: a dict of settings. World, millimetres, as in the finished film picture: x right, y away from the lens, z up, the drop at (0,0,0).
   The flower scene is built as in a mirror and its picture is turned round at the end, so with mirror=True everything here is turned round too."""
import sys,os,math,numpy as np,bpy,mathutils
from bl import mesh as mesh_,Nodes
import limbs as lb
D=os.environ.get('ONEDROP_DATA','/home/user/lantern-engine/one_drop/data')+'/parts/P1/N/moth/';hairX=lambda z:z['X0'][:,None]+z['dX'].astype(np.float32);unit=lambda q:np.asarray(q,float)/np.linalg.norm(q)
CR=(.90,.84,.72);PL_=(.150,.052,.062);PK=(.30,.130,.140)
def build(o):
    g=lambda k,d:type(d)(o.get(k,d));mi=np.array([-1.,1,1]) if o.get('mirror') else np.ones(3);flip=bool(o.get('mirror'));S=bpy.context.scene;whole=bool(o.get('whole'));OBJ=[];SPARK=[];SOLID=[];LEGS=[]
    YAW,ROLL=math.radians(g('yaw',43.)),math.radians(g('roll',18.));E=np.array([g('ex',-6.9),g('ey',-1.2),g('ez',-.1)])                       # E: middle of the near eye
    F0=np.array([math.cos(YAW),-math.sin(YAW),0]);L0=np.array([-math.sin(YAW),-math.cos(YAW),0]);c_,s_=math.cos(ROLL),math.sin(ROLL);RY=np.array([[c_,0,-s_],[0,1,0],[s_,0,c_]]);MR=RY@np.stack([F0,L0,[0,0,1.]],1);EYE=np.array([.05,1.42,0.]);T0=E-MR@EYE
    # turned about the up axis last, so that roll lifts the head in the moth's own upright plane
    MR=np.stack([F0,L0,[0,0,1.]],1)@np.array([[c_,0,-s_],[0,1,0],[s_,0,c_]]) if o.get('own_roll') else MR;T0=E-MR@EYE
    put=lambda X:(np.asarray(X)@MR.T.astype(np.float32)+T0.astype(np.float32))
    def mesh(name,m,mat,**k):
        m=dict(m);m['v']=(np.asarray(m['v'],np.float32)*mi.astype(np.float32));m['f']=np.asarray(m['f'])[:,::-1] if flip else m['f']
        if 'ax' in m:m['ax']=np.asarray(m['ax'])*mi
        if m.pop('solid',True):q=np.asarray(m['f']);SOLID.append((m['v'],q))
        ob=mesh_(name,m,mat,**k);OBJ.append(ob);return ob
    def hairs(name,X,R,C,mat):
        N,K=X.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([K]*N);cu.attributes['position'].data.foreach_set('vector',(X*mi).astype(np.float32).ravel());r=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',np.asarray(R,np.float32).ravel())
        t=cu.attributes.new('col','FLOAT_VECTOR','POINT');t.data.foreach_set('vector',np.asarray(C,np.float32).ravel());ob=bpy.data.objects.new(name,cu);cu.materials.append(mat);S.collection.objects.link(ob);OBJ.append(ob);return ob
    def fur(name,through=.45,shine=.05,rough=.35,warm=(1.,.985,.965)):
        """a hollow scale-hair: scatters light, lets a good part through, a thin shine"""
        n=Nodes(name);c=n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector'];d=n.node('ShaderNodeBsdfDiffuse',{'Color':c});tc=n.mix(1.,c,(*warm,1),'MULTIPLY');t=n.node('ShaderNodeBsdfTranslucent',{'Color':tc});gl=n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':rough});m=n.node('ShaderNodeMixShader',[through,d,t]);n.out(n.node('ShaderNodeMixShader',[shine,m,gl]));return n.mat
    FUR=fur('fur',.55,.05,.35)
    z=np.load(D+'wool.npz');th=g('thin',1);hairs('wool',put(hairX(z)[::th]),z['R'][::th]*(th**.5),z['C'][::th],FUR)
    z=np.load(D+'skin.npz');n=Nodes('skin');n.out(n.node('ShaderNodeBsdfDiffuse',{'Color':n.node('ShaderNodeAttribute',attribute_name='col').outputs['Vector']}));mesh('skin',dict(v=put(z['v']),f=z['f'],col=z['col']),n.mat)
    z=np.load(D+'small.npz');hairs('loose',put(z['X']),z['R'],z['C'],FUR)
    def water(name,r):n=Nodes(name);n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',n.node('ShaderNodeLightPath').outputs['Is Shadow Ray'],.85),n.node('ShaderNodeBsdfGlass',{'Color':(1,1,1,1),'Roughness':r,'IOR':1.333}),n.node('ShaderNodeBsdfTransparent',{'Color':(1,1,1,1)})]));return n.mat
    WATER=water('mothdew',.0)
    def balls(name,P,R,mat,nu=18,nv=11):
        t=np.linspace(0,np.pi,nv);p=np.linspace(0,2*np.pi,nu,endpoint=False);u=np.stack([np.sin(t)[:,None]*np.cos(p),np.sin(t)[:,None]*np.sin(p),np.repeat(np.cos(t)[:,None],nu,1)],-1).reshape(-1,3);i=np.arange(nu*nv).reshape(nv,nu);j=np.roll(i,-1,1);f=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4);SPARK.append(np.concatenate([P*mi,R[:,None],np.zeros((len(P),2)),np.ones((len(P),1)),-np.ones((len(P),1))],1));return mesh(name,dict(v=(P[:,None]+u*R[:,None,None]).reshape(-1,3),f=np.concatenate([f+k*len(u) for k in range(len(P))]),solid=False),mat)
    if g('dew',1):balls('mothdew',put(z['P'].astype(np.float32)),z['Q'],WATER)
    # ---------------------------------------------------------------- the eye: near black, with an ember of single glowing lenses in it
    n=Nodes('eye');ax=n.node('ShaderNodeAttribute',attribute_name='ax').outputs['Vector'];rnd=n.attr('rnd');rr=n.attr('rr');geo=n.node('ShaderNodeNewGeometry');inc=geo.outputs['Incoming'];gx,gz=g('gx',.10)*mi[0],g('gz',-.16)
    lean=n.v('NORMALIZE',n.v('ADD',inc,(gx,0.,gz)));ang=n.m('DEGREES',n.m('ARCCOSINE',n.m('MINIMUM',n.v('DOT_PRODUCT',ax,lean),.99999)));r1=n.m('FRACT',n.m('MULTIPLY',rnd,37.7));r2=n.m('FRACT',n.m('MULTIPLY',rnd,91.3))
    wob=n.m('SUBTRACT',n.noise(ax,1.5,2),.5);wo2=n.m('SUBTRACT',n.noise(ax,5.,2),.5);q=n.m('DIVIDE',n.m('ADD',ang,n.m('ADD',n.m('MULTIPLY',wob,g('wob',34.)),n.m('MULTIPLY',wo2,g('wob2',16.)))),g('disk',41.))                       # 0 in the middle, 1 where the last lenses still glow
    chance=n.smooth(q,1.22,.18,0.,1.04);lit=n.smooth(n.m('SUBTRACT',chance,r1),-.05,.12);fall=n.m('ADD',.10,n.m('MULTIPLY',.90,n.smooth(q,1.10,.0)));each=n.m('ADD',.35,n.m('MULTIPLY',n.m('POWER',r2,1.6),1.35));lens=n.smooth(rr,1.,.30,.04,1.)
    amount=n.m('MULTIPLY',n.m('MULTIPLY',lit,fall),n.m('MULTIPLY',each,lens));c=n.ramp(q,[(.0,(1.,.50,.105)),(.35,(1.,.40,.060)),(.70,(.88,.20,.025)),(1.,(.60,.075,.012))]);em=n.node('ShaderNodeEmission',{'Color':c,'Strength':n.m('MULTIPLY',amount,g('glow',.30))});n.mat.cycles.emission_sampling='NONE'
    dark=n.node('ShaderNodeBsdfDiffuse',{'Color':(.0060,.0030,.0085,1)});dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',inc,geo.outputs['Normal']));fr=n.m('ADD',.045,n.m('MULTIPLY',.95,n.m('POWER',n.m('SUBTRACT',1.,dt),5.)));sharp=n.node('ShaderNodeBsdfGlossy',{'Color':(.97,.93,1.,1),'Roughness':g('er',.045)});soft=n.node('ShaderNodeBsdfGlossy',{'Color':(.62,.50,1.,1),'Roughness':.42})
    b=n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,g('shine',2.1)),n.node('ShaderNodeMixShader',[g('haze',.030),dark,soft]),sharp]);n.out(n.node('ShaderNodeAddShader',[b,em]));z=np.load(D+'eye.npz')
    for side in(1,-1):
        v=(z['v']+EYE)*np.array([1,side,1]);a=z['ax']*np.array([1,side,1]);f=z['f'] if side<0 else z['f'][:,::-1];mesh('eye',dict(v=put(v.astype(np.float32)),f=f,ax=(a@MR.T),rnd=z['rnd'],rr=z['rr']),n.mat)
    # ---------------------------------------------------------------- feelers
    n=Nodes('horn');obj=n.node('ShaderNodeTexCoord').outputs['Object'];k=n.noise(obj,3.,3);c=n.mix(k,(.80,.60,.18,1),(.90,.76,.34,1));sg=n.attr('seg');c=n.mix(n.m('MULTIPLY',n.m('MAXIMUM',sg,0.),.75),c,(.42,.20,.05,1));c=n.mix(n.m('MULTIPLY',n.m('MAXIMUM',n.m('MULTIPLY',sg,-1.),0.),.5),c,(.62,.36,.10,1));gl=n.node('ShaderNodeBsdfGlossy',{'Roughness':.38});fr=n.node('ShaderNodeFresnel',{'IOR':1.5}).outputs[0];n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,.4),n.node('ShaderNodeMixShader',[.60,n.node('ShaderNodeBsdfDiffuse',{'Color':c}),n.node('ShaderNodeBsdfTranslucent',{'Color':(.93,.70,.24,1)})]),gl]));HORN=n.mat;FLUFF=fur('fluff',.6,.05,.3,(1.,.9,.7))
    for sd in(1,-1):
        m,(hx,hr),ax_=lb.feeler(sd,np.random.default_rng(40+sd),comb=g('comb',.70));mesh('feeler',dict(v=put(m['v']),f=m['f'],seg=m['seg'],solid=False),HORN);x_,r2_,c2_=lb.scales(np.random.default_rng(50+sd),ax_[0],ax_[4]*.96,1500,.10,16,5,lambda u,a,rng:np.array([.90,.80,.50])*np.exp(rng.normal(0,.12,(len(u),1))),ends=(.0,.8));hairs('feelerscales',put(x_.astype(np.float32)),r2_,c2_,FUR)
        if g('dew',1):k=np.random.default_rng(3).random(len(m['dew'][0]))<g('hornd',.45);balls('mothdew',put(m['dew'][0][k].astype(np.float32)),m['dew'][1][k].astype(np.float32)*.85,WATER)
        hairs('feelerhair',put(hx),hr,np.broadcast_to(np.array([.92,.78,.42]),hx.shape),FLUFF)
    # ---------------------------------------------------------------- legs
    LEGF=fur('legf',.35,.10,.34);n=Nodes('shell');n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':(.05,.014,.014,1),'Roughness':.4}));SHELL=n.mat
    def leg(rng,pts,r,dens=1.6,L=.36):
        """pts: joints in the world (hip, knee, ankle, toes …), r: half width at each. cream towards the hip, plum outside; hairs get shorter and the foot thinner towards its end"""
        P=[np.array(q,float) for q in pts];h,k_,an=P[0],P[1],P[2];u1=unit(k_-h);u2=unit(an-k_);A_,B_=k_-u1*.55,k_+u2*.60;C=np.concatenate([h+(A_-h)*np.linspace(0,1,26)[:-1,None],lb.bez([A_,k_+(u1-u2)*.10,B_],15)[:-1],B_+(an-B_)*np.linspace(0,1,34)[:,None]]);C=C+np.cross(u2,unit(np.cross(u2,[0,0,1])))[None]*(np.sin(np.linspace(0,1,len(C))*np.pi*3)*.05)[:,None]
        sl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);kn=np.linalg.norm(A_-h)+.5;w=np.interp(sl,[0,kn*.6,kn-.35,kn+.05,kn+.7,kn+(sl[-1]-kn)*.6,sl[-1]-.25,sl[-1]],[r[0],r[0]*.98,r[1]*1.0,r[1]*1.08,r[1]*.92,r[2]*1.18,r[2]*1.05,r[2]*.8]);kn/=sl[-1]
        LEGS.append(dict(P=P,i=len(OBJ)))
        def dress(C,w,tone,n,L):
            v,f,_=lb.tube(C,w,w*.9,16);mesh('leg',dict(v=v,f=f),SHELL)
            for N_,l,wd,li in((n,L,18,7),(n//26,L*1.35,11,26)):X,R,c=lb.scales(rng,C,w,N_,l,wd,li,tone);hairs('leghair',X,R,c,LEGF)
        def tone(u,a,rng):
            inn=lb.ss(-.2,.5,np.sin(a-1.9)+rng.normal(0,.2,len(a)))[:,None];cream=inn*lb.ss(kn*.60,kn*.18,u+rng.normal(0,.025,len(a)))[:,None];cap=(np.exp(-((u-kn)/.05)**2))[:,None];c=np.array(PL_)*(1-cream)+np.array(CR)*cream;c=c*(1-cap*.45);pal=lb.ss(kn+.1,1.,u)[:,None]*.35;c=c*(1-pal)+np.array(PK)*pal;return c*np.exp(rng.normal(0,.36,(len(a),1)))
        dress(C,w,tone,int(2*np.pi*w.mean()*sl[-1]*1700*dens),L);m_=len(P)-1
        for i in range(2,m_):
            p,q=P[i],P[i+1];d=q-p;l=np.linalg.norm(d);C=p+d*np.linspace(-.03,1.0,12)[:,None];C[:,2]+=np.sin(np.linspace(0,np.pi,12))*.05*l;s=np.linspace(0,1,12);w=np.interp(s,[0,.15,.8,1],[.72,.92,1.12,.9])*np.interp(s,[0,1],[r[i],r[i+1]])*(.78 if i==2 else 1.)
            def tone2(u,a,rng):ring=lb.ss(.80,.98,u+rng.normal(0,.03,len(u)))[:,None]*.5;c=np.array(PL_)*(1-ring)+np.array([.50,.33,.27])*ring;return c*np.exp(rng.normal(0,.34,(len(a),1)))
            dress(C,w,tone2,int(2*np.pi*w.mean()*l*1700*dens),min(.24,l*.36)*float(np.interp(i,[2,m_],[1.,.55])))
            e_=C[-1];X=np.stack([np.stack([e_+unit(rng.normal(0,1,3)*[1,.6,1]-[0,0,.6])*w[-1]*.7+(unit(d)*.6+unit(rng.normal(0,1,3)-[0,0,1.])*.8)*t*.18 for t in np.linspace(0,1,4)]) for _ in range(4)]);X=X[:,:1]+(X[:,-1:]-X[:,:1])*np.linspace(0,1,4)[None,:,None];hairs('spur',X,np.repeat(np.array([[.014,.012,.009,.002]]),4,0),np.full(X.shape,.03),LEGF)
        d=unit(P[-1]-P[-2]);sd=unit(np.cross(d,[0,0,1.]));[mesh('claw',dict(zip('vf',lb.tube(lb.bez([P[-1],P[-1]+d*.22+sd*s*.10,P[-1]+d*.36+sd*s*.16-np.array([0,0,.16])],9),np.linspace(.045,.008,9),np.linspace(.045,.008,9),6)[:2])),SHELL) for s in(1,-1)]
    e=lambda x,y,z:E+np.array([x,y,z]);M2=lambda f,l,d:(MR@np.array([f,l,d])+T0);R_=[.50,.37,.265,.225,.20,.175,.155,.135]
    foot=lambda an,ft,n_=5:[an+(ft-an)*t+np.array([0,0,.25*math.sin(t*3.1)]) for t in np.linspace(0,1,n_+1)]
    if g('legs',1):
        dz=g('legz',-1.55);r_=np.random.default_rng(77);leg(r_,[e(-4.2,-1.6,-6.0),e(-1.95,-3.0,-2.0+dz),e(2.7,-2.75,-3.0+dz),e(4.4,-2.55,-3.08+dz),e(5.8,-2.35,-2.95+dz),e(7.0,-2.15,-2.80+dz),e(8.3,-1.95,-2.72+dz),e(10.0,-1.8,-2.75+dz)],R_)
    if whole:
        r_=np.random.default_rng(78)
        for hip,knee,ankle,ft in((M2(-4.6,3.2,-6.8),np.array([-6.2,-4.6,-8.6]),np.array([-.6,-4.4,-8.3]),np.array([4.0,-3.2,-6.6])),(M2(-7.0,3.0,-7.2),np.array([-9.6,-4.0,-13.5]),np.array([-3.6,-3.6,-14.5]),np.array([2.2,-1.5,-13.2])),(M2(-2.6,-1.6,-6.2),np.array([-3.6,.6,-4.6]),np.array([.4,.9,-3.6]),np.array([4.2,-1.2,-1.6])),(M2(-4.4,-2.6,-6.6),np.array([-4.2,1.2,-8.8]),np.array([1.0,.2,-7.6]),np.array([4.3,-1.6,-3.6]))):leg(r_,[hip,knee]+foot(ankle,ft),R_)
        q=np.load(D+'abdomen.npz');n=Nodes('belly');n.out(n.node('ShaderNodeBsdfDiffuse',{'Color':(.5,.46,.38,1)}));mesh('belly',dict(v=put(q['v']),f=q['f']),n.mat);tb=g('thinb',1);hairs('bellywool',put(hairX(q)[::tb]),q['R'][::tb]*tb**.5,q['C'][::tb],FUR)
    if whole or g('wings',0):
        Z=np.load(D+'wings.npz');rw=np.random.default_rng(31)
        def wingskin(k):
            """a thin sheet of scales: powder scatters light on both sides and lets green light through; where scales are gone, and in the window of the eye spot, it is bare clear skin"""
            n=Nodes('wing'+k);uv=n.node('ShaderNodeUVMap').outputs[0];im=n.image(D+k+'.png',uv,interp='Cubic');c,cover=im.outputs[0],im.outputs[1];sp=n.node('ShaderNodeSeparateColor',[n.image(D+k+'_v.png',uv,interp='Cubic')]);v,thin,pw=sp.outputs[0],sp.outputs[1],sp.outputs[2]
            b=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('ADD',n.m('MULTIPLY',v,.10),n.m('MULTIPLY',pw,.030))});lit=n.mix(1.,c,(g('wr',1.),)*3+(1,),'MULTIPLY');thr=n.mix(1.,n.node('ShaderNodeGamma',[c,1.15]).outputs[0],(.92*g('wt',1.2),1.*g('wt',1.2),.60*g('wt',1.2),1),'MULTIPLY');thr=n.mix(n.m('MULTIPLY',v,.55),thr,(.27,.29,.12,1));thr=n.mix(1.,thr,n.ramp(pw,[(.30,(.72,.72,.72)),(.70,(1.1,1.1,1.1))]),'MULTIPLY')
            body=n.node('ShaderNodeMixShader',[g('wm',.46),n.node('ShaderNodeBsdfDiffuse',{'Color':lit,'Normal':b,'Roughness':.6}),n.node('ShaderNodeBsdfTranslucent',{'Color':thr,'Normal':b})]);sh=n.node('ShaderNodeMixShader',[.035,body,n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.55,'Normal':b})])
            bare=n.node('ShaderNodeMixShader',[.10,n.node('ShaderNodeBsdfTransparent',{'Color':(.84,.86,.80,1)}),n.node('ShaderNodeBsdfGlossy',{'Roughness':.22,'Normal':b})]);sh=n.node('ShaderNodeMixShader',[thin,sh,bare]);n.out(n.node('ShaderNodeMixShader',[cover,n.node('ShaderNodeBsdfTransparent',{'Color':(1,1,1,1)}),sh]));return n.mat
        import cv2
        for k in('fore','hind'):
            wm=wingskin(k);px=cv2.imread(D+k+'.png',-1).astype(np.float32)/255
            for sd in(1,-1):
                q=lambda x:Z[f'{k}{sd}_{x}'];V_,F_=q('v'),q('f');mesh('wing',dict(v=put(V_),f=F_,uv=q('uv')),wm);A3=V_[F_];nr=np.cross(A3[:,1]-A3[:,0],A3[:,2]-A3[:,0]);ar=np.linalg.norm(nr,axis=1);nr/=ar[:,None];rr_=q('r')[F_].mean(1);uvc=q('uv')[F_].mean(1);col=px[np.clip(((1-uvc[:,1])*px.shape[0]).astype(int),0,px.shape[0]-1),np.clip((uvc[:,0]*px.shape[1]).astype(int),0,px.shape[1]-1)]
                # long silk near the root and along the body, both sides
                Pc=q('P')[F_].mean(1);inner=np.exp(-((Pc[:,0]+9)/3.2)**2)*(Pc[:,1]>-24)*.5 if k=='hind' else 0;N_=26000;pw=ar*(np.exp(-(rr_/8.5)**2)+.10*np.exp(-(rr_/18)**2)+inner);kk=rw.choice(len(F_),N_,p=pw/pw.sum());w_=rw.dirichlet((1,1,1),N_);p_=(A3[kk]*w_[...,None]).sum(1);sg=np.where(rw.random(N_)<.65,1,-1)[:,None]*nr[kk]*(1 if sd>0 else 1);away=p_-V_[q('r').argmin()]+np.array([.8,0,.5]);away/=np.linalg.norm(away,axis=1)[:,None];s_=np.linspace(0,1,7)
                L_=(2.6*np.exp(-(rr_[kk]/10.)**2)+.7)*rw.lognormal(0,.35,N_);dr=away+sg*(.10+.30*np.exp(-(rr_[kk]/7.)**2))[:,None]+rw.normal(0,.13,(N_,3));dr/=np.linalg.norm(dr,axis=1)[:,None];X=p_[:,None]+dr[:,None]*(s_[None]*L_[:,None])[...,None]-sg[:,None]*(.12*s_[None]**2*L_[:,None])[...,None]+(np.array([0,0,-.10])*(s_[None,:,None]**2)*L_[:,None,None])
                kc=np.clip(rr_[kk]/16,0,1)[:,None];gm=(np.array([.93,.93,.89])*(1-kc)+(col[kk][:,2::-1]*1.12+.05)*kc)*rw.uniform(.86,1.06,(N_,1));Xw=put(X.astype(np.float32));kw=Xw[:,-1,0]<-6.4;hairs('winghair',Xw[kw],np.repeat((6.5e-3*np.interp(s_,[0,.5,1],[.7,1,.15]))[None],kw.sum(),0),np.repeat(gm[kw][:,None],7,1),FUR)      # P1: none that sticks out in front of the face
                # the fringe: short pale scales standing out along the rim
                O=900;rim=V_[:O];t=np.roll(rim,-3,0)-np.roll(rim,3,0);t/=np.linalg.norm(t,axis=1)[:,None];mid_=rim*0;import scipy.spatial as sp;tr=sp.cKDTree(V_[O:]);_,j=tr.query(rim);out=rim-V_[O:][j];out-=t*(out*t).sum(1)[:,None];out/=np.linalg.norm(out,axis=1)[:,None]+1e-9;Nf=20000;u=rw.random(Nf)*O;i0=u.astype(int);fr=(u-i0)[:,None];base=rim[i0]*(1-fr)+rim[(i0+1)%O]*fr;Po=q('P')[:O][i0];keep=(~((Po[:,1]>-1.) & (Po[:,0]>3))) if k=='fore' else np.ones(Nf,bool);uv0=q('uv')[:O][i0];ok=px[np.clip(((1-uv0[:,1])*px.shape[0]).astype(int),0,px.shape[0]-1),np.clip((uv0[:,0]*px.shape[1]).astype(int),0,px.shape[1]-1),3]>-.1
                keep&=ok;keep&=rw.random(Nf)<np.clip(.90+.35*np.sin(u*.21+rw.random()*6)*np.sin(u*.077),0,1);base,i1=base[keep],i0[keep];n_=len(base);d_=out[i1]+t[i1]*rw.normal(.15,.35,(n_,1))+rw.normal(0,.16,(n_,3));d_/=np.linalg.norm(d_,axis=1)[:,None];s5=np.linspace(0,1,4);L5=rw.lognormal(math.log(.30),.30,n_);X=base[:,None]-d_[:,None]*.12+d_[:,None]*(s5[None]*L5[:,None])[...,None];yc=np.array([.88,.84,.66])*rw.uniform(.8,1.08,(n_,1));hairs('fringe',put(X.astype(np.float32)),np.repeat((9e-3*np.array([.7,1.,.9,.2]))[None],n_,0),np.repeat(yc[:,None],4,1),FUR)
    if g('sheen',1.)>0:                                                                                                # P1: a patch of pale morning sky between the leaves, mirrored only in the eyes, on their upper left: every lens shows its own small piece of it
        ce=bpy.data.collections.new('eyes');[ce.objects.link(ob) for ob in OBJ if ob.name.split('.')[0]=='eye']
        for nn,size,en in(((-.42,-.78,.47),9.,1.),((-.20,-.93,.31),22.,.16)):                                          # nn: where on the ball (film axes); size in degrees
            nn=unit(nn);v_=np.array([0,-1.,.05]);l_=unit(2*(nn@v_)*nn-v_);D_=900.;ls=bpy.data.lights.new('sheen','AREA');ls.shape='DISK';ls.size=2*D_*math.tan(math.radians(size)/2);ls.energy=g('sheen',1.4)*en*2.0e5*(size/9.)**2;ls.color=(.72,.84,1.);ob=bpy.data.objects.new('sheen',ls);ob.location=((E+l_*D_)*mi).tolist();ob.rotation_euler=mathutils.Vector((l_*mi).tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(ob);ob.visible_camera=False;ob.visible_transmission=False;ob.visible_diffuse=False;ob.light_linking.receiver_collection=ce
    # ---------------------------------------------------------------- the photographer's card: soft light from the lens side that falls on the moth only
    if g('card',1.)>0:
        col=bpy.data.collections.new('moth');[col.objects.link(ob) for ob in OBJ];l=bpy.data.lights.new('card','AREA');l.shape='DISK';l.size=420.;l.energy=g('card',1.)*1e6;l.color=(.80,.82,1.);l.use_shadow=True;ob=bpy.data.objects.new('card',l);at=np.array([g('cx',-60.),-430.,g('cz',160.)])*mi;ob.location=at.tolist();ob.rotation_euler=mathutils.Vector((at-E*mi).tolist()).to_track_quat('Z','Y').to_euler();S.collection.objects.link(ob);ob.visible_glossy=False;ob.visible_transmission=False;ob.visible_camera=False;ob.light_linking.receiver_collection=col
        if g('moresun',.35)>0 and 'sun' in bpy.data.objects:                                                             # a third more sun on the moth than on the flower
            so=bpy.data.objects['sun'];l2=so.data.copy();l2.energy=so.data.energy*g('moresun',.35);l2.cycles.is_caustics_light=False;s2=bpy.data.objects.new('mothsun',l2);s2.rotation_euler=so.rotation_euler;S.collection.objects.link(s2);s2.visible_glossy=False;s2.visible_transmission=False;s2.light_linking.receiver_collection=col
    return dict(E=E,MR=MR,T0=T0,put=put,obj=OBJ,legs=LEGS,spark=np.concatenate(SPARK) if SPARK else np.zeros((0,8)),solid=SOLID)
