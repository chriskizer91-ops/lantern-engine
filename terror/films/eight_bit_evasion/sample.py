"""a few pieces of the film with their pieces of the song, one after the other, a soft dip to black between them.   OUT=folder python3 sample.py out.mp4 0-16.31 103.95-112.46"""
from table import *
LEAD,DIP=.35,.45          # a little of the song before the first picture of a later piece, and how long the dark between two pieces is
def pieces(q):return [tuple(float(x) for x in p.split('-')) for p in q]
def sample(out,P):
    sys.path.insert(0,ROOT+'/engine');from edit import Edit
    W,H=SIZE;E=Edit(W,H);B=blows();BT=sorted(B);SO=softs();L=shots();crf=17 if W>1300 else 19;a=[];fc=[];N=0;miss=0
    for k,(x,y) in enumerate(P):
        n=math.ceil(y*FPS-1e-6)-math.ceil(x*FPS-1e-6);x=math.ceil(x*FPS-1e-6)/FPS;d=n/FPS;e=round((DIP if k<len(P)-1 else .8)*FPS)/FPS;N+=n+round(e*FPS)
        fc.append(f'[1:a]atrim={x:.5f}:{x+d+min(e,.35):.5f},asetpts=PTS-STARTPTS'+(f',afade=t=in:d=0.012' if x>0 else '')+f',afade=t=out:st={d:.5f}:d={min(e,.35):.3f},apad=whole_dur={d+e:.5f},atrim=0:{d+e:.5f}[a{k}]')
    fc=';'.join(fc)+';'+''.join(f'[a{k}]' for k in range(len(P)))+f'concat=n={len(P)}:v=0:a=1[o]'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SONG,'-filter_complex',fc,'-map','0:v','-map','[o]','-c:v','libx264','-crf',str(crf),'-preset','slow' if W>700 else 'medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-frames:v',str(N),out],stdin=subprocess.PIPE);old=np.zeros((H,W,3),np.uint8)
    for k,(x,y) in enumerate(P):
        pre=(None,None);i0,i1=math.ceil(x*FPS-1e-6),math.ceil(y*FPS-1e-6);e=round((DIP if k<len(P)-1 else .8)*FPS)
        for i in range(i0,i1+e):
            T=min(i,i1-1)/FPS;S=[S for S in L if S.a*FPS-1e-6<=min(i,i1-1)<S.b*FPS-1e-6];g=f'{OUT}/{S[0].name}/{min(i,i1-1):05d}.jpg' if S else '';im=cv2.imread(g) if g else None
            if im is None:miss+=1;im=old
            else:
                im=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
                if im.shape[:2]!=(H,W):im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_CUBIC)
                if i<i1:q=soften(im,pre[1] if pre[0]==S[0].name else None,T,SO);pre=(S[0].name,im);im=q;held=im
                else:im=held
                old=im
            t,u=last(i/FPS,BT);z,c=B.get(t,(0,0)) if t is not None and t>=x-.01 else (0,0);q=math.exp(-u/.085) if z else 0.;j=np.random.default_rng(i).uniform(-1,1,2);im=E(im,dict(zoom=1+.006+z*q,shake=tuple(j*c*q*W/1280),split=55*z*q,at=(.5,.5)))
            f=1-ss(0,.30,(i-i1+1)/FPS)
            if f<1:im=(im*max(f,0)).astype(np.uint8)
            p.stdin.write(np.ascontiguousarray(im).tobytes())
    p.stdin.close();p.wait();print('made',out,f'{N/FPS:.2f} s, pictures missing: {miss}')
if __name__=='__main__':sample(sys.argv[1],pieces(sys.argv[2:]))
