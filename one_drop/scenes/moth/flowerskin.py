"""the petals, threads, leaves and the drop, simpler skins than in the flower scene (here they are out of focus)"""
import numpy as np,math
from bl import *
def build(g,P):
    PL,plant,S,gf=[g[k] for k in('PL','plant','S','gf')]
    def petal(i,img):
        n=Nodes(f'petal{i}');uv=n.node('ShaderNodeUVMap').outputs[0];sp=n.node('ShaderNodeSeparateColor',[n.image(img,uv,interp='Linear')]);vein,blot=sp.outputs[0],sp.outputs[1];age=n.attr('age');s=n.attr('s');obj=n.node('ShaderNodeTexCoord').outputs['Object']
        A=n.m('ADD',age,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',n.noise(obj,.32,2),.5),.55),n.m('MULTIPLY',n.m('SUBTRACT',blot,.5),.10)))
        c=n.ramp(A,[(.0,(.96,.68,.07)),(.22,(.95,.545,.022)),(.46,(.93,.39,.012)),(.74,(.88,.21,.010)),(1.,(.64,.060,.016))]);v=n.mix(n.m('MULTIPLY',vein,.72),c,n.mix(.5,c,(.62,.20,.02,1),'MULTIPLY'))
        b=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('ADD',n.m('MULTIPLY',vein,.016),n.m('MULTIPLY',n.noise(uv,60,2),.012))});gam=n.node('ShaderNodeGamma',[v,.62])
        body=n.node('ShaderNodeMixShader',[.62,n.node('ShaderNodeBsdfDiffuse',{'Color':v,'Normal':b}),n.node('ShaderNodeBsdfTranslucent',{'Color':gam,'Normal':b})]);gl=n.node('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.34,'Normal':b});g_=n.node('ShaderNodeNewGeometry');dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',g_.outputs['Incoming'],b));n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',n.m('ADD',.035,n.m('MULTIPLY',.965,n.m('POWER',n.m('SUBTRACT',1.,dt),5.))),.24),body,gl]));return n.mat
    for i,m in enumerate(P['corolla']):mesh(f'corolla{i}',plant(m),petal(i,f'{PL}petal{i}.png'))
    b=petal('b',PL+'bud.png')
    for m in P['bud']:mesh('bud',plant(m),b)
    def plain(name,c,t=.35,r=.4):
        n=Nodes(name);n.out(n.node('ShaderNodeMixShader',[.03,n.node('ShaderNodeMixShader',[t,n.node('ShaderNodeBsdfDiffuse',{'Color':(*c,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(*c,1)})]),n.node('ShaderNodeBsdfGlossy',{'Roughness':r})]));return n.mat
    th,an,kn,ov,lf,st=plain('thread',(.92,.70,.22),.5),plain('anther',(.70,.34,.05),.2),plain('knob',(.30,.44,.09)),plain('ovary',(.24,.38,.17)),plain('leaf',(.06,.14,.05),.45),plain('stem',(.24,.20,.11),.1)
    for k,m_ in(('thread',th),('anther',an),('knob',kn),('ovary',ov)):
        for m in P[k]:mesh(k,plant(m),m_)
    def leaf(i,img,above):
        n=Nodes(f'leaf{i}');uv=n.node('ShaderNodeUVMap').outputs[0];sp=n.node('ShaderNodeSeparateColor',[n.image(img,uv,interp='Linear')]);main,net,wear=sp.outputs[0],sp.outputs[1],sp.outputs[2];obj=n.node('ShaderNodeTexCoord').outputs['Object'];g_=n.node('ShaderNodeNewGeometry');back=g_.outputs['Backfacing']
        big=n.noise(obj,.06,3);mid=n.noise(obj,.5,4,.6);fin=n.noise(obj,6.,3);wax=n.m('MULTIPLY',n.smooth(mid,.32,.62),n.smooth(big,.25,.6,.55,1.));top=n.mix(big,(.030,.085,.042,1),(.050,.115,.050,1));top=n.mix(n.m('MULTIPLY',wax,.52),top,(.095,.170,.142,1));top=n.mix(n.m('ADD',n.m('MULTIPLY',main,.75),n.m('MULTIPLY',net,.10)),top,(.22,.31,.16,1));top=n.mix(n.m('MULTIPLY',wear,.55),top,(.13,.085,.035,1))
        und=n.mix(mid,(.12,.20,.13,1),(.16,.25,.17,1));und=n.mix(n.m('ADD',n.m('MULTIPLY',main,.8),n.m('MULTIPLY',net,.45)),und,(.33,.42,.24,1));col=n.mix(back,top,und);thr=n.mix(big,(.13,.27,.028,1),(.20,.34,.040,1));thr=n.mix(n.m('MULTIPLY',net,.30),thr,(.30,.42,.08,1));thr=n.mix(n.m('MULTIPLY',main,.7),thr,(.36,.44,.14,1));thr=n.mix(n.m('MULTIPLY',wear,.8),thr,(.09,.045,.012,1))
        hh=n.m('ADD',n.m('MULTIPLY',main,-.07),n.m('ADD',n.m('MULTIPLY',net,-.028),n.m('MULTIPLY',fin,.04)));bp=n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':hh});dt=n.m('ABSOLUTE',n.v('DOT_PRODUCT',g_.outputs['Incoming'],bp));fr=n.m('ADD',.03,n.m('MULTIPLY',.97,n.m('POWER',n.m('SUBTRACT',1.,dt),5.)))
        n.out(n.node('ShaderNodeMixShader',[n.m('MULTIPLY',fr,.30),n.node('ShaderNodeAddShader',[n.node('ShaderNodeBsdfDiffuse',{'Color':col,'Normal':bp}),n.node('ShaderNodeBsdfTranslucent',{'Color':thr,'Normal':bp})]),n.node('ShaderNodeBsdfGlossy',{'Color':(.8,.9,1.,1),'Roughness':n.m('ADD',.42,n.m('MULTIPLY',wax,.16)),'Normal':bp})]));return n.mat
    for i,q in enumerate(P['leaf']):mesh('leaf',plant(q[1]),leaf(i,f'{PL}leaf{i}.png',1));mesh('rim',plant(q[2]),lf)
    n=Nodes('twig');uv=n.node('ShaderNodeUVMap').outputs[0];x,y,_=n.sep(uv);k=n.noise(n.xyz(n.m('MULTIPLY',x,9.),n.m('MULTIPLY',y,.35)),1.6,6,.65);c=n.ramp(k,[(.25,(.035,.024,.018)),(.55,(.13,.095,.07)),(.8,(.26,.22,.18))]);n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.85,'Normal':n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('MULTIPLY',k,.55)})}));tw=n.mat
    n=Nodes('vine');obj=n.node('ShaderNodeTexCoord').outputs['Object'];k=n.noise(obj,1.1,4,.6);c=n.mix(k,(.20,.12,.08,1),(.40,.27,.17,1));n.out(n.node('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55,'Normal':n.node('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':n.m('MULTIPLY',n.noise(obj,2.4,4),.14)})}));vi=n.mat
    for q in P['stem']:mesh('stem',plant(q[1]),dict(twig=tw,vine=vi).get(q[0],st))
    d=np.load(PL+'drop_raw.npz');g['drop']=mesh('drop',plant(dict(v=d['v'],f=d['f'][:,::-1])),g['DROPW'])
