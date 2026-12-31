import sys,draw11 as d,numpy as np;from kit import develop
kw=dict(a.split('=') for a in sys.argv[2:]);P=lambda k,v:float(kw.get(k,v))
d.ROLL=P('roll',0);cam=d.camera(1920,P('dist',223),P('fov',45));G=d.galaxies();s=d.paint(cam,G,pw=P('pw',1.6),far=P('far',.45));print(np.percentile(s[...,1],[50,90,99,99.9]));s/=np.percentile(s[...,1],99);develop(s*P('k',.8),sys.argv[1],folder=d.D+'/ref',keep=False)
