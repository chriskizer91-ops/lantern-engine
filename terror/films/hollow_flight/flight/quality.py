from fly import *
W_=way();S_=Stage(corridor(W_));V=dict(A=dict(moments=4,spp=2,lit='full',looks=1),B=dict(moments=4,spp=2,lit=(1280,720),looks=1,draw=(2560,1440)),C=dict(moments=6,spp=2,lit=(960,540),looks=1,draw=(2560,1440)))
for a in sys.argv[1:]:
    v,T=a[0],float(a[1:]);c=time.process_time();t=time.time();g=S_.fine(W_,T,**V[v]);print(v,T,f'{time.time()-t:.0f}s wall, {time.process_time()-c:.0f}s processor',flush=True);cv2.imwrite(f'out/q_{v}_{T}.png',g[...,::-1])
