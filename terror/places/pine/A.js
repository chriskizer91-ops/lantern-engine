// THE FALLEN GIANT   •   Thariea / Dark forest / A
// Standalone kit. Call makePineKit(THREE), then pieces[id].build(seed,detail).
// Lengths are metres. Geometry stores linear color and an integer-valued role
// per vertex. The placement table uses radians from +Z around the Y axis.
// Integration notes
// const kit = makePineKit(THREE)  // r160, no scene or renderer required
// const g = kit.pieces.bracket.build(247, 3)
// kit.roles[g.attributes.role.getX(i)] is the material role at vertex i.
// Build double sided. The sprig cutout for standing pines is described below.
// kit.placements holds the square only. kit.surround is optional scenery.
// Height is row.y ?? kit.ground(row.x, row.z). For host === 'giant', row.y
// is the height on this individual. To replant on a log with a new seed,
// shift a hosted row by the difference between logPoint(newSeed,x,angle)
// and logPoint(247,x,angle). Transform the host and its riders together.
// The full planting was counted seed by seed. counts[] uses the shared
// reference seed 247 for comparing one individual across all four levels.
// per100 counts individual placements, including the residents on the log.
// slope is in degrees. beside lists other keys in kit.pieces.
function makePineKit(THREE){
'use strict';
const roles=['leaf','needle','bark','wood','stone','moss','fungus','flower','soil','water','creature'];
const pieces=Object.create(null),kit={roles,pieces};
function define(id,name,layer,moisture,light,slope,beside,build){
 if(pieces[id])throw Error('Duplicate piece '+id);
 pieces[id]={id,name,layer,moisture,light,slope,beside,build}
}
const TAU=Math.PI*2,V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
function rng(seed){let x=seed|0;return ()=>{let t=x=(x+0x6D2B79F5)|0;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}}
const colors=new Map();
function rgb(c){if(c?.isColor)return c;if(!colors.has(c))colors.set(c,new THREE.Color(c));return colors.get(c)}
function tint(c,m=1){return rgb(c).clone().multiplyScalar(m)}
function xyz(p){return p.isVector3?p.clone():V(...p)}
class Geo{
 constructor(){this.pos=[];this.col=[];this.uv=[];this.roles=[];this.idx=[]}
 v(p,c,role,u=0,v=0){
  let i=this.roles.length,q=rgb(c),j=typeof role==='number'?role:roles.indexOf(role);
  if(j<0)throw Error('Unknown role '+role);
  if(p.isVector3)this.pos.push(p.x,p.y,p.z);else this.pos.push(p[0],p[1],p[2]);
  this.col.push(q.r,q.g,q.b); this.uv.push(u,v);this.roles.push(j);return i
 }
 tri(a,b,c){this.idx.push(a,b,c)}
 quad(a,b,c,d){this.idx.push(a,b,d,b,c,d)}
 ball(center,radii,color,role,n=8,m=5,rot=null,rough=0){
  const o=xyz(center),[x,y,z]=radii,q=rot&&(rot.isQuaternion?rot:new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)));
  n=Math.max(3,Math.round(n));m=Math.max(2,Math.round(m));
  let prev,top=this.v([o.x,o.y,o.z],color,role,.5,1);
  const pole=V(0,y,0);if(q)pole.applyQuaternion(q);
  this.pos.splice(this.pos.length-3,3,o.x+pole.x,o.y+pole.y,o.z+pole.z);
  for(let j=1;j<m;j++){
   const ring=[],b=j/m*Math.PI,s=Math.sin(b),cy=Math.cos(b);
   for(let i=0;i<n;i++){
    const a=i/n*TAU,k=1+rough*s*(.47*Math.sin(3*a+4*b+o.x*22)+.31*Math.cos(5*a-2*b+o.z*12)+.22*Math.sin(8*a+b));
    let p=V(x*Math.cos(a)*s*k,y*cy*k,z*Math.sin(a)*s*k);
    if(q)p.applyQuaternion(q);
    ring.push(this.v(p.add(o),tint(color,.84+.19*cy+.07*k),role,i/n,1-j/m))
   }
   for(let i=0;i<n;i++){let k=(i+1)%n;if(!prev)this.tri(top,ring[k],ring[i]);else this.quad(prev[i],prev[k],ring[k],ring[i])}prev=ring;
  }
  const bot=this.v(o.sub(pole),tint(color,.64),role,.5,0);
  for(let i=0;i<n;i++)this.tri(bot,prev[i],prev[(i+1)%n])
 }
 tube(points,radii,color,role,n=6,cap=false){
   const ps=points.map(xyz);let u,prev;
   const colorAt=(t,a)=>typeof color==='function'?color(t,a):color;
   n=Math.max(3,Math.round(n));
   for(let j=0;j<ps.length;j++){
    const p=ps[j],d=ps[Math.min(ps.length-1,j+1)].clone().sub(ps[Math.max(j-1,0)]).normalize();
    if(!u||Math.abs(u.dot(d))>.997)u=Math.abs(d.x)<.85?V(1,0,0):V(0,0,1);
    u.addScaledVector(d,-u.dot(d)).normalize();
    const v=d.clone().cross(u),ring=[],r=typeof radii==='number'?radii:radii[j],t=j/(ps.length-1);
    for(let i=0;i<n;i++){let a=i/n*TAU;ring.push(this.v(p.clone().addScaledVector(u,r*Math.cos(a)).addScaledVector(v,r*Math.sin(a)),colorAt(t,i/n),role,i/n,t))}
    if(prev)for(let i=0;i<n;i++){let k=(i+1)%n;this.quad(prev[i],prev[k],ring[k],ring[i])}
    if(cap&&(!j||j===ps.length-1)){let c=this.v(p,colorAt(t,0),role,.5,t);for(let i=0;i<n;i++)if(j)this.tri(c,ring[i],ring[(i+1)%n]);else this.tri(c,ring[(i+1)%n],ring[i])}
    prev=ring
   }
 }
 done(){let g=new THREE.BufferGeometry();for(let [name,v,n] of [['position',this.pos,3],['color',this.col,3],['uv',this.uv,2],['role',this.roles,1]])g.setAttribute(name,new THREE.Float32BufferAttribute(v,n));g.setIndex(this.idx);g.computeVertexNormals();return g}
}

{
// A tree's polar coordinates survive every simplification. The cambium,
// bark tiles, galleries, broken branch sockets and passengers sample them.
const {abs,min,max,sqrt,sin,cos,exp,pow,PI,hypot,floor}=Math;
const sat=t=>max(0,min(1,t)), hermite=t=>sat(t)**2*(3-2*sat(t));
const angle=a=>a-TAU*floor((a+PI)/TAU);
const hues=[0x694639,0x654938,0x76553f,0x805536,0x845637,0x604237,0x694733,0x835841,0x514336,0x82634f,0x85614c,0x745444];
function cambium(seed){
 const r=rng(seed^218089),h=r()*TAU,k=r()*TAU,m=r()*TAU;
 const t0=.955+.08*r(),camber=.018*r(),phase=r();
 const patches=[
   [-1.13,1.20,.968+phase*.004+r()*.13,.665+r()*.07],
   [2.61,.82,.63+r()*.18,.59+r()*.12],
   [-2.52,-1.72,.47+r()*.12,.41],
   [.84,-1.74,.75+r()*.23,.6],
   [3.8,1.45,.35+r()*.23,.53],
   [.13,2.14,.39+r()*.15,.29]
 ];
 function exposed(x,a){
   let D=10;
   for(const pc of patches){
     let u=(x-pc[0])/pc[2],v=angle(a-pc[1])/pc[3]+.11*u;
     D=min(D,u*u+v*v)
   }
   return D + .13*sin(6*x+8*a+m)+.076*sin(14*x-12*a+h)+.065*sin(23*x+7*a+k)
 }
 function trunk(x){
   const t=sat((x+3.35)/7.53),bulge=exp(-(((x-.58)/2.48)**2));
   return [.485-.229*t+.019*sin(1.73*x+k)+(.544+camber)*bulge,.054*sin(1.3*x+h)+.04*sin(.61*x+k),(.619-.291*t+.014*sin(x*2.41+m))*t0]
 }
 function radius(x,a,rad){
   const drift=.05*sin(1.04*x+h),v=a+drift,flare=exp(-((x+3.18)**2)*1.61);
   return rad*(1+.038*sin(3*v+h)+.024*sin(5*v+k)+.013*cos(9*v+m)
    +.008*sin(7*a+2.17*x+h)+.006*sin(21*v+.26*x+k)+.003*sin(37*a+m+1.51*x))
    +flare*(.11+.095*cos(5*v+k)+.047*sin(8*v+h))+.0023*sin(9*x+15*v+h);
 }
 function p(x,a,dr=0){
   const [y,z,rad]=trunk(x),R=radius(x,a,rad)+dr;
   return [x,y+R*cos(a),z+R*sin(a)]
 }
 function thickness(x,a){return .041+.009*sin(8*a+x*1.62+m)+.006*sin(15*a-3*x+h)+.005*(1-sat((x+3.35)/7.6))}
 return {p,exposed,trunk,thickness,h,k,m}
}
let cache,last;
kit.logPoint=function(seed,x,a){
 if(!cache||seed!==last){cache=cambium(seed);last=seed}
 return cache.p(x,a,cache.exposed(x,a)<1?0:cache.thickness(x,a)-.002)
};
define('giant','The fallen giant','giant','either','shade',32,['sorrel','moss','bracket'], function build(seed,detail){
 const g=new Geo(),{p,trunk,exposed,thickness,h,k,m}=cambium(seed),d=detail;
 const part=(a,b,c,e)=>[a,b,c,e][d];
 const random=tag=>rng((seed^Math.imul(58979,tag))>>>0);
 const rough=(a,b)=>sin(a*37.91+b*14.61+m)*cos(3.75*a+2.81*b+k);
 const woodAt=(x,a)=>{
   const v=.12*sin(31*a+sin(3.77*x+k)+.6*cos(2*x+5*a+h))+.14*rough(x*.083+a,.65*a)+.06*cos(114*a+sin(4*x)+3*rough(x*.04,a*1.1))+.04*sin(170*a+1.7*x+m);
   return tint(0xc68c54,(.76+v)*(.74+.27*cos(a))+.15)
 };
 const tip=a=>4.073+.07*sin(4*a+m)+.052*sin(7*a+k)+.019*sin(17*a+h);
 // Generate a continuous cylinder from the pith toward each split.
 const rings=part(22,46,104,201),sides=part(10,14,28,48),rows=[];
 for(let i=0;i<=rings;i++){
   const t=i/rings,row=[];rows.push(row);
   for(let j=0;j<sides;j++){
     const a=j*TAU/sides,x=-3.35+7.423*t+(tip(a)-4.073)*hermite((t-.9)*10);
     const E=exposed(x,a),bare=hermite((1.18-E)*3.75);
     const color=tint(0x43291f,d?(.8+.21*cos(a)+.1*sin(a*14+h)):2.19).lerp(woodAt(x,a),bare);
     row.push(g.v(p(x,a,d||i===rings?.0005:thickness(x,a)*(1-bare)*.86),color,'wood',x,a));
     if(i&&j)g.quad(rows[i-1][j-1],rows[i-1][j],row[j],row[j-1])
   }
   if(i)g.quad(rows[i-1][sides-1],rows[i-1][0],row[0],row[sides-1])
 }
 // Saw-toothed end grain. The centres of growth rings walk off axis.
 {
   const count=part(2,4,10,26),n=part(10,14,28,48),e=[];
   const [cy,cz]=trunk(4.07);
   for(let j=0;j<n;j++){
     const a=j*TAU/n,b=p(tip(a),a,.0005);let prev;
     for(let i=0;i<=count;i++){
       const t=i/count,fracture=.4*cos(a*8+k)+.3*cos(a*17-t*3+m);
       const u=4.01+t*(b[0]-4.01)+.06*fracture*t*(1-t)+.0015*sin(i*3);
       const q=[u,cy-.03+t*(b[1]-cy+.03),cz+.036+t*(b[2]-cz-.036)];
       const v=g.v(q,tint(0xb77a48,(.7+.19*sin(i*2.71+t*.5)+.18*t)*(.78+.48*t)),'wood',t,a);
       if(j&&i)g.quad(e[i-1],e[i],v,prev);
       if(!e[i])e[i]=v;
       prev=v
     }
     for(let i=0;i<=count;i++)e[i]=prev+i-count
   }
   const start=e[0]-(n-1)*(count+1);
   for(let i=0;i<count;i++)g.quad(e[i],e[i+1],start+i+1,start+i);
   for(let j=0;j<part(2,7,22,46);j++){
     const r=random(612+j),a=r()*TAU,f=r()*.26+.63,l=.035+.235*r()**2;
     const dirs=part(3,3,4,5),start=p(tip(a),a,0),P=V(start[0]-.064,cy+(start[1]-cy)*f,cz+(start[2]-cz)*f);
     const dir=V(l+.065,.04*cos(a)+.04*r()-.02,.04*sin(a)+.04*r()-.02);
     const rad=.009+.055*r()**2;
     g.tube([P,P.clone().addScaledVector(dir,.45),P.clone().add(dir)],[rad,rad*.68,.001],tint(0xb8824d,.54+.68*r()),'wood',dirs)
   }
 }
 // A belt of offset scales follows each lane around the bole. The same
 // frontiers locate torn margins and determine whether sapwood is exposed.
 const lanes=26,belt=TAU/lanes;
 function lane(j,x){
   const a=j*belt;
   return a+.082*sin(x*1.95+a*2+h)+.022*cos(x*5.16-8*a+m)+.021*sin(13.7*x+2*a+k)+.029*sin(11*a+m)+.057*sin(7*a+h)+.012*cos(34*x+3*a-k)
 }
 if(d)for(let j=0;j<lanes;j++){
   const R=random(101+j);let left=-3.33-R()*.25;
   const phase=(j+R())*TAU;
   for(let i=0;i<50&&left<4.15;i++){
     const lo=left,hi=left=min(4.16,lo+.148+.513*R()**1.45),center=.5*(lo+hi);
     const a0=lane(j+.5,center),E=exposed(center,a0),r=random(1000+j*100+i);
     if(E<1.02||lo>=tip(a0)-.023)continue;
     const pigment=hues[floor(r()*hues.length)],depth=.79+.41*r();
     const end=E<1.78&&r()<.40?1:r()<.04?.53:0;
     const edge=r(),tipshade=r(),tilt=.031*r()-.015;
     const nx=part(1,2,4,8),na=part(1,1,3,6);
     const crack= .15+.71*r(),band=.85+.27*r();
     const back=(i,j)=>.03*sin(i*3.17+j*.8+phase)+.014*cos(i*4.7-j*1.61+k);
     function shingle(t,v){
       const cx=lo+(hi-lo)*t;
       const ed=(abs(v*2-1)**3)*(1-2*t)*.012;
       const x=min(tip(a0)-.004,cx+back(i,j)*(1-t)+back(i+1,j)*t+.018*sin(14*v+phase+i)+ed+.036*(v-.5)*cos(i*2.3+phase)+.001*(1-2*t));
       const a=lane(j,x)*(1-v)+lane(j+1,x)*v+.003*(1-2*v)+.013*sin(x*13+v*11+h);
       const margin=min(t,1-t,v,1-v),lip=hermite(margin*24);
       const cleft=abs(v-crack-.065*sin(x*7.99+a+m));
       let dr=thickness(x,a)*depth+tilt*(2*v-1)+.011*sin(v*14+m+i)+.009*rough(x,a);
       dr-=.021*(1-hermite(cleft*10));dr=max(dr,.018);
       let curl=end*(.018+.058*edge)*t**3;
       if(d===1){dr=.006+.038*sin(t*PI);curl=0}
       else dr=dr*lip-.003*(1-lip);
       return {x,a,dr:dr+curl,lip,cleft}
     }
     for(let ix=0;ix<=nx;ix++)for(let iv=0;iv<=na;iv++){
       const t=ix/nx,v=iv/na;
       const {x,a,dr,lip,cleft}=shingle(t-.083*sin(TAU*t),v-.087*sin(TAU*v));
       let value=(.83+.14*cos(a)+.1*sin(x*2.4+h))*band;
       if(d>1)value*= (.41+.69*lip)*(.48+.6*hermite(cleft*10))*(1+.27*rough(x*1.86,a*3)+.19*end*t);
       const id=g.v(p(x,a,dr),tint(pigment,value),'bark',x,a);
       if(ix&&iv)g.quad(id-na-2,id-na-1,id,id-1)
     }
     if(d===3&&tipshade<.94){
       const start=g.pos.length/3-(nx+1)*(na+1);
       // Crease shadows follow the actual folds in the plates.
       for(let q=0;q<(tipshade<.48?2:1);q++){
         const iv=max(1,min(na-2,Math.round((q?1-crack:crack)*na)));
         const lo=1+floor(3*r()),hi=min(nx-1,lo+2+floor(5*r()));
         const w=.11+.35*r(),color=q?0x956c49:0x3f271b;
         for(let ix=lo;ix<=hi;ix++){
           const base=3*(start+ix*(na+1)+iv),a=g.uv[2*base/3+1];
           const pt=V(...g.pos.slice(base,base+3)).addScaledVector(V(0,cos(a),sin(a)),.0015);
           const rim=V(...g.pos.slice(base+3,base+6));
           const v0=g.v(pt,color,'bark',pt.x,a);
           const v1=g.v(pt.lerp(rim,(ix===lo||ix===hi?.08:1)*w*(r()+.33)),color,'bark',pt.x,a);
           if(ix!==lo)g.quad(v0-2,v1-2,v1,v0)
         }
       }
     }
   }
 }
 // Follow the actual triangles of the debarked bole, including small
 // depressions between the corrugations. Marks stay within 2 mm of wood.
 function score(x,a,off){
   const s=(x+3.35)/7.423*rings,t=(a/TAU+1)%1*sides,i=floor(s),j=floor(t),j1=(j+1)%sides,u=s-i,v=t-j;
   const A=rows[i][j]*3,B=rows[i][j1]*3,C=rows[i+1][j1]*3,D=rows[i+1][j]*3,q=g.pos;
   const val=n=>u+v<=1?q[A+n]*(1-u-v)+q[B+n]*v+q[D+n]*u:q[C+n]*(u+v-1)+q[B+n]*(1-u)+q[D+n]*(1-v);
   return [x,val(1)+cos(a)*off,val(2)+sin(a)*off]
 }
 if(d)for(let z=0;z<part(0,2,2,4);z++){
   const [cx,ca,w,da]=[[-1.13,1.2,.837,.46],[2.61,.82,.536,.42],[.84,-1.74,.602,.41],[-2.52,-1.72,.34,.28]][z];
   const xOf=t=>cx+(2*t-1)*w;
   const aOf=t=>ca+.048*sin(9*t+k)+.018*sin(23*t+h)+.01*cos(41*t+m)+.008*sin(91*t+k);
   function gallery(path,N,radius,o){
     const W=d===3?3:1,R=trunk(cx)[2];
     for(let i=0;i<=N;i++){
       const t=i/N,[x,a]=path(t),u=path(t-.001),v=path(t+.001);
       const dx=v[0]-u[0],dz=(v[1]-u[1])*R;
       const r=radius(t)/max(1e-7,hypot(dx,dz));
       for(let j=0;j<=W;j++){
         const f=W===1?(j?1:-1):[-1.35,-.71,.59,1.13][j];
         const edge=abs(f)>1;
         let id=g.v(score(x-f*r*dz,a+f*r*dx/R,edge?.002:o+.00055),tint(edge?(f<0?0x85562b:0xd69753):0x542c15,.74+.28*sin(x*49+a*13)),'wood',x,a);
         if(i&&j)g.quad(id-W-2,id-W-1,id,id-1)
       }
     }
   }
   gallery(t=>[xOf(t),aOf(t)],part(0,17,26,99),t=>.0066+.0016*sin(t*TAU*7)+.003*t,.0011);
   const L=floor(21*w+5);
   for(let side=0;side<2;side++)for(let i=0;i<L;i++){
     const r=random(7200+z*100+side*50+i),s=side?-1:1;
     const T=(i+r()*.8+.1)/L,x=xOf(T),a=aOf(T),phase=r()*TAU;
     const length=s*da*sqrt(1-(T*2-1)**2)*(.52+.52*r()),slant=(r()-.25)*.14,turn=r()*.145-.068;
     const path=t=>[x+slant*t+turn*t**2+t*(.012*sin(8*t+phase)+.004*sin(31*t+k))+.02*sin(t*5.1),a+length*t+t*.012*sin(17*t+phase)];
     gallery(path,part(1,3,5,14),t=>.0023+.0026*t+.0029*t**5,.0008);
     if(d===3){
       const [cx,ca]=path(1);
       const v=.0032+r()*.005;
       g.ball(score(cx,ca,.0006),[v,.0016,v*.86],0x3a2216,'wood',6,2,[ca,phase,0]);
       if(r()<.42){
         const [x,a]=path(.57),v=.036+r()*.036;
         gallery(t=>[x-v*t+.004*sin(t*8),a+length*.29*t+.01*sin(8*t)],7,t=>.0017+t*.002,.0009)
       }
     }
   }
 }
 // Snapped lateral branches, with flared collars and fibres reaching
 // various lengths beyond their last bark.
 const sockets=[[-2.47,.6,.104,.27],[-1.96,-1,.133,.69],[-.38,2.24,.07,.135],[.94,-.48,.131,.53],[1.63,1,.089,.252],[2.2,-1.7,.115,.65],[3.32,.34,.076,.27]];
 for(let i=0;i<sockets.length;i++){
   const r=random(6320+i),[x,a,R,L]=sockets[i],root=V(...p(x,a)),axis=V(.21+r()*.65,cos(a),sin(a)).normalize();
   const V1=V(0,-sin(a),cos(a)),V2=axis.clone().cross(V1),phase=r()*TAU;
   const shift=t=>root.clone().addScaledVector(axis,L*t).addScaledVector(V1,.065*L*t*sin(4*t+phase));
   const radius=t=>R*(1.02-.28*t+.95*exp(-((t*5)**2)));
   function at(t,b,w){let rr=radius(t)*w;return shift(t).addScaledVector(V1,rr*cos(b)).addScaledVector(V2,rr*sin(b))}
   const end=b=>1+R/L*(.22*sin(4*b+h)+.082*cos(7*b+phase)+.118*sin(13*b+k));
   const n=part(4,6,10,19),M=part(2,3,5,9);
   for(let j=0;j<=n;j++){
     const b=j*TAU/n;
     for(let u=0;u<=M;u++){
       const f=u/M,t=-.28+f*(.28+end(b));
       const q=at(t,b,1+.042*sin(9*b+3*t+phase)+.035*sin(5*b+m));
       const id=g.v(q,tint(i%2?0x6d452c:0x573928,(.68+.39*f)*(.95+.29*sin(8*b+phase+.66*t)+.14*sin(14*b+k))),'bark',f,b);
       if(u&&j)g.quad(id-M-2,id-M-1,id,id-1)
     }
   }
   for(let j=0;j<=n;j++){
     const b=j*TAU/n,count=part(1,1,3,6);
     for(let q=0;q<=count;q++){
       const u=q/count,t=1+u*(end(b)-1);
       let id=g.v(at(t,b,u*1.05),tint(0xd0945b,(1-.66*u**4)*(.82+.17*sin(24*u))),'wood',u,b);
       if(q&&j)g.quad(id-count-2,id-count-1,id,id-1)
     }
   }
   if(d>1)for(let j=0;j<(d===3?14:4);j++){
     const b=r()*TAU,f=.41+.57*r(),t=end(b);
     const q=at(t-.062,b,f);
     g.tube([q,q.clone().addScaledVector(axis,R*(.24+r()*.89))],[R*(.051+.117*r()),.0008],tint(0xba7744,.72+.48*r()),'wood',4);
   }
 }
 // Root plate. The disc twists as the old taproot tears the surrounding
 // loam up with it. Radiating roots loop over the edge and fork in free air.
 const soil=[0x38281f,0x362722,0x442e21,0x513627,0x4b3324,0x553921,0x493325];
 function disc(a,t,side,lift=0){
   const rip=.079*sin(5*a+h)+.061*sin(13*a+k)+.04*sin(21*a-m)+.11*cos(3*a+1.22);
   let s=t*(1+rip*.78),U=1.56*s*sin(a),Y=1.432*s*cos(a);
   const wave=.063*sin(11*a+h+t*6)+.054*cos(4*a+m-t*9)+.044*sin(21*a-t*15+k);
   const dep=side*(.46*sqrt(sat(1-t*t))*(1+.12*sin(a*6+m)*t)+lift)+t*(wave+.025*sin(17*U+h)*cos(Y*13));
   return V(-3.36-.097*Y-.43*U+.9*dep,1.027+Y,.90*U+.43*dep)
 }
 for(let side of [1,-1]){
   const n=part(14,23,43,83),M=part(2,4,8,16);
   for(let j=0;j<=n;j++){
     const a=j*TAU/n;
     for(let i=0;i<=M;i++){
       const f=i/M,q=disc(a,f,side),lum=(.57+.42*sat(.5*q.y))*(.91+.26*rough(q.y,q.z)+.21*sin(q.x*27+q.z*15));
       let id=g.v(q,tint(0x4f3424,lum),'soil',a,f);
       if(i&&j) {
         if(side===1)g.quad(id-M-2,id-M-1,id,id-1);
         else g.quad(id-M-2,id-1,id,id-M-1)
       }
     }
   }
   // Bands of compact earth great and small, shot through with stones.
   for(let j=0;j<(side===1?part(10,19,106,335):part(6,15,74,157));j++){
     const r=random((side===1?10101:11011)+j),a=r()*TAU,t=sqrt(.16+.84*r());
     const rock=r()<(t>.77?.32:.19),B=j<26?.124+.142*r():j<105?.065+.085*r():.019+.052*r();
     const q=disc(a,t,side,B*(r()*.52-.20)-.009);
     if(q.y<-.05)continue;
     const color=rock?[0x766252,0x686055,0x726d69,0x584d40,0x98816a][floor(r()*5)]:soil[floor(r()*soil.length)];
     const N=d===3?(j<50?9:j<127?7:5):d===2?(j<34?6:4):4;
     const M=d===3?(j<50?6:j<127?4:3):d===2?(j<34?4:3):2;
     g.ball(q,[B*(.77+r()*.31),B*(.71+.38*r()),B*(.75+.63*r())],tint(color,.61+.52*sat(q.y*.42)) ,rock?'stone':'soil',N,M,[a*3,7*r(),t*6],rock?.29:.54)
   }
 }
 // Rootlets emerge on different faces, search sideways, then droop.
 function fibre(Q,tangent,L,R,tag,color){
   const r=random(tag),phase=TAU*r(),spin=r()-.5;
   const B=V(r()-.5,r()-.5,r()-.5).cross(tangent).normalize();
   const C=B.clone().cross(tangent);
   const points=[],rads=[],M=part(2,3,5,8);
   for(let i=0;i<=M;i++){
     const t=i/M;
     const q=Q.clone().addScaledVector(tangent,L*t*(1-.54*t));
     q.y-=t*t*L*(.34+.55*(1-tangent.y*.5));
     q.addScaledVector(B,L*(spin*t*t*.65+.055*sin(14*t+phase)*t+.012*sin(33*t+h)*t));
     q.addScaledVector(C,L*(.23*t*t+.11*sin(5*t+phase)*t));
     points.push(q);
     rads.push(R*(1.034-.97*t)*(.88+.14*sin(t*19+k)))
   }
   g.tube(points,rads,color,'bark',R>.009&&d===3?5:3)
 }
 for(const side of [1,-1]){
   const arms=side===1?12:8;
   for(let j=0;j<arms;j++){
     if(!d&&side<0)continue;
     const tag=(side>0?19000:23000)+j*251,r=random(tag);
     const a=TAU*(j+.54*r())/arms+(side<0?.37:.16);
     const amp=.11+.34*r(),phase=r()*TAU,reach=1.035+.36*r()**.52;
     const width=(.13+.15*r())*(side<0?.8:1),skew=r()-.41;
     const start=side===1?V(...p(-2.2-r()*.58,a,-.24)):disc(a,.008,-1,-.09);
     const pigment=[0x84573e,0x654533,0x624333,0x845034,0x673f2a,0x533524,0x593828][floor(r()*7)];
     function rad(t){return (.32+.68*hermite(t/.12))*max(.005,width*(1-t*1.006)**2+.032*(1-t))*(1+.107*sin(18*t+phase)+.06*cos(t*37+m))}
     function curve(t){
       const bend=a+amp*sin(4.86*t+phase)+.081*sin(11*t+k)+.04*sin(19*t+phase);
       const lift=.144+.082*sin(14*t+phase)+.029*cos(27*t-h)+skew*sat((t-.65)*3)*.45;
       let w=t*reach,q=disc(bend,w,side,lift);
       q.lerp(start,1-hermite(t/.51));
       q.y-=.097*hermite((t-.77)*4);
       return q
     }
     const N=part(3,6,10,21),points=[],rads=[];
     const bark=(t,u)=>tint(pigment,(.88+.15*sin(39*u+3*t+phase)+.21*cos(u*23-4*t+k))*(.82+.135*sin(22*t+h)+.21*t));
     for(let i=0;i<=N;i++){points.push(curve(i/N));rads.push(rad(i/N))}
     g.tube(points,rads,bark,'bark',part(3,4,7,11));
     if(d>1)for(let i=0;i<(d===3?3:1);i++){
       const u=i*2.27+phase,pts=[],rs=[],M=part(0,0,5,15);
       for(let l=0;l<=M;l++){
         const t=l/M*.76,rr=rad(t),q=curve(t),v=curve(t+.005).sub(q).normalize();
         const b=V(.9,0,.43).cross(v).normalize(),c=b.clone().cross(v);
         const a=u+4.1*t+.54*sin(9*t+phase);
         q.addScaledVector(b,cos(a)*rr*.91).addScaledVector(c,sin(a)*rr*.91);
         pts.push(q);rs.push(rr*(.14+.071*sin(3*t+u)))
       }
       g.tube(pts,rs,tint(pigment,i===1?.61:1.22),'bark',d===3?5:3)
     }
     for(let b=0;b<part(0,1,3,5);b++){
       const f=random(tag+b*29+1);
       const t0=.24+.115*b+.085*f(),s0=(b%2?-1:1);
       const depth=.101+.19*f(),G=.34+.59*f(),dA=s0*(.24+.48*f()),shift=TAU*f();
       const axis=curve(t0),W=.62*rad(t0)+.009;
       if(axis.y<-.12)continue;
       const M=part(3,4,7,12),pts=[],rs=[];
       const q0=disc(a,t0*reach,side,depth);
       for(let i=0;i<=M;i++){
          const t=i/M,wa=a+t*(dA+.124*sin(6*t+shift)+.044*cos(17*t+k));
          const q=disc(wa,t0*reach+G*t*.49,side,depth+.116*t*sin(t*9+shift)+.047*sin(t*21)*t);
          q.addScaledVector(axis,1-hermite(t)).addScaledVector(q0,hermite(t)-1);
          q.y-=t*t*(.014+.273*t0);
          pts.push(q);
          rs.push(W*((1-t)**1.55+.033)*(.88+.155*sin(19*t+shift)))
       }
       const sub=tint(pigment,.69+.47*f());
       g.tube(pts,rs,sub,'bark',part(3,3,4,6));
       if(d>1)for(let l=0;l<(d===3?3:1);l++){
         const j=2+floor((M-3)*f()),dir=pts[j+1].clone().sub(pts[j-1]).normalize();
         dir.addScaledVector(V(f()-.5,f()-.38,f()-.5),1.89).normalize();
         fibre(pts[j],dir,.103+f()*.41,min(rs[j]*.62,.005+.013*f()),tag+b*31+9+l,tint(pigment,.67+.86*f()))
       }
     }
   }
 }
 return g.done()
});
}

{
// Plated standards, storm snags and cut ends have the same cambium profile.
const {sin,cos,PI,pow,abs,exp}=Math;
// An isolated needle spray with room for clear air on every edge.
// The folded fans use UVs -3..-2 along their width and 0..1 up the twig.
// For a different renderer bind kit.sprig() once as sampler2D sprig.
// Use double-sided foliage and the following cutout in the leaf pass:
// if(U.x < -1.5){ vec4 s=texture2D(sprig,U+vec2(3.,0.));
//   if(s.a < .39) discard; base*=.56+.92*s.r; }
// The remainder of the needle geometry, with nonnegative U, is solid.
kit.sprig=function(){
 const paper=document.createElement('canvas');paper.width=paper.height=512;
 const ctx=paper.getContext('2d'),r=rng(118934);
 const line=(x,y,X,Y,w,c)=>{
  const b=Math.round(c);ctx.strokeStyle='rgb('+b+','+b+','+b+')';ctx.lineWidth=w;
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke()
 };
 function brush(x,y,a,L,w,brightness){
  const u=cos(a),v=sin(a);
  line(x,y,x+L*u,y+L*v,w,brightness*.51);
  for(let i=0;i<L*.62;i++){
   const t=r(),A=a+(i%2?1:-1)*(.13+.86*r()+.44*(1-t)),sz=(13+24*r())*(.79+.3*t),
    X=x+u*L*t,Y=y+v*L*t;
   line(X,Y,X+sz*cos(A),Y+sz*sin(A),1.14+r()*1.36,brightness*(.53+.73*r()+.21*t));
  }
 }
 line(256,512,256,57,7,55);
 for(let j=0;j<15;j++){
  const t=j/15,a=-PI*.5+(j%2?-1:1)*(.83+.33*r()-.58*t),
   h=438-323*t,L=(191-85*t)*(.82+.17*r()),u=cos(a),v=sin(a);
  line(256,h,256+L*u,h+L*v,5,63);
  for(let k=0;k<6;k++){
   const f=.19+.61*k/6,A=a+(k%2?-1:1)*(.48+.42*r());
   brush(256+L*f*u,h+L*f*v,A,27+39*r(),2.65,113+45*r())
  }
  brush(256+L*u*.42,h+L*v*.42,a,L*.62,4,152)
 }
 brush(256,268,-PI/2,221,5,149);
 const tex=new THREE.CanvasTexture(paper);tex.anisotropy=2;return tex
};
function standard(seed,d,type){
 const r=rng(seed^90113),g=new Geo(),living=type===0,dead=type===1,
 H=living?11.3+r()*4.5:dead?3.8+2.2*r():.59+.34*r(),R=(living?.36:dead?.35:.32)*(.84+.42*r()),lean=r()*.14-.04,k=r()*TAU,p=r()*TAU,base=living?0x593d32:dead?0x74604c:0x493128;
 const holes=[];
 if(dead){
  const pick=rng(seed+723);
  for(let i=0;i<4;i++){
   const radius=.063+.034*pick(),y=H*(.305+.138*i)+.107*pick(),a=.84+.63*pick();
   holes.push({a,y,radius,width:radius/(R*(1-.34*y/H)),length:radius*(1.26+.54*pick())})
  }
 }
 function at(h,a,offset=0,noBore=false){
  const t=Math.max(0,h/H); let b=R*(1+.58*exp(-h*3))*(1-(living?.97:dead?.34:.17)*t)*(1+.048*sin(5*a+k+h*.73)+.035*sin(9*a-p+h)+.03*sin(13*a+p)+.075*exp(-h*1.6)*cos(7*a+k))+offset;
  if(dead&&d>1&&!noBore)for(let q of holes){
   const dh=(h-q.y)/q.length,da=(a-q.a)/q.width;
   if(abs(dh)<1.62&&abs(da)<1.62)b-=.117*Math.max(0,Math.min(1,(2.22-dh*dh-da*da)*.91))
  }
  return [h*lean+.11*sin(h*.71)*cos(p)+cos(a)*b,h,.045*h*sin(p)+sin(a)*b]
 }
 const n=[6,10,21,42][d],N=living?[4,7,14,28][d]:dead?[3,5,10,23][d]:[1,3,6,10][d];
 function top(a){return H+(living?0:(.43*sin(a*3+k)+.75*cos(a*7+p)+.43*sin(a*12+k)+.36*cos(19*a))*(dead?.28:.063))}
 const heights=(t,a)=>t===1?top(a):-.093+(H-(living?0:dead?.54:.115)+.093)*pow(t,1.45);
 const levels=Array.from({length:N},(_,j)=>heights(j/N,0));
 if(dead&&d>1)for(let q of holes)for(let m of (d===2?[-.67,0,.67]:[-1.12,-.67,0,.67,1.12])){
  const y=q.y+m*q.length;
  if(levels.every(h=>abs(y-h)>.021))levels.push(y);
 }
 levels.sort((a,b)=>a-b);
 let last,row;
 for(let j=0;j<=levels.length;j++){
  row=[];
  for(let i=0;i<n;i++){
   const a=TAU*i/n,h=levels[j]??top(a),col=tint(base,(.86+.26*sin(a*13+k)+.15*cos(a*17+p))*(.66+.31*Math.min(h*2,1)+.65*j/levels.length));
   row.push(g.v(at(h,a),col,'bark',i/n,j/levels.length))
  }
  if(last)for(let i=0;i<n;i++)g.quad(last[i],row[i],row[(i+1)%n],last[(i+1)%n]);last=row
 }
 if(!living){
  let old;
  let rings=[1,2,6,16][d];
  for(let m=0;m<=rings;m++){
   const t=m/rings,aRow=[];
   for(let i=0;i<n;i++){
    const a=TAU*i/n,h=top(a),pt=at(h,a),core=at(h,a,-R*(dead?.66:.83)),pos=xyz(pt).lerp(xyz(core),t);
    pos.y+=(H-h)*t-.082*t-.048*sin(5*t);
    aRow.push(g.v(pos,tint(0xc6a077,.98-.38*t+.11*sin(m*2.2)),'wood',i/n,t))
   }
   if(old)for(let i=0;i<n;i++)g.quad(old[i],aRow[i],aRow[(i+1)%n],old[(i+1)%n]);old=aRow
  }
 }
 for(let j=0;j<9;j++){
  const a=j*TAU/9+r()*.38,B=.31+r()*.48,E=R*(type===2?1.95+r()*1.43:3.2+r()*2.9),L=r()*.94-.47,A=[];
  for(let u of [0,.26,.51,.78,1]){
   const h=(B+.04)*(1-u)**3-.073*u+.087*sin(2*u*PI),b=a+L*sin(3.2*u);
   A.push([cos(b)*(.61*R+u*E),h,sin(b)*(.61*R+u*E)])
  }
  if(d>0||j<4)g.tube(d>=2?A:[A[0],A[2],A[4]],d>=2?[R*.56,R*.49,R*.36,R*.21,.018]:[R*.57,R*.38,.018],t=>tint(base,.71+t*.44),'bark',[3,4,7,10][d]);
  if(d>1)for(let m=1;m<=d-1;m++){
   const pt=A[m],x=a+(m===1?.73:-.73);
   g.tube([pt,[pt[0]+.4*cos(x),.03,pt[2]+.4*sin(x)],[pt[0]+.77*cos(x+.38),-.055,pt[2]+.77*sin(x+.38)]],[.081,.048,.007],base,'bark',d+2)
  }
 }
 // Split, curling flakes. Vertical seams vary in length and thickness.
 if(d>=2){
  const lanes=d===2?10:23;
  for(let i=0;i<lanes;i++){
   const rand=rng(seed+i*9853),a=i*TAU/lanes;
   let h=.03+.16*rand();
   while(h<Math.min(H*(living?.49:.86),5)){
    const len=Math.min(H*(living?.6:.91)-h,(.15+.44*rand())*(d===2?1.67:1)),w=(.52+rand()*.43)*PI/lanes;
    const col=tint(base,.78+rand()*.86),shift=.05*rand(),th=.012+.032*rand(),start=h;
    let prev;
    const seg=d===2?2:4;
    for(let j=0;j<=seg;j++){
     const t=j/seg,ht=start+t*len,ang=a+shift+.053*sin(2*ht+i),e=(j===0||j===seg)?.55:1,band=[];
     for(let f of [-1,0,1]){
      const a1=ang+w*f*e,hh=ht+(j===seg||!j?(rand()-.5)*.052:0);
      band.push(g.v(at(hh,a1,(1-abs(f)*.74)*th-.011*(1-e)),tint(col,.89+.28*t-.12*f),'bark',(f+1)/2,t))
     }
     if(prev)for(let x=0;x<2;x++)g.quad(prev[x],band[x],band[x+1],prev[x+1]);prev=band
    }
    h+=len+.018
   }
  }
 }
 if(dead){
  // Flicker galleries. Broken lips conform to the changing radius of
  // the snag, and darken towards the interior of the bore.
  for(let j=0;j<4;j++){
   const {a,y:h,radius:w,length:l}=holes[j],f=rng(seed+871*j),
    phase=f()*TAU,m=[0,8,13,24][d];
   if(!d)continue;
   const radial=R*(1-.34*h/H),edge=[],fissure=.24*(f()-.5);
   for(let i=0;i<m;i++){
    const theta=TAU*i/m,radius=1+.064*sin(7*theta+phase)+.046*cos(3*theta-phase)+.059*f();
    edge.push([w*(cos(theta)*radius+sin(theta)*fissure)/radial,l*sin(theta)*radius]);
   }
   let prev;
   const rings=d===1?[[1.12,.033,0x967455],[.8,.052,0x201710]]:
    [[1.52,-.001,0x634734],[1.21,.011,0x806040],[1.04,.019,0xbd995f],[.96,.01,0x99733f],[.89,-.013,0x3a2315],[.68,-.044,0x130e08]];
   for(let [scale,offset,col] of rings){
    const row=edge.map(([x,y],i)=>g.v(at(h+y*scale,a+x*scale,offset,true),tint(col,.85+.19*cos(phase+i)),'wood',i/m,scale));
    if(prev)for(let i=0;i<m;i++){const next=(i+1)%m;g.quad(prev[i],prev[next],row[next],row[i])}
    prev=row;
   }
   const center=g.v(at(h,a,d===1?.038:-.051,true),0x080706,'wood');
   for(let i=0;i<m;i++)g.tri(prev[i],prev[(i+1)%m],center);
   if(d===3)for(let i=0;i<8;i++){
    const [x,y]=edge[Math.floor(f()*m)],b=a+x*1.11,Y=h+y*1.11;
    g.tube([at(Y,b,.013,true),at(Y+.048*(f()-.46),b+.068*(f()-.44),.016+.018*f(),true)],[.009,.0005],0xac865b,'wood',3)
   }
  }
 }
 if(living||dead){
  const count=living?25:10;
  for(let j=0;j<count;j++){
   const t=j/count,a=k+2.4*j+.42*r(),h=H*((living?.23:.31)+(living?.72:.54)*t),
    green=living&&j>=4,f=rng(seed+143*j),len=green?(2.92+.92*r())*(1-.69*t*t):(.47+r()*.9)*(.49+.69*f()),
    tilt=green?-.47+.94*t+.25*r():r()*.83-.31,bend=green?.28:.94*(f()-.48),wave=(f()-.5)*.41;
   function bo(u,v=0,y=0){
    const q=at(h,a,-R*.39),b=a+.12*sin(4*u+j)+wave*u;
    return V(q[0]+len*u*cos(b)-v*sin(a),h+len*(tilt*u+bend*u*u)+y,q[2]+len*u*sin(b)+v*cos(a))
   }
   const B=bo(0),F=bo(1),D=bo(.37,0,.068),E=bo(.72,.036,.009);
   if(d>=2){
    const bw=green?.082:(.055+f()*.04);
    g.tube([B,D,E,F],[1.25*bw,bw*.81,bw*.51,green?.01:bw*.27],(u)=>tint(base,.76+.38*u),'bark',d===2?4:7,true);
   }else if(d||!living){
    const v=[bo(0,-.09),bo(0,.09),F].map(x=>g.v(x,base,'bark'));g.tri(...v)
   }
   if(!green){
    if(d>=2){
     // Broken growth from either side of a dead limb, with pale exposed grain.
     const dir=F.clone().sub(E).normalize(),tip=F.clone().addScaledVector(dir,.012);
     g.tube([F,tip],[.019,.016],0xb79767,'wood',d===2?4:7,true);
     for(let s of [-1,1]){
      const pt=s===1?E:D,x=pt.clone().lerp(F,.26).add(V(-sin(a)*s*.112,.13+.15*f(),cos(a)*s*.112)),
       y=x.clone().add(V(cos(a+1.34*s)*.125,f()*.22-.094,sin(a+1.34*s)*.125));
      g.tube([pt,x,y],[.026,.016,.0025],base,'bark',d===2?3:5);
      if(d===3){
       g.tube([x,x.clone().add(V(cos(a+s)*.078,.13,sin(a+s)*.062))],[.01,.0015],base,'bark',4);
       for(let i=0;i<3;i++){
        const start=tip.clone().add(V(.013*cos(i*2.09),.012*sin(i*2.09),.008*s));
        g.tube([start,start.clone().addScaledVector(dir,.012+.057*f())],[.006,.0006],0xa68356,'wood',3)
       }
      }
     }
    }
    continue
   }
   const hue=tint(j%2?0x305436:0x395734,.72+.42*f());
   // Each shoot follows the same three points at all distances. The
   // close model adds branchlets and needles around the curved sprays.
   function fan(A,M,C,width,roll,segments,shade,side=1){
    const axis=C.clone().sub(A).normalize(),right=axis.clone().cross(V(0,1,0)).normalize().applyAxisAngle(axis,roll),
      normal=right.clone().cross(axis);
    let prev;
    for(let u=0;u<=segments;u++){
     const v=u/segments,ctr=v<=.5?A.clone().lerp(M,2*v):M.clone().lerp(C,2*v-1),
      spread=width*(.76+.24*sin(PI*v)),row=[];
     for(let i of [-1,1]){
      const pp=ctr.clone().addScaledVector(right,spread*i).addScaledVector(normal,spread*.37*i*sin(2*v+roll));
      row.push(g.v(pp,tint(shade,.58+.66*v+.106*i),'needle',-2.5+.5*i*side,v))
     }
     if(prev)g.quad(prev[0],prev[1],row[1],row[0]);prev=row
    }
   }
   if(!d){
    fan(bo(.06),bo(.66,0,-.068),bo(1.25,0,.26),len*.323,wave*4,3,hue);
    continue
   }
   for(let l=0;l<10;l++){
    const z=rng(seed+j*2332+l*1787),u=.195+.081*l,side=l%2?1:-1,
     w=len*(.282-.146*u)*side*(.79+.43*z()),A=bo(u),M=bo(u+.105,w*.79,-.17+.19*z()),C=bo(u+.237,w*1.21,.082+.20*z()),
     W=(.182+.216*z())*(.79+.072*len),roll=side*(.19+z()*.59),shade=tint(hue,.72+.52*z());
    if(d===1){
     fan(A,M,C,W*1.25,roll,2,shade,side);continue
    }
    if(d===3)g.tube([A,M,C],[.024,.015,.004],base,'bark',3);
    else g.tri(g.v(A,base,'bark'),g.v(A.clone().add(V(.032,.039,0)),base,'bark'),g.v(C,base,'bark'));
    fan(A,M,C,W,roll,3,shade,side);
    fan(A,M,C,W*.78,roll+1.41,2,shade,side);
    if(d===3){
     // Upright buds over the drooping younger twig. Dense, individually
     // shaded tips show against the sky even along the edge of the fan.
     const axis=C.clone().sub(M).normalize(),right=axis.clone().cross(V(0,1,0)).normalize(),up=right.clone().cross(axis);
     for(let n=0;n<47;n++){
      const v=(n+.5)/47,aa=n*2.39996+j,ctr=v<.36?A.clone().lerp(M,.27+2*v):M.clone().lerp(C,(v-.36)/.64),
       radial=right.clone().multiplyScalar(cos(aa)).addScaledVector(up,sin(aa)),
       root=ctr.clone().addScaledVector(radial,W*(.02+.15*z())),
       tip=root.clone().addScaledVector(radial,W*(.41+.47*z())*(1-.55*v)).addScaledVector(axis,.057+z()*.104);
      const mid=root.clone().addScaledVector(axis,.021+.019*z()).addScaledVector(up,.012*cos(aa));
      g.tri(g.v(root,tint(shade,.72),'needle'),g.v(mid,shade,'needle',1,0),g.v(tip,tint(shade,1.14+z()*.66),'needle',.5,1))
     }
    }
   }
  }
 }
 return g.done()
}
define('pine','Cathedral pine','giant','either','either',39,['fern','sapling','needles'],function build(seed,d){return standard(seed,d,0)});
define('snag','Flicker snag','giant','dry','sun',32,['pine','bracken','ant'],function build(seed,d){return standard(seed,d,1)});
define('stump','Split heartwood','middle','either','shade',35,['moss','bracket','berry'],function build(seed,d){return standard(seed,d,2)});
define('boulder','Greenstone outcrop','middle','wet','shade',52,['fern','lichen','moss'],function build(seed,d){
 const r=rng(seed*73),g=new Geo();
 for(let j=0;j<4;j++){
  const x=j?.64*cos(j*2.39+r()):0,z=j?.55*sin(j*2.39+r()):0,s=j?.26+r()*.29:1,a=.38*r()-.19,Y=.19*s,
  rot=[a,r()*2,a],c=tint(0x65655e,.64+.59*r()),w=.54+.23*r(),l=.44+.17*r(),h=.45+r()*.18;
  if(!d&&j>1)continue;
  g.ball([x,Y,z],[s*w,s*h,s*l],c,'stone',[4,6,11,24][d],[2,3,6,13][d],rot,.212);
  if(!j||d>0)g.ball([x,Y+s*h*.48,z],[s*w*.88,s*h*.57,s*l*.85],0x68762d,'moss',[4,5,8,16][d],[2,3,5,10][d],rot,.17);
  if(d>1){
   const f=rng(seed+j*722);
   for(let i=0;i<(d===3?16:3);i++){
    const b=TAU*f(),v=.21+.6*f(),t=s*(.072+.102*f());
    const o=V(s*w*v*cos(b),s*h*(.47+.51*Math.sqrt(1-v*v)),s*l*v*sin(b)).applyEuler(new THREE.Euler(...rot)).add(V(x,Y,z));
    g.ball(o,[t,t*.46,t],tint(0x768936,.71+.47*f()),'moss',d===3?7:4,d===3?4:3,rot,.19)
   }
  }
 }
 return g.done()
})
}

{
// The understory of Thariea. Each shape consumes the same seed sequence at
// every scale. The shared leaf template stores the midrib as the v axis.
const {sin,cos,PI,pow,sqrt,abs,max,min}=Math,O=[0,0,0],gold=2.39996322973;
function at(p,a,r,h,w=0){
 return [p[0]+r*cos(a)-w*sin(a),p[1]+h,p[2]+r*sin(a)+w*cos(a)]
}
function between(p,q,t){return [p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t]}
function stem(g,path,a,w,c,k,role='leaf'){
 if(k>=3){g.tube(path,path.map((p,i)=>w*(1-.56*i/(path.length-1))),t=>tint(c,.59+.63*t),role,k);return}
 if(!k){g.tri(g.v(at(path[0],a,0,0,-1.65*w),c,role),g.v(at(path[0],a,0,0,1.65*w),c,role),g.v(path[path.length-1],c,role,.5,1));return}
 let prev;
 for(let i=0;i<path.length;i++){
  const t=i/(path.length-1),b=w*(1.32-.59*t),shade=tint(c,.67+.5*t),q=[-b,b].map(x=>g.v(at(path[i],a,0,0,x),shade,role,x<0?0:1,t));
  if(i)g.quad(prev[0],prev[1],q[1],q[0]);prev=q;
 }
}
function blade(g,p,a,l,h,w,c,n,arch=0,profile='spear',role='leaf',twist=0){
 const tip=at(p,a,l,h),petal=role==='flower',heart=profile==='heart',ripple=profile==='teeth';
 if(n===0){
  g.tri(g.v(at(p,a,0,0,-w),tint(c,.71),role),g.v(at(p,a,0,0,w),tint(c,.78),role,1,0),g.v(tip,tint(c,1.33),role,.5,1));return
 }
 const mid=g.v(p,tint(c,petal?.72:.54),role,.5,0),top=heart&&n>1?-1:g.v(tip,tint(c,1.17),role,.5,1);
 if(n===1){
  const x=g.v(at(p,a,l*.49,h*.49+arch,-w),c,role,0,.5),y=g.v(at(p,a,l*.49,h*.49+arch,w),c,role,1,.5);
  g.tri(mid,y,x);g.tri(x,y,top);return
 }
 let last;
 for(let i=1;i<n;i++){
  const t=i/n,b=sin(t*PI),s=heart?(t>.65?1.12*sqrt(max(0,1-((t-.65)/.39)**2)):1.12*sin(1.57*t/.65)**1.43):
   profile==='oval'||ripple?pow(b,.68)*(1+.24*(t-.5)):profile==='round'?pow(b,.5)*(.56+.81*t):
   profile==='grass'?pow(1-t,.62)*1.18:pow(b,.76)*(1.22-.48*t),
   w0=w*s*(ripple&&i%2?.77:1),arc=h*t+arch*b,slant=twist*(t-.35),
   off=(heart&&t>.55?-.27*l*(t-.55)/.45:0),dy=heart&&t>.55?-.27*h*(t-.55)/.45:0,
   ridge=g.v(at(p,a,l*t+off,arc+dy),tint(c,1.03+t*.49),role,.5,t),
   side=[-1,1].map(k=>g.v(at(p,a,l*t+(ripple&&i%2?-.028*l:0),arc+w0*((petal||heart?.30:-.245)+slant*k)+.034*w*sin(11*t+k*3),k*w0),tint(c,.60+t*.47+.085*k),role,(k+1)*.5,t));
  if(i===1){g.tri(mid,ridge,side[0]);g.tri(mid,side[1],ridge)}
  else {g.quad(last[0],last[1],ridge,side[0]);g.quad(last[1],last[2],side[1],ridge)}
  last=[side[0],ridge,side[1]];
 }
 if(heart){const notch=g.v(at(p,a,.80*l,.80*h-.06*w),tint(c,1.04),role,.5,.8);
  for(let j=0;j<2;j++){const lip=g.v(at(p,a,l,h+.09*w,(j?1:-1)*.43*w),tint(c,1.13),role,j,1);
   if(!j)g.quad(last[0],last[1],notch,lip);else g.quad(last[1],last[2],lip,notch)}
 }else{g.tri(last[0],last[1],top);g.tri(last[1],last[2],top)}
}
function flower(g,p,a,L,d,violet=false){
 const role='flower',c=violet?0x8261d2:0xfff8e9;
 if(!d){blade(g,at(p,a,-L,0),a,2*L,.3*L,L,c,0,0,'round',role);return}
 for(let i=0;i<5;i++){
  const b=a+i*TAU/5;
  blade(g,p,b,L*(1+.08*sin(19*b)),L*(violet?.27+.6*sin(b-a):.28+.13*cos(b*5.7)),L*(violet?.51:.4),
   violet&&i<3?0x6956b5:c,[0,0,1,6][d],-.125*L,'round',role,.34*sin(b));
 }
 if(d>=2)g.ball(at(p,a,0,.08*L),[.23*L,.22*L,.23*L],0xffbe33,role,d===3?7:4,d===3?3:2);
 if(d===3)for(let i=0;i<5;i++)g.ball(at(p,a+i*TAU/5,L*.18,L*.18),[L*.068,L*.12,L*.068],0xffe077,role,3,2)
}
// Sword ferns unroll from one crown. Bracken carries three fans on a
// longer stalk. Lower detail uses the bounding arc of each row of pinnae.
function fern(seed,d,kind){
 const g=new Geo(),r=rng(seed),small=kind===1,fork=kind===2,scale=small?.37:1,
  count=fork?5:small?8:12,a0=TAU*r(),tint0=fork?0x82943b:small?0x599144:0x588536;
 for(let f=0;f<count;f++){
  const a=a0+f*gold+.43*(r()-.5),t=f/(count-1),v=scale*(.85+.24*r()),c=tint(tint0,(.75+.52*r())*(.82+.3*t)),
   p=at(O,a,.013*v,-.006*v),b=fork?at(p,a,(.23-.16*t)*v,(.29+.17*t)*v):p,
   arc=(.145-.09*t)*v,fw=(.54-.34*t)*v,h=(.125+.5*t)*v,tip=r()-.5;
  if(fork)stem(g,[p,between(p,b,.65),b],a,.0042,c,[0,0,1,5][d]);
  for(let j=0;j<(fork?3:1);j++){
   const o=a+(j===1?-1.15:j===2?1.15:0),L=fork?(j?.255:.32)*v:fw,H=fork?(j?.08:.29)*v:h,
    wide=(fork?(j?.058:.078):.067)*v,N=fork?10:small?8:15,
    spine=u=>at(b,o,L*u*(.44+.56*u),H*u+arc*sin(2.91*u),L*.195*tip*u*u),
    width=u=>wide*pow(sin(PI*(.05+.95*u)),.64)*(fork?1.55-u:1.16-.4*u);
   if(d<2){
    let last;
    const m=d===1?(small?4:7):2;
    for(let k=0;k<=m;k++){
     const u=k/m,q=spine(u),w=k===0||k===m?0:width(u)*(d===1?(k%2?.81:.28):.61),col=tint(c,.65+.64*u),i=g.v(at(q,o,0,0,-w),col,'leaf',0,u),
       z=w?g.v(at(q,o,0,0,w),col,'leaf',1,u):i;
     if(k===1)g.tri(last[0],z,i);
     else if(k===m)g.tri(last[0],last[1],i);
     else if(k)g.quad(last[0],last[1],z,i);
     last=[i,z];
    }
    continue
   }
   const m=d===3?(small?6:N+2):small?4:6;
   stem(g,Array.from({length:m+1},(_,u)=>spine(u/m)),o,.0031*v,0x88a445,d===3?3:1);
   for(let k=0;k<N;k++)for(let side of [-1,1]){
    const u=.115+.848*(k+(side<0?.35:0))/N,pt=spine(u),w=width(u),e=spine(min(1,u+.057)),
     an=o+side*(1.32-.35*u+.09*sin(27*u+side+f)),size=(fork?.015:small?.024:.0175)*v*(1-.42*u),
     color=tint(c,.83+.34*u+.11*sin(k*2.3+side+f));
    blade(g,pt,an,w,.52*(e[1]-pt[1])-.045*w,size,color,d===3?(small?3:4):small?0:1,w*.13,'spear','leaf',.41*side);
   }
  }
 }
 if(!fork&&d>=2)for(let j=0;j<2;j++){
  const a=a0+j*PI*1.1,p=at(O,a,.026*scale,.34*scale*(.85+.18*j)),q=.037*scale,
   path=[O,at(p,a,.002,-.12*scale)],n=d===3?18:6;
  for(let k=0;k<=n;k++){const u=k/n,x=PI-u*TAU*1.25;path.push(at(p,a,q*(1+cos(x)*(1-u*.73)),q*sin(x)*(1-u*.73)))}
  stem(g,path,a,.005*scale,0xb6be56,d===3?4:1)
 }
 return g.done()
}
define('fern','Unfurling sword fern','middle','wet','shade',45,['moss','giant','sorrel'],(s,d)=>fern(s,d,0));
define('shield','Little shield fern','floor','wet','shade',55,['moss','liverwort'],(s,d)=>fern(s,d,1));
define('bracken','Copperstem bracken','middle','either','either',42,['fern','berry'],(s,d)=>fern(s,d,2));
// Each pine shoot has a woody core and spiralled bundles of two needles.
// At a distance their joint envelope keeps the same spread and the pale bud.
function pine(seed,d,baby){
 const g=new Geo(),r=rng(seed),a0=r()*TAU,H=(baby?.208:1.29)*(.93+.13*r()),n=baby?7:19,
   bend=.025+.04*r(),stemAt=t=>at(O,a0,H*bend*t*t,H*t,H*.023*sin(6*t)),stemN=[1,3,6,11][d];
 stem(g,Array.from({length:stemN+1},(_,i)=>stemAt(i/stemN)),a0,H*(baby?.015:.011),0x895739,[0,3,5,7][d],'bark');
 function shoot(p,q,a,phase,c,lead=false){
  const L=H*(baby?.165:.064),u=between(p,q,.62),len=lead?1.2:1;
  if(d<2){
   const m=d===0||baby?1:2;
   for(let j=0;j<m;j++){
    const w=L*(baby?.72:.58),b=d===0?a:a+j*1.51,
     left=g.v(at(u,b,0,.20*L,-w),c,'needle'),right=g.v(at(u,b,0,.20*L,w),c,'needle',1,0),
     tip=g.v(at(q,a,L*.33,L*.73),tint(c,1.4),'needle',.5,1);
    if(d)g.tri(g.v(p,tint(c,.52),'needle'),right,left);
    g.tri(left,right,tip);
   }return
  }
  stem(g,[p,q],a,L*.043,0x79623b,d===3?3:0,'bark');
  const M=d===3?26:10;
  for(let j=0;j<M;j++){
   const t=(j+.5)/M,b=j*gold+phase,x=between(p,q,t),w=L*(.81+.21*cos(j*7.99))*len,
    f=lead?0:w*(.40+.27*t),h=w*(lead?.5+.52*t:.35+.25*t+.36*sin(b)),
    y=at(x,a,f,h),an=a+cos(b)*1.46,shade=tint(c,(.7+.46*t)*(.95+.22*cos(4*b)));
   for(let k=0;k<(d===3?2:1);k++){
    const o=lead?b+k*.12:an+k*.19,
     z=at(y,o,w*(lead?.88-.47*t:.70-.41*t),k*.09*w),half=L*(d===3?.046:.17);
    g.tri(g.v(at(x,o,0,0,-half),tint(shade,.59),'needle'),g.v(at(x,o,0,0,half),tint(shade,.82),'needle',1,0),g.v(z,tint(shade,1.46),'needle',.5,1))
   }
  }
  if(d===3&&lead)g.ball(q,[L*.095,L*.27,L*.095],0xb38143,'needle',6,4)
 }
 for(let j=0;j<n;j++){
  const tier=baby?j:Math.floor(j/4),t=.18+.64*tier/(baby?7:5)+.048*r(),
   a=a0+j*(baby?gold:PI/2)+tier*.87+.42*r(),l=H*(.52-.39*t)*(.73+.23*r()),
   p=stemAt(t),u=at(p,a,l*.48,H*(.031+r()*.048)),q=at(p,a,l,H*(.106+.07*r()),H*.05*(r()-.5)),
   c=tint(baby?0x538646:0x39643c,.7+r()*.45+.51*t);
  stem(g,[p,u,q],a,H*(baby?.009:.0048),0x835739,[0,1,1,4][d],'bark');
  shoot(between(p,u,.48),q,a,j,c);
  for(let s of [-1,1]){
   const an=a+s*(.67+.29*r()),o=at(u,an,l*(.29+.2*r()),H*(.04+.046*r()));
   if(d)shoot(u,o,an,j+s*.68,tint(c,.91));
  }
  if(!baby&&tier<3&&d>=2)shoot(between(p,u,.15),at(u,a+.46,.1*l,H*.066),a+.46,j+8,tint(c,.89))
 }
 shoot(stemAt(.79),stemAt(1),a0,a0,0x7e9c43,true);
 return g.done()
}
define('sapling','Five whorls of pine','middle','either','sun',43,['seedling','berry'],(s,d)=>pine(s,d,false));
define('seedling','Nurse-log pine','floor','either','either',46,['moss','giant','seedling'],(s,d)=>pine(s,d,true));
define('berry','Blue-black bilberry','middle','either','shade',41,['fern','grass','sapling'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a0=TAU*r();
 for(let k=0;k<7;k++){
  const a=a0+k*gold,L=.34-.034*k,H=.326+.043*k+.08*r(),b=at(O,a,L*.44,H*.46),q=at(O,a,L*.78,H),
   c=tint(0x668e3e,.82+.47*r());
  stem(g,[O,b,q],a,.006,0x75633b,[0,1,3,5][d],'bark');
  for(let j=0;j<4;j++){
   const an=a+(.54+.78*r())*(j%2?1:-1),p=between(b,q,j*.205),end=at(p,an,.125,.055+.11*r()),fruit=r()<.58;
   if(!d)blade(g,p,an,.16,end[1]-p[1]+.03,.064,c,0);
   else stem(g,[p,end],an,.0032,0x749137,d===3?4:0);
   for(let m=0;m<6;m++){
    const x=between(p,end,.23+m*.152),angle=an+(m%2?1:-1)*(.74+.57*r()),w=.041+.018*r(),h=.006+.024*r(),t=tint(c,.85+.28*r()+.035*m);
    if(d===1&&m%2===1)blade(g,x,angle,w,h,.032,t,0);
    if(d>=2)blade(g,x,angle,w,h,.406*w,t,d===3?7:2,.21*w,'oval','leaf',sin(k+m));
   }
   if(fruit&&d>=2){
    const x=between(p,end,.72),y=at(x,an,.009,-.026),z=at(y,an,.009,-.008);
    stem(g,[x,y],an,.0012,0x92983e,d===3?3:0);
    g.ball(y,[.0135,.012,.0135],0x3b4676,'flower',d===3?8:4,d===3?5:2);
    if(d===3)g.ball(z,[.005,.004,.005],0x212139,'flower',5,2)
   }
  }
 }
 return g.done()
});
// Paired woodland flowers, runners and leathery evergreen foliage.
function rosette(seed,d,kind){
 const g=new Geo(),r=rng(seed),a0=TAU*r(),sorrel=kind===0,straw=kind===1,winter=kind===2,violet=kind===3,
  n=[8,5,11,8][kind],c=[0x639839,0x457b39,0x386138,0x46813d][kind],L=[.030,.047,.046,.043][kind];
 for(let j=0;j<n;j++){
  const a=a0+j*gold+.26*r(),f=j/(n-1),l=(1-.83*f)*[.075,.078,.039,.05][kind],
   h=(.56+.42*f+.15*r())*[.09,.093,.056,.064][kind],p=at(O,a,l,h),
   q=at(O,a,l*.36,h*.69),w=L*(.85+.22*r()),color=tint(c,.78+.32*r()+.22*f);
  if(d)stem(g,d===3?[O,q,p]:[O,p],a,sorrel?.00082:.0014,straw?0xa07645:0x89983e,d===3?5:0);
  if(!d){blade(g,O,a,w+l,h,w*.86,color,0);continue}
  const triple=sorrel||straw;
  for(let k=0;k<(triple?3:1);k++){
   const b=a+(k===0?0:k===1?1:-1)*(sorrel?2.094:1.24),up=w*(.25*sin(b*5)+f*.39-.08),
    size=straw&&k?.81*w:w,wide=size*(sorrel?.59:straw?.395:winter?.37:.65);
   if(!violet)blade(g,p,b,size,up,wide,color,d===3?(sorrel?7:11):d===2?(triple?3:5):1,
    size*(sorrel?-.07:.18),sorrel?'heart':straw?'teeth':'oval','leaf',.54*sin(a*7+k));
   else{
    blade(g,p,b,size,up,wide,color,[0,1,4,10][d],w*.16,'teeth','leaf',.47*sin(b));
    if(d===3)for(let s of [-1,1])blade(g,p,b+s*1.29,.49*w,.28*up,w*.29,color,5,w*.066,'oval')
   }
  }
 }
 if(!winter)for(let j=0;j<2;j++){
  const a=a0+j*gold+.32,p=at(O,a,j?.034:.013,(j?.109:.132)*(violet?.86:1)),q=at(O,a,.018,p[1]*.79);
  if(d)stem(g,d===3?[O,q,p]:[O,p],a,.0011,0x879844,d===3?4:0);
  flower(g,p,a,sorrel?.013:straw?.015:.0155,d,violet);
 }
 if(winter||straw){
  const a=a0+.65,p=at(O,a,.069,straw?.046:.032),q=at(O,a,.044,.081);
  if(d)stem(g,[O,q,p],a,.0016,0x818441,d===3?4:1);
  if(d>=2)g.ball(p,[.012,straw?.016:.012,.012],straw?0xd73823:0xc43322,'flower',d===3?10:5,d===3?6:3,null,.062);
  else blade(g,at(p,a,-.013,0),a,.026,0,.014,0xc43322,1,0,'round','flower');
  if(d===3){
   for(let i=0;i<6;i++)blade(g,at(p,a,0,.014),a+TAU*i/6,.014,-.006,.0038,0x76923f,3,.002);
   if(straw)for(let j=0;j<28;j++){
    const u=1-2*(j+.5)/28;g.ball(at(p,a+j*gold,.0119*sqrt(1-u*u),u*.0159),[.00085,.0016,.00085],0xf4bc56,'flower',3,2)
   }
  }
  if(winter){
   const t=at(O,a+PI,.031,.094);if(d)stem(g,[O,t],a,.0018,0xa15d3e,d===3?5:0);
   for(let k=0;k<4;k++){
    const b=a+gold*k,p=between(O,t,.68+.098*k),q=at(p,b,.015,.007),end=at(q,b,.004,-.012);
    if(d)stem(g,[p,q,end],b,.0008,0xa95242,d===3?3:1);
    if(d>=2){
     g.ball(end,[.007,.009,.007],0xffe6d1,'flower',d===3?8:4,d===3?5:2);
     if(d===3)g.ball(at(end,b,0,-.008),[.005,.002,.005],0xe9b775,'flower',6,2)
    }else blade(g,end,b,.014,-.008,.007,0xffe6d1,0,0,'round','flower')
   }
  }
 }
 return g.done()
}
define('sorrel','Heartleaf wood sorrel','floor','wet','shade',46,['moss','giant','fern'],(s,d)=>rosette(s,d,0));
define('strawberry','Woodland strawberry','floor','either','sun',41,['grass','berry'],(s,d)=>rosette(s,d,1));
define('wintergreen','Ivory bells of wintergreen','floor','either','shade',34,['berry','moss'],(s,d)=>rosette(s,d,2));
define('violet','Dog violet','floor','either','either',37,['sorrel','grass'],(s,d)=>rosette(s,d,3));
function grasses(seed,d,rush){
 const g=new Geo(),r=rng(seed),a0=TAU*r(),H=rush?.40:.285,n=rush?38:42;
 for(let j=0;j<n;j++){
  const a=a0+j*gold,t=(j+.5)/n,p=at(O,a,H*.056,-H*.015),L=H*(.088+.48*t)*(.73+.34*r()),
   h=H*(.81-.74*t)*(.72+.33*r()),w=H*(.0061+.005*r()),c=tint(rush?0x66813c:0x85923d,.65+.58*r()),
   arc=H*(.047+.199*t);
  if(!d&&j%4)continue;
  blade(g,p,a,L,h,w*[4.9,2.5,1.5,1][d],c,[0,0,2,6][d],arc,'grass','leaf',.93*sin(a));
 }
 for(let k=0;k<6;k++){
  const a=a0+k*gold+.23,L=H*(.15+.18*r()),h=H*(.77+.25*r()),p=at(O,a,L,h),b=at(O,a,L*.55,h*.81);
  stem(g,d===3?[O,at(O,a,L*.2,h*.51),b,p]:[O,p],a,rush?.00155:.00082,0xaca24e,d===3?4:0);
  if(d<2){blade(g,b,a,.41*L,h*.22,H*.048,0x997139,0,0,'round','flower');continue}
  for(let j=0;j<(rush?7:10);j++){
   const an=j*gold+a,t=j/10,x=between(b,p,t),y=at(x,an,H*(rush?.028:.084)*(1.1-.54*t),H*(rush?.025:.066));
   stem(g,[x,y],an,H*.0016,0xa08c46,0);
   if(rush&&d===3)g.ball(y,[.003,.005,.003],j%2?0x774429:0x92592e,'flower',4,2,[.6,an,.36]);
   else blade(g,y,an,H*.018,H*.029,H*.009,rush?0x926239:0xd7be78,d===3?2:0,0,'round','flower')
  }
 }
 return g.done()
}
define('grass','Wavy hair-grass','floor','dry','either',53,['berry','bracken'],(s,d)=>grasses(s,d,false));
define('rush','Chestnut wood-rush','floor','wet','either',32,['fern','liverwort'],(s,d)=>grasses(s,d,true));
define('club','Creeping clubmoss','floor','wet','shade',42,['fern','moss'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a0=TAU*r();
 for(let j=0;j<8;j++){
  const a=a0+j*gold,L=.04+.09*r(),H=.058+.059*r(),p=at(O,a,L*.61,.018),q=at(O,a,L,H),
   c=tint(0x679037,.75+.45*r());
  if(!d)blade(g,O,a,L,H,.019,c,0);
  else stem(g,[O,p,q],a,.002,0x80983b,d===3?4:1);
  if(d>=2)for(let k=0;k<2;k++){
   const b=a+1.24*k,x=k?between(p,q,.36):p,y=k?at(x,b,.028,H*.38):q;
   if(k)stem(g,[x,y],b,.0017,0x74923c,d===3?3:0);
   const N=d===3?(k?28:48):k?10:15;
   for(let i=0;i<N;i++){
    const u=i/N,an=b+i*gold,root=between(x,y,u);
    blade(g,root,an,.011*(1-.41*u),.008+.007*u,d===3?.0029:.0059,tint(c,.84+.63*u),0)
   }
  }
  if(d===1)blade(g,p,a,.38*L,H-.01,.016,c,1);
  if(j%3===0){
   const end=at(q,a,.009,.056);
   stem(g,[q,end],a,.0013,0x99a347,d===3?3:0);
   const tip=between(q,end,.63);
   if(d===3)g.tube([tip,between(q,end,.86),end],[.003,.004,.001],0xc7aa43,'flower',6);
   else blade(g,tip,a,.004,.022,.005,0xbca044,0,0,'oval','flower')
  }
 }
 return g.done()
});
// The world at fingertip scale. The tallest parts of the moss cushion
// are thin capsule stalks. Each sterile tuft is only a few mm high.
define('moss','Velvet cushion moss','tiny','wet','shade',81,['giant','fern','liverwort'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a0=r()*TAU,role='moss',col=tint(0x648833,.76+.47*r());
 if(d<=1)g.ball([0,.003,0],[.021,.010,.019+.002*sin(a0)],col,role,d===0?4:7,d===0?2:3,[0,a0,0],.14);
 else for(let j=0;j<4;j++){
  const a=a0+PI*.5*j;
  g.ball(at(O,a,.008,.003),[.0125,.0072,.012],tint(col,.78+.058*j),role,d===3?7:4,d===3?4:2,null,.17)
 }
 if(d>=2)for(let i=0;i<61;i++){
  const a=a0+i*gold,t=sqrt(i/61),p=at(O,a,.019*t,.0095-.005*t*t),H=.0026+.0032*r(),c=tint(col,.57+.97*r());
  if(d===2&&i%2===1)continue;
  for(let j=0;j<(d===3?7:2);j++){
   const b=a+gold*j;blade(g,p,b,.0028*(1-.127*j),H*(.54+.083*j),d===3?.00066:.00175,tint(c,.87+.099*j),0,0,'spear',role)
  }
 }
 for(let j=0;j<4;j++){
  const a=a0+j*gold,p=at(O,a,.011,.008),q=at(p,a,.002,.009+.004*r()),e=at(q,a,.0018,.001);
  if(d){
   stem(g,[p,q],a,.00016,0xa16a34,d===3?3:0,role);
   if(d===3)g.tube([q,e,at(e,a,.0012,-.00025)],[.00034,.00083,.00015],0xc49539,role,5);
   else blade(g,q,a,.003,.001,.00085,0xbb8a36,0,0,'round',role)
  }
 }
 return g.done()
});
define('liverwort','Rain-cup liverwort','tiny','wet','shade',68,['moss','rush'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a0=r()*TAU;
 for(let i=0;i<7;i++){
  const a=a0+i*gold+.25*r(),H=.002+.005*r(),c=tint(0x50842f,.77+.38*r()),
   x=at(O,a,.009,H*.61),L=.010+.004*r();
  if(d<=1)blade(g,O,a,L+.01,H,.008,c,d,0,'oval','moss');
  else{
   blade(g,O,a,.013,H*.75,.005,c,d===3?4:2,.002,'round','moss');
   for(let s of [-1,1])blade(g,x,a+s*.43,L,H*.45,.0056,c,d===3?6:2,-.0007,'heart','moss',s*.59);
   if(i%3===0&&d===3){
    const q=at(x,a,.004,H*.21),t=at(q,a,0,.0029);
    g.tube([q,t],[.00088,.0025],0x9fba4c,'moss',9);
    for(let m=0;m<3;m++)g.ball(at(t,TAU*m/3,.00085,-.00049),[.00055,.00061,.00055],0x92ad3a,'moss',4,2)
   }
  }
 }
 return g.done()
});
define('sprout','Woodland cotyledons','tiny','either','either',42,['giant','moss'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a=TAU*r(),h=.019+.006*r(),p=at(O,a,.003,h),q=at(O,a,-.001,h*.58);
 stem(g,d>=2?[O,q,p]:[O,p],a,.00076,0xa8b149,[0,1,3,7][d]);
 for(let i=0;i<4;i++){
  const young=i>1,b=a+i*PI+(young?1.49:0),L=young?.007:.018;
  blade(g,p,b,L,young?.011:.003,.38*L,young?0x9abd46:0x76a638,[0,1,4,12][d],.23*L,young?'teeth':'round','leaf',.52*cos(b))
 }
 if(d===3){
  const x=at(p,a,.011,.0062);
  g.ball(x,[.0019,.0016,.0019],0xb9e1c8,'water',8,5);
  g.ball(at(x,a,.0005,.0013),[.00054,.00043,.00053],0xfbfff8,'water',5,3)
 }
 return g.done()
});
}

{
define('kit','Sleeping fox cub','floor','dry','shade',14,['giant','needles','barkflake'],function build(seed,d){
 const r=rng(seed^501),g=new Geo(),belly=0xf2d5ae,coal=0x291a1c,c=tint(0xce642a,.8+.46*r()),ears=.05+r()*.19,roll=r()*.31-.11;
 const {cos,sin}=Math;
 function f(x,y,z){return V(x*cos(roll)-y*sin(roll)-.087,y*cos(roll)+x*sin(roll)+.121,z+.056)}
 const n=[4,7,13,26][d],m=[2,4,8,16][d],face=(x,y,z,b,col,ang=0,s=1)=>g.ball(f(x,y,z),b,col,'creature',Math.max(4,n*s|0),Math.max(2,m*s|0),[0,0,ang+roll],.021);
 g.ball([.021,.089,-.034],[.181,.098,.12],c,'creature',n,m,[0,-.17,.02],.047);
 if(d)g.ball([.105,.092,.004],[.092,.083,.098],tint(c,.91),'creature',n,m,[.1,.23,.013],.04);
 // A brush tucked under the chin
 const P=[[.13,.083,-.092],[.173,.058,-.048],[.193,.06,.046],[.149,.064,.108],[.086,.062,.129],[.026,.049,.13],[-.055,.043,.128],[-.123,.036,.12],[-.183,.023,.087]],W=[.026,.043,.048,.057,.062,.055,.04,.032,.004];
 let M=d>=2?P:d?[P[0],P[2],P[4],P[6],P[8]]:[P[0],P[2],P[4],P[8]];
 g.tube(M,d>=2?W:d?[.028,.05,.056,.041,.004]:[.03,.05,.065,.01],(t,a)=>tint(t>=.74?belly:c,.91+.09*cos(a*24)+.13*sin(2*t)),'creature',[3,4,9,20][d],d>1);
 face(0,0,0,[.084,.076,.076],c);
 for(let s of [-1,1]){
  let tip=f(s*(.052+ears*.081),.119+.016*r(),-.024);
  const tri=(A,B,C,col)=>g.tri(g.v(A,col,'creature'),g.v(B,col,'creature'),g.v(C,col,'creature'));
  const A=f(s*.018,.049,.011),B=f(s*.086,.026,.012),C=f(s*.056,.04,-.057);
  tri(A,B,tip,coal);tri(A,tip,C,c);tri(C,tip,B,coal);
  if(!d)continue;
  tri(f(s*.026,.056,.014),f(s*.079,.032,.014),tip.clone().lerp(f(s*.05,.044,.024),.16),0xbe775b);
  face(s*.044,-.011,.042,[.043,.027,.025],belly,s*.33,.69);
  const eyelid=[f(s*.019,.013,.073),f(s*.03,.008,.071),f(s*.042,.009,.065),f(s*.055,.017,.055)];
  g.tube(eyelid,[.0009,.0025,.0021,.0004],coal,'creature',d+2);
  if(d>=2){
   face(s*.03,.026,.065,[.013,.005,.005],0xf4bb7d,-s*.16,.39);
   for(let j=0;j<5;j++)g.tube([f(s*.012,-.022,.087),f(s*(.039+j*.004),-.019-j*.0028,.095),f(s*(.068+r()*.038),-.001-j*.008,.109+r()*.01)],[.00042,.00029,.00003],belly,'creature',3);
  }
 }
 face(0,-.015,.066,[.034,.026,.031],belly,0,.79);
 if(d)face(0,-.01,.079,[.023,.023,.023],c,0,.61);
 face(0,-.019,.1,[.014,.009,.008],coal,0,.52);
 if(d>=2)for(let i=0;i<(d===2?100:1970);i++){
  let b=TAU*r(),t=r(),p,dir,normal,col;
  if(i%2===0){
   let j=Math.floor(2+t*6),q=xyz(P[j]),w=W[j]*(1-t*6%1)+W[j+1]*(t*6%1);
   q.lerp(xyz(P[j+1]),t*6%1);dir=xyz(P[j+1]).sub(xyz(P[j])).normalize();
   normal=V(0,1,0).applyAxisAngle(dir,b);p=q.addScaledVector(normal,w*.94);
   col=t>.59+r()*.162?belly:c;
  }else{
   let h=Math.acos(2*t-1);normal=V(cos(b)*sin(h),cos(h),sin(b)*sin(h));
   dir=V(Math.sign(normal.x)*.36,-.86,-.68);p=f(normal.x*.081,normal.y*.074,normal.z*.074);
   if(normal.z>.48&&normal.y<.32)continue;col=c
  }
  const a=tint(col,.82+.46*r());
  g.tri(g.v(p,a,'creature'),g.v(p.clone().addScaledVector(normal.clone().cross(dir),.0015),a,'creature'),g.v(p.clone().addScaledVector(dir,.004+r()*.009).addScaledVector(normal,.004),tint(a,1.21),'creature'))
 }
 return g.done()
})
define('velvet','Feather-moss bank','floor','wet','shade',67,['giant','sorrel','liverwort'],function build(seed,d){
 const r=rng(seed^5073),g=new Geo(),K=.152+.019*r(),C=tint(r()<.5?0x839131:0x78862c,.75+.47*r());
 for(let j=0;j<13;j++){
  let a=2.4*j+r()*.29,s=j?(.036+r()*.045):K,t=j?.048+r()*.087:0,y=j?.008+r()*.016:0;
  let p=V(Math.cos(a)*t,y,Math.sin(a)*t*.73);
  if(d===0&&j||d===1&&j>3)continue;
  g.ball(p,[s,s*(j?.51:.34),s*(j?.84:.8+.07*Math.sin(seed))],tint(C,.72+r()*.42),'moss',j?[3,3,4,5][d]:[4,6,8,11][d],j?[2,2,2,3][d]:[2,3,4,5][d],null,.19)
 }
 if(d===3)for(let j=0;j<150;j++){
  let a=TAU*r(),u=r(),x=Math.cos(a)*.149*u,z=Math.sin(a)*.123*u,y=.05*Math.sqrt(1-u*u);
  let c=tint(C,1+r()*.83);
  g.tri(g.v([x-.002,y-.013,z],C,'moss'),g.v([x+.002,y-.013,z+.002],C,'moss'),g.v([x-.008+r()*.016,y+.004+.013*r(),z+.007],c,'moss'))
 }
 return g.done()
})
}
{
define('tuft','Woodland sedge','floor','either','shade',49,['pine','velvet','needles'],function build(seed,d){
 let r=rng(seed*39),g=new Geo(),p=r()*TAU,h=.07+.115*r(),w=r()*.11+.061,C=tint(r()<.22?0x9f863f:0x71813a,.62+r()*.67);
 for(let j=0;j<[3,6,14,37][d];j++){
  const a=j*2.39+p+r()*.43,s=Math.sin(a),c=Math.cos(a),u=r(),v=.008+r()*.031,
  X=r()*.056-.028,Z=r()*.056-.028,H=h*(.44+r()*.68)*(1.28-.62*u),W=w*(.39+.86*u),
  A=tint(C,.53+1.07*r()),B=tint(0xa8b553,.48+r()*.78),b=[.035,.018,.008,.004][d]*(.58+r()*.87),
  point=(t,m,y,C)=>g.v([X+s*t+c*m*b,y,Z+c*t-s*m*b],C,'leaf',.5+m*.5,t/W);
  let i=point(0,-1,-.008,tint(A,.32)),j1=point(0,1,-.008,tint(A,.32)),tip=point(W,0,H*(1.13-.49*u),B);
  if(d<2)g.tri(i,j1,tip);else{
   let k=point(W*.34,-.95,.79*H,A),l=point(W*.34,.95,.79*H,A);
   g.quad(i,j1,l,k);g.tri(k,l,tip)
  }
 }
 return g.done()
})
}
{
define('woodlouse','Slate woodlouse','tiny','wet','shade',74,['barkflake','giant','liverwort'],function build(seed,d){
 const r=rng(seed*165),g=new Geo(),k='creature',c=tint(0x51535a,.67+r()*.56),W=.0031+.00068*r(),bend=.00128*(r()-.5),roll=.0013*r(),L=.0067+.0015*r(),amber=0xcbb48d;
 function pt(t,j,h){return [L*t,.00094+h+roll*(1-t*t),j+bend*t*t]}
 if(!d){g.ball([0,.001+roll,bend*.4],[L,.0022,W],c,k,5,2,[0,bend*179,0],.12);return g.done()}
 const n=[0,4,9,13][d],m=[0,3,5,12][d];
 for(let i=0;i<n;i++){
  const x=-1+2*(i+.5)/n,w=W*Math.sqrt(1-x*x*.85);
  let prev;
  for(let a=0;a<=[0,1,2,4][d];a++){
   const t=a/[0,1,2,4][d],p=[];
   for(let b=0;b<=m;b++){
    const rad=Math.PI*b/m,edge=Math.sin(rad),u=x+(t-.5)*2.28/n-(1-edge)*.059;
    const C=tint(c,(.35+.72*edge)*(a===0?.53:1)+.38*t);
    p.push(g.v(pt(u,w*Math.cos(rad),w*.68*edge+.00035*Math.sin(t*Math.PI)),C,k,b/m,t))
   }
   if(prev)for(let b=0;b<m;b++)g.quad(prev[b],prev[b+1],p[b+1],p[b]);prev=p;
  }
  if(d===3&&i>0&&i<12)for(let s of [-1,1]){
   g.ball(pt(x,s*w*.59,w*.55+.00033),[.000105,.000087,.00013],tint(amber,.53+r()*.59),k,4,2);
  }
 }
 for(let s of [-1,1]){
  const end=pt(1.29+s*.089,s*(.002+r()*.002),.0002);
  if(d>1){
   g.tube([pt(.89,s*.0011,.00046),pt(1.14,s*.0016,.0012),end],[.00019,.00012,.000041],amber,k,3);
   g.ball(pt(.84,s*W*.52,.0013),[.00033,.00031,.00032],0x161218,k,d+2,d);
   if(d===3)for(let j=0;j<7;j++){
    let x=-.49+j*.183;g.tube([pt(x,s*W*.69,-.00038),pt(x-.086,s*W*1.029,-.00061),pt(x-.11,s*W*1.09,-.0018)],[.00019,.00014,.000054],tint(amber,.69),k,3)
   }
  }
 }
 return g.done()
})
}

{
// The nursery log • deadwood, fruiting bodies and forest-floor finds.
// Profiles wind from beneath the foot out to the lip and in to the crown.
const {sin,cos,sqrt,abs,pow,max,min,PI}=Math, change=(a,b,t)=>new THREE.Color(a).lerp(new THREE.Color(b),t);
function spin(g,n,rows,role,at){
 let prev=null;
 for(let i=0;i<rows.length;i++){
   const row=[];
   for(let j=0;j<n;j++){
     const q=at(rows[i],j*TAU/n,j,i);
     row.push(g.v(q[0],q[1],role,j/n,i/(rows.length-1)));
   }
   if(prev)for(let j=0;j<n;j++){let k=(j+1)%n;g.quad(prev[j],prev[k],row[k],row[j])}
   prev=row
 }
}
function blade(g,a,b,c,col,role){
 g.tri(g.v(a,col,role,.5,0),g.v(b,col,role,0,1),g.v(c,col,role,1,1))
}
define('bracket','Copper-edged brackets','floor','wet','shade',90,['giant','moss','lichen'],function build(seed,d){
 const g=new Geo(),r=rng(seed),n=[3,5,10,25][d],role='fungus';
 const sections=[
  [[.002,.15,0x773d25],[1,.03,0xd59d63]],
  [[.002,.15,0x773d25],[.78,.08,0xa26039],[1,.03,0xffd89b]],
  [[.002,.15,0x603f26],[.48,.14,0xaa7345],[.78,.09,0x8f4020],[1,.03,0xfed290],[.03,-.03,0xb58c5f]],
  [[.002,.15,0x543520],[.24,.145,0x94623c],[.4,.15,0x624026],[.52,.13,0xb67942],[.62,.122,0x60311e],[.71,.105,0x924221],[.78,.1,0xd57b32],[.86,.074,0x9f4623],[.92,.058,0xe0974a],[.97,.047,0xffdfa1],[1,.026,0xffe8bc],[.985,-.01,0xe1bd89],[.46,-.075,0xbe945b],[.004,-.09,0x87573a]]
 ][d];
 for(let f=0;f<3;f++){
   const p=TAU*r(),x0=[-.047,.042,-.026][f]+.019*(r()-.5),y0=[.021,.079,.126][f],
     w=[.092,.107,.082][f]*(.92+.16*r()),len=w*(1.13+.27*r()),tilt=.2*(r()-.5),warm=.75+.4*r();
   let prev=null;
   for(let [t,y,c] of sections){
     let row=[];
     for(let j=0;j<=n;j++){
       const a=(j/n-.5)*3.47,swirl=sin(6*a+p)+.67*sin(11*a-p)+.36*cos(18*a+p),u=t*(1+.056*swirl+.036*sin(3*a+p)),
       z=u*cos(a),x=u*sin(a),h=y+.034*sin(p+t*23)*t+.042*t*swirl+tilt*x+.05*pow(x,2);
       row.push(g.v([x0+w*x,y0+w*h,len*z-.002],tint(c,warm*(1+.083*swirl)*(.66+.34*max(0,z))),role,x,z));
     }
     if(prev)for(let j=0;j<n;j++)g.quad(prev[j],row[j],row[j+1],prev[j+1]);
     prev=row
   }
 }
 return g.done()
});
define('chanterelle','Golden chanterelles','floor','wet','shade',39,['fern','sorrel','stone'],function build(seed,d){
 const g=new Geo(),r=rng(seed);
 for(let f=0;f<3;f++){
   const a=f*2.23+.41*r(),x=f===0?0:.066*sin(a),z=f===0?0:.066*cos(a),p=TAU*r(),h=[.135,.096,.078][f]*(.91+.17*r()),w=h*(.348+.095*r()),k=.78+.28*r(),
     n=[3,5,11,26][d],lean=.13*(r()-.5),role='fungus';
   const rim=0xffbe51,gold=0xe78b18,pale=0xffdb80;
   const rows=[
     [[.21,0,pale],[1,.94,rim],[.01,.8,gold]],
     [[.21,0,pale],[.23,.52,pale],[1,.96,rim],[.01,.75,gold]],
     [[.24,0,pale],[.177,.42,pale],[.39,.67,0xffaa24],[1,.94,rim],[.67,.94,gold],[.009,.73,0xb85712]],
     [[.185,-.025,0xaa5e22],[.23,.09,pale],[.165,.35,pale],[.215,.52,0xffc558],[.295,.59,0xed9314],[.45,.7,rim],[.72,.82,0xffaf27],[.966,.9,0xffc344],[1,.96,0xffda67],[.926,.982,0xffb018],[.64,.95,gold],[.38,.86,0xdf7e12],[.19,.77,0xbd5410],[.001,.743,0x9d460b]]
   ][d];
   spin(g,n,rows,role,([t,v,c],u,j,i)=>{
     const wave=.135*sin(4*u+p)+.083*sin(6*u-2*p)+.049*cos(11*u+p),fold=i>=3&&i<=7&&d===3?(j%2?.969:1.033):1,
       m=w*t*(1+v*wave)*fold,dx=sin(a)*v*.18+(v*v-.43*v)*lean;
     return [[x+m*sin(u)+dx*h,h*(v+.47*t*t*wave)+.004*cos(p+u)*v,z+m*cos(u)+cos(a)*v*.18*h],
      tint(c,k*(fold<1?.7:fold>1?1.23:1.)*(.98+.08*sin(3*u+p)))]
   })
 }
 return g.done()
});
define('toadstool','Scarlet fly agaric','floor','wet','shade',32,['moss','giant','sorrel'],function build(seed,d){
 const g=new Geo(),r=rng(seed),h=.106+.03*r(),w=.061+.019*r(),p=TAU*r(),lx=(r()-.5)*.026,phase=.75+.27*r(),
   rose=tint(0xbb361e,phase),white=0xeadbb7,n=[4,7,13,32][d],role='fungus';
 function cap(u,t,v){
    let R=w*t*(1+.039*sin(4*u+p)+.02*cos(7*u-p));
    return [lx+R*sin(u),h+w*(v+.041*t*sin(u+p)+.025*t*t*sin(5*u+p)),R*cos(u)]
 }
 spin(g,n,[
  [[.26,0,white],[.182,1,white]],
  [[.212,-.02,white],[.26,.14,white],[.12,.75,white],[.205,1,white]],
  [[.26,0,white],[.29,.112,white],[.15,.36,white],[.119,.68,white],[.36,.659,white],[.17,.802,white],[.18,1,0xb8a17d]],
  [[.185,-.022,0x977649],[.295,.08,0xcaa97e],[.275,.16,white],[.164,.26,0xd2ac7f],[.153,.49,white],[.139,.704,0xb49873],[.36,.64,white],[.32,.707,0xfdf0d1],[.162,.786,white],[.144,1,0xb69272]]
 ][d],role,([t,v,c],u,j,i)=>{
  const frill=t>=.31,fac=1+.054*sin(p+u*5)+(frill?.137*sin(u*11):.01);
  return [[w*t*sin(u)*fac+lx*v*v,v*h+(frill?.003*sin(5*u+p):0),w*t*cos(u)*fac],tint(c,.89+.16*sin(u*5+p))]
 });
 spin(g,n,[
  [[.02,0,white],[1,.08,rose],[.005,.62,rose]],
  [[.1,0,white],[1,.04,0xf3aa67],[.72,.47,rose],[.01,.64,rose]],
  [[.04,-.037,0xb88a68],[.91,.01,white],[1,.06,0xef783b],[.84,.374,rose],[.56,.56,rose],[.005,.65,0x981d10]],
  [[.082,-.031,0x9c7764],[.33,-.08,0xe2c69e],[.916,.02,white],[.981,.035,0xfde4ae],[1,.084,0xef8546],[.965,.185,0xdc5024],[.84,.37,rose],[.665,.493,rose],[.45,.593,0xa32216],[.225,.635,0xae2718],[.001,.65,0x9f2312]]
 ][d],role,([t,v,c],u,j,i)=>[cap(u,t,v),tint(c,(i<3&&d===3&&j%2?.68:1)*(.985+.115*sin(u*6+p)))]);
 for(let i=0;i<[0,0,9,37][d];i++){
    const t=.07+.822*sqrt(r()),u=TAU*r(),v=.65-.19*t*t-.207*t*t*t-.126*t**5;
    const C=cap(u,t,v),s=w*(.019+r()*.041);
    if(d===3){
      const yaw=u,ang=Math.atan(.38*t+.621*t*t+.63*t**4);
      g.ball(C,[s,s*.48,s*.77],0xfce6c3,role,5,3,new THREE.Quaternion().setFromEuler(new THREE.Euler(ang,yaw,0,'YXZ')),.12);
    }else g.ball(C,[s,s*.5,s],0xfce6c3,role,3,2)
 }
 return g.done()
});
define('twig','Wind-snapped pine fork','floor','either','either',48,['needles','cone','barkflake'],function build(seed,d){
 const g=new Geo(),r=rng(seed),p=.032*(r()-.5),k=.084+.051*r(),y0=.014,A=[-.218,y0,.017],B=[-.12,.012,p],C=[-.049,.016,0],D=[.052,.011,-.023],E=[.144,.017,p-.027],F=[.213,.01,p-.052],H=[.043,.01,k*.62],J=[.112,.009,k],L=[-.041,.048,-.036];
 const limbs=[[[A,B,C,D,E,F],[.016,.013,.011,.008,.006,.002]],[[C,H,J],[.009,.005,.002]],[[C,L],[.007,.003]],[[E,[.204,.031,.019]],[.004,.002]],[[H,[.083,.016,k+.018]],[.004,.001]],[[B,[-.08,.044,p-.019]],[.004,.003]]];
 for(let i=0;i<[2,3,6,6][d];i++){
  let [path,rr]=limbs[i],n=[3,4,6,10][d];
  if(d<2&&i===0){path=[A,C,F];rr=[.015,.01,.003]}
  if(!d&&i===1){path=[C,J];rr=[.009,.002]}
  g.tube(path,rr,(t,u)=>tint(0x68412a,.78+.35*sin(u*TAU*3+t+i)+.23*t),'bark',n,d===3);
  if(d>=2){
   let idx=i===0?0:path.length-1,dir=V(...path[idx]).sub(V(...path[i?idx-1:1])).normalize(),base=V(...path[idx]);
   g.tube([base,base.clone().addScaledVector(dir,.0027)],[rr[idx]*.86,rr[idx]*.78],0xb78a59,'wood',n,true);
   if(d===3&&i===0)for(let t=0;t<6;t++){
     const a=t*TAU/6,b=base.clone().add(V(0,.009*cos(a),.009*sin(a)));
     g.tube([b,b.clone().addScaledVector(dir,.005+.012*r())],[.004,.00008],0xd5ad71,'wood',4);
   }
  }
  if(d===3)for(let t=0;t<path.length-1;t++){
    let u=V(...path[t]),v=V(...path[t+1]),a=v.clone().sub(u).normalize(),b=a.clone().cross(V(0,1,0)).normalize(),c=b.clone().cross(a);
    for(let j=0;j<8;j++){
      let theta=TAU*r(),frac=r()*.76,len=.24*r()+.1,width=.3*r()+.09,
      point=(q,y,k)=>u.clone().lerp(v,q).addScaledVector(b,k*cos(y)*(rr[t]*(1-q)+rr[t+1]*q)).addScaledVector(c,k*sin(y)*(rr[t]*(1-q)+rr[t+1]*q));
      const m=[point(frac,theta-width,.93),point(frac+.02,theta+width,.97),point(frac+len,theta+.1,1.04),point(frac+len*.4,theta,1.17)];
      let T=j%3===0?0xad8060:0x845239;
      for(let h=0;h<3;h++)blade(g,m[h],m[(h+1)%3],m[3],tint(T,.72+.24*h),'bark');
    }
  }
 }
 return g.done()
});
define('barkflake','Peeling cinnamon bark','floor','either','shade',50,['giant','cone','lichen'],function build(seed,d){
 const g=new Geo(),r=rng(seed),phase=TAU*r(),length=.16+.046*r(),width=.062+.037*r();
 function at(t,v,y){
  const fac=(1-.43*(2*t-1)**4)*(.94+.093*sin(16*t+phase)+.038*cos(34*t));
  return [length*(t-.5+.05*sin(v*5+phase)*(.73-2*t*(1-t))),.004+width*(v*v*.32+.03*sin(t*8+phase))+.008*t*t+y,width*(v*fac+.075*sin(4*t+phase))]
 }
 let m=[2,4,8,13][d],n=[2,3,4,6][d];
 function skin(h,l,u,c0,c1){
  let prev;
  for(let i=0;i<=m;i++){
   const row=[],t=l+(u-l)*i/m;
   for(let j=0;j<=n;j++){
    const v=j/n-.5,y=h>0?h+.002*sin(phase+j*2+i*.41):h;
    row.push(g.v(at(t,v,y),tint(j%2===0?c0:c1,.87+.19*sin(i*1.4+j+phase)),'bark',t,v+.5));
   }
   if(prev)for(let j=0;j<n;j++)g.quad(prev[j],prev[j+1],row[j+1],row[j]);
   prev=row;
  }
 }
 skin(.005,0,1,0x583726,0x774a2f);
 if(d>=2){
  skin(-.002,1,0,0xa77550,0xd9ab75);
  for(let a of [-.5,.5])for(let j=0;j<m;j++){
    let t=j/m,s=(j+1)/m;
    g.quad(...[at(t,a,-.002),at(s,a,-.002),at(s,a,.005),at(t,a,.005)].map((p,j)=>g.v(p,j<2?0xb67946:0x72402a,'bark')))
  }
  for(let t of [0,1])for(let j=0;j<n;j++){
    let v=j/n-.5,w=v+1/n;
    g.quad(...[at(t,v,-.002),at(t,w,-.002),at(t,w,.005),at(t,v,.005)].map((p,j)=>g.v(p,j<2?0xb67946:0x72402a,'bark')))
  }
 }
 if(d===3)for(let j=0;j<8;j++){
  let t=0,v=(j+.5)/8-.5;
  while(t<.96){
   const end=min(1,t+.09+.22*r()),c=tint(j%2===0?0x986543:0x865031,.72+r()*.46),rise=.011+.006*r(),w=.044+.026*r();
   let prev;
   for(let f of [0,.32,.79,1]){
    const row=[];
    for(let b of [-1,0,1]){
      let p=t+(end-t)*f;
      row.push(g.v(at(p,v+.016*sin(18*p+j)+w*b*(.49+.51*sin(f*PI)),.004+(rise-.004)*sin(2.4*f)*(1-.61*abs(b))),tint(c,.84+.19*b+.11*f),'bark',p,b));
    }
    if(prev)for(let a=0;a<2;a++)g.quad(prev[a],prev[a+1],row[a+1],row[a]);
    prev=row;
   }
   t=end+.005
  }
 }
 return g.done()
});
define('stone','Lichen-crusted granite','floor','wet','shade',54,['fern','moss','lichen'],function build(seed,d){
 let r=rng(seed),p=r()*TAU,b=r()*TAU,w=.095+.044*r(),h=.103+.064*r(),s=.72+.23*r(),g=new Geo(),c=change(0x83796a,0x565963,r());
 const at=(u,v,off=0)=>{
  let R=(.51+.52*max(0,sin(PI*(v+.024)))**.47)*(.94+.103*sin(3*u+p)+.085*sin(4*u+b+2*v)+.048*sin(8*u+4*v)+.033*cos(11*u+p+v*11))*(1-.26*v**4);
  let t=w*R+off;
  return [t*sin(u)+w*(.069*sin(6*v+p)-.08*v),h*(v+.062*cos(2*u+2*v+b)+.041*sin(5*u+p)*v-.052)+off,t*s*cos(u)]
 };
 let n=[4,7,12,22][d],ring=[ [0,.62,1],[0,.44,.84,1],[0,.24,.49,.73,.89,1],[0,.12,.22,.4,.49,.67,.76,.84,.927,1]][d],dirs=[];
 for(let u=0;u<n;u++)dirs.push((u+.13*sin(4*u/n*TAU+p))*TAU/n);
 let top=g.v([0,h,0],0x777861,'stone'),prev;
 for(let v of ring){
  let row=dirs.map(u=>{
   let f=.79+.14*sin(7*u+p+9*v)+.11*sin(4*u+b)+.36*v,t=sin(u*2+p)+cos(u*5-3*v+b)+v*2.2;
   return g.v(at(u,v),tint(change(c,0x748037,min(1,max(0,t-1.4))),f),'stone',u/TAU,v)
  });
  if(prev)for(let j=0;j<n;j++){let k=(j+1)%n;g.quad(prev[j],prev[k],row[k],row[j])}
  prev=row
 }
 for(let j=0;j<n;j++)g.tri(prev[j],prev[(j+1)%n],top);
 for(let i=0;i<[0,0,4,28][d];i++){
   let a=i%4===0?TAU*r():b+(i%3?0:2.08)+1.67*(r()-.5),t=.6+.39*r();
   if(i%3===0)t=.946+.047*r();
   let loc=at(a,t,-.001),R=w*(.081+r()*.164);
   g.ball(loc,[R,R*.55,R*.88],tint(i%3?0x637430:0x909550,.64+r()*.56),'moss',d===3?6:4,d===3?4:2,[cos(a)*.9,.1,sin(a)*-.87],.38);
 }
 return g.done()
});
// Scales follow two crossing families of spirals around a tapered woody core.
define('cone','Open pine cone','tiny','dry','either',45,['needles','moss','twig'],function build(seed,d){
 const g=new Geo(),r=rng(seed),p=TAU*r(),h=.038+.005*r(),a=.0099+.0022*r(),tilt=.002*(r()-.5),c=change(0x955530,0x845139,r());
 function at(t,u,v){return [h*(t-.5),a*1.26+v*a*sin(u)-.0029*t+tilt*(t-.5),v*a*cos(u)]}
 const radius=t=>.05+.95*max(0,sin(PI*(.08+t*.9)))**.68*(1-.235*t);
 const core=[ [0,.37,1],[0,.32,.71,1],[0,.2,.39,.6,.8,1],[0,.13,.32,.54,.72,.93,1]][d];
 spin(g,[3,5,7,8][d],core,'wood',(t,u)=>[at(t,u,radius(t)*(d===3?.53:d===2?1.02:1.29)),tint(c,d>=2?.42:.88)]);
 if(d>=2)g.tube([at(-.076,0,0),at(.16,0,0)],[.0012,.0028],0x714022,'wood',4,true);
 for(let i=0;i<[0,0,52,54][d];i++){
   const t=(i*.98/54+.008),u=i*2.399963+p,op=.96+r()*.22,col=tint(c,.75+.51*r());
   if(d===2&&i%4)continue;
   function pt(v,f,k){
    let w=radius(t),T=t+v*(.18-.075*t);
    return at(T,u+f*(d===2?.59:.468),w*(.41+.78*v*op-.091*f*f+k))
   }
   let A=g.v(pt(-.05,0,0),0x442917,'wood'),B=g.v(pt(.8,-1,0),col,'wood'),C=g.v(pt(.8,1,0),col,'wood'),D=g.v(pt(1,d===2?0:-.6,.019),0xdc9d64,'wood');
   if(d===2){g.quad(A,B,D,C);continue}
   let F=g.v(pt(.72,0,.21),0xbb7950,'wood'),H=g.v(pt(1,.6,.019),0xd7a068,'wood');
   for(let [i,j] of [[A,B],[B,D],[D,H],[H,C],[C,A]])g.tri(i,j,F);
   g.tri(B,A,C);g.quad(B,C,H,D);
   blade(g,pt(.78,-.25,.203),pt(.78,.25,.203),pt(1.013,0,.08),0x9e6136,'wood')
 }
 return g.done()
});
define('acorn','Hazel-brown acorn','tiny','either','shade',36,['sorrel','needles','cone'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,w=.0077+.0017*r(),h=.024+.0027*r(),c=change(0x986331,0xb07530,r()),k=.002*r();
 function at(t,u,v){return [h*(t-.45),w*1.04+v*w*sin(u)-k*t,v*w*cos(u)]}
 const nuts=[[0,.49],[.16,.94],[.43,1],[.72,.88],[.86,.68],[.94,.39],[.976,.11],[1.02,.03]],cup=[[-.092,.09],[-.035,.48],[.041,.83],[.127,1.046],[.245,1.11],[.329,1.082],[.349,1],[.296,.921]];
 for(let list of [nuts,cup]){
  spin(g,[3,4,7,11][d],[[0,3,7],[0,2,4,7],[0,1,3,4,6,7],[0,1,2,3,4,5,6,7]][d],'wood',(i,u)=>{
   let [t,v]=list[i];
   return [at(t,u,v),list===nuts?tint(c,.71+.41*t+.15*cos(u*5+p)):tint(i<6?0x734924:0xb28959,.84+.16*cos(6*u+p))]
  })
 }
 if(d>=2)g.tube([at(-.074,0,0),at(-.18,p,.08),at(-.225,p,.24)],[.0014,.0008,.0005],0x6d421e,'wood',4,true);
 if(d===3)for(let j=1;j<5;j++)for(let i=0;i<13;i++){
   let u=TAU*((i+j*.53)/13)+p,[t,v]=cup[j],[T,V]=cup[j+1],c=tint(0xac7a40,.71+r()*.39);
   let x=at(T+.017,u,V+.065),a=at(t,u-.25,v),b=at(t,u+.25,v),m=at((t+T)/2,u,(V+v)/2+.121);
   blade(g,a,m,x,c,'wood');blade(g,m,b,x,tint(c,.67),'wood');blade(g,a,b,m,tint(c,.85),'wood')
 }
 return g.done()
});
define('needles','Paired copper pine needles','floor','either','either',52,['giant','cone','twig'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,role='needle';
 for(let j=0;j<[4,6,12,19][d];j++){
   let a=j*2.39996+p,r0=.169*sqrt(j<5?.66+.34*r():.01+.99*r()),x=sin(a)*r0,z=cos(a)*r0,t=TAU*r(),h=.001+r()*.005,len=.046+.057*r(),
       col=change(0x82502d,0xd29a57,r()),w=[.005,.0025,.00145,.00101][d];
   for(let k=0;k<2;k++){
    let u=t+(.11+.18*r())*(k?1:-1),curve=r()-.5,bent=.0028*r(),l=(.86+.17*r())*len;
    function at(f,q,ridge=0){
      const y=curve*f*f*l*.38+w*q;
      return [x+f*l*sin(u)+y*cos(u),h+f*bent+.0017*sin(3*f)+ridge,z+f*l*cos(u)-y*sin(u)]
    }
    if(!d&&k)continue;
    let A=g.v(at(0,0),0x6a4329,role,0,0),B=g.v(at(.42,-1),col,role,0,.42),C=g.v(at(.42,1),tint(col,.79),role,1,.42),D=g.v(at(1,0),0xbd8a48,role,1,1);
    if(d<2)g.tri(A,C,g.v(at(1,-.65),col,role,1,1));
    else if(d===2)g.quad(A,C,D,B);
    else {
     let M=g.v(at(.42,0,.00049),tint(col,1.68),role,.5,.42);
     g.tri(A,C,M);g.tri(A,M,B);g.tri(B,M,D);g.tri(M,C,D);
    }
   }
 }
 return g.done()
});
define('lichen','Pixie cups','tiny','wet','shade',68,['stone','moss','giant'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=TAU*r(),role='moss',buds=rng(seed+371);
 for(let i=0;i<[3,5,7,7][d];i++){
   let t=i*2.399963+p,s=sqrt(([0,5,6,1,3,2,4][i])/7)*.016,w=.0024+r()*.0024,h=.009+.014*r(),Y=change(0x88a66c,0xc3cfa8,r()),f=.001+.004*r();
   spin(g,[3,3,4,6][d],[[[.32,0],[1,1]],[[.29,0],[.38,.74],[1,1]],[[.27,0],[.33,.78],[1,1],[.002,.77]],[[.37,0],[.21,.41],[.31,.71],[.69,.83],[1,1],[.86,.992],[.56,.875],[.008,.788]]][d],role,([v,k],u)=>{
    let a=v*w*(1+.16*cos(3*u+t));
    return [[sin(t)*(s+f*k)+a*sin(u),k*h+a*.13*sin(u*3+p),cos(t)*(s+f*k)+a*cos(u)],tint(Y,k===1?1.22:v<.1?.39:.88)]
   });
   if(d===3){
    for(let j=0;j<6;j++){
      let a=j*2.4+t,x=s*sin(t),z=s*cos(t),u=.004+buds()*.004,y=.0004+.0026*buds();
      const A=[x,0,z],B=[x+u*.66*sin(a+.56),y,z+u*.66*cos(a+.56)],C=[x+u*.74*sin(a-.42),y*.76,z+u*.74*cos(a-.42)],D=[x+u*sin(a),y*.86,z+u*cos(a)];
      blade(g,A,B,D,tint(Y,.77),role);blade(g,A,D,C,tint(Y,.56),role)
    }
    if(i%2===0)g.ball([sin(t)*(s+f+w),h,cos(t)*(s+f+w)],[.00087,.00074,.00087],0xb44b2e,role,4,2)
   }
 }
 return g.done()
});
define('dew','Beaded dew','tiny','wet','either',72,['moss','fern','sorrel'],function build(seed,d){
 const g=new Geo(),r=rng(seed),a=.0026+.0007*r(),p=r()*TAU;
 for(let i=0;i<(d===3?3:1);i++){
   let x=i===0?0:a*1.23*sin(p+1.7*i),z=i===0?0:a*1.23*cos(p+1.7*i),b=a*[1,.245,.119][i],s=.79+.21*r();
   const rows=[[.43,0,0x404d28],[.67,.09,0xdad27d],[.94,.5,0x5c7761],[1,.83,0x294340],[.96,1.06,0x519288],[.77,1.36,0xa7d3c9],[.44,1.63,0xd7eee1],[.002,1.73,0xacc7b3]];
   spin(g,i?6:[3,4,7,14][d],[[0,3,7],[0,3,5,7],[0,2,4,6,7],[0,1,2,3,4,5,6,7]][i?2:d],'water',(n,u)=>{
    let [t,v,c]=rows[n];
    return [[x+sin(u)*t*b,s*b*v,z+cos(u)*t*b],tint(c,.88+.32*cos(3*u+p))]
   });
   if(d===3){
    g.ball([x-b*.42,b*s*1.49,z+b*.47],[.16*b,.104*b,.16*b],0xffffff,'water',6,3);
    g.ball([x-b*.129,b*s*1.47,z+b*.654],[.065*b,.062*b,.069*b],0xe9ffff,'water',4,2)
   }
 }
 return g.done()
});
define('resin','Golden resin tears','tiny','dry','sun',90,['giant','ant','beetle'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,role='wood';
 for(let i=0;i<[1,2,3,3][d];i++){
  let h=[.029,.013,.008][i]*(.81+.26*r()),w=[.0046,.0027,.0015][i],x=[-.001,.0048,-.005][i],y=[0,.008,.015][i];
  function point(t,v,u){return [x+w*(.22*sin(7*v+p)+t*sin(u)),y+h*v,w*(t*cos(u)+.31*(1-v)+.096)]}
  let rows=[[.002,0,0xba6510],[.61,.028,0xffbd47],[.938,.111,0xf4a322],[1,.18,0xc65311],[.88,.28,0xeb7a14],[.45,.42,0xffab20],[.37,.68,0xdb610a],[.55,.848,0xf29311],[.43,.946,0xb24705],[.002,1,0x79370c]];
  spin(g,i===0?[3,4,6,12][d]:[3,3,4,7][d],[[0,3,9],[0,3,6,9],[0,3,5,7,9],[0,1,2,3,4,5,6,7,8,9]][d],role,(n,u)=>{
   let [t,v,c]=rows[n]; return [point(t,v,u),tint(c,.95+.3*cos(u-.65)+.28*sin(u*4+p))]
  });
  if(d===3){
    g.ball(point(.937,.233,-.31),[.126*w,.27*w,.144*w],0xffea95,role,5,3,[.37,0,-.28]);
    g.ball(point(.89,.28,.11),[.075*w,.087*w,.08*w],0xfffac7,role,4,2);
    g.tube([point(.41,.474,-.1),point(.39,.648,-.09),point(.56,.827,.12)],[.00005,.00018,.00004],0xffce6a,role,3);
  }
 }
 return g.done()
});
// Six jointed legs. Coordinates here run from tail at -X to head at +X.
function feet(g,d,p,l,b,h,col){
 if(!d)return;
 for(let sign of [-1,1])for(let i=-1;i<=1;i++){
  const x=.11*i*l,dx=(i*.22+.069*sin(i+p+sign))*l,root=[x,h*.58,sign*b*.57],knee=[x+dx*.59,h*.78,sign*b*1.32],foot=[x+dx,0,sign*b*1.79],toe=[x+dx+.039*l,h*.012,sign*b*1.95];
  if(d<=1)blade(g,root,[x+.042*l,h*.58,sign*b*.77],foot,col,'creature');
  else if(d===2){blade(g,root,knee,foot,col,'creature')}
  else g.tube([root,knee,foot,toe],[.023*l,.017*l,.008*l,.004*l],col,'creature',4)
 }
 if(d>1)for(let s of [-1,1]){
    const pts=[[l*.41,h*.64,s*b*.2],[l*.53,h*.87,s*b*.68],[l*.61,h*1.16,s*b*1.21]];
    if(d===3)g.tube(pts,[.0078*l,.0059*l,.0045*l],col,'creature',3);
    else blade(g,...pts,col,'creature')
 }
}
define('beetle','Bronze ground beetle','tiny','dry','shade',75,['barkflake','giant','cone'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,l=.021+.006*r(),b=l*(.197+.04*r()),h=l*.29,bronze=change(0x876734,0x356955,r()),role='creature',dark=0x251c15;
 let n=[3,4,6,9][d],m=[2,2,3,5][d];
 feet(g,d,p,l,b,h,dark);
 g.ball([-l*.094,h*.669,0],[.392*l,h*.49,b],0x222328,role,n,m);
 g.ball([l*.229,h*.714,0],[.145*l,h*.398,b*.796],0x263d33,role,n,m);
 g.ball([l*.402,h*.59,0],[.099*l,h*.28,b*.537],dark,role,n,m);
 for(let s of [-1,1]){
   function wing(t,u){
    let a=.03+.97*sin(t*PI)**.54;
    return [l*(t*.675-.502),h*(.646+a*.602*cos(u)),s*b*(.014+a*1.054*sin(u))]
   }
   let nx=[2,3,5,10][d],nz=[1,2,3,8][d],prev;
   for(let i=0;i<=nx;i++){
    let t=i/nx,row=[];
    for(let j=0;j<=nz;j++){
       let u=j/nz*1.86;
       let c=nz>2&&(j===0||j===nz)?0xc7903a:bronze;
       row.push(g.v(wing(t,u),tint(c,(.81+.53*sin(t*PI))*(j%2?.73:1.21)),role,4+t,j/nz))
    }
    if(prev)for(let j=0;j<nz;j++)g.quad(prev[j],row[j],row[j+1],prev[j+1]);prev=row
   }
   if(d===3){
    g.ball([l*.422,h*.692,s*b*.451],[l*.041,h*.092,b*.124],0x111211,role,6,3);
    g.ball([l*.435,h*.753,s*b*.489],[l*.012,l*.012,l*.012],0xc9b989,role,4,2);
    g.tube([[l*.426,h*.56,s*b*.25],[l*.538,h*.61,s*b*.187],[l*.546,h*.643,s*b*.03]],[l*.023,l*.014,l*.004],dark,role,4);
    for(let t of [.29,.47,.7]){
     let u=.865+.18*sin(p+t*19);
     g.ball(wing(t,u),[.036*l,.06*h,.067*b],0xe2ae58,role,4,2)
    }
   }
 }
 return g.done()
});
define('ant','Russet wood ant','tiny','dry','sun',90,['giant','resin','needles'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,l=.009+.002*r(),b=l*.12,h=l*.205,body=change(0x803519,0xb35b21,r()),role='creature',dark=0x301c18;
 feet(g,d,p,l,b,h,0x542612);
 const n=[3,4,6,8][d],m=[2,2,3,5][d];
 g.ball([-.306*l,h*.79,0],[.21*l,h*.64,1.17*b],dark,role,n,m,[0,0,-.22]);
 g.ball([.024*l,h*.716,0],[.186*l,h*.43,b*.64],body,role,n,m);
 g.ball([.341*l,h*.631,0],[.143*l,h*.57,b],0x5d2516,role,n,m,[0,p*.046,0]);
 if(d>1)g.tube([[-.162*l,h*.612,0],[-.084*l,h*.51,0],[.08*l,h*.607,0],[.262*l,h*.73,0]],[b*.35,b*.51,b*.18,b*.295],body,role,d===3?5:3);
 if(d===3){
  for(let s of [-1,1]){
   g.ball([.396*l,h*.782,s*.88*b],[.024*l,.023*l,.024*l],0x171516,role,5,3);
   g.tube([[.427*l,h*.45,s*b*.48],[.511*l,h*.41,s*b*.41],[.526*l,h*.344,0]],[.024*l,.017*l,.004*l],dark,role,3)
  }
  for(let t of [-.36,-.28,-.221]){
   let a=sqrt(1-((t+.306)/.21)**2),pts=[];
   for(let i=0;i<=9;i++)pts.push([l*t,.78*h+(t+.306)*-.226*l+.67*a*h*sin(i*.35),b*1.19*a*cos(i*.35)]);
   g.tube(pts,.005*l,0x965331,role,3);
  }
 }
 return g.done()
});
define('cap','Pleated inkcaps','tiny','wet','shade',52,['moss','giant','lichen'],function build(seed,d){
 let g=new Geo(),r=rng(seed),p=r()*TAU,role='fungus';
 for(let j=0;j<3;j++){
   let t=p+j*2.28,h=(.036+.008*r())*[1,.7,.53][j],w=h*(.159+.038*r()),x=j===0?0:.012*sin(t),z=j===0?0:.012*cos(t),ivory=0xe8d4b0;
   const at=(v,a,u)=>[x+v*v*sin(t)*h*.166+a*w*sin(u),v*h,z+v*v*cos(t)*h*.166+a*w*cos(u)];
   if(d<2)blade(g,[x-.001,0,z],[x+.001,0,z],at(.87,0,0),ivory,role);
   else g.tube([at(0,0,0),at(.43,0,0),at(.832,0,0)],[w*.131,w*.088,w*.115],ivory,role,d===3?5:3);
   const rows=[[.816,.081,0x583e31],[.67,1,0x6f5142],[.697,1.014,ivory],[.842,.766,0xcfaf88],[.956,.471,0xaf7646],[1,.003,0x925831]];
   spin(g,[3,4,7,16][d],[[1,5],[0,1,5],[0,1,3,5],[0,1,2,3,4,5]][d],role,(i,u,k)=>{
    const [v,a,c]=rows[i];let pleat=d===3&&k%2;
    return [at(v+.021*sin(u*4+t)*a,a*(pleat?.859:1),u),tint(c,pleat?.77:1.08)]
   });
 }
 return g.done()
});
define('snail','Banded grove snail','tiny','wet','shade',74,['cap','sorrel','moss'],function build(seed,d){
 let g=new Geo(),r=rng(seed),l=.024+r()*.007,h=l*(.257+.047*r()),p=r()*TAU,ivory=change(0xcba357,0xe3b566,r()),role='creature';
 const n=[3,4,6,9][d],m=[2,2,3,4][d],center=V(-l*.073,h*1.34,.00004);
 g.ball([0,h*.26,0],[l*.54,h*.294,h*.421],0x897351,role,n,m,[0,0,.055]);
 g.ball([l*.39,h*.521,0],[l*.161,h*.38,h*.357],0x675538,role,n,m,[0,0,.44]);
 g.ball(center,[h,h,h*.724],ivory,role,n,m);
 if(d>=2){
  for(let s of [-1,1]){
    let eye=[l*.54,h*(1.4+.21*sin(p+s)),h*.372*s],root=[l*.432,h*.74,h*.171*s];
    g.tube([root,eye],[h*.06,h*.024],0x826342,role,3);
    g.ball(eye,[h*.062,h*.083,h*.062],0x2c271c,role,4,2);
    if(d===3)g.tube([[l*.477,h*.631,h*.172*s],[l*.581,h*.675,h*.39*s]],[h*.047,h*.009],0x816448,role,4);
    let steps=d===3?24:11,q=d===3?5:3;
    function curve(t){
     let a=TAU*(t*1.82-.13),R=.058+.83*t**1.44;
     return center.clone().add(V(h*R*cos(a),h*R*sin(a),s*h*(.804-.54*t**1.7)))
    }
    let ps=[],rr=[];
    for(let i=0;i<=steps;i++){let t=i/steps;ps.push(curve(t));rr.push(h*(.048+.234*t))}
    g.tube(ps,rr,(t,a)=>a<.15||abs(a-.61)<.08?0x603621:tint(ivory,.87+.21*sin(t*39+p)),role,q,true);
  }
 }
 return g.done()
});
define('pebbles','Quartz and ironstone','tiny','either','either',42,['stone','moss','twig'],function build(seed,d){
 let r=rng(seed),g=new Geo(),p=r()*TAU;
 for(let j=0;j<[2,4,6,8][d];j++){
  let a=j===0?p+PI+2.399:j*2.399+p,k=j===0?.009:.014+.004*r(),w=(.0093-.00086*j)*(.78+.31*r()),c=change([0xa89b88,0x736853,0x755244,0xb5b4a0][j%4],0x706059,r()*.69);
  g.ball([k*sin(a),w*.34,k*cos(a)],[w,w*(.44+.294*r()),w*(.63+.27*r())],c,'stone',[3,4,5,8][d],[2,2,3,5][d],[r()*.27,r()*TAU,r()*.29],.221)
 }
 return g.done()
});
define('feather','Barred jay feather','tiny','dry','shade',32,['needles','twig','cone'],function build(seed,d){
 let r=rng(seed),g=new Geo(),p=r()*TAU,l=.039+.009*r(),w=.006+r()*.002,k=r()-.5,role='creature';
 function at(t,q=0){return [l*(t-.5),.00051+.0024*t*t+.00127*(1-t)*sin(PI*t)+.0012*q*q+.00041*q*sin(p+5*t),l*k*.188*t*t+w*q]}
 let n=[3,6,13,33][d];
 if(d>=2){
  const m=d===3?14:5,ps=[],rr=[];
  for(let j=0;j<=m;j++){let t=j/m;ps.push(at(t));rr.push(.000491*(1-.976*t))}
  g.tube(ps,rr,(t,a)=>a>.5?0xdecfb3:0xaa8961,role,d===3?5:3,true)
 }
 let palette=[0xbfb4a4,0xbab1a2,0x766654,0x342f31,0x181d24,0x396182,0x8ebfda,0x202838,0x3b698a,0x86b6cd,0x18222c,0x344a59,0x162029,0xe6dfd1];
 for(let s of [-1,1]){
  for(let i=0;i<n;i++){
   let t=i/n,end=(i+1)/n,split=sin(t*31+s+p)>.76;
   function bar(q,v,lift=false){
    let S=.003+.997*sin(q*PI)**.56,Q=(s<0?.665:1)*S*(.923+.075*sin(q*13+p))*(lift&&split?.79:1);
    return at(.136+.864*q+.133*v*S*(1-q),s*v*Q)
   }
   let c=palette[min(13,Math.floor((t+end)*7))];
   if(d<2)c=change(0x3a5369,c,.57);
   let v=d===3?[0,.5,.77,1]:[0,1];
   for(let j=0;j<v.length-1;j++){
    let a=v[j],b=v[j+1],f=split&&d>=2?.46:0;
    let vs=[[t,a],[end-f*a**4/n,a],[end-f*b**4/n,b],[t,b]].map(([u,v],z)=>g.v(bar(u,v,z===1||z===2),tint(c,.81+.26*v+(.23*(z%2))),role,u,v));
    g.quad(...vs)
   }
  }
 }
 return g.done()
});
define('seed','Winged pine seed','tiny','dry','either',48,['cone','needles','giant'],function build(seed,d){
 const r=rng(seed),g=new Geo(),l=.020+.005*r(),w=.0037+.0011*r(),a=(r()-.5)*.24,role='wood',col=change(0xd2a869,0xc98539,r());
 function at(t,v){let q=v*(.23+.77*sin(t*PI)**.65);return [l*(t-.46),.0016+.00143*t*t+.00054*q*q+a*.003*q,l*a*t*t+w*q+.00085*sin(4*t)]}
 let n=[2,4,7,12][d],m=[1,2,4,9][d],prev;
 for(let i=0;i<=n;i++){
  let t=i/n,row=[];
  for(let j=0;j<=m;j++){
    let v=(j/m)*2-1,c=j===0?0x975423:j===m?0xad6e3b:col;
    row.push(g.v(at(t,v),tint(c,(.69+.58*t)*(.88+.24*(j%2))),role,t,j/m))
  }
  if(prev)for(let j=0;j<m;j++)g.quad(prev[j],prev[j+1],row[j+1],row[j]);prev=row;
 }
 g.ball(at(.04,0),[.0031,.00147,.00218],0x633c23,role,[3,4,5,8][d],[2,3,4,6][d],[.053,-.25,.054],.128);
 if(d===3)g.tube([at(0,0),at(.084,-.55),at(.25,-.93),at(.54,-.98),at(.93,-.987)],[.00041,.00032,.000256,.00018,.00009],0x7f4b27,role,4);
 return g.done()
});
}

// The narrow saddle along the axis of the tree keeps the hollow open.
kit.ground=function ground(x,z){
 const {sin,cos,abs,min,max}=Math,r=Math.hypot(x,z);
 return min(1,z*z*1.6)*(.065*sin(x*1.7+z*.67)+.058*cos(2*z-x*.61)+.017*sin(4.37*x+2.36*z)*cos(3.96*z)+.007*cos(8.86*z-5*x))+.012*Math.max(0,r-2.6)**1.27+.36*Math.min(1,Math.max(0,(r-5)/6))*(sin(.6*x+z*.43)+cos(.49*z-x*.17))
}


// THE PLANTING REGISTER. Coordinates in metres, rotations about Y (turn) followed by X (rx), in radians. For log epiphytes the recorded height includes the socket offset.
kit.placements=[
{"piece":"giant","x":0,"z":0,"turn":0,"scale":1,"seed":247},
{"piece":"pine","x":-3.86,"z":3.37,"turn":2.6,"scale":1,"seed":2890475},
{"piece":"pine","x":0.36,"z":-3.94,"turn":0.78,"scale":0.88,"seed":5844033},
{"piece":"pine","x":3.71,"z":-2.81,"turn":-0.45,"scale":0.97,"seed":5629122},
{"piece":"snag","x":-2.61,"z":-3.36,"turn":0.29,"scale":1.11,"seed":7138883},
{"piece":"boulder","x":-2.75,"z":1.13,"turn":2.818032,"scale":0.88,"seed":7176919},
{"piece":"boulder","x":3.35,"z":-1.09,"turn":0.914243,"scale":0.81,"seed":6563601},
{"piece":"boulder","x":-1.97,"z":3.89,"turn":4.356002,"scale":0.86,"seed":290974},
{"piece":"boulder","x":-3.83,"z":-2.05,"turn":4.644008,"scale":0.6,"seed":8506251},
{"piece":"boulder","x":1.29,"z":-3.18,"turn":1.698679,"scale":0.93,"seed":8946241},
{"piece":"stump","x":3.85,"z":2.73,"turn":0.039339,"scale":0.77,"seed":2802324},
{"piece":"kit","x":0.67,"z":0.173,"turn":0.055,"scale":1.02,"seed":336},
{"piece":"fern","x":-2.12,"z":0.99,"turn":3.368364,"scale":1.18,"seed":6693118},
{"piece":"fern","x":-2.72,"z":1.92,"turn":3.987131,"scale":0.92,"seed":8661436},
{"piece":"fern","x":1.56,"z":0.91,"turn":5.988541,"scale":1.11,"seed":884647},
{"piece":"fern","x":2.64,"z":1.14,"turn":0.260188,"scale":0.84,"seed":4503884},
{"piece":"fern","x":-0.97,"z":2.42,"turn":0.025056,"scale":1.21,"seed":3395478},
{"piece":"fern","x":0.18,"z":3.13,"turn":6.063326,"scale":0.71,"seed":2152608},
{"piece":"fern","x":-3.07,"z":-1.32,"turn":5.982218,"scale":0.84,"seed":4267391},
{"piece":"fern","x":1.9,"z":-2.32,"turn":2.653218,"scale":0.94,"seed":2419310},
{"piece":"fern","x":-0.52,"z":-1.67,"turn":2.921266,"scale":0.94,"seed":5230518},
{"piece":"fern","x":3.05,"z":3.66,"turn":0.868895,"scale":1.13,"seed":3123778},
{"piece":"bracken","x":-1.59,"z":3.13,"turn":4.822248,"scale":0.77,"seed":4574768},
{"piece":"bracken","x":-3.12,"z":2.27,"turn":3.613899,"scale":1.1,"seed":5425596},
{"piece":"bracken","x":2.26,"z":-1.06,"turn":5.190876,"scale":0.91,"seed":8298568},
{"piece":"bracken","x":3.45,"z":-1.77,"turn":2.251746,"scale":1.2,"seed":1289602},
{"piece":"bracken","x":-3.32,"z":-2.41,"turn":5.753728,"scale":0.89,"seed":6835215},
{"piece":"bracken","x":-1.98,"z":-2.19,"turn":1.679974,"scale":1.02,"seed":360431},
{"piece":"sapling","x":-2.31,"z":-1.17,"turn":5.264236,"scale":1.32,"seed":2444602},
{"piece":"sapling","x":1.29,"z":-1.48,"turn":2.974613,"scale":1.09,"seed":271649},
{"piece":"sapling","x":2.97,"z":-2.21,"turn":5.542706,"scale":1.32,"seed":4078730},
{"piece":"sapling","x":-3.97,"z":1.74,"turn":6.28136,"scale":1.31,"seed":6233774},
{"piece":"sapling","x":-1.29,"z":-3.91,"turn":5.679697,"scale":1.33,"seed":1112888},
{"piece":"berry","x":-1.76,"z":1.66,"turn":4.433649,"scale":1,"seed":4227422},
{"piece":"berry","x":3.45,"z":1.1,"turn":5.873448,"scale":1,"seed":8092273},
{"piece":"berry","x":-0.83,"z":-2.74,"turn":6.063382,"scale":1,"seed":7334593},
{"piece":"berry","x":1.08,"z":-2.27,"turn":4.871174,"scale":1,"seed":2403207},
{"piece":"berry","x":2.19,"z":3.95,"turn":5.153921,"scale":1,"seed":8462858},
{"piece":"toadstool","x":-0.54,"z":1.22,"turn":0.99833,"scale":1.25,"seed":2202710,"y":-0.015444},
{"piece":"toadstool","x":-0.711,"z":1.28,"turn":5.602265,"scale":0.73,"seed":1685247,"y":-0.045049},
{"piece":"toadstool","x":-0.51,"z":1.42,"turn":0.731671,"scale":0.56,"seed":7276302,"y":-0.006283},
{"piece":"toadstool","x":1.69,"z":1.48,"turn":4.633958,"scale":1.13,"seed":8906214},
{"piece":"toadstool","x":1.91,"z":1.42,"turn":4.074781,"scale":0.73,"seed":6850149},
{"piece":"chanterelle","x":-0.039,"z":0.812,"turn":0.680084,"scale":1,"seed":2702882},
{"piece":"chanterelle","x":-1.72,"z":0.916,"turn":4.571366,"scale":1.11,"seed":7460703},
{"piece":"shield","x":0.215,"z":0.552,"turn":6.209523,"scale":0.73,"seed":1041550},
{"piece":"sorrel","x":0.342,"z":0.55,"turn":1.45441,"scale":0.82,"seed":5629376},
{"piece":"wintergreen","x":0.976,"z":0.557,"turn":0.110465,"scale":0.86,"seed":4230681},
{"piece":"cap","x":0.448,"z":0.48,"turn":1.764712,"scale":0.86,"seed":2208229},
{"piece":"cone","x":0.853,"z":0.466,"turn":0.962647,"scale":1,"seed":4881823},
{"piece":"twig","x":0.995,"z":0.596,"turn":3.203499,"scale":0.61,"seed":5993253},
{"piece":"feather","x":0.538,"z":0.456,"turn":1.077665,"scale":1,"seed":1047736},
{"piece":"snail","x":0.357,"z":0.462,"turn":0.56,"scale":1,"seed":7300301},
{"piece":"bracket","x":-2.58,"z":0.600024,"turn":0.102955,"scale":1.5,"seed":3539036,"y":0.707171,"rx":0,"host":"giant","angle":1.37},
{"piece":"bracket","x":-2.24,"z":0.590685,"turn":-0.184672,"scale":0.72,"seed":8332318,"y":0.591714,"rx":0,"host":"giant","angle":1.61},
{"piece":"bracket","x":-2.41,"z":0.624061,"turn":-0.189136,"scale":0.97,"seed":3195391,"y":0.445136,"rx":0,"host":"giant","angle":1.79},
{"piece":"bracket","x":-0.22,"z":0.44973,"turn":-0.089925,"scale":1.36,"seed":2651464,"y":0.935917,"rx":0,"host":"giant","angle":1.42},
{"piece":"bracket","x":0.09,"z":0.539195,"turn":0.117072,"scale":0.86,"seed":1373810,"y":0.848624,"rx":0,"host":"giant","angle":1.65},
{"piece":"bracket","x":0.171,"z":0.472362,"turn":-0.160164,"scale":0.72,"seed":8447689,"y":1.048333,"rx":0,"host":"giant","angle":1.25},
{"piece":"bracket","x":0.88,"z":0.45107,"turn":0.027554,"scale":1.41,"seed":7932280,"y":1.015564,"rx":0,"host":"giant","angle":1.311},
{"piece":"bracket","x":1.12,"z":0.469641,"turn":-0.015294,"scale":0.96,"seed":5378377,"y":0.907749,"rx":0,"host":"giant","angle":1.515},
{"piece":"bracket","x":1.21,"z":0.370377,"turn":-0.086068,"scale":0.92,"seed":669665,"y":1.070006,"rx":0,"host":"giant","angle":1.08},
{"piece":"bracket","x":1.92,"z":0.368996,"turn":-0.073153,"scale":1.1,"seed":5956172,"y":0.802244,"rx":0,"host":"giant","angle":1.45},
{"piece":"bracket","x":2.48,"z":0.3785,"turn":0.113249,"scale":0.74,"seed":2055155,"y":0.481767,"rx":0,"host":"giant","angle":1.884},
{"piece":"bracket","x":2.97,"z":0.345885,"turn":0.087189,"scale":1.31,"seed":1548600,"y":0.504727,"rx":0,"host":"giant","angle":1.56},
{"piece":"bracket","x":3.25,"z":0.332113,"turn":-0.157662,"scale":0.87,"seed":7456035,"y":0.498661,"rx":0,"host":"giant","angle":1.411},
{"piece":"bracket","x":-1.17,"z":-0.609987,"turn":3.317528,"scale":0.83,"seed":3473666,"y":0.607353,"rx":0,"host":"giant","angle":-1.84},
{"piece":"bracket","x":2.02,"z":-0.476026,"turn":3.071499,"scale":1.12,"seed":2954400,"y":0.705154,"rx":0,"host":"giant","angle":-1.63},
{"piece":"seedling","x":-2.38,"z":-0.034901,"turn":2.604461,"scale":1.08,"seed":8007044,"y":1.294582,"rx":0.0117,"host":"giant","angle":0.03},
{"piece":"seedling","x":-1.89,"z":-0.160797,"turn":5.616437,"scale":0.6,"seed":6604828,"y":1.272779,"rx":-0.05577,"host":"giant","angle":-0.143},
{"piece":"seedling","x":-1.59,"z":-0.045497,"turn":0.554704,"scale":1.41,"seed":4573742,"y":1.286437,"rx":0.01794,"host":"giant","angle":0.046},
{"piece":"seedling","x":-1.06,"z":0.020877,"turn":2.915588,"scale":0.69,"seed":100623,"y":1.329181,"rx":0.05148,"host":"giant","angle":0.132},
{"piece":"seedling","x":-0.57,"z":-0.083776,"turn":0.356811,"scale":0.92,"seed":5839712,"y":1.375144,"rx":-0.0429,"host":"giant","angle":-0.11},
{"piece":"seedling","x":0.04,"z":0.018966,"turn":3.813767,"scale":1.28,"seed":8998235,"y":1.449487,"rx":0.0078,"host":"giant","angle":0.02},
{"piece":"seedling","x":0.436,"z":-0.012054,"turn":1.407799,"scale":0.97,"seed":4223593,"y":1.434198,"rx":-0.02106,"host":"giant","angle":-0.054},
{"piece":"seedling","x":1.4,"z":0.068469,"turn":5.483334,"scale":1.1,"seed":1663703,"y":1.287996,"rx":0.06669,"host":"giant","angle":0.171},
{"piece":"seedling","x":1.79,"z":0.000035,"turn":4.406445,"scale":1.36,"seed":1514300,"y":1.21651,"rx":0.0234,"host":"giant","angle":0.06},
{"piece":"seedling","x":2.046,"z":-0.097084,"turn":1.637633,"scale":0.76,"seed":7630769,"y":1.152758,"rx":-0.0546,"host":"giant","angle":-0.14},
{"piece":"seedling","x":3.36,"z":0.003723,"turn":0.138618,"scale":0.98,"seed":2738472,"y":0.822246,"rx":0.0234,"host":"giant","angle":0.06},
{"piece":"velvet","x":-2.218281,"z":0.411036,"turn":6.138525,"scale":0.745901,"seed":4389877,"y":1.072653,"rx":0.809605,"host":"giant","angle":0.809605},
{"piece":"sorrel","x":-2.218281,"z":0.436377,"turn":6.07709,"scale":0.700468,"seed":5136783,"y":1.096795,"rx":0.469571,"host":"giant","angle":0.809605},
{"piece":"cap","x":-2.274281,"z":0.459012,"turn":6.062276,"scale":0.88,"seed":1170074,"y":1.034834,"rx":0.340034,"host":"giant","angle":0.889605},
{"piece":"velvet","x":-1.999872,"z":-0.046621,"turn":1.144694,"scale":0.766276,"seed":709579,"y":1.281213,"rx":0.038801,"host":"giant","angle":0.038801},
{"piece":"sorrel","x":-1.999872,"z":-0.045264,"turn":2.628256,"scale":0.636576,"seed":8548245,"y":1.316186,"rx":0.022505,"host":"giant","angle":0.038801},
{"piece":"cap","x":-2.055872,"z":0.010582,"turn":4.91424,"scale":0.88,"seed":7674927,"y":1.314366,"rx":0.016297,"host":"giant","angle":0.118801},
{"piece":"velvet","x":-1.958084,"z":-0.054039,"turn":1.82628,"scale":0.571873,"seed":35218,"y":1.280521,"rx":0.028727,"host":"giant","angle":0.028727},
{"piece":"sorrel","x":-1.958084,"z":-0.053034,"turn":1.96284,"scale":0.757921,"seed":7840146,"y":1.315507,"rx":0.016662,"host":"giant","angle":0.028727},
{"piece":"velvet","x":-2.298269,"z":0.321847,"turn":1.554907,"scale":0.537388,"seed":3719282,"y":1.190383,"rx":0.582118,"host":"giant","angle":0.582118},
{"piece":"sorrel","x":-2.298269,"z":0.34109,"turn":0.383511,"scale":0.823019,"seed":6603447,"y":1.219618,"rx":0.337628,"host":"giant","angle":0.582118},
{"piece":"velvet","x":-2.467811,"z":0.368088,"turn":5.45055,"scale":0.712706,"seed":6526114,"y":1.161372,"rx":0.63153,"host":"giant","angle":0.63153},
{"piece":"velvet","x":-2.38418,"z":0.408815,"turn":4.061606,"scale":0.735166,"seed":8021424,"y":1.108281,"rx":0.739577,"host":"giant","angle":0.739577},
{"piece":"velvet","x":-1.896159,"z":-0.004009,"turn":0.898487,"scale":1.100551,"seed":522897,"y":1.276873,"rx":0.111836,"host":"giant","angle":0.111836},
{"piece":"velvet","x":-2.248217,"z":0.350782,"turn":5.610338,"scale":0.729597,"seed":3200711,"y":1.153424,"rx":0.655946,"host":"giant","angle":0.655946},
{"piece":"velvet","x":-2.053583,"z":0.327532,"turn":3.588318,"scale":0.701826,"seed":6796271,"y":1.156252,"rx":0.657499,"host":"giant","angle":0.657499},
{"piece":"velvet","x":-2.787493,"z":0.13198,"turn":2.415226,"scale":0.464889,"seed":8026075,"y":1.349506,"rx":0.196475,"host":"giant","angle":0.196475},
{"piece":"velvet","x":-2.14492,"z":-0.211593,"turn":0.912282,"scale":0.835643,"seed":2925433,"y":1.233889,"rx":-0.235061,"host":"giant","angle":-0.235061},
{"piece":"sorrel","x":-2.14492,"z":-0.219744,"turn":5.998299,"scale":0.773591,"seed":7559123,"y":1.267927,"rx":-0.136336,"host":"giant","angle":-0.235061},
{"piece":"cap","x":-2.20092,"z":-0.167894,"turn":3.312881,"scale":0.88,"seed":6109273,"y":1.282646,"rx":-0.098726,"host":"giant","angle":-0.155061},
{"piece":"velvet","x":-1.885127,"z":-0.114984,"turn":6.244758,"scale":1.060545,"seed":6683493,"y":1.28201,"rx":-0.067646,"host":"giant","angle":-0.067646},
{"piece":"sorrel","x":-1.885127,"z":-0.11735,"turn":5.534653,"scale":0.719489,"seed":5581524,"y":1.31693,"rx":-0.039235,"host":"giant","angle":-0.067646},
{"piece":"cap","x":-1.941127,"z":-0.064178,"turn":2.938025,"scale":0.88,"seed":1215341,"y":1.316613,"rx":-0.028411,"host":"giant","angle":0.012354},
{"piece":"velvet","x":-1.634585,"z":0.135794,"turn":1.018055,"scale":0.535478,"seed":1269731,"y":1.260007,"rx":0.355605,"host":"giant","angle":0.355605},
{"piece":"sorrel","x":-1.634585,"z":0.14798,"turn":4.2724,"scale":0.766278,"seed":6664010,"y":1.292817,"rx":0.206251,"host":"giant","angle":0.355605},
{"piece":"velvet","x":-1.056564,"z":-0.044385,"turn":2.628458,"scale":0.829727,"seed":8378132,"y":1.309312,"rx":0.015548,"host":"giant","angle":0.015548},
{"piece":"sorrel","x":-1.056564,"z":-0.043841,"turn":1.192901,"scale":0.625061,"seed":3270282,"y":1.344308,"rx":0.009018,"host":"giant","angle":0.015548},
{"piece":"velvet","x":-1.071835,"z":0.188181,"turn":1.280967,"scale":0.460702,"seed":6582346,"y":1.294671,"rx":0.4332,"host":"giant","angle":0.4332},
{"piece":"velvet","x":-0.770984,"z":-0.122575,"turn":1.542412,"scale":0.865171,"seed":3486146,"y":1.339106,"rx":-0.161576,"host":"giant","angle":-0.161576},
{"piece":"velvet","x":-1.045583,"z":-0.136094,"turn":0.370913,"scale":1.109792,"seed":7742645,"y":1.32248,"rx":-0.152304,"host":"giant","angle":-0.152304},
{"piece":"velvet","x":-0.841794,"z":0.201493,"turn":5.942439,"scale":0.709183,"seed":2368489,"y":1.313277,"rx":0.440926,"host":"giant","angle":0.440926},
{"piece":"velvet","x":-1.285474,"z":0.024802,"turn":0.065833,"scale":0.904447,"seed":8231869,"y":1.307535,"rx":0.155568,"host":"giant","angle":0.155568},
{"piece":"velvet","x":-1.506888,"z":0.02733,"turn":1.311452,"scale":0.972834,"seed":1705921,"y":1.29527,"rx":0.1673,"host":"giant","angle":0.1673},
{"piece":"velvet","x":-0.142429,"z":0.251532,"turn":1.502713,"scale":1.095212,"seed":889904,"y":1.36523,"rx":0.472884,"host":"giant","angle":0.472884},
{"piece":"sorrel","x":-0.142429,"z":0.267473,"turn":0.418605,"scale":0.897253,"seed":2957677,"y":1.396389,"rx":0.274272,"host":"giant","angle":0.472884},
{"piece":"cap","x":-0.198429,"z":0.301134,"turn":0.660868,"scale":0.88,"seed":6579951,"y":1.361226,"rx":0.198611,"host":"giant","angle":0.552884},
{"piece":"velvet","x":-0.295186,"z":0.237304,"turn":2.331784,"scale":0.565805,"seed":2506553,"y":1.354646,"rx":0.46,"host":"giant","angle":0.46},
{"piece":"sorrel","x":-0.295186,"z":0.252842,"turn":0.799913,"scale":0.856891,"seed":4467391,"y":1.386008,"rx":0.2668,"host":"giant","angle":0.46},
{"piece":"cap","x":-0.351186,"z":0.286456,"turn":0.34808,"scale":0.88,"seed":2189697,"y":1.350642,"rx":0.1932,"host":"giant","angle":0.54},
{"piece":"velvet","x":-0.219217,"z":0.192483,"turn":4.429917,"scale":0.533414,"seed":924223,"y":1.386451,"rx":0.361182,"host":"giant","angle":0.361182},
{"piece":"sorrel","x":-0.219217,"z":0.204852,"turn":0.125094,"scale":0.611194,"seed":8040565,"y":1.419193,"rx":0.209485,"host":"giant","angle":0.361182},
{"piece":"velvet","x":-0.768887,"z":-0.082864,"turn":3.672722,"scale":0.885917,"seed":8554278,"y":1.346652,"rx":-0.086909,"host":"giant","angle":-0.086909},
{"piece":"sorrel","x":-0.768887,"z":-0.085902,"turn":5.819756,"scale":0.720874,"seed":4837959,"y":1.38152,"rx":-0.050407,"host":"giant","angle":-0.086909},
{"piece":"velvet","x":0.232726,"z":0.210984,"turn":2.730681,"scale":0.667519,"seed":4643996,"y":1.396268,"rx":0.377699,"host":"giant","angle":0.377699},
{"piece":"velvet","x":-0.700639,"z":-0.090679,"turn":3.660001,"scale":0.915003,"seed":4873179,"y":1.354522,"rx":-0.10907,"host":"giant","angle":-0.10907},
{"piece":"velvet","x":-0.410139,"z":-0.073438,"turn":2.537995,"scale":0.852424,"seed":4343138,"y":1.385574,"rx":-0.109938,"host":"giant","angle":-0.109938},
{"piece":"velvet","x":-0.156704,"z":-0.053633,"turn":6.055045,"scale":0.691721,"seed":2591718,"y":1.404998,"rx":-0.09924,"host":"giant","angle":-0.09924},
{"piece":"velvet","x":-0.296416,"z":-0.06107,"turn":0.878452,"scale":0.450807,"seed":4409417,"y":1.394593,"rx":-0.099352,"host":"giant","angle":-0.099352},
{"piece":"velvet","x":-0.387883,"z":0.190269,"turn":3.642754,"scale":0.756876,"seed":8738390,"y":1.37553,"rx":0.369601,"host":"giant","angle":0.369601},
{"piece":"velvet","x":1.206674,"z":0.026543,"turn":1.096314,"scale":0.740619,"seed":3464503,"y":1.334886,"rx":0.054636,"host":"giant","angle":0.054636},
{"piece":"sorrel","x":1.206674,"z":0.028454,"turn":6.268004,"scale":0.681521,"seed":6445671,"y":1.369834,"rx":0.031689,"host":"giant","angle":0.054636},
{"piece":"cap","x":1.150674,"z":0.071169,"turn":3.893681,"scale":0.88,"seed":7454134,"y":1.37795,"rx":0.022947,"host":"giant","angle":0.134636},
{"piece":"velvet","x":0.509725,"z":0.24494,"turn":0.026218,"scale":0.972624,"seed":4722449,"y":1.379934,"rx":0.448725,"host":"giant","angle":0.448725},
{"piece":"sorrel","x":0.509725,"z":0.260124,"turn":3.313337,"scale":0.663733,"seed":6906631,"y":1.411469,"rx":0.260261,"host":"giant","angle":0.448725},
{"piece":"cap","x":0.453725,"z":0.306891,"turn":2.706841,"scale":0.88,"seed":1357548,"y":1.402308,"rx":0.188465,"host":"giant","angle":0.528725},
{"piece":"velvet","x":0.679923,"z":0.372462,"turn":5.129676,"scale":1.093529,"seed":6963781,"y":1.258162,"rx":0.790898,"host":"giant","angle":0.790898},
{"piece":"sorrel","x":0.679923,"z":0.397346,"turn":1.904306,"scale":0.984633,"seed":5105317,"y":1.282774,"rx":0.458721,"host":"giant","angle":0.790898},
{"piece":"velvet","x":0.848213,"z":0.309431,"turn":5.776926,"scale":0.462904,"seed":3836626,"y":1.329271,"rx":0.604603,"host":"giant","angle":0.604603},
{"piece":"sorrel","x":0.848213,"z":0.329326,"turn":4.245843,"scale":0.989658,"seed":6072483,"y":1.358067,"rx":0.35067,"host":"giant","angle":0.604603},
{"piece":"velvet","x":0.995676,"z":0.059134,"turn":4.746615,"scale":0.524442,"seed":7438777,"y":1.36994,"rx":0.104256,"host":"giant","angle":0.104256},
{"piece":"velvet","x":0.970116,"z":0.041434,"turn":2.445563,"scale":0.901977,"seed":3933114,"y":1.374383,"rx":0.065476,"host":"giant","angle":0.065476},
{"piece":"velvet","x":0.469376,"z":0.307185,"turn":5.568187,"scale":0.582942,"seed":2068795,"y":1.360052,"rx":0.568843,"host":"giant","angle":0.568843},
{"piece":"velvet","x":0.597993,"z":0.295422,"turn":2.315391,"scale":0.758353,"seed":2726519,"y":1.359948,"rx":0.551106,"host":"giant","angle":0.551106},
{"piece":"velvet","x":0.943731,"z":0.318329,"turn":1.181519,"scale":0.709762,"seed":2035703,"y":1.314733,"rx":0.632935,"host":"giant","angle":0.632935},
{"piece":"velvet","x":0.796237,"z":0.352459,"turn":3.153767,"scale":0.467275,"seed":8056895,"y":1.29261,"rx":0.714334,"host":"giant","angle":0.714334},
{"piece":"velvet","x":2.032037,"z":0.165288,"turn":3.639585,"scale":0.625557,"seed":509294,"y":1.087931,"rx":0.511182,"host":"giant","angle":0.511182},
{"piece":"sorrel","x":2.032037,"z":0.18241,"turn":1.081012,"scale":0.775035,"seed":3596822,"y":1.118457,"rx":0.296486,"host":"giant","angle":0.511182},
{"piece":"cap","x":1.976037,"z":0.214504,"turn":0.363998,"scale":0.88,"seed":288716,"y":1.111647,"rx":0.214697,"host":"giant","angle":0.591182},
{"piece":"velvet","x":1.700908,"z":0.290199,"turn":3.00899,"scale":0.630972,"seed":5859070,"y":1.091346,"rx":0.817206,"host":"giant","angle":0.817206},
{"piece":"sorrel","x":1.700908,"z":0.315723,"turn":2.346287,"scale":0.62945,"seed":7733985,"y":1.115295,"rx":0.473979,"host":"giant","angle":0.817206},
{"piece":"cap","x":1.644908,"z":0.327187,"turn":4.896164,"scale":0.88,"seed":3322380,"y":1.085376,"rx":0.343226,"host":"giant","angle":0.897206},
{"piece":"velvet","x":1.705958,"z":0.289062,"turn":2.819875,"scale":0.613702,"seed":7324482,"y":1.095846,"rx":0.806544,"host":"giant","angle":0.806544},
{"piece":"sorrel","x":1.705958,"z":0.314328,"turn":5.166207,"scale":0.844252,"seed":8587870,"y":1.120066,"rx":0.467796,"host":"giant","angle":0.806544},
{"piece":"velvet","x":1.825313,"z":0.29252,"turn":5.672151,"scale":0.886281,"seed":8560989,"y":1.023615,"rx":0.908203,"host":"giant","angle":0.908203},
{"piece":"sorrel","x":1.825313,"z":0.320114,"turn":3.236141,"scale":0.824995,"seed":3186048,"y":1.045145,"rx":0.526758,"host":"giant","angle":0.908203},
{"piece":"velvet","x":1.571934,"z":0.181767,"turn":5.766838,"scale":0.743359,"seed":1610801,"y":1.25221,"rx":0.430086,"host":"giant","angle":0.430086},
{"piece":"velvet","x":2.038146,"z":0.222521,"turn":5.912785,"scale":1.109133,"seed":7319607,"y":1.028442,"rx":0.710096,"host":"giant","angle":0.710096},
{"piece":"velvet","x":1.774871,"z":0.287754,"turn":2.432612,"scale":0.730942,"seed":1827994,"y":1.052148,"rx":0.862718,"host":"giant","angle":0.862718},
{"piece":"velvet","x":1.565374,"z":0.313229,"turn":1.237375,"scale":0.628889,"seed":402111,"y":1.059033,"rx":0.947663,"host":"giant","angle":0.947663},
{"piece":"velvet","x":1.782986,"z":0.118524,"turn":2.0787,"scale":0.5849,"seed":7796461,"y":1.210672,"rx":0.325033,"host":"giant","angle":0.325033},
{"piece":"velvet","x":1.372153,"z":0.305186,"turn":0.514535,"scale":0.445661,"seed":6800102,"y":1.207218,"rx":0.720451,"host":"giant","angle":0.720451},
{"piece":"velvet","x":1.588955,"z":-0.219071,"turn":2.806266,"scale":0.982662,"seed":6548180,"y":1.214452,"rx":-0.473199,"host":"giant","angle":-0.473199},
{"piece":"sorrel","x":1.588955,"z":-0.235021,"turn":3.008864,"scale":0.860132,"seed":7108386,"y":1.245607,"rx":-0.274455,"host":"giant","angle":-0.473199},
{"piece":"cap","x":1.532955,"z":-0.197999,"turn":4.159406,"scale":0.88,"seed":918718,"y":1.272414,"rx":-0.198744,"host":"giant","angle":-0.393199},
{"piece":"velvet","x":2.115426,"z":0.025097,"turn":2.786317,"scale":0.783081,"seed":7917386,"y":1.134808,"rx":0.15,"host":"giant","angle":0.15},
{"piece":"sorrel","x":2.115426,"z":0.030328,"turn":5.962108,"scale":0.721102,"seed":1339893,"y":1.169415,"rx":0.087,"host":"giant","angle":0.15},
{"piece":"cap","x":2.059426,"z":0.068206,"turn":4.222184,"scale":0.88,"seed":2106244,"y":1.172892,"rx":0.063,"host":"giant","angle":0.23},
{"piece":"velvet","x":2.354247,"z":-0.233249,"turn":3.165012,"scale":0.69851,"seed":388205,"y":1.041686,"rx":-0.448356,"host":"giant","angle":-0.448356},
{"piece":"sorrel","x":2.354247,"z":-0.248421,"turn":3.7778,"scale":0.62173,"seed":4261971,"y":1.073226,"rx":-0.260046,"host":"giant","angle":-0.448356},
{"piece":"velvet","x":1.833303,"z":-0.185543,"turn":3.953966,"scale":0.661138,"seed":5874997,"y":1.182469,"rx":-0.36631,"host":"giant","angle":-0.36631},
{"piece":"sorrel","x":1.833303,"z":-0.198079,"turn":3.898176,"scale":0.991758,"seed":5860622,"y":1.215146,"rx":-0.21246,"host":"giant","angle":-0.36631},
{"piece":"velvet","x":2.823851,"z":-0.230691,"turn":2.329192,"scale":0.503032,"seed":8860950,"y":0.910567,"rx":-0.460374,"host":"giant","angle":-0.460374},
{"piece":"velvet","x":1.853951,"z":0.07825,"turn":2.079672,"scale":0.8541,"seed":628150,"y":1.187432,"rx":0.250247,"host":"giant","angle":0.250247},
{"piece":"velvet","x":1.861757,"z":-0.142445,"turn":0.084001,"scale":0.476882,"seed":6806188,"y":1.191143,"rx":-0.26001,"host":"giant","angle":-0.26001},
{"piece":"velvet","x":2.205495,"z":0.022546,"turn":5.371612,"scale":0.722919,"seed":3055280,"y":1.114303,"rx":0.15,"host":"giant","angle":0.15},
{"piece":"velvet","x":1.786715,"z":-0.024317,"turn":5.949703,"scale":0.631593,"seed":665856,"y":1.215808,"rx":0.003826,"host":"giant","angle":0.003826},
{"piece":"velvet","x":1.612723,"z":-0.0387,"turn":1.379564,"scale":0.452612,"seed":995389,"y":1.265474,"rx":-0.046602,"host":"giant","angle":-0.046602},
{"piece":"velvet","x":3.694515,"z":0.1274,"turn":2.020444,"scale":0.580133,"seed":7190866,"y":0.722107,"rx":0.333126,"host":"giant","angle":0.333126},
{"piece":"sorrel","x":3.694515,"z":0.138845,"turn":4.692925,"scale":0.741885,"seed":925138,"y":0.755183,"rx":0.193213,"host":"giant","angle":0.333126},
{"piece":"cap","x":3.638515,"z":0.16784,"turn":4.098079,"scale":0.88,"seed":8498527,"y":0.75743,"rx":0.139913,"host":"giant","angle":0.413126},
{"piece":"velvet","x":3.063246,"z":0.026945,"turn":6.040878,"scale":0.548421,"seed":8307035,"y":0.899491,"rx":0.15,"host":"giant","angle":0.15},
{"piece":"sorrel","x":3.063246,"z":0.032175,"turn":4.489089,"scale":0.840276,"seed":8325862,"y":0.934098,"rx":0.087,"host":"giant","angle":0.15},
{"piece":"cap","x":3.007246,"z":0.068292,"turn":5.919848,"scale":0.88,"seed":8092448,"y":0.949337,"rx":0.063,"host":"giant","angle":0.23},
{"piece":"velvet","x":3.201487,"z":0.246637,"turn":0.923254,"scale":0.917394,"seed":5571246,"y":0.676809,"rx":0.884836,"host":"giant","angle":0.884836},
{"piece":"sorrel","x":3.201487,"z":0.273721,"turn":1.988636,"scale":0.959926,"seed":3094005,"y":0.698978,"rx":0.513205,"host":"giant","angle":0.884836},
{"piece":"velvet","x":3.467901,"z":0.23658,"turn":1.883411,"scale":0.811209,"seed":5521262,"y":0.711349,"rx":0.677056,"host":"giant","angle":0.677056},
{"piece":"sorrel","x":3.467901,"z":0.258508,"turn":3.855327,"scale":0.758107,"seed":7880692,"y":0.738628,"rx":0.392692,"host":"giant","angle":0.677056},
{"piece":"velvet","x":3.791219,"z":0.169808,"turn":3.144216,"scale":0.56178,"seed":1697553,"y":0.685467,"rx":0.443133,"host":"giant","angle":0.443133},
{"piece":"velvet","x":2.901151,"z":0.022562,"turn":4.999783,"scale":0.922073,"seed":5351713,"y":0.94572,"rx":0.15,"host":"giant","angle":0.15},
{"piece":"velvet","x":3.156133,"z":0.236738,"turn":4.817369,"scale":0.526248,"seed":1039435,"y":0.718509,"rx":0.804856,"host":"giant","angle":0.804856},
{"piece":"velvet","x":3.681088,"z":0.28634,"turn":6.203231,"scale":0.667476,"seed":4181705,"y":0.628266,"rx":0.827015,"host":"giant","angle":0.827015},
{"piece":"velvet","x":3.488488,"z":0.222357,"turn":5.046661,"scale":0.712328,"seed":4573280,"y":0.71119,"rx":0.640529,"host":"giant","angle":0.640529},
{"piece":"velvet","x":3.522739,"z":0.283092,"turn":1.454965,"scale":0.913142,"seed":3069952,"y":0.647424,"rx":0.851744,"host":"giant","angle":0.851744},
{"piece":"moss","x":-0.456919,"z":0.269702,"turn":0.41024,"scale":0.943335,"seed":6745325,"y":1.333253,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"dew","x":-0.444919,"z":0.284573,"turn":0,"scale":0.748661,"seed":5403699,"y":1.348232,"rx":0.539,"host":"giant","angle":0.539},
{"piece":"moss","x":0.490253,"z":0.470098,"turn":6.053587,"scale":1.088387,"seed":2590733,"y":1.094651,"rx":1.176501,"host":"giant","angle":1.176501},
{"piece":"dew","x":0.502253,"z":0.490658,"turn":0,"scale":0.943825,"seed":1498314,"y":1.098344,"rx":1.185501,"host":"giant","angle":1.185501},
{"piece":"moss","x":3.318742,"z":-0.102977,"turn":1.659391,"scale":0.975074,"seed":139452,"y":0.839238,"rx":-0.191686,"host":"giant","angle":-0.191686},
{"piece":"dew","x":3.330742,"z":-0.102213,"turn":0,"scale":0.724957,"seed":3389138,"y":0.85766,"rx":-0.182686,"host":"giant","angle":-0.182686},
{"piece":"moss","x":-1.433799,"z":-0.164641,"turn":0.642586,"scale":1.296679,"seed":7071627,"y":1.31463,"rx":-0.161268,"host":"giant","angle":-0.161268},
{"piece":"dew","x":-1.421799,"z":-0.161799,"turn":0,"scale":0.878009,"seed":6937668,"y":1.335506,"rx":-0.152268,"host":"giant","angle":-0.152268},
{"piece":"moss","x":2.469414,"z":-0.201961,"turn":3.046301,"scale":1.183611,"seed":4946457,"y":1.048301,"rx":-0.349329,"host":"giant","angle":-0.349329},
{"piece":"dew","x":2.481414,"z":-0.204785,"turn":0,"scale":0.618269,"seed":8250711,"y":1.065241,"rx":-0.340329,"host":"giant","angle":-0.340329},
{"piece":"moss","x":-1.523236,"z":-0.228828,"turn":4.117343,"scale":1.192111,"seed":6582635,"y":1.307516,"rx":-0.259428,"host":"giant","angle":-0.259428},
{"piece":"dew","x":-1.511236,"z":-0.227775,"turn":0,"scale":1.033681,"seed":2580509,"y":1.328416,"rx":-0.250428,"host":"giant","angle":-0.250428},
{"piece":"moss","x":0.148715,"z":0.271088,"turn":0.580525,"scale":1.068407,"seed":905034,"y":1.399486,"rx":0.474865,"host":"giant","angle":0.474865},
{"piece":"dew","x":0.160715,"z":0.285083,"turn":0,"scale":0.634232,"seed":3835967,"y":1.415133,"rx":0.483865,"host":"giant","angle":0.483865},
{"piece":"moss","x":3.171157,"z":-0.00406,"turn":0.93977,"scale":1.115934,"seed":7360337,"y":0.887956,"rx":0.063367,"host":"giant","angle":0.063367},
{"piece":"dew","x":3.183157,"z":0.001917,"turn":0,"scale":1.002428,"seed":6074887,"y":0.905586,"rx":0.072367,"host":"giant","angle":0.072367},
{"piece":"moss","x":3.560632,"z":0.046895,"turn":5.023392,"scale":1.307198,"seed":786220,"y":0.792978,"rx":0.12998,"host":"giant","angle":0.12998},
{"piece":"dew","x":3.572632,"z":0.054056,"turn":0,"scale":0.851258,"seed":5487236,"y":0.809114,"rx":0.13898,"host":"giant","angle":0.13898},
{"piece":"moss","x":-0.454581,"z":0.269841,"turn":0.288478,"scale":1.315735,"seed":7668175,"y":1.333497,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"dew","x":-0.442581,"z":0.284716,"turn":0,"scale":0.967533,"seed":1247604,"y":1.348483,"rx":0.539,"host":"giant","angle":0.539},
{"piece":"moss","x":-1.715669,"z":0.100001,"turn":5.556468,"scale":0.939092,"seed":5865715,"y":1.293265,"rx":0.278968,"host":"giant","angle":0.278968},
{"piece":"dew","x":-1.703669,"z":0.110779,"turn":0,"scale":0.558562,"seed":4058676,"y":1.311067,"rx":0.287968,"host":"giant","angle":0.287968},
{"piece":"moss","x":2.491308,"z":-0.190243,"turn":3.770958,"scale":1.316204,"seed":2066039,"y":1.046953,"rx":-0.321601,"host":"giant","angle":-0.321601},
{"piece":"dew","x":2.503308,"z":-0.192683,"turn":0,"scale":0.987353,"seed":1765901,"y":1.064553,"rx":-0.312601,"host":"giant","angle":-0.312601},
{"piece":"moss","x":-1.324319,"z":-0.068121,"turn":4.463926,"scale":1.125539,"seed":2346177,"y":1.316459,"rx":-0.005382,"host":"giant","angle":-0.005382},
{"piece":"dew","x":-1.312319,"z":-0.062401,"turn":0,"scale":0.664745,"seed":2367244,"y":1.337341,"rx":0.003618,"host":"giant","angle":0.003618},
{"piece":"moss","x":2.105702,"z":0.288364,"turn":4.407377,"scale":1.017622,"seed":752272,"y":0.936719,"rx":0.967774,"host":"giant","angle":0.967774},
{"piece":"dew","x":2.117702,"z":0.30583,"turn":0,"scale":0.88007,"seed":4296283,"y":0.941635,"rx":0.976774,"host":"giant","angle":0.976774},
{"piece":"moss","x":2.90817,"z":0.18181,"turn":4.235145,"scale":1.347594,"seed":6428032,"y":0.866887,"rx":0.566464,"host":"giant","angle":0.566464},
{"piece":"dew","x":2.92017,"z":0.195763,"turn":0,"scale":0.57977,"seed":4437838,"y":0.878149,"rx":0.575464,"host":"giant","angle":0.575464},
{"piece":"moss","x":-0.964437,"z":0.233525,"turn":5.692257,"scale":1.245221,"seed":5853537,"y":1.265439,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"dew","x":-0.952437,"z":0.248616,"turn":0,"scale":0.638618,"seed":1322355,"y":1.281264,"rx":0.539,"host":"giant","angle":0.539},
{"piece":"moss","x":0.984481,"z":0.056029,"turn":5.053405,"scale":0.926079,"seed":3581997,"y":1.396558,"rx":0.092145,"host":"giant","angle":0.092145},
{"piece":"dew","x":0.996481,"z":0.062139,"turn":0,"scale":0.523661,"seed":6262865,"y":1.414553,"rx":0.101145,"host":"giant","angle":0.101145},
{"piece":"moss","x":-0.826852,"z":-0.249015,"turn":3.722999,"scale":1.035175,"seed":3540241,"y":1.321641,"rx":-0.383382,"host":"giant","angle":-0.383382},
{"piece":"dew","x":-0.814852,"z":-0.250265,"turn":0,"scale":0.763164,"seed":3170144,"y":1.341885,"rx":-0.374382,"host":"giant","angle":-0.374382},
{"piece":"moss","x":-2.304695,"z":-0.02043,"turn":2.621674,"scale":1.0689,"seed":653800,"y":1.311442,"rx":0.056073,"host":"giant","angle":0.056073},
{"piece":"dew","x":-2.292695,"z":-0.013497,"turn":0,"scale":1.017484,"seed":3089719,"y":1.331316,"rx":0.065073,"host":"giant","angle":0.065073},
{"piece":"moss","x":3.533475,"z":-0.071376,"turn":1.538106,"scale":1.324834,"seed":4537467,"y":0.790394,"rx":-0.155951,"host":"giant","angle":-0.155951},
{"piece":"dew","x":3.545475,"z":-0.069919,"turn":0,"scale":0.566513,"seed":7914830,"y":0.809586,"rx":-0.146951,"host":"giant","angle":-0.146951},
{"piece":"moss","x":2.874186,"z":-0.111778,"turn":5.209957,"scale":1.248594,"seed":235414,"y":0.958105,"rx":-0.156541,"host":"giant","angle":-0.156541},
{"piece":"dew","x":2.886186,"z":-0.110467,"turn":0,"scale":0.625219,"seed":7526568,"y":0.975633,"rx":-0.147541,"host":"giant","angle":-0.147541},
{"piece":"moss","x":1.316408,"z":0.090859,"turn":4.116055,"scale":0.970481,"seed":8981854,"y":1.323631,"rx":0.200821,"host":"giant","angle":0.200821},
{"piece":"dew","x":1.328408,"z":0.098485,"turn":0,"scale":0.681442,"seed":1994118,"y":1.340018,"rx":0.209821,"host":"giant","angle":0.209821},
{"piece":"moss","x":0.970916,"z":0.314834,"turn":3.281548,"scale":1.126225,"seed":6368901,"y":1.338664,"rx":0.600763,"host":"giant","angle":0.600763},
{"piece":"dew","x":0.982916,"z":0.330311,"turn":0,"scale":0.768092,"seed":3283360,"y":1.352061,"rx":0.609763,"host":"giant","angle":0.609763},
{"piece":"moss","x":2.946014,"z":-0.263827,"turn":1.605344,"scale":1.317729,"seed":8765405,"y":0.88957,"rx":-0.526469,"host":"giant","angle":-0.526469},
{"piece":"dew","x":2.958014,"z":-0.269649,"turn":0,"scale":0.812745,"seed":6092658,"y":0.90582,"rx":-0.517469,"host":"giant","angle":-0.517469},
{"piece":"moss","x":2.536924,"z":0.202027,"turn":0.790665,"scale":0.991338,"seed":1063482,"y":0.954471,"rx":0.619653,"host":"giant","angle":0.619653},
{"piece":"dew","x":2.548924,"z":0.216595,"turn":0,"scale":1.048285,"seed":8617752,"y":0.964975,"rx":0.628653,"host":"giant","angle":0.628653},
{"piece":"moss","x":-1.153228,"z":-0.307775,"turn":0.261194,"scale":0.910081,"seed":8854473,"y":1.290267,"rx":-0.442032,"host":"giant","angle":-0.442032},
{"piece":"dew","x":-1.141228,"z":-0.310101,"turn":0,"scale":1.016909,"seed":1139466,"y":1.310645,"rx":-0.433032,"host":"giant","angle":-0.433032},
{"piece":"moss","x":-1.63034,"z":-0.209958,"turn":5.128923,"scale":0.92403,"seed":362268,"y":1.304386,"rx":-0.222471,"host":"giant","angle":-0.222471},
{"piece":"dew","x":-1.61834,"z":-0.208197,"turn":0,"scale":0.990457,"seed":6839611,"y":1.325012,"rx":-0.213471,"host":"giant","angle":-0.213471},
{"piece":"moss","x":1.292979,"z":-0.301917,"turn":3.453903,"scale":1.140975,"seed":3818855,"y":1.225148,"rx":-0.690954,"host":"giant","angle":-0.690954},
{"piece":"dew","x":1.304979,"z":-0.310439,"turn":0,"scale":0.970656,"seed":5950400,"y":1.240192,"rx":-0.681954,"host":"giant","angle":-0.681954},
{"piece":"moss","x":1.704323,"z":0.309338,"turn":0.076309,"scale":1.11256,"seed":2723373,"y":1.097391,"rx":0.83584,"host":"giant","angle":0.83584},
{"piece":"dew","x":1.716323,"z":0.323925,"turn":0,"scale":0.743921,"seed":3324151,"y":1.103171,"rx":0.84484,"host":"giant","angle":0.84484},
{"piece":"moss","x":-1.703057,"z":0.261697,"turn":3.311034,"scale":0.894093,"seed":3550303,"y":1.260935,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"dew","x":-1.691057,"z":0.276776,"turn":0,"scale":0.835356,"seed":1505369,"y":1.276007,"rx":0.539,"host":"giant","angle":0.539},
{"piece":"moss","x":2.836679,"z":-0.138986,"turn":2.889943,"scale":1.012928,"seed":1782909,"y":0.964453,"rx":-0.21603,"host":"giant","angle":-0.21603},
{"piece":"dew","x":2.848679,"z":-0.138718,"turn":0,"scale":0.750203,"seed":6185622,"y":0.981087,"rx":-0.20703,"host":"giant","angle":-0.20703},
{"piece":"moss","x":2.359158,"z":-0.131797,"turn":2.756311,"scale":1.184486,"seed":8676172,"y":1.093441,"rx":-0.192378,"host":"giant","angle":-0.192378},
{"piece":"dew","x":2.371158,"z":-0.131519,"turn":0,"scale":0.852164,"seed":5474114,"y":1.110215,"rx":-0.183378,"host":"giant","angle":-0.183378},
{"piece":"moss","x":2.289666,"z":-0.26952,"turn":5.776311,"scale":1.147139,"seed":7039961,"y":1.058168,"rx":-0.52283,"host":"giant","angle":-0.52283},
{"piece":"dew","x":2.301666,"z":-0.276509,"turn":0,"scale":0.823155,"seed":7166506,"y":1.075407,"rx":-0.51383,"host":"giant","angle":-0.51383},
{"piece":"moss","x":2.204824,"z":-0.05794,"turn":1.954669,"scale":1.087407,"seed":1508357,"y":1.13974,"rx":-0.035371,"host":"giant","angle":-0.035371},
{"piece":"moss","x":1.232183,"z":-0.263685,"turn":3.665171,"scale":0.958838,"seed":735371,"y":1.265915,"rx":-0.588168,"host":"giant","angle":-0.588168},
{"piece":"moss","x":-1.013257,"z":0.231507,"turn":0.083591,"scale":0.989859,"seed":5723218,"y":1.260558,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"moss","x":-2.771979,"z":0.250191,"turn":2.256458,"scale":0.998218,"seed":6292990,"y":1.321747,"rx":0.347989,"host":"giant","angle":0.347989},
{"piece":"moss","x":-2.453032,"z":-0.068279,"turn":4.862891,"scale":1.299855,"seed":8349035,"y":1.317478,"rx":-0.023337,"host":"giant","angle":-0.023337},
{"piece":"moss","x":1.153189,"z":0.355927,"turn":4.732071,"scale":0.974772,"seed":5306242,"y":1.200348,"rx":0.83092,"host":"giant","angle":0.83092},
{"piece":"moss","x":-0.211719,"z":-0.127203,"turn":5.078846,"scale":0.908104,"seed":1233551,"y":1.398626,"rx":-0.229237,"host":"giant","angle":-0.229237},
{"piece":"moss","x":2.574503,"z":-0.268657,"turn":4.601685,"scale":1.220924,"seed":1270293,"y":0.984667,"rx":-0.517903,"host":"giant","angle":-0.517903},
{"piece":"moss","x":-0.75649,"z":-0.365901,"turn":2.242373,"scale":1.278802,"seed":7686531,"y":1.274976,"rx":-0.618821,"host":"giant","angle":-0.618821},
{"piece":"moss","x":-1.566816,"z":-0.193989,"turn":0.614792,"scale":1.185827,"seed":5958659,"y":1.30835,"rx":-0.200317,"host":"giant","angle":-0.200317},
{"piece":"moss","x":-0.364881,"z":0.275557,"turn":1.472278,"scale":1.090407,"seed":445172,"y":1.343452,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"moss","x":-1.325458,"z":-0.210076,"turn":2.362298,"scale":1.179792,"seed":7344327,"y":1.314941,"rx":-0.24677,"host":"giant","angle":-0.24677},
{"piece":"moss","x":0.781083,"z":0.286311,"turn":2.676429,"scale":1.18115,"seed":3915131,"y":1.371393,"rx":0.525823,"host":"giant","angle":0.525823},
{"piece":"moss","x":-1.836005,"z":-0.076948,"turn":1.692843,"scale":1.330256,"seed":1340377,"y":1.304057,"rx":-0.005344,"host":"giant","angle":-0.005344},
{"piece":"moss","x":1.83943,"z":-0.256549,"turn":1.479728,"scale":1.344338,"seed":5463250,"y":1.165235,"rx":-0.524432,"host":"giant","angle":-0.524432},
{"piece":"moss","x":3.209307,"z":0.300829,"turn":4.530749,"scale":1.309094,"seed":9740,"y":0.60837,"rx":1.120954,"host":"giant","angle":1.120954},
{"piece":"moss","x":-2.235528,"z":-0.215599,"turn":1.864292,"scale":1.349256,"seed":1015565,"y":1.248219,"rx":-0.23727,"host":"giant","angle":-0.23727},
{"piece":"moss","x":2.065669,"z":-0.207766,"turn":5.62923,"scale":0.911744,"seed":8250420,"y":1.155528,"rx":-0.373136,"host":"giant","angle":-0.373136},
{"piece":"moss","x":1.709523,"z":-0.008273,"turn":2.245344,"scale":1.188033,"seed":6860018,"y":1.255439,"rx":0.030686,"host":"giant","angle":0.030686},
{"piece":"moss","x":2.873195,"z":0.245327,"turn":5.435811,"scale":0.907679,"seed":7716546,"y":0.823326,"rx":0.765179,"host":"giant","angle":0.765179},
{"piece":"moss","x":-2.013609,"z":0.150108,"turn":1.198669,"scale":1.298973,"seed":4204167,"y":1.272353,"rx":0.339607,"host":"giant","angle":0.339607},
{"piece":"liverwort","x":-2.437356,"z":0.408155,"turn":5.486485,"scale":1.042835,"seed":5550213,"y":1.152165,"rx":0.68881,"host":"giant","angle":0.68881},
{"piece":"liverwort","x":-1.286169,"z":0.124484,"turn":5.662544,"scale":0.93318,"seed":5806576,"y":1.318358,"rx":0.316565,"host":"giant","angle":0.316565},
{"piece":"liverwort","x":0.645536,"z":0.416802,"turn":5.628616,"scale":1.361109,"seed":3252843,"y":1.231337,"rx":0.88868,"host":"giant","angle":0.88868},
{"piece":"liverwort","x":1.944443,"z":0.305438,"turn":1.271573,"scale":1.28621,"seed":1067394,"y":0.953078,"rx":1.026344,"host":"giant","angle":1.026344},
{"piece":"liverwort","x":2.637566,"z":0.11901,"turn":1.783423,"scale":1.335711,"seed":1993329,"y":0.969914,"rx":0.402513,"host":"giant","angle":0.402513},
{"piece":"liverwort","x":0.311386,"z":0.177906,"turn":2.256139,"scale":1.225339,"seed":5375239,"y":1.424744,"rx":0.301868,"host":"giant","angle":0.301868},
{"piece":"liverwort","x":0.588301,"z":-0.207854,"turn":1.243676,"scale":1.366088,"seed":504826,"y":1.364418,"rx":-0.456075,"host":"giant","angle":-0.456075},
{"piece":"liverwort","x":-2.287725,"z":-0.486522,"turn":0.93184,"scale":1.347154,"seed":2198276,"y":1.153027,"rx":-0.666169,"host":"giant","angle":-0.666169},
{"piece":"liverwort","x":-0.496185,"z":0.267469,"turn":6.195854,"scale":0.902824,"seed":2961617,"y":1.329322,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"liverwort","x":0.451394,"z":0.151359,"turn":1.553119,"scale":0.93602,"seed":5814114,"y":1.427486,"rx":0.252554,"host":"giant","angle":0.252554},
{"piece":"liverwort","x":-1.567856,"z":0.013848,"turn":1.128708,"scale":1.385305,"seed":2130493,"y":1.316405,"rx":0.139815,"host":"giant","angle":0.139815},
{"piece":"liverwort","x":-0.468259,"z":-0.31485,"turn":2.477609,"scale":1.361663,"seed":353460,"y":1.326854,"rx":-0.550727,"host":"giant","angle":-0.550727},
{"piece":"liverwort","x":-2.495138,"z":0.094013,"turn":4.436833,"scale":0.93242,"seed":1748875,"y":1.325856,"rx":0.190413,"host":"giant","angle":0.190413},
{"piece":"liverwort","x":0.148847,"z":0.015878,"turn":1.826395,"scale":1.020817,"seed":4351734,"y":1.470298,"rx":0.007974,"host":"giant","angle":0.007974},
{"piece":"liverwort","x":-0.964564,"z":-0.026886,"turn":4.870284,"scale":1.138718,"seed":3086095,"y":1.346756,"rx":0.036982,"host":"giant","angle":0.036982},
{"piece":"lichen","x":-0.700198,"z":0.08156,"turn":3.425158,"scale":0.960385,"seed":8890941,"y":1.386603,"rx":0.196559,"host":"giant","angle":0.196559},
{"piece":"lichen","x":1.61086,"z":0.343555,"turn":4.912466,"scale":1.313568,"seed":2166396,"y":1.04461,"rx":1.004476,"host":"giant","angle":1.004476},
{"piece":"lichen","x":-1.05772,"z":0.229867,"turn":0.020595,"scale":1.379508,"seed":6096005,"y":1.256258,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"lichen","x":2.164304,"z":0.260207,"turn":4.126074,"scale":1.191012,"seed":5602940,"y":0.97461,"rx":0.826534,"host":"giant","angle":0.826534},
{"piece":"lichen","x":-1.550339,"z":0.257295,"turn":2.853905,"scale":0.894899,"seed":4778895,"y":1.270606,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"lichen","x":1.904701,"z":-0.296519,"turn":1.972405,"scale":1.232739,"seed":8302866,"y":1.109501,"rx":-0.645028,"host":"giant","angle":-0.645028},
{"piece":"lichen","x":-2.637258,"z":0.172556,"turn":3.72131,"scale":1.152728,"seed":1968363,"y":1.339653,"rx":0.267517,"host":"giant","angle":0.267517},
{"piece":"lichen","x":1.265382,"z":0.374486,"turn":2.897979,"scale":1.0256,"seed":6877251,"y":1.114992,"rx":0.986214,"host":"giant","angle":0.986214},
{"piece":"lichen","x":0.715483,"z":0.114026,"turn":5.275902,"scale":1.160627,"seed":1152348,"y":1.425462,"rx":0.186863,"host":"giant","angle":0.186863},
{"piece":"lichen","x":-1.206183,"z":-0.363366,"turn":4.586938,"scale":0.90798,"seed":5501959,"y":1.256173,"rx":-0.544038,"host":"giant","angle":-0.544038},
{"piece":"lichen","x":-1.400326,"z":0.127492,"turn":0.645373,"scale":0.89859,"seed":24140,"y":1.303762,"rx":0.327521,"host":"giant","angle":0.327521},
{"piece":"lichen","x":-1.746196,"z":0.263357,"turn":4.283366,"scale":1.134092,"seed":1058032,"y":1.258239,"rx":0.53,"host":"giant","angle":0.53},
{"piece":"ant","x":-0.936,"z":0.360336,"turn":0.74,"scale":1,"seed":1258216,"y":1.081513,"rx":0.947,"host":"giant","angle":0.947},
{"piece":"ant","x":-0.974,"z":0.388089,"turn":0.74,"scale":1,"seed":5806556,"y":1.03585,"rx":1.047897,"host":"giant","angle":1.047897},
{"piece":"ant","x":-1.012,"z":0.401329,"turn":0.74,"scale":1,"seed":79592,"y":0.999998,"rx":1.116845,"host":"giant","angle":1.116845},
{"piece":"ant","x":-1.05,"z":0.403306,"turn":0.74,"scale":1,"seed":6878629,"y":0.986642,"rx":1.135706,"host":"giant","angle":1.135706},
{"piece":"ant","x":-1.088,"z":0.399233,"turn":0.74,"scale":1,"seed":4664078,"y":0.996346,"rx":1.108,"host":"giant","angle":1.108},
{"piece":"ant","x":-1.126,"z":0.385813,"turn":0.74,"scale":1,"seed":361223,"y":1.014463,"rx":1.057379,"host":"giant","angle":1.057379},
{"piece":"ant","x":-1.164,"z":0.371008,"turn":0.74,"scale":1,"seed":7476138,"y":1.025423,"rx":1.017403,"host":"giant","angle":1.017403},
{"piece":"ant","x":-1.202,"z":0.370031,"turn":0.74,"scale":1,"seed":377033,"y":1.021226,"rx":1.01703,"host":"giant","angle":1.01703},
{"piece":"ant","x":-1.24,"z":0.386075,"turn":0.74,"scale":1,"seed":6950883,"y":0.996592,"rx":1.068094,"host":"giant","angle":1.068094},
{"piece":"ant","x":-1.278,"z":0.405049,"turn":0.74,"scale":1,"seed":6143608,"y":0.94934,"rx":1.160192,"host":"giant","angle":1.160192},
{"piece":"beetle","x":-1.146,"z":0.432505,"turn":-0.68,"scale":1,"seed":4143980,"y":0.911337,"rx":1.276,"host":"giant","angle":1.276},
{"piece":"resin","x":-0.333,"z":0.427405,"turn":0,"scale":0.912497,"seed":7694073,"y":1.091276,"rx":0,"host":"giant","angle":1.077975},
{"piece":"resin","x":-0.271,"z":0.433402,"turn":0,"scale":1.140827,"seed":8472740,"y":1.075616,"rx":0,"host":"giant","angle":1.119342},
{"piece":"resin","x":-0.209,"z":0.432973,"turn":0,"scale":0.990112,"seed":232734,"y":1.088625,"rx":0,"host":"giant","angle":1.102472},
{"piece":"resin","x":-0.147,"z":0.435222,"turn":0,"scale":1.098051,"seed":7293214,"y":1.089334,"rx":0,"host":"giant","angle":1.110223},
{"piece":"resin","x":-0.085,"z":0.465299,"turn":0,"scale":0.936943,"seed":5420674,"y":1.129966,"rx":0,"host":"giant","angle":1.072634},
{"piece":"resin","x":-0.023,"z":0.469363,"turn":0,"scale":0.908127,"seed":7157728,"y":1.11486,"rx":0,"host":"giant","angle":1.107503},
{"piece":"resin","x":0.039,"z":0.470085,"turn":0,"scale":0.987144,"seed":364335,"y":1.118988,"rx":0,"host":"giant","angle":1.106438},
{"piece":"grass","x":-1.886769,"z":-2.251925,"turn":1.358014,"scale":0.833371,"seed":2919201},
{"piece":"grass","x":-1.91483,"z":-2.377422,"turn":6.093638,"scale":0.782294,"seed":7274573},
{"piece":"grass","x":-1.587497,"z":-2.540298,"turn":3.335785,"scale":1.115364,"seed":4079937},
{"piece":"grass","x":-2.199646,"z":-2.76497,"turn":6.100704,"scale":0.750623,"seed":317389},
{"piece":"grass","x":-1.49616,"z":-2.779672,"turn":0.220753,"scale":1.198644,"seed":5872001},
{"piece":"grass","x":-1.154484,"z":-1.29398,"turn":1.745813,"scale":1.110749,"seed":7773913},
{"piece":"grass","x":-0.646,"z":-1.018514,"turn":0.92194,"scale":0.928268,"seed":2201905},
{"piece":"grass","x":-0.860978,"z":-1.681742,"turn":5.090624,"scale":0.99179,"seed":4288046},
{"piece":"grass","x":-0.609789,"z":-1.283086,"turn":1.936952,"scale":0.670701,"seed":2929923},
{"piece":"grass","x":-0.669075,"z":-0.848974,"turn":1.236701,"scale":1.192008,"seed":1772641},
{"piece":"grass","x":4.058771,"z":-0.787212,"turn":0.117447,"scale":1.016446,"seed":6465590},
{"piece":"grass","x":4.125517,"z":-0.862216,"turn":0.949281,"scale":1.238701,"seed":133245},
{"piece":"grass","x":2.373825,"z":1.996756,"turn":1.850882,"scale":1.021274,"seed":892307},
{"piece":"grass","x":2.719453,"z":2.335512,"turn":2.952672,"scale":0.730285,"seed":4885385},
{"piece":"grass","x":2.905269,"z":1.928039,"turn":4.046931,"scale":0.941517,"seed":5761651},
{"piece":"grass","x":2.596795,"z":-2.75037,"turn":0.123161,"scale":1.169422,"seed":1125450},
{"piece":"grass","x":2.073658,"z":-2.587064,"turn":0.377801,"scale":0.760352,"seed":1558584},
{"piece":"grass","x":2.546982,"z":-2.737528,"turn":5.706233,"scale":0.837022,"seed":1327794},
{"piece":"grass","x":2.012011,"z":-3.048472,"turn":4.404378,"scale":0.865797,"seed":7210553},
{"piece":"grass","x":2.090904,"z":-2.709524,"turn":6.174936,"scale":0.999799,"seed":3967473},
{"piece":"grass","x":3.163971,"z":-1.589414,"turn":5.90074,"scale":0.832127,"seed":4416452},
{"piece":"grass","x":3.328467,"z":-2.203047,"turn":0.305472,"scale":1.192856,"seed":3441265},
{"piece":"grass","x":2.96609,"z":-1.345812,"turn":3.848528,"scale":0.776676,"seed":1062529},
{"piece":"grass","x":3.067267,"z":-1.76702,"turn":0.717656,"scale":0.697504,"seed":2301538},
{"piece":"grass","x":2.674893,"z":-1.930131,"turn":0.046508,"scale":1.014753,"seed":6881523},
{"piece":"grass","x":-1.735252,"z":0.772517,"turn":3.895693,"scale":0.835757,"seed":1489723},
{"piece":"grass","x":-1.058179,"z":0.789067,"turn":1.089355,"scale":0.956541,"seed":6076889},
{"piece":"grass","x":4.915318,"z":-3.906307,"turn":3.51041,"scale":1.103502,"seed":8652495},
{"piece":"grass","x":4.539024,"z":-3.565099,"turn":5.695078,"scale":1.166763,"seed":443559},
{"piece":"grass","x":4.292264,"z":-3.233649,"turn":1.50918,"scale":1.01031,"seed":5270892},
{"piece":"grass","x":1.506054,"z":-4.421609,"turn":3.283625,"scale":1.146778,"seed":2757487},
{"piece":"grass","x":2.395807,"z":-3.982089,"turn":0.113423,"scale":1.168999,"seed":4615934},
{"piece":"grass","x":1.505549,"z":-3.902221,"turn":0.121191,"scale":0.871604,"seed":5846318},
{"piece":"grass","x":1.775993,"z":-3.985055,"turn":0.280068,"scale":1.126701,"seed":2487954},
{"piece":"grass","x":1.749487,"z":-4.582982,"turn":3.137833,"scale":0.759488,"seed":7794762},
{"piece":"grass","x":-0.719848,"z":3.645273,"turn":0.206411,"scale":0.761124,"seed":1230181},
{"piece":"grass","x":-1.044731,"z":3.568243,"turn":4.553583,"scale":0.83955,"seed":408347},
{"piece":"grass","x":-0.877903,"z":4.365689,"turn":1.691699,"scale":1.111823,"seed":7757450},
{"piece":"grass","x":-0.910247,"z":4.163864,"turn":1.512481,"scale":0.923755,"seed":3233458},
{"piece":"grass","x":-0.802699,"z":3.60212,"turn":4.892334,"scale":1.22008,"seed":5566247},
{"piece":"grass","x":-2.210211,"z":0.81268,"turn":0.424519,"scale":1.097206,"seed":250948},
{"piece":"grass","x":-1.76694,"z":0.854527,"turn":3.504362,"scale":1.130565,"seed":5237279},
{"piece":"grass","x":-2.027142,"z":0.920593,"turn":4.541205,"scale":1.136005,"seed":4933639},
{"piece":"grass","x":-1.665341,"z":1.221206,"turn":4.161944,"scale":0.675645,"seed":7874894},
{"piece":"grass","x":-1.94239,"z":1.220182,"turn":3.593294,"scale":0.998489,"seed":5871889},
{"piece":"grass","x":-3.482527,"z":0.664462,"turn":4.018448,"scale":0.939138,"seed":5780150},
{"piece":"grass","x":-3.56198,"z":0.6542,"turn":3.190132,"scale":0.999633,"seed":6649118},
{"piece":"rush","x":-2.742995,"z":4.390434,"turn":1.582672,"scale":0.670273,"seed":7831718},
{"piece":"rush","x":-3.141998,"z":4.278046,"turn":4.178829,"scale":0.915318,"seed":6733721},
{"piece":"rush","x":-2.719943,"z":4.166001,"turn":1.180935,"scale":0.807726,"seed":2854418},
{"piece":"rush","x":-3.517529,"z":3.8402,"turn":2.373051,"scale":0.916383,"seed":8580246},
{"piece":"rush","x":-2.538012,"z":3.123912,"turn":2.106019,"scale":1.162253,"seed":7418260},
{"piece":"rush","x":-2.591829,"z":3.494836,"turn":5.56265,"scale":0.952383,"seed":7401979},
{"piece":"rush","x":-3.039587,"z":3.065449,"turn":3.959327,"scale":0.660091,"seed":4242127},
{"piece":"rush","x":-2.973107,"z":2.923969,"turn":5.485911,"scale":0.82788,"seed":7931981},
{"piece":"rush","x":-3.166641,"z":-3.864617,"turn":4.825112,"scale":0.756693,"seed":4540903},
{"piece":"rush","x":-3.459733,"z":-3.742607,"turn":1.734569,"scale":0.977763,"seed":4599510},
{"piece":"rush","x":0.430569,"z":2.259446,"turn":2.183155,"scale":0.785003,"seed":8799844},
{"piece":"rush","x":0.688233,"z":2.97782,"turn":4.788874,"scale":1.079928,"seed":7725608},
{"piece":"rush","x":3.465924,"z":-2.086997,"turn":5.238188,"scale":1.228112,"seed":7425395},
{"piece":"rush","x":3.82346,"z":-2.176871,"turn":5.842076,"scale":0.93385,"seed":8625593},
{"piece":"rush","x":3.656581,"z":-2.413965,"turn":2.980227,"scale":0.663268,"seed":2225955},
{"piece":"rush","x":3.857551,"z":-2.086082,"turn":4.057571,"scale":0.902252,"seed":7062596},
{"piece":"rush","x":0.600187,"z":-0.937731,"turn":5.449677,"scale":1.14328,"seed":3924644},
{"piece":"rush","x":0.614767,"z":-1.053057,"turn":5.538775,"scale":1.073559,"seed":5904857},
{"piece":"rush","x":0.836508,"z":-1.564959,"turn":5.263058,"scale":0.664542,"seed":2366228},
{"piece":"rush","x":1.136602,"z":-0.748518,"turn":2.822754,"scale":1.207006,"seed":1387026},
{"piece":"rush","x":1.826708,"z":-1.993714,"turn":2.978828,"scale":1.18775,"seed":2205026},
{"piece":"rush","x":1.744878,"z":-2.224399,"turn":5.230235,"scale":1.071727,"seed":2172060},
{"piece":"rush","x":2.129283,"z":-2.211876,"turn":2.823726,"scale":0.809578,"seed":2227414},
{"piece":"rush","x":1.954608,"z":-1.687188,"turn":1.925119,"scale":0.743306,"seed":3482014},
{"piece":"rush","x":-2.645097,"z":-4.630017,"turn":3.029289,"scale":1.160789,"seed":2297625},
{"piece":"rush","x":-2.730049,"z":-4.197863,"turn":5.348221,"scale":0.909483,"seed":8651833},
{"piece":"rush","x":-2.330246,"z":-4.777837,"turn":4.24278,"scale":1.009101,"seed":2982815},
{"piece":"rush","x":-2.518703,"z":-4.352886,"turn":1.154541,"scale":0.751449,"seed":7789325},
{"piece":"club","x":-4.507637,"z":1.670226,"turn":4.752166,"scale":0.798241,"seed":8768394},
{"piece":"club","x":-4.180864,"z":1.735561,"turn":2.206127,"scale":1.169931,"seed":3605913},
{"piece":"club","x":-4.700877,"z":2.11473,"turn":1.154128,"scale":1.073236,"seed":6767956},
{"piece":"club","x":-4.119474,"z":1.61528,"turn":4.997316,"scale":0.716924,"seed":5123655},
{"piece":"club","x":-2.138224,"z":-1.58912,"turn":4.460542,"scale":1.029545,"seed":7922802},
{"piece":"club","x":-1.949146,"z":-1.614361,"turn":1.060397,"scale":0.741072,"seed":6126719},
{"piece":"club","x":-1.89482,"z":-1.60772,"turn":4.849966,"scale":0.741357,"seed":122461},
{"piece":"club","x":-1.764498,"z":-1.133956,"turn":2.256755,"scale":0.729534,"seed":7608573},
{"piece":"club","x":-1.986146,"z":-3.197284,"turn":1.477812,"scale":1.08842,"seed":612426},
{"piece":"club","x":-1.322641,"z":-3.163652,"turn":3.694308,"scale":0.670032,"seed":2005693},
{"piece":"club","x":-1.697907,"z":-2.767951,"turn":6.039773,"scale":0.731363,"seed":8679087},
{"piece":"club","x":-1.62114,"z":-2.541315,"turn":0.355527,"scale":0.89576,"seed":5529588},
{"piece":"club","x":0.027905,"z":3.950022,"turn":5.721451,"scale":0.893062,"seed":7360856},
{"piece":"club","x":-0.195099,"z":4.049378,"turn":5.487926,"scale":0.840428,"seed":5578144},
{"piece":"club","x":0.181067,"z":4.227307,"turn":2.760935,"scale":1.236817,"seed":3494446},
{"piece":"club","x":0.164044,"z":4.237013,"turn":0.497052,"scale":0.913569,"seed":5619801},
{"piece":"club","x":-2.581341,"z":1.947618,"turn":0.543325,"scale":0.713337,"seed":4495444},
{"piece":"club","x":-2.527702,"z":1.878256,"turn":1.058299,"scale":0.962891,"seed":5543412},
{"piece":"club","x":-2.594054,"z":1.939271,"turn":0.157766,"scale":0.908132,"seed":2608821},
{"piece":"club","x":-2.438544,"z":2.924839,"turn":5.691691,"scale":1.147191,"seed":1620271},
{"piece":"club","x":-4.096942,"z":-1.32229,"turn":0.006153,"scale":0.914349,"seed":566646},
{"piece":"club","x":-4.367554,"z":-1.534799,"turn":5.704439,"scale":0.821507,"seed":3390183},
{"piece":"strawberry","x":-0.260055,"z":-4.039648,"turn":4.677612,"scale":0.920958,"seed":5050864},
{"piece":"strawberry","x":-0.31222,"z":-4.545205,"turn":1.499919,"scale":1.223669,"seed":8263277},
{"piece":"strawberry","x":-0.508457,"z":-4.36836,"turn":0.662592,"scale":1.240614,"seed":5045316},
{"piece":"strawberry","x":1.654422,"z":-3.000239,"turn":2.845264,"scale":1.118488,"seed":1300562},
{"piece":"strawberry","x":1.642982,"z":-2.868642,"turn":2.2334,"scale":1.149367,"seed":5161601},
{"piece":"strawberry","x":1.227541,"z":-2.809415,"turn":5.134665,"scale":0.804593,"seed":3872506},
{"piece":"strawberry","x":-4.036062,"z":-3.659014,"turn":2.689673,"scale":0.830848,"seed":4603158},
{"piece":"strawberry","x":-3.764603,"z":-3.433676,"turn":2.67586,"scale":1.248987,"seed":2167751},
{"piece":"strawberry","x":-4.100884,"z":-3.42129,"turn":3.065829,"scale":1.042375,"seed":4034991},
{"piece":"strawberry","x":0.718546,"z":-4.219128,"turn":2.520845,"scale":0.953773,"seed":5671818},
{"piece":"strawberry","x":0.635907,"z":-4.569866,"turn":4.783209,"scale":1.016994,"seed":3977019},
{"piece":"strawberry","x":0.587424,"z":-4.680994,"turn":5.185789,"scale":0.850373,"seed":3530388},
{"piece":"strawberry","x":-0.922713,"z":-2.736978,"turn":4.839637,"scale":0.772748,"seed":2119946},
{"piece":"strawberry","x":-1.044087,"z":-3.033708,"turn":1.322854,"scale":0.80087,"seed":5902340},
{"piece":"strawberry","x":-1.025681,"z":-3.19183,"turn":4.147938,"scale":0.990785,"seed":715208},
{"piece":"strawberry","x":1.923129,"z":-3.103274,"turn":2.113818,"scale":0.866621,"seed":4200942},
{"piece":"strawberry","x":2.4068,"z":-2.954518,"turn":5.80877,"scale":0.862832,"seed":865318},
{"piece":"strawberry","x":2.389239,"z":-2.96277,"turn":3.367647,"scale":0.989208,"seed":1952041},
{"piece":"strawberry","x":1.878688,"z":4.367264,"turn":3.190858,"scale":1.180516,"seed":1111121},
{"piece":"wintergreen","x":1.49355,"z":0.66846,"turn":1.034003,"scale":0.844108,"seed":2611482},
{"piece":"wintergreen","x":-4.339104,"z":3.499381,"turn":1.798499,"scale":0.920379,"seed":2885087},
{"piece":"wintergreen","x":-4.238285,"z":4.267883,"turn":4.668791,"scale":0.67254,"seed":8810451},
{"piece":"wintergreen","x":0.643596,"z":-4.755412,"turn":0.827918,"scale":1.009242,"seed":5386529},
{"piece":"wintergreen","x":-2.657934,"z":2.317629,"turn":0.663598,"scale":1.164451,"seed":7527341},
{"piece":"wintergreen","x":-2.683643,"z":1.939034,"turn":5.768043,"scale":0.96956,"seed":7930877},
{"piece":"wintergreen","x":-3.006693,"z":2.202223,"turn":3.171371,"scale":0.969884,"seed":2409180},
{"piece":"wintergreen","x":-3.204266,"z":2.164196,"turn":1.112315,"scale":1.220775,"seed":4776680},
{"piece":"wintergreen","x":-0.776033,"z":3.982927,"turn":2.143956,"scale":1.223742,"seed":3945511},
{"piece":"wintergreen","x":-0.984369,"z":4.579333,"turn":3.610684,"scale":1.240754,"seed":7766962},
{"piece":"wintergreen","x":-1.321897,"z":3.920371,"turn":3.291967,"scale":0.806209,"seed":7560863},
{"piece":"wintergreen","x":-1.300743,"z":3.869112,"turn":0.492054,"scale":1.143935,"seed":1630320},
{"piece":"wintergreen","x":-4.224648,"z":1.947002,"turn":2.786842,"scale":1.079678,"seed":3648286},
{"piece":"wintergreen","x":-3.989934,"z":2.4444,"turn":0.511282,"scale":1.218872,"seed":8930080},
{"piece":"wintergreen","x":-3.752635,"z":2.263402,"turn":6.070511,"scale":1.207249,"seed":6193421},
{"piece":"wintergreen","x":-4.196266,"z":2.22974,"turn":6.221838,"scale":0.882555,"seed":6755985},
{"piece":"wintergreen","x":0.143323,"z":-1.659864,"turn":4.406363,"scale":1.121369,"seed":3740113},
{"piece":"sorrel","x":4.366959,"z":3.415516,"turn":3.589656,"scale":1.241657,"seed":504713},
{"piece":"sorrel","x":4.759757,"z":3.669739,"turn":1.78338,"scale":0.837068,"seed":2980271},
{"piece":"sorrel","x":4.898262,"z":3.483402,"turn":0.587047,"scale":1.180609,"seed":2766108},
{"piece":"sorrel","x":4.630835,"z":3.329029,"turn":2.339497,"scale":0.807017,"seed":55967},
{"piece":"sorrel","x":4.445276,"z":3.734139,"turn":1.529421,"scale":0.936765,"seed":912479},
{"piece":"sorrel","x":-3.998787,"z":2.05909,"turn":1.158502,"scale":1.108892,"seed":7490198},
{"piece":"sorrel","x":-4.763709,"z":-0.192532,"turn":0.675892,"scale":0.913415,"seed":1502628},
{"piece":"sorrel","x":-4.574269,"z":-0.19442,"turn":2.396531,"scale":1.169555,"seed":6078278},
{"piece":"sorrel","x":4.470578,"z":-0.139035,"turn":1.934034,"scale":0.865271,"seed":3602774},
{"piece":"sorrel","x":0.1668,"z":-1.785144,"turn":0.106523,"scale":0.74377,"seed":5740241},
{"piece":"sorrel","x":0.544605,"z":-1.532529,"turn":0.500013,"scale":0.814917,"seed":8366480},
{"piece":"sorrel","x":0.289963,"z":-1.604028,"turn":5.30047,"scale":1.218915,"seed":6846121},
{"piece":"sorrel","x":3.07154,"z":-3.853518,"turn":3.530777,"scale":1.172619,"seed":7317592},
{"piece":"sorrel","x":2.604778,"z":-4.043851,"turn":1.72228,"scale":0.679349,"seed":8172934},
{"piece":"sorrel","x":3.032837,"z":-3.936574,"turn":5.655561,"scale":1.233015,"seed":980045},
{"piece":"sorrel","x":3.095936,"z":-3.615071,"turn":1.893461,"scale":0.686011,"seed":8481511},
{"piece":"sorrel","x":2.867414,"z":-3.81489,"turn":3.704506,"scale":0.740387,"seed":2315109},
{"piece":"sorrel","x":2.980691,"z":-4.049122,"turn":2.207791,"scale":0.977995,"seed":4533058},
{"piece":"sorrel","x":2.112077,"z":4.721632,"turn":2.689942,"scale":1.153425,"seed":7261419},
{"piece":"sorrel","x":2.416118,"z":4.59455,"turn":2.568893,"scale":0.702881,"seed":5564102},
{"piece":"sorrel","x":2.559206,"z":4.514011,"turn":5.942654,"scale":0.938337,"seed":4224086},
{"piece":"sorrel","x":2.200167,"z":4.686572,"turn":6.273726,"scale":0.666141,"seed":4202829},
{"piece":"sorrel","x":2.471804,"z":4.622706,"turn":4.054627,"scale":0.827926,"seed":7117545},
{"piece":"sorrel","x":-0.727941,"z":-1.553052,"turn":5.800508,"scale":1.150696,"seed":32784},
{"piece":"sorrel","x":-3.603225,"z":-0.648682,"turn":0.683029,"scale":0.874307,"seed":7262330},
{"piece":"sorrel","x":-3.885067,"z":-0.73475,"turn":0.749975,"scale":0.853226,"seed":2221588},
{"piece":"sorrel","x":1.880968,"z":1.869147,"turn":1.968823,"scale":0.888292,"seed":6331444},
{"piece":"sorrel","x":1.801493,"z":1.907154,"turn":1.314254,"scale":0.876814,"seed":3754585},
{"piece":"sorrel","x":1.92272,"z":2.088685,"turn":3.960273,"scale":0.817396,"seed":8980658},
{"piece":"sorrel","x":1.93148,"z":2.408759,"turn":0.862188,"scale":0.995647,"seed":1442799},
{"piece":"sorrel","x":-4.569529,"z":-2.248849,"turn":4.127418,"scale":1.133278,"seed":7904764},
{"piece":"sorrel","x":-4.45565,"z":-1.906603,"turn":3.38572,"scale":1.10259,"seed":7437874},
{"piece":"sorrel","x":-4.242105,"z":-2.103525,"turn":2.325274,"scale":0.899009,"seed":889198},
{"piece":"sorrel","x":-4.496216,"z":-1.810392,"turn":5.414742,"scale":1.166506,"seed":7884857},
{"piece":"sorrel","x":-4.299519,"z":-1.72739,"turn":2.704804,"scale":1.110347,"seed":5185132},
{"piece":"sorrel","x":-4.58838,"z":-1.893305,"turn":5.635859,"scale":1.137045,"seed":507496},
{"piece":"sorrel","x":1.507189,"z":1.962884,"turn":5.164203,"scale":1.128607,"seed":7972753},
{"piece":"sorrel","x":1.261915,"z":1.777525,"turn":4.127176,"scale":1.184625,"seed":2812413},
{"piece":"sorrel","x":1.415734,"z":1.685304,"turn":0.924195,"scale":0.830205,"seed":631233},
{"piece":"sorrel","x":1.662066,"z":2.241837,"turn":1.948746,"scale":1.04085,"seed":6578840},
{"piece":"sorrel","x":1.628393,"z":2.251659,"turn":1.798423,"scale":1.007488,"seed":2163912},
{"piece":"sorrel","x":1.565489,"z":2.304275,"turn":5.310882,"scale":0.97933,"seed":6351754},
{"piece":"sorrel","x":4.75647,"z":0.093267,"turn":3.512595,"scale":1.180805,"seed":2112613},
{"piece":"sorrel","x":4.41767,"z":0.153611,"turn":5.801053,"scale":1.182688,"seed":6455188},
{"piece":"sorrel","x":-1.667699,"z":2.093877,"turn":3.349037,"scale":0.681938,"seed":3310569},
{"piece":"sorrel","x":-1.698489,"z":2.147238,"turn":4.547764,"scale":0.829359,"seed":8979563},
{"piece":"sorrel","x":-1.717166,"z":2.081347,"turn":3.615059,"scale":0.664231,"seed":3013446},
{"piece":"shield","x":-3.0246,"z":-1.391898,"turn":0.84848,"scale":0.913236,"seed":3517456},
{"piece":"shield","x":-2.719762,"z":-1.499711,"turn":0.987312,"scale":1.036535,"seed":7686714},
{"piece":"shield","x":-2.62898,"z":-0.945575,"turn":4.532484,"scale":1.128859,"seed":7086152},
{"piece":"shield","x":-2.936251,"z":-1.076858,"turn":0.5982,"scale":1.058293,"seed":6218098},
{"piece":"shield","x":0.725036,"z":-3.853888,"turn":1.444133,"scale":0.870671,"seed":3862282},
{"piece":"shield","x":1.11695,"z":-4.348887,"turn":4.582899,"scale":1.081598,"seed":2070566},
{"piece":"shield","x":1.540988,"z":-4.381838,"turn":4.05009,"scale":1.013841,"seed":7726789},
{"piece":"shield","x":0.892588,"z":-3.752805,"turn":6.207681,"scale":0.757876,"seed":841026},
{"piece":"shield","x":-1.059506,"z":1.729055,"turn":1.171584,"scale":1.084642,"seed":4798026},
{"piece":"shield","x":-0.545006,"z":1.753201,"turn":0.000812,"scale":0.972115,"seed":6915546},
{"piece":"shield","x":-0.885843,"z":1.578838,"turn":1.575026,"scale":0.774395,"seed":189870},
{"piece":"shield","x":-0.610759,"z":0.869627,"turn":4.148057,"scale":0.798917,"seed":4037678},
{"piece":"shield","x":-0.175223,"z":-4.704403,"turn":1.436013,"scale":1.166028,"seed":7461677},
{"piece":"shield","x":3.091448,"z":3.538718,"turn":1.000434,"scale":0.738383,"seed":4460876},
{"piece":"shield","x":3.070711,"z":3.963045,"turn":4.77959,"scale":1.121123,"seed":2864082},
{"piece":"shield","x":2.219866,"z":4.270036,"turn":4.051253,"scale":0.868095,"seed":2180697},
{"piece":"shield","x":3.188786,"z":-2.776524,"turn":2.786929,"scale":0.92424,"seed":3947790},
{"piece":"shield","x":3.520205,"z":-2.425653,"turn":1.478981,"scale":1.180137,"seed":5194673},
{"piece":"shield","x":3.588542,"z":-2.377144,"turn":0.645736,"scale":1.011674,"seed":5942908},
{"piece":"shield","x":3.253511,"z":-2.455622,"turn":4.499651,"scale":1.008058,"seed":1583863},
{"piece":"shield","x":2.007893,"z":1.947827,"turn":2.24293,"scale":0.78219,"seed":2996150},
{"piece":"shield","x":2.303489,"z":1.66211,"turn":4.977518,"scale":0.899627,"seed":2616438},
{"piece":"shield","x":2.206884,"z":1.984064,"turn":5.883637,"scale":0.780107,"seed":7025926},
{"piece":"shield","x":2.042432,"z":1.40009,"turn":6.095526,"scale":0.81376,"seed":3190522},
{"piece":"shield","x":-0.704451,"z":3.828808,"turn":6.261661,"scale":0.882667,"seed":3007234},
{"piece":"shield","x":-1.048712,"z":4.298068,"turn":6.060789,"scale":0.817882,"seed":4232507},
{"piece":"violet","x":-1.050106,"z":1.283688,"turn":5.319136,"scale":0.747521,"seed":3046132},
{"piece":"violet","x":-1.344759,"z":1.323938,"turn":1.689305,"scale":0.865814,"seed":3281276},
{"piece":"violet","x":-1.075828,"z":1.524709,"turn":3.375328,"scale":1.092365,"seed":2788017},
{"piece":"violet","x":-1.09495,"z":1.561039,"turn":4.069653,"scale":1.082215,"seed":5763759},
{"piece":"violet","x":-2.916865,"z":-3.143638,"turn":5.46234,"scale":1.228558,"seed":5574710},
{"piece":"violet","x":-3.692397,"z":1.720645,"turn":1.068873,"scale":1.012639,"seed":6643837},
{"piece":"violet","x":-3.69292,"z":1.56479,"turn":2.992825,"scale":1.069999,"seed":402180},
{"piece":"violet","x":-3.509927,"z":1.909802,"turn":1.035665,"scale":1.003929,"seed":3650850},
{"piece":"violet","x":-2.19782,"z":-2.940125,"turn":0.116679,"scale":0.868756,"seed":339054},
{"piece":"violet","x":-2.033188,"z":-2.736489,"turn":5.042758,"scale":1.246109,"seed":4145755},
{"piece":"violet","x":-2.356369,"z":-2.75523,"turn":2.802132,"scale":1.242829,"seed":6087872},
{"piece":"violet","x":-2.184669,"z":-2.495839,"turn":1.23843,"scale":1.011513,"seed":8848805},
{"piece":"violet","x":-3.571703,"z":4.049949,"turn":1.242366,"scale":0.741694,"seed":6647057},
{"piece":"seedling","x":0.760636,"z":-3.493843,"turn":1.096745,"scale":1.176296,"seed":72626},
{"piece":"seedling","x":0.653073,"z":-3.063327,"turn":2.606122,"scale":1.015526,"seed":6797970},
{"piece":"seedling","x":2.250617,"z":3.287842,"turn":3.929476,"scale":1.115351,"seed":7088034},
{"piece":"seedling","x":1.844072,"z":-3.565513,"turn":1.73965,"scale":1.055963,"seed":8609243},
{"piece":"seedling","x":2.202694,"z":-2.875205,"turn":3.632115,"scale":1.119856,"seed":1322020},
{"piece":"seedling","x":1.843518,"z":-2.958488,"turn":4.039247,"scale":1.046015,"seed":4301016},
{"piece":"seedling","x":-3.832807,"z":-3.508522,"turn":4.166996,"scale":0.802017,"seed":430609},
{"piece":"seedling","x":-3.256419,"z":-3.294107,"turn":0.38326,"scale":1.10882,"seed":4669530},
{"piece":"seedling","x":-3.367538,"z":-3.464864,"turn":2.720349,"scale":0.982919,"seed":7070516},
{"piece":"seedling","x":1.197086,"z":-2.908679,"turn":0.903305,"scale":1.181542,"seed":2477401},
{"piece":"stone","x":3.590422,"z":-3.663336,"turn":3.217814,"scale":0.726153,"seed":6697038},
{"piece":"stone","x":3.223447,"z":-3.817716,"turn":5.673763,"scale":0.704909,"seed":4394519},
{"piece":"stone","x":3.388062,"z":-3.533575,"turn":0.241155,"scale":1.02602,"seed":7095584},
{"piece":"stone","x":-4.388353,"z":-3.206859,"turn":0.29255,"scale":0.679239,"seed":5301162},
{"piece":"stone","x":-4.223166,"z":-3.543168,"turn":6.162956,"scale":1.153626,"seed":8621801},
{"piece":"stone","x":-4.123128,"z":-3.487278,"turn":5.652804,"scale":1.052606,"seed":3691569},
{"piece":"stone","x":-0.086333,"z":-4.405016,"turn":5.873328,"scale":1.131425,"seed":415153},
{"piece":"stone","x":0.351652,"z":-4.467321,"turn":4.193307,"scale":0.930637,"seed":5031762},
{"piece":"stone","x":-2.217822,"z":-4.417504,"turn":2.311531,"scale":1.161305,"seed":5897744},
{"piece":"stone","x":1.932532,"z":2.621358,"turn":2.638698,"scale":1.019691,"seed":4214002},
{"piece":"stone","x":2.001709,"z":2.316899,"turn":4.39905,"scale":1.009109,"seed":7667910},
{"piece":"stone","x":1.534869,"z":2.513348,"turn":5.94556,"scale":0.86675,"seed":1043840},
{"piece":"stone","x":-3.230527,"z":-2.390748,"turn":3.590383,"scale":1.081144,"seed":8596196},
{"piece":"stone","x":-3.216666,"z":-2.32595,"turn":4.236153,"scale":1.238592,"seed":7228964},
{"piece":"stone","x":-2.776285,"z":-2.000722,"turn":4.286191,"scale":1.18834,"seed":5239018},
{"piece":"stone","x":-3.679082,"z":2.602615,"turn":1.316035,"scale":1.243278,"seed":657331},
{"piece":"stone","x":-3.882533,"z":1.805635,"turn":1.374607,"scale":1.095614,"seed":4701662},
{"piece":"stone","x":-3.814545,"z":2.334913,"turn":4.468628,"scale":1.187642,"seed":1462684},
{"piece":"stone","x":-2.383217,"z":3.615468,"turn":4.636331,"scale":0.780923,"seed":8955980},
{"piece":"stone","x":-2.372822,"z":4.156238,"turn":5.379545,"scale":1.019292,"seed":3279695},
{"piece":"stone","x":3.618115,"z":3.833358,"turn":5.116312,"scale":0.915814,"seed":2622842},
{"piece":"stone","x":4.355555,"z":3.608494,"turn":5.283203,"scale":1.007715,"seed":3384700},
{"piece":"stone","x":4.113202,"z":2.996828,"turn":0.038219,"scale":0.923787,"seed":7470706},
{"piece":"stone","x":4.32083,"z":3.487241,"turn":5.459918,"scale":1.047675,"seed":8436079},
{"piece":"stone","x":2.373955,"z":-4.425108,"turn":2.669715,"scale":0.948465,"seed":6894896},
{"piece":"stone","x":2.711804,"z":-4.646523,"turn":4.988478,"scale":0.99078,"seed":1330295},
{"piece":"stone","x":2.288632,"z":-4.720776,"turn":6.090223,"scale":1.125677,"seed":5163619},
{"piece":"stone","x":3.533437,"z":-2.252525,"turn":5.879612,"scale":0.861108,"seed":132755},
{"piece":"stone","x":-3.667144,"z":4.129895,"turn":4.632031,"scale":0.727276,"seed":516937},
{"piece":"twig","x":-4.067797,"z":-2.672859,"turn":5.861523,"scale":0.836638,"seed":2728567},
{"piece":"twig","x":-4.088297,"z":-2.495352,"turn":2.408346,"scale":0.899392,"seed":7913583},
{"piece":"twig","x":-2.733497,"z":4.316097,"turn":3.997175,"scale":0.936491,"seed":7609205},
{"piece":"twig","x":-3.028429,"z":4.332644,"turn":1.873005,"scale":0.859434,"seed":8446098},
{"piece":"twig","x":2.934795,"z":-1.243087,"turn":3.739714,"scale":0.990835,"seed":4502676},
{"piece":"twig","x":-0.382245,"z":-3.690973,"turn":3.071149,"scale":0.936401,"seed":3370732},
{"piece":"twig","x":-0.129163,"z":-0.6488,"turn":3.956296,"scale":1.028541,"seed":5613670},
{"piece":"twig","x":2.972584,"z":3.801729,"turn":2.70872,"scale":1.116038,"seed":284480},
{"piece":"twig","x":-3.900382,"z":2.764252,"turn":5.222641,"scale":0.752148,"seed":3660891},
{"piece":"twig","x":-3.683108,"z":2.512941,"turn":0.205357,"scale":1.103672,"seed":6674725},
{"piece":"twig","x":-2.793549,"z":0.57444,"turn":0.527192,"scale":1.018595,"seed":8317956},
{"piece":"twig","x":-2.756769,"z":0.693943,"turn":4.688879,"scale":0.902061,"seed":8453172},
{"piece":"twig","x":0.346008,"z":2.572826,"turn":3.936881,"scale":0.679552,"seed":7106494},
{"piece":"twig","x":0.260138,"z":2.871574,"turn":5.415324,"scale":0.854121,"seed":8918228},
{"piece":"twig","x":0.802739,"z":-3.679123,"turn":0.518356,"scale":0.907438,"seed":8253328},
{"piece":"twig","x":0.60116,"z":-3.572895,"turn":3.62035,"scale":1.079756,"seed":2756339},
{"piece":"twig","x":3.801417,"z":3.766843,"turn":4.03704,"scale":0.731211,"seed":1373734},
{"piece":"twig","x":3.755329,"z":3.866274,"turn":6.108792,"scale":0.868895,"seed":2763572},
{"piece":"twig","x":-3.189496,"z":-2.509907,"turn":3.232792,"scale":1.009239,"seed":8974720},
{"piece":"twig","x":-3.105512,"z":-2.362105,"turn":5.433011,"scale":0.771859,"seed":3100796},
{"piece":"twig","x":-1.020654,"z":-3.756391,"turn":1.3826,"scale":0.822636,"seed":285615},
{"piece":"twig","x":-0.938288,"z":-3.967958,"turn":1.061986,"scale":0.958635,"seed":6826485},
{"piece":"twig","x":3.802837,"z":-3.470504,"turn":1.473118,"scale":1.179451,"seed":5590641},
{"piece":"twig","x":3.704674,"z":-3.199027,"turn":3.568183,"scale":1.209422,"seed":2787566},
{"piece":"twig","x":4.300186,"z":-3.383768,"turn":2.408649,"scale":1.145383,"seed":1177756},
{"piece":"twig","x":4.303061,"z":-3.335683,"turn":2.869654,"scale":0.720943,"seed":5422472},
{"piece":"twig","x":0.26182,"z":-4.579683,"turn":2.138294,"scale":0.684887,"seed":1000670},
{"piece":"barkflake","x":-4.512167,"z":-3.642796,"turn":4.447396,"scale":0.685532,"seed":5787349},
{"piece":"barkflake","x":-4.666356,"z":-3.467221,"turn":3.360438,"scale":0.821858,"seed":8019964},
{"piece":"barkflake","x":-4.893986,"z":-3.646108,"turn":5.02397,"scale":1.224017,"seed":1740242},
{"piece":"barkflake","x":-4.672039,"z":-3.551688,"turn":3.7855,"scale":0.770665,"seed":4076895},
{"piece":"barkflake","x":-4.771477,"z":-3.733702,"turn":0.852647,"scale":1.057766,"seed":3967004},
{"piece":"barkflake","x":-3.120974,"z":2.367846,"turn":4.872044,"scale":1.013491,"seed":8075426},
{"piece":"barkflake","x":-2.72945,"z":2.44909,"turn":4.737785,"scale":0.777724,"seed":5032364},
{"piece":"barkflake","x":-2.80463,"z":2.040865,"turn":5.28564,"scale":0.995607,"seed":5512236},
{"piece":"barkflake","x":-3.102569,"z":2.27991,"turn":3.341135,"scale":0.799307,"seed":4430779},
{"piece":"barkflake","x":-2.767216,"z":2.411714,"turn":2.126551,"scale":0.725178,"seed":2059697},
{"piece":"barkflake","x":1.501568,"z":2.433631,"turn":2.825368,"scale":0.954292,"seed":1234279},
{"piece":"barkflake","x":1.647848,"z":2.299916,"turn":0.936786,"scale":1.012773,"seed":270587},
{"piece":"barkflake","x":1.559991,"z":2.432637,"turn":2.654127,"scale":1.13138,"seed":5519532},
{"piece":"barkflake","x":1.720126,"z":2.423588,"turn":0.952539,"scale":0.730872,"seed":8081963},
{"piece":"barkflake","x":1.71787,"z":2.249844,"turn":1.903654,"scale":0.994984,"seed":4014729},
{"piece":"barkflake","x":-2.296193,"z":2.165641,"turn":2.613708,"scale":1.217317,"seed":5158458},
{"piece":"barkflake","x":-1.948382,"z":1.951317,"turn":1.444944,"scale":1.218249,"seed":2380130},
{"piece":"barkflake","x":-2.22664,"z":2.041076,"turn":1.310244,"scale":0.732838,"seed":6893304},
{"piece":"barkflake","x":-1.941742,"z":1.905731,"turn":3.222288,"scale":0.796901,"seed":3024351},
{"piece":"barkflake","x":-1.992561,"z":1.969525,"turn":1.014686,"scale":0.702173,"seed":6059261},
{"piece":"barkflake","x":-4.12308,"z":3.77153,"turn":0.541573,"scale":1.189452,"seed":470103},
{"piece":"barkflake","x":-4.376611,"z":3.912442,"turn":3.747334,"scale":0.820577,"seed":3246068},
{"piece":"barkflake","x":-4.170934,"z":3.727764,"turn":6.190619,"scale":0.8225,"seed":1923297},
{"piece":"barkflake","x":-4.232998,"z":-2.513134,"turn":3.89082,"scale":0.922079,"seed":3620669},
{"piece":"barkflake","x":-4.223657,"z":-2.530264,"turn":1.253102,"scale":1.202402,"seed":169370},
{"piece":"barkflake","x":1.38148,"z":-4.254455,"turn":3.54309,"scale":0.729155,"seed":6077874},
{"piece":"toadstool","x":3.903476,"z":0.983779,"turn":1.067422,"scale":1.166162,"seed":4597166},
{"piece":"toadstool","x":3.957216,"z":0.707327,"turn":3.847664,"scale":1.02457,"seed":6241089},
{"piece":"toadstool","x":3.878401,"z":0.89493,"turn":0.236947,"scale":0.822726,"seed":8635290},
{"piece":"toadstool","x":3.706636,"z":1.026584,"turn":2.17588,"scale":0.801968,"seed":5582805},
{"piece":"toadstool","x":-3.005625,"z":4.381913,"turn":0.978429,"scale":0.728996,"seed":2133779},
{"piece":"toadstool","x":-3.249941,"z":4.443894,"turn":0.634093,"scale":0.886535,"seed":1905049},
{"piece":"toadstool","x":-3.332504,"z":4.288674,"turn":4.128661,"scale":1.207769,"seed":6894575},
{"piece":"toadstool","x":-3.075003,"z":4.302913,"turn":3.384493,"scale":0.818455,"seed":3628890},
{"piece":"toadstool","x":3.245409,"z":-2.586439,"turn":3.153563,"scale":0.68708,"seed":3977523},
{"piece":"toadstool","x":3.220238,"z":-2.622515,"turn":4.51369,"scale":0.895543,"seed":6788658},
{"piece":"toadstool","x":3.278257,"z":-2.886313,"turn":1.857331,"scale":1.218579,"seed":8443200},
{"piece":"chanterelle","x":-3.40135,"z":1.221757,"turn":3.446279,"scale":0.675583,"seed":2708892},
{"piece":"chanterelle","x":-3.364061,"z":0.874147,"turn":0.256397,"scale":1.072584,"seed":8826289},
{"piece":"chanterelle","x":-3.404666,"z":1.227541,"turn":5.774586,"scale":0.682392,"seed":8912605},
{"piece":"chanterelle","x":2.169581,"z":0.820043,"turn":4.844972,"scale":0.784342,"seed":3926301},
{"piece":"chanterelle","x":2.484782,"z":0.799977,"turn":0.681915,"scale":0.972604,"seed":6636420},
{"piece":"chanterelle","x":2.127057,"z":0.982511,"turn":5.738663,"scale":0.683716,"seed":5199396},
{"piece":"chanterelle","x":-4.479915,"z":2.474372,"turn":1.553648,"scale":0.992092,"seed":5680418},
{"piece":"chanterelle","x":-4.322548,"z":2.287932,"turn":3.313796,"scale":0.999606,"seed":4194077},
{"piece":"chanterelle","x":-4.443296,"z":2.240889,"turn":0.385862,"scale":0.966111,"seed":4111686},
{"piece":"chanterelle","x":-4.016584,"z":0.036032,"turn":2.954724,"scale":0.677759,"seed":698578},
{"piece":"velvet","x":-3.737678,"z":-4.794086,"turn":4.964726,"scale":1.254842,"seed":1742458},
{"piece":"velvet","x":-3.592454,"z":-4.05124,"turn":0.031307,"scale":1.480491,"seed":2618145},
{"piece":"velvet","x":-3.592224,"z":-4.350489,"turn":4.174618,"scale":1.355272,"seed":3180982},
{"piece":"velvet","x":-3.880454,"z":-4.517311,"turn":1.886549,"scale":1.315904,"seed":8070593},
{"piece":"velvet","x":-3.759447,"z":-4.142974,"turn":2.725139,"scale":1.61028,"seed":8054493},
{"piece":"velvet","x":-3.154821,"z":-4.230677,"turn":5.866486,"scale":1.401039,"seed":4359212},
{"piece":"velvet","x":-3.858361,"z":-4.341099,"turn":4.804719,"scale":1.211755,"seed":3331775},
{"piece":"velvet","x":-3.95085,"z":-4.339237,"turn":6.129806,"scale":1.50065,"seed":6741034},
{"piece":"velvet","x":-3.569566,"z":-4.802754,"turn":4.941034,"scale":0.883714,"seed":346072},
{"piece":"velvet","x":2.583981,"z":-4.022916,"turn":5.936997,"scale":0.91801,"seed":6165673},
{"piece":"velvet","x":1.984438,"z":-4.777747,"turn":3.195032,"scale":1.155208,"seed":12728},
{"piece":"velvet","x":2.557343,"z":-4.209646,"turn":6.023702,"scale":1.538537,"seed":591194},
{"piece":"velvet","x":2.46551,"z":-4.619163,"turn":5.649156,"scale":1.553183,"seed":696968},
{"piece":"velvet","x":2.328319,"z":-4.038625,"turn":3.651791,"scale":1.152802,"seed":2229579},
{"piece":"velvet","x":2.034306,"z":-4.208443,"turn":3.382775,"scale":0.9729,"seed":923382},
{"piece":"velvet","x":2.200436,"z":-4.610971,"turn":0.280613,"scale":0.973296,"seed":5940958},
{"piece":"velvet","x":2.131661,"z":-4.276718,"turn":2.357545,"scale":1.072077,"seed":2640402},
{"piece":"velvet","x":1.879649,"z":-4.381078,"turn":0.238413,"scale":1.631455,"seed":6039688},
{"piece":"velvet","x":-1.049596,"z":-2.740358,"turn":3.052928,"scale":1.200032,"seed":8328709},
{"piece":"velvet","x":-0.570843,"z":-2.738685,"turn":3.981744,"scale":1.555347,"seed":3904443},
{"piece":"velvet","x":-0.556963,"z":-2.459692,"turn":3.832759,"scale":1.422137,"seed":248842},
{"piece":"velvet","x":-1.072955,"z":-2.642105,"turn":1.487506,"scale":0.884103,"seed":3689270},
{"piece":"velvet","x":-0.905908,"z":-2.291143,"turn":2.6294,"scale":1.163349,"seed":7595443},
{"piece":"velvet","x":-0.557366,"z":-2.238497,"turn":1.556875,"scale":0.900894,"seed":8840210},
{"piece":"velvet","x":-0.995441,"z":-2.462091,"turn":4.505856,"scale":0.980521,"seed":8225115},
{"piece":"velvet","x":-0.919049,"z":-2.842287,"turn":5.464807,"scale":1.227027,"seed":6467078},
{"piece":"velvet","x":-0.576407,"z":-2.183352,"turn":1.516983,"scale":1.301431,"seed":6488490},
{"piece":"velvet","x":-3.596869,"z":-4.76704,"turn":5.938808,"scale":1.165372,"seed":2923567},
{"piece":"velvet","x":-4.096614,"z":-4.444104,"turn":3.625979,"scale":1.122305,"seed":4983550},
{"piece":"velvet","x":-3.702682,"z":-4.732614,"turn":1.250279,"scale":1.507092,"seed":447750},
{"piece":"velvet","x":-3.451605,"z":-4.380842,"turn":1.350496,"scale":0.88706,"seed":5745727},
{"piece":"velvet","x":-3.405996,"z":-4.61613,"turn":0.359575,"scale":0.864742,"seed":3972104},
{"piece":"velvet","x":-4.143096,"z":-4.804438,"turn":0.788588,"scale":1.000239,"seed":4593519},
{"piece":"velvet","x":-3.84479,"z":-4.102887,"turn":0.887265,"scale":1.166151,"seed":7600145},
{"piece":"velvet","x":-4.037609,"z":-4.575443,"turn":0.615943,"scale":1.524624,"seed":4069925},
{"piece":"velvet","x":-3.577983,"z":-4.170786,"turn":4.149475,"scale":0.890882,"seed":7982494},
{"piece":"velvet","x":2.973932,"z":3.281957,"turn":3.591623,"scale":0.894961,"seed":3701757},
{"piece":"velvet","x":2.175742,"z":2.678901,"turn":5.723039,"scale":1.227282,"seed":2075526},
{"piece":"velvet","x":2.481758,"z":3.252057,"turn":2.083576,"scale":1.206091,"seed":8104209},
{"piece":"velvet","x":2.954804,"z":2.611167,"turn":3.921504,"scale":1.519874,"seed":1442169},
{"piece":"velvet","x":3.016879,"z":2.84515,"turn":0.152972,"scale":1.30534,"seed":6795590},
{"piece":"velvet","x":2.337336,"z":2.956852,"turn":5.030929,"scale":1.358233,"seed":401674},
{"piece":"velvet","x":2.429486,"z":2.64324,"turn":4.070549,"scale":1.511511,"seed":6029739},
{"piece":"velvet","x":3.008042,"z":2.981787,"turn":3.162175,"scale":1.169104,"seed":3416583},
{"piece":"velvet","x":2.584559,"z":3.290647,"turn":4.473,"scale":1.615634,"seed":4433926},
{"piece":"velvet","x":-1.158514,"z":-3.585854,"turn":4.847922,"scale":1.379106,"seed":3711314},
{"piece":"velvet","x":-0.986374,"z":-3.88873,"turn":3.871868,"scale":1.206925,"seed":1366006},
{"piece":"velvet","x":-1.42613,"z":-3.41968,"turn":1.165926,"scale":1.164867,"seed":6944756},
{"piece":"velvet","x":-0.71661,"z":-3.900331,"turn":0.140733,"scale":1.558039,"seed":5972747},
{"piece":"velvet","x":-1.207437,"z":-3.455509,"turn":2.936244,"scale":1.154769,"seed":3481363},
{"piece":"velvet","x":-1.117857,"z":-3.663033,"turn":0.072242,"scale":1.428342,"seed":3822795},
{"piece":"velvet","x":-1.553251,"z":-3.411336,"turn":5.539296,"scale":1.628199,"seed":5390485},
{"piece":"velvet","x":-1.5574,"z":-3.667031,"turn":4.925176,"scale":1.274902,"seed":1648753},
{"piece":"velvet","x":-1.380285,"z":-3.420586,"turn":5.625784,"scale":1.237341,"seed":8708406},
{"piece":"velvet","x":-2.362212,"z":-2.897642,"turn":1.428128,"scale":1.450019,"seed":7552870},
{"piece":"velvet","x":-2.890732,"z":-2.894737,"turn":3.918917,"scale":1.527075,"seed":5675230},
{"piece":"velvet","x":-2.892084,"z":-3.667125,"turn":5.667411,"scale":1.454457,"seed":4543483},
{"piece":"velvet","x":-3.692347,"z":-3.513465,"turn":4.065785,"scale":1.610333,"seed":151914},
{"piece":"velvet","x":-3.166546,"z":-3.218328,"turn":3.09622,"scale":1.361044,"seed":6753153},
{"piece":"velvet","x":-3.243629,"z":-2.932606,"turn":4.16444,"scale":1.214557,"seed":5867425},
{"piece":"velvet","x":-3.397722,"z":-3.498548,"turn":2.870818,"scale":1.242317,"seed":6999845},
{"piece":"velvet","x":-3.453939,"z":-3.10653,"turn":3.704843,"scale":1.528842,"seed":7695337},
{"piece":"velvet","x":-3.591488,"z":-3.64766,"turn":1.9582,"scale":1.013118,"seed":8501512},
{"piece":"velvet","x":2.72466,"z":-4.903564,"turn":3.154326,"scale":1.089486,"seed":4042927},
{"piece":"velvet","x":2.68628,"z":-4.813995,"turn":4.174927,"scale":1.074651,"seed":40871},
{"piece":"velvet","x":-4.271789,"z":-1.707824,"turn":0.954619,"scale":1.373635,"seed":4272250},
{"piece":"velvet","x":-3.68355,"z":-1.544501,"turn":6.157989,"scale":1.294661,"seed":2437893},
{"piece":"velvet","x":-4.484831,"z":-1.750457,"turn":3.853196,"scale":1.102869,"seed":4120574},
{"piece":"velvet","x":-3.7904,"z":-1.272103,"turn":3.965821,"scale":1.518241,"seed":1149567},
{"piece":"velvet","x":-3.730302,"z":0.566603,"turn":5.333345,"scale":1.298435,"seed":8800306},
{"piece":"velvet","x":-3.846082,"z":0.270351,"turn":3.704149,"scale":1.13366,"seed":1156828},
{"piece":"velvet","x":-3.581912,"z":0.798539,"turn":2.781339,"scale":1.008828,"seed":6362609},
{"piece":"velvet","x":-0.930911,"z":-3.225908,"turn":5.422132,"scale":1.461642,"seed":3464615},
{"piece":"velvet","x":-1.003677,"z":-3.867768,"turn":1.467033,"scale":1.479555,"seed":4197964},
{"piece":"velvet","x":-1.158105,"z":-3.784209,"turn":4.756426,"scale":1.382878,"seed":8510408},
{"piece":"velvet","x":-0.811569,"z":-3.70346,"turn":4.720814,"scale":1.055783,"seed":3682207},
{"piece":"velvet","x":-0.84497,"z":-3.731142,"turn":1.173596,"scale":1.418372,"seed":1631742},
{"piece":"velvet","x":-1.231529,"z":-3.66442,"turn":1.548239,"scale":1.550421,"seed":3323748},
{"piece":"velvet","x":-1.447567,"z":-3.342775,"turn":5.786137,"scale":1.305697,"seed":5335401},
{"piece":"velvet","x":-1.384728,"z":-3.707964,"turn":3.006337,"scale":1.380044,"seed":2064678},
{"piece":"velvet","x":-0.906469,"z":-3.673398,"turn":6.133673,"scale":0.962129,"seed":8709596},
{"piece":"velvet","x":-0.380366,"z":1.493267,"turn":2.017897,"scale":0.984154,"seed":7335681},
{"piece":"velvet","x":-0.537497,"z":1.090579,"turn":3.263914,"scale":1.622557,"seed":3685454},
{"piece":"velvet","x":-0.876536,"z":1.03972,"turn":5.108043,"scale":1.480647,"seed":5787726},
{"piece":"velvet","x":-0.537815,"z":1.014264,"turn":0.902779,"scale":1.176083,"seed":4163235},
{"piece":"velvet","x":-1.046569,"z":1.163911,"turn":4.736085,"scale":0.986589,"seed":6784710},
{"piece":"velvet","x":-0.218373,"z":1.792026,"turn":6.072869,"scale":1.495004,"seed":4431028},
{"piece":"velvet","x":-0.825952,"z":1.461283,"turn":2.528131,"scale":0.910013,"seed":7611702},
{"piece":"velvet","x":-0.70177,"z":1.235906,"turn":4.298008,"scale":1.285404,"seed":1456759},
{"piece":"velvet","x":-0.264005,"z":1.067763,"turn":3.548905,"scale":0.880517,"seed":5183639},
{"piece":"velvet","x":-0.411792,"z":-3.834431,"turn":4.912335,"scale":1.367693,"seed":8406426},
{"piece":"velvet","x":-0.816863,"z":-4.261772,"turn":4.247604,"scale":0.952658,"seed":6124925},
{"piece":"velvet","x":-0.25397,"z":-4.101477,"turn":4.73442,"scale":1.414614,"seed":5624523},
{"piece":"velvet","x":-0.535145,"z":-4.004773,"turn":6.144263,"scale":1.305098,"seed":2328706},
{"piece":"velvet","x":-0.214863,"z":-3.906275,"turn":6.202454,"scale":1.538727,"seed":7343075},
{"piece":"velvet","x":-0.83546,"z":-4.356043,"turn":4.907362,"scale":1.28188,"seed":4968147},
{"piece":"velvet","x":-0.584798,"z":-3.724826,"turn":2.295062,"scale":0.998877,"seed":3655681},
{"piece":"velvet","x":-0.269945,"z":-4.119148,"turn":3.137762,"scale":1.517297,"seed":8443448},
{"piece":"velvet","x":-0.783996,"z":-3.761384,"turn":4.310451,"scale":1.275635,"seed":2932389},
{"piece":"velvet","x":-0.659642,"z":0.899527,"turn":3.346607,"scale":1.177814,"seed":6468499},
{"piece":"velvet","x":-0.415702,"z":0.691236,"turn":4.532347,"scale":1.197942,"seed":3267172},
{"piece":"velvet","x":-0.257749,"z":-2.123566,"turn":0.681125,"scale":1.250155,"seed":8753905},
{"piece":"velvet","x":-0.31653,"z":-1.672515,"turn":3.831866,"scale":1.271358,"seed":4688085},
{"piece":"velvet","x":-0.541873,"z":-1.692907,"turn":4.145416,"scale":1.062892,"seed":4173073},
{"piece":"velvet","x":-0.420509,"z":-1.50777,"turn":2.786687,"scale":0.955215,"seed":6299955},
{"piece":"velvet","x":-0.231787,"z":-1.328894,"turn":2.848518,"scale":1.403397,"seed":731586},
{"piece":"velvet","x":-0.522425,"z":-1.910363,"turn":1.602658,"scale":1.523938,"seed":378535},
{"piece":"velvet","x":0.04923,"z":-1.838301,"turn":3.703428,"scale":1.243186,"seed":3916293},
{"piece":"velvet","x":-1.281174,"z":1.57024,"turn":3.975677,"scale":1.325358,"seed":8763303},
{"piece":"velvet","x":-1.209512,"z":0.811268,"turn":3.506748,"scale":1.282291,"seed":7517225},
{"piece":"velvet","x":-0.859539,"z":0.783966,"turn":4.329986,"scale":1.236572,"seed":6518461},
{"piece":"velvet","x":-0.911285,"z":1.453669,"turn":1.878535,"scale":1.016165,"seed":2941839},
{"piece":"velvet","x":-1.235424,"z":1.343374,"turn":5.038118,"scale":1.527785,"seed":7605601},
{"piece":"velvet","x":-0.608481,"z":1.537773,"turn":0.810989,"scale":1.445852,"seed":6484382},
{"piece":"velvet","x":-1.105153,"z":1.075351,"turn":5.670631,"scale":1.572889,"seed":7752245},
{"piece":"velvet","x":-0.815364,"z":1.2542,"turn":4.709642,"scale":1.619527,"seed":1625730},
{"piece":"velvet","x":-0.617049,"z":1.323528,"turn":1.350303,"scale":0.871183,"seed":1260597},
{"piece":"velvet","x":-1.565916,"z":1.400164,"turn":3.482453,"scale":1.433104,"seed":1809882},
{"piece":"velvet","x":-1.89632,"z":1.476407,"turn":0.504983,"scale":1.601788,"seed":6304107},
{"piece":"velvet","x":-1.569604,"z":2.211309,"turn":5.769832,"scale":1.177406,"seed":1181736},
{"piece":"velvet","x":-1.921172,"z":2.16096,"turn":5.117278,"scale":1.258825,"seed":1986569},
{"piece":"velvet","x":-1.704411,"z":1.388547,"turn":0.472434,"scale":1.443789,"seed":6116223},
{"piece":"velvet","x":-2.169396,"z":2.127335,"turn":5.58297,"scale":1.161995,"seed":1080046},
{"piece":"velvet","x":-2.055144,"z":1.764589,"turn":2.899855,"scale":1.396928,"seed":380563},
{"piece":"velvet","x":-2.328771,"z":1.891573,"turn":3.033852,"scale":0.984657,"seed":553330},
{"piece":"velvet","x":-1.866307,"z":1.385762,"turn":4.589807,"scale":1.52015,"seed":4695687},
{"piece":"velvet","x":2.01279,"z":-1.052029,"turn":5.622019,"scale":0.967853,"seed":4575865},
{"piece":"velvet","x":2.234841,"z":-1.406536,"turn":3.225562,"scale":1.558842,"seed":498317},
{"piece":"velvet","x":2.526141,"z":-0.735065,"turn":5.37169,"scale":1.059072,"seed":7847757},
{"piece":"velvet","x":2.285372,"z":-1.513562,"turn":2.897431,"scale":1.302448,"seed":8054196},
{"piece":"velvet","x":2.473747,"z":-1.208854,"turn":5.817385,"scale":1.135518,"seed":6020569},
{"piece":"velvet","x":2.679695,"z":-1.466272,"turn":2.444005,"scale":1.318623,"seed":2251215},
{"piece":"velvet","x":2.401019,"z":-1.520356,"turn":4.140303,"scale":1.093662,"seed":7152449},
{"piece":"velvet","x":2.59157,"z":-1.340779,"turn":2.196624,"scale":1.227951,"seed":2942560},
{"piece":"velvet","x":2.567204,"z":-1.251405,"turn":1.126573,"scale":0.901938,"seed":3796752},
{"piece":"velvet","x":1.981325,"z":-1.312417,"turn":3.146357,"scale":1.571025,"seed":8831822},
{"piece":"velvet","x":-1.467245,"z":2.211557,"turn":2.16767,"scale":0.967924,"seed":769322},
{"piece":"velvet","x":-1.516202,"z":2.251764,"turn":1.716346,"scale":1.073558,"seed":1658100},
{"piece":"cap","x":-3.703552,"z":4.002095,"turn":5.367112,"scale":1.246192,"seed":1702024},
{"piece":"cap","x":-4.001948,"z":4.179226,"turn":1.180462,"scale":0.838692,"seed":8631689},
{"piece":"cap","x":-4.020592,"z":4.153163,"turn":4.981868,"scale":0.815934,"seed":7596251},
{"piece":"cap","x":-3.851352,"z":4.20281,"turn":1.881468,"scale":1.21418,"seed":1692801},
{"piece":"cap","x":-0.745425,"z":-4.122879,"turn":4.26583,"scale":1.246452,"seed":3514813},
{"piece":"cap","x":-0.618263,"z":-4.05673,"turn":1.860847,"scale":0.728363,"seed":3482515},
{"piece":"cap","x":-0.708441,"z":-4.028634,"turn":5.941259,"scale":0.960119,"seed":8254902},
{"piece":"cap","x":-0.576121,"z":-4.01262,"turn":4.924981,"scale":0.739085,"seed":3529708},
{"piece":"cap","x":3.530883,"z":-2.490304,"turn":3.057149,"scale":0.912598,"seed":5263899},
{"piece":"cap","x":3.213685,"z":-2.633205,"turn":4.562355,"scale":1.18861,"seed":8295902},
{"piece":"cap","x":3.589889,"z":-2.438811,"turn":0.018437,"scale":1.067531,"seed":5134036},
{"piece":"cap","x":-2.903899,"z":-2.179248,"turn":3.93763,"scale":1.041047,"seed":6925988},
{"piece":"cap","x":-1.540414,"z":-0.820235,"turn":4.865556,"scale":1.208084,"seed":2563506},
{"piece":"sprout","x":3.564516,"z":4.898975,"turn":1.757424,"scale":0.723137,"seed":5564381},
{"piece":"sprout","x":3.437228,"z":4.881014,"turn":1.50293,"scale":1.144572,"seed":5575026},
{"piece":"sprout","x":3.366668,"z":4.768193,"turn":4.465978,"scale":1.070466,"seed":2141188},
{"piece":"sprout","x":-1.692947,"z":-0.896858,"turn":0.580367,"scale":0.747017,"seed":6614607},
{"piece":"sprout","x":1.83606,"z":3.010674,"turn":2.371379,"scale":1.221188,"seed":200106},
{"piece":"sprout","x":1.907502,"z":3.112274,"turn":0.962861,"scale":0.752754,"seed":3713126},
{"piece":"sprout","x":1.827828,"z":3.039146,"turn":0.77004,"scale":0.771354,"seed":3549962},
{"piece":"sprout","x":1.787857,"z":3.299417,"turn":3.371393,"scale":0.675941,"seed":280940},
{"piece":"sprout","x":-0.166683,"z":-0.517702,"turn":4.013325,"scale":0.817005,"seed":305898},
{"piece":"sprout","x":0.073053,"z":-0.801448,"turn":3.084,"scale":0.899425,"seed":5884097},
{"piece":"sprout","x":-0.063422,"z":-0.814764,"turn":4.30754,"scale":0.887503,"seed":7515045},
{"piece":"sprout","x":0.261423,"z":-0.628716,"turn":3.117148,"scale":0.742088,"seed":8319618},
{"piece":"sprout","x":-4.063319,"z":3.706741,"turn":0.579857,"scale":1.177802,"seed":2217832},
{"piece":"sprout","x":-3.739757,"z":3.899507,"turn":6.014031,"scale":1.203711,"seed":6325488},
{"piece":"sprout","x":-3.875313,"z":3.870449,"turn":4.036438,"scale":1.224753,"seed":2139103},
{"piece":"sprout","x":-4.010692,"z":3.856381,"turn":5.802682,"scale":1.027379,"seed":2717711},
{"piece":"sprout","x":-0.677949,"z":1.591835,"turn":3.015237,"scale":0.970955,"seed":2590892},
{"piece":"sprout","x":-0.700198,"z":1.590084,"turn":3.351963,"scale":0.822173,"seed":2892364},
{"piece":"sprout","x":-0.70856,"z":1.739623,"turn":0.984211,"scale":0.766939,"seed":2924421},
{"piece":"sprout","x":-0.541516,"z":1.831599,"turn":5.785828,"scale":0.97283,"seed":2300670},
{"piece":"sprout","x":4.221449,"z":3.376601,"turn":5.962596,"scale":1.153595,"seed":1961528},
{"piece":"pebbles","x":2.154986,"z":-1.441898,"turn":4.36016,"scale":0.843966,"seed":6625004},
{"piece":"pebbles","x":1.813401,"z":-1.308686,"turn":4.633882,"scale":0.932765,"seed":1660269},
{"piece":"pebbles","x":1.896197,"z":-1.46843,"turn":4.327873,"scale":0.766565,"seed":5818219},
{"piece":"pebbles","x":2.0734,"z":-1.439932,"turn":4.887345,"scale":1.205671,"seed":7362991},
{"piece":"pebbles","x":-3.918607,"z":-3.182115,"turn":5.890681,"scale":0.833245,"seed":3965694},
{"piece":"pebbles","x":-3.91085,"z":-3.295181,"turn":5.714501,"scale":1.131695,"seed":8602443},
{"piece":"pebbles","x":-3.878311,"z":-3.20478,"turn":1.556199,"scale":1.026155,"seed":4592137},
{"piece":"pebbles","x":-3.874479,"z":-3.548434,"turn":6.043198,"scale":0.927257,"seed":6037989},
{"piece":"pebbles","x":3.336087,"z":-4.900392,"turn":4.868872,"scale":1.117992,"seed":5303863},
{"piece":"pebbles","x":3.333148,"z":-4.832958,"turn":0.456418,"scale":0.939537,"seed":433553},
{"piece":"pebbles","x":3.311109,"z":-4.721998,"turn":1.284403,"scale":1.00581,"seed":8049184},
{"piece":"pebbles","x":3.666546,"z":-4.896269,"turn":0.191974,"scale":0.88002,"seed":4286279},
{"piece":"pebbles","x":-4.323558,"z":4.44405,"turn":5.938106,"scale":1.068309,"seed":3798660},
{"piece":"pebbles","x":-4.136774,"z":4.543006,"turn":3.529517,"scale":0.727711,"seed":8517222},
{"piece":"pebbles","x":-4.310152,"z":4.346846,"turn":2.778242,"scale":1.068346,"seed":3194846},
{"piece":"pebbles","x":-4.408839,"z":4.432601,"turn":0.219275,"scale":1.14492,"seed":6830535},
{"piece":"pebbles","x":0.125368,"z":-1.082457,"turn":0.111105,"scale":0.77596,"seed":1755069},
{"piece":"pebbles","x":0.310834,"z":-1.009543,"turn":2.316376,"scale":0.829579,"seed":2416654},
{"piece":"pebbles","x":0.341163,"z":-1.13269,"turn":0.470147,"scale":0.913017,"seed":3066004},
{"piece":"pebbles","x":0.062823,"z":-1.063239,"turn":3.657323,"scale":1.12967,"seed":4542739},
{"piece":"pebbles","x":3.346801,"z":-1.516578,"turn":0.238963,"scale":1.218788,"seed":5820309},
{"piece":"pebbles","x":3.061181,"z":-1.378244,"turn":6.117684,"scale":0.837952,"seed":1804172},
{"piece":"pebbles","x":-1.920482,"z":0.996167,"turn":2.710175,"scale":0.734632,"seed":3856969},
{"piece":"pebbles","x":-1.68339,"z":1.001843,"turn":3.399037,"scale":0.893372,"seed":5105295},
{"piece":"acorn","x":-3.793877,"z":2.150735,"turn":3.491937,"scale":0.759105,"seed":3145949},
{"piece":"acorn","x":-3.94493,"z":2.153713,"turn":0.821498,"scale":0.768759,"seed":8597987},
{"piece":"acorn","x":-3.971175,"z":1.971946,"turn":5.205914,"scale":0.907691,"seed":5566291},
{"piece":"acorn","x":4.524977,"z":3.105834,"turn":0.418987,"scale":0.792494,"seed":1261082},
{"piece":"acorn","x":4.35075,"z":3.147027,"turn":1.734631,"scale":1.16199,"seed":605691},
{"piece":"acorn","x":4.668615,"z":2.9968,"turn":3.60878,"scale":0.983543,"seed":3752683},
{"piece":"acorn","x":-0.630374,"z":2.230686,"turn":0.449929,"scale":1.120759,"seed":3819486},
{"piece":"acorn","x":-0.460002,"z":2.238317,"turn":0.784847,"scale":0.840402,"seed":2515800},
{"piece":"acorn","x":-0.333367,"z":2.236152,"turn":1.121174,"scale":1.112704,"seed":327527},
{"piece":"acorn","x":4.452632,"z":2.475692,"turn":0.886288,"scale":0.942098,"seed":5815208},
{"piece":"acorn","x":4.700164,"z":2.37837,"turn":5.37258,"scale":0.773375,"seed":695747},
{"piece":"acorn","x":4.618748,"z":2.490661,"turn":0.781262,"scale":0.855965,"seed":2438606},
{"piece":"acorn","x":-2.903716,"z":1.473471,"turn":2.807251,"scale":0.686787,"seed":162413},
{"piece":"cone","x":2.328357,"z":-2.486909,"turn":1.625269,"scale":0.674441,"seed":482293},
{"piece":"cone","x":2.203367,"z":-2.397587,"turn":5.48304,"scale":0.693654,"seed":146828},
{"piece":"cone","x":2.480163,"z":-2.309584,"turn":5.760416,"scale":0.910607,"seed":6428127},
{"piece":"cone","x":2.48102,"z":-2.482097,"turn":3.89866,"scale":0.942738,"seed":7621622},
{"piece":"cone","x":1.680663,"z":2.413901,"turn":4.969308,"scale":1.138391,"seed":3296778},
{"piece":"cone","x":1.616722,"z":2.487824,"turn":0.903496,"scale":0.72639,"seed":5512664},
{"piece":"cone","x":1.580286,"z":2.445114,"turn":0.389305,"scale":1.130189,"seed":1085152},
{"piece":"cone","x":1.570734,"z":2.735342,"turn":0.10544,"scale":0.98337,"seed":5132119},
{"piece":"cone","x":2.78913,"z":1.403582,"turn":3.727143,"scale":0.841501,"seed":2330055},
{"piece":"cone","x":2.53555,"z":1.657009,"turn":0.566817,"scale":0.954185,"seed":699375},
{"piece":"cone","x":2.820961,"z":1.482286,"turn":3.35985,"scale":1.155817,"seed":1006103},
{"piece":"cone","x":2.458059,"z":1.566053,"turn":3.578757,"scale":1.003993,"seed":682320},
{"piece":"cone","x":2.832584,"z":3.482148,"turn":1.404018,"scale":1.243722,"seed":1005283},
{"piece":"cone","x":3.074282,"z":3.509109,"turn":3.358386,"scale":0.9944,"seed":6675033},
{"piece":"cone","x":3.004984,"z":3.498364,"turn":2.021638,"scale":0.700274,"seed":1551767},
{"piece":"cone","x":3.083456,"z":3.539149,"turn":0.914947,"scale":1.222179,"seed":6768435},
{"piece":"cone","x":-3.498067,"z":3.464391,"turn":4.571586,"scale":0.804356,"seed":1375384},
{"piece":"cone","x":-3.535629,"z":3.552982,"turn":3.960853,"scale":1.035189,"seed":5950423},
{"piece":"cone","x":4.102081,"z":-3.988631,"turn":3.659555,"scale":0.804738,"seed":8833534},
{"piece":"cone","x":4.336329,"z":-3.923878,"turn":1.437117,"scale":1.08059,"seed":4620905},
{"piece":"cone","x":-3.924477,"z":-4.913648,"turn":2.91601,"scale":0.944182,"seed":1147196},
{"piece":"cone","x":4.647583,"z":-2.887696,"turn":5.418692,"scale":0.703809,"seed":5507245},
{"piece":"feather","x":-1.757563,"z":-1.466915,"turn":3.60232,"scale":1.103924,"seed":8404704},
{"piece":"feather","x":2.692267,"z":4.345778,"turn":4.956253,"scale":0.822161,"seed":4097422},
{"piece":"feather","x":-2.811418,"z":-1.702367,"turn":5.411498,"scale":0.760406,"seed":8900756},
{"piece":"feather","x":-4.080852,"z":-4.766468,"turn":1.187686,"scale":1.02102,"seed":7665427},
{"piece":"feather","x":-3.562928,"z":-4.415989,"turn":3.798353,"scale":0.85694,"seed":4346918},
{"piece":"feather","x":2.808424,"z":-1.531634,"turn":1.776156,"scale":1.248626,"seed":2068900},
{"piece":"feather","x":0.593331,"z":2.633175,"turn":1.590107,"scale":0.845907,"seed":1921078},
{"piece":"snail","x":4.100659,"z":4.044804,"turn":4.571004,"scale":1.190001,"seed":3468298},
{"piece":"snail","x":-3.792264,"z":4.825576,"turn":5.395352,"scale":0.817126,"seed":1885294},
{"piece":"snail","x":-1.906304,"z":-3.882058,"turn":4.661096,"scale":0.73893,"seed":64536},
{"piece":"snail","x":0.482997,"z":-3.487651,"turn":4.694136,"scale":1.133197,"seed":8090599},
{"piece":"ant","x":-3.279274,"z":3.112389,"turn":2.964009,"scale":0.673579,"seed":6040653},
{"piece":"ant","x":1.865236,"z":-3.985224,"turn":0.192549,"scale":1.207635,"seed":3125183},
{"piece":"ant","x":4.51647,"z":-2.738664,"turn":0.523987,"scale":1.081842,"seed":5306207},
{"piece":"ant","x":-1.221687,"z":2.385133,"turn":4.598896,"scale":1.205533,"seed":6916250},
{"piece":"ant","x":2.128966,"z":4.50591,"turn":5.084987,"scale":0.728148,"seed":2013129},
{"piece":"ant","x":3.486256,"z":4.149642,"turn":5.056856,"scale":0.710869,"seed":2537332},
{"piece":"ant","x":-3.612848,"z":-2.745885,"turn":1.122621,"scale":1.050819,"seed":3264409},
{"piece":"ant","x":-3.301216,"z":3.496794,"turn":0.356743,"scale":0.711631,"seed":3774042},
{"piece":"ant","x":-1.487501,"z":-1.148459,"turn":1.400306,"scale":0.77029,"seed":8362524},
{"piece":"beetle","x":3.004558,"z":-1.369716,"turn":1.615955,"scale":0.700197,"seed":1727247},
{"piece":"beetle","x":-4.365947,"z":2.616263,"turn":2.555096,"scale":1.237224,"seed":8561776},
{"piece":"beetle","x":-0.714885,"z":3.41174,"turn":0.825379,"scale":0.77127,"seed":1202807},
{"piece":"beetle","x":-0.23236,"z":0.532202,"turn":0.96376,"scale":1.051176,"seed":4431499},
{"piece":"beetle","x":3.517316,"z":-0.73164,"turn":0.292895,"scale":0.91085,"seed":8326528},
{"piece":"beetle","x":2.547183,"z":-1.508479,"turn":0.339654,"scale":1.139589,"seed":7791526},
{"piece":"seed","x":-0.675164,"z":1.192758,"turn":5.482144,"scale":0.99574,"seed":408194},
{"piece":"seed","x":1.510948,"z":4.066129,"turn":4.802217,"scale":1.016994,"seed":1393969},
{"piece":"seed","x":-2.687686,"z":4.70173,"turn":4.222619,"scale":0.744468,"seed":7554548},
{"piece":"seed","x":-0.343623,"z":-3.739461,"turn":3.695026,"scale":1.097094,"seed":4914582},
{"piece":"seed","x":-4.540785,"z":-4.842781,"turn":5.166319,"scale":0.931979,"seed":4513335},
{"piece":"seed","x":2.294754,"z":2.822322,"turn":3.193621,"scale":1.176388,"seed":5284149},
{"piece":"seed","x":0.335245,"z":2.937475,"turn":2.594434,"scale":0.97457,"seed":7122135},
{"piece":"seed","x":3.02962,"z":-0.593447,"turn":2.893326,"scale":0.972214,"seed":8179170},
{"piece":"seed","x":-0.359321,"z":-1.87249,"turn":3.80243,"scale":1.105432,"seed":364831},
{"piece":"seed","x":4.604708,"z":0.305696,"turn":6.045804,"scale":1.086173,"seed":8778452},
{"piece":"seed","x":1.11187,"z":4.794401,"turn":1.691594,"scale":1.005341,"seed":8286559},
{"piece":"seed","x":-2.71177,"z":-2.145564,"turn":4.75467,"scale":1.20247,"seed":7593583},
{"piece":"seed","x":-3.269124,"z":2.726613,"turn":1.793929,"scale":0.896538,"seed":1111094},
{"piece":"seed","x":3.498334,"z":4.55662,"turn":1.892002,"scale":1.032545,"seed":986460},
{"piece":"seed","x":-1.78088,"z":2.894262,"turn":4.707798,"scale":1.140114,"seed":1755716},
{"piece":"moss","x":-4.856212,"z":-3.639532,"turn":6.109851,"scale":1.069354,"seed":6622353},
{"piece":"moss","x":-4.801551,"z":-3.610083,"turn":2.644665,"scale":1.0756,"seed":6086996},
{"piece":"moss","x":-4.88323,"z":-3.422769,"turn":0.379011,"scale":0.981023,"seed":5091176},
{"piece":"moss","x":-4.66087,"z":-3.717961,"turn":4.353907,"scale":1.020309,"seed":7805663},
{"piece":"moss","x":1.544799,"z":-0.551676,"turn":4.547048,"scale":0.678502,"seed":3239668},
{"piece":"moss","x":3.134455,"z":2.422879,"turn":1.910162,"scale":1.01381,"seed":2146771},
{"piece":"moss","x":3.036905,"z":-1.356324,"turn":0.06475,"scale":0.914448,"seed":3973229},
{"piece":"moss","x":2.952955,"z":-1.015728,"turn":2.78959,"scale":0.672963,"seed":3375633},
{"piece":"moss","x":2.446792,"z":-2.499805,"turn":0.21393,"scale":0.949747,"seed":6981352},
{"piece":"moss","x":2.581926,"z":-2.468199,"turn":1.869965,"scale":1.023884,"seed":7938640},
{"piece":"moss","x":2.470637,"z":-2.183568,"turn":5.255315,"scale":1.170797,"seed":5678086},
{"piece":"moss","x":2.224201,"z":-2.179207,"turn":4.655825,"scale":0.778869,"seed":6012705},
{"piece":"moss","x":-4.257225,"z":4.200541,"turn":1.111079,"scale":0.900612,"seed":2023828},
{"piece":"moss","x":-4.427588,"z":4.03428,"turn":5.692085,"scale":1.106207,"seed":4871041},
{"piece":"moss","x":-4.401165,"z":4.188656,"turn":1.442285,"scale":0.866796,"seed":665763},
{"piece":"moss","x":-4.489139,"z":4.324437,"turn":3.834663,"scale":1.119766,"seed":8857101},
{"piece":"moss","x":-4.35032,"z":4.446091,"turn":0.382575,"scale":1.248359,"seed":5027015},
{"piece":"moss","x":-4.347504,"z":4.36509,"turn":3.154562,"scale":0.974515,"seed":2691200},
{"piece":"moss","x":3.982254,"z":-4.052655,"turn":4.280952,"scale":0.859495,"seed":5129361},
{"piece":"moss","x":4.012646,"z":-3.881099,"turn":4.691553,"scale":1.126189,"seed":163272},
{"piece":"moss","x":3.914175,"z":-4.107917,"turn":3.45676,"scale":0.722962,"seed":3803211},
{"piece":"moss","x":4.075492,"z":-3.900583,"turn":5.52061,"scale":0.998316,"seed":1722725},
{"piece":"moss","x":4.227799,"z":-4.230745,"turn":5.161693,"scale":0.803178,"seed":1800377},
{"piece":"moss","x":4.109273,"z":-3.859437,"turn":1.366744,"scale":0.807084,"seed":4568934},
{"piece":"moss","x":3.384579,"z":-2.243693,"turn":2.545111,"scale":0.916161,"seed":8873167},
{"piece":"moss","x":-1.03885,"z":1.284295,"turn":1.385046,"scale":1.092604,"seed":7328609},
{"piece":"moss","x":-1.073236,"z":1.543388,"turn":0.627563,"scale":1.067182,"seed":6545863},
{"piece":"moss","x":-1.274671,"z":1.248719,"turn":4.296274,"scale":1.20135,"seed":4463714},
{"piece":"moss","x":-1.084915,"z":1.40926,"turn":2.16132,"scale":1.226491,"seed":4101943},
{"piece":"moss","x":-0.975532,"z":1.588006,"turn":6.074169,"scale":0.911625,"seed":1405974},
{"piece":"moss","x":-1.687152,"z":-0.908477,"turn":3.048983,"scale":1.225427,"seed":3814044},
{"piece":"liverwort","x":-2.621776,"z":-4.527427,"turn":4.532566,"scale":0.794895,"seed":753272},
{"piece":"liverwort","x":-2.516094,"z":-4.352331,"turn":6.033221,"scale":0.797625,"seed":897299},
{"piece":"liverwort","x":-2.549768,"z":-4.431593,"turn":0.067053,"scale":0.741432,"seed":4465186},
{"piece":"liverwort","x":-2.572024,"z":-4.426609,"turn":1.701162,"scale":0.853568,"seed":2383935},
{"piece":"liverwort","x":-2.34803,"z":-4.540462,"turn":4.277143,"scale":1.212487,"seed":8939399},
{"piece":"liverwort","x":-2.567435,"z":-4.578617,"turn":3.595694,"scale":1.181947,"seed":439513},
{"piece":"liverwort","x":-2.478522,"z":-4.456954,"turn":3.139733,"scale":1.140364,"seed":762837},
{"piece":"liverwort","x":-1.830892,"z":-3.291165,"turn":0.603569,"scale":0.817388,"seed":1505303},
{"piece":"liverwort","x":-2.027778,"z":-3.229385,"turn":0.981008,"scale":1.145563,"seed":5945515},
{"piece":"liverwort","x":-1.848019,"z":-3.091313,"turn":3.720932,"scale":1.166574,"seed":7301791},
{"piece":"liverwort","x":-1.720953,"z":-3.297845,"turn":5.113802,"scale":0.899462,"seed":639827},
{"piece":"liverwort","x":-1.726488,"z":-3.131353,"turn":0.53819,"scale":0.849065,"seed":4863644},
{"piece":"liverwort","x":-1.990702,"z":-2.980603,"turn":1.513819,"scale":0.947204,"seed":158211},
{"piece":"liverwort","x":-1.824199,"z":-3.318774,"turn":1.221598,"scale":0.795845,"seed":6328939},
{"piece":"liverwort","x":-4.338203,"z":4.143657,"turn":2.637637,"scale":1.224772,"seed":3207357},
{"piece":"liverwort","x":-4.373237,"z":4.301486,"turn":1.801076,"scale":0.79617,"seed":351575},
{"piece":"liverwort","x":-3.980041,"z":4.286338,"turn":3.551136,"scale":0.712739,"seed":1390534},
{"piece":"liverwort","x":-4.27535,"z":4.201591,"turn":0.749906,"scale":0.892825,"seed":4511566},
{"piece":"liverwort","x":-4.23398,"z":4.347721,"turn":5.004315,"scale":1.203393,"seed":8962813},
{"piece":"liverwort","x":-4.056791,"z":4.323058,"turn":1.961527,"scale":1.061714,"seed":6161674},
{"piece":"liverwort","x":-4.285208,"z":4.267551,"turn":5.348195,"scale":0.677776,"seed":1917641},
{"piece":"liverwort","x":-3.798467,"z":-0.137813,"turn":1.406723,"scale":0.988232,"seed":408092},
{"piece":"liverwort","x":-3.843484,"z":-0.184383,"turn":0.343881,"scale":0.689273,"seed":8772483},
{"piece":"lichen","x":3.863857,"z":3.469696,"turn":0.788833,"scale":1.083694,"seed":6299521},
{"piece":"lichen","x":3.946456,"z":3.224242,"turn":3.854595,"scale":0.882267,"seed":4515793},
{"piece":"lichen","x":4.158762,"z":3.288963,"turn":1.47675,"scale":1.009842,"seed":7624707},
{"piece":"lichen","x":4.092405,"z":3.452828,"turn":0.356613,"scale":0.843818,"seed":6598376},
{"piece":"lichen","x":-4.526732,"z":1.66899,"turn":0.55738,"scale":0.916792,"seed":6920037},
{"piece":"lichen","x":-4.600804,"z":1.803098,"turn":2.481545,"scale":1.202349,"seed":1987232},
{"piece":"lichen","x":-4.486167,"z":1.969707,"turn":0.21594,"scale":0.695473,"seed":5980045},
{"piece":"lichen","x":-4.240965,"z":1.692574,"turn":3.399321,"scale":0.663001,"seed":7089409},
{"piece":"lichen","x":-4.47268,"z":-1.621383,"turn":0.816295,"scale":0.743337,"seed":2545275},
{"piece":"lichen","x":-4.648022,"z":-1.60394,"turn":1.444241,"scale":1.023904,"seed":7236779},
{"piece":"lichen","x":-4.88947,"z":-1.658292,"turn":5.745283,"scale":0.991761,"seed":2640110},
{"piece":"lichen","x":-4.643681,"z":-1.74496,"turn":1.484802,"scale":1.024482,"seed":6821177},
{"piece":"lichen","x":-0.577061,"z":-3.198695,"turn":0.444032,"scale":0.671106,"seed":8044750},
{"piece":"lichen","x":-0.710974,"z":-3.061813,"turn":3.969653,"scale":1.0761,"seed":1620592},
{"piece":"lichen","x":-0.506339,"z":-2.9923,"turn":4.713412,"scale":1.213384,"seed":88382},
{"piece":"lichen","x":-0.4044,"z":-3.163314,"turn":1.711399,"scale":1.004108,"seed":6030547},
{"piece":"needles","x":-4.811602,"z":-4.729801,"turn":3.019362,"scale":1.133156,"seed":819943},
{"piece":"needles","x":-4.782882,"z":-4.289311,"turn":4.776744,"scale":1.002424,"seed":7725112},
{"piece":"needles","x":-4.818453,"z":-3.861602,"turn":0.566376,"scale":0.967452,"seed":4547732},
{"piece":"needles","x":-4.80117,"z":-3.555611,"turn":1.632144,"scale":0.988594,"seed":5511844},
{"piece":"needles","x":-4.89826,"z":-2.923462,"turn":0.679264,"scale":0.92192,"seed":7097992},
{"piece":"needles","x":-4.75202,"z":-2.647971,"turn":5.876637,"scale":1.18529,"seed":1198154},
{"piece":"needles","x":-4.667828,"z":-2.168966,"turn":5.218001,"scale":1.115096,"seed":831751},
{"piece":"needles","x":-4.803572,"z":-1.831549,"turn":0.216051,"scale":1.153865,"seed":6304395},
{"piece":"needles","x":-4.676873,"z":-1.305827,"turn":1.781917,"scale":1.269336,"seed":7486472},
{"piece":"needles","x":-4.887299,"z":-0.980491,"turn":1.978922,"scale":0.991281,"seed":1103459},
{"piece":"needles","x":-4.898262,"z":-0.559365,"turn":6.222796,"scale":0.967527,"seed":8335907},
{"piece":"needles","x":-4.660265,"z":0.940212,"turn":5.574315,"scale":1.15587,"seed":1902336},
{"piece":"needles","x":-4.741387,"z":1.165392,"turn":1.195113,"scale":1.195386,"seed":4274636},
{"piece":"needles","x":-4.770584,"z":1.790136,"turn":0.478609,"scale":1.102628,"seed":6889239},
{"piece":"needles","x":-4.756363,"z":2.254637,"turn":6.045868,"scale":1.005487,"seed":2244030},
{"piece":"needles","x":-4.827283,"z":2.736858,"turn":2.123404,"scale":1.088433,"seed":7619958},
{"piece":"needles","x":-4.747647,"z":3.115589,"turn":0.224322,"scale":1.078453,"seed":1054995},
{"piece":"needles","x":-4.674679,"z":3.482146,"turn":5.325431,"scale":0.943013,"seed":813908},
{"piece":"needles","x":-4.782418,"z":3.790899,"turn":1.563282,"scale":1.215847,"seed":1079464},
{"piece":"needles","x":-4.69704,"z":4.232635,"turn":3.70539,"scale":0.920191,"seed":1302507},
{"piece":"needles","x":-4.741439,"z":4.777636,"turn":4.383532,"scale":1.033805,"seed":1679509},
{"piece":"needles","x":-4.298355,"z":-4.690726,"turn":2.045437,"scale":1.044006,"seed":6832170},
{"piece":"needles","x":-4.432391,"z":-4.423758,"turn":0.127239,"scale":1.077565,"seed":3525376},
{"piece":"needles","x":-4.32313,"z":-4.049825,"turn":4.318426,"scale":1.042369,"seed":7235659},
{"piece":"needles","x":-4.353781,"z":-3.471728,"turn":6.047818,"scale":1.172998,"seed":357752},
{"piece":"needles","x":-4.38752,"z":-3.107261,"turn":1.38308,"scale":0.962661,"seed":4673838},
{"piece":"needles","x":-4.220888,"z":-2.514644,"turn":2.707447,"scale":1.066947,"seed":3555191},
{"piece":"needles","x":-4.298457,"z":-2.311944,"turn":5.367187,"scale":0.990824,"seed":7073999},
{"piece":"needles","x":-4.261196,"z":-1.690609,"turn":0.564588,"scale":1.084428,"seed":5585201},
{"piece":"needles","x":-4.277558,"z":-1.203139,"turn":5.093092,"scale":1.235874,"seed":4815475},
{"piece":"needles","x":-4.342974,"z":-0.947901,"turn":3.356018,"scale":1.264525,"seed":5241693},
{"piece":"needles","x":-4.263713,"z":-0.473276,"turn":4.187983,"scale":1.098843,"seed":7553860},
{"piece":"needles","x":-4.235345,"z":0.477158,"turn":5.883866,"scale":1.254494,"seed":2044764},
{"piece":"needles","x":-4.459196,"z":0.748579,"turn":0.310888,"scale":1.093745,"seed":3975106},
{"piece":"needles","x":-4.22674,"z":1.355771,"turn":0.201075,"scale":0.945218,"seed":1319218},
{"piece":"needles","x":-4.237358,"z":1.630533,"turn":3.539441,"scale":0.91171,"seed":4978081},
{"piece":"needles","x":-4.387332,"z":2.210153,"turn":5.304044,"scale":0.988055,"seed":6376586},
{"piece":"needles","x":-4.405307,"z":2.473954,"turn":3.97361,"scale":1.26745,"seed":1043180},
{"piece":"needles","x":-4.319101,"z":3.08712,"turn":2.534874,"scale":1.062003,"seed":37444},
{"piece":"needles","x":-4.249176,"z":3.476925,"turn":0.124814,"scale":0.918465,"seed":2005471},
{"piece":"needles","x":-4.289079,"z":3.95516,"turn":3.692447,"scale":1.019264,"seed":919964},
{"piece":"needles","x":-4.347775,"z":4.263923,"turn":3.230496,"scale":1.03536,"seed":2903678},
{"piece":"needles","x":-4.468651,"z":4.709904,"turn":0.016251,"scale":1.212186,"seed":8406995},
{"piece":"needles","x":-4.015796,"z":-4.725579,"turn":2.877676,"scale":1.165444,"seed":8491582},
{"piece":"needles","x":-3.78348,"z":-4.413795,"turn":3.432843,"scale":1.168411,"seed":3671504},
{"piece":"needles","x":-3.937106,"z":-4.02409,"turn":2.498982,"scale":1.047724,"seed":2215396},
{"piece":"needles","x":-4.007596,"z":-3.468763,"turn":0.675883,"scale":1.203593,"seed":1404741},
{"piece":"needles","x":-4.029512,"z":-2.955529,"turn":0.166022,"scale":1.164926,"seed":1291488},
{"piece":"needles","x":-3.965835,"z":-2.548385,"turn":2.109656,"scale":1.219682,"seed":2805624},
{"piece":"needles","x":-4.02707,"z":-2.089702,"turn":2.603353,"scale":1.009587,"seed":7869708},
{"piece":"needles","x":-3.818809,"z":-1.728767,"turn":1.556694,"scale":1.126068,"seed":4238098},
{"piece":"needles","x":-3.779388,"z":-1.37481,"turn":1.787948,"scale":1.117235,"seed":1523199},
{"piece":"needles","x":-4.000128,"z":-0.987867,"turn":4.98287,"scale":1.255043,"seed":1308018},
{"piece":"needles","x":-3.972839,"z":-0.500428,"turn":4.996183,"scale":1.10219,"seed":1736882},
{"piece":"needles","x":-3.781949,"z":0.459405,"turn":1.622822,"scale":1.002278,"seed":5165635},
{"piece":"needles","x":-3.903638,"z":0.790255,"turn":4.580811,"scale":1.11964,"seed":8902059},
{"piece":"needles","x":-3.817542,"z":1.433387,"turn":2.76646,"scale":1.13512,"seed":3325945},
{"piece":"needles","x":-3.817142,"z":1.74446,"turn":2.855256,"scale":0.935093,"seed":4911107},
{"piece":"needles","x":-3.88172,"z":2.035041,"turn":3.605477,"scale":1.240057,"seed":6038124},
{"piece":"needles","x":-4.045723,"z":2.620348,"turn":1.894316,"scale":1.103517,"seed":2818416},
{"piece":"needles","x":-3.930876,"z":3.082572,"turn":1.558354,"scale":1.171184,"seed":2768873},
{"piece":"needles","x":-3.801303,"z":3.358642,"turn":3.386479,"scale":1.038253,"seed":2390713},
{"piece":"needles","x":-3.927692,"z":3.865518,"turn":6.17432,"scale":1.255049,"seed":2175638},
{"piece":"needles","x":-4.051617,"z":4.285305,"turn":2.510603,"scale":1.215762,"seed":8832665},
{"piece":"needles","x":-4.011489,"z":4.797858,"turn":6.121061,"scale":1.192907,"seed":3142370},
{"piece":"needles","x":-3.535266,"z":-4.893151,"turn":0.353844,"scale":0.917158,"seed":4785074},
{"piece":"needles","x":-3.360346,"z":-4.481579,"turn":2.84124,"scale":0.94262,"seed":2709725},
{"piece":"needles","x":-3.476176,"z":-3.885291,"turn":4.195996,"scale":1.145072,"seed":8670085},
{"piece":"needles","x":-3.466625,"z":-3.384376,"turn":1.92458,"scale":1.058505,"seed":2334236},
{"piece":"needles","x":-3.379679,"z":-3.033661,"turn":1.706702,"scale":1.131272,"seed":364118},
{"piece":"needles","x":-3.350427,"z":-2.632392,"turn":6.18448,"scale":0.989174,"seed":8909968},
{"piece":"needles","x":-3.387761,"z":-2.189728,"turn":5.412332,"scale":1.196149,"seed":6001653},
{"piece":"needles","x":-3.457954,"z":-1.686082,"turn":2.823481,"scale":1.17439,"seed":3063062},
{"piece":"needles","x":-3.489937,"z":-1.278631,"turn":0.903606,"scale":1.005713,"seed":453031},
{"piece":"needles","x":-3.381134,"z":-0.801892,"turn":3.172236,"scale":1.044852,"seed":4696956},
{"piece":"needles","x":-3.38554,"z":-0.385619,"turn":1.705621,"scale":1.149106,"seed":8386323},
{"piece":"needles","x":-3.524503,"z":0.572136,"turn":3.470027,"scale":1.195396,"seed":814174},
{"piece":"needles","x":-3.436503,"z":0.932812,"turn":5.380732,"scale":1.117769,"seed":2597724},
{"piece":"needles","x":-3.395268,"z":1.286683,"turn":1.278187,"scale":1.215548,"seed":3580245},
{"piece":"needles","x":-3.614047,"z":1.643593,"turn":3.499786,"scale":1.269258,"seed":835734},
{"piece":"needles","x":-3.436311,"z":2.048452,"turn":3.347501,"scale":1.189695,"seed":1887404},
{"piece":"needles","x":-3.419169,"z":2.683033,"turn":0.158399,"scale":1.240753,"seed":5532732},
{"piece":"needles","x":-3.569364,"z":3.141214,"turn":0.074366,"scale":0.920104,"seed":6081219},
{"piece":"needles","x":-3.518806,"z":3.412594,"turn":4.847076,"scale":0.971912,"seed":3217222},
{"piece":"needles","x":-3.56461,"z":3.886661,"turn":5.318876,"scale":1.061171,"seed":5502557},
{"piece":"needles","x":-3.464684,"z":4.360524,"turn":0.841764,"scale":0.940809,"seed":249794},
{"piece":"needles","x":-3.560416,"z":4.646188,"turn":1.890838,"scale":1.067371,"seed":594041},
{"piece":"needles","x":-3.134069,"z":-4.827985,"turn":3.985143,"scale":1.225988,"seed":3533268},
{"piece":"needles","x":-2.949784,"z":-4.284516,"turn":1.999345,"scale":1.030169,"seed":4953611},
{"piece":"needles","x":-3.182502,"z":-3.788505,"turn":5.081306,"scale":1.017457,"seed":6300054},
{"piece":"needles","x":-3.178134,"z":-3.385426,"turn":5.647713,"scale":1.112409,"seed":8893909},
{"piece":"needles","x":-3.054991,"z":-3.041147,"turn":3.372479,"scale":1.088439,"seed":4255297},
{"piece":"needles","x":-3.02758,"z":-2.575356,"turn":4.089871,"scale":1.135435,"seed":3220873},
{"piece":"needles","x":-3.017467,"z":-2.306026,"turn":2.678293,"scale":0.935399,"seed":4709854},
{"piece":"needles","x":-2.91721,"z":-1.81235,"turn":2.077592,"scale":0.963432,"seed":5366614},
{"piece":"needles","x":-2.964006,"z":-1.180542,"turn":2.908132,"scale":1.107371,"seed":2309933},
{"piece":"needles","x":-3.10088,"z":-0.836573,"turn":1.179593,"scale":1.263949,"seed":7816930},
{"piece":"needles","x":-3.068808,"z":-0.416302,"turn":5.623078,"scale":1.117365,"seed":4056519},
{"piece":"needles","x":-3.012188,"z":0.562745,"turn":1.305975,"scale":1.080022,"seed":4475002},
{"piece":"needles","x":-2.953651,"z":0.916193,"turn":5.568154,"scale":1.127125,"seed":4124636},
{"piece":"needles","x":-3.072769,"z":1.280087,"turn":5.075261,"scale":1.13167,"seed":3330556},
{"piece":"needles","x":-2.928201,"z":1.645035,"turn":3.465869,"scale":1.026988,"seed":1677936},
{"piece":"needles","x":-2.93258,"z":2.19959,"turn":3.2003,"scale":1.234045,"seed":1524298},
{"piece":"needles","x":-3.090086,"z":2.729892,"turn":3.974288,"scale":1.251069,"seed":563160},
{"piece":"needles","x":-3.064645,"z":2.994011,"turn":2.818228,"scale":0.979951,"seed":8314137},
{"piece":"needles","x":-3.163007,"z":3.525371,"turn":4.949062,"scale":0.91939,"seed":7042936},
{"piece":"needles","x":-2.921014,"z":3.788589,"turn":1.40966,"scale":1.022683,"seed":5216794},
{"piece":"needles","x":-3.014515,"z":4.469104,"turn":2.674941,"scale":0.912475,"seed":5438997},
{"piece":"needles","x":-2.946421,"z":4.721538,"turn":5.958207,"scale":1.112135,"seed":7483801},
{"piece":"needles","x":-2.545986,"z":-4.831153,"turn":0.163287,"scale":1.020145,"seed":2966412},
{"piece":"needles","x":-2.741282,"z":-4.416467,"turn":0.81353,"scale":0.985065,"seed":3600700},
{"piece":"needles","x":-2.481586,"z":-3.822103,"turn":1.282243,"scale":0.975456,"seed":7337811},
{"piece":"needles","x":-2.673051,"z":-3.529092,"turn":1.119911,"scale":0.995049,"seed":7183160},
{"piece":"needles","x":-2.662681,"z":-2.92748,"turn":3.699882,"scale":1.248485,"seed":240079},
{"piece":"needles","x":-2.550246,"z":-2.700772,"turn":2.99806,"scale":1.006545,"seed":1917246},
{"piece":"needles","x":-2.515704,"z":-2.056047,"turn":3.45383,"scale":1.220364,"seed":7583904},
{"piece":"needles","x":-2.546008,"z":-1.869692,"turn":0.724472,"scale":1.136255,"seed":1537706},
{"piece":"needles","x":-2.711988,"z":-1.192578,"turn":2.695306,"scale":1.167885,"seed":336041},
{"piece":"needles","x":-2.509333,"z":-0.842542,"turn":0.744532,"scale":0.970167,"seed":7757945},
{"piece":"needles","x":-2.571994,"z":-0.412893,"turn":6.25642,"scale":0.960867,"seed":1810882},
{"piece":"needles","x":-2.578245,"z":0.407142,"turn":4.889162,"scale":0.949383,"seed":7108520},
{"piece":"needles","x":-2.513666,"z":0.994084,"turn":3.850972,"scale":1.079772,"seed":7356258},
{"piece":"needles","x":-2.535247,"z":1.364811,"turn":3.95797,"scale":1.173855,"seed":6080970},
{"piece":"needles","x":-2.692301,"z":1.606946,"turn":4.392208,"scale":0.987212,"seed":7578164},
{"piece":"needles","x":-2.521914,"z":2.220144,"turn":4.544007,"scale":1.067568,"seed":6278165},
{"piece":"needles","x":-2.739825,"z":2.705432,"turn":5.703632,"scale":1.155816,"seed":4867767},
{"piece":"needles","x":-2.735205,"z":3.178853,"turn":5.396194,"scale":1.018838,"seed":3436120},
{"piece":"needles","x":-2.691482,"z":3.579785,"turn":0.186335,"scale":1.180132,"seed":187272},
{"piece":"needles","x":-2.535792,"z":3.877382,"turn":1.031885,"scale":1.049752,"seed":226485},
{"piece":"needles","x":-2.530023,"z":4.356829,"turn":2.452543,"scale":1.041379,"seed":909067},
{"piece":"needles","x":-2.564906,"z":4.694961,"turn":1.998584,"scale":1.02457,"seed":3464988},
{"piece":"needles","x":-2.167096,"z":-4.795119,"turn":5.414731,"scale":1.127068,"seed":7845732},
{"piece":"needles","x":-2.310246,"z":-4.32236,"turn":4.640033,"scale":1.068715,"seed":6018503},
{"piece":"needles","x":-2.311197,"z":-3.846738,"turn":1.432322,"scale":1.191506,"seed":1499078},
{"piece":"needles","x":-2.246614,"z":-3.439345,"turn":1.896382,"scale":1.010788,"seed":3293992},
{"piece":"needles","x":-2.267623,"z":-2.950267,"turn":4.118795,"scale":1.186514,"seed":324685},
{"piece":"needles","x":-2.250384,"z":-2.519069,"turn":2.609176,"scale":1.136124,"seed":1014423},
{"piece":"needles","x":-2.155145,"z":-2.089894,"turn":0.368934,"scale":1.155895,"seed":1262476},
{"piece":"needles","x":-2.135959,"z":-1.601805,"turn":3.028296,"scale":1.189712,"seed":2699335},
{"piece":"needles","x":-2.232042,"z":-1.17143,"turn":0.89572,"scale":0.95802,"seed":8939916},
{"piece":"needles","x":-2.090851,"z":-0.812377,"turn":5.874048,"scale":1.116881,"seed":5255994},
{"piece":"needles","x":-2.15388,"z":-0.529888,"turn":5.54168,"scale":1.1563,"seed":5851000},
{"piece":"needles","x":-2.105309,"z":0.745311,"turn":4.219706,"scale":1.241281,"seed":3414667},
{"piece":"needles","x":-2.288392,"z":1.362785,"turn":3.770626,"scale":1.044556,"seed":6997009},
{"piece":"needles","x":-2.169611,"z":1.687899,"turn":5.595191,"scale":0.927187,"seed":47329},
{"piece":"needles","x":-2.274125,"z":2.265324,"turn":2.793361,"scale":1.261288,"seed":4011027},
{"piece":"needles","x":-2.224427,"z":2.505305,"turn":5.985524,"scale":0.967465,"seed":5270706},
{"piece":"needles","x":-2.281546,"z":3.020383,"turn":3.938761,"scale":1.166632,"seed":7355598},
{"piece":"needles","x":-2.223573,"z":3.415929,"turn":1.976617,"scale":1.192703,"seed":8700531},
{"piece":"needles","x":-2.249958,"z":3.856534,"turn":1.176167,"scale":1.035923,"seed":3359790},
{"piece":"needles","x":-2.189132,"z":4.296689,"turn":0.315193,"scale":1.013813,"seed":1349740},
{"piece":"needles","x":-2.149021,"z":4.687488,"turn":1.875245,"scale":1.218226,"seed":2947726},
{"piece":"needles","x":-1.873102,"z":-4.729809,"turn":4.91141,"scale":1.064385,"seed":1248020},
{"piece":"needles","x":-1.772583,"z":-4.218187,"turn":5.357213,"scale":1.091122,"seed":5743343},
{"piece":"needles","x":-1.822582,"z":-3.909003,"turn":1.856639,"scale":0.987966,"seed":5281896},
{"piece":"needles","x":-1.669404,"z":-3.485854,"turn":4.145782,"scale":0.936846,"seed":3760243},
{"piece":"needles","x":-1.786791,"z":-3.176936,"turn":3.238696,"scale":0.93941,"seed":4186631},
{"piece":"needles","x":-1.702709,"z":-2.559178,"turn":5.713528,"scale":1.044779,"seed":6102428},
{"piece":"needles","x":-1.717898,"z":-2.056559,"turn":2.292185,"scale":1.262786,"seed":8405822},
{"piece":"needles","x":-1.785918,"z":-1.66082,"turn":1.772813,"scale":0.91915,"seed":2054397},
{"piece":"needles","x":-1.616813,"z":-1.227532,"turn":5.535903,"scale":1.107827,"seed":4097750},
{"piece":"needles","x":-1.851269,"z":-0.844282,"turn":2.389591,"scale":1.243091,"seed":6383242},
{"piece":"needles","x":-1.688652,"z":-0.566876,"turn":2.009071,"scale":1.16587,"seed":2929413},
{"piece":"needles","x":-1.631253,"z":0.552627,"turn":1.743223,"scale":1.084408,"seed":2109570},
{"piece":"needles","x":-1.620323,"z":0.956864,"turn":1.656669,"scale":0.925134,"seed":6939847},
{"piece":"needles","x":-1.677002,"z":1.424637,"turn":1.247043,"scale":0.987927,"seed":8518403},
{"piece":"needles","x":-1.709492,"z":1.602965,"turn":0.20524,"scale":1.13247,"seed":179857},
{"piece":"needles","x":-1.65718,"z":2.178262,"turn":2.379908,"scale":0.95102,"seed":5139117},
{"piece":"needles","x":-1.634463,"z":2.497985,"turn":5.008649,"scale":1.219589,"seed":1687482},
{"piece":"needles","x":-1.784094,"z":3.010021,"turn":0.097826,"scale":1.158134,"seed":6963504},
{"piece":"needles","x":-1.799629,"z":3.389179,"turn":6.188303,"scale":1.213002,"seed":1241906},
{"piece":"needles","x":-1.770745,"z":3.86884,"turn":1.145325,"scale":1.011078,"seed":7777216},
{"piece":"needles","x":-1.803168,"z":4.474988,"turn":5.139398,"scale":1.020226,"seed":7308722},
{"piece":"needles","x":-1.825064,"z":4.852986,"turn":4.92427,"scale":1.227224,"seed":8798737},
{"piece":"needles","x":-1.383231,"z":-4.886591,"turn":6.247201,"scale":0.956792,"seed":8247647},
{"piece":"needles","x":-1.197511,"z":-4.288287,"turn":4.68488,"scale":1.107304,"seed":1946156},
{"piece":"needles","x":-1.228504,"z":-3.933309,"turn":2.359943,"scale":1.062927,"seed":95949},
{"piece":"needles","x":-1.403401,"z":-3.453847,"turn":5.427195,"scale":1.041174,"seed":6066218},
{"piece":"needles","x":-1.436423,"z":-2.941342,"turn":4.69308,"scale":1.250475,"seed":2556852},
{"piece":"needles","x":-1.391587,"z":-2.688316,"turn":5.54154,"scale":0.915205,"seed":7368466},
{"piece":"needles","x":-1.351388,"z":-2.154767,"turn":2.670688,"scale":1.199091,"seed":6033972},
{"piece":"needles","x":-1.213907,"z":-1.726695,"turn":4.795451,"scale":1.229745,"seed":8331907},
{"piece":"needles","x":-1.295403,"z":-1.26242,"turn":0.777454,"scale":0.976818,"seed":6045493},
{"piece":"needles","x":-1.32651,"z":-0.973508,"turn":2.547088,"scale":0.931036,"seed":4610690},
{"piece":"needles","x":-1.22892,"z":-0.518502,"turn":1.124719,"scale":0.991151,"seed":8334068},
{"piece":"needles","x":-1.168551,"z":0.880835,"turn":2.917018,"scale":1.096356,"seed":2563896},
{"piece":"needles","x":-1.187124,"z":1.439454,"turn":5.75949,"scale":1.052755,"seed":1440910},
{"piece":"needles","x":-1.346286,"z":1.637065,"turn":0.629741,"scale":1.264597,"seed":4266177},
{"piece":"needles","x":-1.289025,"z":2.226757,"turn":0.735342,"scale":0.958495,"seed":8674610},
{"piece":"needles","x":-1.242821,"z":2.73636,"turn":1.129161,"scale":1.016893,"seed":1756450},
{"piece":"needles","x":-1.332055,"z":2.932444,"turn":3.84855,"scale":1.217213,"seed":3383455},
{"piece":"needles","x":-1.330054,"z":3.402026,"turn":2.314764,"scale":1.128375,"seed":6909051},
{"piece":"needles","x":-1.393105,"z":3.906789,"turn":2.741253,"scale":1.021926,"seed":5228637},
{"piece":"needles","x":-1.192156,"z":4.225229,"turn":5.759954,"scale":1.123936,"seed":5883876},
{"piece":"needles","x":-1.392145,"z":4.65054,"turn":3.555652,"scale":1.196864,"seed":607889},
{"piece":"needles","x":-0.854413,"z":-4.813891,"turn":2.581701,"scale":1.003472,"seed":3649756},
{"piece":"needles","x":-0.946186,"z":-4.277476,"turn":4.258215,"scale":1.159069,"seed":4249375},
{"piece":"needles","x":-0.968032,"z":-3.874343,"turn":1.991308,"scale":1.267752,"seed":5121918},
{"piece":"needles","x":-0.940432,"z":-3.377693,"turn":4.280598,"scale":1.050899,"seed":1923538},
{"piece":"needles","x":-0.815162,"z":-3.051126,"turn":1.068244,"scale":1.039847,"seed":3680167},
{"piece":"needles","x":-0.807865,"z":-2.699196,"turn":2.57651,"scale":0.942722,"seed":1486440},
{"piece":"needles","x":-0.899561,"z":-2.224261,"turn":3.299064,"scale":1.009882,"seed":1314166},
{"piece":"needles","x":-0.883273,"z":-1.63864,"turn":0.385632,"scale":1.079139,"seed":3348208},
{"piece":"needles","x":-0.853203,"z":-1.228024,"turn":5.66485,"scale":1.093298,"seed":1184040},
{"piece":"needles","x":-0.959294,"z":-0.760364,"turn":4.359188,"scale":1.153631,"seed":5372963},
{"piece":"needles","x":-0.898541,"z":-0.494839,"turn":3.044112,"scale":1.012672,"seed":574900},
{"piece":"needles","x":-0.857424,"z":0.358654,"turn":2.930833,"scale":1.077535,"seed":4948171},
{"piece":"needles","x":-0.997243,"z":0.930809,"turn":5.683074,"scale":0.914767,"seed":4996577},
{"piece":"needles","x":-0.732804,"z":1.429569,"turn":3.442705,"scale":0.954635,"seed":6286135},
{"piece":"needles","x":-0.84805,"z":1.824745,"turn":6.039515,"scale":0.961397,"seed":56229},
{"piece":"needles","x":-0.837961,"z":2.202522,"turn":2.233644,"scale":0.943008,"seed":4319891},
{"piece":"needles","x":-0.935338,"z":2.501411,"turn":1.559959,"scale":1.070114,"seed":3340671},
{"piece":"needles","x":-0.971866,"z":2.94758,"turn":2.227886,"scale":1.195594,"seed":5850887},
{"piece":"needles","x":-0.977344,"z":3.548871,"turn":1.579987,"scale":1.13855,"seed":3948763},
{"piece":"needles","x":-0.823862,"z":3.82344,"turn":4.771705,"scale":1.135646,"seed":4472340},
{"piece":"needles","x":-0.764709,"z":4.332242,"turn":0.563972,"scale":1.091497,"seed":8834947},
{"piece":"needles","x":-0.964879,"z":4.815809,"turn":2.306462,"scale":1.024999,"seed":1965058},
{"piece":"needles","x":-0.504059,"z":-4.648096,"turn":4.396126,"scale":1.213985,"seed":2721571},
{"piece":"needles","x":-0.539843,"z":-4.461185,"turn":3.931458,"scale":0.915563,"seed":899122},
{"piece":"needles","x":-0.33892,"z":-3.82588,"turn":1.186015,"scale":1.088998,"seed":4894096},
{"piece":"needles","x":-0.307543,"z":-3.56071,"turn":4.554592,"scale":0.938529,"seed":4047096},
{"piece":"needles","x":-0.548147,"z":-3.033365,"turn":1.664854,"scale":1.07174,"seed":4802064},
{"piece":"needles","x":-0.507093,"z":-2.510338,"turn":3.933867,"scale":1.107291,"seed":1510721},
{"piece":"needles","x":-0.378321,"z":-2.046391,"turn":4.773843,"scale":1.122058,"seed":1779623},
{"piece":"needles","x":-0.373903,"z":-1.648936,"turn":5.482438,"scale":1.230152,"seed":3930379},
{"piece":"needles","x":-0.393275,"z":-1.409284,"turn":0.598771,"scale":1.100881,"seed":6164639},
{"piece":"needles","x":-0.535829,"z":-0.906929,"turn":4.872023,"scale":0.94129,"seed":2429408},
{"piece":"needles","x":-0.424235,"z":-0.428992,"turn":2.048656,"scale":1.000316,"seed":5312719},
{"piece":"needles","x":-0.568865,"z":0.986112,"turn":0.438868,"scale":1.145795,"seed":7973873},
{"piece":"needles","x":-0.493426,"z":1.184282,"turn":0.791033,"scale":0.969785,"seed":3334204},
{"piece":"needles","x":-0.49629,"z":1.756716,"turn":1.66545,"scale":0.969939,"seed":7074748},
{"piece":"needles","x":-0.427296,"z":2.245257,"turn":1.752832,"scale":1.086201,"seed":6304262},
{"piece":"needles","x":-0.423383,"z":2.489927,"turn":3.678388,"scale":1.269966,"seed":1035329},
{"piece":"needles","x":-0.443222,"z":3.175496,"turn":3.323465,"scale":1.227484,"seed":8254919},
{"piece":"needles","x":-0.472969,"z":3.41986,"turn":1.231945,"scale":1.262054,"seed":7213693},
{"piece":"needles","x":-0.322267,"z":3.806611,"turn":5.068552,"scale":1.156446,"seed":3278475},
{"piece":"needles","x":-0.566739,"z":4.243958,"turn":5.521973,"scale":1.239118,"seed":8687830},
{"piece":"needles","x":-0.38866,"z":4.71215,"turn":5.833029,"scale":1.199204,"seed":8308310},
{"piece":"needles","x":0.12818,"z":-4.761629,"turn":3.441274,"scale":0.954904,"seed":7437155},
{"piece":"needles","x":-0.054386,"z":-4.354598,"turn":6.246772,"scale":1.189557,"seed":8344606},
{"piece":"needles","x":0.001346,"z":-3.819909,"turn":3.058799,"scale":0.94835,"seed":7590674},
{"piece":"needles","x":-0.019726,"z":-3.493122,"turn":5.434874,"scale":1.088648,"seed":5165821},
{"piece":"needles","x":0.13737,"z":-3.067118,"turn":0.262545,"scale":0.922608,"seed":7384790},
{"piece":"needles","x":0.028936,"z":-2.482435,"turn":3.76524,"scale":1.011247,"seed":1508670},
{"piece":"needles","x":-0.106836,"z":-2.099485,"turn":2.351275,"scale":1.179298,"seed":749729},
{"piece":"needles","x":-0.066975,"z":-1.745828,"turn":1.668417,"scale":1.108342,"seed":8793788},
{"piece":"needles","x":-0.110141,"z":-1.405583,"turn":4.498641,"scale":1.143799,"seed":2069871},
{"piece":"needles","x":-0.089268,"z":-0.779372,"turn":3.023345,"scale":0.958263,"seed":7688509},
{"piece":"needles","x":0.014506,"z":-0.527967,"turn":2.602973,"scale":1.209494,"seed":2881455},
{"piece":"needles","x":0.050151,"z":-0.078104,"turn":4.913607,"scale":0.951123,"seed":3772799},
{"piece":"needles","x":0.01463,"z":0.491168,"turn":4.387164,"scale":0.976787,"seed":4991171},
{"piece":"needles","x":0.119911,"z":0.980591,"turn":3.348885,"scale":1.063576,"seed":7616639},
{"piece":"needles","x":-0.093458,"z":1.196521,"turn":3.091192,"scale":1.1275,"seed":7083638},
{"piece":"needles","x":0.130857,"z":1.738347,"turn":1.363706,"scale":1.215275,"seed":7124349},
{"piece":"needles","x":-0.128118,"z":2.171517,"turn":1.239117,"scale":1.074925,"seed":6815636},
{"piece":"needles","x":-0.022094,"z":2.61305,"turn":1.789238,"scale":1.117869,"seed":5746516},
{"piece":"needles","x":0.091845,"z":2.956786,"turn":0.420046,"scale":1.240328,"seed":6824789},
{"piece":"needles","x":0.026443,"z":3.536509,"turn":2.927163,"scale":1.045014,"seed":889883},
{"piece":"needles","x":-0.034194,"z":3.838429,"turn":1.876671,"scale":0.995061,"seed":5194932},
{"piece":"needles","x":0.078669,"z":4.228649,"turn":5.754566,"scale":0.969833,"seed":2155369},
{"piece":"needles","x":-0.04597,"z":4.792515,"turn":1.725738,"scale":1.02181,"seed":4397020},
{"piece":"needles","x":0.321712,"z":-4.821912,"turn":0.004794,"scale":1.06037,"seed":1215319},
{"piece":"needles","x":0.326218,"z":-4.424791,"turn":2.153771,"scale":1.005,"seed":7747278},
{"piece":"needles","x":0.307915,"z":-3.806067,"turn":1.539764,"scale":0.977166,"seed":75653},
{"piece":"needles","x":0.538094,"z":-3.45621,"turn":3.24245,"scale":1.19021,"seed":4006005},
{"piece":"needles","x":0.360219,"z":-3.059801,"turn":1.855448,"scale":1.109554,"seed":8462307},
{"piece":"needles","x":0.452737,"z":-2.614805,"turn":6.090346,"scale":1.001079,"seed":2622892},
{"piece":"needles","x":0.399222,"z":-2.121355,"turn":0.432439,"scale":1.002354,"seed":7611924},
{"piece":"needles","x":0.297589,"z":-1.755251,"turn":2.236249,"scale":0.945119,"seed":6157293},
{"piece":"needles","x":0.419856,"z":-1.234806,"turn":5.319086,"scale":1.078944,"seed":304456},
{"piece":"needles","x":0.546207,"z":-0.915686,"turn":3.365212,"scale":1.146269,"seed":5245771},
{"piece":"needles","x":0.554085,"z":-0.459612,"turn":4.394726,"scale":1.204228,"seed":757439},
{"piece":"needles","x":0.339692,"z":-0.085393,"turn":0.787323,"scale":1.171146,"seed":2232884},
{"piece":"needles","x":0.548844,"z":0.461702,"turn":2.034509,"scale":1.039343,"seed":363922},
{"piece":"needles","x":0.520905,"z":0.843416,"turn":2.853229,"scale":1.251523,"seed":8390558},
{"piece":"needles","x":0.354841,"z":1.386315,"turn":2.387651,"scale":1.235457,"seed":6562027},
{"piece":"needles","x":0.484349,"z":1.845197,"turn":3.034983,"scale":1.188603,"seed":7467378},
{"piece":"needles","x":0.361907,"z":2.179913,"turn":2.616218,"scale":1.255528,"seed":1565014},
{"piece":"needles","x":0.518842,"z":2.499668,"turn":1.074696,"scale":1.134066,"seed":8538991},
{"piece":"needles","x":0.504601,"z":2.925569,"turn":1.089873,"scale":1.118027,"seed":5440552},
{"piece":"needles","x":0.478243,"z":3.61146,"turn":1.511318,"scale":1.135546,"seed":8203850},
{"piece":"needles","x":0.503292,"z":3.895964,"turn":1.650872,"scale":1.215576,"seed":4506287},
{"piece":"needles","x":0.362049,"z":4.371745,"turn":5.88618,"scale":1.006435,"seed":8009415},
{"piece":"needles","x":0.397124,"z":4.767961,"turn":2.101252,"scale":1.102105,"seed":212150},
{"piece":"needles","x":0.809034,"z":-4.751711,"turn":2.10112,"scale":1.051944,"seed":7170460},
{"piece":"needles","x":0.964151,"z":-4.349561,"turn":4.94137,"scale":0.983955,"seed":5424181},
{"piece":"needles","x":0.848052,"z":-4.023173,"turn":3.000503,"scale":1.212589,"seed":7589361},
{"piece":"needles","x":0.743773,"z":-3.449981,"turn":3.989317,"scale":1.187402,"seed":152194},
{"piece":"needles","x":0.915447,"z":-3.01266,"turn":3.135803,"scale":1.082801,"seed":8599198},
{"piece":"needles","x":0.737573,"z":-2.68474,"turn":1.962516,"scale":1.168027,"seed":7267791},
{"piece":"needles","x":0.973481,"z":-2.078034,"turn":5.568264,"scale":0.923851,"seed":6452105},
{"piece":"needles","x":1.001023,"z":-1.739132,"turn":6.238944,"scale":1.194505,"seed":5132674},
{"piece":"needles","x":0.937823,"z":-1.327443,"turn":2.392111,"scale":0.959615,"seed":329029},
{"piece":"needles","x":0.786724,"z":-0.83664,"turn":3.63112,"scale":1.020172,"seed":6085198},
{"piece":"needles","x":0.987724,"z":-0.492472,"turn":0.576323,"scale":1.015232,"seed":7749968},
{"piece":"needles","x":0.936255,"z":-0.099574,"turn":4.686293,"scale":1.233999,"seed":7250457},
{"piece":"needles","x":0.758796,"z":0.39929,"turn":4.391941,"scale":1.00268,"seed":6063742},
{"piece":"needles","x":0.784464,"z":0.906751,"turn":2.900016,"scale":0.921287,"seed":6003840},
{"piece":"needles","x":0.853036,"z":1.370312,"turn":6.269253,"scale":1.152847,"seed":5031722},
{"piece":"needles","x":1.003026,"z":1.744049,"turn":0.936096,"scale":1.041697,"seed":4102174},
{"piece":"needles","x":0.873711,"z":2.06024,"turn":1.55757,"scale":1.142055,"seed":337586},
{"piece":"needles","x":0.809391,"z":2.667948,"turn":1.466582,"scale":1.111916,"seed":8463524},
{"piece":"needles","x":0.860408,"z":2.940301,"turn":3.945794,"scale":1.04686,"seed":7080773},
{"piece":"needles","x":0.977896,"z":3.525511,"turn":0.094519,"scale":0.942773,"seed":6154174},
{"piece":"needles","x":0.782459,"z":3.81215,"turn":0.854819,"scale":1.206953,"seed":465121},
{"piece":"needles","x":0.734853,"z":4.471487,"turn":5.600976,"scale":1.237091,"seed":5704726},
{"piece":"needles","x":0.956226,"z":4.750657,"turn":0.516657,"scale":1.03137,"seed":2036505},
{"piece":"needles","x":1.297968,"z":-4.656521,"turn":3.235652,"scale":1.067283,"seed":8345263},
{"piece":"needles","x":1.268133,"z":-4.229767,"turn":1.016103,"scale":0.924126,"seed":4988974},
{"piece":"needles","x":1.351377,"z":-3.999424,"turn":2.436146,"scale":0.939344,"seed":2982711},
{"piece":"needles","x":1.305459,"z":-3.424142,"turn":4.552257,"scale":1.259237,"seed":433244},
{"piece":"needles","x":1.329996,"z":-3.000987,"turn":1.021672,"scale":1.134299,"seed":3877386},
{"piece":"needles","x":1.427285,"z":-2.580704,"turn":3.697045,"scale":1.130017,"seed":1162544},
{"piece":"needles","x":1.329166,"z":-2.298354,"turn":5.855676,"scale":1.13994,"seed":3813526},
{"piece":"needles","x":1.433514,"z":-1.806775,"turn":5.328577,"scale":1.021923,"seed":3526970},
{"piece":"needles","x":1.227484,"z":-1.203711,"turn":0.525258,"scale":1.035893,"seed":4174626},
{"piece":"needles","x":1.396114,"z":-0.952225,"turn":5.615915,"scale":0.931088,"seed":6900144},
{"piece":"needles","x":1.347762,"z":-0.524323,"turn":1.878186,"scale":0.931034,"seed":2019390},
{"piece":"needles","x":1.396715,"z":0.015136,"turn":2.841007,"scale":1.023626,"seed":2930022},
{"piece":"needles","x":1.3864,"z":0.560869,"turn":1.061872,"scale":1.039825,"seed":7156524},
{"piece":"needles","x":1.291494,"z":0.773063,"turn":0.860255,"scale":1.066337,"seed":6709205},
{"piece":"needles","x":1.414306,"z":1.378114,"turn":2.739684,"scale":1.130052,"seed":6430772},
{"piece":"needles","x":1.387043,"z":1.78419,"turn":1.790526,"scale":0.925778,"seed":1510116},
{"piece":"needles","x":1.257875,"z":2.07147,"turn":3.21227,"scale":1.200862,"seed":2355587},
{"piece":"needles","x":1.387464,"z":2.510595,"turn":1.591463,"scale":0.954381,"seed":2716132},
{"piece":"needles","x":1.306517,"z":3.014748,"turn":5.825347,"scale":1.028048,"seed":5547497},
{"piece":"needles","x":1.204851,"z":3.56273,"turn":1.471422,"scale":0.995432,"seed":2713953},
{"piece":"needles","x":1.377419,"z":4.023727,"turn":4.328963,"scale":1.033127,"seed":8214794},
{"piece":"needles","x":1.376008,"z":4.337415,"turn":5.366652,"scale":1.220217,"seed":2664451},
{"piece":"needles","x":1.408127,"z":4.833966,"turn":1.128755,"scale":1.238824,"seed":5455247},
{"piece":"needles","x":1.844083,"z":-4.777434,"turn":2.55859,"scale":1.057253,"seed":5546222},
{"piece":"needles","x":1.739331,"z":-4.245361,"turn":3.154043,"scale":1.01755,"seed":7735477},
{"piece":"needles","x":1.861305,"z":-3.838434,"turn":4.486211,"scale":1.180043,"seed":2825368},
{"piece":"needles","x":1.744238,"z":-3.588133,"turn":1.044128,"scale":1.240417,"seed":7032890},
{"piece":"needles","x":1.742074,"z":-3.121287,"turn":6.19242,"scale":1.194283,"seed":7602714},
{"piece":"needles","x":1.841781,"z":-2.498333,"turn":2.972186,"scale":0.928791,"seed":3581581},
{"piece":"needles","x":1.853516,"z":-2.059481,"turn":0.090866,"scale":1.097183,"seed":903700},
{"piece":"needles","x":1.691092,"z":-1.868215,"turn":4.439022,"scale":1.005072,"seed":5553272},
{"piece":"needles","x":1.69649,"z":-1.367951,"turn":2.06708,"scale":1.241636,"seed":8202832},
{"piece":"needles","x":1.870182,"z":-0.754716,"turn":0.961937,"scale":0.911798,"seed":715455},
{"piece":"needles","x":1.838671,"z":-0.53572,"turn":0.366955,"scale":0.986143,"seed":2423780},
{"piece":"needles","x":1.717149,"z":0.45045,"turn":3.652895,"scale":1.095188,"seed":6609325},
{"piece":"needles","x":1.847099,"z":0.822166,"turn":4.960029,"scale":1.236012,"seed":4054856},
{"piece":"needles","x":1.837054,"z":1.417904,"turn":3.587868,"scale":1.209967,"seed":7402059},
{"piece":"needles","x":1.675226,"z":1.806975,"turn":5.694879,"scale":1.143312,"seed":1243435},
{"piece":"needles","x":1.779945,"z":2.146717,"turn":1.226571,"scale":0.974755,"seed":7325464},
{"piece":"needles","x":1.856172,"z":2.506351,"turn":0.370887,"scale":0.920605,"seed":3233322},
{"piece":"needles","x":1.737895,"z":3.023572,"turn":4.013276,"scale":1.17168,"seed":6939260},
{"piece":"needles","x":1.732406,"z":3.425451,"turn":3.959793,"scale":1.179574,"seed":6612913},
{"piece":"needles","x":1.700617,"z":3.972959,"turn":5.567711,"scale":1.260237,"seed":7922749},
{"piece":"needles","x":1.661313,"z":4.306137,"turn":1.509384,"scale":1.265156,"seed":2079648},
{"piece":"needles","x":1.673696,"z":4.833322,"turn":1.481732,"scale":1.234604,"seed":3998209},
{"piece":"needles","x":2.078477,"z":-4.703825,"turn":1.285771,"scale":1.190612,"seed":3313190},
{"piece":"needles","x":2.059209,"z":-4.416505,"turn":2.667292,"scale":1.093801,"seed":1743264},
{"piece":"needles","x":2.139286,"z":-3.93829,"turn":3.282551,"scale":0.955261,"seed":4373904},
{"piece":"needles","x":2.044657,"z":-3.572047,"turn":5.451593,"scale":1.059297,"seed":5983726},
{"piece":"needles","x":2.255879,"z":-3.092051,"turn":4.057629,"scale":1.201353,"seed":2901204},
{"piece":"needles","x":2.192893,"z":-2.744818,"turn":1.798571,"scale":1.26296,"seed":2692928},
{"piece":"needles","x":2.190594,"z":-2.127728,"turn":0.39605,"scale":1.039405,"seed":7310598},
{"piece":"needles","x":2.046305,"z":-1.726445,"turn":0.318893,"scale":0.924981,"seed":3653645},
{"piece":"needles","x":2.075618,"z":-1.304222,"turn":5.867193,"scale":1.255673,"seed":4646365},
{"piece":"needles","x":2.294675,"z":-0.890975,"turn":3.055668,"scale":1.160401,"seed":3449486},
{"piece":"needles","x":2.252875,"z":-0.477432,"turn":0.286704,"scale":1.059302,"seed":488943},
{"piece":"needles","x":2.21451,"z":0.503465,"turn":6.256125,"scale":1.168324,"seed":7065519},
{"piece":"needles","x":2.160835,"z":0.795039,"turn":2.36838,"scale":1.020788,"seed":3776859},
{"piece":"needles","x":2.234174,"z":1.235817,"turn":1.400643,"scale":1.009748,"seed":7398551},
{"piece":"needles","x":2.076808,"z":1.604507,"turn":1.135381,"scale":1.16175,"seed":4585777},
{"piece":"needles","x":2.051014,"z":2.175292,"turn":0.866749,"scale":0.923083,"seed":7157484},
{"piece":"needles","x":2.211226,"z":2.622706,"turn":3.456097,"scale":1.11839,"seed":2559820},
{"piece":"needles","x":2.214371,"z":2.960246,"turn":1.199104,"scale":1.190007,"seed":5291176},
{"piece":"needles","x":2.107013,"z":3.424492,"turn":0.968333,"scale":1.087421,"seed":3398071},
{"piece":"needles","x":2.076073,"z":3.986604,"turn":3.469691,"scale":1.165114,"seed":8364163},
{"piece":"needles","x":2.052385,"z":4.462135,"turn":1.587885,"scale":1.245849,"seed":6561710},
{"piece":"needles","x":2.225081,"z":4.657026,"turn":1.572653,"scale":0.928406,"seed":7942231},
{"piece":"needles","x":2.730536,"z":-4.809063,"turn":1.663453,"scale":0.931916,"seed":1365321},
{"piece":"needles","x":2.695298,"z":-4.230379,"turn":3.290138,"scale":1.130732,"seed":529464},
{"piece":"needles","x":2.671415,"z":-4.033354,"turn":3.393513,"scale":1.06559,"seed":7396086},
{"piece":"needles","x":2.525747,"z":-3.547059,"turn":3.306894,"scale":1.081538,"seed":2203299},
{"piece":"needles","x":2.535136,"z":-3.052571,"turn":1.516004,"scale":1.124136,"seed":3187452},
{"piece":"needles","x":2.728992,"z":-2.487997,"turn":1.334062,"scale":1.092,"seed":2035718},
{"piece":"needles","x":2.585229,"z":-2.257705,"turn":5.842912,"scale":1.034251,"seed":7660555},
{"piece":"needles","x":2.597901,"z":-1.86212,"turn":3.424482,"scale":1.168699,"seed":7198088},
{"piece":"needles","x":2.586026,"z":-1.285033,"turn":2.842119,"scale":1.200707,"seed":498350},
{"piece":"needles","x":2.591484,"z":-0.758711,"turn":0.635599,"scale":1.206603,"seed":6964495},
{"piece":"needles","x":2.721122,"z":-0.570296,"turn":0.432569,"scale":0.985154,"seed":5933013},
{"piece":"needles","x":2.622621,"z":0.350993,"turn":0.507349,"scale":0.938823,"seed":2824513},
{"piece":"needles","x":2.654387,"z":0.778017,"turn":3.842551,"scale":1.228794,"seed":6190549},
{"piece":"needles","x":2.499263,"z":1.413075,"turn":5.356229,"scale":1.035905,"seed":4025511},
{"piece":"needles","x":2.747045,"z":1.746834,"turn":0.875003,"scale":0.986679,"seed":7022006},
{"piece":"needles","x":2.723477,"z":2.255964,"turn":1.470947,"scale":1.04696,"seed":2930122},
{"piece":"needles","x":2.520879,"z":2.491045,"turn":6.040645,"scale":0.948208,"seed":8303689},
{"piece":"needles","x":2.600964,"z":3.151171,"turn":0.805204,"scale":1.114888,"seed":7046173},
{"piece":"needles","x":2.625097,"z":3.487709,"turn":4.115178,"scale":1.00823,"seed":1563965},
{"piece":"needles","x":2.543869,"z":4.012757,"turn":1.435419,"scale":0.951853,"seed":4609642},
{"piece":"needles","x":2.515835,"z":4.408107,"turn":0.361292,"scale":0.984747,"seed":6691468},
{"piece":"needles","x":2.708588,"z":4.84302,"turn":1.5738,"scale":1.017872,"seed":5361232},
{"piece":"needles","x":2.996255,"z":-4.874258,"turn":0.618302,"scale":1.17253,"seed":8563045},
{"piece":"needles","x":3.163522,"z":-4.37437,"turn":4.978622,"scale":1.075505,"seed":2336747},
{"piece":"needles","x":2.988543,"z":-3.913447,"turn":6.125258,"scale":1.229423,"seed":5214413},
{"piece":"needles","x":2.932826,"z":-3.547668,"turn":4.352344,"scale":0.933106,"seed":1224142},
{"piece":"needles","x":3.073,"z":-3.062344,"turn":3.765957,"scale":1.018534,"seed":5848217},
{"piece":"needles","x":3.024516,"z":-2.605896,"turn":1.751978,"scale":1.168337,"seed":7222905},
{"piece":"needles","x":3.035926,"z":-2.125747,"turn":5.648132,"scale":1.203269,"seed":7282734},
{"piece":"needles","x":2.906462,"z":-1.642848,"turn":1.939622,"scale":0.920545,"seed":3377409},
{"piece":"needles","x":3.018445,"z":-1.223248,"turn":5.873518,"scale":1.214895,"seed":8178984},
{"piece":"needles","x":2.986,"z":-0.784376,"turn":1.009692,"scale":1.125602,"seed":2706132},
{"piece":"needles","x":3.148022,"z":0.463783,"turn":2.974819,"scale":1.067296,"seed":4094408},
{"piece":"needles","x":2.92418,"z":0.820193,"turn":0.610334,"scale":0.943654,"seed":1851876},
{"piece":"needles","x":3.002252,"z":1.360712,"turn":5.796651,"scale":1.079707,"seed":3262134},
{"piece":"needles","x":3.130925,"z":1.706206,"turn":1.594295,"scale":1.128562,"seed":8344984},
{"piece":"needles","x":3.037207,"z":2.10225,"turn":1.794883,"scale":1.205957,"seed":1205223},
{"piece":"needles","x":2.962849,"z":2.644287,"turn":2.433059,"scale":1.244377,"seed":5873733},
{"piece":"needles","x":3.134425,"z":2.935642,"turn":2.039144,"scale":1.203879,"seed":8372544},
{"piece":"needles","x":2.905162,"z":3.610563,"turn":4.363027,"scale":1.091963,"seed":2473559},
{"piece":"needles","x":2.916183,"z":4.020828,"turn":5.396625,"scale":0.956659,"seed":8385480},
{"piece":"needles","x":3.034384,"z":4.241846,"turn":4.348697,"scale":1.189905,"seed":8630515},
{"piece":"needles","x":3.151581,"z":4.818637,"turn":1.548337,"scale":1.160282,"seed":3502597},
{"piece":"needles","x":3.557629,"z":-4.666673,"turn":1.707088,"scale":0.981739,"seed":3571530},
{"piece":"needles","x":3.534432,"z":-4.246787,"turn":5.555286,"scale":1.068391,"seed":294568},
{"piece":"needles","x":3.400466,"z":-3.794275,"turn":1.795298,"scale":1.225193,"seed":6195783},
{"piece":"needles","x":3.367266,"z":-3.509757,"turn":0.684791,"scale":0.982067,"seed":2463964},
{"piece":"needles","x":3.445177,"z":-3.131649,"turn":0.390539,"scale":1.160127,"seed":6821114},
{"piece":"needles","x":3.386186,"z":-2.543898,"turn":6.197318,"scale":1.122259,"seed":666174},
{"piece":"needles","x":3.520311,"z":-2.102762,"turn":4.837769,"scale":1.256266,"seed":67649},
{"piece":"needles","x":3.490088,"z":-1.68365,"turn":0.721679,"scale":0.920102,"seed":2576803},
{"piece":"needles","x":3.586436,"z":-1.375431,"turn":0.294227,"scale":1.005343,"seed":394659},
{"piece":"needles","x":3.487636,"z":-0.74287,"turn":2.329688,"scale":0.979485,"seed":1266673},
{"piece":"needles","x":3.584196,"z":-0.495502,"turn":2.850214,"scale":1.211055,"seed":7615190},
{"piece":"needles","x":3.511387,"z":0.393438,"turn":2.884331,"scale":1.021481,"seed":3810650},
{"piece":"needles","x":3.496069,"z":0.860537,"turn":4.175935,"scale":1.043856,"seed":5951765},
{"piece":"needles","x":3.463793,"z":1.366729,"turn":1.748604,"scale":1.135726,"seed":514261},
{"piece":"needles","x":3.459044,"z":1.601249,"turn":5.261983,"scale":1.207245,"seed":3430078},
{"piece":"needles","x":3.583337,"z":2.130503,"turn":5.107863,"scale":1.087373,"seed":4676191},
{"piece":"needles","x":3.551343,"z":2.544627,"turn":6.208247,"scale":1.156049,"seed":5788036},
{"piece":"needles","x":3.503857,"z":3.158945,"turn":1.960922,"scale":0.99408,"seed":5865608},
{"piece":"needles","x":3.407978,"z":3.58154,"turn":0.863967,"scale":0.967066,"seed":4679113},
{"piece":"needles","x":3.454223,"z":4.033371,"turn":1.639885,"scale":1.045236,"seed":1595548},
{"piece":"needles","x":3.603273,"z":4.439862,"turn":0.833282,"scale":1.017116,"seed":8509845},
{"piece":"needles","x":3.415081,"z":4.751777,"turn":4.040452,"scale":1.152268,"seed":4227698},
{"piece":"needles","x":3.841072,"z":-4.681614,"turn":3.450415,"scale":0.914365,"seed":3916227},
{"piece":"needles","x":3.957593,"z":-4.292652,"turn":3.077186,"scale":0.965709,"seed":1868457},
{"piece":"needles","x":3.866354,"z":-3.829243,"turn":2.984556,"scale":0.913603,"seed":7134947},
{"piece":"needles","x":3.887195,"z":-3.405744,"turn":1.136726,"scale":1.071051,"seed":1121141},
{"piece":"needles","x":4.020982,"z":-2.964901,"turn":0.917866,"scale":1.229836,"seed":3164116},
{"piece":"needles","x":3.980605,"z":-2.576098,"turn":4.761809,"scale":1.144029,"seed":3063},
{"piece":"needles","x":3.811146,"z":-2.118259,"turn":3.479199,"scale":1.115944,"seed":5808971},
{"piece":"needles","x":3.900904,"z":-1.641766,"turn":5.235828,"scale":1.119276,"seed":5853057},
{"piece":"needles","x":3.793093,"z":-1.192081,"turn":2.358935,"scale":1.200004,"seed":7698440},
{"piece":"needles","x":3.907908,"z":-1.001512,"turn":4.572521,"scale":0.999083,"seed":8695010},
{"piece":"needles","x":3.997831,"z":-0.535371,"turn":5.883883,"scale":1.25949,"seed":3932293},
{"piece":"needles","x":3.792259,"z":0.452212,"turn":0.628705,"scale":1.236497,"seed":5457464},
{"piece":"needles","x":3.86863,"z":0.988592,"turn":1.386108,"scale":0.911348,"seed":8353401},
{"piece":"needles","x":3.948804,"z":1.232074,"turn":0.269285,"scale":0.931462,"seed":5947271},
{"piece":"needles","x":3.980549,"z":1.680468,"turn":5.535635,"scale":1.258664,"seed":3347231},
{"piece":"needles","x":3.908395,"z":2.19858,"turn":5.976721,"scale":0.9423,"seed":3272045},
{"piece":"needles","x":3.977834,"z":2.651708,"turn":3.222457,"scale":1.138919,"seed":5525747},
{"piece":"needles","x":3.979393,"z":3.051599,"turn":1.067638,"scale":1.106354,"seed":8389375},
{"piece":"needles","x":3.955583,"z":3.509166,"turn":4.599919,"scale":1.205554,"seed":2063364},
{"piece":"needles","x":3.927031,"z":3.993339,"turn":4.627086,"scale":1.012453,"seed":7493867},
{"piece":"needles","x":3.838597,"z":4.415269,"turn":3.895184,"scale":1.015015,"seed":2612814},
{"piece":"needles","x":3.84167,"z":4.771227,"turn":4.294943,"scale":0.935901,"seed":7075844},
{"piece":"needles","x":4.377646,"z":-4.824574,"turn":3.875158,"scale":1.253366,"seed":2564665},
{"piece":"needles","x":4.209515,"z":-4.473667,"turn":1.974067,"scale":1.117967,"seed":5274553},
{"piece":"needles","x":4.376759,"z":-3.942837,"turn":0.419289,"scale":0.932962,"seed":3481205},
{"piece":"needles","x":4.325408,"z":-3.501705,"turn":0.110472,"scale":1.141181,"seed":2337990},
{"piece":"needles","x":4.242117,"z":-3.073343,"turn":1.065545,"scale":0.931835,"seed":605696},
{"piece":"needles","x":4.267386,"z":-2.488735,"turn":0.990134,"scale":1.126387,"seed":8660190},
{"piece":"needles","x":4.350692,"z":-2.156429,"turn":2.419133,"scale":0.931267,"seed":1678513},
{"piece":"needles","x":4.415381,"z":-1.618961,"turn":2.192835,"scale":1.161384,"seed":522423},
{"piece":"needles","x":4.299493,"z":-1.284491,"turn":4.970991,"scale":1.091811,"seed":2145209},
{"piece":"needles","x":4.211341,"z":-0.833457,"turn":5.349794,"scale":1.023961,"seed":1573014},
{"piece":"needles","x":4.327833,"z":-0.41471,"turn":3.288009,"scale":1.24299,"seed":4004373},
{"piece":"needles","x":4.368606,"z":0.537927,"turn":5.888486,"scale":0.913869,"seed":3391737},
{"piece":"needles","x":4.320494,"z":0.833111,"turn":0.543514,"scale":1.167709,"seed":3297728},
{"piece":"needles","x":4.248199,"z":1.230236,"turn":1.948577,"scale":1.073281,"seed":8187088},
{"piece":"needles","x":4.213024,"z":1.73363,"turn":1.920306,"scale":0.939816,"seed":3538006},
{"piece":"needles","x":4.309952,"z":2.193582,"turn":0.748301,"scale":1.244001,"seed":1463826},
{"piece":"needles","x":4.250207,"z":2.6353,"turn":2.338893,"scale":1.053176,"seed":5658545},
{"piece":"needles","x":4.371463,"z":3.085188,"turn":3.910471,"scale":1.087719,"seed":5812821},
{"piece":"needles","x":4.367364,"z":3.514396,"turn":1.926573,"scale":0.972494,"seed":8227210},
{"piece":"needles","x":4.309454,"z":3.807585,"turn":3.676869,"scale":1.047899,"seed":3564991},
{"piece":"needles","x":4.463047,"z":4.348305,"turn":3.293687,"scale":0.984114,"seed":538403},
{"piece":"needles","x":4.375556,"z":4.838991,"turn":5.47208,"scale":1.215275,"seed":1665429},
{"piece":"needles","x":4.825661,"z":-4.780064,"turn":2.756857,"scale":1.114306,"seed":1704537},
{"piece":"needles","x":4.662674,"z":-4.256256,"turn":2.910817,"scale":1.06006,"seed":8058946},
{"piece":"needles","x":4.666668,"z":-3.886926,"turn":4.090941,"scale":1.259643,"seed":6608772},
{"piece":"needles","x":4.715071,"z":-3.518624,"turn":0.123239,"scale":0.976796,"seed":4957823},
{"piece":"needles","x":4.879012,"z":-3.063035,"turn":3.543365,"scale":1.093775,"seed":861315},
{"piece":"needles","x":4.920918,"z":-2.624959,"turn":1.740412,"scale":1.211679,"seed":8176182},
{"piece":"needles","x":4.803227,"z":-2.144826,"turn":5.239395,"scale":1.228611,"seed":4968424},
{"piece":"needles","x":4.812362,"z":-1.722706,"turn":4.525313,"scale":1.033599,"seed":3371980},
{"piece":"needles","x":4.777772,"z":-1.406566,"turn":4.115266,"scale":1.033448,"seed":4994205},
{"piece":"needles","x":4.814692,"z":-0.957394,"turn":3.092807,"scale":1.04751,"seed":3439651},
{"piece":"needles","x":4.65304,"z":-0.457924,"turn":4.230068,"scale":1.197001,"seed":1237515},
{"piece":"needles","x":4.7165,"z":0.48629,"turn":3.655031,"scale":1.108006,"seed":1901826},
{"piece":"needles","x":4.801898,"z":0.762178,"turn":3.123011,"scale":1.04435,"seed":7016460},
{"piece":"needles","x":4.828665,"z":1.411392,"turn":5.778884,"scale":1.130172,"seed":8868854},
{"piece":"needles","x":4.917152,"z":1.690449,"turn":3.384828,"scale":1.234023,"seed":284336},
{"piece":"needles","x":4.668268,"z":2.264061,"turn":1.042677,"scale":0.993837,"seed":2929129},
{"piece":"needles","x":4.7005,"z":2.709148,"turn":4.084706,"scale":0.92578,"seed":8195462},
{"piece":"needles","x":4.844185,"z":3.036349,"turn":6.268938,"scale":0.986796,"seed":8033572},
{"piece":"needles","x":4.903968,"z":3.592862,"turn":2.831144,"scale":1.114229,"seed":1212363},
{"piece":"needles","x":4.643833,"z":4.004003,"turn":5.115265,"scale":1.222877,"seed":540318},
{"piece":"needles","x":4.895318,"z":4.226858,"turn":2.510298,"scale":1.047622,"seed":8307146},
{"piece":"needles","x":4.843797,"z":4.84779,"turn":2.082984,"scale":1.21043,"seed":851505},
{"piece":"tuft","x":-1.512331,"z":2.336141,"turn":3.660189,"scale":1.797646,"seed":5722887},
{"piece":"tuft","x":0.319129,"z":1.470051,"turn":5.220597,"scale":0.978188,"seed":928352},
{"piece":"tuft","x":-1.464311,"z":1.722789,"turn":4.642946,"scale":0.831339,"seed":1640860},
{"piece":"tuft","x":-0.792667,"z":0.581236,"turn":1.515881,"scale":1.101998,"seed":5260515},
{"piece":"tuft","x":2.079649,"z":1.342916,"turn":5.782299,"scale":1.680041,"seed":8685929},
{"piece":"tuft","x":-0.119759,"z":1.920842,"turn":1.469649,"scale":0.704625,"seed":7777443},
{"piece":"tuft","x":0.017508,"z":1.548965,"turn":4.074341,"scale":0.85822,"seed":3783622},
{"piece":"tuft","x":-0.738708,"z":2.252442,"turn":6.184896,"scale":1.026261,"seed":215541},
{"piece":"tuft","x":-1.976329,"z":0.70894,"turn":4.091162,"scale":0.777877,"seed":6513858},
{"piece":"tuft","x":-0.893867,"z":2.768277,"turn":5.748596,"scale":0.773221,"seed":6874412},
{"piece":"tuft","x":-0.140322,"z":2.497744,"turn":3.643957,"scale":1.265358,"seed":876616},
{"piece":"tuft","x":0.371414,"z":2.765772,"turn":5.797288,"scale":0.686663,"seed":8734242},
{"piece":"tuft","x":1.02472,"z":2.33682,"turn":5.057046,"scale":1.471467,"seed":3482427},
{"piece":"tuft","x":-1.841458,"z":2.730445,"turn":0.603325,"scale":1.296218,"seed":1724667},
{"piece":"tuft","x":-1.492029,"z":0.692323,"turn":5.4467,"scale":1.379479,"seed":3780469},
{"piece":"tuft","x":-0.618871,"z":2.797062,"turn":2.498182,"scale":1.102797,"seed":1473734},
{"piece":"tuft","x":-0.198391,"z":0.605795,"turn":5.926451,"scale":1.733347,"seed":6942015},
{"piece":"tuft","x":2.755524,"z":2.363322,"turn":4.141119,"scale":1.168684,"seed":7469869},
{"piece":"tuft","x":2.890148,"z":2.312505,"turn":3.619171,"scale":1.672604,"seed":3344994},
{"piece":"tuft","x":-2.02651,"z":1.632954,"turn":3.958996,"scale":1.81972,"seed":6473913},
{"piece":"tuft","x":-1.505423,"z":2.041107,"turn":3.9923,"scale":1.70942,"seed":8577553},
{"piece":"tuft","x":0.394815,"z":2.365803,"turn":5.46915,"scale":0.981168,"seed":534045},
{"piece":"tuft","x":-0.018121,"z":1.034296,"turn":1.84488,"scale":1.469126,"seed":4676481},
{"piece":"tuft","x":-1.86652,"z":2.719415,"turn":5.202908,"scale":1.826404,"seed":3028291},
{"piece":"tuft","x":2.487671,"z":1.870097,"turn":2.5539,"scale":0.843762,"seed":7990032},
{"piece":"tuft","x":-1.928425,"z":1.442998,"turn":5.761045,"scale":1.273021,"seed":1207779},
{"piece":"tuft","x":-0.766395,"z":1.635892,"turn":1.146933,"scale":1.556495,"seed":4903014},
{"piece":"tuft","x":1.974957,"z":2.127872,"turn":2.441148,"scale":1.27211,"seed":6066932},
{"piece":"tuft","x":-1.704765,"z":2.617427,"turn":6.232786,"scale":1.570861,"seed":4756706},
{"piece":"tuft","x":-1.393775,"z":1.637518,"turn":3.047192,"scale":1.20464,"seed":5235321},
{"piece":"tuft","x":1.47281,"z":2.903019,"turn":6.214569,"scale":1.298988,"seed":790338},
{"piece":"tuft","x":-0.471763,"z":2.22635,"turn":3.754606,"scale":1.00655,"seed":4557872},
{"piece":"tuft","x":-0.746088,"z":1.717106,"turn":0.830591,"scale":1.108316,"seed":3211247},
{"piece":"tuft","x":-1.748805,"z":2.716996,"turn":0.241033,"scale":1.355509,"seed":5869562},
{"piece":"tuft","x":-0.61817,"z":1.038141,"turn":3.952747,"scale":0.917767,"seed":5754576},
{"piece":"tuft","x":-0.37916,"z":1.71791,"turn":3.913113,"scale":1.456344,"seed":4504163},
{"piece":"tuft","x":2.371405,"z":2.698481,"turn":6.04454,"scale":1.140121,"seed":4172657},
{"piece":"tuft","x":1.408577,"z":2.835887,"turn":2.697393,"scale":1.000861,"seed":7934128},
{"piece":"tuft","x":0.391593,"z":1.936789,"turn":1.052042,"scale":1.281071,"seed":1148740},
{"piece":"tuft","x":1.732418,"z":1.69436,"turn":3.082341,"scale":1.200585,"seed":7103725},
{"piece":"tuft","x":-1.262853,"z":1.914627,"turn":5.814697,"scale":1.475775,"seed":6411107},
{"piece":"tuft","x":-1.374935,"z":0.983222,"turn":2.750913,"scale":1.840702,"seed":4607848},
{"piece":"tuft","x":2.3749,"z":2.658861,"turn":1.167147,"scale":0.839114,"seed":5653771},
{"piece":"tuft","x":1.392113,"z":2.201306,"turn":3.615976,"scale":1.588024,"seed":1367495},
{"piece":"tuft","x":-1.509539,"z":1.083754,"turn":1.951402,"scale":1.26066,"seed":8053900},
{"piece":"tuft","x":-0.983833,"z":1.126158,"turn":1.549852,"scale":1.350057,"seed":5796303},
{"piece":"tuft","x":-0.167612,"z":2.655156,"turn":5.320997,"scale":1.289293,"seed":1024458},
{"piece":"tuft","x":2.669349,"z":1.509018,"turn":0.600222,"scale":1.702628,"seed":57291},
{"piece":"tuft","x":-0.081285,"z":2.132884,"turn":1.35704,"scale":0.843321,"seed":7193926},
{"piece":"tuft","x":0.75115,"z":2.514769,"turn":3.606569,"scale":1.607976,"seed":5491761},
{"piece":"tuft","x":-1.127009,"z":2.309372,"turn":1.928365,"scale":1.599852,"seed":4850397},
{"piece":"tuft","x":0.507488,"z":2.6907,"turn":2.883997,"scale":1.72493,"seed":4050694},
{"piece":"tuft","x":-1.875045,"z":2.757135,"turn":0.20934,"scale":0.871445,"seed":5721716},
{"piece":"tuft","x":2.131797,"z":1.804461,"turn":2.369084,"scale":1.320758,"seed":8590626},
{"piece":"tuft","x":1.70908,"z":1.983013,"turn":5.438873,"scale":1.742704,"seed":4311960},
{"piece":"tuft","x":-1.658145,"z":0.71293,"turn":4.20483,"scale":1.350525,"seed":968970},
{"piece":"tuft","x":1.457246,"z":0.501223,"turn":4.867014,"scale":1.238968,"seed":990641},
{"piece":"tuft","x":-1.682545,"z":0.817917,"turn":3.912428,"scale":0.773541,"seed":1168333},
{"piece":"tuft","x":-1.04667,"z":1.269619,"turn":3.479354,"scale":1.061662,"seed":735184},
{"piece":"tuft","x":-1.057881,"z":1.278372,"turn":1.517322,"scale":1.818538,"seed":7261966},
{"piece":"tuft","x":-0.166371,"z":2.323024,"turn":3.215877,"scale":0.77876,"seed":838416},
{"piece":"tuft","x":2.24254,"z":1.492816,"turn":1.775555,"scale":0.929705,"seed":2126126},
{"piece":"tuft","x":-0.35571,"z":0.788695,"turn":1.140074,"scale":0.745002,"seed":1853265},
{"piece":"tuft","x":2.011681,"z":2.712095,"turn":3.78164,"scale":1.686398,"seed":7228715},
{"piece":"tuft","x":0.255298,"z":2.337349,"turn":0.520296,"scale":1.034463,"seed":8113752},
{"piece":"tuft","x":0.979652,"z":2.501168,"turn":5.16388,"scale":1.633438,"seed":1145078},
{"piece":"tuft","x":-0.67784,"z":2.911829,"turn":3.648155,"scale":1.347057,"seed":2472273},
{"piece":"tuft","x":1.830038,"z":0.798841,"turn":3.481299,"scale":1.094408,"seed":7019228},
{"piece":"tuft","x":-0.151449,"z":2.110923,"turn":4.62104,"scale":1.357105,"seed":742562},
{"piece":"tuft","x":1.772018,"z":1.910588,"turn":5.322532,"scale":1.376441,"seed":3558216},
{"piece":"tuft","x":-0.97622,"z":1.887549,"turn":1.324896,"scale":1.126915,"seed":8447248},
{"piece":"tuft","x":-1.069228,"z":1.33329,"turn":0.710504,"scale":1.460062,"seed":4967087},
{"piece":"tuft","x":2.568189,"z":1.150511,"turn":1.890379,"scale":1.308581,"seed":233011},
{"piece":"tuft","x":-1.648978,"z":1.298078,"turn":0.586214,"scale":1.209927,"seed":3812618},
{"piece":"tuft","x":1.387529,"z":2.731882,"turn":1.02243,"scale":0.795761,"seed":6231700},
{"piece":"tuft","x":-1.96921,"z":1.532997,"turn":4.60057,"scale":1.261352,"seed":1396784},
{"piece":"tuft","x":2.043607,"z":2.300256,"turn":0.763931,"scale":1.09738,"seed":3553875},
{"piece":"tuft","x":2.723725,"z":0.954826,"turn":5.705214,"scale":1.806162,"seed":7132383},
{"piece":"tuft","x":2.823319,"z":0.686135,"turn":1.541622,"scale":0.694639,"seed":6322395},
{"piece":"tuft","x":2.493497,"z":0.605556,"turn":3.840773,"scale":1.833693,"seed":1566627},
{"piece":"tuft","x":-1.969069,"z":2.364604,"turn":0.210895,"scale":1.358589,"seed":4870039},
{"piece":"tuft","x":1.918932,"z":1.882177,"turn":4.403642,"scale":1.414657,"seed":6470764},
{"piece":"tuft","x":-1.275446,"z":2.186108,"turn":5.426359,"scale":1.778988,"seed":5141035},
{"piece":"tuft","x":1.56994,"z":2.555468,"turn":4.46546,"scale":0.955305,"seed":6182643},
{"piece":"tuft","x":-0.712628,"z":1.695067,"turn":4.274161,"scale":1.594714,"seed":6384224},
{"piece":"tuft","x":-1.974073,"z":2.338946,"turn":3.722998,"scale":0.686226,"seed":4710457},
{"piece":"tuft","x":2.709763,"z":2.647873,"turn":2.116596,"scale":0.94866,"seed":1107624},
{"piece":"tuft","x":-1.1715,"z":1.056963,"turn":1.467963,"scale":0.721087,"seed":8057293},
{"piece":"tuft","x":-2.082478,"z":1.73943,"turn":1.554425,"scale":1.185948,"seed":2569306},
{"piece":"tuft","x":2.066134,"z":1.881293,"turn":2.442715,"scale":0.686544,"seed":144619},
{"piece":"tuft","x":0.987553,"z":2.475732,"turn":5.202008,"scale":1.581173,"seed":8311284},
{"piece":"tuft","x":2.443227,"z":2.554492,"turn":3.962679,"scale":0.837389,"seed":430442},
{"piece":"tuft","x":-1.852877,"z":2.429515,"turn":5.589603,"scale":1.113358,"seed":2657598},
{"piece":"tuft","x":2.508725,"z":2.853578,"turn":2.805823,"scale":1.55702,"seed":19227},
{"piece":"tuft","x":2.283764,"z":0.938629,"turn":1.284822,"scale":1.071607,"seed":5631198},
{"piece":"tuft","x":2.191603,"z":2.838639,"turn":0.917194,"scale":1.092499,"seed":5009115},
{"piece":"tuft","x":-2.162671,"z":1.806772,"turn":4.365456,"scale":1.833853,"seed":3222658},
{"piece":"tuft","x":1.744359,"z":1.320089,"turn":0.385379,"scale":1.33318,"seed":8243177},
{"piece":"tuft","x":0.470134,"z":2.796982,"turn":0.853111,"scale":1.711048,"seed":8489294},
{"piece":"tuft","x":-4.542225,"z":-2.98916,"turn":5.311955,"scale":0.932105,"seed":2494559},
{"piece":"tuft","x":-4.836313,"z":-1.835481,"turn":3.151057,"scale":1.449335,"seed":2967136},
{"piece":"tuft","x":3.531359,"z":1.513476,"turn":0.364316,"scale":1.683061,"seed":167300},
{"piece":"tuft","x":-1.969585,"z":-2.870758,"turn":2.949838,"scale":1.768446,"seed":8162062},
{"piece":"tuft","x":-0.941961,"z":4.33903,"turn":4.939488,"scale":0.840197,"seed":6808862},
{"piece":"tuft","x":-2.164998,"z":-1.881572,"turn":0.855166,"scale":1.770351,"seed":2177476},
{"piece":"tuft","x":-2.209883,"z":0.644409,"turn":3.615625,"scale":0.964754,"seed":1120563},
{"piece":"tuft","x":3.075742,"z":-1.945604,"turn":2.037152,"scale":0.734281,"seed":5719190},
{"piece":"tuft","x":-0.620052,"z":-1.262555,"turn":1.010541,"scale":0.985688,"seed":3053540},
{"piece":"tuft","x":-4.435208,"z":-0.853935,"turn":1.269429,"scale":1.167051,"seed":349622},
{"piece":"tuft","x":-4.648159,"z":1.58564,"turn":0.337354,"scale":1.33347,"seed":2888790},
{"piece":"tuft","x":3.94579,"z":1.861459,"turn":3.12601,"scale":1.71006,"seed":3891084},
{"piece":"tuft","x":3.372943,"z":4.368412,"turn":0.323157,"scale":1.809832,"seed":3842457},
{"piece":"tuft","x":-2.10948,"z":-1.713148,"turn":0.753248,"scale":0.84807,"seed":3942759},
{"piece":"tuft","x":0.359257,"z":-2.608953,"turn":0.835381,"scale":1.562245,"seed":3836445},
{"piece":"tuft","x":4.109829,"z":3.721159,"turn":4.372365,"scale":1.803887,"seed":6219790},
{"piece":"tuft","x":2.544462,"z":-3.600999,"turn":5.162684,"scale":1.568566,"seed":5858499},
{"piece":"tuft","x":-0.641625,"z":4.223793,"turn":3.381219,"scale":1.669518,"seed":7056958},
{"piece":"tuft","x":-2.530208,"z":0.81118,"turn":3.182065,"scale":1.596711,"seed":2752959},
{"piece":"tuft","x":-1.370773,"z":1.962017,"turn":0.331797,"scale":0.828236,"seed":363932},
{"piece":"tuft","x":4.426622,"z":-3.631691,"turn":4.41518,"scale":1.409262,"seed":8227708},
{"piece":"tuft","x":1.720021,"z":-3.323971,"turn":3.753473,"scale":1.391563,"seed":2177729},
{"piece":"tuft","x":2.980422,"z":-1.705308,"turn":6.044367,"scale":0.724084,"seed":3561737},
{"piece":"tuft","x":-3.374779,"z":-2.862552,"turn":3.303401,"scale":1.059941,"seed":5759583},
{"piece":"tuft","x":-0.396535,"z":-2.832065,"turn":0.768822,"scale":1.495481,"seed":5332467},
{"piece":"tuft","x":0.867914,"z":2.115311,"turn":3.778968,"scale":1.260471,"seed":8680412},
{"piece":"tuft","x":-3.336242,"z":1.163003,"turn":4.215497,"scale":0.751834,"seed":5228298},
{"piece":"tuft","x":-4.239441,"z":3.424736,"turn":0.495553,"scale":1.474481,"seed":5080409},
{"piece":"tuft","x":-0.801902,"z":-2.410894,"turn":3.294617,"scale":0.89461,"seed":8023267},
{"piece":"tuft","x":4.882527,"z":-1.246797,"turn":6.077046,"scale":1.070482,"seed":844372},
{"piece":"tuft","x":-0.930891,"z":3.054522,"turn":2.71672,"scale":1.264746,"seed":8995184},
{"piece":"tuft","x":-3.921792,"z":1.675788,"turn":4.658048,"scale":1.65521,"seed":3162362},
{"piece":"tuft","x":2.545708,"z":-3.168572,"turn":2.541339,"scale":1.754868,"seed":1070172},
{"piece":"tuft","x":2.691686,"z":2.414107,"turn":1.143151,"scale":0.777126,"seed":3124927},
{"piece":"tuft","x":-0.967097,"z":0.707614,"turn":4.174147,"scale":0.867405,"seed":7878760},
{"piece":"tuft","x":-3.216356,"z":-4.106718,"turn":5.742673,"scale":1.32735,"seed":5158916},
{"piece":"tuft","x":4.562045,"z":4.667049,"turn":4.161535,"scale":1.562855,"seed":733730},
{"piece":"tuft","x":0.412051,"z":-2.176879,"turn":2.019368,"scale":1.455939,"seed":8201929},
{"piece":"tuft","x":-4.608407,"z":3.761004,"turn":3.191455,"scale":1.58263,"seed":8886897},
{"piece":"tuft","x":-3.046545,"z":4.799931,"turn":3.61512,"scale":1.664475,"seed":1209156},
{"piece":"tuft","x":0.149393,"z":1.195887,"turn":3.154162,"scale":1.855693,"seed":2361036},
{"piece":"tuft","x":-0.777485,"z":-2.829994,"turn":0.575268,"scale":1.712274,"seed":6652777},
{"piece":"tuft","x":4.278587,"z":2.542875,"turn":0.354488,"scale":1.374684,"seed":6625311},
{"piece":"tuft","x":3.842754,"z":4.470022,"turn":2.167695,"scale":1.034566,"seed":4528472},
{"piece":"tuft","x":-3.526557,"z":-2.537528,"turn":4.571104,"scale":1.364091,"seed":532530},
{"piece":"tuft","x":2.946841,"z":-4.413229,"turn":0.526969,"scale":1.7853,"seed":4379030},
{"piece":"tuft","x":4.52011,"z":-2.422435,"turn":2.113785,"scale":0.842672,"seed":51200},
{"piece":"tuft","x":-0.279159,"z":-2.63811,"turn":1.822077,"scale":0.7482,"seed":2939454},
{"piece":"tuft","x":2.490166,"z":-1.629279,"turn":5.076324,"scale":1.39107,"seed":2578576},
{"piece":"tuft","x":1.5552,"z":1.909445,"turn":4.930727,"scale":0.914976,"seed":6874561},
{"piece":"tuft","x":3.30767,"z":-0.668228,"turn":2.202191,"scale":1.102175,"seed":1708673},
{"piece":"tuft","x":4.773774,"z":4.902629,"turn":2.299942,"scale":1.127689,"seed":7103543},
{"piece":"tuft","x":0.392452,"z":-0.587137,"turn":4.388743,"scale":1.590287,"seed":2957603},
{"piece":"tuft","x":1.426357,"z":0.639789,"turn":5.240929,"scale":1.507675,"seed":1340122},
{"piece":"tuft","x":1.039536,"z":0.51197,"turn":4.06398,"scale":1.438259,"seed":1646117},
{"piece":"tuft","x":0.69594,"z":4.302998,"turn":5.753614,"scale":0.801157,"seed":8000424},
{"piece":"tuft","x":1.32437,"z":-2.40523,"turn":3.847752,"scale":1.684532,"seed":6006360},
{"piece":"tuft","x":3.527768,"z":-0.752959,"turn":4.371516,"scale":1.309101,"seed":877188},
{"piece":"tuft","x":2.419876,"z":-1.636239,"turn":4.325603,"scale":1.419439,"seed":7250841},
{"piece":"tuft","x":-3.127507,"z":3.822874,"turn":2.362275,"scale":1.745948,"seed":8582533},
{"piece":"tuft","x":-2.745212,"z":-0.948899,"turn":4.372553,"scale":0.981532,"seed":5613905},
{"piece":"tuft","x":-2.751722,"z":4.493142,"turn":3.280402,"scale":1.640285,"seed":5058847},
{"piece":"tuft","x":2.938402,"z":3.932394,"turn":4.973044,"scale":0.756379,"seed":502035},
{"piece":"tuft","x":-1.622653,"z":-4.517917,"turn":3.380456,"scale":1.394054,"seed":6477282},
{"piece":"tuft","x":3.379594,"z":2.456594,"turn":5.862689,"scale":1.681333,"seed":3845482},
{"piece":"tuft","x":2.724984,"z":0.915657,"turn":2.704081,"scale":1.479526,"seed":2601134},
{"piece":"tuft","x":4.146974,"z":1.042315,"turn":4.08504,"scale":1.560706,"seed":5240234},
{"piece":"tuft","x":-0.806612,"z":4.712735,"turn":1.742985,"scale":1.520233,"seed":842799},
{"piece":"tuft","x":2.69956,"z":-1.122683,"turn":5.870897,"scale":0.914036,"seed":2680147},
{"piece":"tuft","x":-3.978626,"z":4.330841,"turn":3.360523,"scale":0.820297,"seed":8227412},
{"piece":"tuft","x":-4.229373,"z":-0.67454,"turn":0.809148,"scale":1.55024,"seed":558546},
{"piece":"tuft","x":3.684887,"z":-1.059159,"turn":0.740774,"scale":1.319582,"seed":1587809},
{"piece":"tuft","x":-2.793401,"z":-3.187094,"turn":3.673076,"scale":1.152635,"seed":7191605},
{"piece":"tuft","x":4.283544,"z":3.707155,"turn":4.406748,"scale":1.830773,"seed":5855754},
{"piece":"tuft","x":-0.838535,"z":-2.280827,"turn":4.467572,"scale":1.316712,"seed":1656118},
{"piece":"tuft","x":4.167172,"z":4.526735,"turn":4.934556,"scale":0.724644,"seed":1770237},
{"piece":"tuft","x":1.755323,"z":-2.570752,"turn":5.637729,"scale":1.090509,"seed":3745813},
{"piece":"tuft","x":-4.921581,"z":0.583691,"turn":5.044894,"scale":0.904179,"seed":7734272},
{"piece":"tuft","x":-4.573804,"z":-4.094332,"turn":2.937054,"scale":1.629995,"seed":2783015},
{"piece":"tuft","x":-4.51146,"z":-2.895498,"turn":4.865253,"scale":1.689639,"seed":8651416},
{"piece":"tuft","x":-3.88267,"z":4.701458,"turn":5.084854,"scale":0.782977,"seed":6007465},
{"piece":"tuft","x":-3.490943,"z":-4.909052,"turn":4.645043,"scale":0.82274,"seed":421152},
{"piece":"tuft","x":0.589633,"z":1.605273,"turn":3.608825,"scale":0.84501,"seed":1711965},
{"piece":"tuft","x":-2.833126,"z":3.559779,"turn":5.946889,"scale":1.062115,"seed":5575855},
{"piece":"tuft","x":2.387708,"z":0.818494,"turn":4.19054,"scale":1.098686,"seed":4159724},
{"piece":"tuft","x":3.380001,"z":3.582331,"turn":5.006704,"scale":1.488497,"seed":5985346},
{"piece":"tuft","x":-3.989654,"z":1.344747,"turn":1.933013,"scale":1.014434,"seed":5744909},
{"piece":"tuft","x":4.860006,"z":-2.659505,"turn":2.53436,"scale":1.240407,"seed":3540796},
{"piece":"tuft","x":4.501692,"z":3.568375,"turn":2.626668,"scale":1.8248,"seed":8239402},
{"piece":"tuft","x":-4.691469,"z":1.535991,"turn":5.860969,"scale":0.833123,"seed":8771843},
{"piece":"tuft","x":-1.802787,"z":-2.114161,"turn":0.148251,"scale":1.153227,"seed":74721},
{"piece":"tuft","x":-4.815762,"z":-4.669477,"turn":1.19188,"scale":1.699845,"seed":7137993},
{"piece":"tuft","x":0.669147,"z":3.00331,"turn":3.780187,"scale":0.766905,"seed":8568264},
{"piece":"tuft","x":4.104997,"z":-2.729279,"turn":1.860304,"scale":1.82312,"seed":4845215},
{"piece":"tuft","x":-1.189625,"z":-3.260711,"turn":5.825298,"scale":1.40857,"seed":8873772},
{"piece":"tuft","x":-2.638537,"z":-4.335682,"turn":0.185616,"scale":1.455101,"seed":7752577},
{"piece":"tuft","x":1.5929,"z":-0.893583,"turn":0.889785,"scale":1.463986,"seed":797686},
{"piece":"tuft","x":-1.499884,"z":3.54836,"turn":2.458324,"scale":1.6031,"seed":2097661},
{"piece":"tuft","x":3.147984,"z":1.101895,"turn":0.515851,"scale":1.471443,"seed":4725420},
{"piece":"tuft","x":0.647403,"z":4.163135,"turn":5.477056,"scale":0.705365,"seed":6502408},
{"piece":"tuft","x":-2.608302,"z":1.383118,"turn":1.558541,"scale":0.783026,"seed":668232},
{"piece":"tuft","x":3.51947,"z":3.595127,"turn":3.417112,"scale":1.523359,"seed":3797948},
{"piece":"tuft","x":0.213024,"z":1.762879,"turn":1.721402,"scale":0.739817,"seed":4706170},
{"piece":"tuft","x":-0.297848,"z":4.032128,"turn":1.766823,"scale":1.801233,"seed":8835233},
{"piece":"tuft","x":-1.388379,"z":-2.47684,"turn":0.400125,"scale":1.244426,"seed":8451907},
{"piece":"tuft","x":4.437086,"z":2.028052,"turn":3.495763,"scale":1.002824,"seed":2038752},
{"piece":"tuft","x":-3.086451,"z":-1.861615,"turn":5.289862,"scale":1.620214,"seed":2057072},
{"piece":"tuft","x":2.217796,"z":4.388468,"turn":2.181384,"scale":1.611855,"seed":4187709},
{"piece":"tuft","x":3.720658,"z":3.866194,"turn":3.716195,"scale":1.847545,"seed":2784823},
{"piece":"tuft","x":0.273897,"z":2.452544,"turn":6.140863,"scale":0.802657,"seed":2220000},
{"piece":"tuft","x":-4.384894,"z":-3.540996,"turn":4.102469,"scale":1.130184,"seed":7758833},
{"piece":"tuft","x":-4.581928,"z":0.92795,"turn":0.993562,"scale":1.647038,"seed":8828465},
{"piece":"tuft","x":0.036291,"z":-4.342079,"turn":4.164557,"scale":1.689306,"seed":1467322},
{"piece":"tuft","x":2.371596,"z":4.518111,"turn":3.617966,"scale":0.776086,"seed":5301672},
{"piece":"tuft","x":-0.430398,"z":-0.594563,"turn":1.632481,"scale":1.285132,"seed":2316583},
{"piece":"tuft","x":-2.449681,"z":1.682649,"turn":3.64891,"scale":0.855356,"seed":8447488},
{"piece":"tuft","x":-1.929115,"z":1.005021,"turn":1.864998,"scale":1.278187,"seed":554172},
{"piece":"tuft","x":0.556788,"z":3.93103,"turn":2.034038,"scale":1.041383,"seed":8303995},
{"piece":"tuft","x":-2.00364,"z":-2.370679,"turn":1.968165,"scale":0.878256,"seed":6180522},
{"piece":"tuft","x":-4.537838,"z":-4.388213,"turn":5.159936,"scale":1.513254,"seed":7752112},
{"piece":"tuft","x":4.248215,"z":4.169387,"turn":0.507993,"scale":1.018329,"seed":1536923},
{"piece":"tuft","x":4.421379,"z":-3.887305,"turn":0.961597,"scale":1.401146,"seed":4451230},
{"piece":"tuft","x":-3.502343,"z":1.287102,"turn":6.127188,"scale":1.795789,"seed":1408222},
{"piece":"tuft","x":1.61186,"z":0.915901,"turn":5.164445,"scale":0.794771,"seed":7589162},
{"piece":"tuft","x":-1.550882,"z":-2.736725,"turn":4.60492,"scale":0.979402,"seed":2452227},
{"piece":"tuft","x":3.291676,"z":-2.805944,"turn":5.812212,"scale":1.404711,"seed":4283570},
{"piece":"tuft","x":4.665889,"z":2.513394,"turn":2.732872,"scale":0.89224,"seed":2612615},
{"piece":"tuft","x":0.955617,"z":1.540648,"turn":5.96905,"scale":0.909231,"seed":4673067},
{"piece":"tuft","x":-4.658812,"z":1.463954,"turn":3.866337,"scale":1.651063,"seed":2604678},
{"piece":"tuft","x":-4.841123,"z":2.961538,"turn":0.308125,"scale":1.534362,"seed":6435246},
{"piece":"tuft","x":-0.858923,"z":2.150274,"turn":1.86628,"scale":1.388001,"seed":4949384},
{"piece":"tuft","x":-1.868242,"z":-4.769801,"turn":5.371997,"scale":1.560929,"seed":3340831},
{"piece":"tuft","x":4.833083,"z":2.970255,"turn":0.740839,"scale":0.736118,"seed":3123880},
{"piece":"tuft","x":4.414903,"z":-0.125794,"turn":4.375606,"scale":0.880581,"seed":7051216},
{"piece":"tuft","x":1.427795,"z":2.987785,"turn":3.230443,"scale":1.850705,"seed":7322626},
{"piece":"tuft","x":3.987979,"z":-0.616155,"turn":6.089916,"scale":1.737857,"seed":3807101},
{"piece":"tuft","x":0.263705,"z":1.631089,"turn":5.714379,"scale":1.004153,"seed":3923453},
{"piece":"tuft","x":-0.331701,"z":3.229118,"turn":3.634072,"scale":0.825808,"seed":4228343},
{"piece":"tuft","x":-4.441835,"z":1.308953,"turn":3.166467,"scale":0.77937,"seed":1114957},
{"piece":"tuft","x":-3.756135,"z":1.086099,"turn":1.674422,"scale":1.360426,"seed":1253280},
{"piece":"tuft","x":0.950889,"z":1.984257,"turn":5.246368,"scale":0.713546,"seed":4855398},
{"piece":"tuft","x":-3.608188,"z":1.137831,"turn":0.238103,"scale":1.651492,"seed":3797513},
{"piece":"tuft","x":-4.137995,"z":2.534819,"turn":0.157129,"scale":1.372442,"seed":7043594},
{"piece":"tuft","x":-3.024225,"z":-1.071649,"turn":3.991785,"scale":0.951266,"seed":6817569},
{"piece":"tuft","x":2.259847,"z":1.275097,"turn":3.573743,"scale":1.414881,"seed":2711776},
{"piece":"tuft","x":0.254533,"z":2.99928,"turn":5.279136,"scale":1.7247,"seed":5706867},
{"piece":"tuft","x":-1.942031,"z":-4.915119,"turn":4.02808,"scale":1.059687,"seed":295882},
{"piece":"tuft","x":-4.79146,"z":-1.301033,"turn":5.931629,"scale":1.073472,"seed":6744506},
{"piece":"tuft","x":-3.857838,"z":1.739796,"turn":4.778088,"scale":1.029208,"seed":4238524},
{"piece":"tuft","x":4.104319,"z":-2.13217,"turn":3.74378,"scale":1.433189,"seed":3151900},
{"piece":"tuft","x":0.073356,"z":-1.897314,"turn":6.06993,"scale":1.015069,"seed":7468071},
{"piece":"tuft","x":-2.179411,"z":-4.371532,"turn":5.024045,"scale":1.648735,"seed":4497993},
{"piece":"tuft","x":0.691143,"z":3.161778,"turn":1.364671,"scale":0.748208,"seed":807199},
{"piece":"tuft","x":3.94253,"z":2.869184,"turn":1.177225,"scale":1.522371,"seed":5540925},
{"piece":"tuft","x":3.768666,"z":-4.564317,"turn":0.580449,"scale":1.083118,"seed":3422647},
{"piece":"tuft","x":0.38257,"z":0.595982,"turn":1.352749,"scale":1.570407,"seed":2792579},
{"piece":"tuft","x":-2.729342,"z":-1.059725,"turn":0.976519,"scale":1.551544,"seed":825959},
{"piece":"tuft","x":2.012597,"z":2.411925,"turn":5.848169,"scale":1.15438,"seed":5336736},
{"piece":"tuft","x":1.158662,"z":2.470566,"turn":0.267839,"scale":1.586763,"seed":8466167},
{"piece":"tuft","x":1.629265,"z":-2.970712,"turn":4.612679,"scale":1.223121,"seed":8595550},
{"piece":"tuft","x":-1.513745,"z":0.832398,"turn":1.675673,"scale":1.002768,"seed":6720068},
{"piece":"tuft","x":-1.124127,"z":1.620637,"turn":1.74072,"scale":1.649359,"seed":8272155},
{"piece":"tuft","x":-4.88956,"z":1.01534,"turn":4.516806,"scale":1.062562,"seed":3788299},
{"piece":"tuft","x":-1.034561,"z":1.299736,"turn":5.640704,"scale":1.760378,"seed":4888478},
{"piece":"tuft","x":4.66963,"z":-0.050699,"turn":3.853071,"scale":1.348255,"seed":3395995},
{"piece":"tuft","x":0.904118,"z":-1.945497,"turn":3.55224,"scale":1.420802,"seed":438504},
{"piece":"tuft","x":3.381462,"z":4.058431,"turn":3.551564,"scale":0.727061,"seed":2174070},
{"piece":"tuft","x":2.79512,"z":1.856116,"turn":1.458812,"scale":1.248579,"seed":1749113},
{"piece":"tuft","x":-4.434964,"z":-2.097072,"turn":3.429384,"scale":1.480836,"seed":7343004},
{"piece":"tuft","x":-3.052965,"z":0.725064,"turn":3.900328,"scale":1.017538,"seed":8548376},
{"piece":"tuft","x":3.940724,"z":1.65128,"turn":0.152131,"scale":1.351736,"seed":8847018},
{"piece":"tuft","x":4.17144,"z":-4.767789,"turn":4.05973,"scale":1.659588,"seed":5350095},
{"piece":"tuft","x":-1.978156,"z":-1.294763,"turn":3.629928,"scale":0.974404,"seed":4183729},
{"piece":"tuft","x":-0.528674,"z":-2.707339,"turn":4.052339,"scale":1.651218,"seed":749990},
{"piece":"tuft","x":1.003342,"z":-2.697212,"turn":0.737899,"scale":1.245091,"seed":6505960},
{"piece":"tuft","x":-4.01733,"z":1.202575,"turn":4.806474,"scale":1.785977,"seed":8112697},
{"piece":"tuft","x":3.579684,"z":-3.667813,"turn":2.983789,"scale":1.575456,"seed":5908857},
{"piece":"tuft","x":3.0208,"z":-4.047034,"turn":6.110553,"scale":0.772483,"seed":5505650},
{"piece":"tuft","x":1.254965,"z":2.309331,"turn":0.325833,"scale":1.837825,"seed":4405272},
{"piece":"tuft","x":1.041343,"z":-3.372479,"turn":3.000528,"scale":1.563823,"seed":1241775},
{"piece":"tuft","x":-0.018813,"z":0.496633,"turn":5.154234,"scale":1.014933,"seed":8405036},
{"piece":"tuft","x":-3.374133,"z":3.734678,"turn":4.279244,"scale":0.732811,"seed":2696982},
{"piece":"tuft","x":-1.15896,"z":1.467787,"turn":3.265947,"scale":0.716696,"seed":1824232},
{"piece":"tuft","x":1.699535,"z":3.467713,"turn":5.285569,"scale":0.812028,"seed":3757623},
{"piece":"tuft","x":-0.233372,"z":-3.750944,"turn":2.687258,"scale":1.505458,"seed":6990585},
{"piece":"tuft","x":-1.296916,"z":-1.28367,"turn":2.303277,"scale":1.169379,"seed":471315},
{"piece":"tuft","x":-0.628513,"z":4.752145,"turn":5.68268,"scale":1.558425,"seed":4516878},
{"piece":"tuft","x":-3.775585,"z":-1.831164,"turn":5.62732,"scale":1.085176,"seed":6720148},
{"piece":"tuft","x":0.94155,"z":3.466647,"turn":1.529902,"scale":1.187084,"seed":5429347},
{"piece":"tuft","x":2.630551,"z":1.699472,"turn":2.445165,"scale":0.996864,"seed":1132619},
{"piece":"tuft","x":2.824121,"z":-2.395586,"turn":1.198239,"scale":0.797955,"seed":2906216},
{"piece":"tuft","x":0.555415,"z":1.58436,"turn":2.107027,"scale":1.817844,"seed":3785577},
{"piece":"tuft","x":-0.14779,"z":-4.733574,"turn":3.06876,"scale":1.431955,"seed":8512632},
{"piece":"tuft","x":-0.784171,"z":3.098336,"turn":3.74836,"scale":0.979533,"seed":7503555},
{"piece":"tuft","x":1.919413,"z":-1.656326,"turn":1.016504,"scale":1.224264,"seed":6380827},
{"piece":"tuft","x":4.363825,"z":-2.369363,"turn":1.489461,"scale":1.869838,"seed":8886040},
{"piece":"tuft","x":-1.322654,"z":-2.408489,"turn":4.535902,"scale":1.141612,"seed":7847199},
{"piece":"tuft","x":-1.401277,"z":-3.820727,"turn":2.90201,"scale":0.967013,"seed":3057700},
{"piece":"tuft","x":-2.237293,"z":3.748982,"turn":4.426109,"scale":0.938856,"seed":7661119},
{"piece":"tuft","x":4.713367,"z":2.084443,"turn":4.588784,"scale":1.303561,"seed":7523431},
{"piece":"tuft","x":4.738768,"z":-2.541163,"turn":5.213472,"scale":1.392362,"seed":8082358},
{"piece":"tuft","x":-1.989487,"z":-2.4988,"turn":4.854327,"scale":0.928515,"seed":864515},
{"piece":"tuft","x":1.377366,"z":-4.415929,"turn":4.721976,"scale":0.696968,"seed":2021159},
{"piece":"tuft","x":-0.757323,"z":-0.782329,"turn":4.20728,"scale":1.656974,"seed":5355553},
{"piece":"tuft","x":1.213466,"z":2.471015,"turn":2.40028,"scale":0.816772,"seed":888818},
{"piece":"tuft","x":4.360898,"z":-3.060307,"turn":3.579512,"scale":1.804604,"seed":4973120},
{"piece":"tuft","x":-0.672429,"z":-4.167005,"turn":6.101658,"scale":1.764741,"seed":6452700},
{"piece":"tuft","x":2.26085,"z":4.010695,"turn":3.039843,"scale":0.904835,"seed":166074},
{"piece":"tuft","x":-0.400468,"z":4.276769,"turn":5.170101,"scale":1.333916,"seed":715574},
{"piece":"tuft","x":-2.143337,"z":4.90754,"turn":0.229735,"scale":0.761639,"seed":4408151},
{"piece":"tuft","x":-3.505914,"z":0.962566,"turn":1.727335,"scale":1.405383,"seed":1926931},
{"piece":"tuft","x":-2.698652,"z":-4.240939,"turn":3.93763,"scale":1.477743,"seed":3499822},
{"piece":"tuft","x":2.966188,"z":2.676575,"turn":0.569438,"scale":1.568111,"seed":5186651},
{"piece":"tuft","x":-3.886665,"z":-2.345723,"turn":1.116323,"scale":1.171072,"seed":7575968},
{"piece":"tuft","x":-1.504681,"z":-4.740794,"turn":5.638619,"scale":1.129631,"seed":3942389},
{"piece":"tuft","x":-0.35093,"z":3.568683,"turn":0.746122,"scale":1.096685,"seed":4945745},
{"piece":"tuft","x":3.362633,"z":-2.901252,"turn":4.801061,"scale":1.147853,"seed":8007578},
{"piece":"tuft","x":-3.958739,"z":-4.114109,"turn":1.091253,"scale":1.145297,"seed":7477853},
{"piece":"tuft","x":4.714364,"z":4.553218,"turn":1.781346,"scale":0.777155,"seed":6698194},
{"piece":"tuft","x":3.211712,"z":2.507457,"turn":1.971636,"scale":1.045414,"seed":2667419},
{"piece":"tuft","x":2.831301,"z":-4.418546,"turn":1.066079,"scale":1.577558,"seed":6815467},
{"piece":"tuft","x":-2.781357,"z":3.769637,"turn":2.852296,"scale":1.264094,"seed":4887690},
{"piece":"tuft","x":2.164608,"z":-1.495119,"turn":0.275994,"scale":1.794653,"seed":3082344},
{"piece":"tuft","x":-4.440585,"z":-2.064991,"turn":1.786316,"scale":1.422479,"seed":6899337},
{"piece":"tuft","x":3.814905,"z":1.943393,"turn":2.34819,"scale":1.05902,"seed":1059810},
{"piece":"tuft","x":-3.364747,"z":-1.479423,"turn":5.654401,"scale":1.578162,"seed":2649979},
{"piece":"tuft","x":0.064158,"z":3.894869,"turn":0.541581,"scale":1.848497,"seed":2384505},
{"piece":"tuft","x":4.890896,"z":3.924394,"turn":1.970735,"scale":0.908278,"seed":1768506},
{"piece":"tuft","x":0.302357,"z":-0.584123,"turn":3.481005,"scale":0.765187,"seed":5863605},
{"piece":"tuft","x":-1.56657,"z":-1.65307,"turn":4.768507,"scale":1.292485,"seed":7712750},
{"piece":"tuft","x":1.111425,"z":3.211521,"turn":0.338578,"scale":0.758361,"seed":5663114},
{"piece":"tuft","x":-1.940283,"z":2.684059,"turn":1.867124,"scale":0.850104,"seed":2953212},
{"piece":"tuft","x":2.271409,"z":4.403123,"turn":2.527911,"scale":1.657236,"seed":5385809},
{"piece":"tuft","x":4.621916,"z":1.104275,"turn":3.461642,"scale":0.820978,"seed":4822435},
{"piece":"tuft","x":-2.04707,"z":2.048237,"turn":5.616689,"scale":1.655711,"seed":3374966},
{"piece":"tuft","x":-1.350885,"z":-2.214044,"turn":0.104149,"scale":0.910283,"seed":4898408},
{"piece":"tuft","x":1.114127,"z":4.200404,"turn":1.809296,"scale":0.847205,"seed":7022284},
{"piece":"tuft","x":-4.574718,"z":3.441493,"turn":2.814261,"scale":1.030415,"seed":2357733},
{"piece":"tuft","x":1.506127,"z":2.119124,"turn":3.046268,"scale":1.396912,"seed":4961735},
{"piece":"tuft","x":2.481402,"z":-0.742544,"turn":3.862295,"scale":1.247844,"seed":752160},
{"piece":"tuft","x":-1.786048,"z":3.922047,"turn":1.196085,"scale":1.099133,"seed":3133723},
{"piece":"tuft","x":-1.522337,"z":0.61436,"turn":4.811214,"scale":0.738481,"seed":7038794},
{"piece":"tuft","x":4.859564,"z":1.630635,"turn":5.665589,"scale":1.165805,"seed":2204400},
{"piece":"tuft","x":-4.78257,"z":0.001035,"turn":2.073149,"scale":0.799961,"seed":4030497},
{"piece":"tuft","x":4.314047,"z":2.309638,"turn":3.840065,"scale":1.268777,"seed":580609},
{"piece":"tuft","x":2.115455,"z":0.685385,"turn":2.509038,"scale":0.913334,"seed":3205448},
{"piece":"tuft","x":1.757909,"z":-4.537608,"turn":5.193003,"scale":0.985601,"seed":1892485},
{"piece":"tuft","x":-1.431682,"z":-4.583395,"turn":5.113659,"scale":1.656079,"seed":3128273},
{"piece":"tuft","x":-3.236733,"z":-3.524349,"turn":1.737869,"scale":1.556912,"seed":1676941},
{"piece":"tuft","x":-2.450245,"z":0.511667,"turn":4.612114,"scale":1.283661,"seed":1827912},
{"piece":"tuft","x":-2.745683,"z":-1.333592,"turn":5.219141,"scale":0.852288,"seed":3172764},
{"piece":"tuft","x":1.127572,"z":-2.94957,"turn":4.380861,"scale":1.087446,"seed":1931718},
{"piece":"tuft","x":-2.049335,"z":1.509882,"turn":5.800777,"scale":0.887329,"seed":2768944},
{"piece":"tuft","x":4.163696,"z":-0.407796,"turn":3.439305,"scale":0.693471,"seed":3424341},
{"piece":"tuft","x":-0.491855,"z":-0.503905,"turn":5.62207,"scale":0.797809,"seed":7731188},
{"piece":"tuft","x":-3.464495,"z":-3.173363,"turn":2.742649,"scale":1.023659,"seed":4642785},
{"piece":"tuft","x":-3.889466,"z":2.107669,"turn":4.00742,"scale":1.460977,"seed":1263892},
{"piece":"tuft","x":2.363524,"z":3.001467,"turn":6.213494,"scale":0.816724,"seed":7466639},
{"piece":"tuft","x":-0.844736,"z":3.162423,"turn":1.160379,"scale":1.836262,"seed":3188792},
{"piece":"tuft","x":0.961875,"z":-3.845227,"turn":1.142213,"scale":1.696568,"seed":5939263},
{"piece":"tuft","x":-0.459091,"z":-3.053229,"turn":0.527325,"scale":1.524447,"seed":7600622},
{"piece":"tuft","x":-0.896985,"z":3.981065,"turn":1.672064,"scale":1.088682,"seed":5171198},
{"piece":"tuft","x":-4.908087,"z":3.996158,"turn":1.337329,"scale":1.579255,"seed":3570535},
{"piece":"tuft","x":4.806825,"z":4.445128,"turn":2.17591,"scale":1.166081,"seed":444966},
{"piece":"tuft","x":-1.138804,"z":4.66828,"turn":3.036873,"scale":1.589341,"seed":375034},
{"piece":"tuft","x":3.563984,"z":0.727433,"turn":5.575571,"scale":1.852954,"seed":2486945},
{"piece":"tuft","x":1.258909,"z":4.907955,"turn":3.082893,"scale":1.373232,"seed":2238919},
{"piece":"fern","x":-0.463,"z":3.451,"turn":6.279032,"scale":1.26,"seed":5744549},
{"piece":"fern","x":2.34,"z":1.91,"turn":5.003165,"scale":0.91,"seed":2081173},
{"piece":"shield","x":0.277,"z":1.36,"turn":1.537894,"scale":1.14,"seed":4173556},
{"piece":"shield","x":-0.72,"z":1.81,"turn":4.079957,"scale":1.28,"seed":392440},
{"piece":"shield","x":0.79,"z":2.127,"turn":4.637368,"scale":1.21,"seed":1329178},
{"piece":"bracken","x":2.21,"z":2.84,"turn":3.979673,"scale":0.85,"seed":5218713},
{"piece":"bracken","x":-1.26,"z":1.38,"turn":1.690943,"scale":0.97,"seed":8721703},
{"piece":"shield","x":0.65,"z":1.78,"turn":0.796799,"scale":1,"seed":2498924},
{"piece":"grass","x":0.459,"z":1.586,"turn":1.18525,"scale":1,"seed":4715203},
{"piece":"sorrel","x":-0.1,"z":0.952,"turn":4.21309,"scale":1,"seed":3220925},
{"piece":"violet","x":0.347,"z":1.062,"turn":2.852124,"scale":1,"seed":103316},
{"piece":"sorrel","x":0.636,"z":1.41,"turn":4.102014,"scale":1,"seed":953568},
{"piece":"sorrel","x":0.976,"z":1.114,"turn":0.016508,"scale":1,"seed":6297382},
{"piece":"sorrel","x":1.17,"z":0.971,"turn":0.060036,"scale":1,"seed":3944716},
{"piece":"club","x":-0.373,"z":1.001,"turn":2.536448,"scale":1,"seed":3499810},
{"piece":"violet","x":1.147,"z":0.796,"turn":0.019749,"scale":1,"seed":7283920},
{"piece":"velvet","x":-0.291,"z":1.33,"turn":5.4998,"scale":1.16,"seed":2701818},
{"piece":"velvet","x":0.242,"z":1.149,"turn":4.901601,"scale":1.22,"seed":7989658},
{"piece":"velvet","x":1.045,"z":0.69,"turn":0.045038,"scale":1.28,"seed":3946220},
{"piece":"velvet","x":0.89,"z":0.91,"turn":2.596901,"scale":1.16,"seed":2163896},
{"piece":"velvet","x":1.548,"z":1.71,"turn":1.005929,"scale":1.36,"seed":7184674},
{"piece":"velvet","x":0.589,"z":1.77,"turn":2.110667,"scale":1.65,"seed":2813546},
{"piece":"velvet","x":0.436,"z":1.67,"turn":3.554778,"scale":1.02,"seed":6452905},
{"piece":"seedling","x":1.188,"z":1.421,"turn":3.160334,"scale":1.28,"seed":4735838},
{"piece":"velvet","x":1.05,"z":1.98,"turn":1.690027,"scale":1.32,"seed":7011244},
{"piece":"velvet","x":1.43,"z":1.83,"turn":5.230401,"scale":1.46,"seed":3752428},
{"piece":"velvet","x":1.32,"z":1.989,"turn":4.804123,"scale":1.84,"seed":8781971},
{"piece":"velvet","x":0.95,"z":2.32,"turn":1.852051,"scale":1.5,"seed":4619822},
{"piece":"velvet","x":0.24,"z":1.84,"turn":3.991531,"scale":1.48,"seed":3069810},
{"piece":"woodlouse","x":-0.086,"z":0.733,"turn":3.471696,"scale":1.069268,"seed":315249},
{"piece":"woodlouse","x":-0.116,"z":0.717,"turn":1.10326,"scale":1.116289,"seed":5981184},
{"piece":"woodlouse","x":-0.146,"z":0.701,"turn":4.315678,"scale":1.052543,"seed":5042311},
{"piece":"woodlouse","x":-0.176,"z":0.685,"turn":4.655237,"scale":1.062687,"seed":4984728},
{"piece":"woodlouse","x":-0.206,"z":0.669,"turn":2.648345,"scale":0.881259,"seed":5769398},
{"piece":"woodlouse","x":-0.236,"z":0.653,"turn":5.350002,"scale":0.867897,"seed":4223927},
{"piece":"woodlouse","x":-1.092,"z":0.436668,"turn":0.64,"scale":1,"seed":5998696,"y":0.904841,"rx":1.302,"host":"giant","angle":1.302},
{"piece":"moss","x":0.101484,"z":-0.117106,"turn":0.672399,"scale":1.040252,"seed":7485757,"y":1.439357,"rx":-0.227634,"host":"giant","angle":-0.227634},
{"piece":"moss","x":1.169839,"z":-0.131054,"turn":1.626188,"scale":1.119188,"seed":2490313,"y":1.37893,"rx":-0.260572,"host":"giant","angle":-0.260572},
{"piece":"moss","x":-0.176627,"z":-0.15661,"turn":5.128635,"scale":1.119084,"seed":6753018,"y":1.40922,"rx":-0.280355,"host":"giant","angle":-0.280355},
{"piece":"moss","x":-0.847111,"z":0.075934,"turn":4.949249,"scale":0.997633,"seed":1786173,"y":1.391957,"rx":0.194651,"host":"giant","angle":0.194651},
{"piece":"moss","x":2.531291,"z":-0.060196,"turn":4.548945,"scale":1.035836,"seed":7456952,"y":1.063089,"rx":-0.028736,"host":"giant","angle":-0.028736},
{"piece":"moss","x":1.413433,"z":-0.069852,"turn":0.597942,"scale":0.978633,"seed":4654977,"y":1.351947,"rx":-0.121803,"host":"giant","angle":-0.121803},
{"piece":"moss","x":-1.420164,"z":-0.060212,"turn":1.230077,"scale":1.045068,"seed":4800068,"y":1.327432,"rx":0.01345,"host":"giant","angle":0.01345},
{"piece":"moss","x":0.537795,"z":0.068646,"turn":0.271921,"scale":0.96596,"seed":5138664,"y":1.477428,"rx":0.090399,"host":"giant","angle":0.090399},
{"piece":"moss","x":1.064857,"z":-0.129092,"turn":4.718704,"scale":1.04622,"seed":4004779,"y":1.396742,"rx":-0.260332,"host":"giant","angle":-0.260332},
{"piece":"moss","x":1.054444,"z":0.053517,"turn":0.856342,"scale":1.15437,"seed":7737034,"y":1.400992,"rx":0.090044,"host":"giant","angle":0.090044},
{"piece":"moss","x":-0.409002,"z":0.028288,"turn":1.942298,"scale":1.166917,"seed":1704548,"y":1.436636,"rx":0.072047,"host":"giant","angle":0.072047},
{"piece":"moss","x":1.619474,"z":-0.003243,"turn":5.336851,"scale":1.026166,"seed":7025837,"y":1.291827,"rx":0.030849,"host":"giant","angle":0.030849},
{"piece":"moss","x":-0.177498,"z":-0.072549,"turn":4.027471,"scale":1.158834,"seed":2260150,"y":1.440556,"rx":-0.123834,"host":"giant","angle":-0.123834},
{"piece":"moss","x":0.994103,"z":-0.096632,"turn":2.082376,"scale":0.994664,"seed":2538098,"y":1.429585,"rx":-0.194354,"host":"giant","angle":-0.194354},
{"piece":"moss","x":-1.289063,"z":-0.163587,"turn":5.492848,"scale":1.134256,"seed":1511065,"y":1.34002,"rx":-0.166148,"host":"giant","angle":-0.166148},
{"piece":"moss","x":-0.564805,"z":0.008703,"turn":0.518502,"scale":0.992425,"seed":7022654,"y":1.41745,"rx":0.054932,"host":"giant","angle":0.054932},
{"piece":"moss","x":0.707386,"z":-0.034253,"turn":6.207702,"scale":1.140118,"seed":6684524,"y":1.457092,"rx":-0.090298,"host":"giant","angle":-0.090298},
{"piece":"violet","x":1.963337,"z":1.453864,"turn":1.096304,"scale":0.981601,"seed":2528330},
{"piece":"sorrel","x":2.393999,"z":1.522733,"turn":0.821216,"scale":0.905567,"seed":4478661},
{"piece":"wintergreen","x":2.290954,"z":1.516999,"turn":3.574827,"scale":1.306973,"seed":2908723},
{"piece":"tuft","x":2.426934,"z":0.957047,"turn":4.622707,"scale":1.030107,"seed":5993212},
{"piece":"violet","x":2.438267,"z":1.729845,"turn":3.964617,"scale":1.259389,"seed":158196},
{"piece":"sorrel","x":2.653791,"z":1.100941,"turn":3.075225,"scale":1.020385,"seed":6840371},
{"piece":"wintergreen","x":2.643059,"z":0.81475,"turn":1.401456,"scale":1.096247,"seed":4541101},
{"piece":"tuft","x":2.789809,"z":1.037851,"turn":1.237588,"scale":0.966199,"seed":7412935},
{"piece":"violet","x":2.521999,"z":1.338489,"turn":1.713931,"scale":0.955208,"seed":8730846},
{"piece":"sorrel","x":2.907288,"z":1.264998,"turn":3.816003,"scale":1.016663,"seed":6157111},
{"piece":"wintergreen","x":2.376914,"z":1.029708,"turn":1.13278,"scale":1.061611,"seed":2872814},
{"piece":"tuft","x":2.937594,"z":1.641124,"turn":0.882652,"scale":1.100114,"seed":7811032},
{"piece":"violet","x":2.316527,"z":1.209676,"turn":3.735361,"scale":1.321932,"seed":3994070},
{"piece":"sorrel","x":1.84696,"z":1.596065,"turn":2.647183,"scale":1.056525,"seed":1922961},
{"piece":"wintergreen","x":2.197451,"z":1.549584,"turn":0.435335,"scale":0.958011,"seed":4605911},
{"piece":"tuft","x":2.513884,"z":1.240656,"turn":6.05702,"scale":1.077164,"seed":8462690},
{"piece":"violet","x":2.177341,"z":1.527552,"turn":3.522072,"scale":0.851681,"seed":4757782},
{"piece":"sorrel","x":2.042437,"z":1.430766,"turn":2.41568,"scale":0.8446,"seed":2179537},
{"piece":"wintergreen","x":1.959326,"z":1.333654,"turn":2.904959,"scale":1.148675,"seed":8405419},
{"piece":"tuft","x":2.493536,"z":1.26808,"turn":6.050989,"scale":0.889941,"seed":3630939},
{"piece":"violet","x":1.927905,"z":1.484272,"turn":3.151581,"scale":0.858086,"seed":8866988},
{"piece":"sorrel","x":1.793216,"z":1.698827,"turn":4.802176,"scale":0.891895,"seed":6963889},
{"piece":"wintergreen","x":2.082774,"z":1.369712,"turn":3.000816,"scale":1.226702,"seed":245380}
];
// A sparse scenic surround outside the 10 m square, excluded from density.
kit.surround=[
{"piece":"pine","x":0.404616,"z":-18.492913,"turn":1.406337,"scale":0.627046,"seed":2964923,"detail":0},
{"piece":"pine","x":6.532746,"z":3.27181,"turn":0.850577,"scale":0.897741,"seed":4112113,"detail":1},
{"piece":"pine","x":-0.041071,"z":-15.183711,"turn":1.091863,"scale":0.724263,"seed":6885912,"detail":0},
{"piece":"pine","x":-11.418988,"z":-13.379992,"turn":0.325951,"scale":1.258573,"seed":8221068,"detail":0},
{"piece":"pine","x":-21.985687,"z":-8.054097,"turn":5.090399,"scale":0.727864,"seed":8338455,"detail":0},
{"piece":"pine","x":-1.350219,"z":-7.179492,"turn":0.891578,"scale":0.869713,"seed":8443032,"detail":1},
{"piece":"pine","x":17.280749,"z":0.086276,"turn":0.633259,"scale":0.869429,"seed":5894416,"detail":0},
{"piece":"pine","x":6.476121,"z":-27.033931,"turn":0.622447,"scale":1.120724,"seed":7999627,"detail":0},
{"piece":"pine","x":-19.167802,"z":11.831394,"turn":2.342577,"scale":1.068084,"seed":4818975,"detail":0},
{"piece":"pine","x":-9.794041,"z":-12.327676,"turn":3.524383,"scale":0.85307,"seed":8255534,"detail":0},
{"piece":"pine","x":-30.300517,"z":6.155797,"turn":3.54474,"scale":1.192096,"seed":2973405,"detail":0},
{"piece":"pine","x":26.332406,"z":-1.676696,"turn":5.106063,"scale":0.794503,"seed":2070117,"detail":0},
{"piece":"pine","x":-2.836997,"z":-7.265386,"turn":3.158103,"scale":1.024253,"seed":6816097,"detail":1},
{"piece":"pine","x":1.606625,"z":-6.427322,"turn":2.874943,"scale":0.652454,"seed":3485595,"detail":1},
{"piece":"pine","x":13.394461,"z":8.856711,"turn":2.045243,"scale":0.960287,"seed":6919789,"detail":0},
{"piece":"pine","x":-14.42219,"z":-9.332493,"turn":1.840111,"scale":1.316535,"seed":7571827,"detail":0},
{"piece":"pine","x":5.340941,"z":9.309107,"turn":2.577786,"scale":0.806612,"seed":2910330,"detail":1},
{"piece":"pine","x":-3.020246,"z":22.21566,"turn":3.583911,"scale":1.223491,"seed":2582465,"detail":0},
{"piece":"pine","x":-30.644694,"z":-2.592473,"turn":4.602471,"scale":0.747284,"seed":8502607,"detail":0},
{"piece":"pine","x":11.909739,"z":11.623947,"turn":4.8281,"scale":0.751052,"seed":3348839,"detail":0},
{"piece":"pine","x":20.236789,"z":-16.525987,"turn":5.085806,"scale":0.812921,"seed":5384425,"detail":0},
{"piece":"pine","x":12.831645,"z":24.623275,"turn":5.459889,"scale":1.204352,"seed":1576548,"detail":0},
{"piece":"pine","x":13.982359,"z":14.99146,"turn":1.479723,"scale":0.796567,"seed":3605373,"detail":0},
{"piece":"pine","x":7.930274,"z":-23.727766,"turn":0.70922,"scale":1.243415,"seed":4587153,"detail":0},
{"piece":"pine","x":-16.795483,"z":10.416744,"turn":1.857636,"scale":1.253628,"seed":7295684,"detail":0},
{"piece":"pine","x":13.40418,"z":-13.854851,"turn":3.544415,"scale":1.297505,"seed":2666651,"detail":0},
{"piece":"pine","x":21.216935,"z":-6.599138,"turn":0.676412,"scale":1.175108,"seed":4042534,"detail":0},
{"piece":"pine","x":0.467826,"z":6.904708,"turn":3.851042,"scale":0.681933,"seed":6285412,"detail":1},
{"piece":"pine","x":-18.1616,"z":-9.506134,"turn":1.798655,"scale":1.125779,"seed":1862450,"detail":0},
{"piece":"pine","x":-15.579992,"z":-26.893237,"turn":0.464523,"scale":1.107874,"seed":6919971,"detail":0},
{"piece":"pine","x":-1.968804,"z":30.25715,"turn":3.396242,"scale":0.736805,"seed":4686320,"detail":0},
{"piece":"pine","x":5.513081,"z":16.283544,"turn":0.731854,"scale":0.765031,"seed":2818267,"detail":0},
{"piece":"pine","x":4.943814,"z":-27.473891,"turn":3.124098,"scale":0.62521,"seed":6515406,"detail":0},
{"piece":"pine","x":20.371448,"z":-1.494661,"turn":0.301949,"scale":1.001227,"seed":4970302,"detail":0},
{"piece":"pine","x":-4.676425,"z":26.481682,"turn":5.646693,"scale":1.037557,"seed":5421232,"detail":0},
{"piece":"pine","x":-27.333475,"z":3.485867,"turn":5.531098,"scale":1.257656,"seed":4402720,"detail":0},
{"piece":"pine","x":-16.270485,"z":-1.122039,"turn":1.284828,"scale":0.795855,"seed":806974,"detail":0},
{"piece":"pine","x":16.35748,"z":-11.969018,"turn":5.456394,"scale":0.935429,"seed":6934824,"detail":0},
{"piece":"pine","x":10.871923,"z":8.6878,"turn":5.775976,"scale":1.047083,"seed":4816744,"detail":0},
{"piece":"pine","x":-1.610037,"z":27.617807,"turn":1.077463,"scale":0.669252,"seed":8718153,"detail":0},
{"piece":"pine","x":10.657314,"z":7.194758,"turn":0.051131,"scale":0.686848,"seed":2304510,"detail":0},
{"piece":"pine","x":-8.12603,"z":8.80527,"turn":2.381321,"scale":1.126195,"seed":3152728,"detail":1},
{"piece":"pine","x":14.254021,"z":17.352252,"turn":3.122096,"scale":0.881002,"seed":3307222,"detail":0},
{"piece":"pine","x":3.299546,"z":8.803358,"turn":3.406884,"scale":0.954422,"seed":6304377,"detail":1},
{"piece":"pine","x":17.374348,"z":26.85399,"turn":4.261392,"scale":1.139718,"seed":4935805,"detail":0},
{"piece":"pine","x":11.278229,"z":3.326696,"turn":2.020216,"scale":1.218106,"seed":3687543,"detail":1},
{"piece":"pine","x":-16.78021,"z":7.232417,"turn":5.45903,"scale":1.245267,"seed":6168344,"detail":0},
{"piece":"pine","x":17.528714,"z":7.820439,"turn":3.638143,"scale":1.126324,"seed":6643374,"detail":0},
{"piece":"pine","x":13.482651,"z":1.690605,"turn":0.448993,"scale":0.809302,"seed":4130869,"detail":0},
{"piece":"pine","x":-10.824496,"z":19.373967,"turn":4.601154,"scale":0.761478,"seed":2678774,"detail":0},
{"piece":"pine","x":-29.47318,"z":-7.272145,"turn":6.276767,"scale":0.920173,"seed":304922,"detail":0},
{"piece":"pine","x":3.771542,"z":17.202548,"turn":2.104958,"scale":1.331231,"seed":2860254,"detail":0},
{"piece":"pine","x":-15.043123,"z":11.618612,"turn":4.251253,"scale":1.12635,"seed":3800535,"detail":0},
{"piece":"pine","x":-20.100906,"z":-1.957132,"turn":2.365606,"scale":0.859908,"seed":3127970,"detail":0},
{"piece":"pine","x":-8.242697,"z":26.473039,"turn":2.727255,"scale":0.679638,"seed":861055,"detail":0},
{"piece":"pine","x":31.162217,"z":4.934395,"turn":2.649104,"scale":0.883396,"seed":2675309,"detail":0},
{"piece":"pine","x":12.901143,"z":17.715552,"turn":3.195433,"scale":1.307894,"seed":8327004,"detail":0},
{"piece":"pine","x":1.878277,"z":29.69118,"turn":6.089492,"scale":1.158057,"seed":3249656,"detail":0},
{"piece":"pine","x":-13.033963,"z":11.453092,"turn":4.418714,"scale":1.144744,"seed":2551146,"detail":0},
{"piece":"pine","x":-16.528426,"z":-25.355628,"turn":3.640026,"scale":0.618969,"seed":7115015,"detail":0},
{"piece":"pine","x":-13.507106,"z":4.223202,"turn":5.093655,"scale":0.599712,"seed":3731019,"detail":0},
{"piece":"pine","x":-30.693695,"z":0.58517,"turn":5.594605,"scale":0.608256,"seed":2874581,"detail":0},
{"piece":"pine","x":22.824241,"z":13.96763,"turn":1.653584,"scale":0.661689,"seed":4531234,"detail":0},
{"piece":"pine","x":17.66267,"z":-2.326937,"turn":1.676632,"scale":1.129601,"seed":2868497,"detail":0},
{"piece":"pine","x":-27.668628,"z":-13.364189,"turn":0.916333,"scale":0.71896,"seed":339815,"detail":0},
{"piece":"pine","x":18.169474,"z":2.301878,"turn":1.138325,"scale":0.914344,"seed":2475977,"detail":0},
{"piece":"pine","x":-3.249675,"z":13.302925,"turn":5.234826,"scale":0.971643,"seed":4170757,"detail":0},
{"piece":"pine","x":-10.279292,"z":3.946929,"turn":6.023678,"scale":0.998716,"seed":7717011,"detail":1},
{"piece":"pine","x":16.28293,"z":11.535033,"turn":0.185976,"scale":0.797895,"seed":6441509,"detail":0},
{"piece":"pine","x":-7.869325,"z":15.677585,"turn":0.370238,"scale":1.201415,"seed":2936571,"detail":0},
{"piece":"pine","x":17.582699,"z":19.792508,"turn":3.186295,"scale":0.654091,"seed":409095,"detail":0},
{"piece":"pine","x":-7.248866,"z":1.248068,"turn":0.7031,"scale":0.922856,"seed":7420699,"detail":1},
{"piece":"pine","x":-24.121084,"z":17.616231,"turn":0.439811,"scale":0.69778,"seed":839129,"detail":0},
{"piece":"pine","x":7.960211,"z":-11.635011,"turn":2.590541,"scale":0.975211,"seed":5128496,"detail":0},
{"piece":"pine","x":-6.465836,"z":-24.939185,"turn":1.828955,"scale":0.923825,"seed":8472987,"detail":0},
{"piece":"pine","x":-13.749353,"z":-11.149059,"turn":3.091955,"scale":0.77421,"seed":8238759,"detail":0},
{"piece":"pine","x":-15.133393,"z":-4.38161,"turn":1.770201,"scale":1.204631,"seed":4484319,"detail":0},
{"piece":"pine","x":27.004088,"z":-5.755167,"turn":0.390423,"scale":0.720272,"seed":4490667,"detail":0},
{"piece":"pine","x":8.172425,"z":-20.491169,"turn":0.723354,"scale":0.824661,"seed":1183254,"detail":0},
{"piece":"pine","x":26.188218,"z":-16.362773,"turn":4.612387,"scale":1.315715,"seed":2512386,"detail":0},
{"piece":"pine","x":-23.298468,"z":9.206554,"turn":1.868376,"scale":0.851507,"seed":4948686,"detail":0},
{"piece":"pine","x":-6.195013,"z":28.408937,"turn":0.466497,"scale":0.912099,"seed":6039435,"detail":0},
{"piece":"pine","x":18.567362,"z":-22.127403,"turn":2.09082,"scale":0.851588,"seed":7760095,"detail":0},
{"piece":"pine","x":-8.441994,"z":-6.989207,"turn":2.281827,"scale":0.903922,"seed":7705874,"detail":1},
{"piece":"pine","x":-26.57649,"z":-9.876727,"turn":2.618571,"scale":1.228935,"seed":4272729,"detail":0},
{"piece":"pine","x":21.615543,"z":-13.930173,"turn":1.135869,"scale":0.820627,"seed":5912210,"detail":0},
{"piece":"pine","x":24.961468,"z":-4.85946,"turn":3.085793,"scale":0.832303,"seed":1820189,"detail":0},
{"piece":"pine","x":-6.001336,"z":20.613573,"turn":2.562271,"scale":1.092558,"seed":3545708,"detail":0},
{"piece":"pine","x":-24.282768,"z":-1.82109,"turn":5.751616,"scale":1.304688,"seed":8941463,"detail":0},
{"piece":"pine","x":-16.869258,"z":23.601829,"turn":0.020616,"scale":1.259436,"seed":830192,"detail":0},
{"piece":"pine","x":22.710588,"z":-11.092625,"turn":1.321122,"scale":1.153259,"seed":7470116,"detail":0},
{"piece":"pine","x":-8.79359,"z":1.724837,"turn":4.12235,"scale":0.926179,"seed":2401868,"detail":1},
{"piece":"pine","x":-13.615258,"z":27.096742,"turn":2.828796,"scale":0.684387,"seed":5321556,"detail":0},
{"piece":"pine","x":-12.707652,"z":24.666061,"turn":1.922763,"scale":0.976878,"seed":214995,"detail":0},
{"piece":"pine","x":-5.105992,"z":21.640521,"turn":1.595986,"scale":1.24537,"seed":5109459,"detail":0},
{"piece":"pine","x":-28.848232,"z":4.500643,"turn":1.619263,"scale":0.871578,"seed":5330914,"detail":0},
{"piece":"pine","x":-26.118292,"z":15.575864,"turn":3.961544,"scale":0.645897,"seed":2060346,"detail":0},
{"piece":"pine","x":-25.838519,"z":-4.807245,"turn":1.103256,"scale":1.24479,"seed":4384460,"detail":0},
{"piece":"pine","x":18.338676,"z":-16.225283,"turn":2.231914,"scale":1.106634,"seed":1821341,"detail":0},
{"piece":"pine","x":26.751146,"z":9.900656,"turn":4.592035,"scale":0.808159,"seed":8836103,"detail":0},
{"piece":"pine","x":6.195323,"z":6.000431,"turn":4.064607,"scale":0.77924,"seed":7720317,"detail":1},
{"piece":"pine","x":-18.476482,"z":22.903299,"turn":5.072928,"scale":1.136249,"seed":2022742,"detail":0},
{"piece":"pine","x":-14.793253,"z":-16.430487,"turn":0.935806,"scale":1.364415,"seed":414139,"detail":0},
{"piece":"pine","x":-27.065137,"z":5.787259,"turn":4.090779,"scale":0.838698,"seed":510048,"detail":0},
{"piece":"pine","x":6.182422,"z":-6.881441,"turn":5.957167,"scale":0.679008,"seed":1563810,"detail":1},
{"piece":"pine","x":-17.322816,"z":-16.406337,"turn":4.122601,"scale":0.920033,"seed":4773573,"detail":0},
{"piece":"pine","x":-21.575837,"z":7.38383,"turn":5.177637,"scale":0.796036,"seed":5709965,"detail":0},
{"piece":"pine","x":6.920395,"z":9.748626,"turn":3.690938,"scale":0.785513,"seed":7084478,"detail":1},
{"piece":"pine","x":-6.376442,"z":7.084031,"turn":5.120578,"scale":0.939133,"seed":483057,"detail":1},
{"piece":"pine","x":-2.809092,"z":-23.23005,"turn":2.449623,"scale":0.98407,"seed":1534810,"detail":0},
{"piece":"pine","x":22.108818,"z":19.411013,"turn":5.477142,"scale":0.914965,"seed":7160325,"detail":0},
{"piece":"pine","x":-29.092293,"z":-8.962084,"turn":0.700415,"scale":1.360693,"seed":3057041,"detail":0},
{"piece":"pine","x":-28.464562,"z":-4.423791,"turn":1.711564,"scale":0.935392,"seed":2282252,"detail":0},
{"piece":"pine","x":12.822436,"z":21.87703,"turn":5.791809,"scale":1.311232,"seed":2863738,"detail":0},
{"piece":"pine","x":-21.311867,"z":-18.548243,"turn":0.363162,"scale":1.157217,"seed":1583890,"detail":0},
{"piece":"pine","x":-9.517428,"z":22.942923,"turn":6.021981,"scale":0.823272,"seed":3531200,"detail":0},
{"piece":"pine","x":14.233007,"z":3.717079,"turn":5.693156,"scale":0.590755,"seed":6431250,"detail":0},
{"piece":"pine","x":24.483126,"z":-19.286762,"turn":4.504139,"scale":1.002065,"seed":7343020,"detail":0},
{"piece":"pine","x":9.602692,"z":-15.711993,"turn":0.883064,"scale":0.936039,"seed":4201106,"detail":0},
{"piece":"pine","x":-4.565267,"z":12.051769,"turn":2.730288,"scale":0.918449,"seed":7214738,"detail":0},
{"piece":"pine","x":-18.33071,"z":15.069774,"turn":2.312041,"scale":1.299296,"seed":7584667,"detail":0},
{"piece":"pine","x":-22.664396,"z":20.057201,"turn":5.159227,"scale":0.934601,"seed":4989354,"detail":0},
{"piece":"pine","x":-13.13227,"z":-19.810831,"turn":3.919897,"scale":0.952578,"seed":201950,"detail":0},
{"piece":"pine","x":-28.097571,"z":-11.284838,"turn":2.157204,"scale":1.119001,"seed":1442618,"detail":0},
{"piece":"pine","x":20.296899,"z":14.836339,"turn":5.611255,"scale":0.855085,"seed":7888923,"detail":0},
{"piece":"pine","x":18.068861,"z":25.402722,"turn":0.289484,"scale":0.625228,"seed":576215,"detail":0},
{"piece":"pine","x":3.326708,"z":-31.120742,"turn":4.395753,"scale":1.084424,"seed":2145934,"detail":0},
{"piece":"pine","x":-12.457988,"z":16.872385,"turn":0.49551,"scale":0.755813,"seed":6025453,"detail":0},
{"piece":"pine","x":-19.377085,"z":-0.350306,"turn":2.364707,"scale":1.240627,"seed":1427410,"detail":0},
{"piece":"pine","x":4.956982,"z":-9.262953,"turn":1.767539,"scale":0.878807,"seed":1011582,"detail":1},
{"piece":"pine","x":-16.729424,"z":-12.958301,"turn":0.094718,"scale":0.62285,"seed":4524080,"detail":0},
{"piece":"pine","x":-20.676877,"z":20.261931,"turn":0.376339,"scale":0.810883,"seed":3021927,"detail":0},
{"piece":"pine","x":-0.79066,"z":-17.047834,"turn":3.042305,"scale":1.176511,"seed":7390107,"detail":0},
{"piece":"pine","x":15.042315,"z":-9.798937,"turn":2.950931,"scale":1.229413,"seed":4601300,"detail":0},
{"piece":"pine","x":6.13399,"z":-5.246254,"turn":5.155128,"scale":0.90206,"seed":2174575,"detail":1},
{"piece":"pine","x":-6.087695,"z":-6.055301,"turn":2.327951,"scale":1.090705,"seed":8458260,"detail":1},
{"piece":"pine","x":-6.077909,"z":-17.763018,"turn":2.952572,"scale":0.957461,"seed":4055080,"detail":0},
{"piece":"pine","x":-25.877626,"z":4.781956,"turn":4.184609,"scale":1.307898,"seed":5229276,"detail":0},
{"piece":"pine","x":-11.072377,"z":-29.536205,"turn":3.431877,"scale":0.8186,"seed":5722006,"detail":0},
{"piece":"pine","x":-11.177131,"z":-1.678229,"turn":5.672029,"scale":1.132368,"seed":5760399,"detail":1},
{"piece":"pine","x":19.798263,"z":17.305091,"turn":4.005177,"scale":0.654554,"seed":4599220,"detail":0},
{"piece":"pine","x":6.504003,"z":-10.435167,"turn":1.651579,"scale":0.607664,"seed":4160922,"detail":0},
{"piece":"pine","x":11.31779,"z":23.045723,"turn":1.947387,"scale":0.748985,"seed":6015385,"detail":0},
{"piece":"pine","x":10.367945,"z":0.313225,"turn":0.739351,"scale":0.568586,"seed":6296652,"detail":1},
{"piece":"pine","x":16.183067,"z":-2.894863,"turn":4.156625,"scale":0.543492,"seed":2003352,"detail":0},
{"piece":"pine","x":-7.126884,"z":-8.566597,"turn":5.016207,"scale":1.01752,"seed":5049158,"detail":1},
{"piece":"pine","x":-9.681557,"z":-28.669054,"turn":4.044298,"scale":1.355103,"seed":3481226,"detail":0},
{"piece":"pine","x":28.132061,"z":10.286489,"turn":3.984585,"scale":1.071546,"seed":6878233,"detail":0},
{"piece":"pine","x":2.118885,"z":-25.700139,"turn":2.800333,"scale":1.159912,"seed":1323469,"detail":0},
{"piece":"pine","x":12.791744,"z":-22.10208,"turn":1.917496,"scale":1.085495,"seed":3391888,"detail":0},
{"piece":"pine","x":-19.371742,"z":4.64267,"turn":0.598573,"scale":1.294401,"seed":2286736,"detail":0},
{"piece":"pine","x":-4.360566,"z":20.309879,"turn":3.394332,"scale":0.940488,"seed":489301,"detail":0},
{"piece":"pine","x":13.113416,"z":-19.454132,"turn":1.452594,"scale":1.278303,"seed":7048125,"detail":0},
{"piece":"pine","x":4.931174,"z":-25.469725,"turn":0.653038,"scale":0.9382,"seed":2380119,"detail":0},
{"piece":"pine","x":20.710327,"z":-19.892729,"turn":0.28526,"scale":1.095631,"seed":4870474,"detail":0},
{"piece":"pine","x":-21.251765,"z":16.916751,"turn":5.639207,"scale":0.839591,"seed":2873585,"detail":0},
{"piece":"pine","x":9.121756,"z":14.60796,"turn":0.053583,"scale":0.830509,"seed":4986648,"detail":0},
{"piece":"pine","x":12.810609,"z":-4.858711,"turn":1.563009,"scale":1.008414,"seed":3764849,"detail":0},
{"piece":"pine","x":1.655453,"z":-27.293329,"turn":4.560023,"scale":0.988963,"seed":5774295,"detail":0},
{"piece":"pine","x":-10.610889,"z":-24.133337,"turn":3.558482,"scale":0.81107,"seed":39148,"detail":0},
{"piece":"pine","x":0.148203,"z":-12.836885,"turn":3.892701,"scale":0.79929,"seed":5984545,"detail":0},
{"piece":"pine","x":-20.421351,"z":-22.763203,"turn":4.410049,"scale":1.188961,"seed":1148898,"detail":0},
{"piece":"pine","x":9.940037,"z":27.692253,"turn":1.123575,"scale":0.925282,"seed":8241774,"detail":0},
{"piece":"pine","x":1.111173,"z":-11.762686,"turn":5.246648,"scale":0.873454,"seed":2341974,"detail":1},
{"piece":"pine","x":6.639081,"z":23.175395,"turn":5.988896,"scale":1.259654,"seed":5014721,"detail":0},
{"piece":"pine","x":-14.906969,"z":20.691989,"turn":0.915115,"scale":1.277478,"seed":6648513,"detail":0},
{"piece":"pine","x":22.563512,"z":-21.791223,"turn":5.467895,"scale":0.683758,"seed":4585102,"detail":0},
{"piece":"pine","x":3.117086,"z":15.593952,"turn":1.558271,"scale":1.176634,"seed":349777,"detail":0},
{"piece":"pine","x":-26.180927,"z":-2.555022,"turn":4.28043,"scale":0.642173,"seed":3294159,"detail":0},
{"piece":"pine","x":7.557622,"z":7.598525,"turn":4.4136,"scale":1.155396,"seed":4089088,"detail":1},
{"piece":"pine","x":23.498897,"z":-15.27298,"turn":0.791108,"scale":1.009166,"seed":7931382,"detail":0},
{"piece":"pine","x":-6.079144,"z":5.125036,"turn":1.83238,"scale":0.946272,"seed":722272,"detail":1},
{"piece":"pine","x":-9.755646,"z":-1.829519,"turn":2.944074,"scale":0.633527,"seed":2384500,"detail":1},
{"piece":"pine","x":-27.016585,"z":-8.272005,"turn":0.277227,"scale":0.900939,"seed":344930,"detail":0},
{"piece":"pine","x":4.57615,"z":28.006211,"turn":5.794524,"scale":1.098316,"seed":2649652,"detail":0},
{"piece":"pine","x":-14.69564,"z":9.835945,"turn":4.879099,"scale":1.050293,"seed":8216857,"detail":0},
{"piece":"pine","x":-2.849267,"z":15.83705,"turn":0.976379,"scale":1.113511,"seed":634660,"detail":0},
{"piece":"pine","x":1.209736,"z":27.601338,"turn":0.614693,"scale":0.73805,"seed":4704835,"detail":0},
{"piece":"pine","x":-12.974715,"z":12.968171,"turn":2.845452,"scale":0.617609,"seed":7180922,"detail":0},
{"piece":"pine","x":-8.371693,"z":-1.23916,"turn":1.805534,"scale":1.030566,"seed":4556271,"detail":1},
{"piece":"pine","x":-14.287443,"z":23.881634,"turn":3.236222,"scale":1.13406,"seed":3303098,"detail":0},
{"piece":"pine","x":2.990597,"z":-8.317143,"turn":4.095506,"scale":1.159489,"seed":5443150,"detail":1},
{"piece":"pine","x":-14.61056,"z":19.143445,"turn":3.64318,"scale":1.204212,"seed":4470271,"detail":0},
{"piece":"pine","x":-4.597848,"z":-7.218848,"turn":4.334892,"scale":0.947106,"seed":2303485,"detail":1},
{"piece":"pine","x":-9.694554,"z":-18.719952,"turn":3.709686,"scale":0.90749,"seed":7695036,"detail":0},
{"piece":"pine","x":-18.299276,"z":20.050904,"turn":2.544522,"scale":1.354377,"seed":5048418,"detail":0},
{"piece":"pine","x":16.553549,"z":-4.255962,"turn":1.147656,"scale":0.921098,"seed":863431,"detail":0},
{"piece":"pine","x":20.206205,"z":-3.226327,"turn":3.240787,"scale":1.338188,"seed":3350332,"detail":0},
{"piece":"pine","x":11.704238,"z":-13.931106,"turn":2.643105,"scale":0.767484,"seed":5767403,"detail":0},
{"piece":"pine","x":-2.579272,"z":-29.007129,"turn":1.670608,"scale":1.351889,"seed":4840778,"detail":0},
{"piece":"pine","x":-3.448434,"z":-9.026712,"turn":2.319453,"scale":1.01299,"seed":3620100,"detail":1},
{"piece":"pine","x":-26.85379,"z":-15.925321,"turn":1.744521,"scale":1.158396,"seed":2207539,"detail":0},
{"piece":"pine","x":24.962403,"z":-3.425098,"turn":5.602186,"scale":0.848209,"seed":7170314,"detail":0},
{"piece":"pine","x":-8.703753,"z":-16.020144,"turn":5.504366,"scale":0.832425,"seed":6097297,"detail":0},
{"piece":"pine","x":-16.61909,"z":-18.21567,"turn":4.923551,"scale":0.685773,"seed":8060900,"detail":0},
{"piece":"pine","x":19.944492,"z":-7.199964,"turn":0.971049,"scale":1.309286,"seed":2710644,"detail":0},
{"piece":"pine","x":8.051251,"z":-2.840912,"turn":2.13469,"scale":0.741979,"seed":6890477,"detail":1},
{"piece":"pine","x":-12.162797,"z":-6.23789,"turn":1.511356,"scale":1.122736,"seed":4953624,"detail":0},
{"piece":"pine","x":12.219869,"z":15.915877,"turn":0.334738,"scale":1.163168,"seed":4537782,"detail":0},
{"piece":"pine","x":-24.881218,"z":13.30543,"turn":0.304206,"scale":0.896531,"seed":718625,"detail":0},
{"piece":"pine","x":20.743568,"z":11.76209,"turn":0.770301,"scale":0.801698,"seed":6258379,"detail":0},
{"piece":"pine","x":3.738277,"z":14.007342,"turn":3.910903,"scale":1.128508,"seed":8539168,"detail":0},
{"piece":"pine","x":-1.699636,"z":-13.088273,"turn":3.368008,"scale":1.039174,"seed":5154218,"detail":0},
{"piece":"pine","x":-29.476014,"z":0.163301,"turn":3.486441,"scale":1.351755,"seed":3675365,"detail":0},
{"piece":"pine","x":-16.307366,"z":1.908664,"turn":2.127711,"scale":1.034812,"seed":595216,"detail":0},
{"piece":"pine","x":-2.048326,"z":11.925136,"turn":3.151008,"scale":0.962306,"seed":8655814,"detail":0},
{"piece":"pine","x":-17.940637,"z":-22.437994,"turn":5.100871,"scale":0.68913,"seed":1455535,"detail":0},
{"piece":"pine","x":-3.79031,"z":10.56921,"turn":6.240038,"scale":1.148785,"seed":4083153,"detail":1},
{"piece":"pine","x":-1.615351,"z":18.685157,"turn":0.963396,"scale":1.004686,"seed":6956934,"detail":0},
{"piece":"pine","x":-7.483712,"z":-26.905989,"turn":1.842089,"scale":1.000991,"seed":7694116,"detail":0},
{"piece":"pine","x":16.210394,"z":16.587101,"turn":2.065543,"scale":0.874689,"seed":6990300,"detail":0},
{"piece":"pine","x":24.339203,"z":-6.748765,"turn":4.91164,"scale":0.690317,"seed":2854462,"detail":0},
{"piece":"pine","x":6.741967,"z":-11.995417,"turn":2.749629,"scale":1.093518,"seed":2267473,"detail":0},
{"piece":"pine","x":-11.110751,"z":-8.277499,"turn":3.414619,"scale":0.557055,"seed":6666608,"detail":0},
{"piece":"pine","x":10.038059,"z":10.027848,"turn":3.331525,"scale":0.815037,"seed":4032967,"detail":0},
{"piece":"pine","x":-11.341102,"z":21.276809,"turn":4.659997,"scale":0.990605,"seed":750601,"detail":0},
{"piece":"pine","x":11.015658,"z":-24.840654,"turn":3.993534,"scale":1.182654,"seed":224597,"detail":0},
{"piece":"pine","x":6.665573,"z":1.886444,"turn":5.739167,"scale":0.948761,"seed":595728,"detail":1},
{"piece":"pine","x":12.806093,"z":-28.44784,"turn":0.394726,"scale":0.807901,"seed":8769252,"detail":0},
{"piece":"pine","x":-14.952407,"z":-20.55062,"turn":1.338624,"scale":0.779155,"seed":5342166,"detail":0},
{"piece":"pine","x":15.001056,"z":-4.536818,"turn":1.172135,"scale":1.214556,"seed":271817,"detail":0},
{"piece":"pine","x":-13.520841,"z":5.545449,"turn":5.83794,"scale":0.776727,"seed":6131761,"detail":0},
{"piece":"pine","x":22.596014,"z":-18.134752,"turn":5.180569,"scale":1.254656,"seed":582164,"detail":0},
{"piece":"pine","x":31.470117,"z":1.124343,"turn":3.657531,"scale":0.989777,"seed":2439026,"detail":0},
{"piece":"pine","x":-6.054304,"z":-27.616627,"turn":4.468543,"scale":0.989742,"seed":5019922,"detail":0},
{"piece":"pine","x":-0.24248,"z":-8.734581,"turn":0.720679,"scale":1.047182,"seed":2466746,"detail":1},
{"piece":"pine","x":7.790859,"z":2.698873,"turn":4.067636,"scale":1.043956,"seed":551235,"detail":1},
{"piece":"pine","x":2.523147,"z":17.402495,"turn":1.9289,"scale":0.928407,"seed":450981,"detail":0},
{"piece":"pine","x":8.376413,"z":-0.962096,"turn":5.580233,"scale":1.054184,"seed":1909764,"detail":1},
{"piece":"pine","x":28.706326,"z":2.294613,"turn":2.392665,"scale":1.164472,"seed":4293231,"detail":0},
{"piece":"pine","x":-11.802379,"z":-9.432314,"turn":3.266186,"scale":0.54237,"seed":2630432,"detail":0},
{"piece":"pine","x":-15.813478,"z":8.745529,"turn":4.946394,"scale":0.772175,"seed":2375920,"detail":0},
{"piece":"pine","x":-21.454856,"z":12.94831,"turn":4.87193,"scale":0.990752,"seed":1834213,"detail":0},
{"piece":"pine","x":16.957632,"z":-19.96512,"turn":4.557028,"scale":0.726735,"seed":1529482,"detail":0},
{"piece":"pine","x":6.754864,"z":-4.086956,"turn":5.58887,"scale":1.205478,"seed":3250571,"detail":1},
{"piece":"pine","x":18.779138,"z":20.730369,"turn":1.868124,"scale":1.278946,"seed":829401,"detail":0},
{"piece":"pine","x":22.045223,"z":2.342078,"turn":1.39629,"scale":1.309604,"seed":4593278,"detail":0},
{"piece":"pine","x":12.509415,"z":-10.890578,"turn":5.431684,"scale":0.975163,"seed":1001197,"detail":0},
{"piece":"pine","x":-4.54473,"z":17.760918,"turn":2.585127,"scale":0.943071,"seed":6838396,"detail":0},
{"piece":"pine","x":14.46046,"z":-24.67137,"turn":5.497894,"scale":1.170915,"seed":2922644,"detail":0},
{"piece":"pine","x":-12.616368,"z":-14.996543,"turn":4.005562,"scale":1.129063,"seed":2728275,"detail":0},
{"piece":"pine","x":-20.777684,"z":-3.360944,"turn":6.239012,"scale":1.19546,"seed":3970780,"detail":0},
{"piece":"pine","x":-10.414038,"z":14.697366,"turn":0.722524,"scale":0.678514,"seed":5889525,"detail":0},
{"piece":"pine","x":1.556036,"z":19.119997,"turn":0.699295,"scale":1.238816,"seed":6927045,"detail":0},
{"piece":"pine","x":18.656201,"z":13.227967,"turn":2.416403,"scale":1.140675,"seed":4589225,"detail":0},
{"piece":"pine","x":-21.542362,"z":-15.124385,"turn":0.90839,"scale":0.806989,"seed":7218344,"detail":0},
{"piece":"pine","x":-19.596104,"z":-20.238372,"turn":0.619538,"scale":0.880327,"seed":1137883,"detail":0},
{"piece":"pine","x":-13.712982,"z":-2.7063,"turn":1.665109,"scale":1.058315,"seed":6791854,"detail":0},
{"piece":"pine","x":12.804983,"z":27.924406,"turn":5.397752,"scale":1.324437,"seed":7701495,"detail":0},
{"piece":"pine","x":-22.911834,"z":22.165582,"turn":2.992878,"scale":0.828719,"seed":3448294,"detail":0},
{"piece":"pine","x":12.807277,"z":-2.261667,"turn":4.726996,"scale":0.745543,"seed":5805830,"detail":0},
{"piece":"pine","x":20.436281,"z":2.491198,"turn":3.625205,"scale":0.873629,"seed":1329787,"detail":0},
{"piece":"pine","x":6.715902,"z":26.623836,"turn":2.001494,"scale":0.655768,"seed":3691043,"detail":0},
{"piece":"pine","x":25.923518,"z":-8.729758,"turn":3.327294,"scale":0.772517,"seed":5286609,"detail":0},
{"piece":"pine","x":9.371971,"z":8.111425,"turn":4.749922,"scale":1.19104,"seed":8254173,"detail":0},
{"piece":"pine","x":0.798631,"z":-24.965304,"turn":6.187704,"scale":1.165842,"seed":5129461,"detail":0},
{"piece":"pine","x":-26.066862,"z":-0.659151,"turn":3.141083,"scale":1.146393,"seed":6191726,"detail":0},
{"piece":"pine","x":8.120851,"z":13.635369,"turn":2.831962,"scale":0.704261,"seed":113963,"detail":0},
{"piece":"pine","x":-10.534741,"z":0.831363,"turn":5.682136,"scale":0.716189,"seed":7567089,"detail":1},
{"piece":"pine","x":5.827856,"z":-13.690182,"turn":1.492288,"scale":0.715055,"seed":8571285,"detail":0},
{"piece":"pine","x":5.194918,"z":-19.188524,"turn":3.918649,"scale":1.090521,"seed":2781419,"detail":0},
{"piece":"pine","x":-28.72492,"z":11.373798,"turn":5.96646,"scale":0.716784,"seed":3514649,"detail":0},
{"piece":"pine","x":-6.872969,"z":-4.087451,"turn":2.370415,"scale":1.106987,"seed":978659,"detail":1},
{"piece":"pine","x":-17.725509,"z":0.431128,"turn":5.307755,"scale":0.663897,"seed":3107024,"detail":0},
{"piece":"pine","x":26.165703,"z":-3.947057,"turn":4.149634,"scale":1.25723,"seed":2067182,"detail":0},
{"piece":"pine","x":-4.983743,"z":-14.106966,"turn":4.047453,"scale":0.85868,"seed":3348062,"detail":0},
{"piece":"pine","x":-5.331663,"z":-8.509227,"turn":3.121651,"scale":1.206744,"seed":2155193,"detail":1},
{"piece":"pine","x":-3.021537,"z":6.740495,"turn":4.557818,"scale":0.65883,"seed":8616418,"detail":1},
{"piece":"pine","x":10.63045,"z":-2.19734,"turn":4.656446,"scale":1.186086,"seed":6037279,"detail":1},
{"piece":"pine","x":23.477529,"z":15.07857,"turn":3.459288,"scale":1.329313,"seed":7961730,"detail":0},
{"piece":"pine","x":-7.948983,"z":12.144734,"turn":4.70123,"scale":1.089406,"seed":3925616,"detail":0},
{"piece":"pine","x":15.344152,"z":-23.323904,"turn":3.678884,"scale":1.203895,"seed":3271174,"detail":0},
{"piece":"shield","x":16.4997,"z":-9.436973,"turn":4.547663,"scale":1.53798,"seed":8528704,"detail":0},
{"piece":"shield","x":-12.622782,"z":-1.522424,"turn":2.178901,"scale":1.079296,"seed":2163750,"detail":0},
{"piece":"velvet","x":3.726512,"z":-6.357939,"turn":0.64426,"scale":1.684097,"seed":1701797,"detail":1},
{"piece":"fern","x":-11.996337,"z":-2.060186,"turn":2.098424,"scale":1.282549,"seed":2956043,"detail":0},
{"piece":"shield","x":-13.472968,"z":-16.282818,"turn":5.590694,"scale":1.332586,"seed":4538163,"detail":0},
{"piece":"bracken","x":-8.923756,"z":16.262156,"turn":0.075694,"scale":1.236838,"seed":4360243,"detail":0},
{"piece":"bracken","x":15.340407,"z":-0.172447,"turn":2.885368,"scale":1.617056,"seed":1706577,"detail":0},
{"piece":"grass","x":-13.028767,"z":-18.359303,"turn":6.139595,"scale":1.699833,"seed":5532098,"detail":0},
{"piece":"velvet","x":-8.135022,"z":-13.142593,"turn":1.15267,"scale":1.141929,"seed":1515995,"detail":0},
{"piece":"shield","x":13.349538,"z":6.431213,"turn":3.690502,"scale":1.894282,"seed":7263203,"detail":0},
{"piece":"boulder","x":9.647048,"z":-1.567148,"turn":1.961277,"scale":1.17267,"seed":1951840,"detail":0},
{"piece":"bracken","x":-10.014751,"z":6.154909,"turn":5.75895,"scale":0.952957,"seed":8426705,"detail":0},
{"piece":"sapling","x":18.309174,"z":-4.724668,"turn":3.55475,"scale":1.120227,"seed":3355726,"detail":0},
{"piece":"shield","x":-17.636553,"z":2.171838,"turn":2.707136,"scale":0.94427,"seed":6731944,"detail":0},
{"piece":"velvet","x":-0.206036,"z":-11.71022,"turn":5.490639,"scale":1.673231,"seed":284437,"detail":0},
{"piece":"sapling","x":14.175985,"z":6.974229,"turn":3.675736,"scale":1.016352,"seed":1562027,"detail":0},
{"piece":"berry","x":-3.817396,"z":10.936175,"turn":5.994092,"scale":1.503447,"seed":759395,"detail":0},
{"piece":"shield","x":-7.384398,"z":13.734853,"turn":3.75377,"scale":2.074856,"seed":4514769,"detail":0},
{"piece":"shield","x":-6.831897,"z":0.623014,"turn":4.026739,"scale":1.228503,"seed":947988,"detail":1},
{"piece":"shield","x":-7.057083,"z":5.753442,"turn":3.10966,"scale":0.958141,"seed":4041399,"detail":1},
{"piece":"rush","x":3.470895,"z":-14.414187,"turn":2.622092,"scale":2.010097,"seed":2529862,"detail":0},
{"piece":"shield","x":3.247887,"z":-14.089168,"turn":0.961454,"scale":1.434649,"seed":8022745,"detail":0},
{"piece":"grass","x":-16.494579,"z":12.282541,"turn":4.504506,"scale":1.760877,"seed":8765277,"detail":0},
{"piece":"grass","x":-9.506933,"z":-3.614386,"turn":5.167102,"scale":0.944454,"seed":2224159,"detail":0},
{"piece":"bracken","x":-2.657437,"z":-8.761467,"turn":3.88138,"scale":1.190676,"seed":7046229,"detail":1},
{"piece":"boulder","x":-5.106858,"z":-5.392953,"turn":4.224402,"scale":1.706839,"seed":1562127,"detail":0},
{"piece":"grass","x":13.974503,"z":17.726285,"turn":2.847862,"scale":1.433106,"seed":7805044,"detail":0},
{"piece":"boulder","x":-15.891261,"z":-14.974338,"turn":2.817217,"scale":1.890963,"seed":1025165,"detail":0},
{"piece":"grass","x":-13.602861,"z":13.610062,"turn":4.991267,"scale":1.590813,"seed":3451323,"detail":0},
{"piece":"rush","x":-10.137004,"z":4.035705,"turn":6.026781,"scale":1.125931,"seed":5889970,"detail":0},
{"piece":"rush","x":-17.322939,"z":4.549872,"turn":1.051468,"scale":2.093767,"seed":2810441,"detail":0},
{"piece":"berry","x":5.966235,"z":5.49128,"turn":5.972371,"scale":0.998293,"seed":5477059,"detail":1},
{"piece":"boulder","x":13.416665,"z":-10.110963,"turn":3.057894,"scale":1.427953,"seed":2957254,"detail":0},
{"piece":"berry","x":-18.274726,"z":15.056334,"turn":2.27758,"scale":2.0283,"seed":867331,"detail":0},
{"piece":"sapling","x":-10.985324,"z":8.787156,"turn":2.143493,"scale":0.967975,"seed":8175636,"detail":0},
{"piece":"grass","x":-12.162407,"z":-9.105555,"turn":1.742946,"scale":1.515669,"seed":7993913,"detail":0},
{"piece":"boulder","x":10.143823,"z":11.867101,"turn":6.167034,"scale":1.926759,"seed":1569312,"detail":0},
{"piece":"grass","x":4.463097,"z":16.365587,"turn":0.298795,"scale":1.593025,"seed":3010425,"detail":0},
{"piece":"velvet","x":-18.122886,"z":12.047293,"turn":1.626564,"scale":1.732436,"seed":2810755,"detail":0},
{"piece":"berry","x":12.570323,"z":-2.618573,"turn":0.052974,"scale":1.765279,"seed":616933,"detail":0},
{"piece":"fern","x":11.631981,"z":-6.258075,"turn":2.544223,"scale":1.760077,"seed":764278,"detail":0},
{"piece":"berry","x":4.131736,"z":9.072934,"turn":2.402073,"scale":1.576435,"seed":5791679,"detail":1},
{"piece":"shield","x":-8.778627,"z":1.511961,"turn":5.044614,"scale":1.935396,"seed":8960719,"detail":1},
{"piece":"rush","x":7.453156,"z":5.020703,"turn":1.49021,"scale":1.193715,"seed":8981401,"detail":1},
{"piece":"rush","x":-15.318523,"z":8.179298,"turn":2.655145,"scale":1.283042,"seed":1177664,"detail":0},
{"piece":"berry","x":17.010827,"z":-5.080578,"turn":2.056479,"scale":2.053003,"seed":931297,"detail":0},
{"piece":"bracken","x":13.168287,"z":8.266564,"turn":5.806137,"scale":1.675182,"seed":4904517,"detail":0},
{"piece":"shield","x":-11.667061,"z":-6.947845,"turn":6.018535,"scale":1.298569,"seed":2909577,"detail":0},
{"piece":"bracken","x":-8.547155,"z":8.387611,"turn":4.709695,"scale":2.091439,"seed":2933731,"detail":0},
{"piece":"bracken","x":9.065027,"z":9.121759,"turn":2.974974,"scale":1.107924,"seed":7976420,"detail":0},
{"piece":"sapling","x":-10.320514,"z":-6.183648,"turn":5.006599,"scale":1.519212,"seed":4134758,"detail":0},
{"piece":"grass","x":-1.169473,"z":8.624812,"turn":0.904902,"scale":2.279272,"seed":4568572,"detail":1},
{"piece":"fern","x":13.406265,"z":-9.344594,"turn":0.335359,"scale":1.569421,"seed":4101645,"detail":0},
{"piece":"sapling","x":-10.451416,"z":-14.124299,"turn":0.886091,"scale":1.245958,"seed":6038541,"detail":0},
{"piece":"bracken","x":11.21828,"z":2.508973,"turn":2.921878,"scale":2.267885,"seed":5855625,"detail":0},
{"piece":"rush","x":-2.223673,"z":-13.366008,"turn":5.438386,"scale":2.241826,"seed":1618872,"detail":0},
{"piece":"boulder","x":0.364731,"z":-12.711385,"turn":5.988164,"scale":1.501252,"seed":572767,"detail":0},
{"piece":"boulder","x":-13.193471,"z":10.873298,"turn":5.790166,"scale":1.163097,"seed":935085,"detail":0},
{"piece":"shield","x":-11.193134,"z":18.249117,"turn":2.846645,"scale":2.114031,"seed":5901577,"detail":0},
{"piece":"fern","x":-14.925927,"z":16.704243,"turn":6.049736,"scale":2.005472,"seed":5863181,"detail":0},
{"piece":"berry","x":0.88681,"z":12.483685,"turn":5.073145,"scale":1.70956,"seed":5114687,"detail":0},
{"piece":"berry","x":8.365854,"z":-16.47264,"turn":5.435207,"scale":1.070862,"seed":4132300,"detail":0},
{"piece":"bracken","x":15.848212,"z":5.836495,"turn":2.821595,"scale":1.37523,"seed":8331434,"detail":0},
{"piece":"shield","x":9.244104,"z":-15.486026,"turn":1.57413,"scale":1.487484,"seed":5671501,"detail":0},
{"piece":"bracken","x":-8.808012,"z":-15.928184,"turn":5.722902,"scale":1.955907,"seed":4532129,"detail":0},
{"piece":"shield","x":-16.809902,"z":17.869076,"turn":3.97353,"scale":1.264039,"seed":2299530,"detail":0},
{"piece":"sapling","x":-17.670125,"z":2.765248,"turn":3.412213,"scale":2.058809,"seed":7596243,"detail":0},
{"piece":"rush","x":-11.313654,"z":-1.893069,"turn":2.869574,"scale":2.036393,"seed":6687893,"detail":0},
{"piece":"sapling","x":7.636894,"z":-14.790097,"turn":6.168058,"scale":1.625626,"seed":262924,"detail":0},
{"piece":"grass","x":14.665246,"z":-1.984582,"turn":4.042091,"scale":1.220724,"seed":5486249,"detail":0},
{"piece":"sapling","x":-14.497618,"z":-18.273155,"turn":3.025238,"scale":2.216164,"seed":6327687,"detail":0},
{"piece":"sapling","x":-10.920707,"z":16.648094,"turn":3.109545,"scale":1.666695,"seed":2445480,"detail":0},
{"piece":"berry","x":-0.164994,"z":-16.128251,"turn":3.207314,"scale":1.827105,"seed":2626536,"detail":0},
{"piece":"boulder","x":-17.654252,"z":8.215393,"turn":0.111292,"scale":1.324794,"seed":1552094,"detail":0},
{"piece":"shield","x":-8.729783,"z":-1.42705,"turn":6.007642,"scale":1.847329,"seed":8946557,"detail":1},
{"piece":"berry","x":0.885146,"z":-7.106086,"turn":5.445556,"scale":1.138723,"seed":6274989,"detail":1},
{"piece":"velvet","x":14.024693,"z":-14.745124,"turn":4.973489,"scale":1.821157,"seed":1650063,"detail":0},
{"piece":"shield","x":-14.038878,"z":16.203906,"turn":1.183367,"scale":2.07625,"seed":8367905,"detail":0},
{"piece":"sapling","x":-15.385954,"z":11.094939,"turn":5.003736,"scale":1.015576,"seed":247580,"detail":0},
{"piece":"sapling","x":-3.497541,"z":14.490034,"turn":0.369275,"scale":2.031079,"seed":7762926,"detail":0},
{"piece":"berry","x":-7.673824,"z":14.785117,"turn":2.982256,"scale":0.98786,"seed":1859003,"detail":0},
{"piece":"bracken","x":13.90385,"z":17.931062,"turn":4.843932,"scale":1.201978,"seed":3886688,"detail":0},
{"piece":"sapling","x":15.857391,"z":17.138701,"turn":1.445891,"scale":2.282728,"seed":5799132,"detail":0},
{"piece":"boulder","x":14.997998,"z":18.024969,"turn":0.823767,"scale":1.441401,"seed":7074071,"detail":0},
{"piece":"boulder","x":18.0876,"z":-13.848782,"turn":4.984516,"scale":1.820984,"seed":4525278,"detail":0},
{"piece":"sapling","x":12.126546,"z":-4.453281,"turn":5.418888,"scale":1.537237,"seed":2661173,"detail":0},
{"piece":"berry","x":11.690326,"z":-13.260206,"turn":5.342941,"scale":1.756207,"seed":4107726,"detail":0},
{"piece":"fern","x":-15.783848,"z":-15.87819,"turn":1.084581,"scale":1.660094,"seed":3180664,"detail":0},
{"piece":"bracken","x":-2.206841,"z":17.346237,"turn":0.218526,"scale":1.271554,"seed":7793482,"detail":0},
{"piece":"grass","x":4.610279,"z":-7.967002,"turn":2.164879,"scale":1.55501,"seed":1640964,"detail":1},
{"piece":"fern","x":-4.962835,"z":-13.205121,"turn":2.354139,"scale":2.145217,"seed":2907246,"detail":0},
{"piece":"sapling","x":-2.330518,"z":-17.688217,"turn":1.719681,"scale":1.373404,"seed":4268696,"detail":0},
{"piece":"velvet","x":-15.809666,"z":-6.892463,"turn":1.936082,"scale":1.5952,"seed":3025267,"detail":0},
{"piece":"shield","x":13.158487,"z":5.477084,"turn":0.096515,"scale":1.930391,"seed":1421811,"detail":0},
{"piece":"sapling","x":-11.067307,"z":1.398879,"turn":1.875946,"scale":1.394437,"seed":2928924,"detail":0},
{"piece":"sapling","x":-11.95088,"z":-11.869203,"turn":1.936771,"scale":1.497118,"seed":4379328,"detail":0},
{"piece":"berry","x":0.99747,"z":11.247098,"turn":1.425151,"scale":2.137077,"seed":2971604,"detail":0},
{"piece":"velvet","x":-5.955222,"z":14.471639,"turn":1.397701,"scale":1.831524,"seed":8353894,"detail":0},
{"piece":"bracken","x":-10.246779,"z":-4.218219,"turn":2.083696,"scale":2.157814,"seed":8137553,"detail":0},
{"piece":"shield","x":-12.404731,"z":-9.620301,"turn":1.28246,"scale":0.976487,"seed":5206868,"detail":0},
{"piece":"grass","x":16.421526,"z":-11.999837,"turn":2.434995,"scale":2.001056,"seed":87974,"detail":0},
{"piece":"velvet","x":12.631477,"z":-15.147761,"turn":0.32978,"scale":2.15494,"seed":8364421,"detail":0},
{"piece":"fern","x":-0.903441,"z":8.375336,"turn":2.033074,"scale":1.406697,"seed":3895282,"detail":1},
{"piece":"sapling","x":-9.743274,"z":-15.136741,"turn":0.019015,"scale":1.524746,"seed":5108044,"detail":0},
{"piece":"berry","x":-5.571953,"z":6.190613,"turn":4.015053,"scale":1.156714,"seed":6241558,"detail":1},
{"piece":"rush","x":-6.924976,"z":-10.073834,"turn":1.022628,"scale":1.19932,"seed":2777716,"detail":0},
{"piece":"shield","x":9.250431,"z":-16.89272,"turn":2.15782,"scale":1.098507,"seed":1510894,"detail":0},
{"piece":"velvet","x":-3.947453,"z":-17.378787,"turn":1.367017,"scale":2.113316,"seed":7224197,"detail":0},
{"piece":"sapling","x":10.512574,"z":17.635052,"turn":1.012906,"scale":1.3966,"seed":92165,"detail":0},
{"piece":"velvet","x":-6.762988,"z":18.346928,"turn":3.656467,"scale":1.748006,"seed":4386529,"detail":0},
{"piece":"sapling","x":-8.433152,"z":-12.093315,"turn":0.396642,"scale":2.17385,"seed":2623965,"detail":0},
{"piece":"boulder","x":-2.583806,"z":-10.319399,"turn":5.523116,"scale":2.105456,"seed":2568739,"detail":0},
{"piece":"fern","x":-1.764925,"z":10.969272,"turn":6.112278,"scale":1.221486,"seed":3695012,"detail":0},
{"piece":"grass","x":-16.538182,"z":-3.44058,"turn":4.022702,"scale":1.661229,"seed":6232543,"detail":0},
{"piece":"sapling","x":-17.393297,"z":13.771343,"turn":3.056869,"scale":2.134167,"seed":6446670,"detail":0},
{"piece":"shield","x":0.877033,"z":-5.606713,"turn":2.310363,"scale":2.270154,"seed":2486367,"detail":1},
{"piece":"velvet","x":1.344842,"z":11.626728,"turn":4.132363,"scale":1.512292,"seed":6408835,"detail":0},
{"piece":"boulder","x":0.322926,"z":-8.471557,"turn":5.594938,"scale":2.227853,"seed":2301151,"detail":0},
{"piece":"berry","x":-8.887484,"z":9.849084,"turn":3.734599,"scale":1.050166,"seed":6667693,"detail":0},
{"piece":"sapling","x":-5.521256,"z":-14.602166,"turn":5.12217,"scale":1.960322,"seed":8961807,"detail":0},
{"piece":"rush","x":13.653121,"z":14.616293,"turn":5.725299,"scale":1.612329,"seed":3620394,"detail":0},
{"piece":"bracken","x":-12.651571,"z":11.863061,"turn":1.938123,"scale":1.806301,"seed":869208,"detail":0},
{"piece":"rush","x":-15.88224,"z":1.501183,"turn":3.591711,"scale":1.37049,"seed":7085122,"detail":0},
{"piece":"sapling","x":16.562982,"z":-16.424134,"turn":0.379425,"scale":0.948419,"seed":4654734,"detail":0},
{"piece":"velvet","x":5.323424,"z":-4.800098,"turn":2.792692,"scale":1.845316,"seed":8458563,"detail":1},
{"piece":"bracken","x":5.386965,"z":18.120801,"turn":4.1605,"scale":1.729791,"seed":113947,"detail":0},
{"piece":"sapling","x":-16.278264,"z":-13.840238,"turn":2.738849,"scale":1.549856,"seed":1109592,"detail":0},
{"piece":"shield","x":-7.879586,"z":-0.045764,"turn":0.836984,"scale":1.61099,"seed":3068115,"detail":1},
{"piece":"boulder","x":-2.90807,"z":12.443533,"turn":3.917061,"scale":1.331895,"seed":8604742,"detail":0},
{"piece":"fern","x":17.923937,"z":-4.409905,"turn":0.492617,"scale":1.741619,"seed":902631,"detail":0},
{"piece":"rush","x":12.419934,"z":16.867137,"turn":3.054636,"scale":1.329457,"seed":467051,"detail":0},
{"piece":"velvet","x":-6.008738,"z":6.153403,"turn":3.781771,"scale":1.388159,"seed":7730691,"detail":1},
{"piece":"grass","x":-8.786093,"z":-9.635372,"turn":5.7365,"scale":1.112547,"seed":7854429,"detail":0},
{"piece":"bracken","x":8.249683,"z":9.756465,"turn":2.143906,"scale":1.753931,"seed":6328194,"detail":0},
{"piece":"rush","x":13.756606,"z":7.040687,"turn":5.799038,"scale":2.056145,"seed":7862638,"detail":0},
{"piece":"fern","x":-5.763085,"z":9.467401,"turn":5.088165,"scale":1.965586,"seed":8392464,"detail":0},
{"piece":"boulder","x":7.250796,"z":-16.558636,"turn":2.533048,"scale":1.66348,"seed":2645333,"detail":0},
{"piece":"velvet","x":-5.801996,"z":-16.997002,"turn":2.317408,"scale":1.268543,"seed":2961916,"detail":0},
{"piece":"rush","x":-4.16509,"z":-8.80294,"turn":4.547349,"scale":1.312715,"seed":3805838,"detail":1},
{"piece":"velvet","x":11.174548,"z":-6.400115,"turn":0.636897,"scale":2.198854,"seed":7069721,"detail":0},
{"piece":"rush","x":2.523733,"z":-17.824618,"turn":4.729497,"scale":1.481144,"seed":6170921,"detail":0},
{"piece":"shield","x":-12.22176,"z":7.310549,"turn":4.273589,"scale":1.0435,"seed":7527186,"detail":0},
{"piece":"shield","x":17.896708,"z":-16.421993,"turn":3.840754,"scale":1.342592,"seed":6545708,"detail":0},
{"piece":"grass","x":10.778267,"z":-14.807593,"turn":1.339998,"scale":1.767412,"seed":3524387,"detail":0},
{"piece":"grass","x":-9.037002,"z":-12.153219,"turn":1.081459,"scale":1.58591,"seed":456657,"detail":0},
{"piece":"velvet","x":16.063898,"z":2.683687,"turn":1.348624,"scale":1.264734,"seed":7183649,"detail":0},
{"piece":"boulder","x":-5.930568,"z":-15.840908,"turn":3.796798,"scale":1.211194,"seed":8345395,"detail":0},
{"piece":"boulder","x":17.519925,"z":11.279855,"turn":4.221859,"scale":1.31474,"seed":4096466,"detail":0},
{"piece":"fern","x":14.585621,"z":15.05735,"turn":4.146579,"scale":2.04322,"seed":6258613,"detail":0},
{"piece":"rush","x":3.7881,"z":-16.592995,"turn":3.769314,"scale":1.325734,"seed":2258923,"detail":0},
{"piece":"velvet","x":15.269963,"z":14.688887,"turn":2.892016,"scale":1.16412,"seed":6746767,"detail":0},
{"piece":"sapling","x":10.634048,"z":-9.846561,"turn":2.439676,"scale":1.659722,"seed":7592761,"detail":0},
{"piece":"bracken","x":7.087471,"z":-5.622875,"turn":0.260683,"scale":1.96132,"seed":6546834,"detail":1},
{"piece":"boulder","x":-16.801426,"z":15.495396,"turn":3.789906,"scale":1.006395,"seed":2344835,"detail":0},
{"piece":"boulder","x":-5.863764,"z":-10.795595,"turn":3.291389,"scale":2.279815,"seed":4921902,"detail":0},
{"piece":"boulder","x":8.637974,"z":-6.885234,"turn":4.268623,"scale":1.384637,"seed":2985385,"detail":0},
{"piece":"berry","x":16.467715,"z":-16.251057,"turn":1.193457,"scale":2.214539,"seed":7811264,"detail":0},
{"piece":"bracken","x":9.931519,"z":4.758639,"turn":0.390203,"scale":1.841781,"seed":8285588,"detail":0},
{"piece":"boulder","x":-3.658951,"z":10.268687,"turn":2.196819,"scale":1.203571,"seed":2848603,"detail":0},
{"piece":"grass","x":-0.993833,"z":15.023564,"turn":2.592401,"scale":2.198322,"seed":3739906,"detail":0},
{"piece":"velvet","x":7.998108,"z":-17.057379,"turn":4.851382,"scale":2.288287,"seed":6346033,"detail":0},
{"piece":"grass","x":-9.080234,"z":1.470399,"turn":3.191617,"scale":1.252085,"seed":7715577,"detail":1},
{"piece":"boulder","x":17.431393,"z":1.956428,"turn":1.559895,"scale":1.464423,"seed":7099170,"detail":0},
{"piece":"boulder","x":-6.579875,"z":4.658664,"turn":0.334047,"scale":1.094156,"seed":4389711,"detail":0},
{"piece":"berry","x":14.770709,"z":5.690234,"turn":4.086065,"scale":1.779469,"seed":2457849,"detail":0},
{"piece":"fern","x":9.083329,"z":13.027682,"turn":0.999854,"scale":0.994146,"seed":2287630,"detail":0},
{"piece":"grass","x":9.254925,"z":-10.659654,"turn":1.181582,"scale":1.65049,"seed":8266609,"detail":0},
{"piece":"sapling","x":6.060456,"z":-1.848049,"turn":0.280023,"scale":1.321951,"seed":73361,"detail":1},
{"piece":"berry","x":-3.641559,"z":11.930633,"turn":0.50143,"scale":2.276182,"seed":6698024,"detail":0},
{"piece":"shield","x":5.49338,"z":16.97095,"turn":1.332185,"scale":1.061121,"seed":7408995,"detail":0},
{"piece":"bracken","x":-8.306855,"z":6.152784,"turn":4.054735,"scale":1.318491,"seed":4088510,"detail":0},
{"piece":"bracken","x":-7.808945,"z":-9.216042,"turn":0.246119,"scale":2.253138,"seed":495172,"detail":0},
{"piece":"rush","x":15.399064,"z":2.848769,"turn":4.262207,"scale":1.831993,"seed":2573908,"detail":0},
{"piece":"bracken","x":7.583238,"z":14.940382,"turn":5.85079,"scale":1.981117,"seed":5219786,"detail":0},
{"piece":"velvet","x":-12.269189,"z":-14.919351,"turn":4.723825,"scale":0.989764,"seed":4189518,"detail":0},
{"piece":"fern","x":5.626981,"z":6.774576,"turn":1.682002,"scale":1.565574,"seed":1557369,"detail":1},
{"piece":"boulder","x":-6.092396,"z":15.053742,"turn":4.463231,"scale":1.574057,"seed":2293573,"detail":0},
{"piece":"rush","x":-10.155565,"z":-8.134291,"turn":0.066289,"scale":1.036225,"seed":4221125,"detail":0},
{"piece":"shield","x":-13.286839,"z":3.196416,"turn":2.360442,"scale":1.793614,"seed":8722588,"detail":0},
{"piece":"grass","x":-14.69766,"z":-7.646556,"turn":3.526526,"scale":1.852253,"seed":3750581,"detail":0},
{"piece":"sapling","x":-3.679426,"z":-11.633705,"turn":5.320899,"scale":0.951853,"seed":4110410,"detail":0},
{"piece":"bracken","x":-15.983609,"z":-18.356249,"turn":2.720373,"scale":2.181913,"seed":1777376,"detail":0},
{"piece":"velvet","x":-15.120597,"z":8.21268,"turn":3.295278,"scale":1.783053,"seed":2237116,"detail":0},
{"piece":"grass","x":-14.00062,"z":-4.069094,"turn":4.917709,"scale":1.60129,"seed":5441222,"detail":0},
{"piece":"velvet","x":-3.882723,"z":7.536145,"turn":4.593547,"scale":1.316321,"seed":5704768,"detail":1},
{"piece":"boulder","x":-18.360985,"z":5.089105,"turn":3.996801,"scale":1.791413,"seed":8367585,"detail":0},
{"piece":"boulder","x":-5.756523,"z":-14.421254,"turn":3.023781,"scale":1.497503,"seed":8839379,"detail":0},
{"piece":"sapling","x":-7.539807,"z":-3.42671,"turn":2.247441,"scale":1.506089,"seed":340067,"detail":1},
{"piece":"berry","x":-5.242078,"z":-8.010703,"turn":1.643925,"scale":1.818214,"seed":3412732,"detail":1},
{"piece":"fern","x":-11.643289,"z":16.199071,"turn":4.170331,"scale":1.140289,"seed":1506541,"detail":0},
{"piece":"shield","x":-17.185623,"z":-2.171263,"turn":2.379352,"scale":1.874511,"seed":3761497,"detail":0},
{"piece":"berry","x":-1.672431,"z":-11.636829,"turn":5.00264,"scale":2.128348,"seed":4138763,"detail":0},
{"piece":"sapling","x":-1.046109,"z":5.091491,"turn":1.338699,"scale":1.239517,"seed":8577231,"detail":1},
{"piece":"bracken","x":-14.402329,"z":-8.853328,"turn":0.963799,"scale":1.474424,"seed":4274049,"detail":0},
{"piece":"sapling","x":-5.415784,"z":-15.200031,"turn":3.918593,"scale":1.309166,"seed":8827671,"detail":0},
{"piece":"sapling","x":3.959552,"z":15.239659,"turn":1.682688,"scale":2.035154,"seed":2757792,"detail":0},
{"piece":"fern","x":12.710117,"z":12.996076,"turn":2.01484,"scale":1.478071,"seed":5429530,"detail":0},
{"piece":"rush","x":-11.344338,"z":1.442577,"turn":1.72559,"scale":2.112853,"seed":3019550,"detail":0},
{"piece":"boulder","x":-5.466105,"z":12.437351,"turn":2.571311,"scale":1.034409,"seed":5617929,"detail":0},
{"piece":"grass","x":-5.108253,"z":-17.523159,"turn":3.690396,"scale":1.212633,"seed":1635671,"detail":0},
{"piece":"rush","x":18.187116,"z":1.769947,"turn":4.086557,"scale":2.069254,"seed":3036252,"detail":0},
{"piece":"shield","x":6.646729,"z":-15.501327,"turn":3.957857,"scale":1.640219,"seed":5716555,"detail":0},
{"piece":"shield","x":9.863102,"z":14.934056,"turn":1.845114,"scale":2.021535,"seed":4120595,"detail":0},
{"piece":"shield","x":-9.665278,"z":3.765853,"turn":5.030473,"scale":1.619648,"seed":1352384,"detail":0},
{"piece":"grass","x":0.812495,"z":9.963218,"turn":0.914741,"scale":2.054889,"seed":4845124,"detail":1},
{"piece":"velvet","x":12.869882,"z":4.402828,"turn":2.637858,"scale":1.614899,"seed":8013104,"detail":0},
{"piece":"shield","x":-11.13009,"z":17.667787,"turn":1.783337,"scale":1.250845,"seed":6652621,"detail":0},
{"piece":"shield","x":-3.969246,"z":-18.130443,"turn":3.472956,"scale":1.818067,"seed":2212331,"detail":0},
{"piece":"fern","x":8.857669,"z":5.302449,"turn":0.920753,"scale":0.991538,"seed":3851427,"detail":0},
{"piece":"bracken","x":4.081875,"z":-11.899041,"turn":5.725316,"scale":2.077644,"seed":6637051,"detail":0},
{"piece":"velvet","x":-5.311558,"z":-8.930744,"turn":4.706258,"scale":1.079785,"seed":7833276,"detail":0},
{"piece":"fern","x":4.631922,"z":15.287131,"turn":5.688926,"scale":2.156902,"seed":6901490,"detail":0},
{"piece":"shield","x":13.036557,"z":17.893684,"turn":4.571623,"scale":1.696711,"seed":5233039,"detail":0},
{"piece":"fern","x":7.826464,"z":6.855631,"turn":1.02777,"scale":1.68314,"seed":4652105,"detail":0},
{"piece":"fern","x":-6.14985,"z":-3.996589,"turn":3.637935,"scale":1.384187,"seed":7741543,"detail":1},
{"piece":"fern","x":3.761469,"z":-12.337146,"turn":1.124428,"scale":1.286302,"seed":4641664,"detail":0},
{"piece":"bracken","x":1.51263,"z":7.999688,"turn":6.070739,"scale":2.190901,"seed":8060486,"detail":1},
{"piece":"bracken","x":14.313684,"z":14.25481,"turn":0.12247,"scale":1.740537,"seed":1588665,"detail":0},
{"piece":"berry","x":-11.80648,"z":17.668583,"turn":0.81162,"scale":1.235612,"seed":2508323,"detail":0},
{"piece":"berry","x":0.58622,"z":-16.359597,"turn":3.899926,"scale":1.806309,"seed":7115292,"detail":0},
{"piece":"boulder","x":8.694023,"z":-3.843955,"turn":3.692548,"scale":1.846435,"seed":7651043,"detail":0},
{"piece":"velvet","x":-1.394951,"z":-8.010271,"turn":4.315672,"scale":0.965728,"seed":3499728,"detail":1},
{"piece":"bracken","x":-13.052379,"z":16.615994,"turn":1.184788,"scale":1.751064,"seed":4471769,"detail":0},
{"piece":"velvet","x":13.863181,"z":7.280283,"turn":5.506458,"scale":1.863007,"seed":3934229,"detail":0},
{"piece":"bracken","x":13.2589,"z":4.51761,"turn":2.417739,"scale":1.004155,"seed":8796596,"detail":0},
{"piece":"velvet","x":7.253719,"z":5.952578,"turn":4.150919,"scale":1.044844,"seed":89619,"detail":1},
{"piece":"velvet","x":-13.078108,"z":-4.636675,"turn":5.945168,"scale":1.38904,"seed":3137882,"detail":0},
{"piece":"shield","x":-14.590226,"z":7.378235,"turn":3.500012,"scale":2.103345,"seed":3275560,"detail":0},
{"piece":"grass","x":-9.351892,"z":-11.219852,"turn":0.564639,"scale":2.149143,"seed":1866075,"detail":0},
{"piece":"fern","x":17.598562,"z":18.420426,"turn":3.233851,"scale":2.031095,"seed":3082130,"detail":0},
{"piece":"velvet","x":-14.629678,"z":5.939314,"turn":5.699219,"scale":2.183757,"seed":6626168,"detail":0},
{"piece":"berry","x":7.460576,"z":11.90002,"turn":1.395634,"scale":1.206486,"seed":7046525,"detail":0},
{"piece":"rush","x":9.122967,"z":-9.237252,"turn":6.192776,"scale":2.055454,"seed":4543998,"detail":0},
{"piece":"boulder","x":6.375164,"z":2.189273,"turn":1.966994,"scale":1.895687,"seed":2828310,"detail":0},
{"piece":"fern","x":-17.010728,"z":7.244157,"turn":1.808491,"scale":1.535605,"seed":4674872,"detail":0},
{"piece":"berry","x":-9.836064,"z":18.092331,"turn":0.677618,"scale":1.324128,"seed":7034001,"detail":0},
{"piece":"bracken","x":-17.672506,"z":-14.645979,"turn":0.222687,"scale":2.227943,"seed":5153895,"detail":0},
{"piece":"sapling","x":-18.320906,"z":-3.922574,"turn":0.847517,"scale":1.491901,"seed":3174261,"detail":0},
{"piece":"shield","x":-1.175521,"z":13.981215,"turn":6.067677,"scale":1.220845,"seed":3453020,"detail":0},
{"piece":"bracken","x":-16.38499,"z":-13.17221,"turn":4.659841,"scale":1.644635,"seed":7116307,"detail":0},
{"piece":"boulder","x":-13.825192,"z":-16.861023,"turn":5.537303,"scale":1.72724,"seed":8509049,"detail":0},
{"piece":"berry","x":9.00937,"z":-13.76491,"turn":3.361749,"scale":1.674615,"seed":5472767,"detail":0},
{"piece":"bracken","x":-16.090044,"z":-5.003028,"turn":2.403971,"scale":1.129798,"seed":753244,"detail":0},
{"piece":"shield","x":8.758475,"z":2.13389,"turn":4.821338,"scale":1.308178,"seed":3359198,"detail":1},
{"piece":"sapling","x":-16.655321,"z":7.287927,"turn":1.51617,"scale":1.230419,"seed":7576309,"detail":0},
{"piece":"berry","x":-9.387899,"z":14.955371,"turn":0.640316,"scale":1.30828,"seed":8841656,"detail":0},
{"piece":"bracken","x":10.851597,"z":18.450421,"turn":5.18104,"scale":2.272126,"seed":472275,"detail":0},
{"piece":"grass","x":-3.830624,"z":16.207482,"turn":0.437597,"scale":2.213754,"seed":5108798,"detail":0},
{"piece":"fern","x":13.441989,"z":0.920446,"turn":2.100765,"scale":2.127657,"seed":1458208,"detail":0},
{"piece":"fern","x":-5.073897,"z":11.49779,"turn":0.326299,"scale":1.068334,"seed":5850584,"detail":0},
{"piece":"shield","x":9.048437,"z":-10.443095,"turn":1.397229,"scale":2.258843,"seed":3744095,"detail":0},
{"piece":"berry","x":5.270021,"z":-11.730873,"turn":6.132041,"scale":0.969357,"seed":8808540,"detail":0},
{"piece":"grass","x":13.300043,"z":8.896509,"turn":2.039316,"scale":1.900323,"seed":2578446,"detail":0},
{"piece":"bracken","x":-11.671631,"z":-3.354046,"turn":3.545027,"scale":1.200443,"seed":2520611,"detail":0},
{"piece":"shield","x":3.765633,"z":11.974978,"turn":4.267893,"scale":1.110926,"seed":1689674,"detail":0},
{"piece":"sapling","x":-1.396913,"z":14.659474,"turn":1.885982,"scale":1.622764,"seed":394891,"detail":0},
{"piece":"bracken","x":-9.78163,"z":13.569909,"turn":2.678273,"scale":0.980202,"seed":7253275,"detail":0},
{"piece":"sapling","x":-7.854221,"z":14.77542,"turn":6.0709,"scale":1.47157,"seed":1278187,"detail":0},
{"piece":"grass","x":13.60585,"z":1.836997,"turn":5.856307,"scale":1.734667,"seed":6681123,"detail":0},
{"piece":"sapling","x":-1.947944,"z":9.990162,"turn":1.095237,"scale":1.715756,"seed":7373416,"detail":0},
{"piece":"bracken","x":-15.29181,"z":-12.175931,"turn":0.20145,"scale":1.951476,"seed":2822494,"detail":0},
{"piece":"grass","x":2.473219,"z":16.863024,"turn":4.183218,"scale":1.002344,"seed":1770423,"detail":0},
{"piece":"fern","x":-6.297754,"z":1.842028,"turn":3.272985,"scale":2.030913,"seed":3588209,"detail":1},
{"piece":"shield","x":12.114084,"z":2.142353,"turn":5.571512,"scale":1.339637,"seed":8563380,"detail":0},
{"piece":"berry","x":16.019757,"z":2.261189,"turn":6.02315,"scale":1.176939,"seed":6124501,"detail":0},
{"piece":"shield","x":5.820614,"z":-0.07353,"turn":5.17906,"scale":1.225211,"seed":7969109,"detail":1},
{"piece":"grass","x":-18.093019,"z":-10.256057,"turn":6.178488,"scale":1.928712,"seed":7792809,"detail":0},
{"piece":"fern","x":1.227559,"z":-6.63929,"turn":3.412212,"scale":1.235574,"seed":7207275,"detail":1},
{"piece":"fern","x":14.184917,"z":12.393234,"turn":0.183484,"scale":1.409368,"seed":6967165,"detail":0},
{"piece":"velvet","x":10.020079,"z":14.226736,"turn":5.172423,"scale":2.171439,"seed":952493,"detail":0},
{"piece":"shield","x":-1.28355,"z":-17.97189,"turn":1.019536,"scale":1.58684,"seed":7905781,"detail":0},
{"piece":"berry","x":-16.692225,"z":-1.213325,"turn":5.35627,"scale":2.217965,"seed":521956,"detail":0},
{"piece":"grass","x":-12.338249,"z":2.992437,"turn":0.426629,"scale":1.79306,"seed":5495572,"detail":0},
{"piece":"rush","x":-15.734474,"z":4.308035,"turn":4.292006,"scale":1.188905,"seed":8125011,"detail":0},
{"piece":"grass","x":10.14787,"z":9.599301,"turn":1.920192,"scale":1.787735,"seed":5518480,"detail":0},
{"piece":"rush","x":12.223363,"z":-11.457174,"turn":1.634602,"scale":1.351119,"seed":3230551,"detail":0},
{"piece":"shield","x":17.307603,"z":17.474239,"turn":1.845068,"scale":1.324562,"seed":2263601,"detail":0},
{"piece":"boulder","x":-5.759638,"z":-14.289096,"turn":0.928833,"scale":2.160019,"seed":6305996,"detail":0},
{"piece":"velvet","x":-13.233979,"z":-10.609059,"turn":2.018438,"scale":2.097297,"seed":1454774,"detail":0},
{"piece":"bracken","x":-7.077201,"z":-3.71133,"turn":5.188961,"scale":1.556619,"seed":5905649,"detail":1},
{"piece":"shield","x":-1.492041,"z":5.31442,"turn":1.635748,"scale":2.16261,"seed":2900894,"detail":1},
{"piece":"grass","x":-7.945707,"z":-16.894053,"turn":1.029356,"scale":1.426596,"seed":3506784,"detail":0},
{"piece":"fern","x":5.711669,"z":3.533839,"turn":0.821444,"scale":1.389383,"seed":8181393,"detail":1},
{"piece":"velvet","x":12.02357,"z":12.191987,"turn":0.085063,"scale":1.921733,"seed":4505774,"detail":0},
{"piece":"berry","x":-10.669069,"z":13.45455,"turn":2.913138,"scale":1.139729,"seed":7794363,"detail":0},
{"piece":"rush","x":0.582278,"z":16.957944,"turn":4.036011,"scale":1.770548,"seed":2747376,"detail":0},
{"piece":"velvet","x":-17.558846,"z":14.001633,"turn":0.380069,"scale":1.702493,"seed":8752935,"detail":0},
{"piece":"shield","x":-5.785951,"z":6.393363,"turn":4.768468,"scale":1.611937,"seed":7233255,"detail":1},
{"piece":"berry","x":1.064183,"z":-15.89678,"turn":2.042745,"scale":1.713214,"seed":2189808,"detail":0},
{"piece":"bracken","x":17.959785,"z":2.234213,"turn":0.902986,"scale":1.151743,"seed":656280,"detail":0},
{"piece":"bracken","x":13.853869,"z":13.738476,"turn":4.693155,"scale":1.330202,"seed":3724360,"detail":0},
{"piece":"berry","x":1.062421,"z":14.237795,"turn":3.959663,"scale":1.080146,"seed":459993,"detail":0},
{"piece":"velvet","x":-12.570928,"z":10.815841,"turn":5.98837,"scale":2.171651,"seed":2014285,"detail":0},
{"piece":"boulder","x":4.675756,"z":15.93354,"turn":5.758243,"scale":1.646025,"seed":8254739,"detail":0},
{"piece":"boulder","x":-9.038901,"z":15.322452,"turn":5.096491,"scale":1.901249,"seed":4054316,"detail":0},
{"piece":"grass","x":11.248592,"z":-8.882282,"turn":4.225746,"scale":1.505461,"seed":1774491,"detail":0},
{"piece":"bracken","x":6.999364,"z":-14.74205,"turn":5.353497,"scale":1.454823,"seed":464490,"detail":0},
{"piece":"boulder","x":0.610272,"z":11.376454,"turn":5.614821,"scale":1.936856,"seed":7647438,"detail":0},
{"piece":"sapling","x":5.238624,"z":15.272913,"turn":3.594819,"scale":2.278423,"seed":6124069,"detail":0},
{"piece":"rush","x":6.1148,"z":-5.338189,"turn":5.525938,"scale":2.224527,"seed":8818477,"detail":1},
{"piece":"berry","x":14.047092,"z":17.119527,"turn":2.556584,"scale":2.243439,"seed":6913597,"detail":0},
{"piece":"berry","x":-0.587505,"z":-18.224667,"turn":4.619869,"scale":1.431539,"seed":6643057,"detail":0},
{"piece":"grass","x":-10.431086,"z":3.47652,"turn":5.005842,"scale":1.779929,"seed":4679595,"detail":0},
{"piece":"boulder","x":-10.394141,"z":-13.539398,"turn":4.865856,"scale":1.66546,"seed":5715783,"detail":0},
{"piece":"shield","x":-2.77214,"z":9.567827,"turn":2.681979,"scale":1.142239,"seed":5185969,"detail":1},
{"piece":"grass","x":17.505788,"z":17.10526,"turn":1.920414,"scale":1.654741,"seed":1589931,"detail":0},
{"piece":"velvet","x":1.731977,"z":-10.641959,"turn":1.892957,"scale":1.31973,"seed":8441849,"detail":0},
{"piece":"sapling","x":-9.88263,"z":-3.785763,"turn":2.172403,"scale":1.187443,"seed":4427116,"detail":0},
{"piece":"velvet","x":-0.681524,"z":13.879903,"turn":4.499481,"scale":1.386374,"seed":3463023,"detail":0},
{"piece":"sapling","x":7.98294,"z":11.481761,"turn":3.733737,"scale":1.239332,"seed":1431558,"detail":0},
{"piece":"grass","x":17.409791,"z":-6.732365,"turn":2.004332,"scale":1.003262,"seed":2166375,"detail":0},
{"piece":"berry","x":1.794883,"z":9.187755,"turn":2.689652,"scale":1.262102,"seed":3637380,"detail":1},
{"piece":"shield","x":-11.490932,"z":-0.5351,"turn":6.216364,"scale":1.050715,"seed":5638757,"detail":0},
{"piece":"shield","x":10.703944,"z":-18.342529,"turn":3.205517,"scale":1.821294,"seed":4788930,"detail":0},
{"piece":"fern","x":6.932618,"z":-16.85276,"turn":2.49197,"scale":1.501809,"seed":4085017,"detail":0},
{"piece":"berry","x":14.064842,"z":10.894431,"turn":3.902494,"scale":1.250696,"seed":20714,"detail":0},
{"piece":"shield","x":-17.048608,"z":1.537449,"turn":1.814323,"scale":1.788697,"seed":6347835,"detail":0},
{"piece":"rush","x":11.035111,"z":-16.527725,"turn":2.975703,"scale":1.843916,"seed":1217966,"detail":0},
{"piece":"grass","x":-6.993592,"z":-14.98948,"turn":0.785616,"scale":1.582743,"seed":4745773,"detail":0},
{"piece":"shield","x":-3.268713,"z":13.512517,"turn":1.444462,"scale":1.071559,"seed":5028328,"detail":0},
{"piece":"shield","x":-5.787108,"z":1.466799,"turn":3.627567,"scale":1.281168,"seed":3075409,"detail":1},
{"piece":"bracken","x":-13.041562,"z":5.789106,"turn":2.325242,"scale":1.593509,"seed":5433151,"detail":0},
{"piece":"rush","x":-14.745264,"z":-3.657942,"turn":3.331076,"scale":1.829891,"seed":4662533,"detail":0},
{"piece":"velvet","x":10.029262,"z":0.85018,"turn":5.436586,"scale":2.263639,"seed":5883976,"detail":0},
{"piece":"grass","x":0.969274,"z":12.870391,"turn":5.098108,"scale":1.857986,"seed":1749915,"detail":0},
{"piece":"fern","x":-9.390573,"z":16.958303,"turn":6.257255,"scale":1.76119,"seed":6729173,"detail":0},
{"piece":"fern","x":12.6636,"z":8.670543,"turn":4.596759,"scale":1.875058,"seed":60563,"detail":0},
{"piece":"boulder","x":-6.29234,"z":-17.682827,"turn":4.293978,"scale":1.070697,"seed":4217175,"detail":0},
{"piece":"sapling","x":15.855801,"z":7.035951,"turn":4.562377,"scale":2.173119,"seed":2474487,"detail":0},
{"piece":"rush","x":17.045287,"z":14.60025,"turn":3.521491,"scale":1.729837,"seed":83619,"detail":0},
{"piece":"berry","x":-1.528104,"z":8.73488,"turn":1.213776,"scale":1.922578,"seed":5252956,"detail":1},
{"piece":"grass","x":5.436847,"z":8.114604,"turn":2.984499,"scale":2.1401,"seed":5442930,"detail":1},
{"piece":"bracken","x":-15.837644,"z":-3.492051,"turn":0.268132,"scale":1.667129,"seed":2633044,"detail":0},
{"piece":"sapling","x":-12.006257,"z":-9.328475,"turn":2.201425,"scale":1.088754,"seed":7039526,"detail":0},
{"piece":"sapling","x":13.263271,"z":-2.873059,"turn":3.198997,"scale":1.780812,"seed":6511953,"detail":0},
{"piece":"berry","x":16.784428,"z":-10.116409,"turn":2.951029,"scale":2.275819,"seed":7783701,"detail":0},
{"piece":"berry","x":13.83223,"z":-3.591285,"turn":5.147892,"scale":1.238689,"seed":7073233,"detail":0},
{"piece":"bracken","x":7.10207,"z":15.72706,"turn":3.094163,"scale":1.185845,"seed":2371378,"detail":0},
{"piece":"grass","x":13.380789,"z":10.903647,"turn":1.946462,"scale":1.967434,"seed":5321189,"detail":0},
{"piece":"shield","x":11.698864,"z":13.411161,"turn":2.79213,"scale":1.544461,"seed":5869164,"detail":0},
{"piece":"berry","x":-2.891814,"z":16.209625,"turn":5.201727,"scale":1.68606,"seed":6651705,"detail":0},
{"piece":"boulder","x":-13.109303,"z":1.943186,"turn":2.40126,"scale":1.424348,"seed":8879766,"detail":0},
{"piece":"shield","x":12.327267,"z":-4.649365,"turn":2.810149,"scale":1.926855,"seed":4938967,"detail":0},
{"piece":"grass","x":-17.829573,"z":-0.782066,"turn":6.027499,"scale":1.537483,"seed":5820826,"detail":0},
{"piece":"grass","x":7.834289,"z":-10.351453,"turn":2.338495,"scale":1.1685,"seed":4182676,"detail":0},
{"piece":"velvet","x":18.23068,"z":15.766814,"turn":3.863534,"scale":1.447992,"seed":7230272,"detail":0},
{"piece":"rush","x":-11.023362,"z":-9.279084,"turn":0.855642,"scale":1.916553,"seed":3465374,"detail":0},
{"piece":"boulder","x":8.440731,"z":-13.460167,"turn":6.032528,"scale":1.662676,"seed":4425768,"detail":0},
{"piece":"sapling","x":8.340741,"z":4.056174,"turn":4.582498,"scale":1.758043,"seed":1564022,"detail":1},
{"piece":"bracken","x":-8.376246,"z":-12.177132,"turn":2.442579,"scale":1.302449,"seed":5787843,"detail":0},
{"piece":"sapling","x":10.951821,"z":7.098705,"turn":4.889569,"scale":2.05876,"seed":8418409,"detail":0},
{"piece":"rush","x":-14.559691,"z":-13.678777,"turn":5.784856,"scale":1.345879,"seed":3484171,"detail":0},
{"piece":"bracken","x":-14.107028,"z":8.110282,"turn":0.033446,"scale":1.754972,"seed":5314018,"detail":0},
{"piece":"berry","x":15.785215,"z":-6.032064,"turn":2.965939,"scale":1.824218,"seed":46626,"detail":0},
{"piece":"bracken","x":-18.166351,"z":16.397902,"turn":0.621325,"scale":1.188109,"seed":8092778,"detail":0},
{"piece":"velvet","x":16.680107,"z":1.482321,"turn":0.102245,"scale":2.049882,"seed":3800902,"detail":0},
{"piece":"rush","x":14.587641,"z":16.762244,"turn":3.096575,"scale":1.811453,"seed":8706176,"detail":0},
{"piece":"velvet","x":16.121789,"z":4.7464,"turn":4.401414,"scale":1.259807,"seed":5494121,"detail":0},
{"piece":"rush","x":-14.31071,"z":6.944789,"turn":5.184121,"scale":1.039346,"seed":7119430,"detail":0},
{"piece":"velvet","x":1.673854,"z":12.541631,"turn":0.768135,"scale":2.278694,"seed":6917769,"detail":0},
{"piece":"fern","x":-3.348118,"z":9.373931,"turn":3.516711,"scale":1.430991,"seed":2607944,"detail":1},
{"piece":"berry","x":12.787694,"z":-7.19294,"turn":3.222308,"scale":1.57246,"seed":1895462,"detail":0},
{"piece":"boulder","x":-14.745481,"z":11.886964,"turn":4.707198,"scale":1.706222,"seed":8228271,"detail":0},
{"piece":"boulder","x":-6.223007,"z":9.973947,"turn":1.627764,"scale":1.815282,"seed":2610042,"detail":0},
{"piece":"bracken","x":9.93541,"z":-0.859378,"turn":1.029364,"scale":2.106071,"seed":1081292,"detail":1},
{"piece":"fern","x":11.916303,"z":4.796716,"turn":1.275645,"scale":2.154961,"seed":3360321,"detail":0},
{"piece":"grass","x":10.053475,"z":-9.062181,"turn":4.639912,"scale":2.020173,"seed":8260970,"detail":0},
{"piece":"grass","x":6.687768,"z":10.389267,"turn":4.236284,"scale":1.577064,"seed":6911615,"detail":0},
{"piece":"rush","x":-5.361491,"z":14.381916,"turn":0.827596,"scale":1.012763,"seed":4416595,"detail":0},
{"piece":"berry","x":-17.753535,"z":-13.566498,"turn":3.981488,"scale":1.894407,"seed":3790983,"detail":0},
{"piece":"fern","x":7.586777,"z":17.603314,"turn":5.945576,"scale":1.784681,"seed":315218,"detail":0},
{"piece":"berry","x":10.140975,"z":13.171622,"turn":2.6733,"scale":1.263795,"seed":4718395,"detail":0},
{"piece":"berry","x":-1.943591,"z":-15.950152,"turn":4.110616,"scale":1.025003,"seed":7401547,"detail":0},
{"piece":"sapling","x":1.317493,"z":-15.466465,"turn":0.926265,"scale":1.624038,"seed":389036,"detail":0},
{"piece":"sapling","x":3.190867,"z":-9.080926,"turn":0.782728,"scale":0.945422,"seed":6073024,"detail":1},
{"piece":"shield","x":17.007145,"z":13.965816,"turn":1.621008,"scale":1.414329,"seed":4026741,"detail":0},
{"piece":"rush","x":10.32492,"z":-13.785608,"turn":3.349695,"scale":1.778522,"seed":3648934,"detail":0},
{"piece":"fern","x":-0.352883,"z":9.480404,"turn":4.975232,"scale":1.922514,"seed":2491785,"detail":1},
{"piece":"shield","x":4.16416,"z":-11.438067,"turn":3.768982,"scale":0.957973,"seed":3615112,"detail":0},
{"piece":"velvet","x":-10.508416,"z":10.905216,"turn":3.946083,"scale":1.259222,"seed":2691208,"detail":0},
{"piece":"grass","x":8.888132,"z":-1.235449,"turn":5.376393,"scale":1.481593,"seed":1483915,"detail":1},
{"piece":"shield","x":15.107285,"z":3.998687,"turn":1.668854,"scale":1.833825,"seed":3668793,"detail":0},
{"piece":"bracken","x":-9.986396,"z":15.873231,"turn":4.369054,"scale":1.286594,"seed":5612688,"detail":0},
{"piece":"grass","x":8.820046,"z":-13.298713,"turn":5.39247,"scale":2.210503,"seed":4503062,"detail":0},
{"piece":"velvet","x":-0.224789,"z":14.206222,"turn":3.361699,"scale":0.989788,"seed":4088163,"detail":0},
{"piece":"velvet","x":10.145046,"z":-11.907623,"turn":1.581522,"scale":1.294307,"seed":7267845,"detail":0},
{"piece":"berry","x":-2.050189,"z":13.123568,"turn":5.523934,"scale":2.197149,"seed":290888,"detail":0},
{"piece":"shield","x":10.010115,"z":-16.044961,"turn":1.586299,"scale":1.694813,"seed":269437,"detail":0},
{"piece":"shield","x":-16.463306,"z":8.043493,"turn":4.324951,"scale":1.533814,"seed":8169703,"detail":0},
{"piece":"berry","x":-16.884888,"z":-7.914281,"turn":4.85872,"scale":2.142263,"seed":5090387,"detail":0},
{"piece":"bracken","x":-8.329341,"z":13.362316,"turn":4.756834,"scale":2.227673,"seed":5595598,"detail":0},
{"piece":"berry","x":-15.977445,"z":-18.213864,"turn":5.829903,"scale":2.163224,"seed":3857825,"detail":0},
{"piece":"grass","x":15.474076,"z":-17.170568,"turn":0.863636,"scale":1.973384,"seed":7946891,"detail":0},
{"piece":"bracken","x":-0.094123,"z":-7.150677,"turn":4.599143,"scale":1.025649,"seed":3677810,"detail":1},
{"piece":"sapling","x":-0.074524,"z":-8.309424,"turn":5.046528,"scale":1.909506,"seed":392169,"detail":1},
{"piece":"grass","x":14.637889,"z":10.877823,"turn":6.090069,"scale":1.705529,"seed":6989670,"detail":0},
{"piece":"berry","x":14.344792,"z":6.970969,"turn":6.111369,"scale":1.847015,"seed":4254364,"detail":0},
{"piece":"grass","x":-13.612286,"z":-12.162583,"turn":1.845003,"scale":1.104524,"seed":392117,"detail":0},
{"piece":"rush","x":-6.528607,"z":18.079472,"turn":3.196493,"scale":1.824857,"seed":8298170,"detail":0},
{"piece":"bracken","x":-9.25391,"z":-3.869689,"turn":5.343158,"scale":1.916215,"seed":8159691,"detail":0},
{"piece":"fern","x":-1.298501,"z":-8.870796,"turn":0.683791,"scale":2.098887,"seed":3373417,"detail":1},
{"piece":"fern","x":15.863191,"z":-11.172403,"turn":3.903618,"scale":1.414899,"seed":8752615,"detail":0},
{"piece":"shield","x":-10.339971,"z":-8.980575,"turn":1.901584,"scale":1.448835,"seed":1849175,"detail":0},
{"piece":"shield","x":-12.805024,"z":-12.821712,"turn":1.18314,"scale":2.233772,"seed":1479573,"detail":0},
{"piece":"boulder","x":-15.939603,"z":5.437189,"turn":3.323349,"scale":1.662459,"seed":480408,"detail":0},
{"piece":"berry","x":-18.416612,"z":-13.39316,"turn":5.464828,"scale":1.88399,"seed":8319021,"detail":0},
{"piece":"bracken","x":-9.649045,"z":-12.276078,"turn":3.155886,"scale":1.156746,"seed":2347859,"detail":0},
{"piece":"boulder","x":-1.186562,"z":-16.544774,"turn":3.947071,"scale":1.984491,"seed":8719140,"detail":0},
{"piece":"fern","x":-11.329147,"z":-12.664821,"turn":6.200505,"scale":1.540114,"seed":7305925,"detail":0},
{"piece":"grass","x":13.166441,"z":-15.315226,"turn":2.988962,"scale":1.50356,"seed":3776305,"detail":0},
{"piece":"berry","x":16.066472,"z":12.097438,"turn":0.914375,"scale":1.399725,"seed":7032929,"detail":0},
{"piece":"sapling","x":-8.158392,"z":14.988699,"turn":4.433855,"scale":1.065512,"seed":4415140,"detail":0},
{"piece":"boulder","x":10.086663,"z":-4.665053,"turn":2.299018,"scale":2.163944,"seed":3081083,"detail":0},
{"piece":"berry","x":11.394369,"z":14.580142,"turn":0.619439,"scale":1.692931,"seed":3823144,"detail":0},
{"piece":"boulder","x":11.092262,"z":7.496599,"turn":0.881266,"scale":1.46757,"seed":4131199,"detail":0},
{"piece":"bracken","x":13.658214,"z":-12.298154,"turn":4.214062,"scale":1.283078,"seed":8462719,"detail":0},
{"piece":"grass","x":-8.999443,"z":-11.589137,"turn":3.358019,"scale":1.68041,"seed":2329691,"detail":0},
{"piece":"rush","x":3.567434,"z":-10.309111,"turn":0.703628,"scale":1.056688,"seed":3281608,"detail":0},
{"piece":"fern","x":-2.11316,"z":-16.881198,"turn":4.320464,"scale":2.093614,"seed":354597,"detail":0},
{"piece":"grass","x":3.52648,"z":-8.917305,"turn":0.983947,"scale":1.497441,"seed":855251,"detail":1},
{"piece":"velvet","x":-16.158673,"z":-4.73973,"turn":4.204215,"scale":2.250721,"seed":5618898,"detail":0},
{"piece":"velvet","x":-9.982561,"z":17.412939,"turn":3.711185,"scale":1.595979,"seed":3716781,"detail":0},
{"piece":"velvet","x":-15.538395,"z":-6.637125,"turn":0.727956,"scale":1.268701,"seed":6887587,"detail":0},
{"piece":"sapling","x":-7.819203,"z":-13.304476,"turn":5.28926,"scale":2.275648,"seed":6556995,"detail":0},
{"piece":"berry","x":-2.009837,"z":7.378551,"turn":2.117976,"scale":1.814044,"seed":5993145,"detail":1},
{"piece":"shield","x":-1.233097,"z":-10.789865,"turn":4.014236,"scale":2.103179,"seed":2467312,"detail":0},
{"piece":"berry","x":18.271286,"z":-15.789634,"turn":1.60246,"scale":1.013423,"seed":4599123,"detail":0},
{"piece":"velvet","x":-9.492143,"z":-18.280924,"turn":4.736749,"scale":0.944402,"seed":2992325,"detail":0},
{"piece":"velvet","x":-15.89658,"z":-11.490082,"turn":1.454727,"scale":2.053215,"seed":114046,"detail":0},
{"piece":"boulder","x":-0.091837,"z":13.792351,"turn":2.371042,"scale":2.262701,"seed":2623755,"detail":0},
{"piece":"sapling","x":17.503124,"z":-11.136922,"turn":6.020197,"scale":1.397084,"seed":952187,"detail":0},
{"piece":"sapling","x":11.73602,"z":-10.446769,"turn":2.793044,"scale":1.911983,"seed":8797143,"detail":0},
{"piece":"velvet","x":-5.724138,"z":9.351658,"turn":2.60309,"scale":2.177857,"seed":3754740,"detail":0},
{"piece":"velvet","x":-5.432186,"z":10.850502,"turn":2.482815,"scale":1.43467,"seed":2795132,"detail":0},
{"piece":"boulder","x":17.080601,"z":14.583179,"turn":2.289014,"scale":1.164304,"seed":4158440,"detail":0},
{"piece":"sapling","x":8.245375,"z":-10.769887,"turn":0.276144,"scale":1.687669,"seed":870089,"detail":0},
{"piece":"berry","x":-6.933668,"z":6.805946,"turn":2.995165,"scale":1.709132,"seed":5349835,"detail":1},
{"piece":"sapling","x":-14.439438,"z":-8.731368,"turn":1.343075,"scale":1.416013,"seed":4853709,"detail":0},
{"piece":"bracken","x":8.423713,"z":-15.415152,"turn":0.103513,"scale":2.177275,"seed":3586564,"detail":0},
{"piece":"bracken","x":-2.255917,"z":-7.4736,"turn":3.686268,"scale":1.26329,"seed":4639626,"detail":1},
{"piece":"bracken","x":18.260866,"z":-17.006632,"turn":5.415019,"scale":1.705407,"seed":1939726,"detail":0},
{"piece":"boulder","x":16.288934,"z":1.86309,"turn":1.673088,"scale":1.295779,"seed":2936585,"detail":0},
{"piece":"sapling","x":16.562952,"z":6.291187,"turn":2.544776,"scale":2.068366,"seed":4718312,"detail":0},
{"piece":"berry","x":6.845952,"z":12.403227,"turn":0.510145,"scale":0.9551,"seed":1268583,"detail":0},
{"piece":"bracken","x":10.111924,"z":-15.839468,"turn":2.820761,"scale":2.232564,"seed":6118364,"detail":0},
{"piece":"berry","x":14.009346,"z":1.179579,"turn":4.723271,"scale":2.061656,"seed":4893352,"detail":0},
{"piece":"velvet","x":-18.057573,"z":-15.992393,"turn":3.288218,"scale":1.451958,"seed":4426712,"detail":0},
{"piece":"shield","x":10.032535,"z":-6.015751,"turn":1.479131,"scale":1.48015,"seed":5647309,"detail":0},
{"piece":"fern","x":1.006816,"z":-6.518044,"turn":5.971686,"scale":1.821758,"seed":8777361,"detail":1},
{"piece":"boulder","x":5.953072,"z":-2.234794,"turn":3.021057,"scale":1.791713,"seed":7338884,"detail":0},
{"piece":"grass","x":-17.959982,"z":8.762608,"turn":1.723978,"scale":1.299535,"seed":6742120,"detail":0},
{"piece":"fern","x":2.865124,"z":-7.04375,"turn":3.126379,"scale":2.030063,"seed":1237185,"detail":1},
{"piece":"berry","x":8.87821,"z":-6.092081,"turn":3.233549,"scale":1.453631,"seed":8826625,"detail":0},
{"piece":"grass","x":5.655135,"z":-3.964414,"turn":3.796516,"scale":0.944551,"seed":264957,"detail":1},
{"piece":"velvet","x":12.782312,"z":11.680076,"turn":0.042976,"scale":0.988109,"seed":6393920,"detail":0},
{"piece":"velvet","x":-14.31122,"z":-11.56535,"turn":3.585531,"scale":1.876588,"seed":1457343,"detail":0},
{"piece":"sapling","x":11.933768,"z":-18.283043,"turn":0.889308,"scale":1.992231,"seed":4518621,"detail":0},
{"piece":"rush","x":11.219762,"z":-11.085435,"turn":4.641616,"scale":1.866872,"seed":8811858,"detail":0},
{"piece":"fern","x":-16.230058,"z":-3.20442,"turn":0.11825,"scale":1.483905,"seed":2043068,"detail":0},
{"piece":"rush","x":0.62091,"z":6.024112,"turn":5.696899,"scale":1.219752,"seed":3542085,"detail":1},
{"piece":"fern","x":-16.419959,"z":-1.009079,"turn":5.392141,"scale":1.144235,"seed":4899481,"detail":0},
{"piece":"fern","x":-6.35422,"z":-16.569915,"turn":2.53957,"scale":1.741878,"seed":5860827,"detail":0},
{"piece":"bracken","x":17.857135,"z":-7.563467,"turn":1.106515,"scale":1.736618,"seed":1949819,"detail":0},
{"piece":"rush","x":7.342758,"z":7.439163,"turn":1.897243,"scale":1.168487,"seed":4546393,"detail":0},
{"piece":"rush","x":9.509697,"z":-18.038047,"turn":1.127755,"scale":1.280849,"seed":8577670,"detail":0},
{"piece":"berry","x":10.143712,"z":1.016834,"turn":0.29753,"scale":1.405067,"seed":7931314,"detail":0},
{"piece":"shield","x":-1.950948,"z":-10.134808,"turn":0.279892,"scale":2.036479,"seed":8226409,"detail":0},
{"piece":"bracken","x":-14.245608,"z":11.113191,"turn":5.088718,"scale":1.726937,"seed":2473893,"detail":0},
{"piece":"boulder","x":9.030844,"z":-8.533603,"turn":3.89763,"scale":1.369973,"seed":3967564,"detail":0},
{"piece":"sapling","x":5.120171,"z":-13.929508,"turn":2.458374,"scale":1.825432,"seed":6170732,"detail":0},
{"piece":"shield","x":-9.993054,"z":12.248718,"turn":2.969752,"scale":1.305469,"seed":1535278,"detail":0},
{"piece":"sapling","x":-16.041995,"z":-15.506981,"turn":2.602784,"scale":1.264577,"seed":4916107,"detail":0},
{"piece":"sapling","x":-2.570004,"z":12.266496,"turn":2.846143,"scale":2.012612,"seed":4912535,"detail":0},
{"piece":"sapling","x":-4.732054,"z":6.633351,"turn":5.255739,"scale":1.466075,"seed":5888584,"detail":1},
{"piece":"fern","x":-15.523747,"z":15.47207,"turn":3.857967,"scale":1.707339,"seed":136231,"detail":0},
{"piece":"bracken","x":-5.713313,"z":-14.080302,"turn":1.521695,"scale":2.243542,"seed":7261706,"detail":0},
{"piece":"sapling","x":5.16807,"z":-15.493003,"turn":2.862316,"scale":2.02008,"seed":7005824,"detail":0},
{"piece":"grass","x":6.899349,"z":-10.635675,"turn":0.282891,"scale":1.955099,"seed":5860293,"detail":0},
{"piece":"fern","x":10.60715,"z":16.34683,"turn":4.973988,"scale":1.545628,"seed":5154059,"detail":0},
{"piece":"shield","x":-2.828332,"z":17.241883,"turn":3.025967,"scale":1.13776,"seed":2630723,"detail":0},
{"piece":"rush","x":13.208684,"z":-15.17347,"turn":6.017255,"scale":1.809402,"seed":436226,"detail":0},
{"piece":"grass","x":13.560183,"z":-17.179976,"turn":2.436796,"scale":1.81398,"seed":4189413,"detail":0},
{"piece":"shield","x":17.618951,"z":-15.664408,"turn":5.125357,"scale":0.973859,"seed":3946625,"detail":0},
{"piece":"shield","x":-5.771791,"z":0.601538,"turn":0.911174,"scale":2.255656,"seed":2230571,"detail":1},
{"piece":"bracken","x":-12.211212,"z":10.125573,"turn":1.599381,"scale":0.979159,"seed":1281467,"detail":0},
{"piece":"boulder","x":13.881094,"z":-6.808002,"turn":2.768094,"scale":1.062299,"seed":7699490,"detail":0},
{"piece":"bracken","x":-4.251886,"z":-7.455606,"turn":0.634994,"scale":1.933331,"seed":3508263,"detail":1},
{"piece":"sapling","x":12.477747,"z":12.778462,"turn":1.073573,"scale":1.861351,"seed":3923103,"detail":0},
{"piece":"rush","x":-6.79634,"z":-17.947614,"turn":1.49038,"scale":1.822458,"seed":5494135,"detail":0},
{"piece":"boulder","x":5.351731,"z":-12.374485,"turn":5.022103,"scale":2.265827,"seed":2951342,"detail":0},
{"piece":"velvet","x":13.66814,"z":3.377709,"turn":3.9977,"scale":1.989967,"seed":6450696,"detail":0},
{"piece":"berry","x":-0.576917,"z":-13.642621,"turn":6.055619,"scale":1.823714,"seed":5967308,"detail":0},
{"piece":"rush","x":-15.871903,"z":9.073019,"turn":0.97103,"scale":1.789701,"seed":7587630,"detail":0},
{"piece":"grass","x":-11.002399,"z":13.168542,"turn":1.070394,"scale":1.298072,"seed":8161613,"detail":0},
{"piece":"shield","x":1.731491,"z":-12.208564,"turn":0.638702,"scale":1.914958,"seed":5334441,"detail":0},
{"piece":"berry","x":5.87598,"z":-12.224146,"turn":3.490106,"scale":2.099571,"seed":3463127,"detail":0},
{"piece":"berry","x":0.112664,"z":14.733135,"turn":3.823471,"scale":2.109025,"seed":5362369,"detail":0},
{"piece":"berry","x":-14.603678,"z":-0.916909,"turn":0.126253,"scale":1.043821,"seed":2534771,"detail":0},
{"piece":"bracken","x":2.146833,"z":-7.103515,"turn":0.185571,"scale":1.519831,"seed":2648853,"detail":1},
{"piece":"rush","x":-1.746511,"z":7.74735,"turn":2.821872,"scale":1.937207,"seed":6748088,"detail":1},
{"piece":"fern","x":-2.736798,"z":-14.614094,"turn":2.264928,"scale":1.061826,"seed":7625278,"detail":0},
{"piece":"velvet","x":-16.833895,"z":-3.968241,"turn":5.787962,"scale":1.24738,"seed":626914,"detail":0},
{"piece":"grass","x":6.977621,"z":1.54218,"turn":1.038556,"scale":1.881417,"seed":5957887,"detail":1},
{"piece":"shield","x":13.765024,"z":-16.989272,"turn":4.280375,"scale":1.585453,"seed":3693999,"detail":0},
{"piece":"velvet","x":-17.399017,"z":15.938602,"turn":4.683903,"scale":1.768745,"seed":1594937,"detail":0},
{"piece":"fern","x":14.139876,"z":14.286617,"turn":2.744674,"scale":1.553186,"seed":2086295,"detail":0},
{"piece":"berry","x":-17.910464,"z":-10.02787,"turn":0.704532,"scale":1.198202,"seed":1889471,"detail":0},
{"piece":"bracken","x":9.496833,"z":-17.44307,"turn":1.596647,"scale":1.164823,"seed":6733338,"detail":0},
{"piece":"shield","x":11.943342,"z":10.411243,"turn":5.88044,"scale":1.902285,"seed":1121388,"detail":0},
{"piece":"boulder","x":-11.329366,"z":0.227935,"turn":2.943759,"scale":2.118585,"seed":3824007,"detail":0},
{"piece":"sapling","x":12.180292,"z":-18.33619,"turn":1.648305,"scale":1.526245,"seed":3171873,"detail":0},
{"piece":"shield","x":4.663063,"z":13.22406,"turn":0.524668,"scale":2.240888,"seed":1579613,"detail":0},
{"piece":"berry","x":17.78471,"z":-9.08305,"turn":3.650861,"scale":1.921373,"seed":7548373,"detail":0},
{"piece":"berry","x":-3.717911,"z":-16.458496,"turn":1.573654,"scale":2.168301,"seed":1426572,"detail":0},
{"piece":"fern","x":-18.2232,"z":-18.420822,"turn":2.230606,"scale":1.093131,"seed":7253573,"detail":0},
{"piece":"fern","x":13.973791,"z":10.87995,"turn":2.297537,"scale":1.805041,"seed":472405,"detail":0},
{"piece":"bracken","x":13.150613,"z":-3.001182,"turn":0.294397,"scale":1.935152,"seed":1403557,"detail":0},
{"piece":"fern","x":14.310409,"z":7.054005,"turn":0.139909,"scale":1.268476,"seed":552723,"detail":0},
{"piece":"shield","x":7.756489,"z":4.526325,"turn":1.338813,"scale":2.2613,"seed":1518274,"detail":1},
{"piece":"fern","x":2.461308,"z":-17.627978,"turn":5.17627,"scale":2.049863,"seed":7400555,"detail":0},
{"piece":"rush","x":4.757193,"z":-13.105494,"turn":3.1437,"scale":1.260416,"seed":5153972,"detail":0},
{"piece":"rush","x":7.427866,"z":8.987227,"turn":5.393785,"scale":1.654978,"seed":8760871,"detail":0},
{"piece":"bracken","x":-0.998906,"z":-14.24031,"turn":1.382318,"scale":1.513898,"seed":4404126,"detail":0},
{"piece":"shield","x":-5.851503,"z":7.6903,"turn":1.31058,"scale":1.952939,"seed":8005651,"detail":1},
{"piece":"sapling","x":15.946147,"z":-3.395441,"turn":0.19044,"scale":1.675236,"seed":2973157,"detail":0},
{"piece":"boulder","x":-0.741148,"z":11.178218,"turn":5.171673,"scale":2.218102,"seed":7716499,"detail":0},
{"piece":"fern","x":-12.622261,"z":-9.252744,"turn":0.646424,"scale":2.273122,"seed":480875,"detail":0},
{"piece":"shield","x":-9.590133,"z":2.610263,"turn":6.016495,"scale":1.92828,"seed":471350,"detail":1},
{"piece":"sapling","x":-8.24069,"z":-16.898014,"turn":3.115657,"scale":2.244337,"seed":5278779,"detail":0},
{"piece":"bracken","x":4.192726,"z":-6.65431,"turn":4.594383,"scale":1.278565,"seed":8354563,"detail":1},
{"piece":"velvet","x":-11.442131,"z":-5.263635,"turn":2.165091,"scale":1.760716,"seed":6211921,"detail":0},
{"piece":"sapling","x":-18.09748,"z":9.757469,"turn":4.42016,"scale":1.067527,"seed":5604543,"detail":0},
{"piece":"berry","x":-9.758413,"z":-12.328263,"turn":5.372029,"scale":2.232827,"seed":994480,"detail":0},
{"piece":"bracken","x":-17.043592,"z":-7.24022,"turn":1.111933,"scale":1.218597,"seed":5138926,"detail":0},
{"piece":"grass","x":-9.217497,"z":-17.985112,"turn":3.973574,"scale":1.994912,"seed":6558827,"detail":0},
{"piece":"grass","x":-10.984583,"z":12.051556,"turn":1.260587,"scale":1.096577,"seed":8222383,"detail":0},
{"piece":"sapling","x":13.660193,"z":-4.596554,"turn":3.23731,"scale":1.446725,"seed":6749425,"detail":0},
{"piece":"boulder","x":11.266022,"z":11.011655,"turn":2.054325,"scale":2.251977,"seed":3936990,"detail":0},
{"piece":"shield","x":-6.704148,"z":5.151228,"turn":6.214877,"scale":1.316001,"seed":4701904,"detail":1},
{"piece":"fern","x":-15.801644,"z":4.204016,"turn":4.186738,"scale":1.526515,"seed":7962892,"detail":0},
{"piece":"bracken","x":-6.960447,"z":-12.030612,"turn":0.329338,"scale":1.427965,"seed":1774917,"detail":0},
{"piece":"bracken","x":-16.580616,"z":-1.851181,"turn":2.374909,"scale":1.781565,"seed":7994022,"detail":0},
{"piece":"shield","x":7.130123,"z":-1.243543,"turn":3.867057,"scale":2.031487,"seed":7392630,"detail":1},
{"piece":"grass","x":-6.990927,"z":-18.26645,"turn":6.22185,"scale":1.453125,"seed":14934,"detail":0},
{"piece":"grass","x":7.134485,"z":15.20984,"turn":2.022072,"scale":2.019354,"seed":8767534,"detail":0},
{"piece":"shield","x":-16.016603,"z":2.566968,"turn":4.724856,"scale":1.608492,"seed":5245239,"detail":0},
{"piece":"berry","x":7.332422,"z":-8.794719,"turn":0.622547,"scale":1.396675,"seed":3421496,"detail":0},
{"piece":"fern","x":15.265874,"z":12.984432,"turn":5.545522,"scale":2.221493,"seed":4372910,"detail":0},
{"piece":"velvet","x":16.355727,"z":3.501214,"turn":1.93012,"scale":2.07158,"seed":5410524,"detail":0},
{"piece":"rush","x":16.643349,"z":4.250555,"turn":6.094725,"scale":1.863037,"seed":7058945,"detail":0},
{"piece":"bracken","x":4.61875,"z":-16.989225,"turn":5.925394,"scale":2.270776,"seed":6962858,"detail":0},
{"piece":"velvet","x":4.348947,"z":10.709142,"turn":1.026568,"scale":1.264075,"seed":2769460,"detail":0},
{"piece":"rush","x":-12.519146,"z":12.846207,"turn":2.419164,"scale":1.942314,"seed":2363913,"detail":0},
{"piece":"fern","x":-17.489145,"z":-5.937195,"turn":4.677894,"scale":1.540879,"seed":4684069,"detail":0},
{"piece":"velvet","x":7.780772,"z":-12.955048,"turn":0.508951,"scale":1.857005,"seed":8075505,"detail":0},
{"piece":"berry","x":5.684174,"z":-3.924755,"turn":2.081641,"scale":2.024186,"seed":5334958,"detail":1},
{"piece":"berry","x":-8.027848,"z":4.162609,"turn":2.666012,"scale":1.700639,"seed":1077418,"detail":1},
{"piece":"velvet","x":15.562539,"z":-16.415416,"turn":0.673235,"scale":2.059025,"seed":5200107,"detail":0},
{"piece":"berry","x":-8.690753,"z":10.685726,"turn":0.840329,"scale":1.159447,"seed":4792496,"detail":0},
{"piece":"bracken","x":4.988272,"z":18.232027,"turn":2.321617,"scale":1.559715,"seed":580836,"detail":0},
{"piece":"rush","x":7.625881,"z":7.774022,"turn":2.213411,"scale":1.850236,"seed":7676512,"detail":0},
{"piece":"shield","x":-10.336783,"z":-3.894065,"turn":2.921552,"scale":1.257286,"seed":3758377,"detail":0},
{"piece":"grass","x":-8.183701,"z":-17.297311,"turn":5.040475,"scale":1.872623,"seed":5445267,"detail":0},
{"piece":"grass","x":-11.232901,"z":-4.020748,"turn":0.442569,"scale":1.897536,"seed":4481132,"detail":0},
{"piece":"sapling","x":-9.651223,"z":-5.599259,"turn":0.165224,"scale":1.374727,"seed":4937034,"detail":0},
{"piece":"grass","x":16.833878,"z":11.451281,"turn":1.040951,"scale":2.059463,"seed":4942620,"detail":0},
{"piece":"rush","x":-6.272215,"z":-2.047406,"turn":2.875885,"scale":1.212871,"seed":3196053,"detail":1},
{"piece":"berry","x":-11.508636,"z":16.832749,"turn":3.848583,"scale":1.843385,"seed":8379936,"detail":0},
{"piece":"sapling","x":-5.660075,"z":-15.059296,"turn":1.687154,"scale":1.56079,"seed":2266096,"detail":0},
{"piece":"boulder","x":13.927282,"z":-17.531684,"turn":2.806867,"scale":1.303707,"seed":2007785,"detail":0},
{"piece":"velvet","x":17.859651,"z":0.461348,"turn":0.694384,"scale":1.748183,"seed":8905552,"detail":0},
{"piece":"rush","x":-16.908161,"z":-4.343076,"turn":2.644364,"scale":1.974837,"seed":2498570,"detail":0},
{"piece":"rush","x":-1.900539,"z":-9.880348,"turn":5.204136,"scale":1.686771,"seed":6737062,"detail":0},
{"piece":"grass","x":10.946332,"z":15.724363,"turn":4.909246,"scale":1.416384,"seed":5449431,"detail":0},
{"piece":"rush","x":-0.727527,"z":18.41036,"turn":4.32397,"scale":1.409229,"seed":49079,"detail":0},
{"piece":"berry","x":-1.058391,"z":-8.721254,"turn":1.760772,"scale":2.071449,"seed":3625052,"detail":1},
{"piece":"rush","x":9.214824,"z":-12.104602,"turn":5.91213,"scale":2.035022,"seed":3374980,"detail":0},
{"piece":"shield","x":-7.280055,"z":-14.49337,"turn":2.797987,"scale":1.127154,"seed":4174756,"detail":0},
{"piece":"grass","x":8.021179,"z":0.249149,"turn":1.601962,"scale":1.403058,"seed":2178801,"detail":1},
{"piece":"shield","x":-11.432169,"z":-15.149894,"turn":2.96567,"scale":1.993677,"seed":5223370,"detail":0},
{"piece":"velvet","x":-9.904608,"z":-2.051695,"turn":2.670849,"scale":1.08904,"seed":729104,"detail":0},
{"piece":"bracken","x":-12.817744,"z":6.185451,"turn":4.530239,"scale":1.879012,"seed":3069133,"detail":0},
{"piece":"boulder","x":-15.502896,"z":2.964173,"turn":3.160874,"scale":1.251049,"seed":2851160,"detail":0},
{"piece":"boulder","x":-8.756545,"z":10.643101,"turn":5.288047,"scale":2.262871,"seed":8291927,"detail":0},
{"piece":"bracken","x":-10.530542,"z":4.774242,"turn":6.136024,"scale":2.220527,"seed":2979371,"detail":0},
{"piece":"shield","x":-16.768343,"z":-10.653049,"turn":3.218146,"scale":2.187564,"seed":6456504,"detail":0},
{"piece":"grass","x":-14.915338,"z":-16.71554,"turn":3.548746,"scale":1.743093,"seed":5118695,"detail":0},
{"piece":"velvet","x":-6.467357,"z":-5.355678,"turn":6.134743,"scale":1.729876,"seed":1040288,"detail":1},
{"piece":"shield","x":17.434133,"z":-16.76629,"turn":2.21738,"scale":2.244406,"seed":3425849,"detail":0},
{"piece":"shield","x":14.149482,"z":12.030722,"turn":2.466059,"scale":1.519697,"seed":8532228,"detail":0},
{"piece":"rush","x":4.319769,"z":-6.93561,"turn":2.545276,"scale":1.09301,"seed":7449810,"detail":1},
{"piece":"grass","x":0.201079,"z":-8.312182,"turn":0.373243,"scale":2.269537,"seed":7238735,"detail":1},
{"piece":"shield","x":-16.998587,"z":2.334004,"turn":5.133311,"scale":2.132348,"seed":1478976,"detail":0},
{"piece":"rush","x":7.135705,"z":-11.392616,"turn":3.142947,"scale":2.22631,"seed":2524219,"detail":0},
{"piece":"velvet","x":7.94728,"z":-10.948425,"turn":2.328672,"scale":1.824431,"seed":7431155,"detail":0},
{"piece":"bracken","x":-2.067327,"z":-6.639021,"turn":4.586227,"scale":1.369364,"seed":7095883,"detail":1},
{"piece":"velvet","x":-6.871988,"z":-7.207044,"turn":2.726047,"scale":1.558207,"seed":839756,"detail":1},
{"piece":"velvet","x":11.925766,"z":-4.178887,"turn":4.058927,"scale":1.253342,"seed":3301862,"detail":0},
{"piece":"bracken","x":11.862765,"z":-8.018007,"turn":3.064617,"scale":1.109539,"seed":2881236,"detail":0},
{"piece":"shield","x":-6.101358,"z":-5.214397,"turn":0.873716,"scale":1.791417,"seed":843679,"detail":1},
{"piece":"velvet","x":6.188956,"z":6.181357,"turn":1.282563,"scale":1.143167,"seed":602148,"detail":1},
{"piece":"grass","x":17.960882,"z":13.391408,"turn":2.474531,"scale":1.040831,"seed":7828398,"detail":0},
{"piece":"bracken","x":5.238943,"z":8.927117,"turn":4.237247,"scale":2.151835,"seed":270537,"detail":0},
{"piece":"velvet","x":-5.28322,"z":-13.356505,"turn":2.483854,"scale":1.73687,"seed":5226294,"detail":0},
{"piece":"velvet","x":12.458991,"z":-2.987095,"turn":3.006226,"scale":1.340292,"seed":4333852,"detail":0},
{"piece":"grass","x":3.289727,"z":12.152709,"turn":3.923731,"scale":1.973495,"seed":1215224,"detail":0},
{"piece":"boulder","x":-17.919298,"z":3.809105,"turn":3.54359,"scale":1.166902,"seed":5209668,"detail":0},
{"piece":"bracken","x":4.236435,"z":15.066331,"turn":1.2188,"scale":1.188083,"seed":7155219,"detail":0},
{"piece":"rush","x":16.470747,"z":-6.818373,"turn":4.940018,"scale":1.834253,"seed":3117376,"detail":0},
{"piece":"grass","x":14.933121,"z":16.268319,"turn":6.283102,"scale":1.712752,"seed":1880927,"detail":0},
{"piece":"grass","x":12.355366,"z":-0.797714,"turn":3.737509,"scale":1.555492,"seed":4642171,"detail":0},
{"piece":"boulder","x":17.865421,"z":-13.30734,"turn":4.972092,"scale":1.162385,"seed":3259065,"detail":0},
{"piece":"fern","x":-15.679056,"z":-5.199182,"turn":0.393684,"scale":1.840519,"seed":1809162,"detail":0},
{"piece":"rush","x":-10.222034,"z":-11.115184,"turn":0.704573,"scale":1.831195,"seed":2241923,"detail":0},
{"piece":"bracken","x":-6.123491,"z":0.354343,"turn":4.876384,"scale":1.94888,"seed":4570097,"detail":1},
{"piece":"berry","x":-8.381187,"z":-16.967796,"turn":0.126853,"scale":1.121519,"seed":2403989,"detail":0},
{"piece":"bracken","x":-14.782122,"z":-15.441522,"turn":2.34523,"scale":2.081847,"seed":7003118,"detail":0},
{"piece":"grass","x":12.019459,"z":9.442405,"turn":2.378209,"scale":1.994116,"seed":1577759,"detail":0},
{"piece":"boulder","x":-7.142851,"z":3.774956,"turn":5.019085,"scale":2.125496,"seed":4082244,"detail":0},
{"piece":"rush","x":12.037116,"z":8.003028,"turn":4.093097,"scale":1.488348,"seed":8892384,"detail":0},
{"piece":"shield","x":-6.527032,"z":17.331013,"turn":3.563272,"scale":1.814568,"seed":122086,"detail":0},
{"piece":"sapling","x":-5.781498,"z":-9.201231,"turn":0.539202,"scale":2.089752,"seed":2197030,"detail":0},
{"piece":"shield","x":17.20247,"z":1.862799,"turn":5.7396,"scale":1.826542,"seed":2323115,"detail":0},
{"piece":"bracken","x":17.013417,"z":12.636472,"turn":2.229005,"scale":2.284287,"seed":7784017,"detail":0},
{"piece":"velvet","x":16.0233,"z":-10.181821,"turn":2.476371,"scale":1.394536,"seed":1062001,"detail":0},
{"piece":"velvet","x":14.914028,"z":0.85478,"turn":3.125902,"scale":1.079411,"seed":3459146,"detail":0},
{"piece":"shield","x":-10.840154,"z":-6.290342,"turn":1.992645,"scale":1.570393,"seed":4251179,"detail":0},
{"piece":"boulder","x":8.908312,"z":5.691697,"turn":4.563259,"scale":2.193247,"seed":1228307,"detail":0},
{"piece":"berry","x":12.231724,"z":-6.75243,"turn":2.08728,"scale":2.040286,"seed":8383534,"detail":0},
{"piece":"rush","x":8.06467,"z":0.573464,"turn":2.027591,"scale":1.74518,"seed":7229036,"detail":1},
{"piece":"boulder","x":15.024857,"z":12.419272,"turn":1.62703,"scale":2.107795,"seed":8674639,"detail":0},
{"piece":"berry","x":-16.183908,"z":6.510842,"turn":1.809507,"scale":1.167048,"seed":548896,"detail":0},
{"piece":"grass","x":-16.403944,"z":-9.288195,"turn":3.971863,"scale":1.672366,"seed":4758291,"detail":0},
{"piece":"berry","x":1.67054,"z":-13.642038,"turn":4.804186,"scale":1.002248,"seed":7927430,"detail":0},
{"piece":"bracken","x":-16.484888,"z":-11.970053,"turn":2.348443,"scale":1.233774,"seed":6433901,"detail":0},
{"piece":"rush","x":15.956261,"z":3.825466,"turn":0.26573,"scale":1.302622,"seed":2280393,"detail":0},
{"piece":"bracken","x":3.48323,"z":-5.498044,"turn":1.868128,"scale":1.446981,"seed":4262913,"detail":1},
{"piece":"boulder","x":9.509297,"z":3.90266,"turn":4.512589,"scale":1.044147,"seed":4156277,"detail":0},
{"piece":"sapling","x":-4.377843,"z":5.301518,"turn":2.339219,"scale":1.88463,"seed":1035440,"detail":1},
{"piece":"berry","x":2.007597,"z":9.360059,"turn":0.521817,"scale":1.736729,"seed":8302681,"detail":1},
{"piece":"grass","x":18.296001,"z":-9.152538,"turn":1.492647,"scale":1.947114,"seed":6214148,"detail":0},
{"piece":"bracken","x":-10.529779,"z":6.04351,"turn":0.726127,"scale":1.827699,"seed":6396140,"detail":0},
{"piece":"rush","x":-9.333281,"z":-12.878716,"turn":2.898963,"scale":2.010018,"seed":1275015,"detail":0},
{"piece":"berry","x":-2.03375,"z":-13.965522,"turn":1.966368,"scale":1.247479,"seed":2488675,"detail":0},
{"piece":"boulder","x":8.004718,"z":7.851458,"turn":1.317895,"scale":1.497146,"seed":3133491,"detail":0},
{"piece":"boulder","x":14.771969,"z":-8.901071,"turn":1.393467,"scale":1.907745,"seed":1062019,"detail":0},
{"piece":"bracken","x":-5.585934,"z":15.156083,"turn":1.543797,"scale":2.270426,"seed":7657287,"detail":0},
{"piece":"fern","x":-15.345472,"z":-4.786985,"turn":2.953132,"scale":2.032103,"seed":4462900,"detail":0},
{"piece":"bracken","x":15.337115,"z":4.649526,"turn":1.75975,"scale":2.270079,"seed":2737966,"detail":0},
{"piece":"berry","x":11.441146,"z":15.161815,"turn":2.839036,"scale":1.44149,"seed":8958852,"detail":0},
{"piece":"velvet","x":16.036511,"z":17.841861,"turn":5.957115,"scale":1.979201,"seed":2001128,"detail":0},
{"piece":"sapling","x":-6.744832,"z":-2.736148,"turn":1.294627,"scale":1.599256,"seed":2859610,"detail":1},
{"piece":"fern","x":-12.865225,"z":-3.526626,"turn":2.962922,"scale":1.835215,"seed":193239,"detail":0},
{"piece":"shield","x":-8.774897,"z":-4.850214,"turn":2.91106,"scale":2.078565,"seed":8366439,"detail":0},
{"piece":"shield","x":-17.311234,"z":1.607809,"turn":3.127518,"scale":1.985559,"seed":7836792,"detail":0},
{"piece":"boulder","x":-8.634644,"z":7.212983,"turn":2.00533,"scale":1.132829,"seed":2468583,"detail":0},
{"piece":"boulder","x":-9.444557,"z":-13.729291,"turn":6.123813,"scale":1.518298,"seed":4730872,"detail":0},
{"piece":"berry","x":15.247867,"z":-8.349402,"turn":1.475301,"scale":1.906281,"seed":5065011,"detail":0},
{"piece":"shield","x":-15.644834,"z":12.541377,"turn":4.954823,"scale":1.092512,"seed":1374182,"detail":0},
{"piece":"berry","x":16.237164,"z":-7.098635,"turn":1.177965,"scale":1.417891,"seed":540510,"detail":0},
{"piece":"shield","x":-5.073082,"z":-10.515538,"turn":0.444088,"scale":1.459783,"seed":2282139,"detail":0},
{"piece":"bracken","x":5.322957,"z":-5.121595,"turn":1.294044,"scale":2.179987,"seed":2064040,"detail":1},
{"piece":"berry","x":-13.834541,"z":2.894607,"turn":4.511565,"scale":2.1139,"seed":976620,"detail":0},
{"piece":"grass","x":10.186647,"z":6.290291,"turn":4.267546,"scale":1.47586,"seed":1573543,"detail":0},
{"piece":"sapling","x":-3.043182,"z":-15.139037,"turn":3.732568,"scale":1.519919,"seed":5694182,"detail":0},
{"piece":"boulder","x":-4.523435,"z":12.256449,"turn":1.06522,"scale":1.689548,"seed":4807871,"detail":0},
{"piece":"berry","x":-13.32762,"z":10.826177,"turn":4.512364,"scale":1.019258,"seed":6030780,"detail":0},
{"piece":"rush","x":9.16106,"z":-1.761536,"turn":5.851246,"scale":1.065649,"seed":3706737,"detail":1},
{"piece":"shield","x":-5.696406,"z":-13.520992,"turn":3.440054,"scale":1.808914,"seed":5687045,"detail":0},
{"piece":"velvet","x":-3.329949,"z":-12.794021,"turn":4.927977,"scale":1.875139,"seed":8603711,"detail":0},
{"piece":"berry","x":8.36206,"z":-11.925596,"turn":5.306713,"scale":0.971462,"seed":4016585,"detail":0},
{"piece":"velvet","x":-6.030713,"z":-11.033428,"turn":0.435557,"scale":1.902383,"seed":7351355,"detail":0},
{"piece":"grass","x":6.346196,"z":-6.322752,"turn":2.718285,"scale":2.148602,"seed":4088512,"detail":1},
{"piece":"grass","x":-6.565025,"z":0.055734,"turn":0.081526,"scale":2.105617,"seed":8822071,"detail":1},
{"piece":"rush","x":10.044119,"z":-11.790041,"turn":1.901534,"scale":2.08018,"seed":114241,"detail":0},
{"piece":"berry","x":-12.765178,"z":-18.248859,"turn":0.685804,"scale":1.566477,"seed":2838605,"detail":0},
{"piece":"grass","x":12.583378,"z":-17.18841,"turn":5.802019,"scale":1.550603,"seed":2355386,"detail":0},
{"piece":"grass","x":-6.740876,"z":9.811878,"turn":1.097724,"scale":0.95628,"seed":3682950,"detail":0},
{"piece":"sapling","x":-6.037589,"z":2.647971,"turn":1.990736,"scale":1.32927,"seed":7470726,"detail":1},
{"piece":"grass","x":-6.53803,"z":-1.032061,"turn":1.932623,"scale":1.076841,"seed":5724715,"detail":1},
{"piece":"berry","x":4.442437,"z":-9.203463,"turn":4.983784,"scale":2.061734,"seed":1186086,"detail":0},
{"piece":"boulder","x":-16.335092,"z":18.143323,"turn":3.858527,"scale":1.47091,"seed":6484809,"detail":0},
{"piece":"fern","x":3.1726,"z":-11.154309,"turn":3.63035,"scale":2.006768,"seed":2467683,"detail":0},
{"piece":"velvet","x":9.300207,"z":-5.371099,"turn":6.243072,"scale":1.485794,"seed":117664,"detail":0},
{"piece":"bracken","x":10.056521,"z":16.54956,"turn":4.995781,"scale":2.054923,"seed":4272888,"detail":0},
{"piece":"boulder","x":-3.730077,"z":-10.520898,"turn":5.758922,"scale":2.288196,"seed":8320817,"detail":0},
{"piece":"fern","x":-13.060123,"z":-1.138112,"turn":2.874621,"scale":1.579819,"seed":553571,"detail":0},
{"piece":"velvet","x":-4.577092,"z":7.803844,"turn":4.592127,"scale":1.324335,"seed":2876364,"detail":1},
{"piece":"shield","x":-16.926514,"z":9.832151,"turn":3.009816,"scale":1.374953,"seed":5651603,"detail":0},
{"piece":"bracken","x":9.619398,"z":12.476365,"turn":1.833852,"scale":1.382238,"seed":3823337,"detail":0},
{"piece":"rush","x":11.784141,"z":9.403003,"turn":0.528616,"scale":1.515436,"seed":3672707,"detail":0},
{"piece":"fern","x":-8.052415,"z":3.329845,"turn":2.450919,"scale":2.196948,"seed":5786093,"detail":1},
{"piece":"velvet","x":-7.729052,"z":11.359008,"turn":1.85094,"scale":1.094224,"seed":1301352,"detail":0},
{"piece":"grass","x":10.029104,"z":-8.472068,"turn":5.607196,"scale":1.270895,"seed":4068554,"detail":0},
{"piece":"berry","x":-12.046809,"z":8.94794,"turn":2.515863,"scale":1.888088,"seed":2452243,"detail":0},
{"piece":"rush","x":-18.378213,"z":-11.042446,"turn":3.514798,"scale":2.108669,"seed":4726656,"detail":0},
{"piece":"boulder","x":-17.568251,"z":12.298728,"turn":2.761887,"scale":1.947703,"seed":840469,"detail":0},
{"piece":"boulder","x":-4.005276,"z":-18.499021,"turn":3.346696,"scale":1.419427,"seed":152712,"detail":0},
{"piece":"fern","x":-18.013111,"z":-7.951834,"turn":4.889357,"scale":1.494335,"seed":5909092,"detail":0},
{"piece":"berry","x":-13.17484,"z":11.713139,"turn":4.808375,"scale":1.548482,"seed":2770877,"detail":0},
{"piece":"shield","x":17.017774,"z":-14.032844,"turn":0.369533,"scale":2.256537,"seed":8895331,"detail":0},
{"piece":"fern","x":13.146597,"z":13.986269,"turn":5.870503,"scale":1.708371,"seed":6221327,"detail":0},
{"piece":"boulder","x":7.046241,"z":18.382934,"turn":5.674182,"scale":1.138406,"seed":698940,"detail":0},
{"piece":"rush","x":6.8426,"z":6.295384,"turn":1.843184,"scale":1.985188,"seed":4325237,"detail":1},
{"piece":"sapling","x":-16.571349,"z":13.271941,"turn":4.549351,"scale":1.965082,"seed":6143792,"detail":0},
{"piece":"fern","x":-6.609042,"z":-14.982131,"turn":1.043918,"scale":1.972198,"seed":5544628,"detail":0},
{"piece":"shield","x":-3.769626,"z":-15.630657,"turn":6.247386,"scale":1.170522,"seed":6716355,"detail":0},
{"piece":"velvet","x":16.347983,"z":4.437704,"turn":4.012412,"scale":2.129529,"seed":2696274,"detail":0},
{"piece":"bracken","x":14.9496,"z":-17.477268,"turn":4.58766,"scale":1.18287,"seed":7774810,"detail":0},
{"piece":"bracken","x":6.16548,"z":-3.696885,"turn":2.208944,"scale":1.399974,"seed":796014,"detail":1},
{"piece":"bracken","x":6.242356,"z":13.642412,"turn":5.654526,"scale":1.801264,"seed":1525445,"detail":0},
{"piece":"shield","x":18.020371,"z":-13.923017,"turn":0.958549,"scale":1.974779,"seed":7278366,"detail":0},
{"piece":"berry","x":2.491267,"z":-11.950102,"turn":2.342127,"scale":1.551796,"seed":7395929,"detail":0},
{"piece":"fern","x":-10.75949,"z":4.828332,"turn":0.985391,"scale":1.045755,"seed":1848647,"detail":0},
{"piece":"shield","x":6.301199,"z":12.803076,"turn":2.93593,"scale":1.581379,"seed":6126110,"detail":0},
{"piece":"fern","x":18.415193,"z":10.003382,"turn":2.970543,"scale":1.660465,"seed":492745,"detail":0},
{"piece":"boulder","x":11.099492,"z":0.123493,"turn":2.415861,"scale":1.869568,"seed":13608,"detail":0},
{"piece":"shield","x":-15.69997,"z":-11.594889,"turn":3.876298,"scale":1.901307,"seed":2883853,"detail":0},
{"piece":"velvet","x":15.718942,"z":-10.97429,"turn":5.577297,"scale":1.802926,"seed":277695,"detail":0},
{"piece":"grass","x":-12.942678,"z":17.198377,"turn":4.007372,"scale":1.680339,"seed":7916956,"detail":0},
{"piece":"shield","x":3.709086,"z":-15.280644,"turn":1.825313,"scale":1.916715,"seed":5610498,"detail":0},
{"piece":"fern","x":12.095215,"z":-14.8998,"turn":3.702504,"scale":1.357842,"seed":3741091,"detail":0},
{"piece":"sapling","x":-9.342307,"z":15.476391,"turn":2.561379,"scale":1.961467,"seed":5519591,"detail":0},
{"piece":"boulder","x":6.640055,"z":-0.72163,"turn":0.741859,"scale":1.852189,"seed":7143623,"detail":0},
{"piece":"grass","x":12.163641,"z":-4.783003,"turn":1.126787,"scale":1.222957,"seed":6139502,"detail":0},
{"piece":"fern","x":-13.703632,"z":6.025545,"turn":4.367535,"scale":1.264975,"seed":1028091,"detail":0},
{"piece":"velvet","x":-12.124757,"z":5.586566,"turn":5.831646,"scale":1.17203,"seed":1231100,"detail":0},
{"piece":"berry","x":-14.631522,"z":-6.742473,"turn":1.39354,"scale":2.063226,"seed":7229159,"detail":0},
{"piece":"bracken","x":10.317737,"z":6.271892,"turn":2.769225,"scale":2.170006,"seed":2691509,"detail":0},
{"piece":"shield","x":-16.357914,"z":18.060714,"turn":4.055987,"scale":2.219905,"seed":8210466,"detail":0},
{"piece":"fern","x":8.075399,"z":-17.277796,"turn":2.428339,"scale":1.938715,"seed":3320294,"detail":0},
{"piece":"boulder","x":11.367902,"z":-0.50268,"turn":0.754049,"scale":2.262351,"seed":913072,"detail":0},
{"piece":"fern","x":17.988843,"z":13.58821,"turn":2.97797,"scale":1.616538,"seed":5358837,"detail":0},
{"piece":"sapling","x":-13.816871,"z":-7.003918,"turn":5.166034,"scale":1.82724,"seed":301366,"detail":0},
{"piece":"rush","x":-1.273794,"z":7.736485,"turn":0.945248,"scale":1.080357,"seed":8187971,"detail":1},
{"piece":"bracken","x":-11.003485,"z":9.351241,"turn":4.672736,"scale":1.278548,"seed":4295576,"detail":0},
{"piece":"bracken","x":-6.037908,"z":-5.864945,"turn":2.67624,"scale":2.0083,"seed":8641094,"detail":1},
{"piece":"boulder","x":5.75752,"z":-0.936306,"turn":4.955209,"scale":0.996897,"seed":854601,"detail":0},
{"piece":"velvet","x":-8.136885,"z":-18.413468,"turn":1.558408,"scale":1.899213,"seed":2333210,"detail":0},
{"piece":"shield","x":-15.907108,"z":0.553121,"turn":4.968629,"scale":1.580406,"seed":7527251,"detail":0},
{"piece":"grass","x":14.106622,"z":-8.018101,"turn":4.106975,"scale":2.094448,"seed":1887942,"detail":0},
{"piece":"sapling","x":17.471031,"z":-8.177704,"turn":1.918284,"scale":1.440715,"seed":3202755,"detail":0},
{"piece":"velvet","x":0.853735,"z":-10.772723,"turn":6.2798,"scale":1.897212,"seed":6346497,"detail":0},
{"piece":"velvet","x":12.202089,"z":-13.624333,"turn":1.682993,"scale":1.824829,"seed":6818754,"detail":0},
{"piece":"boulder","x":15.405782,"z":0.365711,"turn":2.439272,"scale":1.394443,"seed":5302860,"detail":0},
{"piece":"sapling","x":7.623766,"z":6.34631,"turn":5.913351,"scale":0.979857,"seed":4670429,"detail":1},
{"piece":"berry","x":-9.889543,"z":-5.619522,"turn":1.443755,"scale":1.496014,"seed":6875837,"detail":0},
{"piece":"grass","x":18.401823,"z":-1.499164,"turn":1.011749,"scale":1.979456,"seed":314459,"detail":0},
{"piece":"sapling","x":-5.080552,"z":-6.268939,"turn":0.186699,"scale":1.365379,"seed":666593,"detail":1},
{"piece":"berry","x":-11.237683,"z":9.320273,"turn":2.049348,"scale":2.001414,"seed":2699215,"detail":0},
{"piece":"rush","x":12.327766,"z":2.979549,"turn":4.173979,"scale":1.225262,"seed":8762305,"detail":0},
{"piece":"bracken","x":-11.490468,"z":-12.877445,"turn":2.343052,"scale":2.220049,"seed":7398348,"detail":0},
{"piece":"boulder","x":3.306513,"z":10.254499,"turn":0.198052,"scale":0.951727,"seed":5958601,"detail":0},
{"piece":"berry","x":13.671565,"z":-15.184214,"turn":0.441793,"scale":2.173851,"seed":4507186,"detail":0},
{"piece":"bracken","x":5.726086,"z":6.195059,"turn":5.196189,"scale":1.40474,"seed":1671789,"detail":1},
{"piece":"velvet","x":9.246611,"z":2.729809,"turn":5.634673,"scale":1.01513,"seed":7679214,"detail":1},
{"piece":"berry","x":-10.321115,"z":8.402439,"turn":0.564611,"scale":1.540437,"seed":1560691,"detail":0},
{"piece":"shield","x":7.663881,"z":4.738953,"turn":1.108629,"scale":1.117419,"seed":2879230,"detail":1},
{"piece":"bracken","x":-7.267328,"z":11.966006,"turn":1.634101,"scale":1.126138,"seed":2793438,"detail":0},
{"piece":"velvet","x":8.714063,"z":-14.699586,"turn":3.690084,"scale":1.197001,"seed":7505179,"detail":0},
{"piece":"grass","x":14.695125,"z":-10.0561,"turn":0.328031,"scale":2.05198,"seed":7783865,"detail":0},
{"piece":"fern","x":-8.63265,"z":1.576184,"turn":4.826091,"scale":1.17093,"seed":783668,"detail":1},
{"piece":"fern","x":-12.338196,"z":-14.427489,"turn":6.192599,"scale":2.015704,"seed":3914065,"detail":0},
{"piece":"berry","x":7.120972,"z":-14.714234,"turn":3.683593,"scale":1.134716,"seed":2215972,"detail":0},
{"piece":"shield","x":13.894851,"z":15.924177,"turn":3.556872,"scale":1.001396,"seed":743275,"detail":0},
{"piece":"bracken","x":-14.351953,"z":-3.491734,"turn":3.487187,"scale":1.060214,"seed":686521,"detail":0},
{"piece":"sapling","x":11.336922,"z":2.848892,"turn":2.502598,"scale":1.017499,"seed":1237880,"detail":0},
{"piece":"grass","x":-15.782651,"z":-8.575657,"turn":0.767282,"scale":1.498852,"seed":89205,"detail":0},
{"piece":"sapling","x":0.60976,"z":-16.954317,"turn":2.849799,"scale":1.899414,"seed":4309331,"detail":0},
{"piece":"berry","x":13.83133,"z":12.0274,"turn":6.150419,"scale":1.057442,"seed":7981921,"detail":0},
{"piece":"grass","x":-4.697491,"z":-7.205036,"turn":5.034509,"scale":2.245371,"seed":4287922,"detail":1},
{"piece":"bracken","x":17.158329,"z":18.151219,"turn":2.968917,"scale":1.301755,"seed":7024400,"detail":0},
{"piece":"boulder","x":5.738579,"z":9.092291,"turn":1.848993,"scale":1.898972,"seed":4749868,"detail":0},
{"piece":"grass","x":-8.163227,"z":4.304051,"turn":3.838515,"scale":1.36089,"seed":6219650,"detail":1},
{"piece":"velvet","x":6.90408,"z":-5.077298,"turn":4.443185,"scale":0.993717,"seed":3943250,"detail":1},
{"piece":"berry","x":15.44934,"z":-12.294376,"turn":4.460363,"scale":1.058576,"seed":1561321,"detail":0},
{"piece":"sapling","x":-8.359522,"z":14.984977,"turn":5.556606,"scale":1.07801,"seed":603918,"detail":0},
{"piece":"sapling","x":-2.859481,"z":8.326923,"turn":4.21138,"scale":1.067764,"seed":7593476,"detail":1},
{"piece":"velvet","x":4.687944,"z":-11.8809,"turn":0.967308,"scale":1.797669,"seed":4599476,"detail":0},
{"piece":"bracken","x":10.446125,"z":5.080405,"turn":4.255204,"scale":1.488238,"seed":7524439,"detail":0},
{"piece":"velvet","x":-11.664956,"z":-6.357547,"turn":0.115002,"scale":1.776281,"seed":4265603,"detail":0},
{"piece":"velvet","x":-6.053453,"z":7.617404,"turn":4.456175,"scale":1.622707,"seed":7574123,"detail":1},
{"piece":"boulder","x":-12.753078,"z":-15.800521,"turn":5.906349,"scale":2.043511,"seed":8315377,"detail":0},
{"piece":"berry","x":7.054183,"z":8.576403,"turn":0.166021,"scale":1.955228,"seed":316539,"detail":0},
{"piece":"grass","x":-10.368306,"z":13.071316,"turn":2.79437,"scale":1.0066,"seed":3815039,"detail":0},
{"piece":"fern","x":5.819943,"z":-14.61592,"turn":4.011359,"scale":1.932596,"seed":872222,"detail":0},
{"piece":"bracken","x":-14.185193,"z":-3.772584,"turn":0.61467,"scale":1.678276,"seed":2946503,"detail":0},
{"piece":"bracken","x":-16.150962,"z":12.976816,"turn":0.189992,"scale":2.207855,"seed":5242734,"detail":0},
{"piece":"berry","x":11.684797,"z":-1.544011,"turn":3.479586,"scale":1.238826,"seed":3371077,"detail":0},
{"piece":"boulder","x":14.050049,"z":17.288164,"turn":4.903739,"scale":2.169059,"seed":7972464,"detail":0},
{"piece":"sapling","x":-0.00002,"z":11.907847,"turn":5.408343,"scale":1.743466,"seed":8133263,"detail":0},
{"piece":"rush","x":9.446826,"z":6.808035,"turn":3.244242,"scale":1.008412,"seed":226096,"detail":0}
];
kit.inventory={"giant":{"per100":1,"counts":[1120,6328,34248,168546],"triangles":168546},"pine":{"per100":3,"counts":[222,1149,5170,24570],"triangles":74094},"snag":{"per100":1,"counts":[106,390,3610,12732],"triangles":13296},"stump":{"per100":1,"counts":[72,244,1256,3968],"triangles":3856},"boulder":{"per100":5,"counts":[24,176,888,6144],"triangles":30720},"fern":{"per100":12,"counts":[24,144,896,5864],"triangles":70368},"shield":{"per100":31,"counts":[16,48,224,1632],"triangles":50592},"bracken":{"per100":8,"counts":[35,185,800,4780],"triangles":38240},"sapling":{"per100":5,"counts":[40,326,906,4554],"triangles":22770},"seedling":{"per100":22,"counts":[16,90,330,1578],"triangles":34716},"berry":{"per100":5,"counts":[35,140,901,5436],"triangles":27740},"sorrel":{"per100":86,"counts":[10,68,286,1132],"triangles":97352},"strawberry":{"per100":19,"counts":[9,53,187,1380],"triangles":26220},"wintergreen":{"per100":24,"counts":[17,60,260,1186],"triangles":28464},"violet":{"per100":21,"counts":[10,36,142,1052],"triangles":22092},"grass":{"per100":48,"counts":[23,54,294,1284],"triangles":61632},"rush":{"per100":28,"counts":[22,50,242,1282],"triangles":35896},"club":{"per100":23,"counts":[14,54,246,874],"triangles":20102},"moss":{"per100":102,"counts":[8,36,102,699],"triangles":71298},"liverwort":{"per100":38,"counts":[7,14,112,518],"triangles":19684},"sprout":{"per100":21,"counts":[5,10,60,288],"triangles":6048},"kit":{"per100":1,"counts":[56,254,1318,6420],"triangles":6412},"velvet":{"per100":220,"counts":[8,42,144,478],"triangles":105160},"tuft":{"per100":371,"counts":[3,6,42,111],"triangles":41181},"woodlouse":{"per100":7,"counts":[10,24,220,1656],"triangles":11592},"bracket":{"per100":15,"counts":[18,60,240,1950],"triangles":29250},"chanterelle":{"per100":12,"counts":[36,90,330,2028],"triangles":24336},"toadstool":{"per100":16,"counts":[24,84,340,1956],"triangles":31296},"twig":{"per100":28,"counts":[18,40,276,892],"triangles":24976},"barkflake":{"per100":26,"counts":[8,24,176,892],"triangles":23144},"stone":{"per100":29,"counts":[20,49,164,1426],"triangles":41354},"cone":{"per100":23,"counts":[12,30,112,598],"triangles":13754},"acorn":{"per100":13,"counts":[24,48,164,488],"triangles":6344},"needles":{"per100":505,"counts":[4,12,48,152],"triangles":76760},"lichen":{"per100":28,"counts":[18,60,168,704],"triangles":19712},"dew":{"per100":33,"counts":[12,24,56,388],"triangles":12804},"resin":{"per100":7,"counts":[12,42,112,588],"triangles":4116},"beetle":{"per100":7,"counts":[26,54,140,848],"triangles":5936},"ant":{"per100":19,"counts":[18,30,98,616],"triangles":11704},"cap":{"per100":28,"counts":[21,51,162,540],"triangles":15120},"snail":{"per100":5,"counts":[18,24,244,706],"triangles":3530},"pebbles":{"per100":24,"counts":[12,32,120,512],"triangles":12288},"feather":{"per100":8,"counts":[12,24,88,546],"triangles":4368},"seed":{"per100":15,"counts":[10,32,86,328],"triangles":4920}};
kit.audit={"kinds":44,"placements":1944,"full":1453783,"ground":32768,"layers":{"giant":255936,"middle":193694,"floor":780935,"tiny":223218},"out":131397,"verts":1716274,"fringe":1064};
for(const [key,p] of Object.entries(pieces)) Object.assign(p,kit.inventory[key]);
return kit;
}
