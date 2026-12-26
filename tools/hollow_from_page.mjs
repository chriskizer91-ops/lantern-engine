import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';
const src=process.argv[2],out=(process.argv[3]||'hollow')+'/';fs.mkdirSync(out,{recursive:true});
let s=fs.readFileSync(src,'utf8');
s=s.replace("let views=[[V(","window.__X={T,scene,cam,renderer,tex,groundLife,h,river,width,vineGroup,vine,fp,gemSpot,webCenter,V,clock,mats:Object.fromEntries('wood rock soil leaf canopy lowleaf leafy lowM flowerM sepalM waterM gemM veinM silkMat matGarden minnowMat air leafFilm'.split(' ').map(n=>[n,(()=>{try{return eval(n)}catch(e){}})()]).filter(v=>v[1]).concat([['gillM',glowGills.material],['spotM',glowSpots.material]]))};let views=[[V(");
fs.writeFileSync('page.html',s);
import http from 'http';
http.createServer((q,r)=>{r.setHeader('Access-Control-Allow-Origin','*');const n=decodeURIComponent(q.url.slice(1));const c=[];q.on('data',d=>c.push(d));q.on('end',()=>{fs.writeFileSync(out+n,Buffer.concat(c));r.end('ok')})}).listen(8123,'127.0.0.1');
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-web-security','--js-flags=--max-old-space-size=5000']});
const p=await b.newPage({viewport:{width:640,height:360}});p.on('console',m=>console.log('>',m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',String(e).slice(0,300)));
await p.exposeFunction('save',(n,d,append)=>{(append?fs.appendFileSync:fs.writeFileSync)(out+n,Buffer.from(d,'base64'))});
await p.goto('file://'+process.cwd()+'/page.html');await p.waitForFunction(()=>window.__X,null,{timeout:60000});await p.waitForTimeout(12000);
const info=await p.evaluate(async(spots)=>{
 const X=window.__X,T=X.T,V=X.V;
 X.renderer.render=()=>{};
 const put=(n,a)=>fetch('http://127.0.0.1:8123/'+n,{method:'POST',body:new Blob([new Uint8Array(a.buffer,a.byteOffset,a.byteLength)])});
 const save=async(n,d)=>put(n,Uint8Array.from(atob(d),c=>c.charCodeAt(0)));
 // small life on the ground near where the camera will be
 for(const q of spots){for(let k=0;k<14;k++)X.groundLife(V(...q[0]),V(...q[1]),q[2],true);}
 X.scene.updateMatrixWorld(true);
 const mats=new Map(),texs=new Map(),geo=new Map(),O=[];const names=new Map(Object.entries(X.mats).map(([k,v])=>[v,k]));
 const tx=async t=>{if(!t)return null;if(texs.has(t))return texs.get(t);const id='t'+texs.size;texs.set(t,id);const im=t.image,c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);const d=c.toDataURL('image/png').split(',')[1];await save(id+'.png',d,false);return id};
 const list=[];X.scene.traverse(o=>{if(o.isMesh||o.isPoints)list.push(o)});
 let n=0;
 for(const o of list){
  if(!o.isMesh)continue;const g=o.geometry,pa=g.attributes.position;if(!pa)continue;const m=Array.isArray(o.material)?o.material[0]:o.material;
  if(!mats.has(m)){mats.set(m,mats.size);O.mats=O.mats||[];O.mats.push({id:mats.get(m),name:names.get(m)||m.name||'',type:m.type,color:m.color?.toArray(),emissive:m.emissive?.toArray(),ei:m.emissiveIntensity,rough:m.roughness,metal:m.metalness,map:await tx(m.map),normal:await tx(m.normalMap),bump:await tx(m.bumpMap),alphaMap:await tx(m.alphaMap),alphaTest:m.alphaTest,transparent:m.transparent,opacity:m.opacity,flat:m.flatShading,rep:m.map?.repeat.toArray(),flipY:m.map?.flipY,vc:m.vertexColors,key:m.customProgramCacheKey?.toString().slice(0,60)})}
  let e=geo.get(pa);
  const whole=g.drawRange.start===0&&(g.drawRange.count===Infinity||!g.index||g.drawRange.count>=g.index.count);
  if(e&&!whole)continue; if(e&&e.whole&&!o.isInstancedMesh)continue;
  const id=n++;geo.set(pa,{whole:true});
  const N=pa.count,buf=async(a,k)=>{if(!a)return false;const f=new Float32Array(N*k);for(let i=0;i<N;i++)for(let j=0;j<k;j++)f[i*k+j]=a.getComponent(i,j);await put('m'+id+'.'+k+(a===g.attributes.normal?'n':a===g.attributes.color?'c':a===g.attributes.uv?'u':'p'),f);return true};
  const has={p:await buf(pa,3),n:await buf(g.attributes.normal,3),c:g.attributes.color?await buf(g.attributes.color,3):false,u:await buf(g.attributes.uv,2)};
  const ix=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:N},(_,i)=>i);await put('m'+id+'.i',ix);
  if(o.isInstancedMesh){await put('m'+id+'.im',Float32Array.from(o.instanceMatrix.array.slice(0,o.count*16)));if(o.instanceColor)await put('m'+id+'.ic',Float32Array.from(o.instanceColor.array.slice(0,o.count*3)))}
  O.push({id,name:o.name,mat:mats.get(m),matname:names.get(m)||'',n:N,tris:ix.length/3,has,inst:o.isInstancedMesh?o.count:0,ic:!!o.instanceColor,mw:o.matrixWorld.toArray(),visible:o.visible,extra:Object.keys(g.attributes).filter(k=>!['position','normal','color','uv'].includes(k))})
 }
 return {objs:O,mats:O.mats,fp:X.fp.toArray(),gem:X.gemSpot.toArray(),web:X.webCenter.toArray(),vinePos:X.vineGroup.position.toArray(),vineFocus:X.vine.focus.toArray(),vineEye:X.vine.eye.toArray(),sun:[3.45,6.1,-5.65]}
},[[[.13,.7,3.2],[-.3,.1,1.6],1.6],[[-.3,.6,2.6],[-.8,.2,1.7],.8],[[-.2,.6,1.8],[-.9,.2,1.2],.8]]);
fs.writeFileSync(out+'scene.json',JSON.stringify(info));
await b.close();
for(const m of info.mats)console.log(JSON.stringify(m));
const by={};for(const o of info.objs){const k=o.mat+' '+o.matname;by[k]=by[k]||[0,0,0];by[k][0]++;by[k][1]+=o.tris*(o.inst||1);by[k][2]+=o.inst}
console.log(by,info.objs.length);console.log(info.fp,info.gem,info.web,info.vinePos,info.vineFocus);
for(const o of info.objs)if(o.inst||o.extra.length)console.log(o.id,o.name,o.mat,o.matname,o.tris,o.inst,o.extra.join())

process.exit(0)
