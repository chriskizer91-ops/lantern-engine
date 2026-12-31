"""still 05: the Earth from straight above the flower.  python3 pic05.py out=draft w=960 tex=10800 h=16000 fov=75 roll=0 ss=2 [crop=x0,y0,x1,y1 in pixels: only that part, at full size]  name=05_earth writes the still"""
import sys,time,cv2
from earth import *
from kit import *
SCR='/tmp/claude-0/s/325160146313/scratchpad'
a=dict(out='draft',w='1920',tex='10800',h='16000',fov='75',roll='0',ss='3',moon='.007',city='.08',ev='2.3',wind='3',name='',crop='',contrast='1.45',colour='1.12',stars='0',gold='.4',bloom='.06');a.update(q.split('=') for q in sys.argv[1:]);n=lambda k:float(a[k])
w=int(a['w']);h=round(w*804/1920);r=math.radians(n('roll'));cam=Cam(UP*(6371+n('h')),(0,0,0),NORTH*math.cos(r)+EAST*math.sin(r),n('fov'),w,h);t=time.time();T=Tex(int(a['tex']));ss=int(a['ss']);x0,y0,x1,y1=map(int,a['crop'].split(',')) if a['crop'] else (0,0,w,h)
O=[]
for y in range(y0,y1,64):                                                              # in strips, to stay small
    yb=min(y+64,y1);X=((np.arange(x0*ss,x1*ss)+.5)/ss-w/2)/cam.f;Y=(h/2-(np.arange(y*ss,yb*ss)+.5)/ss)/cam.f;X,Y=np.meshgrid(X,Y);d=X[...,None]*cam.R[0]+Y[...,None]*cam.R[1]+cam.R[2];d/=np.linalg.norm(d,axis=-1,keepdims=True)
    day,night,city,q=picture(T,cam.eye,d,kmoon=n('moon'),kcity=n('city'),wind=n('wind'),gold=n('gold'));O.append(cv2.resize(np.dstack([day,night,city,q]),(x1-x0,yb-y),interpolation=cv2.INTER_AREA))
O=np.vstack(O);day,night,city,q=O[...,:3],O[...,3:6],O[...,6:9],O[...,9];disc=2*cam.f*math.tan(math.asin(6371/(6371+n('h'))));print('disc across',round(disc),'px of',h,'high;',round(12742/disc,1),'km a pixel at the edge,',round(n('h')/cam.f,1),'km in the middle;',round(time.time()-t),'s')
I=day+night+city
if n('stars') and not a['crop']:
    c2=Cam(FIXED@cam.eye,(0,0,0),FIXED@cam.R[1],n('fov'),w,h);B=np.zeros_like(I);starfield(B,c2,zero=6.,limit=7.,s=.62);I=I+n('stars')*B*q[...,None]
np.savez_compressed(D+'last05.npz',day=day,night=night,city=city,q=q)
develop(I,a['name'] or a['out'],exposure=n('ev'),contrast=n('contrast'),colour=n('colour'),bloom=n('bloom'),vignette=0 if a['crop'] else .10,folder=None if a['name'] else SCR,keep=bool(a['name']))
