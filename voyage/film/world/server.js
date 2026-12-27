// persistent film set: POST js body to 127.0.0.1:PORT ; body runs as async function(f,start,fs,log)
const http=require('http'),fs=require('fs');const start=(...a)=>{delete require.cache[require.resolve('./film.js')];return require('./film.js').start(...a)};
let f=null;const S={};const PORT=+process.argv[2]||7741;
http.createServer((q,r)=>{let b='';q.on('data',d=>b+=d);q.on('end',async()=>{const out=[];const log=(...a)=>out.push(a.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '));
 try{const req=m=>{const q=require.resolve('/tmp/claude-0/s/342291951561/scratchpad/world/'+m);delete require.cache[q];return require(q)};const fn=new (Object.getPrototypeOf(async()=>{}).constructor)('S','start','fs','log','req',b);await fn(S,start,fs,log,req)}catch(e){log('ERR',String(e.stack||e).slice(0,900))}
 r.end(out.join('\n')+'\n')})}).listen(PORT,'127.0.0.1');
