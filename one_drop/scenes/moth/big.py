import sys,json,requests,cv2,numpy as np
D='/home/user/lantern-engine/one_drop/data/moth/ref/';S=requests.Session();S.headers['User-Agent']='film-stills-script'
k=sys.argv[1];P=json.load(open(D+k+'.json'))
for i in map(int,sys.argv[2:]):
    a=cv2.imdecode(np.frombuffer(S.get(P[i].replace('square','original'),timeout=90).content,np.uint8),1);print(i,a.shape);cv2.imwrite(D+f'{k}_o{i}.jpg',a);s=1400/max(a.shape);cv2.imwrite(D+f'{k}_v{i}.jpg',cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else a)
