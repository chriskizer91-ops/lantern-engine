"""what stands behind the flower in the wider picture: shrubs of real leaf shapes far out of focus, in the morning haze, and round lights where wet leaves catch the sun"""
import numpy as np,math,bpy,mathutils
from bl import *
def build(g,P):
    plant,S,gf,balls=[g[k] for k in('plant','S','gf','balls')];rng=np.random.default_rng(gf('fw',12));M4=mathutils.Matrix;base=[]
    for i in(1,2):m=plant(P['leaf'][i][1]);base.append((m['v'].mean(0),m))
    def misty(n,sh,near=5200.,col=(.080,.070,.098,1)):
        lp=n.node('ShaderNodeLightPath');h=n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('MULTIPLY',lp.outputs['Ray Length'],-1./near)));h=n.m('MULTIPLY',h,n.m('SUBTRACT',1.,lp.outputs['Is Diffuse Ray']));e=n.node('ShaderNodeEmission',{'Color':col,'Strength':1.});n.mat.cycles.emission_sampling='NONE';n.out(n.node('ShaderNodeMixShader',[h,sh,e]));return n.mat
    me=[]
    for k,(a_,b_) in enumerate(((1.,.60),(.7,.30),(.4,.12),(.8,.45))):
        n=Nodes(f'far{k}');t=np.array((.20,.27,.045) if k!=3 else (.33,.24,.04))*b_;mt=misty(n,n.node('ShaderNodeAddShader',[n.node('ShaderNodeBsdfDiffuse',{'Color':(.050*a_,.095*a_,.045*a_,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(*t,1)})]))
        for c,m in base:o=mesh('farleaf',dict(v=m['v']-c,f=m['f']),mt);o.hide_render=True;me.append(o.data)
    def turn():q=np.linalg.qr(rng.normal(0,1,(3,3)))[0];return q*np.sign(np.linalg.det(q))
    def inst(d,at,s=1.):o=bpy.data.objects.new('farleaf',d);X=np.eye(4);X[:3,:3]=turn()*s;X[:3,3]=at;o.matrix_world=M4(X.tolist());S.collection.objects.link(o)
    for b in range(24):
        d=math.exp(rng.uniform(math.log(750),math.log(4600)));u=rng.uniform(-1.,1.) if b>11 else -.55+1.1*(b+rng.random())/12;rad=np.array([rng.uniform(150,330),rng.uniform(120,260),rng.uniform(90,200)])*(1+d/6000);top=-.062-abs(rng.normal(0,.045))+.05*max(0,abs(u)-.25);c=np.array([u*d,d,top*d-rad[2]])
        for j in range(int(rng.uniform(34,60))):q=rng.normal(0,1,3);q=q/np.linalg.norm(q)*rng.random()**.28;q[2]=abs(q[2])-.15;hi=q[2]>.45;inst(me[int(rng.choice(4,p=[.24,.38,.22,.16] if hi else [.02,.22,.72,.04]))*2+int(rng.integers(2))],c+q*rad,rng.uniform(.7,1.5))
    for u,v,d,r,k,c in((-.205,.045,2600,11.,3.6,(1.,.55,.14)),(-.178,.082,3900,6.,3.0,(1.,.58,.17)),(-.232,.002,1500,5.,2.6,(1.,.52,.12)),(-.118,.060,3300,4.5,4.2,(1.,.6,.2)),(-.095,.079,2200,8.,1.2,(1.,.62,.25)),(.222,.066,2300,7.,2.0,(1.,.55,.15)),(.088,-.050,2700,9.,1.6,(1.,.62,.2)),(.196,.010,1700,4.,2.4,(.9,.72,.2)),(.158,-.015,4200,10.,1.0,(1.,.55,.16)),(-.150,.018,1300,3.5,1.6,(1.,.7,.3))):
        n=Nodes('glint');n.out(n.node('ShaderNodeEmission',{'Color':(*c,1),'Strength':k*gf('glint',1.)}));n.mat.cycles.emission_sampling='NONE';o=balls('glint',np.array([[u*d,d,v*d-.0524*d]],np.float32),np.array([r*d/2400]),n.mat,24,14);o.visible_diffuse=False;o.visible_shadow=False
