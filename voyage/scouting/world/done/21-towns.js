const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.2},code:look(look.moods.golden).code});let f=S.f;log('load',f.load,f.errs);
await f.p.evaluate(req('ship.js'));
const G=await f.p.evaluate(()=>[[35000,7350],[34900,7480],[13480,18380],[14300,9700]].map(q=>[q.join(),AETHER.groundY(...q)]));const GM=Object.fromEntries(G);const g=(x,z)=>GM[x+','+z];log(G);const L={misthollow:{x:34650,z:7850,h:150,look:[35010,g(35000,7350)+35,7330],fov:38,ship:[34900,g(34900,7480)+120,7480,.8,.05]},wickhollow:{x:13560,z:18520,h:42,look:[13478,g(13480,18380)+8,18370],fov:44,n:4},shipclose:{x:14330,z:9760,h:98,look:[14300,g(14300,9700)+93,9700],fov:46,n:4,ship:[14300,g(14300,9700)+85,9700,2.2,.05]}};
for(const k in L){const a=Date.now(),c=cpu(),s=L[k];await f.p.evaluate(s=>{const A=AETHER,g=FILM.ship.g;g.visible=!!s;if(s)FILM.ship.place(s[0],s[1],s[2],s[3],0,s[4]||0)},s.ship||null);
 const r=await f.shot(s,'k-'+k+'.jpg',{n:s.n||5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,'ground',r.q.g|0,'y',r.q.y|0)}
log(f.errs);
