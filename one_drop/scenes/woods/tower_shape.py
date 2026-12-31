"""his Honeysuckle Tower as a plain shape: every wall, horn and ring of it seen from straight ahead → data/woods/tower.png (white = tower), 4 pixels a metre"""
import json,numpy as np,cv2,os
D='/home/user/lantern-engine/terror/places/ready/tower/';O='/home/user/lantern-engine/one_drop/data/woods/tower.png';J=json.load(open(D+'scene.json'));S=6.;X0,X1,Y0,Y1=-125,125,-8,262
I=np.zeros((int((Y1-Y0)*S),int((X1-X0)*S)),np.uint8)
skip=('Moss','Sky','blight','giant','Lantern Road','Woodland','Dried','Geode','Road','Laurel','Forest schist','Old electrum sway')
for o in J['objs']:
    n=o['name']
    if n.startswith(skip) or (not o['visible']):continue
    i=o['id'];v=np.fromfile(f'{D}m{i}.3p',np.float32).reshape(-1,3);f=np.fromfile(f'{D}m{i}.i',np.uint32).reshape(-1,3);M=np.array(o['mw']).reshape(4,4).T
    inst=[np.eye(4)] if not o['inst'] else list(np.fromfile(f'{D}m{i}.im',np.float32).reshape(-1,4,4).transpose(0,2,1))
    for m in inst:
        p=(np.c_[v,np.ones(len(v))]@(M@m).T)[:,:3];q=np.stack([(p[:,0]-X0)*S,(Y1-p[:,1])*S],1)
        if np.abs(p[:,0]).max()>124:continue
        t=np.round(q[f]*16).astype(np.int32)
        for a in range(0,len(t),20000):
            for k in t[a:a+20000]:cv2.fillConvexPoly(I,k,255,cv2.LINE_8,4)
cv2.imwrite(O,I);print(I.shape)
