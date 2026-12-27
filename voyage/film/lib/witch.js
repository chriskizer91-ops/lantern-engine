// Plays captured people inside the Aethermoor film page: folders of plain triangles (cast/<name>/meta.json static.bin path.txt 0000.bin …, 30 a second).
//   const w=await CAST.load('kore','file:///…/cast/kore_leap/')    w.group is a three.js group      w.path[i]=[x,y,z] where her middle was at step i
//   await w.ready(f); w.set(f)       f = step, fractions blend two steps
window.CAST={all:{},async load(name,dir,o={}){const T=THREE,get=(f,t)=>new Promise((ok,no)=>{const x=new XMLHttpRequest();x.open('GET',dir+f);x.responseType=t||'arraybuffer';x.onload=()=>ok(x.response);x.onerror=()=>no(new Error('cannot read '+dir+f));x.send()});
 const w={parts:[],cache:new Map(),dir},M=JSON.parse(await get('meta.json','text')),S=await get('static.bin'),pics={};
 const pic=async(id,srgb)=>{const k=id+srgb;if(pics[k])return pics[k];const im=new Image();im.src=dir+id+'.png';await im.decode();const t=new T.Texture(im);t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;t.needsUpdate=true;return pics[k]=t};
 const g=w.group=new T.Group();g.name='cast '+name;let o4=0,v=0;
 for(const m of M){let idx=null;if(m.i){idx=new Uint32Array(S,o4,m.i);o4+=m.i*4}const uv=new Float32Array(S,o4,m.v*2);o4+=m.v*8;let vc=null;if(m.vc){vc=new Float32Array(S,o4,m.v*3);o4+=m.v*12}
  const G=new T.BufferGeometry(),P=new T.BufferAttribute(new Float32Array(m.v*3),3),N=new T.BufferAttribute(new Float32Array(m.v*3),3);P.usage=N.usage=T.DynamicDrawUsage;G.setAttribute('position',P);G.setAttribute('normal',N);G.setAttribute('uv',new T.BufferAttribute(uv,2));if(vc)G.setAttribute('color',new T.BufferAttribute(vc,3));if(idx)G.setIndex(new T.BufferAttribute(idx,1));
  const q={color:new T.Color().fromArray(m.color),roughness:m.rough,metalness:m.metal,alphaTest:m.alphaTest,transparent:m.transparent,opacity:m.opacity,side:m.side,depthWrite:m.depthWrite,vertexColors:m.vc,emissive:new T.Color().fromArray(m.em||[0,0,0]),emissiveIntensity:(m.ei||0)*(o.glow??1)};
  for(const [k,id,s] of [['map',m.map,1],['alphaMap',m.alpha,0],['emissiveMap',m.emap,1],['normalMap',m.nrm,0]])if(id){let t=await pic(id,s);if(m.rep){t=t.clone();t.repeat.set(m.rep[0],m.rep[1]);t.wrapS=m.rep[2];t.wrapT=m.rep[4]??m.rep[2];t.flipY=m.rep[3];t.needsUpdate=true}q[k]=t}
  if(q.emissiveMap&&!q.emissive.getHex())delete q.emissiveMap;
  const mat=new T.MeshStandardMaterial(q);if(o.env)mat.envMap=o.env,mat.envMapIntensity=o.envI??.7;const e=new T.Mesh(G,mat);e.frustumCulled=false;e.castShadow=!m.transparent;e.receiveShadow=true;e.renderOrder=m.ro||0;e.name=name+' '+m.name;g.add(e);w.parts.push({P,N,a:v,n:m.v,e});v+=m.v}
 // the step files of kore_stand and kore_fall were saved in kore_step's order of parts, not in the order of their own meta.json (work/rail/cap.js, ORDER): put them right
 if(/kore_(stand|fall)\/$/.test(dir)){let a=0;for(const i of [0,3,2,1,5,4,...Array.from({length:35},(_,k)=>k+6),47,41,49,42,43,44,45,46,48,50]){w.parts[i].a=a;a+=w.parts[i].n}}
 // the capture folded everything farther than one metre below or behind her middle over to the other side (-1.02 became +.98): soles, boots and veil ends were pulled into two metre long splinters. Unfold them: [axis 0 1 2, her parts …]
 const [fa,...fold]=/kore_step\/$/.test(dir)?[1,7,8,13]:/kore_fall\/$/.test(dir)?[2,13]:/kore_glide\/$/.test(dir)?[2,7,8,13,43,44]:[0];
 w.n=v;w.path=(await get('path.txt','text')).trim().split('\n').map(l=>l.split(' ').map(Number));
 w.frame=async i=>{i=Math.max(0,Math.min(w.path.length-1,i));if(!w.cache.has(i)){const b=await get(String(i).padStart(4,'0')+'.bin'),P=new Int16Array(b,0,v*3);for(const j of fold)for(let k=w.parts[j].a,e=k+w.parts[j].n;k<e;k++)if(P[k*3+fa]>3277)P[k*3+fa]-=10922;w.cache.set(i,b);if(w.cache.size>9)w.cache.delete(w.cache.keys().next().value)}return w.cache.get(i)};
 w.ready=async f=>{f=Math.max(0,Math.min(w.path.length-1.001,f));const i=Math.floor(f);w.S=[];for(let j=-1;j<=3;j++)w.S.push([i+j,await w.frame(i+j)])};      // the steps round this moment, so that she keeps moving while the shutter is open
 w.set=f=>{f=Math.max(0,Math.min(w.path.length-1.001,f));const h=Math.max(0,Math.min(3,Math.floor(f)-w.S[0][0]));w.A=w.S[h];w.B=w.S[h+1];const k=Math.min(1,Math.max(0,f-w.A[0])),n=w.n,s=6/32767,L=w.path,la=L[Math.max(0,Math.min(w.A[0],L.length-1))],lb=L[Math.min(w.B[0],L.length-1)],pa=new Int16Array(w.A[1],0,n*3),pb=new Int16Array(w.B[1],0,n*3),na=new Int8Array(w.A[1],n*6),nb=new Int8Array(w.B[1],n*6),j=1-k;
  for(const p of w.parts){const X=p.P.array,Y=p.N.array;for(let i=0,a=p.a;i<p.n;i++,a++)for(let e=0;e<3;e++){X[i*3+e]=(pa[a*3+e]*s+la[e])*j+(pb[a*3+e]*s+lb[e])*k;Y[i*3+e]=na[a*4+e]*j+nb[a*4+e]*k}p.P.needsUpdate=p.N.needsUpdate=true}};
 // the middle of her body at step f, smoothed over a third of a second: good to aim a camera at
 w.middle=(f,r=9)=>{const q=[0,0,0];let W=0;for(let j=-r;j<=r;j++){const h=Math.max(0,Math.min(w.path.length-1.001,f+j)),i=Math.floor(h),k=h-i,a=w.path[i],b=w.path[i+1],g=Math.exp(-j*j/(r*r/2));W+=g;for(let e=0;e<3;e++)q[e]+=g*(a[e]+(b[e]-a[e])*k)}return q.map(v=>v/W)};
 return this.all[name]=w}};
// a list of keys [t, a, b, c …] followed smoothly: SMO(keys, t, softness in seconds)
window.KEY=(K,t)=>{let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],k=Math.max(0,Math.min(1,(t-a[0])/(b[0]-a[0])));return a.slice(1).map((v,j)=>v+(b[j+1]-v)*k)};
window.SMO=(K,t,w=.5)=>{const q=K[0].slice(1).map(()=>0);let W=0;for(let j=-8;j<=8;j++){const g=Math.exp(-j*j/18),v=KEY(K,t+j/8*w);W+=g;v.forEach((x,i)=>q[i]+=x*g)}return q.map(v=>v/W)};
window.EASE=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
