// run in the Aethermoor page: stands the Honeysuckle Tower (geometry already taken out by lantern-engine/terror) on the map
window.placeTower=async function(X,Z,{dir='file:///tmp/claude-0/s/342291951561/scratchpad/places/towerpack/',clear=95,groups=/Eight ancestral|four horns|belfries|Giant honeysuckle|crystals/,near=120}={}){
 const A=AETHER,T=window.THREE3;
 const get=(f,t='arraybuffer')=>new Promise((ok,no)=>{const x=new XMLHttpRequest();x.open('GET',dir+f);x.responseType=t;x.onload=()=>ok(x.response);x.onerror=()=>no(Error(f));x.send()});
 const J=JSON.parse(await get('scene.json','text'));
 A.use('settlements').reserve(X,Z,clear);
 let y=1e9;for(let a=0;a<6.28;a+=.3)for(const r of [0,20,40])y=Math.min(y,A.groundY(X+r*Math.cos(a),Z+r*Math.sin(a)));
 const root=new T.Group();root.name='Honeysuckle Tower';root.position.set(X,y+.4,Z);
 const tx=new Map(),load=(n,srgb)=>{if(!n)return null;const k=n+srgb;if(!tx.has(k)){const t=new T.TextureLoader().load(dir+n+'.png');t.wrapS=t.wrapT=T.RepeatWrapping;if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;tx.set(k,t)}return tx.get(k)};
 const mats=J.mats.map(m=>{if(m.type==='ShaderMaterial')return null;const q={vertexColors:!!m.vc,side:T.DoubleSide,map:load(m.map,true),alphaTest:m.alphaTest||0,name:m.name};
  if(m.type==='MeshLambertMaterial'){const l=new T.MeshLambertMaterial(q);l.color.fromArray(m.color);l.emissive.fromArray(m.emissive);l.emissiveIntensity=m.ei;return l}
  const s=new T.MeshStandardMaterial({...q,normalMap:load(m.normal,false),roughness:m.rough,metalness:Math.min(.35,m.metal||0)});s.color.fromArray(m.color);s.emissive.fromArray(m.emissive);s.emissiveIntensity=m.ei;return s});
 let tris=0,n=0;const M=new T.Matrix4(),W=new T.Matrix4();
 for(const o of J.objs){if(!groups.test(o.path)||!mats[o.mat])continue;
  const f=async(e,k)=>new T.BufferAttribute(new Float32Array(await get(`m${o.id}.${e}`)),k),g=new T.BufferGeometry();
  g.setAttribute('position',await f('3p',3));if(o.has.n)g.setAttribute('normal',await f('3n',3));if(o.has.c)g.setAttribute('color',await f('3c',3));if(o.has.u)g.setAttribute('uv',await f('2u',2));
  g.setIndex(new T.BufferAttribute(new Uint32Array(await get(`m${o.id}.i`)),1));if(!o.has.n)g.computeVertexNormals();
  let m;
  if(o.inst){const im=new Float32Array(await get(`m${o.id}.im`)),wood=/crystals/.test(o.path);let ic=null;if(o.ic)ic=new Float32Array(await get(`m${o.id}.ic`));
   const keep=[];W.fromArray(o.mw);for(let i=0;i<o.inst;i++){M.fromArray(im,i*16).premultiply(W);const e=M.elements;if(!wood||Math.hypot(e[12],e[14])<near&&!/bark|cambium|Springwood|oak sprays|Fir|blossom|bole/i.test(J.mats[o.mat].name))keep.push(i)}
   if(!keep.length)continue;m=new T.InstancedMesh(g,mats[o.mat],keep.length);keep.forEach((i,k)=>{M.fromArray(im,i*16);m.setMatrixAt(k,M);if(ic)m.setColorAt(k,new T.Color(ic[i*3],ic[i*3+1],ic[i*3+2]))})}
  else{if(/crystals/.test(o.path))continue;m=new T.Mesh(g,mats[o.mat])}
  m.matrixAutoUpdate=false;m.matrix.fromArray(o.mw);m.frustumCulled=false;root.add(m);tris+=o.tris*(m.count||1);n++}
 A.scene.add(root);window.TOWER=root;return {meshes:n,tris,base:root.position.toArray()}
};
