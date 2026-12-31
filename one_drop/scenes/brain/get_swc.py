import sys;sys.path.insert(0,'/home/user/lantern-engine/one_drop/scenes/brain')
from get import *
d=pd.read_pickle(D+'/table.pkl');r=np.random.default_rng(3);sd=d.somaSide.fillna(d.rootSide)
a=d[(d.superclass.isin(['visual_projection','visual_centrifugal']))&(sd=='R')];b=d[(d.superclass=='ol_intrinsic')&(sd=='R')];big=b[b.swc>1.2e5];b2=b.drop(big.index);b2=b2.sample(9000,random_state=1);c=d[d.superclass.isin(['descending_neuron','cb_intrinsic','ascending_neuron'])&(sd=='R')];c=pd.concat([c[c.swc>3e5],c[c.swc<=3e5].sample(3000,random_state=1)])
q=pd.concat([a,big,b2,c]);print(len(a),len(big),len(b2),len(c),q.swc.sum()/1e9)
from collections import Counter
def f(b):
    try:return swc(int(b)) is not None
    except Exception as e:return str(e)[:60]
print(Counter(many(f,q.bodyId.values,32)));q.to_pickle(D+'/got.pkl')
