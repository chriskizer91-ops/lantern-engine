"""numbers for the report about 11: what share is real, how the river runs. python3 facts11.py"""
from river11 import *
P=lambda k,v:float(DONE.get(k,v));F=np.load(D+'/f11_list.npz');x,y,d,L,red,cr=[F[k].astype(float) for k in('x','y','d','L','red','crowd')];real=F['real'];add=F['added']>0
C=1/(1+(P('cc',7)/np.maximum(cr,.1))**P('cp',2.2));C=P('c0',.06)+(1-P('c0',.06))*C;f=light(x,y,d,P)*C/np.maximum(d,.3)**1.4;b=f*L**P('lp',1.35);inn=(x>0)&(x<1920)&(y>0)&(y<804)
i=np.argsort(-b*inn)
for n in(100,1000,5000,16000):q=i[:n];print('brightest',n,'real',round(real[q].mean()*100),'% ; without the added cluster galaxies',round(real[q][~add[q]].mean()*100),'%')
print('real in frame',(real&inn).sum(),'all in frame',inn.sum());r=off(to3(x,y,d));m=(r<7.5)&inn;print('within 7.5 Mpc of the river line: real',(m&real).sum(),'all',m.sum(),'light share real',round(b[m&real].sum()/b[m].sum(),2))
A=to3(*RIVER.T);v=(RIVER[:,0]>=0)&(RIVER[:,0]<=1920);A=A[v];s=np.linalg.norm(np.diff(A,axis=0),axis=1).sum();print('river length in frame',s.round(1),'Mpc =',(s*3.2616).round(),'million light years; depth from camera',(A[:,2].min()*3.2616).round(),(A[:,2].max()*3.2616).round(),'home 727')
m=(r<15)&real&(L>.3)&inn;m0=(d>.55)&(d<.85)&real&(L>.3)&inn;print('real galaxies brighter than .3 L* at river depth',m0.sum(),'of them within 7.5 Mpc of the line',(m0&(r<7.5)).sum())
for a in(1.,10.):pass
wide=36*np.maximum(L,1e-4)**.36/1e3/(d*DIST)*FF;print('widest far galaxy px',np.sort(wide[inn])[-5:].round(2))
tt=[('s214',),]
cam=camera(1920);near(cam,P);stream(cam,P)
