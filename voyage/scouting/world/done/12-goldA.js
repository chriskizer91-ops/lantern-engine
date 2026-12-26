const look=req('look.js'),cpu=req('cpu.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:1920,H:816,film:{treeMul:1.2},code:look(look.moods.golden).code});let f=S.f;log('load',f.load,f.errs);
await f.p.evaluate(req('ship.js'));
const L={mesa:{x:39465,z:22860,h:500,pitch:-.2,yaw:.5,fov:40,ship:[39250,640,22420,.5,.08]},keep:{x:23760,z:12900,h:95,look:[23360,190,12380],fov:36,ship:[23240,262,12250,-1.2,.05]},peaks:{x:27600,z:8300,y:3000,look:[31500,2350,5600],fov:36}};
for(const k in L){const a=Date.now(),c=cpu(),s=L[k];await f.p.evaluate(s=>{const A=AETHER,g=FILM.ship.g;g.visible=!!s;if(s)FILM.ship.place(s[0],s[1],s[2],s[3],0,s[4]||0)},s.ship||null);
 const r=await f.shot(s,'k-'+k+'.jpg',{n:s.n||5});log(k,Date.now()-a,'cpu',(cpu()-c).toFixed(1),r.times,r.tris,'ground',r.q.g|0,'y',r.q.y|0)}
log(f.errs);
