// takes one of the three pine woods (10 x 10 m) out of its page and writes plain numbers the painter's loader (engine/pine.py) understands.
//   node tools/pinewood.mjs keep FOLDER_WITH_THE_PAGES     once: keeps the three wood scripts, three.js and the painted pictures (needle bed, sprig, grain) in places/pine
//   node tools/pinewood.mjs A|B|C                          builds the wood into places/ready/pine_a ...
import fs from 'fs';import path from 'path';import {createRequire} from 'module';import {fileURLToPath,pathToFileURL} from 'url';
const HERE=path.dirname(fileURLToPath(import.meta.url))+'/..',KEEP=HERE+'/places/pine/',FILES={A:'Thariea-The-Fallen-Giant.html',B:'Thariea-The-Spring-Among-the-Boulders.html',C:'Thariea-The-Sunlit-Gap.html'};
if(process.argv[2]==='keep'){
 fs.mkdirSync(KEEP,{recursive:true});let page='';
 for(const [L,f] of Object.entries(FILES)){const s=fs.readFileSync(process.argv[3]+'/'+f,'utf8'),st=s.indexOf('>',s.search(/<script[^>]*id="PIECES"/))+1;fs.writeFileSync(KEEP+L+'.js',s.slice(st,s.indexOf('</script>',st)));fs.writeFileSync(KEEP+'three.mjs',Buffer.from(s.match(/import \* as THREE from "data:text\/javascript;base64,([^"]+)"/)[1],'base64'));page=s}
 // the pictures are drawn on a canvas by the page itself: ask a browser to draw them once
 const mod=page.slice(page.lastIndexOf('<script type="module"')),art=mod.slice(mod.indexOf('function random(seed)'),mod.indexOf('// A periodic field of pores'));
 const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright');const b=await chromium.launch(),p=await b.newPage();await p.setContent('<body></body>');
 const three='data:text/javascript;base64,'+fs.readFileSync(KEEP+'three.mjs').toString('base64');
 const out=await p.evaluate(async([three,art,pieces])=>{const T=await import(three),renderer={capabilities:{getMaxAnisotropy:()=>1}};const kit=new Function('THREE',pieces+';return makePineKit(THREE)')(T);const r=new Function('T','renderer',art+';return {grain,duff}')(T,renderer);const u=(t,q)=>{const c=t.image;return c.toDataURL('image/webp',q)};return {grain:u(r.grain,1),duff:u(r.duff,.92),sprig:u(kit.sprig(),1)}},[three,art,fs.readFileSync(KEEP+'B.js','utf8')]);
 for(const [k,v] of Object.entries(out))fs.writeFileSync(KEEP+k+'.webp',Buffer.from(v.split(',')[1],'base64'));await b.close();console.log(fs.readdirSync(KEEP).map(f=>f+' '+(fs.statSync(KEEP+f).size>>10)+' KB').join('\n'));process.exit()}
const L=(process.argv[2]||'B').toUpperCase(),out=process.argv[3]||HERE+'/places/ready/pine_'+L.toLowerCase()+'/';fs.mkdirSync(out,{recursive:true});
const T=await import(pathToFileURL(path.resolve(KEEP+'three.mjs')));const kit=new Function('THREE',fs.readFileSync(KEEP+L+'.js','utf8')+';return makePineKit(THREE)')(T),{pieces,ground}=kit;
const P=[],N=[],C=[],U=[],K=[],I=[],pieceOf=[];let base=0;const list=[];
const mat=new T.Matrix4(),eul=new T.Euler(),v=new T.Vector3(),up=new T.Vector3(0,1,0),quat=new T.Quaternion(),turn=new T.Quaternion();
for(const [far,qs] of [[0,kit.placements],[1,kit.surround]])for(const q of qs){
 const g=pieces[q.piece].build(q.seed,q.detail??3),a=g.attributes,n=a.position.count,h=q.y??ground(q.x,q.z),layer=pieces[q.piece].layer,drape=!q.host&&['needles','twig','barkflake','pebbles','feather'].includes(q.piece);
 mat.makeRotationFromEuler(eul.set(q.rx||0,q.turn,0,'XYZ'));
 if(q.normal){v.fromArray(q.normal).normalize();mat.makeRotationFromQuaternion(quat.setFromUnitVectors(up,v).multiply(turn.setFromAxisAngle(up,q.turn)))}
 else if(!q.host&&layer==='tiny'&&!drape){v.set(ground(q.x-.01,q.z)-ground(q.x+.01,q.z),.02,ground(q.x,q.z-.01)-ground(q.x,q.z+.01)).normalize();mat.makeRotationFromQuaternion(quat.setFromUnitVectors(up,v).multiply(turn.setFromAxisAngle(up,q.turn)))}
 const p=new Float32Array(n*3),m=new Float32Array(n*3);
 for(let t=0;t<n;t++){v.fromBufferAttribute(a.position,t).applyMatrix4(mat).multiplyScalar(q.scale);v.x+=q.x;v.z+=q.z;v.y+=drape?ground(v.x,v.z):h;v.toArray(p,t*3);v.fromBufferAttribute(a.normal,t).applyMatrix4(mat);v.toArray(m,t*3)}
 P.push(p);N.push(m);C.push(Float32Array.from(a.color.array));U.push(Float32Array.from(a.uv.array));K.push(Uint8Array.from(a.role.array));I.push(Uint32Array.from(g.index.array,b=>b+base));pieceOf.push(new Uint16Array(g.index.count/3).fill(list.length));list.push({piece:q.piece,far,layer,x:q.x,y:h,z:q.z,turn:q.turn,scale:q.scale,seed:q.seed,first:base,count:n});base+=n;g.dispose()}
// the ground: a net of 8 cm near by, wide far out
{const axis=[];for(let i=-123;i<=123;i++)axis.push(Math.sign(i)*(Math.min(64,Math.abs(i))/12.8+Math.max(0,Math.abs(i)-64)*.58));const n=axis.length,p=[],u=[],ix=[];let k=0;
 for(const z of axis)for(const x of axis){const y=ground(x,z);p.push(x,y,z);if(kit.section){const f=kit.section(247,z);u.push(f.y-y,Math.max(Math.abs(x-f.c)-f.w,-1.945-z))}else u.push(-9,9);if(k>=n&&k%n)ix.push(k-n-1,k-1,k-n,k-n,k-1,k);k++}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(p),3));g.setIndex(ix);g.computeVertexNormals();P.push(new Float32Array(p));N.push(g.attributes.normal.array);C.push(new Float32Array(p.length).fill(1));U.push(new Float32Array(u));K.push(new Uint8Array(k).fill(8));I.push(Uint32Array.from(ix,b=>b+base));pieceOf.push(new Uint16Array(ix.length/3).fill(list.length));list.push({piece:'ground',far:0,layer:'ground',first:base,count:k})}
const join=(f,A)=>{const h=fs.openSync(out+f,'w');for(const a of A)fs.writeSync(h,Buffer.from(a.buffer,a.byteOffset,a.byteLength));fs.closeSync(h)};
join('p.f32',P);join('n.f32',N);join('c.f32',C);join('u.f32',U);join('role.u8',K);join('i.u32',I);join('piece.u16',pieceOf);
const extra={};if(kit.moundPath){extra.mound=[];try{for(let k=0;k<=40;k++){const q=kit.moundPath(k/40);extra.mound.push(q.toArray?q.toArray():q)}}catch(e){extra.moundError=String(e)}}
if(kit.section){extra.stream=[];for(let z=-2;z<=5;z+=.1){const f=kit.section(247,z);extra.stream.push([f.c,f.y,z,f.w])}}
fs.writeFileSync(out+'wood.json',JSON.stringify({roles:kit.roles,anchors:kit.anchors||{},list,...extra}));console.log(L,'vertices',P.reduce((a,b)=>a+b.length/3,0),'triangles',I.reduce((a,b)=>a+b.length/3,0));
