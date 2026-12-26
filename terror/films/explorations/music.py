"""music for four explorations, one for each place his story could go.   PARTS=folder-with-the-stems HARP=harp_and_grime.mp3 python3 music.py [hiccups oneblock bigone ice]   → out/explorations/*.wav
   all four are built on the three notes his first song keeps repeating at 1:10 (G, E flat, C). the notes never change. the chord under them does: over C minor they are lonely, over A flat they are warm"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../../engine',HERE]
import numpy as np,sound
import chip
from chip import *
from times import *
OUT=os.environ.get('OUT',os.path.realpath(HERE+'/../..')+'/out/explorations');PARTS=os.environ.get('PARTS');HARP=os.environ.get('HARP')
CH=dict(Cm=(36,(60,63,67,72)),Ab=(32,(60,63,67,72)),Fm=(29,(60,65,68,72)),Eb=(39,(58,63,67,70)),Bb=(34,(58,62,65,70)),G=(31,(59,62,67,71)),EbM=(39,(58,62,67,70)),Db=(37,(56,61,65,68)))
A=[(0,67,2.25),(2.25,75,.5),(2.75,72,1.25)];B_=[(0,67,2.25),(2.25,74,.5),(2.75,70,1.25)];C=[(0,68,2.25),(2.25,77,.5),(2.75,75,1.25)];WRONG=[(0,67,2.),(2.25,75,.4),(2.75,71,.9)];WORSE=[(0,67,1.6),(2.0,78,.3),(2.5,69,.3),(3.,70,.5)]
def pad(t,c,d,v=.02,ch=0.,a=.8,up=0,bass=.05):
    b,vo=CH[c];s=sound
    if bass:s.strings(t,b+12,d,bass*.62,0,a*.6,.9,nv=3,w=.35)
    for i,m in enumerate(vo):
        s.strings(t+i*.02,m+up,d,v*.8,(-.6,-.2,.2,.6)[i],a,1.)
        if ch:s.choir(t+i*.03,m+up,d,ch,(.5,.15,-.15,-.5)[i],a*1.2,1.3)
def line(t,T,q,f,**k):
    for b,m,d in T:f(t+b*q,m,d*q,**k)
HARPNOTES=[(60.05,147.081),(62.1,5.931),(63.15,38.892),(67,1.701),(70.1,8.461),(72.1,144.317),(74.1,12.277),(75,4.659),(81,39.316),(84.1,39.031),(86.1,1.063),(87.1,.853)]   # where single harp strings stand almost alone in Harp and Grime: note, second
def key(S,t,m,v=.05,pan=0.,d=.26):
    """the little keyboard that plays the tune in his first song, any note"""
    x=S.hit('key');play(pitch(x,m-67)[:int(d*SR)],t,v,pan,.35)
def real(S,t,m,v=.10,pan=0.,w=.9):
    """a real harp string out of Harp and Grime for the touch, a string of arithmetic for the long ring"""
    k,t0=min(HARPNOTES,key=lambda p:abs(p[0]-m));x=hp(S.get('harp',t0-.003,.34,.001,.22).mean(0),110);x=x/(np.abs(x).max()+1e-6);play(pitch(x,m-k),t,v*.9,pan,w);sound.pluck(t,m,v*.6,pan,1.6,w)
def hiccups(S):
    q=60/110.;b4=4*q;sound.start(HIC_END,110,seed=3);pz=lambda t,m,v=.13,p=0.:sound.pluck(t,m,v,p,.30,.25,.8);free=lambda t:not any(h-.02<=t<h+.60 for h in HIC)
    vamp=[(0,48,.17),(.5,60,.07),(1,55,.13),(1.5,63,.07),(2,51,.15),(2.5,60,.07),(3,50,.13),(3.5,62,.07)]
    for b in(0,1,2):
        for o,m,v in vamp:
            t=(b*4+o)*q
            if free(t) and t<BREATH[0]-.1:pz(t,m,v,-.25+.12*o);o%1==.5 and sound.shaker(t,.010,.3)
    # his own song, very quietly, as if he hummed it: the real tune and the real drums with the floor taken out
    tune=S.bar('keyboard',32,2);dr=S.bar('drums',33,2);dr=np.stack([hp(dr[0],240),hp(dr[1],240)])
    def bed(t0,o,d,vk,vd):
        i,n=int(o*SR),int(d*SR);e=np.ones(n);e[-900:]=np.linspace(1,0,900);e[:200]=np.linspace(0,1,200);vk and wide(tune[:,i:i+n]*e,t0,vk,.25);vd and wide(dr[:,i:i+n]*e,t0,vd,.12)
    bed(b4,0,HIC[0]-b4,.72,.27);bed(HIC[0]+.62,HIC[0]+.62-b4,HIC[1]-HIC[0]-.62,.80,.34)
    blip(.55*b4,79,.05,.018,.3);say(2*q,'hm',.022,.3,up=7)
    for i,h in enumerate(HIC[:3]):
        blip(h,72+i*3,.075,.12,0,.25,to=14);blip(h+.075,88+i*3,.035,.07,0,.125,to=6);play(crush(pitch(S.hit('clap'),2-i*3),4,8),h+.01,.20+.08*i,.1,.3)
        if i<2:play(S.hit('kick'),h+.015,.22+.14*i,0,.1);say(h+.42,'oh' if i==0 else 'scared',.028,.2,up=2)
    # he holds his breath: one snare, again and again, faster and higher
    t0,t1=BREATH;k=0;t=t0;st=60/110./2;sn=S.hit('snare')
    while t<t1-.05:
        u=(t-t0)/(t1-t0);pz(t,48+k%24,.07+.05*u,(-.3,.3)[k%2]);play(crush(pitch(hp(sn,200+500*u),-5+17*u),5,4)[:int(min(st,.15)*SR)],t,.03+.13*u**1.4,(.25,-.25)[k%2],.15);sound.strings(t,60+int(u*14),st*.9,.008+.016*u,(-.4,.4)[k%2],.02,.08,nv=2);t+=st;st=60/110./(2 if u<.30 else 4 if u<.72 else 8);k+=1
    n=int((t1-t0)*SR);u=np.linspace(0,1,n);play(lp(crush(square(hz(43+24*u**2),n,.5)*(u**2.2).astype(np.float32),4,6),2600),t0,.045,0,.2)
    # out it comes: the real drop of his song, less than a bar of it
    h=HIC[2]+.10
    for p,v in(('drums',1.75),('bass',1.7),('synth',1.5)):y=S.bar(p,14,.5);wide(y,h,v,.12)
    sub(HIC[2],24,1.0,.16,to=-5,r=.5)
    for i in range(14):blip(HIC[2]+.10+i*.045,(72,75,79,84,87,91)[(i*5)%6]+12*(i%2),.03,.022*(1-i/16),(-.8,.8)[i%2],.125)
    # quiet. he is himself again
    for o,m,d in A:box(CALM+o*q*.92,m+12,.060,.1);key(S,CALM+o*q*.92,m,.020,-.2)
    pad(CALM,'Ab',2.4,.010,.004,.5,bass=.03);h=HIC[3];blip(h,84,.05,.040,.1,.25,to=9);blip(h+.05,96,.02,.022,.1,.125);box(h+.30,91,.03,.3)
def hiccups_after(y):
    """the music hiccups too: it sticks, breaks into steps and jumps back"""
    glitch(y,HIC[0]+.05,.36,.068,5,8);glitch(y,HIC[1]+.05,.52,.068,4,14,fall=5);glitch(y,HIC[2]+.10+60/110.*1.5,.27,.034,3,18,fall=-7);glitch(y,HIC[3]+.05,.10,.034,4,12,mix=.8)
def oneblock(S):
    q=Q1;sound.start(ONE_END,60/q,seed=5);b=4*q
    def him(t,m,d,v=.075):box(t,m+12,v*1.2,-.25);key(S,t,m,v*.62,-.3)
    it=lambda t,m,d,v=.045:blip(t,m+12,min(d,.55)*.8,v*1.9,.35,.25,to=0,vib=.25,w=.45,bits=4)
    pad(0,'Ab',b*1.02,.012,0,1.2,bass=.030);line(.25,A,q,him)
    say(EYES,'what',.030,.35,up=12);pad(b,'Eb',b,.010,0,1.,bass=.028);line(b+.25,WRONG,q,it)
    pad(2*b,'Fm',b*.62,.012,0,1.,bass=.03);line(2*b+.25,A[:2],q,him,v=.07);line(2*b+.25+2.75*q,[(0,72,1.)],q,him)
    # it touches something, and gets a fright
    play(crush(pitch(S.hit('clap'),4),4,10),TOUCH1,.16,.3,.4);play(pitch(S.hit('kick'),7),TOUCH1,.24,.1,.2);say(TOUCH1+.10,'scared',.034,.4,up=5);say(TOUCH1+.75,'sorry',.030,.4,up=7)
    pad(TOUCH1+.2,'Cm',HAND-TOUCH1,.010,.003,.8,bass=.035)
    # he holds out his hand
    say(HAND+.15,'hm',.026,-.3);t=SING;pad(t,'Ab',b*1.7,.012,.009,.9,bass=.055);pad(t+.1,'Ab',b*1.6,.006,0,1.2,up=12,bass=0);line(t,A,q,it,v=.050);line(t,A,q,him,v=.080);sub(t,32,b*.9,.07,a=.3,r=.8,grit=.05)
    y=S.bar('keyboard',33,2,to=60/q);y=np.stack([lp(y[0],3200),lp(y[1],3200)]);n=y.shape[1];y*=np.interp(np.arange(n)/SR,[0,1.2,b*1.5,n/SR],[0,1,.9,0]);wide(y,t+b*.5,.55,.6)          # and there is the tune of his song, slowed down, under the two of them
    for i,m in enumerate((72,75,79,80,84,87,91,92,96)):box(t+2.75*q+.12+i*.105,m,.026,-.6+.15*i)
    line(t+4*q,C[:1]+[(2.25,75,.5),(2.75,79,1.4)],q,him,v=.075);line(t+4*q,[(0,72,2.),(2.25,79,.4),(2.75,84,1.)],q,it,v=.028);say(t+7.3*q,'yes',.024,.35,up=12)
def bigone(S):
    sound.start(BIG_END,73,seed=7)
    pad(0,'Cm',6.4,.010,0,1.6,bass=.05);n=int(6.*SR);play(lp(sound.noise(n,40,400),300)*np.linspace(.2,1,n).astype(np.float32),0,.10,0,.4)
    for i,t in enumerate(STEPS):play(pitch(S.hit('kick'),-10),t,.42+.09*i,0,.5);play(lp(pitch(S.hit('knock'),-14),900),t+.01,.16+.05*i,0,.6);play(pitch(S.hit('hiss'),-7),t+.02,.05+.02*i,.2,.9);say(t+.32,'scared' if i==2 else 'what',.018+.004*i,-.4,up=5)
    # it opens its eyes: the drop of his song, five notes too low and half as fast
    for p,v in(('drums',1.0),('bass',1.25),('synth',.8)):y=S.bar(p,14,.5,semi=-5);e=np.interp(np.arange(y.shape[1]),[0,y.shape[1]*.7,y.shape[1]],[1,1,0]);wide(y*e,WAKE,v,.25)
    sub(WAKE,24,2.2,.20,to=-3,r=.9,grit=.5)
    for t,m,d in((WAKE+.02,55,1.9),(WAKE+.02,48,1.9),(WAKE+.02,43,1.9)):sound.brass(t,m,d,.085,(m-48)*.04,.03,.7)
    y=S.get('keyboard',61.9,3.4,.4,1.2);y=stretch(y,1.,-12);wide(y,WAKE+.6,1.5,.7)          # something breathing: the lonely held note in the middle of his song, an octave down
    # his three notes, as low as they go
    for o,m,d in A:sound.brass(LOW+o*LQ,m-24,d*LQ,.085,0,.10,.5);sub(LOW+o*LQ,m-36,d*LQ*.9,.13,r=.3);play(crush(lp(pitch(S.hit('key'),m-24-67),2400),4,12),LOW+o*LQ,.15,0,.6)
    pad(LOW,'Cm',4*LQ,.012,.007,.8,bass=.03)
    # and as small as they go
    for o,m,d in A:box(SMALL+o*.42,m+12,.070,-.15);key(S,SMALL+o*.42,m+12,.022,-.2)
    # the hug
    pad(HUG,'Ab',BIG_END-HUG-.4,.017,.016,1.1,bass=.085);pad(HUG+.1,'Ab',BIG_END-HUG-.6,.007,.006,1.4,up=12,bass=0);sub(HUG,32,3.2,.12,a=.5,r=1.,grit=.05)
    y=S.bar('keyboard',33,2,to=109.09);y=np.stack([lp(y[0],3600),lp(y[1],3600)]);n=y.shape[1];y*=np.interp(np.arange(n)/SR,[0,1.2,3.4,n/SR],[0,1,.9,0]);wide(y,HUG+.5,.62,.6)
    for o,m,d in A:t=HUG+.5+o*.55;sound.brass(t,m-12,d*.55,.050,.1,.12,.6);box(t,m+12,.105,-.2);sound.strings(t,m,d*.55,.045,-.1,.10,.5)
    for i in range(16):blip(HUG+.9+i*.17,(72,75,79,80,84,87)[(i*5+i//3)%6]+12,.05,.009*(1-i/22),(-.7,.7)[i%2],.125,to=5,w=.8)
    say(HUG+3.15,'yes',.030,0,up=-24)
def ice(S):
    q=60/71.;sound.start(ICE_END,71,seed=9)          # the speed of Harp and Grime
    pad(0,'Cm',4.6,.009,.006,2.,bass=.035);n=int(ICE_END*SR);k=np.arange(n)/SR;play(sound.noise(n,300,1500)*(.5+.5*np.sin(k*.9+1)).astype(np.float32),0,.010,.2,.5)
    for t,p in CRACK:   # ice sings when it moves: a falling whistle
        m=int(.7*SR);u=np.arange(m)/SR;play((np.sin(2*np.pi*np.cumsum(320+2900*np.exp(-u*17))/SR)*np.exp(-u*7)).astype(np.float32),t,.06,p,1.2)
    for t in PAWS:blip(t,91,.02,.012,0,.125,w=.8);sound.shaker(t,.02,0)
    for o,m,d in A:box(.7+o*q*.8,m+12,.055,-.2);key(S,.7+o*q*.8,m,.018,-.2)
    # something answers from below. her heart is the one deep hit that stands alone at the start of Harp and Grime
    hb=lp(S.get('harp',6.36,.42,.002,.2).mean(0),260);hb/=np.abs(hb).max()+1e-6
    for t,v in((CALL,.40),(CALL+.36,.24),(CALL+1.9,.30),(CALL+2.26,.18),(WIDE,.55),(WIDE+2*q,.34),(WIDE+2*q+.36,.20),(WIDE+4*q,.40)):play(hb,t,v,0,.5)
    whale(CALL,43,3.4,.150,-.25,(0,2,7,5,3));whale(CALL+.08,55,3.2,.040,.25,(0,2,7,5,3));sub(CALL,31,2.6,.09,a=.8,r=1.,grit=.05);pad(CALL,'Fm',4.2,.012,.010,1.6,bass=.04)
    # every rib is a string, and the light runs along them
    for i,m in enumerate(RIBS):real(S,RUN+i*RUNSTEP,m,.10+.002*i,-.7+.085*i)
    # and then she plays her own song: the first two bars of Harp and Grime, over E flat, where his three notes are at home
    y=S.get('harp',0.,6.30,.004,1.3);wide(np.stack([hp(y[0],70),hp(y[1],70)]),WIDE,1.05,.55)
    play(pitch(S.hit('kick'),-12),WIDE,.38,0,.7);pad(WIDE,'EbM',ICE_END-WIDE-.3,.012,.017,1.,bass=.09);sub(WIDE,27,3.,.10,a=.3,r=1.2,grit=.05)
    for o,m,d in A:t=WIDE+(o if o<1 else o-.25)*q;whale(t,m-24,max(d*q*1.1,.8),  .090,0,(0,.4,0,-.2));box(t,m+12,.095,-.2);key(S,t,m,.018,-.2)
    for o,m,d in A:t=WIDE+(4+(o if o<1 else o-.25))*q;t<ICE_END-.6 and box(t,m+24,.030,.3)
def level(f,to=-15.5):
    """all four equally loud, with room left for the peaks"""
    import subprocess,re;q=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',q)[-1]);pk=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',q)[-1]);g=min(to-I,-1.2-pk);subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-af',f'volume={g}dB',f+'.x.wav'],check=True);os.replace(f+'.x.wav',f);print(os.path.basename(f),'was',I,'LUFS, moved',round(g,1),'dB')
AFTER=dict(hiccups=hiccups_after)
def after(n):
    from scipy.io import wavfile;f=f'{OUT}/{n}.wav';r,y=wavfile.read(f);y=y.T.astype(np.float32)/32768;AFTER[n](y);wavfile.write(f,r,(np.clip(y,-1,1).T*32767).astype(np.int16))
ALL=dict(hiccups=(hiccups,(1.2,5200),HIC_END,.25),oneblock=(oneblock,(3.2,3600),ONE_END,1.2),bigone=(bigone,(4.2,2600),BIG_END,1.),ice=(ice,(5.2,3200),ICE_END,1.4))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);S=Parts(PARTS,harp=HARP)
    for n in sys.argv[1:] or ALL:f,room,end,fade=ALL[n];f(S);sound.finish(f'{OUT}/{n}.wav',end,room,room,fade=fade,knee=.30,power=.30);n in AFTER and after(n);level(f'{OUT}/{n}.wav')
