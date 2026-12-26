// A set that stays open, for trying things:  node set.js 7010 960 432 high
// then  POST js to http://127.0.0.1:7010/   and it answers with what the js returns (a promise is waited for). A picture is saved where the address says:
//   curl -s --noproxy '*' --data-binary "K.still({u:0,v:-1800,look:'sea',cam:(K,T,s)=>({eye:[6,1.2,-1780],at:[6,2,-1800],fov:.8})})" 'http://127.0.0.1:7010/?/tmp/a.jpg'
//   curl -s --noproxy '*' --data-binary @drive/parts/pan.js http://127.0.0.1:7010/        loads a changed file again
const {open}=require('./studio'),http=require('http'),fs=require('fs');
(async()=>{const [,,port=7010,W=960,H=432,quality='high']=process.argv;const L=[];const t0=Date.now();const g=await open({W:+W,H:+H,quality,log:s=>L.push(s)});console.log('open',(Date.now()-t0)/1000,'s',g.software);
http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',async()=>{const t=Date.now();let o;try{o=await g.ev(d);if(typeof o==='string'&&o.startsWith('data:image')){const f=decodeURIComponent(q.url.split('?')[1]||'/tmp/shot.jpg');fs.writeFileSync(f,Buffer.from(o.split(',')[1],'base64'));o=f;}o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,1200);}r.end(o+'\n['+((Date.now()-t)/1000).toFixed(1)+' s] '+L.splice(0).join('\n')+'\n');});}).listen(+port,'127.0.0.1');console.log('ready');})().catch(e=>{console.log('FAIL',e);process.exit(1);});
