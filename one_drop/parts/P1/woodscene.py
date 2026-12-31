"""the wood of still 03 made ready for the final's key pictures of P1: opens woods_y.blend, breaks the bright mirror in the stream with stones, leaves and small rapids, sorts everything into layers, packs all pictures into the file.
   python3 heavy.py 5 2 -- python3 parts/P1/woodscene.py            → data/parts/P1/f/woods.blend   (all a helper needs for the wood)"""
import bpy,sys,os,math,time,numpy as np,mathutils;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H+'/parts/P1',H+'/scenes/woods',H];t0=time.time()
import place as P0;from place import stream,half,water,land,normal
OUT=H+'/data/parts/P1/f/'
def layer(n):
    """which layer a thing belongs to: I ivy on the great trunk (sways), T the great trunk, W the wisteria, F all the rest, - never seen by the camera"""
    if n.startswith('hero_shoot'):return '-'
    if n.startswith(('vine','honeysuckle','side_shoot')):return 'I'
    if n in('hero','hero_moss','hero_seam'):return 'T'
    if n.startswith('wis1_') and n!='wis1_limb':return 'W'
    return 'F'
def spin(n,k,t):r=np.random.default_rng(k);return np.stack([r.normal(0,1,n)*t,r.normal(0,1,n)*t,r.uniform(0,2*math.pi,n)],1)
def brook():
    """what a small brook has and the still's lacked: stones that stand out of the pool, each with a dark wet foot, leaves that have caught on them, twigs"""
    from grow import scatter,onto
    LIB={c.name[2:]:c for c in bpy.data.collections if c.name.startswith('P_')};W_=bpy.data.collections['woods'];r=np.random.default_rng(4107)
    # stones in the upper pool (its water stands at -.17 m from y 6.6 to 14.5)
    q=[]
    for x,y,s in STONES:q.append((x,y,s))
    q=np.array(q);n=len(q);w=water(q[:,1]);z=w-q[:,2]*r.uniform(.10,.22,n)
    scatter('brook_stones',LIB['stone'],np.stack([q[:,0],q[:,1],z],1),spin(n,4108,.25),np.stack([q[:,2]*r.uniform(.9,1.35,n),q[:,2]*r.uniform(.8,1.1,n),q[:,2]*r.uniform(.55,.85,n)],1),r.integers(0,len(LIB['stone'].objects),n),W_)
    # leaves on the water: caught against the stones, along the near edge, a few loose ones
    L=[]
    for x,y,s in q:
        for _ in range(r.integers(1,5)):a=r.uniform(.15*math.pi,.85*math.pi);L.append((x+math.cos(a)*s*r.uniform(.5,.75),y+math.sin(a)*s*r.uniform(.45,.7)))
    for _ in range(150):y=6.75+abs(r.normal(0,1.))*1.3;L.append((float(stream(y))+r.normal(0,.55)*float(half(y))*1.3,y))
    for _ in range(60):y=r.uniform(7,14);L.append((float(stream(y))+r.uniform(-1,1)*float(half(y)),y))
    L=np.array([p for p in L if 6.7<p[1]<14.4 and abs(p[0]-float(stream(p[1])))<float(half(p[1]))*1.15]);n=len(L);scatter('brook_leaves',LIB['litter'],np.stack([L[:,0],L[:,1],water(L[:,1])+r.uniform(.002,.007,n)],1),spin(n,4109,.10),r.uniform(.6,1.25,n),r.integers(0,len(LIB['litter'].objects),n),W_)
    # two dead twigs that lie across
    scatter('brook_twigs',LIB['twig'],np.array([[2.15,7.3,-.15],[2.75,8.2,-.14],[2.3,9.6,-.14]]),np.array([[.05,.1,.7],[.02,-.08,2.2],[.05,.0,.2]]),np.array([.7,.8,.7]),np.array([0,1,2])%len(LIB['twig'].objects),W_)
STONES=[(1.72,7.15,.24),(2.18,7.0,.17),(2.62,7.35,.30),(2.05,7.75,.15),(3.0,7.75,.22),(1.75,8.25,.20),(2.42,8.55,.26),(2.95,8.9,.16),(2.0,9.3,.22),(2.62,9.9,.20),(2.15,10.6,.24),(2.55,11.6,.22),(2.05,12.2,.20)]
if __name__=='__main__':
    A=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=H+'/data/woods/woods_y.blend')
    if 'plain' not in A:brook()
    for o in bpy.data.objects:
        if o.type=='MESH' and any(c.name=='woods' for c in o.users_collection):o['layer']=layer(o.name)
    bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;f=OUT+('woods_plain.blend' if 'plain' in A else 'woods.blend');bpy.ops.wm.save_as_mainfile(filepath=f,compress=True);print('saved',os.path.getsize(f)/1e6,'MB',round(time.time()-t0,1),'s')
