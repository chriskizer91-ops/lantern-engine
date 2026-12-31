"""Shares the heavy pictures of the final between sessions, through the private repository one-drop-pieces (cloned beside lantern-engine).
   the main session:   python3 helper.py pack P1 P2 P8      puts what the jobs need (parts/PX/needs.txt; for P1w: parts/P1/needs2.txt) into packs/PX, in slices of 90 MB, and sends them (branch main)
                       python3 helper.py take               fetches every finished piece that is not here yet into data/, and says what is missing
                       python3 helper.py state              what is done, by whom, how long it took
   a helper session:   python3 helper.py ready              fetches and opens the packs, installs what is missing
                       python3 helper.py go 1 4             helper 1 of 4: does its share of parts/PX/jobs.txt, sends each piece as soon as it is finished to branch helper-1,
                                                            then helps with whatever nobody has done. stop it and start it again as you like
   parts/PX/jobs.txt:  name | command (run in one_drop) | minutes | gigabytes | result files, separated by blanks, relative to one_drop/data"""
import os,sys,subprocess,time,json,glob,shutil,base64
HERE=os.path.dirname(os.path.abspath(__file__));DATA=HERE+'/data';BOX=os.environ.get('BOX','/home/user/one-drop-pieces');REPO='chriskizer91-ops/one-drop-pieces';PARTS=['P1','P2','P8','P4','P5','P6','P7'];HELPERS=8
def sh(c,cwd=BOX,check=True,**k):
    r=subprocess.run(c,shell=True,cwd=cwd,capture_output=True,text=True,**k)
    if check and r.returncode:raise RuntimeError(c[:200]+'\n'+(r.stdout+r.stderr)[-800:])
    return r.stdout
def again(c,cwd=BOX,n=6):
    for i in range(n):
        try:return sh(c,cwd)
        except RuntimeError as e:
            if i==n-1:raise
            print('again:',str(e)[-160:].replace('\n',' '),flush=True);time.sleep(5*2**i)
def jobs(parts=PARTS):
    """all jobs; the parts take turns, so that the first pictures of every part come first"""
    L=[]
    for p in parts:
        f=f'{HERE}/parts/{p}/jobs.txt';J=[]
        if os.path.exists(f) and os.path.exists(f'{HERE}/parts/{p}/GO.txt'):          # GO.txt: the main session says that this list is final
            for l in open(f):
                if l.strip() and l[0]!='#':
                    n,c,m,g,r=[x.strip() for x in l.split('|')][:5];J.append(dict(part=p,name=n,cmd=c,min=float(m.split()[0]),gb=float(g.split()[0]),out=r.split()))
        L.append(J)
    o=[];t=[0.]*len(L);i=[0]*len(L);S=[max(sum(j['min'] for j in J),1e-9) for J in L]
    while any(i[k]<len(L[k]) for k in range(len(L))):
        k=min((k for k in range(len(L)) if i[k]<len(L[k])),key=lambda k:t[k]/S[k]);o.append(L[k][i[k]]);t[k]+=L[k][i[k]]['min'];i[k]+=1
    return o
def remote():
    """file → branch, for every finished piece on every helper's branch"""
    again("git fetch -q --filter=blob:none origin '+refs/heads/helper-*:refs/remotes/origin/helper-*'") if sh("git ls-remote --heads origin 'helper-*'",check=False).strip() else None;o={}
    for b in sh("git for-each-ref --format='%(refname:short)' refs/remotes/origin/helper-*").split():
        for f in sh(f'git ls-tree -r {b} -- results').split('\n'):
            if f:q,n=f.split('\t');o[n[8:]]=(b[7:],q.split()[2])
    return o
def pack(parts):
    for p in parts:
        n=[l.strip() for l in open(f'{HERE}/parts/{p[:2]}/'+('needs2.txt' if p[2:] else 'needs.txt')) if l.strip() and l[0]!='#'];miss=[f for f in n if not os.path.exists(DATA+'/'+f)]
        if miss:sys.exit(f'{p}: missing {miss[:5]}')
        d=f'{BOX}/packs/{p}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);open(d+'/list.txt','w').write('\n'.join(n)+'\n')
        sh(f"tar -C {DATA} -cf - -T {d}/list.txt | (command -v zstd >/dev/null && zstd -q -T3 -9 || gzip -5) | split -b 90M -d -a 3 - {d}/pack.",check=True);z=sorted(glob.glob(d+'/pack.*'));print(p,len(n),'files',len(z),'slices',sum(map(os.path.getsize,z))//2**20,'MB',flush=True)
        sh('git add packs/%s/list.txt'%p)
        for f in z:sh(f'git add {f}');sh(f'git commit -qm "{p}: {os.path.basename(f)}"',check=False);again('git push -q origin HEAD:main')          # one slice at a time: a push has a limit
def ready():
    """opens every pack on branch main that is not open here yet"""
    os.makedirs(DATA,exist_ok=True);again('git fetch -q origin main');P={}
    for l in sh('git ls-tree -r FETCH_HEAD -- packs').splitlines():
        q,f=l.split('\t');P.setdefault(f.split('/')[1],[]).append((f,q.split()[2]))
    for p,L in sorted(P.items()):
        z=[f for f,_ in L if '/pack.' in f];m=f'{DATA}/.opened_{p}_'+L[-1][1][:10]
        if not z or os.path.exists(m) or os.path.exists(f'{DATA}/.opened_{p}_{len(z)}'):continue
        for f in z:
            c="gzip -dc" if sh(f'git cat-file blob FETCH_HEAD:{z[0]} | head -c 2 | od -An -tx1',check=False).split()==['1f','8b'] else "zstd -dc";break
        r=subprocess.run(['bash','-o','pipefail','-c','('+' && '.join(f'git cat-file blob FETCH_HEAD:{f}' for f in z)+f') | {c} | tar -C {DATA} -xf -'],cwd=BOX)
        if r.returncode:raise RuntimeError(f'pack {p} did not open')
        open(m,'w').close();print(p,'opened',flush=True)
def do(j,me):
    t=time.time();print(f"{time.strftime('%H:%M')} {j['part']} {j['name']} (about {j['min']:.0f} min)",flush=True);log=f'/tmp/job_{j["part"]}_{j["name"]}.log'.replace(' ','_')
    for k in range(6):
        with open(log,'a') as L:r=subprocess.run(j['cmd'],shell=True,cwd=HERE,stdout=L,stderr=subprocess.STDOUT).returncode
        if all(os.path.exists(f'{DATA}/{f}') for f in j['out']):break                                                                                    # a job may stop after its minutes and carry on when called again
        if r:print('   stopped with',r,open(log).read()[-300:].replace('\n',' | '),flush=True)
    else:print('   GAVE UP',j['part'],j['name'],flush=True);return False
    for f in j['out']:
        d=f'{BOX}/results/{f}';os.makedirs(os.path.dirname(d),exist_ok=True);shutil.copy(f'{DATA}/{f}',d)
    m=f"{BOX}/results/log/{j['part']}_{j['name']}.json".replace(' ','_');os.makedirs(os.path.dirname(m),exist_ok=True);json.dump(dict(by=me,minutes=round((time.time()-t)/60,1)),open(m,'w'));sh('git add -f results');sh(f'''git commit -qm "{j['part']} {j['name']}"''',check=False);again(f'git push -q origin HEAD:refs/heads/helper-{me}');print(f'   done in {(time.time()-t)/60:.1f} min, sent',flush=True);return True
def claims():
    """who is at work on what: (part, name) → [(since, helper)]; the marks are empty files claims/PART__NAME__SECONDS on each helper's branch"""
    o={}
    for b in sh("git for-each-ref --format='%(refname:short)' refs/remotes/origin/helper-*").split():
        for f in sh(f'git ls-tree -r --name-only {b} -- claims').split():p,n,t=f[7:].split('__');o.setdefault((p,n),[]).append((int(t),int(b.split('-')[-1])))
    return o
def claim(j,me):
    d=BOX+'/claims';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);open(f"{d}/{j['part']}__{j['name']}__{int(time.time())}",'w').write('.');sh('git add -A claims');sh(f'git commit -qm "helper {me} takes {j["part"]} {j["name"]}"',check=False);again(f'git push -q origin helper-{me}')
def go(me,of):
    b=f'helper-{me}';born=os.path.getmtime(os.path.abspath(__file__))
    if sh('git rev-parse --abbrev-ref HEAD').strip()!=b:
        if sh(f"git ls-remote --heads origin {b}",check=False).strip():again(f'git fetch -q origin {b}');sh(f'git checkout -q -B {b} FETCH_HEAD')
        else:sh(f'git checkout -q -B {b}')
    bad=set();idle=0
    while True:
        sh('git pull -q origin claude/youthful-heisenberg-a7ganj',cwd=HERE,check=False)
        if os.path.getmtime(os.path.abspath(__file__))!=born:print('a newer helper.py has come: starting again with it',flush=True);os.execv(sys.executable,[sys.executable,os.path.abspath(__file__),'go',str(me),str(of)])
        ready();J=jobs();R=remote();C=claims();now=time.time()
        busy=lambda j:any(h!=me and now-t<60*(2.5*j['min']+20) for t,h in C.get((j['part'],j['name']),[]))                                        # an old mark counts for nothing: that helper has stopped
        left=[j for j in J if not all(f in R for f in j['out']) and (j['part'],j['name']) not in bad and not busy(j)]
        if not left:
            idle+=1
            if idle==1:print('nothing to do at the moment: waiting for new jobs',flush=True)
            if idle>90:print('no new jobs for a long time: finished');return
            time.sleep(120);continue
        idle=0;own=[j for j in left if any(h==me for _,h in C.get((j['part'],j['name']),[]))];j=(own or left)[0 if own else min(me-1,len(left)-1)]     # first what this helper had begun; else the first ones of the list, each helper one further, so that two never reach for the same
        claim(j,me);remote();O=[(t,h) for t,h in claims().get((j['part'],j['name']),[]) if now-t<60*(2.5*j['min']+20)]
        if O and min(O)[1]!=me:continue                                                                                                               # another was quicker
        if not do(j,me):bad.add((j['part'],j['name']))
def take():
    R=remote();J=jobs();w=[f for j in J for f in j['out']];n=0
    for f in w:
        p=f'{DATA}/{f}';q=f'{p}.part{os.getpid()}'                                          # two may fetch at the same time
        if f in R and not os.path.exists(p+'.from') :
            os.makedirs(os.path.dirname(p),exist_ok=True)
            for i in range(5):
                with open(q,'wb') as o:r=subprocess.run(['gh','api','-H','Accept: application/vnd.github.raw+json',f'repos/{REPO}/git/blobs/{R[f][1]}'],stdout=o,stderr=subprocess.DEVNULL).returncode
                if r==0 and os.path.getsize(q):os.replace(q,p);open(p+'.from','w').write(R[f][0]);n+=1;break
                time.sleep(4*2**i)
            else:print('could not fetch',f)
    miss=[f for f in w if f not in R];print(n,'new pieces;',len(w)-len(miss),'of',len(w),'done; missing',miss[:12])
def state():
    R=remote();J=jobs();T={}
    for f,(b,_) in R.items():
        if f.startswith('log/'):r=json.loads(sh(f'git show origin/{b}:results/{f}'));T.setdefault(r['by'],[]).append(r['minutes'])
    for p in PARTS:q=[j for j in J if j['part']==p];d=[j for j in q if all(f in R for f in j['out'])];print(p,len(d),'of',len(q),'jobs, left about',round(sum(j['min'] for j in q if j not in d)),'minutes of a machine')
    for b,t in sorted(T.items()):print('helper',b,len(t),'jobs',round(sum(t)),'minutes')
if __name__=='__main__':
    a=sys.argv[1:]
    dict(pack=lambda:pack(a[1:] or PARTS),ready=ready,go=lambda:go(int(a[1]),int(a[2])),take=take,state=state)[a[0]]()
