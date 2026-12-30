import sys,os,time
HH='/tmp/claude-0/s/937269759220/scratchpad/hollow';O='/tmp/claude-0/s/937269759220/scratchpad/quality';os.environ['HOLLOW']=os.path.realpath('/home/user/chriskizer91-ops/digital-studio-/terror/places/ready/hollow');os.environ['OUT']=O+'/out';sys.path.insert(0,HH+'/films/bitcrushed_terror')
exec(open(HH+'/base.py').read())
def grid(name,L,cols=3,wd=640):
    h=int(wd*9/16);r=(len(L)+cols-1)//cols;o=np.zeros((r*h,cols*wd,3),np.uint8)
    for i,(t,g) in enumerate(L):
        q=cv2.resize(g,(wd,h),interpolation=cv2.INTER_AREA).copy();cv2.putText(q,str(t),(8,22),0,.55,(0,0,0),3,cv2.LINE_AA);cv2.putText(q,str(t),(8,22),0,.55,(255,255,255),1,cv2.LINE_AA);o[i//cols*h:i//cols*h+h,i%cols*wd:i%cols*wd+wd]=q
    cv2.imwrite(f'{O}/{name}.png',o[...,::-1])
c0=A([-.378,.245,.764]);n0=A([.068,0,.998]);s0=A([n0[2],0,-n0[0]])
def stair(slot=3,hairs=9000,k=1.12):
    L=[]
    for (dx,dy,R,sd_) in((-.010,-.045,.064,1),(.030,.018,.058,2),(-.022,.075,.046,3),(.018,.118,.034,4)):
        at=c0+s0*dx+A([0,dy,0]);o=w.probe([at+n0*.16],-n0)[0];p_=o[:3].astype(float) if o[6]>0 and o[6]<.3 else at;L.append(velvet(p_-n0*.006,n0,R*k,sd_,hairs=hairs))
    w.thing(slot,*join(*L));return [c0+s0*dx+A([0,dy,0]) for dx,dy,_,_ in((-.010,-.045,0,0),(.030,.018,0,0),(-.022,.075,0,0),(.018,.118,0,0))]
def suns(az,el,d=2.4,at=None):
    """a low sun: az degrees from the way the fungus faces, towards the far side; el height"""
    a,e=math.radians(az),math.radians(el);v=n0*math.cos(a)*math.cos(e)-s0*math.sin(a)*math.cos(e)+A([0,math.sin(e),0]);return (c0 if at is None else at)+v*d,v
