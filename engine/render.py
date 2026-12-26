"""draw a film: many small pieces side by side, one per processor, then joined without touching the picture again.
A stopped film carries on where it left off."""
import os,sys,json,time,hashlib,subprocess,multiprocessing as mp
HERE=os.path.dirname(os.path.abspath(__file__))
def enc(crf):return ['-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv420p','-profile:v','high','-x264-params','aq-mode=3:aq-strength=0.8:deblock=-1,-1:keyint=120:colorprim=bt709:transfer=bt709:colormatrix=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
def open_film(plan):
    """a plan is either a song or one of the films in films/"""
    sys.path[:0]=[p for p in(HERE,) if p not in sys.path]
    if plan['kind']=='pieces':sys.path.insert(0,os.path.join(HERE,'..','pieces'));import programme;return programme.open_plan(plan)
    if plan['kind']=='song':
        M=json.load(open(plan['heard']));how=dict(plan['how']);st=how.pop('style',None) or 'auto'
        if st=='auto':st='storm' if M.get('heavy',0)>=.6 and sum(b-a>=.85 for a,b in M.get('holes',[]))>=3 else 'fireworks'
        if st=='storm':import storm;return storm.film(M,**how)
        if st=='duel':import duel;return duel.film(M,**how)
        import choreo;return choreo.film(M,**how)
    d=os.path.join(HERE,'..','films',plan['name']);sys.path.insert(0,d)
    for k in('film','cues'):sys.modules.pop(k,None)      # another film may have been open before this one
    import film;return film.F
def shots(F):
    """[(first frame, last frame, place)]"""
    L=F.SH;fps=F.fps if hasattr(F,'fps') else F.FPS;tot=F.total if hasattr(F,'total') else F.TOTAL;o=[]
    for i,q in enumerate(L):o.append((round(q['a']*fps),round((L[i+1]['a'] if i+1<len(L) else tot)*fps),q['n']))
    return o,fps
def work(plan,size,lst,lock,out,crf):
    os.environ['LANTERN_SIZE']=size;W,H=size.split('x');F=open_film(plan);_,fps=shots(F);have=None
    while True:
        with lock:
            left=[j for j in lst if not os.path.exists(f'{out}/{j[0]:06d}.mp4') and not os.path.exists(f'{out}/{j[0]:06d}.busy')]
            if not left:return
            j=min(left,key=lambda j:(j[2]!=have,j[0]));open(f'{out}/{j[0]:06d}.busy','w').write(str(os.getpid()))
        a,b,n=j;have=n;t=time.time();tmp=f'{out}/t{a:06d}.mp4';p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',*enc(crf),tmp],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(F.picture(k/fps).tobytes())
        p.stdin.close()
        if p.wait()==0:os.replace(tmp,f'{out}/{a:06d}.mp4');print(f'  frames {a}-{b} ({n}) {time.time()-t:.0f} s',flush=True)
def remember(plan,parts,lst,sound):
    """writes down what every piece of the film is made from, and says so if finished pieces are older than the code or the song"""
    R=os.path.join(HERE,'..');D=['engine']+(['pieces'] if plan['kind']!='song' else [])+(['films/'+plan['name']] if plan['kind']=='film' else []);md=lambda f:hashlib.md5(open(f,'rb').read()).hexdigest()
    now={f'{d}/{f}':md(f'{R}/{d}/{f}') for d in D for f in sorted(os.listdir(f'{R}/{d}')) if f.endswith(('.py','.c'))}
    if sound and os.path.exists(sound):now['the song']=md(sound)
    key=hashlib.md5(json.dumps(now,sort_keys=True).encode()).hexdigest()[:8];p=parts+'/made_from.json';old=json.load(open(p)) if os.path.exists(p) else dict(files={},parts={});old['files'][key]=now;late={}
    for j in lst:
        k=f'{j[0]:06d}'
        if not os.path.exists(f'{parts}/{k}.mp4'):old['parts'][k]=key
        elif old['parts'].get(k,key)!=key:late[k]=old['files'][old['parts'][k]]
    json.dump(old,open(p,'w'))
    if late:
        ch=sorted({f for q in late.values() for f in {*q,*now} if q.get(f)!=now.get(f)});print(f"ATTENTION: {len(late)} of {len(lst)} pieces were finished before this changed: {', '.join(ch)}\n  They are used again as they are. If the change shows in them, delete them and run the same command again: {parts}\n  {' '.join(sorted(late))}",flush=True)
def film(plan,out,size='1920x1080',crf=20,sound=None,span=None,workers=None,name='film'):
    """draw everything, join it, add the sound. span=(from,to) in seconds draws only a part"""
    os.environ['LANTERN_SIZE']=size;F=open_film(plan);S,fps=shots(F);hasattr(F,'rehearse') and F.rehearse(workers);parts=f'{out}/parts_{size}'+(f'_{span[0]}_{span[1]}' if span else '');os.makedirs(parts,exist_ok=True);lst=[];lo,hi=(round(span[0]*fps),round(span[1]*fps)) if span else (0,S[-1][1])
    for a,b,n in S:
        a,b=max(a,lo),min(b,hi)
        for k in range(a,b,120):lst.append((k,min(k+120,b),n))
    remember(plan,parts,lst,sound);json.dump(plan,open(parts+'/plan.json','w'));workers=workers or max(1,min(os.cpu_count() or 1,len(lst)))
    for f in os.listdir(parts):
        if f.endswith('.busy'):os.replace(f'{parts}/{f}',f'{parts}/{f[:-5]}.old')
    print(f'{(hi-lo)/fps:.1f} seconds, {hi-lo} pictures, {len(lst)} pieces, {workers} at a time',flush=True);t=time.time();c=mp.get_context('spawn');lock=c.Lock();P=[c.Process(target=work,args=(plan,size,lst,lock,parts,crf)) for _ in range(workers)];[p.start() for p in P];[p.join() for p in P]
    miss=[j for j in lst if not os.path.exists(f'{parts}/{j[0]:06d}.mp4')]
    if miss:raise SystemExit(f'{len(miss)} pieces are missing; run the same command again to finish them')
    with open(parts+'/list.txt','w') as f:f.writelines(f"file '{j[0]:06d}.mp4'\n" for j in lst)
    o=f'{out}/{name}.mp4';A=[]
    if sound:A=['-ss',str(lo/fps),'-i',sound,'-map','0:v','-map','1:a','-af',f'adelay={round(1000/fps)}:all=1,apad','-c:a','aac','-b:a','256k','-t',f'{(hi-lo)/fps:.4f}']
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',parts+'/list.txt',*A,'-c:v','copy','-movflags','+faststart',o],check=True);print(f'done in {(time.time()-t)/60:.1f} minutes: {o}, {os.path.getsize(o)/1e6:.0f} MB',flush=True);return o
def phone(o):
    """a smaller copy for sending"""
    q=o[:-4]+' (phone).mp4';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',o,'-vf',"scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))':flags=lanczos",'-c:v','libx264','-preset','medium','-crf','27','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',q],check=True);print('phone copy:',q,round(os.path.getsize(q)/1e6),'MB');return q
