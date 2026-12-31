from scene import *
d=pd.read_pickle(D+'/somas_seen.pkl');rg=np.random.default_rng(11);t=pd.read_pickle(D+'/table.pkl').set_index('bodyId')
a=d[(d.x>1120)&(d.x<1800)&(d.dz>-22)&(d.dz<45)&(d.mb<6)&(d.mb>.4)];b=d[(d.x>1700)&(d.dz>40)&(d.dz<220)];f=d[(d.dz<-18)&(d.mb<5)]
S=list(a.sample(34,random_state=5).bodyId)+list(b.sort_values("mb").iloc[:200].sample(min(16,len(b)),random_state=5).bodyId)+list(f.sample(8,random_state=5).bodyId)+[537004,10112,11551,10403,10284,16606,15422]
print(len(a),len(b),len(f));L=t.somaLocation
def one(b):
    try:mesh(int(b));swc(int(b));return int(b)
    except Exception as e:print(b,e)
S=[s for s in many(one,S,8) if s];say('meshes',len(S));u=d.set_index('bodyId')
for b in S:
    skins(b,.12 if abs(u.dz[b])>12 else .06)
say('skins')
n=0
for b in S:
    if abs(u.dz[b])<9:c=np.array(L[b])*.008;o=inside(b,c-9,c+9,rmin=.3,name=f'{b}_s');n+=1;say(b,len(o['P']))
np.save(D+'/somas.npy',np.array([(b,u.x[b],u.y[b],u.dz[b]) for b in S]));
