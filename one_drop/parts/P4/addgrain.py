"""once: the fine film grain (as in draw.frame) for frames that were drawn before it was switched on"""
import sys,os;from path import *
import json;cut=float(sys.argv[1]);done=HERE+'/data/parts/P4/grained.json';D=set(json.load(open(done))) if os.path.exists(done) else set();m=0
for n in film.span('P4'):
    T=film.at(n);g=.0035*float(s5(109.5,119.5,T));p=film.path('P4',n)
    if g<=.0002 or n in D or os.path.getmtime(p)>cut:continue
    i=cv2.imread(p)[...,::-1].astype(np.float32);r=np.random.default_rng(n+7);film.save('P4',n,np.clip(i+(r.normal(0,1,i.shape[:2])*g*255)[...,None],0,255).round().astype(np.uint8));D.add(n);m+=1
json.dump(sorted(D),open(done,'w'));print('grain added to',m)
