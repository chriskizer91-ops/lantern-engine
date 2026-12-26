// node clip.js shot W H n from to step [workdir]    a moving shot in the film page: ship, witch, camera, all from film time
const {start}=require('/tmp/claude-0/s/342291951561/scratchpad/ships/tm/film.js'),look=require('/tmp/claude-0/s/342291951561/scratchpad/world/look.js'),fs=require('fs');
const [,,shot,W,H,n,a,b,step,tag]=process.argv,S=require('./shots.js')[shot],SH='/tmp/claude-0/s/342291951561/scratchpad/ships/work/';
(async()=>{const L=look(look.moods[S.mood||'golden']),T0=Date.now(),T=()=>((Date.now()-T0)/1000).toFixed(1),O=`${__dirname}/clip/${shot}${tag||''}/`;fs.mkdirSync(O,{recursive:true});
 const f=await start({W:+W,H:+H,film:Object.assign({treeMul:1.6},S.film),code:L.code+'\nF.sun='+JSON.stringify(L.sun)+';'});try{
 await f.p.evaluate(e=>{window.__AIRSHIP_T=THREE;window.SHIP_ENV=e},S.env||.7);
 if(S.ship){await f.p.addScriptTag({path:SH+'airship-kit.js'});await f.p.addScriptTag({path:SH+'ship-in-film.js'});console.log('ship',T(),JSON.stringify(await f.p.evaluate(()=>SHIPF.load('brig',{rail:1,wood:true,pilot:true}))))}
 if(S.witch){await f.p.evaluate(()=>{let e=null;SHIPF.s.root.traverse(o=>{for(const m of [].concat(o.material||[]))e??=m.envMap});window.WITCH_ENV=e});await f.p.addScriptTag({path:__dirname+'/witch-in-film.js'});console.log('witch',T(),JSON.stringify(await f.p.evaluate(([d,g])=>WITCH.load(d,{glow:g}),['file://'+__dirname+'/witch/'+S.witch+'/',S.glow??1])))}
 await f.p.evaluate(s=>{window.X=(0,eval)('('+s+')')();X.init?.()},S.page.toString());
 const o=[];for(let i=+a;i<+b;i+=+step){const r=await f.p.evaluate(async([i,n,first])=>{const F=FILM,t=20+i/30,h=1/60;const a0=F.real();if(X.witch!=null||window.WITCH?.group){const w0=X.wf(i/30)*30;await WITCH.ready(w0);const pre=F.before;if(!X.hooked){X.hooked=1;F.before=(A,m,tt)=>{WITCH.set(X.wf(tt-20)*30);pre?.(A,m,tt)}}WITCH.set(w0)}
   const q=F.seat(X.cam(i/30)),q2=F.seat(X.cam(i/30+h));if(window.SHIPF)SHIPF.near=X.near??.3;const s=first?F.settle(q,t,90):(F.step(q,t,1/30),{n:1,pending:AETHER.pending});const a1=F.real();const d=F.film(q,q2,t,h,n);return {set:a1-a0|0,times:d.times,tris:d.tris,pending:AETHER.pending,sn:s.n,url:F.url(.95),all:F.real()-a0|0,faults:AETHER.faults.map(x=>x.key)}},[i,+n,i==+a]);
  fs.writeFileSync(O+String(i).padStart(4,'0')+'.jpg',Buffer.from(r.url.split(',')[1],'base64'));delete r.url;o.push(r.all);console.log(i,T(),JSON.stringify(r))}
 console.log('per frame ms',o.slice(1).reduce((x,y)=>x+y,0)/Math.max(1,o.length-1)|0,f.errs.slice(0,5));
 }finally{await f.close()}})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,1200));process.exit(1)});
