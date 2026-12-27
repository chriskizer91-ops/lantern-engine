// The cacti, tufts and boulders of the canyon each come in four degrees of detail, and the page chooses anew for every picture: by size, and until a fixed number of triangles is used up. So a cactus
// close to the lens turns into another one from one picture to the next, and between two degrees it is a net of dots. Here each one gets its degree once, by how large it will ever be in this shot,
// and keeps it, whole (all the models are made before the first picture). Hardly any drawing time.
// In a shot file:   code:… + require('../lib/wholeplants.js')      and in page(), after X.cam:   FILM.plantEyes([0,.5,1,…].map(X.cam),{t:[size for degree 1, 2, 3]})      (size = radius in pixels, times 2.49)
module.exports=`
{const L=window.AETHER_PARTS=window.AETHER_PARTS||[];L.push=function(...a){for(let f of a){if(f.name==='outskirts'){let s=f.toString();const k='const slot=u.id*4,norm=u.px*C;',h='let left=q,n=0;';if(s.split(k).length!==2||s.split(h).length!==2)throw 'wholeplants: the page has changed';
  s=s.replace(k,()=>k+'if(FILM.plantLevel){let l=FILM.plantLevel(u);for(let j=0;j<=l;j++)if(!parts.has(slot+j))requests.add(slot+j);while(l>=0){const m=parts.get(slot+l);if(m&&m.n<m.capacity){emit(m,u,1);break}l--}continue}')
   .replace(h,()=>h+'if(FILM.plantLevel)for(const i of [0,4,5,6,7,8,11,15])for(let j=0;j<4;j++)if(!parts.has(4*i+j))requests.add(4*i+j);');f=(0,eval)('('+s+')')}
 Array.prototype.push.call(this,f)}return this.length};
F.plantEyes=(Q,o={})=>{const t=o.t||[7.6,21,71],E=Q.map(q=>{const c=Math.cos(q.pitch||0),k=.5*F.H/Math.tan(q.fov*Math.PI/360);return {q,k,f:[-Math.sin(q.yaw)*c,Math.sin(q.pitch||0),-Math.cos(q.yaw)*c],w:Math.cos(Math.atan(Math.tan(q.fov*Math.PI/360)*Math.hypot(1,F.W/F.H)))}});
 F.plantLevel=u=>{if(u.holdLevel==null){let a=0,b=0;for(const {q,k,f,w} of E){const x=u.x-q.x,y=u.y+u.r*.34-q.y,z=u.z-q.z,d=Math.max(.01,Math.hypot(x,y,z)),p=k*u.r/d;b=Math.max(b,p);if((x*f[0]+y*f[1]+z*f[2])/d>w-1.5*u.r/d-.03)a=Math.max(a,p)}
  u.most=2.49*(a||b);u.holdLevel=u.most>t[2]?3:u.most>t[1]?2:u.most>t[0]?1:0}return u.holdLevel}};
}`;
