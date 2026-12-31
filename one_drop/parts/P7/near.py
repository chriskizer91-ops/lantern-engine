"""The galaxies near the camera at still 11, made to move. For P6 (coming in) and P7 (going out): the same function on both sides of 193.9 s.
The trap: at their true distances (0.8 to 4 million parsecs) the camera, which here backs away 20 million parsecs a second, would pass each of them within ONE frame.
So their pace is cheated, not their look: each one moves as if it stood `slow(z)` away (75 to 165 Mpc). At still 11 itself place, size and light are exactly those of the still.
Before 193.9 they come in past the lens from the sides, one after another over about 6 seconds; after it they shrink towards the middle.
   from parts.P7.near import Near      (or put parts/P7 on sys.path)
   N=Near(scale=1.)                    1. = 1920 wide, .5 = 960 wide
   L=N.light(D,f,seen=None)            D: camera distance from home in Mpc (223 at still 11), f: focal length in 1920-wide pixels (2317.65 at still 11) → linear light (h,w,3), as river11.py has it before it is laid over the far galaxies
   I=over(I,L)                         lays it over them the way river11.py does"""
import os,sys,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ONE=os.path.abspath(HERE+'/../..');sys.path[:0]=[ONE,ONE+'/scenes/web'];CACHE=ONE+'/data/parts/P7';os.makedirs(CACHE,exist_ok=True)
D11=223.;F11=960/np.tan(np.radians(22.5))
slow=lambda z:75*(np.asarray(z,float)/.76)**.16            # true distance → distance that sets the pace (Mpc): .76→75, 4.4→99, 30→135, 104→165 (P6's wish, agreed: they slide in over 2 s and leave at a quarter a second)
def table():
    """every near galaxy of still 11: x, y, width of the whole photograph in pixels, turn, mirrored, light, true distance, photograph (small, already developed)"""
    p=CACHE+'/near.npz'
    if not os.path.exists(p):
        argv=sys.argv;sys.argv=['x'];import river11 as R;sys.argv=argv;kw=R.DONE;P=lambda k,v:float(kw.get(k,v));cam=R.camera(1920);rows=[];pics=[];real=R.lay
        def note(I,a,x,y,w,ang,mir,gain,soft):rows.append([x,y,w,ang,mir,gain]);n=min(a.shape[0],int(2.2*w)+8,512);pics.append(cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA).astype(np.float16) if n<a.shape[0] else a.astype(np.float16));z.append(note.z)
        z=[];R.lay=note;H=R.HERO;note.z=0
        R.near(cam,P);k=len(rows)
        for i,s in enumerate(R.STAND):z[i]=H['kpc'][s[3]]/1e3*R.FF/rows[i][2]
        # the smaller ones: river11.stream tells their distance only in its list, so read it from the photograph's true width
        S=np.load(R.D+'/sprites.npz');o=R.photo;R.photo=lambda a,st,sat:(setattr(R,'last',a),o(a,st,sat))[1];kp={S['A'][i].tobytes():float(S['kpc'][i]) for i in range(len(S['kpc']))}
        def note2(I,a,x,y,w,ang,mir,gain,soft):note.z=kp[R.last.tobytes()]/1e3*R.FF/w;note(I,a,x,y,w,ang,mir,gain,soft)
        R.lay=note2;R.stream(cam,P);R.lay=real;R.photo=o;m=max(q.shape[0] for q in pics);off=np.cumsum([0]+[q.size for q in pics]);np.savez(p,rows=np.array(rows,float),z=np.array(z),n=[q.shape[0] for q in pics],off=off,pix=np.concatenate([q.ravel() for q in pics]))
    q=np.load(p);n=q['n'];return q['rows'],q['z'],[q['pix'][q['off'][i]:q['off'][i+1]].reshape(n[i],n[i],3).astype(np.float32) for i in range(len(n))]
class Near:
    def __init__(s,scale=1.):
        s.rows,s.z,A=table();s.s=scale;s.ze=slow(s.z);s.pyr=[]
        for a in A:
            L=[a]
            while L[-1].shape[0]>12:b=cv2.GaussianBlur(L[-1],(0,0),.7);L.append(cv2.resize(b,(b.shape[0]//2,)*2,interpolation=cv2.INTER_AREA))
            s.pyr.append(L)
    def place(s,D,f=F11):
        """where each one stands: x, y (1920-wide pixels), size relative to the still. size 0 = behind the lens"""
        z=s.ze+(D-D11);k=np.where(z>s.ze*.02,s.ze/np.maximum(z,1e-6),0)*f/F11;return 960+(s.rows[:,0]-960)*k,402+(s.rows[:,1]-402)*k,k
    def light(s,D,f=F11,seen=None):
        """seen: how much of each one's light arrives (n,), if some should fade"""
        w,h=round(1920*s.s),round(804*s.s);I=np.zeros((h,w,3),np.float32);x,y,k=s.place(D,f)
        for i in np.argsort(-s.ze):
            r=s.rows[i];wd=r[2]*k[i]*s.s;g=(1. if seen is None else seen[i])*r[5]
            if k[i]<=0 or g<=.002 or not(-wd<x[i]*s.s<w+wd and -wd<y[i]*s.s<h+wd) or wd>3*w:continue
            L=s.pyr[i];l=0
            while l<len(L)-1 and L[l+1].shape[0]>=1.6*wd:l+=1
            put(I,L[l],x[i]*s.s,y[i]*s.s,wd,r[3],bool(r[4]),g,s.s)
        N=I*.4;return np.maximum(N+.7*(N-cv2.GaussianBlur(N,(0,0),max(1.6*s.s,.5))),0)
def put(I,a,x,y,w,ang,mir,gain,s=1.):
    n=a.shape[0];k=w/n;a=a[:,::-1] if mir else a;a=cv2.GaussianBlur(a,(0,0),max(.01,.30/k)) if k<1 else a;t=np.radians(ang);m=int(np.ceil(w*1.05))+6;c,q=k*np.cos(t),k*np.sin(t);xa,ya,xb,yb=max(int(np.floor(x-m/2)),0),max(int(np.floor(y-m/2)),0),min(int(np.floor(x-m/2))+m,I.shape[1]),min(int(np.floor(y-m/2))+m,I.shape[0])
    if xb<=xa or yb<=ya:return
    M=np.array([[c,-q,0],[q,c,0]]);cc=(n-1)/2;M[:,2]=[x-xa-.5-(c-q)*cc,y-ya-.5-(q+c)*cc];I[ya:yb,xa:xb]+=cv2.warpAffine(a,M,(xb-xa,yb-ya),flags=cv2.INTER_LINEAR)*gain
def over(I,N):l=np.clip(N.max(-1,keepdims=True)/.05,0,1);return I-.75*l*np.minimum(I,N)+N          # river11.py: I*(1-.75*l)+N. min() because small ones now pass in front of the bright river, where the old way punched dark holes
if __name__=='__main__':
    import time;t=time.time();N=Near();print('table',time.time()-t,len(N.z),'true Mpc',np.sort(N.z)[:12].round(2),'pace',np.sort(N.ze)[[0,5,11,50,-1]].round(1));t=time.time();L=N.light(223.);print(time.time()-t);import film
    for D in(150,170,185,200,210,223,235,260,300):
        t=time.time();L=N.light(float(D));cv2.imwrite(f'/tmp/claude-0/s/325160146313/scratchpad/P7/near_{D}.jpg',cv2.resize(film.look(L),(960,402),interpolation=cv2.INTER_AREA)[...,::-1]);print(D,round(time.time()-t,2))
