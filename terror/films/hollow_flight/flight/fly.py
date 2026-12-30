"""python3 fly.py strip A B [step]   pictures at a glance → out/strip_A_B.jpg
   python3 fly.py film A B out.mp4 [--w 480] [--fps 12] [--words 0]   a rough moving piece, with the song under it
   python3 fly.py check   speed, turning, how near the lens comes to solid things"""
import sys,subprocess;from stage import *;import stage,path
def way():
    import importlib;W_=Way(path.KEYS);stage.WAY[0]=W_;y=W_.E[:,1]-.025;c=[float(W_.t[i]) for i in np.where((y[1:]<0)!=(y[:-1]<0))[0]];assert len(c)==4,c;stage.CROSS[:]=c;stage.WORDS[:]=path.WORDS;return W_
def main():
    a=sys.argv[1:];W_=way();opt=lambda k,d:type(d)(a[a.index('--'+k)+1]) if '--'+k in a else d
    S_=Stage(corridor(W_));w=S_.w;w.thing(3,*S_.stair);w.commit()
    if a[0]=='check':
        R=room(w,W_);print('nearer than 3.5 cm to something solid, or through something (time, metres, material):',[r for r in R if r[1]<.035 or (not r[3] and r[0]>22.3)])
        t=np.arange(18.7,119.9,1.);print('metres a second:',' '.join(f'{x:.0f}:{W_.at(x)[5]:.2f}' for x in t));D_=W_.D;an=np.degrees(np.arccos(np.clip((D_[12:]*D_[:-12]).sum(1),-1,1)))*10;print('degrees turned a second:',' '.join(f'{x:.0f}:{an[min(int((x-W_.a)*W_.hz),len(an)-1)]:.0f}' for x in t));return
    A0,B0=float(a[1]),float(a[2])
    if a[0]=='strip':
        st=float(a[3]) if len(a)>3 and a[3][0]!='-' else 1.;L=[]
        for T in np.arange(A0,B0,st):g,_=S_.picture(W_,T,512,288,1);cv2.putText(g,f'{T:.1f}',(6,20),0,.55,(0,0,0),3);cv2.putText(g,f'{T:.1f}',(6,20),0,.55,(255,255,255),1);L.append(g)
        c=5;r=(len(L)+c-1)//c;o=np.zeros((r*288,c*512,3),np.uint8)
        for i,g in enumerate(L):o[i//c*288:i//c*288+288,i%c*512:i%c*512+512]=g
        f=f'{FL_}/out/strip_{a[1]}_{a[2]}.jpg';cv2.imwrite(f,o[...,::-1],[1,86]);print(f)
    if a[0]=='film':
        W,fps=opt('w',480),opt('fps',12);H=W*9//16//2*2;p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-ss',str(A0),'-t',str(B0-A0),'-i',os.environ.get('SONG','two_minutes.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-shortest',a[3]],stdin=subprocess.PIPE);t=time.time();n=0
        for i in range(math.ceil(A0*fps-1e-6),math.ceil(B0*fps-1e-6)):p.stdin.write(S_.picture(W_,i/fps,W,H,opt('spp',1),words=bool(opt('words',1)))[0].tobytes());n+=1
        p.stdin.close();p.wait();print(a[3],n,'pictures',f'{time.time()-t:.0f}s')
if __name__=='__main__':main()
