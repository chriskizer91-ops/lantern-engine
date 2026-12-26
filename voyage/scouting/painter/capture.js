// node capture.js FOLDER "name=spot|name=spot|name=x,z,h,pitch,yaw"  [json options for cap.go]
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');const fs=require('fs'),http=require('http');const S=__dirname;
const [,,base,list,opt]=process.argv;let out='';
const PORT=8200+Math.floor(Math.random()*500);const srv=http.createServer((q,r)=>{r.setHeader('Access-Control-Allow-Origin','*');r.setHeader('Access-Control-Allow-Private-Network','true');if(q.method==='OPTIONS'){r.end();return}const w=fs.createWriteStream(out+'/'+q.url.slice(1).replace(/[^\w.]/g,''));q.pipe(w);w.on('finish',()=>r.end('ok'))}).listen(PORT,'127.0.0.1');
(async()=>{const t0=Date.now(),T=()=>((Date.now()-t0)/1000).toFixed(1);
const init=fs.readFileSync(S+'/cap_page.js','utf8')+'\nwindow.AETHER_PARTS=[(T,A)=>{window.__T=T}];';
const {b,p}=await open({W:1920,H:816,init});p.on('console',m=>{if(m.type()==='warning'&&/GL/.test(m.text())&&(p.nw=(p.nw||0)+1)<20)console.log('WARN',m.text().slice(0,300))});try{
await p.goto('file:///home/user/Thariea-system-maps/playable/Aethermoor-Tidemark.html',{waitUntil:'commit'});
await p.waitForFunction('window.AETHER&&AETHER.ready&&AETHER.spots&&AETHER.spots.length',null,{timeout:280000});console.log('ready',T());
await p.evaluate(()=>{const A=AETHER;A.setQuality('high');window.__dr=A.draw;A.draw=()=>{};for(const e of document.body.children)if(e.tagName!=='CANVAS'&&e.tagName!=='SCRIPT')e.style.display='none'});
for(const it of list.split('|')){const [nm,where]=it.split('=');out=base+'/'+nm;fs.mkdirSync(out,{recursive:true});for(const f of fs.readdirSync(out))fs.unlinkSync(out+'/'+f);
await p.evaluate(w=>{const A=AETHER;A.control.paused=false;A.draw=()=>{};__cap.reset();const n=w.split(',').map(Number);if(n.length>4&&n.every(x=>x===x))A.view(...n);else{const s=A.spots.find(s=>s.name===w);if(!s)throw new Error('no spot '+w);s.go()}},where);
const st=await p.evaluate(async()=>{const A=AETHER,L=[];let n=0,t=Date.now(),f0=A.frameCount,q=1e9;for(;;){await new Promise(r=>setTimeout(r,200));if(A.frameCount>f0+4&&!A.pending){n++;if(q>1e8)q=A.time}else{n=0;q=1e9}if((n>4&&A.time>q+6)||Date.now()-t>80000)break;if(Date.now()-t>L.length*6000)L.push([Date.now()-t,A.frameCount,A.pending])}return {n,ms:Date.now()-t,frames:A.frameCount-f0,pending:A.pending,L,budget:A.budget}});console.log(nm,'settled',T(),JSON.stringify(st));
const url=await p.evaluate(()=>{AETHER.control.paused=true;const t=performance.now();__dr();window.__ms=performance.now()-t;return AETHER.renderer.domElement.toDataURL('image/png')});fs.writeFileSync(out+'/page.png',Buffer.from(url.split(',')[1],'base64'));
const info=await p.evaluate(o=>__cap.go(AETHER,__T,{...o,skip:o.skip?new RegExp(o.skip):null}),opt?JSON.parse(opt):{});console.log('taken',T());
fs.writeFileSync(out+'/scene.json',JSON.stringify(info));
await p.evaluate(u=>__cap.save(u),`http://127.0.0.1:${PORT}/`);console.log('saved',T(),'pages',info.pages);
let tot=0;for(const o of info.objs){tot+=o.n;console.log(o.id,o.n,'/',o.all,'x',o.inst,'|',o.name,'|',o.mat,'|',o.painted?'':'NOT PAINTED',(o.texels/1e6).toFixed(2)+'M',o.ms+'ms','side',o.side,o.transparent?'transparent':'','lin',o.lin,'|',o.vary.slice(0,150))}
console.log(nm,'triangles',tot,'eye',info.eye,'ground',info.ground,'fov',info.fov);for(const l of info.log)console.log('LOG',l.slice(0,400));console.log('light taken out of:',JSON.stringify(info.fixed))}
console.log(p.errs.slice(0,6));}finally{await b.close();srv.close()}process.exit(0)})().catch(e=>{console.log('ERR',e);process.exit(1)});
