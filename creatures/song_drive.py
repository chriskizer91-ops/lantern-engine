"""the song as something a body can feel: strings that are really played, the weight of the bass, the sparks of the hats, the bars"""
import sys,os,json,math,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
class Drive:
    def __init__(s,path,heard):
        import song as Sg;from scipy.signal import butter,sosfiltfilt;from scipy.ndimage import uniform_filter1d as uf
        s.M=M=json.load(open(heard));x=Sg.load(path);x=x/(np.abs(x).max()+1e-9);SR=Sg.SR;s.fr=200.;h=int(SR/s.fr)
        def env(lo,hi,win):y=sosfiltfilt(butter(4,[lo,hi],'band',fs=SR,output='sos'),x);e=np.sqrt(np.maximum(uf(y**2,int(win*SR)|1),0))[::h];return e/np.percentile(e,97)
        s.sub_=np.clip(env(28,80,.05),0,1.3);s.harp_=np.clip(env(350,3000,.03),0,1.4);s.dur=len(x)/SR
        # each note finds its own string: a concert harp runs from the C at 24 to the G at 103, seven strings to an octave
        deg={0:0,1:0,2:1,3:1,4:2,5:3,6:3,7:4,8:4,9:5,10:5,11:6};s.notes=[]
        for t,q,m in M['hits']['tune']:s.notes.append((t,7*((m-24)//12)+deg[(m-24)%12],min(q,1.1)))
        s.lows=[(t,min(q,1.2)) for t,q in M['hits']['low']];s.hats=[(t,min(q,1.)) for t,q in M['hits']['high']];s.bars=np.array(M['bars']);b=float(np.median(np.diff(s.bars)));s.bar=b;s.allbars=np.r_[s.bars[0]-b*np.arange(3,0,-1),s.bars,s.bars[-1]+b*np.arange(1,5)]
    def at(s,e,t):return float(np.interp(t*s.fr,np.arange(len(e)),e)) if 0<=t<=s.dur else 0.
    def sub(s,t):return s.at(s.sub_,t)
    def barphase(s,t):i=int(np.searchsorted(s.allbars,t,'right'))-1;a,b=s.allbars[i],s.allbars[i+1];return i+(t-a)/(b-a)
    def strings(s,t,n=47,rest=.10,decay=2.3):
        """(how bright each string is, how wide it swings)"""
        lv=np.full(n,rest);sh=np.zeros(n)
        for a,k,q in s.notes:
            u=t-a
            if -.01<=u<2.6:
                v=q*min(max(u+.012,0)/.02,1)
                for j,w in((k,1.),(k+7,.35),(k-7,.30)):        # the octaves hum along
                    if 0<=j<n:lv[j]=max(lv[j],rest+v*w*math.exp(-u*decay));sh[j]=max(sh[j],.085*v*w*math.exp(-u*2.6)*(1-j/90))
        for a,q in s.lows:
            u=t-a
            if -.01<=u<1.8:
                for j in range(8):lv[j]=max(lv[j],rest+.75*q*math.exp(-u*2.2));sh[j]=max(sh[j],.10*q*math.exp(-u*2.2))
        return lv,sh
    def hat(s,t):
        """a number for how fresh the last hats are, and which"""
        return [(i,t-a,q) for i,(a,q) in enumerate(s.hats) if -.01<=t-a<.45]
    def since_low(s,t):
        L=[t-a for a,q in s.lows if a<=t+1e-3 and q>.45];return min(L) if L else 9.
