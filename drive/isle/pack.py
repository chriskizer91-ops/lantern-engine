"""Shapes into one small file: places as 16-bit numbers, directions as 8-bit, squeezed with gzip.
file = gzip( length of the header (4 bytes) + header (JSON) + numbers )"""
import json,gzip,struct,numpy as np
class Pack:
    def __init__(s):s.head={'shapes':{}};s.data=[];s.at=0
    def _put(s,a):
        b=a.tobytes();b+=b'\0'*(-len(b)%4);o=s.at;s.data.append(b);s.at+=len(b);return o
    def add(s,name,P,N,T,**more):
        """more: extra numbers a corner, 0..1 (n,) or (n,k), kept as bytes; bones as whole numbers"""
        lo,hi=P.min(0),P.max(0);q=np.round((P-lo)/(hi-lo)*65535).astype(np.uint16);
        # near neighbours next to each other: it squeezes better and draws faster
        o=np.full(len(P),-1);u,first=np.unique(T.reshape(-1),return_index=True);order=u[np.argsort(first)];o[order]=np.arange(len(order));q,N=q[order],N[order];T=o[T]
        h=dict(n=len(q),t=len(T),lo=lo.tolist(),hi=hi.tolist(),pos=s._put(q.T.copy()),nrm=s._put(np.round(np.clip(N,-1,1)*127).astype(np.int8).T.copy()),big=len(q)>65535)
        h['idx']=s._put(np.diff(T.reshape(-1).astype(np.int32),prepend=0).astype(np.int32));h['more']={}
        for k,v in more.items():
            v=np.asarray(v)[order];v=v[:,None] if v.ndim==1 else v;h['more'][k]=[v.shape[1],s._put((v if v.dtype==np.uint8 else np.round(np.clip(v,0,1)*255).astype(np.uint8)).T.copy())]
        s.head['shapes'][name]=h
    def save(s,f):
        j=json.dumps(s.head).encode();j+=b' '*(-len(j)%4);b=gzip.compress(struct.pack('<I',len(j))+j+b''.join(s.data),9);open(f,'wb').write(b);print(f,len(b)//1024,'KB',{k:(v['n'],v['t']) for k,v in s.head['shapes'].items()})
