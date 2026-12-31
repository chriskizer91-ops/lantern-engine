"""draws the part, carries on where it stopped.   python3 ../../heavy.py 2.5 2 -- python3 run.py [from to] [minutes=9] [redo]
   redo = draw again what is older than the start of this order (kept in data/parts/P4/redo.json, so that it can carry on too)"""
import sys,json
from draw import *
a=[x for x in sys.argv[1:] if x.replace('.','').isdigit()];a0,a1=(float(a[0]),float(a[1])) if len(a)>1 else (0,999);mins=float(next((x.split('=')[1] for x in sys.argv if x.startswith('minutes=')),9));t0=time.time();c0=time.process_time();J=C+'/redo.json';S=json.load(open(J)) if os.path.exists(J) else {}
key=f'{a0}-{a1}'
if 'redo' in sys.argv:S[key]=time.time();json.dump(S,open(J,'w'))
def ok(n):
    if not film.have('P4',n):return False
    m=os.path.getmtime(film.path('P4',n));T=film.at(n);return all(m>v for k,v in S.items() if float(k.split('-')[0])<=T<=float(k.split('-')[1]))
F=[n for n in film.span('P4') if a0<=film.at(n)<=a1 and not ok(n)];F=[n for j in(0,4,2,6,1,3,5,7) for n in F if n%8==j];d=0;L=open(C+'/cost.txt','a')
for n in F:
    if time.time()-t0>mins*60:break
    c=time.process_time();film.save('P4',n,frame(film.at(n)));d+=1;L.write(f'{n} {time.process_time()-c:.2f}\n')
print('drew',d,'of',len(F),'in',round(time.time()-t0),'s,',round(time.process_time()-c0),'s of processor');sys.exit(0 if d==len(F) else 3)
