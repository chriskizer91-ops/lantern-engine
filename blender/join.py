import OpenImageIO as oi,sys,os,numpy as np
n,W,K=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=[oi.ImageInput.open(f'out/part{k}_{n}_{W}.exr') for k in range(K)][::-1]
k=0;S=[]
while F[0].seek_subimage(k,0):S.append(oi.ImageSpec(F[0].spec()));k+=1
hs=[]
for f in F:f.seek_subimage(0,0);hs.append(f.spec().height)
H=sum(hs);w=S[0].width
for s in S:s.x=s.y=0;s.width=w;s.height=H;s.full_x=s.full_y=0;s.full_width=w;s.full_height=H
o=oi.ImageOutput.create('a.exr');t=f'out/tmp_{n}.exr';assert o.open(t,S if len(S)>1 else S[0]) if len(S)>1 else o.open(t,S[0]),o.geterror()
for k,s in enumerate(S):
    if k:assert o.open(t,s,'AppendSubimage'),o.geterror()
    a=[]
    for f in F:f.seek_subimage(k,0);a.append(f.read_image(k,0,0,f.spec().nchannels,oi.HALF if s.format.basetype==oi.HALF else oi.FLOAT))
    assert o.write_image(np.concatenate(a,0)),o.geterror()
o.close();os.rename(t,f'out/{n}_{W}.exr');print('joined',len(S),w,H,hs)
