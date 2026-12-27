// on deck behind Noi in the bow: she follows the river down its valley, straight into the low sun
const {moods}=require('../lib/look.js');
module.exports={mood:{...moods.dusk,az:199,el:6,mood:{...moods.dusk.mood,sunC:[2.3,1.28,.58],shadeC:[.19,.255,.40],hazeWarm:[.98,.55,.26],midWarm:[.72,.42,.22],midCool:[.085,.13,.235],cloudWarm:[1.6,.86,.42],cloudCool:[.33,.28,.34],cloudShade:[.075,.085,.145],seaShade:[.30,.42,.56],seaSun:[1.08,.84,.60],calm:.6}},ship:true,near:.25,code:require('../lib/shipshade.js')({fill:.20})+require('../lib/treewhole.js'),page(X,{A}){
 const D=Math.PI/180,v=34,Y=s=>(-20+5*EASE(0,2.6,s))*D,p0=[13838,20640];
 const N=SHIPF.noi,up=N.update.bind(N);let T=0;N.update=()=>{};N.root.position.set(.28,.19,8.15);N.root.rotation.y=.16;
 // a turned-up coat collar: from behind his bare neck looked like a block
 {const V=THREE.Vector3,nk=N.root.getObjectByName('neck'),hd=N.root.getObjectByName('head');let coat=null;N.root.traverse(o=>{if(Array.isArray(o.material))coat=o.material[0]});up(3);T=3;N.root.updateMatrixWorld(true);
  const inv=N.root.matrixWorld.clone().invert(),a=new V().setFromMatrixPosition(nk.matrixWorld).applyMatrix4(inv),h=new V().setFromMatrixPosition(hd.matrixWorld).applyMatrix4(inv),H=h.y-a.y;
  const g=new THREE.LatheGeometry([[.168,-.25],[.160,-.20],[.150,-.13],[.128,-.05],[.114,.02],[.116,.07],[.124,.085],[.119,.09]].map(v=>new THREE.Vector2(...v)),36,.45,Math.PI*2-.9),m=new THREE.Mesh(g,coat);m.position.set(a.x,a.y,a.z);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;N.root.add(m);
  // the dark gap under the collar gets the coat's own cloth: the triangles there once more, a finger's width further out
  const P=[],NN=[],UV=[],cloth=[],p=new V(),count={};
  N.root.traverse(o=>{if(!o.isSkinnedMesh)return;const G=o.geometry,ix=G.index,n=ix?ix.count:G.attributes.position.count,W=[],M=inv.clone().multiply(o.matrixWorld),gr=G.groups.length?G.groups:[{start:0,count:n,materialIndex:0}],ms=[].concat(o.material);
   for(let i=0;i<G.attributes.position.count;i++){p.fromBufferAttribute(G.attributes.position,i);o.applyBoneTransform(i,p);W.push(p.clone().applyMatrix4(M).sub(a))}
   const near=q=>Math.abs(q.x)<.17&&q.y>-.36&&q.y<.03&&q.z<.03;
   for(const g of gr)for(let k=g.start;k<Math.min(n,g.start+g.count);k+=3){const t=[0,1,2].map(j=>ix?ix.getX(k+j):k+j);if(!t.every(i=>near(W[i])))continue;const mat=ms[g.materialIndex||0];count[mat.name||o.name]=(count[mat.name||o.name]||0)+1;
    if(mat===coat){for(const i of t)cloth.push([W[i],G.attributes.uv.getX(i),G.attributes.uv.getY(i)]);continue}
    const nn=new V().subVectors(W[t[1]],W[t[0]]).cross(new V().subVectors(W[t[2]],W[t[0]])).normalize();for(const i of t){P.push(W[i]);NN.push(nn)}}});
  const pos=[],uv=[],sum=new Map(),key=q=>q.toArray().map(x=>Math.round(x*2e3)).join();P.forEach((q,i)=>{const k=key(q);sum.set(k,(sum.get(k)||new V()).add(NN[i]))});
  for(const q of P){const o=sum.get(key(q)).clone().normalize(),r=q.clone().addScaledVector(o,.016);pos.push(r.x,r.y,r.z);let b=1e9,u=[.5,.5];for(const c of cloth){const d=c[0].distanceToSquared(q);if(d<b){b=d;u=[c[1],c[2]]}}uv.push(...u)}
  if(pos.length){const y=new THREE.BufferGeometry();y.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));y.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));y.computeVertexNormals();const q=new THREE.Mesh(y,coat);q.position.copy(a);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;N.root.add(q);N.root.updateMatrixWorld(true);(nk.parent||nk).attach(q)}
  N.root.updateMatrixWorld(true);nk.attach(m);console.log('collar',JSON.stringify(count),pos.length/9)}
 // a coil of rope round the foremast, over a burnt-looking smudge in its wood
 {const m=new THREE.MeshStandardMaterial({color:0x7a5a34,roughness:.92,metalness:0});for(let i=0;i<8;i++){const t=new THREE.Mesh(new THREE.TorusGeometry(.232+.006*Math.sin(i*2.4),.029,10,40),m);t.rotation.set(Math.PI/2+.035*Math.sin(i*1.7),.03*Math.cos(i*2.9),0);t.position.set(0,1.575+.052*i,6.94);t.castShadow=t.receiveShadow=true;t.frustumCulled=false;SHIPF.s.body.add(t)}
  const e=new THREE.CatmullRomCurve3([[-.20,1.60,6.80],[-.235,1.45,6.76],[-.225,1.22,6.77],[-.24,1.02,6.76],[-.30,.88,6.74]].map(v=>new THREE.Vector3(...v))),r=new THREE.Mesh(new THREE.TubeGeometry(e,24,.024,8),m);r.castShadow=r.receiveShadow=true;r.frustumCulled=false;SHIPF.s.body.add(r)}
 X.before=s=>{const w=3+s;up(w-T);T=w;FILM.wholeTrees()};   // the pines one by one instead of a net of dots
 X.seat=s=>{let x=p0[0],z=p0[1];const n=30;for(let i=0;i<n;i++){const y=Y((i+.5)*s/n);x+=Math.sin(y)*v*s/n;z+=Math.cos(y)*v*s/n}return {x,z,y:93-2.5*s+.35*Math.sin(s*1.9),yaw:Y(s),roll:.035-.075*EASE(.5,2.2,s),pitch:.012*Math.sin(s*1.9+.7),rudder:.1,wheel:s*.3,furnace:1.1}};
 const K=[[-.3,-1.72,2.75,4.25, .55,1.25,9,48],[0,-1.72,2.72,4.35, .55,1.25,9,48],[.8,-1.62,2.55,4.75, .5,1.3,9.2,47],[2.06,-1.45,2.3,5.35, .4,1.4,9.6,46],[2.8,-1.4,2.2,5.6, .4,1.45,9.8,46]];
 X.cam=s=>{const k=SMO(K,s,.5);return {...X.ship(s,k.slice(0,3),k.slice(3,6),k[6]),roll:-.6*X.seat(s).roll}}}};
