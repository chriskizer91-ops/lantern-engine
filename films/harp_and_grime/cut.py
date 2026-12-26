"""the edit of Harp and Grime: takes the pictures that film.py has drawn and cuts them to the song.  quick to change: nothing is drawn again.
   python3 cut.py still 13.6 36.5 ...      python3 cut.py go out.mp4 [from to]       ROUGH=1 for the small pictures"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import film as F_;from film import *;from edit import Edit,hump
W2,H2=(1280,720) if ROUGH else SIZE;HIT0=round(HIT*FPS)/FPS-1e-4;VD=ROOT+('/out/whale/rough' if ROUGH else '/out/whale/film')
SPARE=os.environ.get('SPARE',ROOT+'/out/whale/keep')
class Reel:
    """any picture of the film, by its time"""
    def __init__(s):s.L=[(a,b,n) for n,c,a,b in cuts()+extras()];s.C={}
    def __call__(s,t):
        f=int(round(t*FPS))
        for a,b,n in s.L:
            if a<=f<b:break
        else:return np.zeros((H2,W2,3),np.uint8)
        i=a+(f-a)//60*60;k=(n,i)
        if k not in s.C:
            if len(s.C)>1:s.C.pop(next(iter(s.C)))
            q=f'{VD}/{n} {i:05d}.mp4';q=q if os.path.exists(q) else f'{SPARE}/{n} {i:05d}.mp4';v=cv2.VideoCapture(q);o=[]      # SPARE: a rough picture where the final one is not drawn yet
            while True:
                g,im=v.read()
                if not g:break
                o.append(im if im.shape[1]==W2 else cv2.resize(im,(W2,H2),interpolation=cv2.INTER_CUBIC))
            s.C[k]=o
        else:s.C[k]=s.C.pop(k)
        o=s.C[k];return o[min(f-i,len(o)-1)] if o else np.zeros((H2,W2,3),np.uint8)
# ── what is on the screen: (from, to, where it comes from).  everything else is simply itself
FLASHBACK=[(34.14,34.78,160.0),(34.78,35.00,13.60),(35.00,35.21,29.70),(35.21,35.43,33.10),(35.43,35.64,19.60),(120.43,120.70,86.60),(150.24,150.8,170.0)]
STUTTER=[(60.62,60.83,2),(84.29,84.50,2),(101.18,101.39,3),(108.0,108.16,2)]          # grime: the end of a phrase catches and repeats
def where(t):
    for a,b,c in FLASHBACK:
        if a-1e-4<=t<b-1e-4:return c+(t-a)
    for a,b,n in STUTTER:
        if a-1e-4<=t<b-1e-4:return a+(round((t-a)*FPS)%n)/FPS
    return t
# ── the blows: when, where in the picture, how hard, colour split, ring
BLOW=[(13.50,(.50,.42),1.,1),(33.06,(.40,.62),.75,1),(36.24,(.50,.50),.55,0),(40.57,(.50,.60),.45,0),(43.13,(.56,.70),.65,1),(46.27,(.48,.62),.85,1),(67.60,(.50,.50),.85,1),(69.92,(.50,.50),.8,1),(81.13,(.50,.45),.6,0),(94.64,(.40,.62),.5,0),(113.87,(.50,.50),.26,1),(HIT0,(.50,.55),1.1,0),(125.06,(.40,.35),.4,0),(128.44,(.30,.35),.5,0),(135.2,(.6,.3),.4,0),(138.59,(.50,.62),.90,1),(149.41,(.50,.68),.34,1)]
HOLES=[(37.19,40.57),(64.22,67.60),(77.74,81.12),(91.26,94.64),(118.30,121.60),(131.82,135.20)]
CRACKED=[(81.12,87.88),(94.64,108.16)]           # while the harp is distorted, the picture itself breaks
def dip(t,a,b,c,d):return ss(a,b,t)*(1-ss(c,d,t))
_n=[None]
def harp(t):
    """the last strong notes: (number, seconds ago, how strong)"""
    if _n[0] is None:_n[0]=[(i,a,q) for i,(a,k,q) in enumerate(dr().notes) if q>.50]
    return [(i,t-a,q) for i,a,q in _n[0] if 0<=t-a<.9]
def look_at(E,t):
    d=dr();z=1.;sp=0.;sm=0.;gain=1.;bl=0.;R=[];sx=sy=0.;at=[.5,.5];tw=0.
    # every bass note is felt a little, the big blows are felt in the stomach
    calm=t<13.4 or t>141.9
    if not calm:
        for a,q in d.lows:
            u=t-a
            if 0<=u<.8 and q>.45:k=q*hump(u,.012,.16);z+=.030*k;sp+=2.6*k;sx+=3.2*k*math.sin(t*83+a);sy+=3.6*k*math.cos(t*71+a)
    for a,c,q,ring in BLOW:
        u=t-a
        if 0<=u<2.2:
            k=q*hump(u,.010,.24);z+=.115*k;sp+=11*q*hump(u,.008,.15);sm+=.22*q*hump(u,.008,.11);bl+=.52*q*hump(u,.010,.30);gain*=1+.45*q*hump(u,.006,.13);sx+=15*k*math.sin(t*67+a);sy+=17*k*math.cos(t*59+a);tw+=1.3*k*math.sin(t*41+a);at=[at[0]+(c[0]-.5)*min(k*2,1),at[1]+(c[1]-.5)*min(k*2,1)]
            if ring:r=.05+1.25*(1-math.exp(-u*1.7));e=math.exp(-u*2.1)*min(u/.03,1);R.append((c[0],c[1],r,.045+.05*u,46*q*e,.30*q*e));r2=r-.16;r2>.04 and R.append((c[0],c[1],r2,.03,24*q*e,.12*q*e))
    # slow push inwards while something is about to happen
    for a,b,q in((11.4,13.50,.07),(35.64,36.24,.05),(41.4,43.13,.05),(44.6,46.27,.05),(66.,67.55,.06),(118.6,121.6,.0),(137.2,138.55,.0)):
        if a<t<b:z+=q*((t-a)/(b-a))**2.2
    p=dict(zoom=z,at=tuple(at),turn=tw,shake=(sx*W2/1280,sy*W2/1280),split=sp,smear=min(sm,.5),rings=R,bloom=min(bl,1.2),gain=gain)
    # dark before the blow
    dk=max(dip(t,13.02,13.40,13.49,13.50),dip(t,67.05,67.45,67.59,67.60),.80*dip(t,35.95,36.18,36.22,36.24),.55*dip(t,40.2,40.5,40.55,40.57),.6*dip(t,42.7,43.05,43.11,43.13),.45*dip(t,46.0,46.22,46.25,46.27),1.*dip(t,37.09,37.19,37.20,37.62))
    if dk>0:p['gain']*=1-dk
    # in the holes the colour drains out, and comes back with the drums
    s=1.
    for a,b in HOLES:s-=.62*dip(t,a,a+.5,b-.02,b+.06)
    p['sat']=s*(1+.18*min(bl,1.))
    if s<.9:p['tint']=(1-.10*(1-s),1.,1+.06*(1-s))
    # the frame: narrow in the verses, a little narrower each time the world stops, and then it opens
    b=.098
    for i,(a,c) in enumerate(HOLES[:5]):b+=(.030+.010*i if i<4 else .022)*dip(t,a,a+1.4,c-.02,c+.10)
    u=t-HIT0;o=1-math.exp(-u/.05)*(1+u/.05) if u>0 else 0.;p['bars']=max(b*(1-o),0.)
    if t>141.9:p['bars']=.098*ss(147.4,149.2,t)
    # the harp breaks the picture
    for a,b in CRACKED:
        if a<=t<b and not 96.9<t<98.02:
            H=harp(t)
            if H:
                i0=H[0][0]//5;C=E.ice(20+i0%6,((.36,.42,.58,.64,.5,.45)[i0%6],(.45,.55,.40,.52,.6,.38)[i0%6]),58,.40);h=np.zeros(C.n)
                for i,u,q in H:r=np.random.default_rng(900+i).random(C.n);h=np.maximum(h,(r<.34)*(.35+.65*r/.34)*min(q,1.)*hump(u,.018,.24)*1.45)
                if h.max()>.03:p['shards']=(C,h);p['split']=p['split']+4.5*h.max()
    # light that hangs on: when it loops, circles, flies
    e=max(.55*dip(t,98.1,98.6,101.,101.3),.5*dip(t,126.2,127.2,128.3,128.43),.60*dip(t,136.0,136.3,136.8,136.88))
    if e>.02:p['echo']=e
    # in through the hole
    if t<6.4:p['bars']=.098*ss(4.4,6.2,t)
    if 2.9<t<3.40:p['smear']=.28*ss(2.95,3.35,t);p['gain']=1-ss(3.20,3.38,t)
    if 3.39<=t<6.6:p['hole']=(.5,.5,.27+1.0*ss(3.45,6.4,t)**1.6,min(ss(3.39,3.75,t),1.))
    # its eyes
    if 34.14-1e-4<=t<34.78-1e-4:v=(t-34.14)/.64;p.update(lids=.30*ss(.02,.40,v)*(1-ss(.74,.97,v))+.03*math.sin(v*25)*ss(.1,.4,v)*(1-ss(.6,.9,v)),zoom=1.03,split=3.,bars=0.)
    if 34.78-1e-4<=t<35.64-1e-4:k=min((t-34.78)%.215/.215,1);p.update(zoom=1.22-.10*k,split=9*(1-k)+2,gain=1.12,bloom=.35,sat=.75)
    if 36.24<=t<37.19:
        for a in(36.42,36.67,36.97):
            if 0<=t-a<.3:p['zoom']+=.06*math.exp(-(t-a)*16);p['split']+=8*math.exp(-(t-a)*14);p['smear']=max(p['smear'],.22*math.exp(-(t-a)*14))
        if t>36.97:p['smear']=max(p['smear'],.30*ss(36.97,37.12,t))
    if 97.2<t<98.02:p['smear']=.02+.07*ss(97.2,97.9,t);p['split']+=3*ss(97.2,97.8,t);p['gain']=1-.42*ss(97.45,97.75,t);p['bloom']=0.        # ribs going by must not flicker
    if 120.43-1e-4<=t<120.70-1e-4:p.update(sat=.8,zoom=1.05+.1*(t-120.43),split=5.,gain=.9)
    if 150.05<t<150.24:p['gain']=0.
    if t>=150.24-1e-4:p.update(rings=[],sat=1.05,zoom=1.,gain=min((t-150.24)/.05,1)*(1-ss(150.70,150.80,t)),bars=.098)
    return p
def picture(E,R,t):
    im=R(where(t))
    if t>=150.24-1e-4:im=im[...,::-1].copy();im=cv2.LUT(im,np.stack([np.clip(np.arange(256)*k,0,255) for k in(1.05,.80,.62)],1).astype(np.uint8)[None])       # not amber: this one's eye is blue
    p=look_at(E,t);u=t-HIT0
    if 0<=u<.95:
        q={**p,'bars':0.};B=E(im,q);A=R(HIT0-1/FPS+.001);C=E.ice(77,(.70,.14),120,.36);o=E.burst(A,B,C,u);b=int(round(p['bars']*H2))
        if b:o[:b]=0;o[-b:]=0
        return o
    if -.17<=u<0:C=E.ice(77,(.70,.14),120,.36);k=ss(-.17,0,u);p['shards']=(C,(C.dist<k*.8)*.10*k)
    return E(im,p)
def note(im,t):
    if not ROUGH:return im
    n=next(q[0] for q in cuts() if q[2]<=round(t*FPS)<q[3]);s=f'{n.split()[0]}   {int(t//60)}:{t%60:04.1f}';im=im.copy();cv2.putText(im,s,(24,704),0,.72,(0,0,0),5,16);cv2.putText(im,s,(24,704),0,.72,(225,215,205),1,16);return im
def go(out,a=0.,b=END):
    E=Edit(W2,H2);E.blue=0;R=Reel();p_=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W2}x{H2}','-r',str(FPS),'-i','-','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',SONG,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(round(a*FPS),round(b*FPS)):p_.stdin.write(np.ascontiguousarray(note(picture(E,R,f/FPS),f/FPS)).tobytes())
    p_.stdin.close();return p_.wait()
if __name__=='__main__':
    if sys.argv[1]=='still':
        E=Edit(W2,H2);E.blue=0;R=Reel();I=[cv2.resize(note(picture(E,R,round(float(t)*FPS)/FPS),float(t)),(640,360),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]];I+=[I[0]*0]*(-len(I)%3);cv2.imwrite(VD+'/cut.jpg',np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]),[1,90])
    else:go(sys.argv[2],*map(float,sys.argv[3:5]))
