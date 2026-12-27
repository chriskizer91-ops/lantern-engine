"""Is the shot really unbroken?   python3 check.py film.mp4 [sheet.jpg from to step]
Lists the moments where the picture changes much more than just before and after (a jump), or makes a sheet of small pictures."""
import sys,subprocess,numpy as np,cv2
f=sys.argv[1];r=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split('/');fps=float(r[0])/float(r[1])
if len(sys.argv)>3:
    o,a,b,st=sys.argv[2],*map(float,sys.argv[3:6]);W=int(sys.argv[6]) if len(sys.argv)>6 else 320;c=1920//W;q=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-vf',f'fps={1/st},scale={W}:-2','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;H=W*9//16;I=np.frombuffer(q,'u1');I=I[:len(I)//(W*H*3)*W*H*3].reshape(-1,H,W,3).copy()
    for k,i in enumerate(I):t=a+(k+.5)*st;cv2.putText(i,f'{int(t)//60}:{t%60:04.1f}',(5,H-7),0,.42,(255,255,255),1,16)
    I=np.concatenate([I,np.zeros((-len(I)%c,H,W,3),'u1')]);cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88]);sys.exit()
W,H=160,90;q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,'u1').reshape(-1,H,W,3).astype('f4');d=np.abs(np.diff(q,axis=0)).mean((1,2,3));m=np.array([np.median(np.r_[d[max(0,i-6):i],d[i+1:i+7]]) for i in range(len(d))]);bad=[(i/fps,d[i],m[i]) for i in range(len(d)) if d[i]>1.2 and d[i]>2.6*m[i]+.3]
print(f'{len(q)} pictures; busiest change {d.max():.1f} at {d.argmax()/fps:.1f} s');print('jumps:',[f'{t:.2f}s ({a:.1f} against {b:.1f})' for t,a,b in bad] or 'none');s=np.array([d[int(k*fps):int((k+1)*fps)].mean() for k in range(int(len(d)/fps))]);print('movement per second:',' '.join(f'{x:.1f}' for x in s))
# small things that switch on or off in one picture while their surroundings are calm
b=q.reshape(len(q),18,5,32,5,3).mean((2,4));e=np.abs(np.diff(b,axis=0)).mean(-1);out={}
for i in range(4,len(e)-4):
    n=np.maximum(np.median(np.concatenate([e[i-4:i],e[i+1:i+5]]),0),.6);w=np.argwhere((e[i]>9)&(e[i]>6*n))
    if len(w)>=2:out[round(i/fps,2)]=(len(w),float(e[i].max()),tuple(int(v) for v in w.mean(0)*np.array([60,60])+30))
print('small pops (second: blocks, strength, place on a 1920x1080 picture y x):',out or 'none')
