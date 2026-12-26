const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:960,H:408,film:{treeMul:1},code:look(look.moods.golden).code});const f=S.f;
const q={x:14480,z:10020,h:95,look:[14180,300,9300],fov:40};
await f.shot(q,'n-warm.jpg',{n:1});
for(const n of [1,2,3,5,9,18]){const a=Date.now(),c=cpu();const r=await f.shot(q,'n-'+n+'.jpg',{n,q:.97});log('n',n,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.tris)}
for(const t of [3e6,1.5e6]){await f.p.evaluate(t=>{FILM.treeTris=t},t);const a=Date.now();const r=await f.shot(q,'n-tris'+t/1e6+'.jpg',{n:5,q:.97});log('treeTris',t,Date.now()-a,r.times,r.tris)}
log(f.errs);
