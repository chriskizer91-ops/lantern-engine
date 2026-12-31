"""what is far behind the flower: the moth, sun glints, other flowers of the same vine"""
import numpy as np,math,cv2,os
def glints():
    """sunlit wet leaves far off: place, radius, colour, brightness"""
    r=np.random.default_rng(31);o=[]
    for x,z,d,k,q in((.262,.030,2600,9.,6.),(-.232,.046,2300,4.,5.),(.52,.05,3000,7.,6.),(-.45,.02,2600,6.,6.),(.175,-.022,520,14.,1.8),(.232,-.050,360,9.,2.),(-.19,-.052,460,10.,1.8),(.118,-.060,900,8.,2.2),(.142,.078,700,7.,2.6)):
        o.append((np.array([x*d,d,z*d-.052*d]),q*r.uniform(.8,1.2)*d/2000,(1.,r.uniform(.52,.62),r.uniform(.08,.15)),k))        # some on far trees, some on twigs close behind the flower: near ones make small round lights
    return o
def sprig(sun):
    """where the leaves stand that shade the old trumpet: place, turn, size"""
    unit=lambda a:np.asarray(a,float)/np.linalg.norm(a);e=unit([-.6,.8,-.09]);e=unit(e-sun*(e@sun));f=np.cross(sun,e);o=[]
    for a_,b_,z_,sc,ro in((3.5,1.,0.,.80,.35),(24.,-14.,14.,.72,1.3),(20.,22.,-12.,.7,-.7)):X=e*math.cos(ro)+f*math.sin(ro);o.append((np.array([-7.,21.,0.])+sun*(400+z_)+e*a_+f*b_,np.stack([X,np.cross(sun,X),sun],1),sc))
    return o
def build(g):
    bpy,D,M,mesh,Nodes,G,unit,p,camera=[g[k] for k in('bpy','D','M','mesh','Nodes','G','unit','p','camera')];rng=np.random.default_rng(12)
    # a luna moth, wings 10 cm across, in the air 0.8 m behind the flower, back and both tails towards us
    S=8;I=np.zeros((90*S,60*S,3),np.float32);q=lambda P:((np.array(P,float)+[2,82-0])*S).astype(np.int32)
    fw=[(1,1),(18,11),(34,18),(47,20),(50,17),(47,9),(45,1),(40,-4),(26,-7),(8,-5),(1,-3)];hw=[(1,-2),(20,-5),(34,-8),(38,-17),(34,-27),(26,-33),(21,-42),(19,-54),(22,-66),(27,-74),(24,-78),(17,-75),(12,-64),(10,-50),(9,-37),(6,-24),(2,-11)]
    from scipy.interpolate import splprep,splev
    def sm(P,k=160):t,_=splprep(np.array(P+[P[0]],float).T,s=3,per=1);return np.stack(splev(np.linspace(0,1,k,endpoint=False),t),1)
    parts=[]
    for side in(1,-1):
        for j,(P,flap,yaw) in enumerate(((fw,13,7),(hw,9,-3))):
            o=sm(P);c=o.mean(0);t=np.linspace(0,1,12);v2=c+t[:,None,None]*(o-c);x,y=v2[...,0],v2[...,1];a=math.radians(flap);cy,sy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));x,y=x*cy-y*sy,x*sy+y*cy;z=x*math.sin(a)+.004*x*x-.3*j+.0025*np.minimum(y+30,0)**2;xx=x*math.cos(a)*side
            col=np.ones(x.shape+(3,))*[.66,.86,.52];X,Y=v2[...,0],v2[...,1];e=np.exp(-((X-(27 if j==0 else 21))**2+(Y-(6 if j==0 else -16))**2)/5.)[...,None];col=col*(1-e)+e*np.array([.55,.18,.05])
            if j==0:k=(np.clip((Y-(.40*X-.5))/2.5,0,1)*np.clip((t[:,None]-.72)/.12,0,1))[...,None];col=col*(1-k)+k*np.array([.20,.03,.08])
            r=(t[:,None]>.93)[...,None]*.5;col=col*(1-r)+r*np.array([.62,.66,.30])
            parts.append(dict(v=np.stack([xx,y,z],-1).reshape(-1,3),f=p.grid_faces(12,160,wrap=True),col=col.reshape(-1,3)))
    s=np.linspace(-1,1,20);C=np.stack([0*s,-7+13*s,-1+0*s],1);b,_=p.tube_along(C,3.6*np.sqrt(np.clip(1-s**2,0,1))+.02,16,False);parts.append(dict(v=b['v'],f=b['f'],col=np.ones((len(b['v']),3))*[.80,.78,.66]))
    m=p.merge(parts);n=Nodes('moth');c=n.node('ShaderNodeAttribute',attribute_name='col').outputs['Color'];n.out(n.node('ShaderNodeMixShader',[.55,n.node('ShaderNodeBsdfDiffuse',{'Color':c}),n.node('ShaderNodeBsdfTranslucent',{'Color':c})]))
    at=np.array([143.,800.,43.]);y=unit([-.30,-.12,.94]);z=unit([-.16,-.97,-.18]);R=p.basis(z,y)*1.05;g['MOTH']=at;moth_haze=None;mesh('moth',p.moved(m,R,at),n.mat)
    # other shoots of the same vine and the undergrowth: real leaves, far out of focus, some in the sun and most in the shade
    P=g['P'];L=[P['leaf'][1],P['leaf'][2]];base=[(q[1]['v'].mean(0),q[1]) for q in L];M4=g['mathutils'].Matrix;shade=[]
    def misty(n,sh,near=4200.,col=(.080,.070,.098,1)):                                                                 # far things sink into the morning haze
        lp=n.node('ShaderNodeLightPath');h=n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('MULTIPLY',lp.outputs['Ray Length'],-1./near)));h=n.m('MULTIPLY',h,n.m('SUBTRACT',1.,lp.outputs['Is Diffuse Ray']));e=n.node('ShaderNodeEmission',{'Color':col,'Strength':1.});n.mat.cycles.emission_sampling='NONE';n.out(n.node('ShaderNodeMixShader',[h,sh,e]));return n.mat
    g['misty']=misty
    for k,(a_,b_) in enumerate(((1.,.60),(.7,.30),(.4,.12),(.8,.45))):
        n=Nodes(f'far{k}');shade.append(misty(n,n.node('ShaderNodeAddShader',[n.node('ShaderNodeBsdfDiffuse',{'Color':(.050*a_,.095*a_,.045*a_,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':((.20,.27,.045,1) if k!=3 else (.34,.25,.045,1)) and tuple(np.array((.20,.27,.045) if k!=3 else (.33,.24,.04))*b_)+(1,)})])))
    me=[]
    for k in range(4):
        for c,m in base:o=mesh('farleaf',dict(v=m['v']-c,f=m['f']),shade[k]);o.hide_render=True;me.append(o.data)
    def inst(d,at,R,s=1.):o=bpy.data.objects.new('far',d);X=np.eye(4);X[:3,:3]=R*s;X[:3,3]=at;o.matrix_world=M4(X.tolist());bpy.context.scene.collection.objects.link(o);return o
    def turn():q=rng.normal(0,1,4);q/=np.linalg.norm(q);w_,x,y,z=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w_),2*(x*z+y*w_)],[2*(x*y+z*w_),1-2*(x*x+z*z),2*(y*z-x*w_)],[2*(x*z-y*w_),2*(y*z+x*w_),1-2*(x*x+y*y)]])
    for b in range(g.get('SHRUBS',20)):                                                                                               # undergrowth: loose shrubs, their tops in the low sun, their hearts dark
        d=math.exp(rng.uniform(math.log(800),math.log(4600)));u=rng.uniform(-1.1,1.1) if b>9 else (-.55+1.1*(b+rng.random())/10);rad=np.array([rng.uniform(150,330),rng.uniform(120,260),rng.uniform(90,200)])*(1+d/6000)
        top=-.045-abs(rng.normal(0,.05))-.06*max(0,.12-abs(u))/.12;c=np.array([u*d,d,top*d-rad[2]])
        for j in range(int(rng.uniform(34,60))):
            q=rng.normal(0,1,3);q=q/np.linalg.norm(q)*rng.random()**.28;q[2]=abs(q[2])*1.0-.15;hi=q[2]>.45;inst(me[int(rng.choice(4,p=[.20,.38,.26,.16] if hi else [.02,.20,.74,.04]))*2+int(rng.integers(2))],c+q*rad,turn(),rng.uniform(.7,1.5))
    # a small shoot of the same vine, 40 cm nearer the sun and just outside the wide picture: its leaves throw a soft shade on the old trumpet at the back, so that it does not outshine the drop
    if g.get('SHADE',1):
        for X,R,sc in sprig(G.SUN):inst(me[2],X,R,sc)
    for b in range(5):                                                                                                # a few twigs hanging in from the sides
        d=math.exp(rng.uniform(math.log(700),math.log(2400)));u=rng.choice([-1,1])*rng.uniform(.24,.6);c=np.array([u*d,d,rng.uniform(-.02,.17)*d]);dr=unit(rng.normal(0,1,3)+[-2*np.sign(u),0,-.5])
        for j in range(rng.integers(5,11)):inst(me[int(rng.choice(4,p=[.15,.35,.40,.10]))*2+int(rng.integers(2))],c+dr*j*26+rng.normal(0,14,3),turn(),rng.uniform(.7,1.2))
    for at,yaw,s_ in((np.array([-300.,760.,-70.]),40,.95),(np.array([452.,1230.,62.]),-30,1.)):
        a_=math.radians(yaw);R=np.array([[math.cos(a_),-math.sin(a_),0],[math.sin(a_),math.cos(a_),0],[0,0,1.]])
        for o in [q for q in bpy.context.scene.collection.objects if q.name.startswith(('corolla','thread','bud','disc'))]:
            if o.name.startswith('far'):continue
            k=o.copy();k.name='farflower';X=np.eye(4);X[:3,:3]=R*s_;X[:3,3]=at;k.matrix_world=M4(X.tolist());bpy.context.scene.collection.objects.link(k)
    # drops and wet leaves far off that catch the sun: small very bright gold points; the lens makes round lights of them
    for i,(q,r,col,k) in enumerate(glints()):
        n=Nodes(f'glint{i}');n.out(n.node('ShaderNodeEmission',{'Color':(*col,1),'Strength':k}));a=np.linspace(0,np.pi,17);b,_=p.tube_along(np.stack([0*a,0*a,-np.cos(a)*r],1),r*np.sin(a)+1e-3,24,False,up=(1,0,0));o=mesh('glint',p.moved(b,np.eye(3),q),n.mat);o.visible_diffuse=False;o.visible_shadow=False;o.visible_camera=False;n.mat.cycles.emission_sampling='NONE'                # seen here only through the drop: glints.py draws them as the lens sees them
