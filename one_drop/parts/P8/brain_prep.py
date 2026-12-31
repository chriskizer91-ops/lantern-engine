"""more brain: what lies outside the frame of still 13, for a camera that backs away to three times the distance.
   python3 brain_prep.py  → data/parts/P8/brain/{out.npz, crowd.npz}. Uses the skins and lines of scenes/brain (read only)
   out.npz: the parts of the main cells, their neighbours and the cell bodies beyond the frame of 13. crowd.npz: thin lines of more cells; each patch carries how far outside the old frame it lies, so nothing pops up when the picture opens"""
import sys,os;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
from prep import *;from cells import _tube;from knots import prep as tree
O=HERE_='/home/user/lantern-engine/one_drop/data/parts/P8/brain/';os.makedirs(O,exist_ok=True)
FAR=640.;WC=Cam(AIM-CAM.R[2]*FAR,AIM,CAM.R[1],FOV)
def inside13(P):
    """0 inside the frame of still 13 … 1 clearly outside (blur and margin counted, as prep.trim does)"""
    x,y,z=CAM.see(P);b=np.abs(AP*(1/ZF-1/np.maximum(z,1)));m=np.maximum(np.maximum(-x,x-W),np.maximum(-y,y-H))-b;return m,z
def keepout(o,base,rg):
    """the points prep.trim dropped because they lay outside; fewer where the lens blurs"""
    P=o['P'];m,z=inside13(P);X,Y,Z=WC.see(P);b2=60.;k=((m>=30)|(z<=14)|(z>=ZF+360))&(X>-b2)&(X<W+b2)&(Y>-b2)&(Y<H+b2)&(Z>120)&(Z<FAR+330)
    s=np.maximum(np.abs(Z-FAR)*.045/4,.17);p=np.minimum((base/s)**2,1.);k&=rg.random(len(P))<p;return {**{q:v[k] for q,v in o.items() if np.ndim(v) and len(v)==len(P)},'a':(o['a'][k]/p[k]).astype(np.float32)}
if __name__=='__main__':
    rg=np.random.default_rng(1);som=np.load(D+'/somas.npy');G=[]
    if not os.path.exists(O+'out.npz'):
        for b,s in [(b,.055 if b==MAIN else .06) for b in [MAIN]+FULL]+[(b,.14) for b in MID+AXON]+[(int(b),.12 if abs(dz)>12 else .06) for b,x,y,dz in som]:
            c=skins(b,s);n0=len(c['P']);c=keepout(dict(P=c['P'],N=c['N'],a=c['a'],r=c['r']),s,rg);c['b']=np.full(len(c['P']),b,np.int32);G.append(c);say(b,n0,len(c['P']))
        np.savez(O+'out.npz',**{k:np.concatenate([g[k] for g in G]) for k in('P','N','a','r','b')});G=[]
    if not os.path.exists(O+'crowd.npz'):
        ids0=np.load(OUTD+'/crowd.npz')['ids'];C=Crowd();a=C.see(WC,FAR,AP*FAR/ZF,120,FAR+330,30);say('nodes',len(a['P'])/1e6);ids,inv=np.unique(a['b'],return_inverse=True);par=a['par'];l=np.where(par>=0,np.linalg.norm(a['P']-a['P'][np.maximum(par,0)],axis=1),0);z=a['z']-FAR
        near=np.bincount(inv,l*(np.abs(z)<45));big=np.bincount(inv,l*(a['r']>.9));used=[MAIN]+FULL+MID+AXON+[int(s[0]) for s in som];ok=(big<90)&~np.isin(ids,used);r=rg.random(len(ids));new=ids[ok&((r<.012)|((near>120)&(r<.045)))];lit=np.union1d(ids0,new);say('cells',len(ids),'old',len(ids0),'new',len(new))
        m13,z13=inside13(a['P']);old=np.isin(a['b'],ids0);k=np.isin(a['b'],lit)&((~old)|(m13>-30));s=np.where(k,np.clip(np.abs(z)*.045/3.2,.16,1.3),0)
        X,N,A,J,R=_tube(a['P'].astype(np.float64),a['r'].astype(np.float64),a['par'],s.astype(np.float64),1);cell=a['b'][J];m,_=inside13(X);w=np.where(old[J],np.clip((m-0)/30,0,1),np.clip((m+40)/160,0,1)).astype(np.float32);u=w>0;X,N,A,J,R,cell,w=[q[u] for q in(X,N,A,J,R,cell,w)];say('patches',len(X)/1e6)
        # long branches and beads, as trunk.py finds them
        tr=np.zeros(len(a['P']),np.float32);bt=tr.copy();exec(open('/home/user/lantern-engine/one_drop/scenes/brain/trunk.py').read().split('z=np.load')[0].split('as tree')[1].replace('(cache=True)',''))
        Q=np.load(D+'/lines_b.npy',mmap_mode='r');AL=np.load(D+'/lines_P.npy',mmap_mode='r');RP=np.load(D+'/lines_par.npy',mmap_mode='r');RR=np.load(D+'/lines_r.npy',mmap_mode='r');B=np.asarray(Q);chg=np.flatnonzero(np.diff(B))+1;s0=np.r_[0,chg];e0=np.r_[chg,len(B)];pos={int(B[i]):(i,j) for i,j in zip(s0,e0)};del B
        T=np.zeros(len(X),np.uint8);BT=T.copy();o=np.argsort(cell,kind='stable');st=np.searchsorted(cell[o],lit);en=np.searchsorted(cell[o],lit,side='right');BL=[]
        for i,b in enumerate(lit):
            k=o[st[i]:en[i]]
            if not len(k):continue
            i0,i1=pos[int(b)];p=np.asarray(AL[i0:i1]).astype(float);r=np.asarray(RP[i0:i1]).astype(np.int64);r=np.where(r>=0,r-i0,-1);dn=tree(p,r)[3];j=cKDTree(p).query(X[k])[1];v=np.clip((dn[j]-4)/26,0,1);T[k]=255*v*v*(3-2*v);q=np.log(np.asarray(RR[i0:i1]).astype(float));sm=wide(q,r,60);ne=wide(q,r,3);g=np.clip((ne-sm-.38)/.3,0,1)*np.clip((np.exp(ne)-.18)/.1,0,1)*np.clip((1.3-np.exp(ne))/.4,0,1);BT[k]=255*g[j]
        np.savez(O+'crowd.npz',P=X,N=N,a=A,r=R,w=w,tr=T,bt=BT,cell=np.searchsorted(lit,cell).astype(np.uint16),ids=lit,z=(CAM.see(X)[2]).astype(np.float32));say('crowd done',(BT>128).mean())
    import resource;say('GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
