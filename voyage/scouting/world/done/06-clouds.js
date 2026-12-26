const look=req('look.js'),shots=req('shots.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:960,H:408,film:{treeMul:2},code:look(look.moods.goldclouds).code});let f=S.f;log('load',f.load,f.errs);
const L={gc1:{x:20500,z:33500,y:5200,look:[22500,600,17000],fov:42},gc2:{x:27500,z:14000,y:3000,look:[31500,2100,6500],fov:42}};
for(const k in L){const a=Date.now(),c=cpu();const r=await f.shot(L[k],'cloud-'+k+'.jpg',{n:5});log(k,Date.now()-a,'cpu',cpu()-c,r.times,r.tris,r.wood)}
log(f.errs);await f.close();
S.f=await start({W:960,H:408,film:{treeMul:2},code:look(look.moods.cloudsea).code});f=S.f;log('load',f.load,f.errs);
const Q={cs1:{x:26000,z:15500,y:1900,look:[31500,1500,6500],fov:42},cs2:{x:36000,z:14500,y:1650,look:[32500,1700,6000],fov:38}};
for(const k in Q){const a=Date.now(),c=cpu();const r=await f.shot(Q[k],'cloud-'+k+'.jpg',{n:5});log(k,Date.now()-a,'cpu',cpu()-c,r.times,r.tris)}
log(f.errs);
