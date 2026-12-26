const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.6},code:look(look.moods.day).code});let f=S.f;log('load',f.load,f.errs);
const L={pineday:{x:15020,z:7780,h:300,pitch:-.2,yaw:.47,fov:40,n:4},coastday:{x:43000,z:12800,h:260,pitch:-.12,yaw:-1.2,fov:42}};
for(const k in L){const a=Date.now(),c=cpu(),s=L[k];const r=await f.shot(s,'k-'+k+'.jpg',{n:s.n||5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,'ground',r.q.g|0,'y',r.q.y|0)}
log(f.errs);
