// Draws a shot in the Aethermoor page.   node page.js ID [--W 1920 --H 816 --n 4 --every 1 --from 0 --to 9 --at 0,1.5,3 --part 0/2 --out out/draft]
// Writes out/<dir>/<ID>/00000.jpg, numbered by the picture's place in the whole film (24 a second). Pictures that exist are skipped. s = seconds since the shot began.
// shots/ID.js:  module.exports={ mood:'golden2', ship:true, film:{treeMul:1.6}, cast:{kore:'kore_leap'}, t0:20, near:.3, page(X,{A,F,shot,key}){ X.seat=s=>({x,y,z,yaw,…}); X.cam=s=>({x,y|h,z,look|yaw+pitch,fov,roll}); X.cast=s=>({kore:{f:s*30,on:'ship'|'land',x,y,z,yaw,pitch,roll}}) } }
const fs=require('fs'),path=require('path'),{start}=require('./lib/film.js'),L0=require('./lib/look.js'),C=require('./clock.json');
const a=process.argv.slice(2),id=a[0],o={W:1920,H:816,n:4,every:1,out:'out/draft',part:'0/1',q:.95};for(let i=1;i<a.length;i+=2)o[a[i].replace(/^--/,'')]=a[i+1];
// the ship's windows, lamp drum and brass band in the finer pictures (lib/shipart). The other finished shots keep the old ones: add a shot here only if ALL of it is drawn again. --fine 1 or --fine 0 for a test
const FINE=['c1','c2','b9','b6','b11','g1','g4'];
const shot=C.shots.find(k=>k.id===id.split('.')[0]),S=require('./shots/'+id+'.js'),t0=S.t0??20,fps=C.fps;if(!shot)throw 'no such shot '+id;
(async()=>{const T1=Date.now(),sec=()=>((Date.now()-T1)/1000).toFixed(1);const O=path.resolve(__dirname,o.out,id)+'/';fs.mkdirSync(O,{recursive:true});
 let P=[];if(o.at)P=String(o.at).split(',').map(s=>Math.round((shot.a+ +s)*fps));else for(let f=shot.f0;f<shot.f1;f+=+o.every){const s=f/fps-shot.a;if(s>=+(o.from??-1)&&s<+(o.to??1e9))P.push(f)}
 const [pi,pn]=o.part.split('/').map(Number);P=P.slice(Math.floor(P.length*pi/pn),Math.floor(P.length*(pi+1)/pn)).filter(f=>!fs.existsSync(O+String(f).padStart(5,'0')+'.jpg'));if(!P.length){console.log(id,'nothing to draw');return}
 const m=typeof S.mood==='object'?S.mood:L0.moods[S.mood||'golden2'],L=L0(m);
 const f=await start({W:+o.W,H:+o.H,film:Object.assign({treeMul:1.6},S.film),code:L.code+'\nF.sun='+JSON.stringify(L.sun)+';'+(S.code||'')});try{
 await f.p.addScriptTag({path:__dirname+'/lib/witch.js'});
 if(S.ship){await f.p.evaluate(e=>{window.__AIRSHIP_T=THREE;window.SHIP_ENV=e},S.env??.7);await f.p.addScriptTag({path:__dirname+'/lib/airship-kit.js'});await f.p.addScriptTag({path:__dirname+'/lib/ship-in-film.js'});await f.p.evaluate(o=>SHIPF.load('brig',Object.assign({rail:1,wood:true,pilot:true},o)),Object.assign({fine:+(o.fine??FINE.includes(shot.id))?'file://'+__dirname+'/lib/shipart/':null},S.ship===true?{}:S.ship))}
 for(const x of S.scripts||[])await f.p.addScriptTag({path:path.resolve(__dirname,x)});
 for(const [k,d] of Object.entries(S.cast||{}))console.log('cast',k,await f.p.evaluate(async([k,d,g])=>{let e=null;window.SHIPF?.s.root.traverse(o=>{for(const m of [].concat(o.material||[]))e??=m.envMap});const w=await CAST.load(k,d,{env:e,glow:g});return w.parts.length+' parts, '+w.path.length+' steps'},[k,'file://'+__dirname+'/cast/'+(d.dir||d)+'/',d.glow??S.glow??.5]));
 if(S.setup)await f.p.evaluate('('+S.setup.toString()+')()');
 await f.p.evaluate(([src,shot,key,t0])=>{const X=window.X={};const F=FILM,A=AETHER;(0,eval)('('+src+')')(X,{A,F,shot,key,t0});
  if(window.SHIPF&&X.seat)SHIPF.seat=t=>X.seat(t-t0);X.ship=(s,p,q,fov)=>SHIPF.cam(t0+s,p,q,fov);        // a camera in the ship's own measure
  const place=t=>{if(!X.cast)return;const c=X.cast(t-t0);for(const k in c){const w=CAST.all[k],e=c[k],g=w.group;g.visible=e.show!==false;const par=e.on==='ship'?SHIPF.s.root:A.scene;if(g.parent!==par)par.add(g);w.set(e.f);g.rotation.order='YXZ';g.position.set(e.x||0,e.y||0,e.z||0);g.rotation.set(e.pitch||0,e.yaw||0,e.roll||0);g.updateMatrixWorld(true)}};
  const b=F.before;F.before=(a,m,t)=>{place(t);X.before?.(t-t0,m);b?.(a,m,t)}},[ 'function '+S.page.toString().replace(/^(async\s+)?(function\s*)?/,'').replace(/^page/,'page'),shot,C.key,t0]);
 let last=null;for(const k of P){const s=k/fps-shot.a;const r=await f.p.evaluate(async([s,t0,n,first,dt,near,q,shut])=>{const F=FILM,A=AETHER,t=t0+s,a0=F.real();
   if(X.cast){const c=X.cast(s);for(const k in c)await CAST.all[k].ready(c[k].f)}
   if(window.SHIPF)SHIPF.near=X.near??near;const q0=F.seat(X.cam(s)),q2=F.seat(X.cam(s+shut));q2.yaw=q0.yaw+Math.atan2(Math.sin(q2.yaw-q0.yaw),Math.cos(q2.yaw-q0.yaw));if(!window.SHIPF&&(X.near??near))A.camera.near=X.near??near;
   const e=first?F.settle(q0,t,90):(()=>{const m=Math.max(1,Math.min(4,Math.round(dt*24)));for(let i=1;i<=m;i++)F.step(q0,t-(m-i)/24,1/24);return {n:m}})();
   const d=F.film(q0,q2,t,shut,n);const c=q0.y-Math.max(A.groundY(q0.x,q0.z),A.waterY(q0.x,q0.z));return {url:F.url(q),clear:+c.toFixed(1),pend:A.pending,ms:F.real()-a0|0,faults:A.faults.map(x=>x.key),tris:d.tris}},
   [s,t0,+o.n,last===null||(k-last)/fps>.5,last===null?1/24:(k-last)/fps,S.near??null,+o.q,S.shutter??1/48]);
  fs.writeFileSync(O+'t.tmp'+pi,Buffer.from(r.url.split(',')[1],'base64'));fs.renameSync(O+'t.tmp'+pi,O+String(k).padStart(5,'0')+'.jpg');delete r.url;last=k;console.log(id,k,s.toFixed(2),sec(),JSON.stringify(r))}
 if(f.errs.length)console.log('page says',f.errs.slice(0,4));}finally{await f.close()}})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,1500));process.exit(1)});
