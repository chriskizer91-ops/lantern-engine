from stage import *
from sA_util import pd
class FStage(Stage):
    HG=dict(x0=-24,y0=0,step=.5,n=97)
    def soft(s,az,el,col,W,ang,g):
        s.grp(g);a=math.radians(az);e=math.radians(el);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));o=light('SUN',(0,0,50),col,W,math.radians(ang),g);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return list(d)
    def render(s,W,H,spp,bounces=4):
        h=s.HG;a=h['x0']+np.arange(h['n'])*h['step'];b=h['y0']+np.arange(h['n'])*h['step'];gx,gy=np.meshgrid(a,b,indexing='ij');z=[round(float(v),3) for v in s.ground(gx,gy).ravel()];HH=dict(h,z=z);g0=s.ground
        s.ground=lambda x,y:np.zeros(np.shape(x));J=json.dump
        def dump(o,f,**k):
            if 'height' in o:o['height']=HH
            return J(o,f,**k)
        json.dump=dump
        try:Stage.render(s,W,H,spp,bounces)
        finally:json.dump=J;s.ground=g0
def clone(e,grp,old):
    q=bpy.data.objects.new('clone',None);bpy.context.scene.collection.objects.link(q)
    for c in list(e.children):
        o=c.copy();bpy.context.scene.collection.objects.link(o);o.parent=q;o.matrix_parent_inverse=c.matrix_parent_inverse.copy()
        if o.lightgroup==old:o.lightgroup=grp
    return q
