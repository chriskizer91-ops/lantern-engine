import pandas as pd,sys
d=pd.read_feather('/home/user/lantern-engine/one_drop/data/brain/ann.feather');print(d.shape);print(d.columns.tolist())
for c in ('superclass','class','type','flywireType'):
    if c in d:print(d[c].value_counts().head(40))
