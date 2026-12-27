"""Every cut of a finished film, last picture before | first picture after, with brightness and colour.   python3 cuts.py film.mp4 out.jpg [only]"""
import sys,json,subprocess,cv2,numpy as np
v,o=sys.argv[1:3];C=json.load(open(__file__.rsplit('/',1)[0]+'/clock.json'));K=C['shots'];W,H=480,270;want={}
for a,b in zip(K[:-1],K[1:]):want[b['f0']-2]=(a['id'],0);want[b['f0']+3]=(b['id'],1)
p=subprocess.Popen(['ffmpeg','-v','error','-i',v,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);n=0;P={}
while 1:
    d=p.stdout.read(W*H*3)
    if len(d)<W*H*3:break
    if n in want:P[n]=np.frombuffer(d,np.uint8).reshape(H,W,3).copy()
    n+=1
rows=[]
for a,b in zip(K[:-1],K[1:]):
    x,y=P.get(b['f0']-2),P.get(b['f0']+3)
    if x is None or y is None:continue
    i=lambda q:q[33:237];m=[float((i(q)@np.array([.10,.65,.25])).mean()) for q in(x,y)];s=[float((i(q).max(2).astype(int)-i(q).min(2)).mean()) for q in(x,y)]
    r=np.hstack([i(x),np.zeros((204,4,3),np.uint8),i(y)]);cv2.putText(r,f"{a['id']} > {b['id']}  {b['a']:.1f}s  light {m[0]:.0f}>{m[1]:.0f} colour {s[0]:.0f}>{s[1]:.0f}",(8,16),0,.45,(0,255,255),1,cv2.LINE_AA);rows.append(r);print(f"{a['id']:>3} > {b['id']:3} light {m[0]:4.0f} {m[1]:4.0f}  colour {s[0]:4.0f} {s[1]:4.0f}")
if len(rows)%2:rows.append(np.zeros_like(rows[0]))
cv2.imwrite(o,np.vstack([np.hstack([rows[i],np.zeros((204,8,3),np.uint8),rows[i+1]]) for i in range(0,len(rows),2)]),[1,86])
