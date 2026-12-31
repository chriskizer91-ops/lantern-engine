from scene import *
zf=135.;cam=view(q,19,288,zf,52);ap=cam.f*13;C=Crowd();L=pd.read_pickle(D+'/seen.pkl');rg=np.random.default_rng(4)
near=[13842,11009,35663,24867,46077,11134];mid=[10016,10729,17605,12521]
warm=lambda P:.25+.75*np.exp(-np.linalg.norm(P-q,axis=1)/38)
Z=full(MAIN,1.,warm=warm)
for b in near:Z+=shell(b,.16)
for b in mid:Z+=shell(b,.3)
o=L[(L.big<60)&(L.b!=MAIN)&~L.b.isin(near+mid)];o=o[rg.random(len(o))<.012];say('crowd',len(o));Z+=crowd(C,cam,zf,ap,{int(b):.35*np.exp(rg.normal(0,.8)) for b in o.b})
S=pack(Z);say('patches',len(S['P'])/1e6);G=shine(S,PAL);say('light')
np.savez(D+'/try/S9.npz',**S)
I,al,n=look(cam,S,G,PAL,zf,ap,far=520,rim=.3,mu=.5,deep=90,veil=.3);say(n,I.max(),np.percentile(I,[50,99]));develop(I,'t9',exposure=.8,keep=False,folder=D+'/try')
