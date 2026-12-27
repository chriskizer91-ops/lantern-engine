"""The final drawing, one shot after another, small steps, carries on where it stopped.   python3 final.py [--only a1,b1] [--W 2560 --H 1088]"""
import sys,os,json,subprocess,time,glob
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);C=json.load(open('clock.json'));S={k['id']:k for k in C['shots']};a=dict(W='2560',H='1088',out='out/final2k',only='')
for i in range(1,len(sys.argv),2):a[sys.argv[i][2:]]=sys.argv[i+1]
J=dict(node='node page.js {id}',n='node shots/{id}.js',p='python3 shots/{id}.py')
#    shot: how, n, and stretches that need more (from, to, n)
P=json.load(open('final.json'))
LOG=open('out/final.log','a')
def have(k):return len(glob.glob(f"{a['out']}/{k}/[0-9]*.jpg"))
def run(cmd,t):
    t0=time.time();p=subprocess.run('nice -n 19 timeout -k 10 %d %s'%(t,cmd),shell=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);return p.returncode,time.time()-t0,p.stdout[-600:]
done=set()
def nxt():
    for k in (a['only'].split(',') if a['only'] else json.load(open('final.json'))['order']):
        if k not in done and not(k in S and have(k)>=S[k]['f1']-S[k]['f0']):return k
for k in iter(nxt,None):
    done.add(k);P=json.load(open('final.json'))
    q=P['shots'].get(k);
    if not q:continue
    N=S[k]['f1']-S[k]['f0'];bad=0
    while have(k)<N and bad<4:
        q=json.load(open('final.json'))['shots'].get(k)
        if not q:break
        b=have(k);base=J[q['how']].format(id=k)+f" --W {a['W']} --H {a['H']} --out {a['out']}"+(' --every 1' if q['how']=='p' else '');rc=dt=0;o=''
        for f,t,n in q.get('more',[]):
            rc,dt,o=run(f'{base} --n {n} --from {f} --to {t}',5400)
        rc,dt,o=run(f"{base} --n {q['n']}",5400);g=have(k)-b;bad=bad+1 if g==0 else 0
        print(time.strftime('%H:%M'),k,have(k),'of',N,'+%d'%g,'%.0f s'%dt,'%.1f a picture'%(dt/max(1,g)),'' if have(k)>=N else 'rc %s %s'%(rc,o[-300:]),file=LOG,flush=True)
print(time.strftime('%H:%M'),'end of the list',file=LOG,flush=True)
