import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
import knots as K,pandas as pd,time,os
t=pd.read_pickle(K.D+'/table.pkl');sd=t.somaSide.fillna(t.rootSide);q=t[(sd=='R')&t.type.fillna('').str.match(sys.argv[1])].nlargest(int(sys.argv[2]),'swc');t0=time.time();A=[]
for b in q.bodyId:
    f=f'{K.D}/swc/{b}.npy'
    if os.path.exists(f):A+=K.one(f)
A.sort(key=lambda a:-a[0]);t=t.set_index('bodyId');print(time.time()-t0,len(q))
for a in A[:25]:print(round(a[0],2),a[1],t.type.get(a[1]),*a[2:])
