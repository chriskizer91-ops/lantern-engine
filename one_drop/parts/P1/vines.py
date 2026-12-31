# run inside flora.py. what joins the flower of still 02 to the wood of still 03: the dead stem it climbs goes on upwards out of the picture, where it hangs from the trees, and the vine comes from the great trunk, with leaves of every age
from scipy.interpolate import splprep,splev
_l=np.load(FD+'/lines.npz');tw=_l['twig'];VINE=_l['vine']+OFF
twigm=bpy.data.materials['twig'];vinem=bpy.data.materials['vine'];FADE=[]
for m in(twigm,vinem):                                                                                                                  # far away the twig is thinner than a pixel and goes
    t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];s=o.inputs[0].links[0].from_socket;mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(s,mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);mx.inputs[0].default_value=1.;FADE.append(mx.inputs[0])
vine2=vinem.copy();vine2.name='vine2';[setattr(n.inputs[0],'default_value',1.) for n in vine2.node_tree.nodes if n.type=='MIX_SHADER' and not n.inputs[0].links]
world2mm=lambda X:(np.asarray(X,float)-WAY.DROP)*1000*MI
ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(tw,axis=0),axis=1))])
def tube(C,r0,r1,uv0,sides=24,wob=.05,end=True):
    n=len(C);t=np.linspace(0,1,n);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);rr=(r0+(r1-r0)*t)*(1+wob*np.sin(s*.21)*np.minimum(1,t*8)+wob*.7*np.sin(s*.43+1)*np.minimum(1,t*8))
    if end:rr=rr*np.sqrt(np.clip((1-t)*n/3.,.02,1))
    m,_=p.tube_along(C,rr,sides);m['uv']=m['uv'].copy();m['uv'][:,1]=uv0+m['uv'][:,1];return m
e=tw[-1];d=unit(tw[-1]-tw[-4]);r_=np.random.default_rng(21)
up=[e,e+d*30,e+d*78+[5,3,0],e+d*125+[16,2,4],e+d*190+[15,-2,0],e+d*262+[2,3,0],e+d*330+[-4,8,0],e+d*420+[9,4,0],e+d*520+[22,-3,0],e+d*640+[16,4,0],e+d*780+[-6,9,0],e+d*930+[4,2,0],e+d*1100+[30,-6,0],e+d*1300+[42,0,0],e+d*1500+[36,6,0]]          # a stem hanging from a branch out of the picture, with the bends of dead wood
up=p.bez(up,420);put('twig_up',tube(up,1.5*1.18,2.35,ln[-1]),twigm)
e=tw[0];d=unit(tw[0]-tw[3]);dn_=p.bez([e,e+d*12,e+d*30+[2,2,0],e+d*52+[7,1,0]],40);put('twig_dn',tube(dn_,2.3*1.18,1.6,1000.,end=True),twigm)
for k,(i,L_,s_) in enumerate(((52,64,-1),(118,26,1),(171,88,1),(246,40,-1),(300,96,-1))):                                                # dry side twigs, some broken short
    a_=up[i];v=np.array([s_*.72,r_.normal(0,.35),.62 if k%2 else .35]);q=p.bez([a_,a_+v*L_*.33+r_.normal(0,2,3),a_+v*L_*.70+r_.normal(0,4,3)+[0,0,L_*.06],a_+v*L_+r_.normal(0,5,3)+[0,0,L_*.16]],26);put('twig_side',tube(q,.95,.38 if L_>50 else .7,2000.+300*k),twigm)
A3=np.array([-.765,.33,.99]);v0=VINE[0];vt=unit(VINE[0]-VINE[4]);leafm={q.name:q for q in bpy.data.materials};EXT=[];ATT=[np.array([-93.23,35.45,19.8]),np.array([-90.33,36.62,22.])]
BASE_=[]
for (_,m,_,_,_),foot in zip(P['leaf'][1:3],ATT):                                                                                                       # the two leaves of still 02 laid flat: x from the stalk to the tip, y across, z up
    v=np.asarray(m['v'],float);c0=v.mean(0);_,_,vv=np.linalg.svd(v[::37]-c0,full_matrices=False);x=vv[0]*np.sign(vv[0]@(c0-foot));n_=vv[2]*np.sign(vv[2]@[0,-.3,1.]);q=(v-c0)@np.stack([x,np.cross(n_,x),n_],1);q[:,0]-=q[:,0].min();BASE_.append((q/q[:,0].max(),m['f'],m['uv']))
def put_leaf(at,X,N,L,wide,fold,bend,twist,tone,k):
    """one leaf: L mm long, `wide` times as broad, folded along the middle, its tip bent down, turned a little in itself"""
    q,f,uv=BASE_[k%2];x,y,z=q[:,0],q[:,1]*wide,q[:,2]*1.;z=z+fold*np.abs(y)-bend*x*x+.05*np.sin(5*x+k)*y;a_=twist*x;y,z=y*np.cos(a_)-z*np.sin(a_),y*np.sin(a_)+z*np.cos(a_);X=unit(X);N=unit(N-X*(N@X));Y=np.cross(N,X);V_=at+L*(x[:,None]*X+y[:,None]*Y+z[:,None]*N)+X*.05*L;o=mesh('ext_leaf',dict(v=V_,f=f,uv=uv),leafm[f'leaf{1+k%2}']);o.color=(*tone,1.);EXT.append(o)
    s_=np.linspace(0,1,6)[:,None];st,_=p.tube_along(at+X*.06*L*s_-N*.012*L*np.sin(s_*np.pi),np.linspace(.85,.6,6)*min(1.,L/40),10);st['uv']=st['uv'].copy();st['uv'][:,1]+=200;EXT.append(mesh('ext_stalk',st,vine2))
def pair_at(C,j,turn_,L,age,rr,only=0):
    """two leaves facing each other at place j of the line C. age 0 young and coppery … 1 old. the stalks twist so that the blades lie towards the sky and the sun"""
    j=min(max(int(j),2),len(C)-3);T_=unit(C[j+2]-C[j-2]);a_=unit(np.cross(T_,[.15,-1.,.1]));b_=np.cross(T_,a_);sd=a_*math.cos(turn_)+b_*math.sin(turn_)
    for sg in(1,-1):
        if only and sg!=only:continue
        X=unit(sd*sg-T_*rr.uniform(.15,.55)+np.array([0,rr.normal(0,.25),rr.uniform(-.25,.12)]));N=unit(np.array([0,-.30,.80])+.38*np.asarray(GR.SUN)*np.array([1,1,1])+rr.normal(0,.34,3))
        young=np.array([1.35,.92,.62]);mid=np.array([.86,.92,.82]);old=np.array([.80,.74,.52]);c_=young*(1-age*2)+mid*age*2 if age<.5 else mid*(2-2*age)+old*(2*age-1);shade_=rr.choice([1.,.62,.36],p=[.30,.38,.32]);put_leaf(C[j],X,N,L*rr.uniform(.84,1.1),rr.uniform(.86,1.12)*(1 if age>.2 else .82),rr.uniform(.05,.30)+(.35 if age<.15 else 0),rr.uniform(.05,.34),rr.normal(0,.35),c_*shade_*rr.uniform(.85,1.1),int(rr.integers(0,2)))
def setting(d):
    """d metres away: the loop under the flower is lifted slowly towards the shoot of still 03 while it shrinks (vine.py knows the same line, so that it is moved and not melted between two key pictures)"""
    f=1-float(WAY.ss(math.log(3.5),math.log(7.5),math.log(d)));[setattr(q,'default_value',f) for q in FADE]
    for o in EXT:bpy.data.objects.remove(o)
    EXT.clear()
    if d<.42:return
    m=float(WAY.ss(math.log(1.1),math.log(5.5),math.log(d)));mix=lambda a,b:np.array(a,float)*(1-m)+np.array(b,float)*m
    W=[A3,A3+[.20,-.10,.16],mix((-.36,-.17,1.435),(-.34,-.17,1.45)),mix((-.14,-.065,1.352),(-.13,-.07,1.425)),mix((-.01,-.01,1.322),(-.035,-.02,1.432))];B=[world2mm(q) for q in W]+[v0+vt*42+np.array([0,0,-6*(1-m)]),v0]
    t,_=splprep(np.array(B).T,s=0,k=3);C=np.stack(splev(np.linspace(0,1,260),t),1)[::-1];l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]);C=np.stack([np.interp(np.linspace(0,l[-1],260),l,C[:,j]) for j in range(3)],1)
    wv=np.linspace(0,1,260);C=C+np.stack([0*wv,2.2*np.sin(wv*47)+13*np.sin(wv*15+.5),2.6*np.sin(wv*39+1)+13*np.sin(wv*19+2.2)*np.minimum(1,wv*3)],1)*np.minimum(1,wv*12)[:,None]*np.minimum(1,(1-wv)*12)[:,None];C=np.stack([np.interp(np.linspace(0,1,1040),wv,C[:,j]) for j in range(3)],1);C=np.stack([np.convolve(np.pad(C[:,j],12,'edge'),np.hanning(27)[1:-1]/np.hanning(27).sum(),'valid') for j in range(3)],1)
    node=np.array([.155,.225,.30,.365,.44,.505,.575,.635,.70,.755,.81,.865,.92,.965]);u=np.linspace(0,1,1040);knot=sum(np.exp(-((u-k)/.0035)**2) for k in node);tb,_=p.tube_along(C,(1.50+.75*u)*(1+.05*np.sin(u*90)+.03*np.sin(u*231))*(1+.42*knot),16);tb['uv']=tb['uv'].copy();tb['uv'][:,1]=-tb['uv'][:,1];EXT.append(mesh('ext_vine',tb,vine2))
    rr=np.random.default_rng(91)                                                                                                         # u: 0 at the twig, 1 at the great trunk; the older the nearer the trunk
    for k,q in enumerate(node):
        age=min(1.,max(0.,.12+.8*q+rr.normal(0,.12)));L_=rr.uniform(.8,1.12)*(21+28*min(1.,q*1.5));only=0 if rr.random()>.26 else int(rr.choice([1,-1]));pair_at(C,q*1039,k*math.pi/2+rr.normal(0,.3),L_,age,rr,only)
    for q,L_,s_,n_ in((.335,62.,1.,3),(.61,95.,-1.,4),(.83,70.,1.,3)):                                                                    # young side shoots: thin, coppery, their leaves smaller and smaller
        j=int(q*1039);T_=unit(C[j-3]-C[j+3]);v=unit(np.array([0,-.35*s_,.75])+T_*.7+rr.normal(0,.12,3));Q=p.bez([C[j],C[j]+v*L_*.3,C[j]+v*L_*.68+[0,0,-L_*.03]+rr.normal(0,2.5,3),C[j]+v*L_*.95+T_*L_*.12+[0,0,-L_*.10]],60);st,_=p.tube_along(Q,np.linspace(.95,.42,60),10);st['uv']=st['uv'].copy();EXT.append(mesh('ext_shoot',st,vine2))
        for k in range(n_):pair_at(Q,(k+1)/n_*57,k*math.pi/2+rr.normal(0,.3),L_*.30*(1-.62*k/n_),.30-.30*k/n_,rr)
