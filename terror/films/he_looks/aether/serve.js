// node serve.js PORT MOODFILE   keeps one page open; POST {name,s,o} draws a still into pic/name.jpg; POST {js} runs in page
const http=require('http'),fs=require('fs'),{start}=require('./lib/film.js'),look=require('./lib/look.js');
const [port,mf]=process.argv.slice(2);
(async()=>{const S=require(require('path').resolve(mf)),m=typeof S.mood==='string'?look.moods[S.mood]:S.mood,L=look(m);
 const f=await start({W:S.W||1920,H:S.H||816,film:Object.assign({treeMul:1.6},S.film),code:L.code+'\nF.sun='+JSON.stringify(L.sun)+';'+(S.code||'')+';F.post=F.post.replace("if(isSky)o2=0.;","if(isSky||onSea)o2=0.;");'});
 await f.p.evaluate('window.X={}');if(S.setup)await f.p.evaluate('('+S.setup.toString()+')()');if(S.init)await f.p.evaluate(S.init+';0');
 console.log('ready',f.load,f.errs.slice(0,3));
 http.createServer((q,r)=>{let b='';q.on('data',d=>b+=d);q.on('end',async()=>{try{const j=JSON.parse(b);if(j.quit){r.end('bye');await f.close();process.exit()}
  if(j.js){r.end(JSON.stringify(await f.p.evaluate(j.js)));return}
  const t0=Date.now(),z=await f.shot(j.s,__dirname+'/pic/'+j.name+'.jpg',j.o||{n:4});r.end(JSON.stringify({name:j.name,sec:(Date.now()-t0)/1000,settle:z.ms,steps:z.n,times:z.times,tris:z.tris,pend:z.pending,faults:z.faults,q:z.q,errs:f.errs.slice(0,3)})+'\n')}catch(e){r.end('ERR '+String(e.stack||e).slice(0,600)+'\n')}})}).listen(+port,'127.0.0.1');
})().catch(e=>{console.log('FAIL',e);process.exit(1)});
