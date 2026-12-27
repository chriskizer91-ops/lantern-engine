// Kore's leap, every film frame saved as plain triangles.  node cap.js kore 135
const fs=require('fs'),K=process.argv[2]||'kore',N=+process.argv[3]||135,W='/tmp/claude-0/s/342291951561/scratchpad/witches/',O='/tmp/claude-0/s/342291951561/scratchpad/film/cast/'+(process.argv[4]||K)+'/';fs.mkdirSync(O,{recursive:true});
const {open}=require('/tmp/claude-0/s/342291951561/scratchpad/bin/open.js');const AF=Object.getPrototypeOf(async()=>{}).constructor;
(async()=>{const T0=Date.now(),T=()=>((Date.now()-T0)/1000).toFixed(1);const {b,p}=await open({W:480,H:272});try{
 await p.goto('file:///tmp/claude-0/s/342291951561/scratchpad/check/stage.html');await p.waitForFunction(()=>window.__ready);
 for(const f of['lib.js','poses.js','poses2.js'])await new AF('p','b','fs','shot',fs.readFileSync(W+f,'utf8'))(p,b,fs,null);
 console.log('stage',T(),p.errs.slice(0,3));
 const src=fs.readFileSync(__dirname+'/'+(process.argv[5]||'move_glide.js'),'utf8');
 await new AF('p','b','fs','shot',src)(p,b,fs,null);
 await p.evaluate(()=>{const S=STAGE;S.ship.visible=false;S.sky.visible=false;S.key.castShadow=false;S.scene.environment&&0;});
 let ms=0,sz=0;
 for(let i=0;i<N;i++){const r=await p.evaluate(async([i,K])=>{const S=STAGE,M=S.mv,w=S.T[K];const t0=performance.now();S.mvStep(1/30);const t1=performance.now();const a=M.last;S.look(a.x-4,a.y,a.z,a.x,a.y,a.z,40);
   const c=S.captureWitch(w);const t2=performance.now();const b64=(a)=>new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result.slice(f.result.indexOf(',')+1));f.readAsDataURL(new Blob([a]));});
   const o={};if(!i){const meta=[],stat=[],pics={};const pic=(t)=>{if(!t||!t.image)return null;const id='t'+t.id;if(!pics[id]){const im=t.image,c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);pics[id]=c.toDataURL('image/png');}return id;};
     for(const q of c.parts){const m=[].concat(q.mesh.material)[0],idx=q.index?new Uint32Array(q.index):null;meta.push({name:q.name||q.mesh.parent.name,v:q.data.length/6,i:idx?idx.length:0,map:pic(m.map),alpha:pic(m.alphaMap),emap:pic(m.emissiveMap),em:m.emissive?m.emissive.toArray():[0,0,0],ei:m.emissiveIntensity,nrm:pic(m.normalMap),color:m.color.toArray(),rough:m.roughness,metal:m.metalness,alphaTest:m.alphaTest,transparent:m.transparent,opacity:m.opacity,depthWrite:m.depthWrite,ro:q.mesh.renderOrder,vc:!!q.mesh.geometry.attributes.color&&m.vertexColors,rep:m.map?[m.map.repeat.x,m.map.repeat.y,m.map.wrapS,m.map.flipY,m.map.wrapT]:null,side:m.side,hidden:!q.mesh.visible});if(idx)stat.push(idx);stat.push(q.uv?new Float32Array(q.uv):new Float32Array(q.data.length/3));if(meta[meta.length-1].vc){const ca=q.mesh.geometry.attributes.color;const f=new Float32Array(ca.count*3);for(let k=0;k<ca.count;k++){f[k*3]=ca.getX(k);f[k*3+1]=ca.getY(k);f[k*3+2]=ca.getZ(k)}stat.push(f);}}
     let n=0;for(const x of stat)n+=x.byteLength;const u=new Uint8Array(n);let j=0;for(const x of stat){u.set(new Uint8Array(x.buffer,x.byteOffset,x.byteLength),j);j+=x.byteLength}
     o.meta=meta;o.pics=pics;o.stat=await b64(u);o.names=c.parts.map(q=>q.name);window.ORDER=c.parts.map(q=>q.mesh.uuid);}
   const by={};for(const q of c.parts)by[q.mesh.uuid]=q;const L=ORDER.map(u=>by[u]);if(L.some(x=>!x))return {err:'parts changed',n:c.parts.length};
   let n=0;for(const q of L)n+=q.data.length/6;const P=new Int16Array(n*3),Q=new Int8Array(n*4);let k=0,bad=0,mx=0;const s=32767/6;for(const q of L){const d=q.data;for(let j=0;j<d.length;j+=6,k++){for(let e=0;e<3;e++){const v=d[j+e]-[a.x,a.y,a.z][e];if(!(Math.abs(v)<6))bad++;mx=Math.max(mx,Math.abs(v));P[k*3+e]=v*s;Q[k*4+e]=d[j+3+e]*127}}}
   const u=new Uint8Array(P.byteLength+Q.byteLength);u.set(new Uint8Array(P.buffer));u.set(new Uint8Array(Q.buffer),P.byteLength);o.at=[a.x,a.y,a.z];o.n=n;o.bad=bad;o.mx=mx;o.f=await b64(u);o.ms=[t1-t0|0,t2-t1|0];return o;},[i,K]);
  if(r.err){console.log(i,r);break}
  if(r.meta){fs.writeFileSync(O+'meta.json',JSON.stringify(r.meta));fs.writeFileSync(O+'static.bin',Buffer.from(r.stat,'base64'));for(const k in r.pics)fs.writeFileSync(O+k+'.png',Buffer.from(r.pics[k].split(',')[1],'base64'));console.log('parts',r.meta.length,'verts',r.n)}
  fs.writeFileSync(O+String(i).padStart(4,'0')+'.bin',Buffer.from(r.f,'base64'));fs.appendFileSync(O+'path.txt',(i?'':'')+r.at.join(' ')+'\n');if(i%15==0||r.bad)console.log(i,T(),r.ms,'at',r.at.map(x=>+x.toFixed(2)),'far',r.mx.toFixed(2),'bad',r.bad)}
 console.log('done',T(),p.errs.slice(0,3));}finally{await b.close()}})().catch(e=>{console.log('FAIL',String(e.stack||e).slice(0,900));process.exit(1)});
