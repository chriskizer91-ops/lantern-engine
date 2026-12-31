# run inside full.py (KIND fly): the moth opens its wings and flies off, inside the flower's own scene. the flower cuts it out where it stands before it, and gets its shade
import fly as FL;ss=WAY.ss
MI3=np.diag([-1.,1,1]);MR,T0_=M['MR'],M['T0'];CTR=np.array([-10.,0,-3.]);PC0=MR@CTR+T0_;FT=(.5,.75,1.,1.25,1.5);ZW=np.load(moth.D+'wings.npz');WN=[(k,sd) for k in('fore','hind') for sd in(1,-1)]
WING=[ob for ob in OBJ if nm(ob)=='wing'];HAIR=[[ob for ob in OBJ if nm(ob)==h_][i] for i in range(4) for h_ in('winghair','fringe')];LEGOB=[ob for l in LEG for ob in l];BODY=[ob for ob in OBJ if ob not in WING and ob not in HAIR]
hold=bpy.data.objects.new('hold',None);S.collection.objects.link(hold);hold.rotation_mode='QUATERNION'
for ob in BODY:ob.parent=hold
def points(ob):
    """rest places in moth axes"""
    if ob.type=='MESH':v=np.zeros(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',v)
    else:q_=ob.data.attributes['position'].data;v=np.zeros(len(q_)*3,np.float32);q_.foreach_get('vector',v)
    return (v.reshape(-1,3)*MI-T0_)@MR
def lay(ob,X):
    """X: mirrored world"""
    v=np.asarray(X,np.float32).ravel()
    if ob.type=='MESH':ob.data.vertices.foreach_set('co',v);ob.data.update()
    else:ob.data.attributes['position'].data.foreach_set('vector',v);ob.data.update_tag()
from scipy.spatial import cKDTree
HR=[]
for i,ob in enumerate(HAIR):
    k,sd=WN[i//2];X=points(ob);V=ZW[f'{k}{sd}_v'].astype(float);F=ZW[f'{k}{sd}_f'];K=len(X)//len(ob.data.curves);r0=X[::K];j=cKDTree(V[F].mean(1)).query(r0)[1];HR.append((ob,i//2,X.reshape(-1,K,3),F[j]))
def frame3(A3):e1=A3[:,1]-A3[:,0];e2=A3[:,2]-A3[:,0];n_=np.cross(e1,e2);n_/=np.sqrt(np.linalg.norm(n_,axis=1))[:,None]+1e-12;return np.stack([e1,e2,n_],-1),A3.mean(1)
def rigid(A,B,w):
    """the turn and shift that carry A onto B best"""
    a,b=(A*w[:,None]).sum(0)/w.sum(),(B*w[:,None]).sum(0)/w.sum();U,_,Vt=np.linalg.svd(((A-a)*w[:,None]).T@(B-b));d=np.sign(np.linalg.det(Vt.T@U.T));R_=Vt.T@np.diag([1,1,d])@U.T;return R_,b-R_@a
# ---- legs: joints in moth axes; they let go, hang for a moment, and fold against the body
LJ=[]
for l,obs in zip(M['legs'],LEG):
    J=np.array([(np.asarray(p,float)-T0_)@MR for p in l['P']]);LJ.append((J,[(ob,points(ob)) for ob in obs]))
FOLD=[(.45,.62,-.62,0),(-.35,.60,-.70,.06),(-.70,.45,-.55,.10),(.45,-.62,-.62,.03),(-.20,-.62,-.72,.08)]                                     # where each thigh points when folded (forward, sideways, up), and how much later it starts
def legs(T):
    for (J,obs),(a_,b_,c_,late) in zip(LJ,FOLD):
        g=ss(248.12+late,248.80+late,T);sd=np.sign(b_);un=lambda v:v/np.linalg.norm(v);seg=np.diff(J,axis=0);L=np.linalg.norm(seg,axis=1);u=seg/L[:,None];to=[un(np.array([a_,b_,c_]))]+[un(np.array([-.62,-sd*.42,-.62]))]+[un(np.array([-.92,-sd*.12,-.30-.05*i]))+0 for i in range(len(L)-2)];hang=un(np.array([-.45,0,-.9]));dg=ss(248.10+late,248.30+late,T)*(1-g)*.45;N_=[J[0]]
        dirs=[un(un(u[i]*(1-g)+to[i]*g+1e-6)+hang*dg*(i>0)) for i in range(len(L))]
        for i in range(len(L)):N_.append(N_[-1]+dirs[i]*L[i])
        for ob,X in obs:
            if g<=0 and dg<=0:Y=X
            else:
                W_s=[];Y=0
                for i in range(len(L)):
                    t_=np.clip((X-J[i])@u[i]/L[i],0,1);d=np.linalg.norm(X-J[i]-t_[:,None]*seg[i],axis=1);v=np.cross(u[i],dirs[i]);co_=float(u[i]@dirs[i]);Vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R_=np.eye(3)+Vx+Vx@Vx/(1+co_) if co_>-.999 else -np.eye(3);w_=np.exp(-(d/.22)**2)+1e-9;W_s.append(w_);Y=Y+w_[:,None]*((X-J[i])@R_.T+N_[i])
                Y=Y/sum(W_s)[:,None]
            lay(ob,(Y@MR.T+T0_)*MI)
def curves_of(o):
    ad=o.animation_data
    if hasattr(ad.action,'fcurves'):return list(ad.action.fcurves)
    return [f_ for l in ad.action.layers for st_ in l.strips for cb in st_.channelbags for f_ in cb.fcurves]
def straight(o):
    for fc in curves_of(o):
        for p_ in fc.keyframe_points:p_.interpolation='LINEAR'
def key_rigid(ob,mats):
    """mats: one 4 x 4 (mirrored world) for each of the five moments"""
    ob.rotation_mode='QUATERNION';last_=None
    for f_,Y in zip(FT,mats):
        m_=mathutils.Matrix(Y.tolist());ob.location=m_.to_translation();q_=m_.to_quaternion()
        if last_ is not None and q_.dot(last_)<0:q_.negate()
        last_=q_;ob.rotation_quaternion=q_;ob.keyframe_insert('location',frame=f_);ob.keyframe_insert('rotation_quaternion',frame=f_)
    straight(ob)
SEEN_=('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_shadow');SHADE_TO=249.75
def fly(n,T,cc,f):
    t1=time.time();SPAN=.5*FL.SHUT(T)/24;pose_=[(Ts,FL.turn(Ts)[1],PC0+FL.where(Ts)) for Ts in(T-SPAN,T-SPAN/2,T,T+SPAN/2,T+SPAN)]
    Vb=[[np.asarray(FL.wing(ZW,k,sd,Ts,ZW[f'{k}{sd}_v'])) for k,sd in WN] for Ts,_,_ in pose_];Vw=[[(v-CTR)@R1.T+pc for v in vs] for vs,(_,R1,pc) in zip(Vb,pose_)]
    # the plant where it swings
    for ob in PLANT+[DROP]:
        if T>MV.TLIFT or ob.get('swung'):ob.matrix_basis=mathutils.Matrix((M4@MV.plantM(T)@M4@BASE[ob.name]).tolist());ob['swung']=1
    # body, wings, hair, legs
    B4=[]
    for Ts,R1,pc in pose_:Q=R1@MR.T;Y=np.eye(4);Y[:3,:3]=MI3@Q@MI3;Y[:3,3]=MI3@(pc-Q@PC0);B4.append(Y)
    key_rigid(hold,B4)
    for i,ob in enumerate(WING):
        kb=ob.data.shape_keys.key_blocks if ob.data.shape_keys else None
        if kb is None:
            [ob.shape_key_add(name=x) for x in 'abcde'];kb=ob.data.shape_keys.key_blocks
            for i_,x in enumerate('bcde',1):
                for j_,f_ in enumerate(FT):kb[x].value=float(i_==j_);kb[x].keyframe_insert('value',frame=f_)
            straight(ob.data.shape_keys);ob.cycles.use_deform_motion=True;ob.cycles.motion_steps=2
        for x,V in zip('abcde',Vw):kb[x].data.foreach_set('co',(V[i]*MI).astype(np.float32).ravel())
        ob.data.vertices.foreach_set('co',(Vw[0][i]*MI).astype(np.float32).ravel());ob.data.update()
    for ob,i,X,F in HR:
        k,sd=WN[i];Rf,c0=frame3(ZW[f'{k}{sd}_v'].astype(float)[F]);Df,c1=frame3(Vb[2][i][F]);A3=Df@np.linalg.inv(Rf);u_=A3/np.cbrt(np.abs(np.linalg.det(A3)))[:,None,None];Xb=np.einsum('nij,nkj->nki',u_,X-c0[:,None])+c1[:,None];R1,pc=pose_[2][1:];lay(ob,(((Xb.reshape(-1,3)-CTR)@R1.T+pc)*MI));w_=np.exp(-(ZW[f'{k}{sd}_r']/16.)**2) if ob.name.startswith('winghair') else np.ones(len(Vw[2][i]));mats=[]
        for V in Vw:R_,t_=rigid(Vw[2][i]*MI,V[i]*MI,w_);Y=np.eye(4);Y[:3,:3]=R_;Y[:3,3]=t_;mats.append(Y)
        key_rigid(ob,mats)
    legs(T);S.frame_set(1);S.render.use_motion_blur=True;S.render.motion_blur_shutter=1.
    # which part of the picture it fills
    al=np.concatenate([v for vs in Vw for v in vs]+[(np.array([[4,0,3],[-26,0,-22.],[6,6,-4],[6,-6,-4],[8,-3,8.],[9,6,-11],[14,0,2.],[10,8,8],[10,-8,8]])-CTR)@R1.T+pc for _,R1,pc in pose_]);R3=np.stack([np.cross(cc['look'],[0,0,1.])/math.cos(WAY.LOOKDN),np.cross(np.cross(cc['look'],[0,0,1.]),cc['look'])/math.cos(WAY.LOOKDN),cc['look']]);e=(al-cc['eye'])@R3.T;fp=W_/2/math.tan(math.radians(cc['fov'])/2);bl=cc['ap']*np.abs(e[:,2]-cc['foc'])/e[:,2]*fp/cc['foc']+6;u,v=W_/2+e[:,0]/e[:,2]*fp,H_/2-e[:,1]/e[:,2]*fp;x0,x1,y0,y1=max(0,int((u-bl).min())),min(W_,int((u+bl).max())+1),max(0,int((v-bl).min())),min(H_,int((v+bl).max())+1)
    if x1-x0<8 or y1-y0<8:save(f,np.zeros((8,8,3),np.float32),np.zeros((8,8),np.float32));return
    if T<SHADE_TO:                                                                                                      # its shade: the flower with it (unseen) and without it, by the very same rays, so that what is untouched stays exactly as it was
        keep_=(S.render.resolution_x,S.render.resolution_y,spp);S.render.resolution_x,S.render.resolution_y=640,268;border(None);S.cycles.samples=gf('shade',48);S.cycles.seed=7;S.cycles.max_bounces=3;vl.use_pass_position=vl.use_pass_object_index=False;vl.cycles.denoising_store_passes=False;two=[]
        for there in(1,0):
            for ob in OBJ:
                for s_ in SEEN_:setattr(ob,s_,bool(there) and s_!='visible_camera')
            ch=shoot('32');two.append(np.nan_to_num(np.stack([ch['Combined.'+c_] for c_ in'RGBA'],-1).astype(np.float32),posinf=0,neginf=0))
        for ob in OBJ:
            for s_ in SEEN_:setattr(ob,s_,True)
        import cv2;A_,B_=[np.dstack([np.asarray(dn(color=ca(np.minimum(q_[...,:3],4.)),hdr=True)),q_[...,3]]).astype(np.float32) for q_ in two];g_=lambda x,s_:cv2.GaussianBlur(x,(0,0),s_);D_=g_((A_[...,:3]-B_[...,:3]).mean(-1),1.8)[...,None];N_=g_(B_[...,:3].mean(-1),1.8)[...,None];al_=g_(B_[...,3],2.2)[...,None];R_=np.clip(1+D_/(N_+.004),.15,1.3);R_=np.repeat(1+(R_-1)*np.clip(al_*3,0,1),3,2);S.render.resolution_x,S.render.resolution_y=keep_[:2];save(os.path.dirname(f)+f'/shade_{n:05d}.exr',R_,np.ones(R_.shape[:2],np.float32))
    for ob in PLANT+[DROP]:ob.is_holdout=True
    b=[x0/W_,x1/W_,y0/H_,y1/H_];border(b);I,A_=light(n);save(f,I,A_,at=(x0,y0))
    for ob in PLANT+[DROP]:ob.is_holdout=False
    global last;last=time.time()-t1;print('FLY',n,round(T,2),A_.shape,'s',round(last,1),round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),'GB',flush=True)
