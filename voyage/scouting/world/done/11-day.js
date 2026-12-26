const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.3},code:look(look.moods.day).code});let f=S.f;log('load',f.load,f.errs);
await f.p.evaluate(req('ship.js'));
const ship=(x,z,h,yaw,roll=0)=>f.p.evaluate(([x,z,h,yaw,roll])=>{const A=AETHER;FILM.ship.place(x,Math.max(0,A.groundY(x,z))+h,z,yaw,0,roll);return FILM.ship.g.position.y},[x,z,h,yaw,roll]);
await ship(13180,11240,42,1.9,.06);
const L={shipshadow:{x:13275,z:11345,h:62,look:[13195,214,11235],fov:46},falls:{x:10630,z:22811,h:62,pitch:-.12,yaw:.20,fov:46},forestfloor:{x:14420,z:9940,h:1.7,pitch:-.02,yaw:.18,fov:46}};
for(const k in L){const a=Date.now(),c=cpu();const r=await f.shot(L[k],'k-'+k+'.jpg',{n:5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,r.q.g|0)}
log(f.errs);
