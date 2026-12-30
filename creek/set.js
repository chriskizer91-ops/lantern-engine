// A set that stays open, for trying things:  node set.js 7020 1920 1080 1.5 [film]
// POST js to http://127.0.0.1:7020/?file.jpg  -> a picture (data url) is saved there, anything else is printed
const {open}=require('./studio'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const [,,port=7020,W=1920,H=1080,ss=1.5,film]=process.argv;const L=[];const t0=Date.now();const g=await open({W:+W,H:+H,ss:+ss,log:s=>L.push(s)});
if(film)await g.ev(require('./studio').film(film));console.log('open',(Date.now()-t0)/1000,'s',g.gpu,L.splice(0).join('\n'));
for(const k of ['SIGTERM','SIGINT'])process.on(k,()=>{g.close().catch(()=>{}).then(()=>process.exit(0));setTimeout(()=>process.exit(0),1500);});
let q0=Promise.resolve();
http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',()=>{q0=q0.then(async()=>{const t=Date.now();let o;try{o=await g.ev(d);if(typeof o==='string'&&o.startsWith('data:image')){const f=decodeURIComponent(q.url.split('?')[1]);fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,Buffer.from(o.split(',')[1],'base64'));o=f;}o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,1500);}r.end(o+' ['+((Date.now()-t)/1000).toFixed(1)+' s] '+[...new Set(L.splice(0))].join('\n')+'\n');});});}).listen(+port,'127.0.0.1');console.log('ready');})().catch(e=>{console.log('FAIL',e);process.exit(1);});
