"""the light of the wood's surfaces, as in still 03 (the finishing touches of scenes/woods/mist.py, told as places in the wood so that they stay where they are), and how key pictures are kept on disk. used by woodkeys.py (drawing) and mix.py (reading). needs nothing but numpy, cv2, pyoidn, scenes/woods/place.py"""
import os,math,numpy as np,cv2,path as WAY,place as P0
K=dict(near=.18,thick=.0105,low=0.,hs=.75,wisp=1.35,g=.70,sun=68.,beam=1.,amb=.25,sky=.50,scatter=.03,ev=.13,far=95.,att=.35,sunr=1.,sung=.71,sunb=.38,sr=.84,sg=.86,sb=1.28,ar=.50,ag=.43,ab=1.65,tower=.34,tx=6.55,km=2.6,ty=1.6,yaw=28,win=0.,shaft=.12,sw=.12,ring=.75,rw=1.0,gap=.20,gx0=1085,gx1=1400,fill=1.,fr=.80,fg=.84,fb=1.15,rim=.75,corner=.45,soft=1.4,halo=.7,hero=1.5,hg=.62,hb=.30,air=1.9,afar=.8,contrast=1.45,colour=1.27,bloom=.07,vig=.14)   # K of scenes/woods/mist.py
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SC=np.array([K['sunr'],K['sung'],K['sunb']])*K['sun'];SK=np.array([K['sr'],K['sg'],K['sb']])*K['sky'];FLL=np.array([K['fr'],K['fg'],K['fb']])*K['fill'];EXT=math.exp(-K['att']*.045*30)
def off_axis(P):q=P-P0.FLOWER;al=q@P0.SUN;return al,np.sqrt(np.maximum((q*q).sum(-1)-al*al,0))
def shade(k,al,rho):return 1-k['ring']*sm(k['sw']*1.1,k['sw']*2.6,rho)*(1-sm(k['rw']*.55,k['rw']*1.6,rho))*(1-sm(5.,9.,al))
def points(dep,c,part=None):
    """picture + distances → places in the wood. part = x0,y0,W,H if dep is a piece of a picture W x H"""
    h,w=dep.shape;x0,y0,W,H=part or(0,0,w,h);x=((np.arange(w)+x0+.5)/W-.5)*2*c['tan'];y=(.5*H/W-(np.arange(h)+y0+.5)/W)*2*c['tan'];X,Y=np.meshgrid(x.astype(np.float32),y.astype(np.float32));R=c['R'].astype(np.float32);return c['eye'].astype(np.float32)+dep[...,None]*(X[...,None]*R[0]+Y[...,None]*R[1]+R[2])
def in3(P):
    """where still 03 shows these places: x,y in its 1920 x 804 points, distance ahead"""
    q=(P-WAY.EYE3)@WAY.R3.T;z=np.maximum(q[...,2],.05);return 960+q[...,0]/z*P0.FPX,402-q[...,1]/z*P0.FPX,q[...,2]
def denoise(c,a,n):
    from pyoidn import denoise as D;D=D.denoise if hasattr(D,'denoise') else D;f=lambda x:np.ascontiguousarray(x.astype(np.float32));a2=D(f(np.clip(a,0,1)),quality='high');return np.asarray(D(f(c),f(a2),f(np.clip(n,-1,1)),hdr=True,clean_aux=False,quality='high'))
def surface(L,dep,c,alb=None,nor=None,part=None):
    k=K;P=points(np.minimum(dep,95),c,part);al,rho=off_axis(P);px,py,z3=in3(P);u=(px-960)/1920;v=(402-py)/1920
    su=L['sun']*SC*EXT*shade(k,al,rho)[...,None]*(1-k['corner']*(1-sm(-.5+60/1920,-.5+230/1920,u))*(1-sm(-.12,-.05,v)))[...,None]
    hero=(np.linalg.norm(P-P0.FLOWER,axis=-1)<.09)[...,None];dF=np.hypot(px-.478*1920,py-.515*804)[...,None];cap=np.where(hero,12.,k['soft']+(6.-k['soft'])*sm(200,460,dF));su=np.where(hero,su*k['hero']*np.array([1.25,k['hg'],k['hb']]),su);lu=su.max(-1,keepdims=True);kn=cap*.5;su=su*(np.where(lu<kn,lu,kn+kn*(1-np.exp(-(lu-kn)/kn)))/np.maximum(lu,1e-6))
    q=su+L['sky']*SK+L['air']*(k['afar']+(k['air']-k['afar'])*(1-sm(13,30,z3)))[...,None]+L['fill']*FLL+L['rim']*SC*EXT*k['rim']
    if alb is not None:lum=q.mean(-1).astype(np.float32);med=cv2.medianBlur(lum,3);hot=lum>7*med+.8;q=np.where(hot[...,None],q*(med/np.maximum(lum,1e-6))[...,None],q);q=denoise(q,alb*np.where(dep>94,0,1)[...,None],nor)
    return np.maximum(q,0).astype(np.float32)
# ---------------------------------------------------------------- on disk: OpenEXR, light as DWAB (nobody sees what it leaves out), cover in 256 steps, distances with the last bits left out
def _short(x,bits):q=x.astype(np.float16).view(np.uint16);r=1<<bits;return np.ascontiguousarray((np.minimum(q.astype(np.uint32)+r//2,0x7bff)//r*r).astype(np.uint16).view(np.float16))
def store(f,c,a,z,part,level=30.):
    import OpenEXR;z=np.where(a>.02,z,0) if a is not None else z;a=np.ones(z.shape,np.float32) if a is None else a;d={'A':_short(np.round(np.clip(a,0,1)*255)/255,0),'Z':_short(np.minimum(z,6e4),1),**{k:np.ascontiguousarray(np.clip(np.nan_to_num(c[...,i]),0,6e4).astype(np.float16)) for i,k in enumerate('RGB')}}
    OpenEXR.File({'compression':OpenEXR.DWAB_COMPRESSION,'type':OpenEXR.scanlineimage,'dwaCompressionLevel':float(level),'part':','.join(str(int(v)) for v in part)},{k:OpenEXR.Channel(v) for k,v in d.items()}).write(f+f'.{os.getpid()}');os.replace(f+f'.{os.getpid()}',f)
def load(f):
    """→ light × cover (h,w,3), cover, distance ahead (0 where there is nothing), part"""
    import OpenEXR;q=OpenEXR.File(f,separate_channels=True);c=q.channels();return np.stack([c[k].pixels for k in 'RGB'],-1).astype(np.float32),c['A'].pixels.astype(np.float32),c['Z'].pixels.astype(np.float32),tuple(int(v) for v in q.header()['part'].split(','))
