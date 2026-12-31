"""writes jobs.txt.   python3 jobs.py     (moments: keylist.py; minutes on 4 processors: MIN below, measured)"""
from keylist import *
MIN=dict(eye=5.,close=5.,whole=2.,flower=1.6,fclose=1.6,drop=.75,fly=1.6);GB=dict(eye=6,close=8,whole=8,flower=6,fclose=6,drop=6,fly=9);START=.5
def split(L,per):
    """cuts a list into jobs of about 20 minutes. every job takes every k-th picture, so that the first jobs already give a coarse set of the whole stretch"""
    k=max(1,math.ceil(len(L)*per/19.));o=[];order=sorted(range(k),key=lambda i:int(format(i,'06b')[::-1],2));return [L[i::k] for i in order]
def rows():
    R=[]
    for nm,kind,L,more in(('eye','eye',EYE,''),('close','whole',CLOSE,' fine'),('whole','whole',WHOLE,''),('flower','flower',FLOWER,''),('fclose','flower',FCLOSE,' fine'),('drop','drop',DROP,''),('fly','fly',FLY,'')):
        J=split(L,MIN[nm])
        for i,l in enumerate(J):
            out=[f'parts/P8/K1/{kind}_{n:05d}.exr' for n in l]+([f'parts/P8/K1/shade_{n:05d}.exr' for n in l if n/24<249.75] if nm=='fly' else [])
            R.append(((i+.5)/len(J),f"{nm}{i+1:02d} | HEAVY_CORES=4 python3 parts/P8/full.py {kind} {','.join(map(str,l))}{more} minutes=26 | {START+len(l)*MIN[nm]:.0f} | {GB[nm]} | {' '.join(out)}"))
    return [r for _,r in sorted(R,key=lambda q:q[0])]
if __name__=='__main__':
    R=rows();open(HERE+'/parts/P8/jobs.txt','w').write('# P8: name | command, run from one_drop | minutes on 4 processors | gigabytes | result files relative to one_drop/data\n'+'\n'.join(R)+'\n');print(len(R),'jobs',sum(float(r.split('|')[2]) for r in R)/60,'machine hours')
