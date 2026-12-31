import sys;from grade12 import *
n=sys.argv[1];g=np.load(f'{D}/{n}_g.npy');s=np.load(f'{D}/{n}_s.npy');g=g/np.percentile(g[...,1],99);s=s/np.percentile(s[...,1],99);kg,ks,ex=[float(a) for a in sys.argv[2:5]];develop(g*kg+s*ks,sys.argv[5],exposure=ex,folder=D+'/ref',keep=False)
