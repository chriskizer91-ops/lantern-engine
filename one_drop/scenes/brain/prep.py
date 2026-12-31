"""python3 prep.py  → everything the camera can see, as patches, trimmed to what the lens can resolve: data/brain/set/*.npz
camera and choice of cells live here; colour and brightness live in shot.py"""
from cam import *;from cells import _tube
FULL=[11134,11009,13842,35663,46077,24867];MID=[10016,10729,17605,12521];AXON=[10015,10023,10025,10012,10037,10311,10766]      # AXON: only their long arms on the right, on the way to the middle of the brain
os.makedirs(OUTD,exist_ok=True)
def trim(o,base,rg,vol=False,margin=30):
    """drop what the camera cannot see; where the lens blurs, fewer and stronger patches"""
    P=o['P'];x,y,z=CAM.see(P);b=np.abs(AP*(1/ZF-1/np.maximum(z,1)));k=(z>14)&(z<ZF+360)&(x>-b-margin)&(x<W+b+margin)&(y>-b-margin)&(y<H+b+margin)
    s=np.maximum(b*z/CAM.f/(5. if vol else 9.),base);p=np.minimum((base/s)**(3 if vol else 2),1.);
    if vol:p=np.maximum(p,.03)
    k&=rg.random(len(P))<p;return {**{q:v[k] for q,v in o.items() if np.ndim(v) and len(v)==len(P)},'a':(o['a'][k]/p[k]).astype(np.float32)}
if __name__=='__main__':
    rg=np.random.default_rng(1);som=np.load(D+'/somas.npy');J=[(b,.055 if b==MAIN else .06,f'{b}') for b in [MAIN]+FULL]+[(b,.14,None) for b in MID+AXON]+[(int(b),.12 if abs(dz)>12 else .06,f'{int(b)}_s') for b,x,y,dz in som]
    for b,s,ins in J:
        p=f'{OUTD}/{b}.npz'
        if os.path.exists(p):continue
        c=skins(b,s);S0=swc(b);c=trim(dict(P=c['P'],N=c['N'],a=c['a'],r=c['r'],den=np.zeros(len(c['P']),np.uint8),hin=np.zeros(len(c['P']),bool)),s,rg);n1=len(c['P'])
        if ins and os.path.exists(f'{D}/inside/{ins}.npz'):
            o=np.load(f'{D}/inside/{ins}.npz');n=len(o['P']);lo,hi=o['P'].min(0),o['P'].max(0);c['hin']=((c['P']>lo-.3)&(c['P']<hi+.3)).all(1);d=np.clip((212-o['e'].astype(np.float32))/160,0,1);o=trim(dict(P=o['P']+(rg.random((n,3),dtype=np.float32)-.5)*.064,a=(.064**3*o['w']/255.).astype(np.float32),den=(1+254*d).astype(np.uint8)),.064,rg,True)
            _,j=cKDTree(S0[:,:3]).query(o['P'],workers=2);m=len(o['P']);c=dict(P=np.r_[c['P'],o['P']],N=np.r_[c['N'],np.zeros((m,3),np.int8)],a=np.r_[c['a'],o['a']],r=np.r_[c['r'],S0[j,3]].astype(np.float32),den=np.r_[c['den'],o['den']],hin=np.r_[c['hin'],np.ones(m,bool)])
        np.savez(p,**c);say(b,n1,len(c['P']))
    # the crowd: cells chosen by chance, with sparks (signals just passing). real surfaces where they are sharp, fine tubes where the lens blurs them
    if not os.path.exists(OUTD+'/crowd.npz'):
        L=pd.read_pickle(SEEN);rg=np.random.default_rng(4);used=[MAIN]+FULL+MID+[int(s[0]) for s in som];o=L[(L.big<60)&~L.b.isin(used)];o=o[(rg.random(len(o))<.02)|((o.near>40)&(rg.random(len(o))<.05))];ids=np.sort(o.b.values.astype(int));C=Crowd();a=C.see(CAM,ZF,AP,12,ZF+360,30);C=None;t=pd.read_pickle(D+'/table.pkl').set_index('bodyId').mesh
        near=[int(b) for b in o.b[(o.near>25)] if t.get(b,99e6)<14e6 and ZF<200 or t.get(b,99e6)<3e6];say('sharp',len(near),'of',len(ids));many(lambda b:mesh(b),near,8);say('fetched')
        k=np.isin(a['b'],ids)&~(np.isin(a['b'],near)&(np.abs(a['z']-ZF)<22));s=np.where(k,np.clip(np.abs(a['blur'])/CAM.f*a['z']/4,.055,1.),0);X,N,A,J,R=_tube(a['P'].astype(np.float64),a['r'].astype(np.float64),a['par'],s.astype(np.float64),1);cell=a['b'][J];G=[dict(P=X,N=N,a=A,r=R,cell=cell,z=a['z'][J])]
        for b in near:
            c=skin(b,.06);z=CAM.see(c['P'])[2];m=np.abs(z-ZF)<22;c=trim(dict(P=c['P'][m],N=c['N'][m],a=c['a'][m],r=c['r'][m],z=z[m]),.06,rg);c['cell']=np.full(len(c['P']),b);G.append(c)
            try:os.remove(f'{D}/mesh/{b}.ngmesh')
            except OSError:pass
        say('skins');G={k:np.concatenate([g[k] for g in G]) for k in('P','N','a','r','cell','z')};m=(np.isin(a['b'],ids))&(a['r']<.6);w=sparks(G['P'],G['cell'],a['P'][m],a['b'][m],500,3)
        np.savez(OUTD+'/crowd.npz',P=G['P'],N=G['N'],a=G['a'].astype(np.float32),r=G['r'].astype(np.float32),den=(255*w).astype(np.uint8),cell=np.searchsorted(ids,G['cell']).astype(np.uint16),z=G['z'].astype(np.float32),ids=ids);say('crowd',len(ids),len(w))
