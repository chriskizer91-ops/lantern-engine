#!/usr/bin/env python3
"""Lantern: turns music into winter films.

  python3 lantern.py listen  song.mp3                     what does it hear? (a picture and a list of beats)
  python3 lantern.py song    song.mp3 --title "Our Song"  the whole film, choreographed to the song
  python3 lantern.py film    midnight_on_the_ice          draw one of the films in films/
  python3 lantern.py films                                what is in films/

  python3 lantern.py pieces                               ways of seeing music that work with any song and any shape
  python3 lantern.py piece sand song.mp3 --shape tall     one of them for a whole song   (say  piece  alone for all its choices)
  python3 lantern.py programme song.mp3 --pieces ink,flock,clock
  python3 lantern.py loop sand song.mp3 --bars 4          a few bars that play for ever
  python3 lantern.py cover window song.mp3 --title "…"    one large still

for song and film:   --draft        small and quick, to look at first
                     --stills 12    only pictures, one contact sheet
                     --from 30 --to 45      only a part (seconds)
                     --phone        also make a small copy
only for song:       --title "…"  --by "…"  --end "…"     words at the start and the end
                     --elk 90       the elk of light begins to gather at that second (or just --elk)
                     --style storm     the heavy look (or fireworks; it chooses by itself if you don't say)
                     --style duel      the angel and the Maw: cosmic horror, for heavy songs with long silences
                     --seed 3       another version of the show, same song
                     --bpm 92  --meter 3    if it hears the wrong speed, tell it"""
import sys,os,argparse,json,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/engine')
def main():
    if len(sys.argv)<2 or sys.argv[1] in('-h','--help','help'):print(__doc__);return
    if sys.argv[1] in('pieces','piece','programme','loop','cover'):sys.path.insert(0,HERE+'/pieces');import programme;return programme.main(sys.argv[1:])
    p=argparse.ArgumentParser(add_help=False);p.add_argument('what');p.add_argument('name',nargs='?');[p.add_argument('--'+k) for k in('title','by','end','out','style')];p.add_argument('--elk',nargs='?',const=True);[p.add_argument('--'+k,action='store_true') for k in('draft','phone')];[p.add_argument('--'+k,type=float) for k in('from','to','bpm')];[p.add_argument('--'+k,type=int) for k in('stills','meter','workers')];p.add_argument('--seed',type=int,default=7);p.add_argument('--crf',type=float,default=20);a=p.parse_args();size='960x540' if a.draft or a.stills else '1920x1080';e=os.environ.get('LANTERN_SIZE');size=size if not e else 'x'.join(str(int(v)//4*2) for v in e.split('x')) if a.draft else e;os.environ['LANTERN_SIZE']=size
    from paths import OUT,READY,BUILD
    if a.what=='films':print('\n'.join(sorted(d for d in os.listdir(HERE+'/films') if os.path.exists(f'{HERE}/films/{d}/film.py'))));return
    if not os.path.exists(BUILD+'/listen.so') or a.what!='listen' and not (os.path.isdir(READY) and os.listdir(READY)):raise SystemExit('run  sh setup.sh  first')
    n=os.path.splitext(os.path.basename(a.name.rstrip('/')))[0];o=a.out or f'{OUT}/{n}';os.makedirs(o,exist_ok=True);snd=None
    if a.what in('listen','song'):
        import song;h=o+'/song.json';M,X=song.listen(a.name,meter=a.meter,bpm=a.bpm);json.dump(M,open(h,'w'));song.picture(M,X,o+'/what I heard.png');snd=os.path.abspath(a.name)
        if a.what=='listen':print('see',o+'/what I heard.png');return
        plan=dict(kind='song',heard=os.path.abspath(h),how=dict(title=a.title,by=a.by,end=a.end,elk=a.elk if a.elk in(None,True) else float(a.elk),seed=a.seed,style=a.style))
    elif a.what=='film':
        plan=dict(kind='film',name=n);snd=o+'/music.wav' if os.path.exists(f'{HERE}/films/{n}/music.py') else f'{OUT}/{n}/music.wav'
        if not a.stills and not os.path.exists(snd):
            import render;F=render.open_film(plan);hasattr(F,'events') and F.events();os.path.exists(snd) or subprocess.run([sys.executable,f'{HERE}/films/{n}/music.py',snd],check=True)
    else:raise SystemExit(__doc__)
    import render
    if a.stills:
        import cv2,numpy as np;F=render.open_film(plan);S,fps=render.shots(F);T0,T1=getattr(a,'from') or 0.,a.to or S[-1][1]/fps;T=[T0+(T1-T0)*(k+.5)/a.stills for k in range(a.stills)];I=[]
        if a.stills>=len(S) and not a.to:T=sorted(T[:0]+[q[0]/fps+(q[1]-q[0])/fps*f for q in S for f in((.5,) if (q[1]-q[0])/fps<9 else (.2,.5,.8))])
        order=sorted(range(len(T)),key=lambda k:([q[2] for q in S if q[0]<=round(T[k]*fps)][-1],k));P={}
        for k in order:im=F.picture(T[k])[...,::-1].copy();cv2.putText(im,f'{int(T[k])//60}:{T[k]%60:04.1f}',(18,im.shape[0]-18),0,.8,(255,255,255),2,16);P[k]=im
        c=3;h_=round(640*P[0].shape[0]/P[0].shape[1]);I=[cv2.resize(P[k],(640,h_),interpolation=3) for k in range(len(T))];I+=[np.zeros_like(I[0])]*(-len(I)%c);f=o+'/stills.jpg';cv2.imwrite(f,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88]);print('see',f);return
    lo,hi=getattr(a,'from'),a.to;span=None
    if lo is not None or hi is not None:F=render.open_film(plan);S,fps=render.shots(F);span=(lo or 0.,min(hi or 1e9,S[-1][1]/fps))
    w_,h_=(int(v) for v in size.split('x'));f=render.film(plan,o,size,a.crf if not a.draft else 23,snd,span,a.workers,n+('' if w_>h_ else ' tall' if h_>w_ else ' square')+(' draft' if a.draft else '')+(f' {span[0]:g}-{span[1]:g}' if span else ''));a.phone and render.phone(f)
if __name__=='__main__':main()
