"""the film machine: acts on a clock, stills, pieces, joining, checking.   see examples/looks.py and GUIDE.md
     film=Film(end=60.,song='song.wav');act=film.act
     @act(0,8)
     def first(T):return dict(cam=cam_((0,1.6,5),(0,3,-20),50,T),...)
     if __name__=='__main__':film.main()
   then:  python3 my.py still 3 7.5      full-size pictures into out/look (LOOK them over before filming)
          python3 my.py go 0 2 & python3 my.py go 1 2     films in pieces of 45 pictures, carries on where it stopped
          python3 my.py join film.mp4    python3 my.py check
   SIZE=3840x2160 films in 4K, SIZE=480x270 OUT=out/rough makes a quick rough film, ONLY=12,40 only the acts at those seconds, SPAN=300,600 only those pictures"""
from kit import *
W,H=[int(v) for v in os.environ.get('SIZE','1920x1080').split('x')]
class Film:
    def __init__(s,end,song=None,out='out/film',base=None,sign=None,best=2):
        """end: seconds.  song: a sound file for join.  sign=(from,to,height): NOIZY STUDIO PRODUCTIONS"""
        s.end,s.song,s.out,s.base,s.best=end,song,os.environ.get('OUT',out),dict(BASE,**(base or {})),best;s.N=int(end*FPS);s.acts=[];s.S=None;s.w={};s.sign=sign
    def act(s,a,b,water=None):
        """from second a to b.  water=((x0,z0,side,dots,speed),poke[,head start in seconds]): a square of water that moves; poke(w,t,dt) touches it with w.drop(x,z,radius,depth)"""
        def w(f):s.acts.append((a,b,f,water));return f
        return w
    def ready(s):
        if s.S is None:
            s.acts.sort(key=lambda a:a[0]);s.cut=[int(round(a[0]*FPS)) for a in s.acts]+[s.N];s.S=Stage2(W,H,best=s.best);s.tex=smoke_tex()
            if s.sign:from sign import Sign;s.SG=Sign(W,H,size=.030)
    def draw(s,i):
        """picture number i, as it will stand in the film"""
        s.ready();T=i/FPS+1e-4;j=max(0,int(np.searchsorted(s.cut,i,'right'))-1);a,b,f,wt=s.acts[j];q=dict(s.base);q.update(f(T));q['t']=T
        if wt:
            z0,poke=wt[0],wt[1]
            if j not in s.w or s.w[j].T>T+.02:s.w={j:Water(*z0[:4],z0[4],max(a-(wt[2] if len(wt)>2 else .5),0),poke)}
            q.update(s.w[j].to(T))
        pf=q.pop('puffs',None)
        if pf is not None and len(pf):
            pf=np.ascontiguousarray(np.asarray(pf,np.float32)[np.argsort(np.asarray(pf)[:,2])]);old=q.get('behind')
            def beh(X,cc,un):
                if old:old(X,cc,un)
                C.smoke(P(X),X.shape[1],X.shape[0],ct.byref(cc),P(s.tex),256,P(pf),len(pf),un)
            q['behind']=beh
        o=s.S.picture(q)
        if s.sign and T>s.sign[0]-.7:o=s.SG.on(o,T,s.sign[0],s.sign[1],y=s.sign[2])
        return o
    def still(s,ts):
        os.makedirs(LOOK,exist_ok=True)
        for t in ts:t0=time.time();b=s.draw(int(round(float(t)*FPS)));f=LOOK+'f%06.2f.jpg'%float(t);cv2.imwrite(f,b[...,::-1],[1,92]);print(f,round(time.time()-t0,1),'s',flush=True)
    def go(s,a,b):
        s.ready();os.makedirs(s.out,exist_ok=True);only=[float(x) for x in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None;U=s.cut;L=[]
        for j in range(len(s.acts)):
            for x in range(U[j],U[j+1],45):L.append((j,x,min(x+45,U[j+1])))
        if only:L=[q for q in L if any(s.acts[q[0]][0]<=t<s.acts[q[0]][1] for t in only)]
        if os.environ.get('SPAN'):u_,v_=[int(x) for x in os.environ['SPAN'].split(',')];L=[(j,max(x,u_),min(y,v_)) for j,x,y in L if y>u_ and x<v_]
        w=[0]*b;own={}                                                                              # whole acts stay with one worker, so that their water is driven only once
        for j in sorted(set(q[0] for q in L),key=lambda j:-(U[j+1]-U[j])):
            if U[j+1]-U[j]>400:continue
            k=int(np.argmin(w));own[j]=k;w[k]+=U[j+1]-U[j]
        long=[q for q in L if q[0] not in own]
        for j,x,y in [q for q in L if own.get(q[0],-1)==a]+[q for n,q in enumerate(long) if n%b==a]:
            f_=f'{s.out}/{x:05d}.mp4'
            if os.path.exists(f_):continue
            e=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','1','-x264-params','aq-mode=3:keyint=45','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f_+'.part.mp4'],stdin=subprocess.PIPE);t0=time.time()
            for i in range(x,y):e.stdin.write(s.draw(i).tobytes())
            e.stdin.close()
            if e.wait()==0:os.replace(f_+'.part.mp4',f_)
            print(s.acts[j][2].__name__,x,y,round((time.time()-t0)/(y-x),2),'s a picture',flush=True)
    def pieces(s):return sorted(x for x in os.listdir(s.out) if x.endswith('.mp4') and 'part' not in x)
    def join(s,f):
        open(s.out+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in s.pieces()));snd=['-i',s.song,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k'] if s.song else []
        subprocess.check_call(['ffmpeg','-loglevel','error','-y','-f','concat','-i',s.out+'/list.txt',*snd,'-c:v','copy','-t',str(s.end),'-movflags','+faststart',f]);print(f,round(os.path.getsize(f)/1e6),'MB')
    def main(s):
        a=sys.argv[1:] or ['help']
        if a[0]=='still':s.still(a[1:])
        elif a[0]=='go':s.go(int(a[1]),int(a[2]))
        elif a[0]=='join':s.join(a[1])
        elif a[0]=='check':import check;check.look(s.out,s.N,[x/FPS for x in s.cut] if s.S else [x[0] for x in s.acts])
        else:print(__doc__)
