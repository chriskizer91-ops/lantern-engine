import sys,os,time
HH='/tmp/claude-0/s/937269759220/scratchpad/hollow';O='/tmp/claude-0/s/937269759220/scratchpad/quality';os.environ['HOLLOW']=os.path.realpath('/home/user/chriskizer91-ops/digital-studio-/terror/places/ready/hollow');os.environ['OUT']=O+'/out';sys.path.insert(0,HH+'/films/bitcrushed_terror')
exec(open(HH+'/base.py').read())
exec('\n'.join(l for l in open(HH+'/scripts/find1.py').read().split('\n') if l.startswith(('from','import','z=','gx','gz','HF','X','def lev'))))if 0 else None
for l in open(HH+'/scripts/try1.py').read().split('\n'):
    if l.startswith(('S1=','def fw','def rt','def crouch','def key','from','import')) or 'Pose_=' in l:exec(l)
clean();y=math.radians(95);P=crouch(S1,y);P.gaze=gazeto(P,S1+fw(y)*.55+A([0,-.12,0]));him(P);key(P,1.9,side=-.3);w.commit()
e=A([1.865,.313,1.396]);cam=look(e,A([.749,.181,1.683]),42,lens=.004,focus=float(np.linalg.norm(e-S1)-.08),near=.3)
def go(name,W,Hh,spp,lit,looks=2):
    t=time.time();c=time.process_time();x=w.shot(cam,W,Hh,spp,lit=lit,looks=looks);g=grade(x,1.15,grain=0.);
    if W!=1920:g=cv2.resize(g,(1920,1080),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{O}/{name}.png',g[...,::-1]);print(name,f'{time.time()-t:.1f}s wall {time.process_time()-c:.1f}s cpu',flush=True)
go('A_usual',1920,1080,3,(960,540))
go('B_light1080_edges4k',3840,2160,4,(1920,1080),1)
go('C_all4k',3840,2160,4,None)
