// node draw.js [--from 0] [--to 18.8] [--w 1920] [--fps 24] [--n 5] [--blur .5] [--dir out/NAME] [--times 0,5.5]
// draws the dive as numbered pictures f00000.jpg (number = time * fps, always counted from 0 s). Pictures already there are skipped, so it carries on where it stopped.
const a={};process.argv.slice(2).forEach((x,i,v)=>{if(x.startsWith('--'))a[x.slice(2)]=v[i+1]});
const fs=require('fs'),path=require('path'),W=+(a.w||1920),H=+(a.h||Math.round(W*9/32)*2),FPS=+(a.fps||24),N=+(a.n||5),BL=+(a.blur||.5),dir=path.resolve(__dirname,a.dir||`out/p${W}_${FPS}`);fs.mkdirSync(dir,{recursive:true});
Object.assign(process.env,{LOOK:'low',EL:'17',AZ:'98',MB:'9000',FINE:'.003',ST:'300',W,H,...process.env});process.env.W=W;process.env.H=H;
const {at}=require('./way.js'),{start}=require('./lib/film.js'),look=require('./lib/look.js'),S=require('./m_morn.js');
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const WHITE=t=>[ss(17.48,17.92,t),ss(17.66,18.0,t)];   // 1 cloud lit through from inside, 2 white fog on everything
let jobs=[];if(a.times)jobs=a.times.split(',').map(t=>({t:+t,f:`t${(+t).toFixed(2).padStart(5,'0')}.jpg`}));
else for(let i=Math.ceil((+(a.from||0))*FPS-1e-6);i<(+(a.to||18.8))*FPS-1e-6;i++)jobs.push({t:i/FPS,f:`f${String(i).padStart(5,'0')}.jpg`});
jobs=jobs.filter(j=>!fs.existsSync(path.join(dir,j.f)));
(async()=>{if(!jobs.length){console.log('all there');return}
 const L=look(S.mood),t00=Date.now();
 const f=await start({W,H,film:Object.assign({treeMul:1.6},S.film),code:L.code+'\nF.sun='+JSON.stringify(L.sun)+';'+S.code+';F.post=F.post.replace("if(isSky)o2=0.;","if(isSky||onSea)o2=0.;");'});
 await f.p.evaluate('window.X={}');await f.p.evaluate('('+S.setup.toString()+')()');await f.p.evaluate(`X.cloud=U=>{const c=U.cP.value;c[0].w=1000;c[2].x=X.white[0];c[2].y=X.white[1]};0`);
 console.log('ready',Date.now()-t00,f.errs.slice(0,3));let first=true,bad=0;
 for(const j of jobs){const t0=Date.now(),q=at(j.t),q2=at(j.t+BL/FPS);
  const r=await f.p.evaluate(([q,q2,t,dt,n,wh,first])=>{const F=FILM;X.white=wh;const r=F.settle(q,t,first?120:24),d=F.film(q,q2,t,dt,n);return {n:r.n,ms:r.ms,pend:r.pending,faults:r.faults,times:d.times,url:F.url(.95)}},[q,q2,j.t+20,BL/FPS,N,WHITE(j.t),first||!!a.times]);
  const tmp=path.join(dir,j.f+'.part');fs.writeFileSync(tmp,Buffer.from(r.url.split(',')[1],'base64'));fs.renameSync(tmp,path.join(dir,j.f));first=false;
  console.log(j.f,((Date.now()-t0)/1000).toFixed(2)+'s','settle',r.n+'/'+r.ms,'pend',r.pend,r.faults.length?JSON.stringify(r.faults).slice(0,200):'',r.times.join(','),f.errs.slice(0,2).join('|').slice(0,300))}
 await f.close();console.log('done')})().catch(e=>{console.log('FAIL',e);process.exit(1)});
