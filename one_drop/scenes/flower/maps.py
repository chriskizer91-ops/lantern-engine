"""the pictures on the skins and the light of the woods. python3 maps.py [skins] [world]"""
import sys,pickle,numpy as np,cv2,math;H='/home/user/lantern-engine/one_drop';sys.path[:0]=[H,H+'/scenes/flower'];import plant as p,grow as G,os
D=H+'/data/flower';M=D+'/maps';os.makedirs(M,exist_ok=True);cv2.setNumThreads(2)
def world(name='rainforest_trail',turn=0.,out='world',w=4096,mist=.8):
    """a real wood (Poly Haven, CC0), its light turned into this dawn: gold round the sun, violet away from it, darker ground, and morning mist that lies in uneven banks and swallows parts of the trees"""
    import OpenEXR
    I=cv2.imread(f'{D}/hdri/{name}_4k.hdr',-1)[...,::-1].astype(np.float32);h=w//2;I=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA) if I.shape[1]>w else I
    u=(np.arange(w)+.5)/w;v=(np.arange(h)+.5)/h;az=(.5-u)*2*np.pi;al=(.5-v)*np.pi;ca=np.cos(al)[:,None];d=np.stack([ca*np.cos(az),ca*np.sin(az),np.repeat(np.sin(al)[:,None],w,1)],-1).astype(np.float32)
    I=np.roll(I,int(turn/360*w),1);L=I@np.array([.2126,.7152,.0722],np.float32);el=np.degrees(np.arcsin(np.clip(d[...,2],-1,1)));daz=np.degrees(np.arccos(np.clip(d@G.SUN.astype(np.float32),-1,1)))
    q=.55/np.percentile(L[np.abs(el)<14],82);I=I*q;L=L*q                                   # the brightest fifth of the wood at eye level sets the level
    I=L[...,None]+(I-L[...,None])*np.where(el<-3,.62,.34)[...,None]                        # calmer greens
    L=np.maximum(L,1e-4);k=(L/.35);k=np.where(k>1,1+np.log(np.maximum(k,1))*.40+.30*np.maximum(k-1.6,0)**.85,k**1.35);k=np.minimum(k,9);I=I/L[...,None]*(k*.35)[...,None]                  # gaps between the leaves stay bright, so the lens makes round lights of them
    s=lambda a,b,x:p.ss(a,b,x).astype(np.float32)
    air=s(.10,.75,L/.35)[...,None]                                                                                       # bright mist carries the gold, dark trunks against it do not
    amb=np.array([.32,.315,.66],np.float32)*(.27+.22*s(0,50,el))[...,None]*(1-.75*np.exp(-(daz/40)**2))[...,None];warm=(np.array([1.,.55,.13],np.float32)*(3.0*np.exp(-(daz/17)**2)+2.9*np.exp(-(daz/38.5)**2))[...,None]+np.array([1.,.64,.38],np.float32)*(.09*np.exp(-(daz/80)**2))[...,None])*(.12+.88*air)
    amb=amb*(1+.40*s(48,72,daz))[...,None];warm=warm*(1-.65*s(48,68,daz))[...,None]                                     # away from the sun the shade turns violet
    warm=warm+np.array([1.,.70,.40],np.float32)*(1.25*s(95,150,daz))[...,None]                       # the trees behind the lens stand in full sun and throw gold back
    I=I*(amb+warm);I*=(1-.62*s(6,-14,el))[...,None]
    # mist: lies low, in banks. what is far and bright sinks into it first, the near dark trunk straight ahead stands before it
    azd=np.degrees(np.arctan2(d[...,0],d[...,1]))[h//2];W1=p.Waves(np.random.default_rng(5),16,60,30,aniso=(1.6,.55));W2=p.Waves(np.random.default_rng(8),6,20,30,aniso=(1.5,.6));A_,E_=np.meshgrid(azd[::8],el[::8,0]);b=1/(1+np.exp(-(W1(A_,E_)*1.5+W2(A_,E_)*.7-.1)*2.2));b=cv2.resize(b.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    near=np.exp(-(np.maximum(np.abs(azd-.0)-3.2,0)/1.6)**2)[None]*.8                                                      # the trunk behind the flower is close
    thick=mist*b*np.exp(-np.maximum(el-9,0)/9.-np.maximum(.5-el,0)/3.6)*(1-near)*(.35+.65*s(.02,.30,L/.35));fog=np.array([.115,.098,.170],np.float32)+np.array([.95,.50,.14],np.float32)*(.62*np.exp(-(daz/30)**2)+.10*np.exp(-(daz/62)**2))[...,None];I=I*(1-.72*thick[...,None])+fog*(.72*thick)[...,None]
    haze=np.exp(-np.abs(el-1.5)/7.5)[...,None]*(np.array([.040,.036,.068],np.float32)+np.array([.36,.21,.07],np.float32)*(np.exp(-(daz/30)**2))[...,None]);I=I+haze*.42*(1-.55*near[...,None])+np.array([.008,.006,.0145],np.float32)*(near*s(-14,-7,el))[...,None]
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':I.astype(np.float16)}).write(f'{M}/{out}.exr');return I
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or 'skins' in a:
        P=pickle.load(open(D+'/plant_c.pkl','rb'))
        for i,q in enumerate(P['place']):p.petal_map(np.random.default_rng(900+i),f'{M}/petal{i}.png',res=.010 if i<2 else .016,Lt=16,rt=2.2,age=q['age'])
        p.petal_map(np.random.default_rng(950),f'{M}/bud.png',res=.02,age=.05)
        for i,(n,m,r,rim,mids) in enumerate(P['leaf']):p.leaf_map(f'{M}/leaf{i}.png',np.random.default_rng(70+i),rim,mids,size=100.,res=4096 if i==0 else 2560,nsec=8 if i==0 else 7);print(i,n)
    if not a or 'world' in a:
        t=float(a[a.index('world')+1]) if 'world' in a and len(a)>a.index('world')+1 else 0.;I=world(turn=t,out='world' if 'try' not in a else 'world_try')
        from kit import film
        cv2.imwrite(M+'/world.jpg',(film(cv2.resize(I,(1600,800),interpolation=cv2.INTER_AREA),0.)*255)[...,::-1])
