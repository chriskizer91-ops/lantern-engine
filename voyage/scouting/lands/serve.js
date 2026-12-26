// node serve.js PORT : POST /open {page,query,W,H,click} ; POST /js {js,out,q} runs js in the page then saves the canvas ; GET /quit
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');const fs=require('fs'),http=require('http');
const LIB=fs.readFileSync(__dirname+'/lib2.js','utf8');let b,p;
const INIT=`(()=>{const F=window.__film={manual:false,now:0,q:[]};const raf=window.requestAnimationFrame.bind(window),pn=performance.now.bind(performance);F.real=pn;
window.requestAnimationFrame=f=>{if(F.manual){F.q.push(f);return F.q.length}return raf(t=>{if(F.manual)F.q.push(f);else f(t)})};
performance.now=()=>F.manual?F.now:pn();
F.stop=()=>{F.now=pn();F.manual=true};F.tick=ms=>{F.now+=ms;const q=F.q;F.q=[];for(const f of q)f(F.now)};})()`;
const H={async open(a){if(b)await b.close();const t=Date.now();({b,p}=await open({W:a.W,H:a.H,init:INIT}));await p.goto('file://'+a.page+(a.query||''));
  if(a.click)await p.click(a.click);
  await p.waitForFunction('window.__ready===true||!!(window.__R&&__R().S.started)||!!(window.__G&&__G().S&&__G().S.started)',null,{timeout:400000,polling:300});
  await p.evaluate('__film.stop()');await new Promise(r=>setTimeout(r,300));await p.evaluate(LIB);
  return{load:(Date.now()-t)/1000,errs:p.errs.slice(0,5)}},
 async js(a){const t=Date.now();const r=await p.evaluate(a.js);if(a.out){const d=await p.evaluate(`(()=>{const L=window.L;if(L.kind==='G'){L.tick(1/60);L.tick(1/60)}else if(L.kind!=='M')L.tick(0.0001);const c=L.M().renderer.domElement;return c.toDataURL('${a.png?'image/png':'image/jpeg'}',${a.q||.95})})()`);fs.writeFileSync(a.out,Buffer.from(d.split(',')[1],'base64'))}return{r,ms:Date.now()-t,errs:p.errs.slice(-2)}},
 async list(a){const o={};for(const s of a.shots){try{const r=await H.js(s);o[s.out?s.out.split('/').pop():s.js.slice(0,30)]=r.r??null;if(r.errs.length)o.errs=r.errs}catch(e){o[s.out||'x']='ERR '+String(e).slice(0,300)}}return o},
 async size(a){await p.setViewportSize({width:a.W,height:a.H});await new Promise(r=>setTimeout(r,300));return 1},
 async quit(){if(b)await b.close();setTimeout(()=>process.exit(0),100);return'bye'}};
http.createServer((q,s)=>{let d='';q.on('data',c=>d+=c);q.on('end',async()=>{let r;try{r=await H[q.url.slice(1)](d?JSON.parse(d):{})}catch(e){r={ERR:String(e).slice(0,900)}}s.end(JSON.stringify(r)+'\n')})}).listen(+process.argv[2],'127.0.0.1',()=>console.log('up'));
