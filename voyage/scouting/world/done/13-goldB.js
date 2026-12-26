const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.2},code:look(look.moods.golden).code});let f=S.f;log('load',f.load,f.errs);
await f.p.evaluate(req('ship.js'));
const L={leafgold:{x:14480,z:10020,h:95,look:[14180,300,9300],fov:40,n:4},coastgold:{x:3500,z:22600,h:300,look:[5200,60,19000],fov:40},fieldsgold:{x:11600,z:20700,h:240,look:[9700,150,19700],fov:40,n:4}};
for(const k in L){const a=Date.now(),c=cpu(),s=L[k];await f.p.evaluate(s=>{const A=AETHER,g=FILM.ship.g;g.visible=!!s;if(s)FILM.ship.place(s[0],s[1],s[2],s[3],0,s[4]||0)},s.ship||null);
 const r=await f.shot(s,'k-'+k+'.jpg',{n:s.n||5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,'ground',r.q.g|0,'y',r.q.y|0)}
log(f.errs);
