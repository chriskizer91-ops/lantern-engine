const look=req('look.js'),shots=req('shots.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:960,H:408,film:{treeMul:2},code:look(look.moods.day).code});let f=S.f;log('load',f.load,f.errs);
log(await f.p.evaluate(req('ship.js')));
await f.p.evaluate(()=>{const A=AETHER;FILM.ship.place(14300,A.groundY(14300,9700)+85,9700,2.2,0,.05)});
const L={shipnear:{x:14300+62,z:9700+42,h:98,look:[14300,350,9700],fov:40},shipshadow:{x:14300+150,z:9700+210,h:210,look:[14330,262,9720],fov:44},shipair:{x:14230,z:9760,y:360,look:[14300,352,9700],fov:42},
 wicktown:{x:13486+90,z:18380+120,h:48,look:[13480,null,18380],fov:44},
 falls:{x:10630,z:22821,h:82,pitch:-.14,yaw:.20,fov:44},mist:{x:35220,z:7750,h:140,look:[35000,null,7350],fov:42},dawnroost:{x:13250,z:11380,h:140,look:[13250,null,10980],fov:42}};
for(const k in L){const a=Date.now(),c=cpu();const r=await f.shot(L[k],'d7-'+k+'.jpg',{n:4});log(k,Date.now()-a,'cpu',cpu()-c,r.times,r.tris)}
log(await f.p.evaluate(()=>JSON.stringify(AETHER.use('water').drops.map(d=>({x:d.x|0,z:d.z|0,dx:+d.dx.toFixed(2),dz:+d.dz.toFixed(2),H:+(d.top-d.bottom).toFixed(1),w:d.width|0,b:d.bottom|0})).sort((a,b)=>b.H*b.w-a.H*a.w).slice(0,12))));
log(f.errs);
