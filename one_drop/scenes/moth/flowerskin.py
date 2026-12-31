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
        n=Nodes(name);n.out(n.node('ShaderNodeMixShader',[.05,n.node('ShaderNodeMixShader',[t,n.node('ShaderNodeBsdfDiffuse',{'Color':(*c,1)}),n.node('ShaderNodeBsdfTranslucent',{'Color':(*c,1)})]),n.node('ShaderNodeBsdfGlossy',{'Roughness':r})]));return n.mat
    th,an,kn,ov,lf,st=plain('thread',(.92,.70,.22),.5),plain('anther',(.70,.34,.05),.2),plain('knob',(.30,.44,.09)),plain('ovary',(.24,.38,.17)),plain('leaf',(.06,.14,.05),.45),plain('stem',(.24,.20,.11),.1)
    for k,m_ in(('thread',th),('anther',an),('knob',kn),('ovary',ov)):
        for m in P[k]:mesh(k,plant(m),m_)
    for q in P['leaf']:mesh('leaf',plant(q[1]),lf)
    for q in P['stem']:mesh('stem',plant(q[1]),st)
    d=np.load(PL+'drop_raw.npz');g['drop']=mesh('drop',plant(dict(v=d['v'],f=d['f'][:,::-1])),g['DROPW'])
