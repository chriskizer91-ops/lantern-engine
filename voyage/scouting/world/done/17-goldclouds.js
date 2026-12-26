const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1},code:look(look.moods.goldclouds).code});let f=S.f;log('load',f.load,f.errs);
await f.p.evaluate(req('ship.js'));
const L={goldclouds:{x:20500,z:33500,y:4200,look:[22500,600,17000],fov:42,n:7,ship:[20620,4060,33260,-.1,.05]}};
for(const k in L){const a=Date.now(),c=cpu(),s=L[k];await f.p.evaluate(s=>{const A=AETHER,g=FILM.ship.g;g.visible=!!s;if(s)FILM.ship.place(s[0],s[1],s[2],s[3],0,s[4]||0)},s.ship||null);
 const r=await f.shot(s,'k-'+k+'.jpg',{n:s.n||5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,'ground',r.q.g|0,'y',r.q.y|0)}
log(f.errs);
