// THARIEA  /  PINE WOOD   •   B   THE SPRING AMONG THE BOULDERS
// Standalone in Three r160. const kit = makePineKit(THREE)
// kit.pieces[id].build(seed,detail) returns indexed BufferGeometry in metres.
// Detail 0 is the cheapest, 3 is full. Per-vertex colors are linear. Use
// kit.roles[geometry.attributes.role.getX(i)] to identify material i.
// Use double-sided polygons, including the folded sprig fans documented below.
// kit.placements is the complete 10 x 10 m. kit.surround is optional scenery.
// Turn about Y, then rotate up onto normal if present. host marks explicit contacts.
// Each entry carries its density per100, maximum slope (degrees), light,
// moisture and neighbours. counts[] is measured at seed 247. The planting
// inventory uses each actual seed separately. The guide uses the same API.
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
 H=living?11.3+r()*4.5:dead?3.8+2.2*r():.59+.34*r(),R=(living?.36:dead?.35:.32)*(.84+.42*r()),lean=r()*.14-.04,k=r()*TAU,p=r()*TAU,base=living?0x593d32:dead?0x988e7d:0x493128;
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
   const t=j/count,raw=k+2.4*j+.42*r(),a=dead&&Math.cos(raw-1.15)>.52 ? raw+(sin(raw-1.15)>0?1.26:-1.26):raw,h=H*((living?.23:.31)+(living?.72:.54)*t),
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
// The windward form shares the plated cambium and sprig shading.
define('lean','Wind-bent pine','giant','either','either',39,['fern','lichen','pine'],function build(seed,d){
 let g=standard(seed,d,0),p=g.attributes.position,c=g.attributes.color,r=rng(seed^217);
 let bend=.177+.185*r(),phase=r()*TAU;
 for(let i=0;i<p.count;i++){
  const t=p.getY(i),k=Math.max(0,t-.13);
  p.setXYZ(i,p.getX(i)+bend*(k*.61+1.13*Math.sin(k*.59))+.28*Math.sin(.13*k),t*.94,p.getZ(i)+.097*k*Math.cos(phase));
  if(g.attributes.role.getX(i)===2){
   const l=.42+.22*Math.sin(2*t+phase);
   c.setXYZ(i,c.getX(i)*.87,c.getY(i)*1.07,c.getZ(i)*1.04)
  }
 }
 g.computeVertexNormals();return g
});
define('pine','Cathedral pine','giant','either','either',39,['fern','sapling','needles'],function build(seed,d){return standard(seed,d,0)});

define('stump','Split heartwood','middle','either','shade',35,['moss','bracket','berry'],function build(seed,d){return standard(seed,d,2)});
define('boulder','Greenstone outcrop','middle','wet','shade',52,['fern','lichen','moss'],function build(seed,d){
 const r=rng(seed*73),g=new Geo();
 for(let j=0;j<4;j++){
  const x=j?.47*cos(j*2.39+r()):0,z=j?.402*sin(j*2.39+r()):0,s=j?.34+r()*.28:1,a=.35*r()-.175,Y=j?-.058:.134,
  rot=[a,r()*2,a],c=tint(0x65655e,.64+.59*r()),w=.54+.23*r(),l=.44+.17*r(),h=.45+r()*.18;
  if(!d&&j>1)continue;
  const iBase=g.roles.length;
  g.ball([x,Y,z],[s*w,s*h,s*l],c,'stone',[4,6,11,24][d],[2,3,6,13][d],rot,.212);
  // Lower courses stay embedded on a steep bank. The same fluted
  // shoulder survives in the reduced meshes.
  for(let k=iBase;k<g.roles.length;k++){
    const i=3*k,dy=g.pos[i+1]-Y;
    if(dy<0){
     const f=Math.min(1,-dy/(s*h)),flare=1+.33*f;
     g.pos[i]=x+flare*(g.pos[i]-x);g.pos[i+2]=z+flare*(g.pos[i+2]-z);
     g.pos[i+1]-=.198*f;
     for(let t=0;t<3;t++)g.col[i+t]*=1-.44*f
    }
  }
  if(!j||d>0)g.ball([x,Y+s*h*.48,z],[s*w*.88,s*h*.57,s*l*.85],0x68762d,'moss',[4,5,8,16][d],[2,3,5,10][d],rot,.17);
  if(d>1){
   const f=rng(seed+j*722);
   for(let i=0;i<(d===3?16:3);i++){
    const b=TAU*f(),v=.21+.6*f(),t=s*(.072+.102*f());
    const o=V(s*w*v*cos(b),s*h*(.47+.51*Math.sqrt(1-v*v)),s*l*v*sin(b)).applyEuler(new THREE.Euler(...rot)).add(V(x,Y,z));
    const cover=tint(j%2?0x77932e:0x698336,.71+.47*f());
    g.ball(o,[t,t*.46,t],cover,'moss',d===3?7:4,d===3?4:3,rot,.19);
    if(!j&&d===3){
     const sprouts=rng(i+seed*79);
     for(let k=0;k<29;k++){
      let a=sprouts()*TAU,b=.78*Math.sqrt(sprouts()),y=.46*Math.sqrt(1-b*b);
      const pt=V(t*b*cos(a),t*y*.87,t*b*sin(a)).applyEuler(new THREE.Euler(...rot)).add(o);
      const tip=pt.clone().add(V(.003*cos(a),.008+sprouts()*.013,.004*sin(a)));
      const ink=tint(cover,.74+.83*sprouts());
      g.tube([pt,tip],[.003,.001],ink,'moss',3);
      if(k%7===1)g.ball(tip,[.0017,.0036,.0018],0xc7983b,'moss',4,2,rot)
     }
    }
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
  else g.tube([root,knee,foot,toe],[.023*l,.019*l,.012*l,.006*l],col,'creature',4)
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
 if(d>1)g.tube([[-.162*l,h*.612,0],[-.084*l,h*.51,0],[.08*l,h*.607,0],[.262*l,h*.73,0]],[b*.47,b*.57,b*.31,b*.395],body,role,d===3?5:3);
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


{
// Source, two rock lips, holding pool and outlet run in the +Z direction.
// The channel coordinate of each vertex is stored in uv.x, local water speed
// in uv.y. The sample ground and the water both read this profile.
const {sin,cos,abs,min,max,exp,sqrt,pow,hypot}=Math;
const bell=t=>exp(-t*t),S=t=>(t=max(0,min(1,t)),t*t*(3-2*t));
let last,phase;
function section(seed,z){
 if(seed!==last){phase=(rng(seed^763)()-.5)*1.65;last=seed}
 const c=.23*sin(2.1*z+phase)-.13+.47*sin(.7*z-.35)+.072*cos(4*z+.5*phase),
 outer=.412+.078*sin(z*5.41+phase)+.047*sin(z*11.1)+.81*bell((z-1.16)*.93)+.27*bell((z+1.26)*2.9),
 w=outer*(.13+.87*S((z+2.04)*2.6)),
 high=.49+.069*cos(phase+1.85),
 y=.138+(1-S((z+.91)*3.18))*high*.42+(1-S((z+.31)*2.39))*high*.58-.022*z-.136*S((z-1.89)*1.26)-.126*S((z-3.65)*1.24),
 fast=.19+.72*bell((z+.715)*5.36)+.86*bell((z+.11)*4.48)+.36*bell((z-2.24)*3.1)+.25*bell((z-4.1)*2.9)+.39*bell((z+1.6)*6.);
 return {c,w,y,fast}
}
kit.section=section;
const seed=247;
function bank(x,z){
 const {c,w,y}=section(seed,z);
 const dist=abs(x-c)+.043*sin(14.5*x+z*5)+.027*cos(z*17-4*x)-w;
 const edge=max(dist,(-1.91-z)*.78);
 const damp=1-S((edge-.012)/.43);
 const gravel=.011*sin(13*x+z*14)+.01*cos(19*z-4*x)+.005*sin(31*x)*cos(16*z);
 const D=.104+.143*bell((z-1.25)*1.43);
 const rise=(1-damp)*(.086+.069*sin(3.16*x+z*1.4)+.035*cos(5*z-4.2*x)+.02*cos(10*z+9*x));
 const terrain=.27+.06*sin(x*1.22+2*z)+.052*cos(z*2-x*.91)+.46*(1-S((z+1.48)/2))-.24*S((z-1.96)/2.3)+.077*max(0,abs(x)-2);
 const hollow=y+gravel+rise-D+(D+.117)*S((edge+.301)/.551);
 const mix=S((edge-.43)/1.17),r=hypot(x,z);
 const b=(hollow*(1-mix)+terrain*mix)+.28*max(0,-z-2.33)*S((-z-2.33)/1.78);
 return b*(1-S((r-5)/4))+S((r-5)/4)*(.31+.031*r+.47*(sin(.46*x+.27*z)+cos(.54*z-.074*x)))
}
kit.ground=bank;
function rock(g,r,x,y,z,s,c,d){
 const a=r()*TAU;g.ball([x,y,z],[s,.44*s,.74*s],c,'stone',[3,4,6,9][d],[2,2,3,5][d],[r()*.37,a,r()*.15],.18)
}
define('brook','The running spring','giant','wet','shade',35,['poolstone','fern','watercress'],function build(s,d){
 const g=new Geo(),N=[24,64,146,304][d],m=[5,11,24,58][d];
 let old;
 for(let j=0;j<=N;j++){
  const z=-2.045+7.045*j/N,{c,w,y,fast}=section(s,z),row=[];
  for(let i=0;i<=m;i++){
   const u=i/m*2-1,x=c+u*(w+.119),r=.0031*sin(x*15+z*17)+.0022*cos(x*23-z*9)+.0017*sin(x*43+18*z);
   row.push(g.v([x,y+r*fast,z],tint(0x58aaa0,.75+.23*fast+.26*abs(u)),'water',u,fast));
  }
  if(old)for(let i=0;i<m;i++)g.quad(old[i],row[i],row[i+1],old[i+1]);
  old=row
 }
 return g.done()
});
// Perch and black stones have an eroded crown. The central shelf is flat
// so the bird's two feet and neighbouring traces have solid support.
function slate(seed,d,large){
 const g=new Geo(),r=rng(seed*173),k=TAU*r(),p=TAU*r(),R=large?.393+r()*.036:.082+.043*r(),H=large?.291+.055*r():R*(.51+.33*r()),Z=R*(.69+.27*r()),N=[6,10,19,44][d],M=[2,4,9,23][d];
 const color=tint(large?0x53504c:0x474b48,.75+.52*r());
 const flat=large?.3:.071;
 let last;
 for(let i=0;i<=M;i++){
  let f=i/M,a=(1-f)*1.932,y=H*(Math.cos(a)*.97+.03),b=Math.sin(a)**.74;
  if(i===M-1&&M===2)b=.91;
  let row=[];
  for(let j=0;j<N;j++){
   const u=j*TAU/N,l=b*(1+.084*sin(3*u+k)+.062*cos(5*u+p)+.030*sin(9*u+f*4+k)+.028*cos(u*4+7*f));
   const height=large&&b<=.42?H:y+H*b*(.073*sin(3.7*f+2*u+p)+.038*cos(3*u+k)+.011*sin(7*u+20*f));
   let m=tint(color,.29+f*.96+.086*cos(j*9)+.2*cos(u*2)+.121*sin(i*3+u));
   if(i===Math.floor(M*.62))m.lerp(rgb(0xa59774),.38);
   row.push(g.v([R*cos(u)*l+.08*R*b,height,Z*sin(u)*l],m,'stone',j/N,f))
  }
  if(i===0){
   let low=g.v([0,-1.54*R,0],tint(color,.33),'stone');
   let ring=[];
   for(let j=0;j<N;j++){
    let ix=row[j]*3;
    ring.push(g.v([g.pos[ix]*.88,-1.1*R,g.pos[ix+2]*.88],tint(color,.48),'stone'))
   }
   for(let j=0;j<N;j++){let k=(j+1)%N;g.quad(ring[j],row[j],row[k],ring[k]);g.tri(low,ring[j],ring[k])}
  }
  if(last)for(let j=0;j<N;j++){
   let j1=(j+1)%N;
   if(i===M)g.tri(last[j],row[j],last[j1]);else g.quad(last[j],row[j],row[j1],last[j1]);
  }
  last=row
 }
 const g0=g.done();g0.userData.crown=H;return g0
}
define('perch','The dipper’s table','middle','wet','either',28,['dipper','sign','watercress'],function build(seed,d){return slate(seed,d,true)});
define('poolstone','Water-worn slate','floor','wet','either',38,['brook','liverwort','pebbles'],function build(seed,d){return slate(seed,d,false)});
define('bridge','Undercut roots','middle','wet','shade',38,['pine','brook','moss'],function build(seed,d){
 let g=new Geo(),r=rng(seed),wave=r()*TAU,H=.245+r()*.088,L=.94+.075*r();
 function point(t,j){
 const x=L*(t*2-1);
 return V(x,H*(sin(t*Math.PI)**.73)-.057+.041*cos(t*9+j*.77+wave)+.058*sin(j*2),.136*sin(t*4.87+wave)+.083*sin(t*11+j+wave)+j*.071)
 }
 for(let j=0;j<6;j++){
  const c=tint(0x68422a,.68+.74*r()),R=(.076+.039*r())*(1-j*.128),n=[4,7,12,24][d];
  if(j>[1,2,4,5][d])continue;
  let path=[],w=[];
  for(let i=0;i<=n;i++){let t=i/n;path.push(point(t,j));w.push(R*(1.16-.44*sin(3*t)+.11*cos(t*13+wave)))}
  g.tube(path,w,(f,k)=>tint(c,.73+.21*cos(k*37)+.22*sin(f*17+k)),'bark',[3,5,8,13][d]);
  const q=rng(seed+j*555);
  for(let k=0;k<[0,1,5,12][d];k++){
   let t=q(),b=point(t,j),a=V(q()*.32-.16,-.08-q()*.196,q()*.18),m=b.clone().addScaledVector(a,.4);
   m.x+=q()*.07-.035;
   g.tube([b,m,b.clone().add(a)],[.024,.011,.0012],c,'bark',d+1)
  }
 }
 return g.done()
});
define('spume','Rill bubbles','tiny','wet','either',42,['brook','poolstone'],function build(seed,d){
 const g=new Geo(),r=rng(seed);
 for(let i=0;i<[1,3,8,23][d];i++){
 const w=.00066+r()*.0023,a=r()*TAU,t=i===0?0:r()*.017;
 g.ball([t*cos(a),w*.31,t*.74*sin(a)],[w,w*.88,w],0xb6dcd1,'water',[3,4,5,8][d],[2,2,3,4][d])
 }
 return g.done()
});
}

{
// Spring residents. Profiles are drawn in millimetres. The public geometry is in metres.
const {sin,cos,PI,sqrt,abs,pow,max,min,exp}=Math,cr='creature';
const mm=(x,y,z)=>V(x*.001,y*.001,z*.001),radii=(...a)=>a.map(x=>.001*x);
const sat=x=>max(0,min(1,x)),smooth=x=>sat(x)**2*(3-2*sat(x)),mix=(a,b,t)=>tint(a,1).lerp(rgb(b),sat(t));
function grid(g,n,m,role,at){
 let last;
 for(let j=0;j<=m;j++){
  let band=[];
  for(let i=0;i<=n;i++){
   let [p,c]=at(i/n,j/m);
   band.push(g.v(p,c,role,i/n,j/m));
   if(i&&last)g.quad(last[i-1],band[i-1],band[i],last[i])
  }
  last=band;
 }
}
function loft(table,h){
 const j=table.findIndex(row=>row[0]>=h);
 if(!j)return table[0];
 if(j<0)return table[table.length-1];
 const a=table[j-1],b=table[j],t=(h-a[0])/(b[0]-a[0]);
 return a.map((v,i)=>v+(b[i]-v)*t)
}
define('dipper','White-throated dipper','floor','wet','either',28,['sign','stone','watercress'],function build(seed,d){
 const g=new Geo(),r=rng(seed^79057),D=(...n)=>n[d],chin=-.19-.35*r(),tilt=-.083+.2*r(),lift=.041*(r()-.5),p=r()*TAU;
 const wide=.953+.091*r(),length=.94+.104*r(),bib=.968+.059*r(),band=1.2*r(),tail= .162+.43*r(),flight=r()*.07-.034;
 const cap=mix(0x452a25,0x683d2a,r()),wing=mix(0x30333b,0x41454b,r()),white=0xf4f0e3,boot=0x55433d,rust=mix(0x83391d,0xa25129,r());
 const profile=[[24,.46,-4,.6],[25.8,11,-4,18],[29,17,-4,30],[34,23,-4,41],[40,28.5,-3,48],[47,32,0,52],[54,34,1,54],[61,34.5,4,54],[68,33,8,52],[74,31,14,47],[79,29,20,41],[84,27,27,34],[89,25,33,29],[94,23.9,37,26.5],[99,22,39,24],[104,20,39,21],[109,16,39,17],[113,11,39,12],[115,6,39,6],[115.9,2.7,39,2.8],[116.12,.05,39,.05]];
 function head(x,y,z,t=1){
  const a=chin*t,b=tilt*t,q=y-92,w=z-39,h=q*cos(b)-w*sin(b),u=w*cos(b)+q*sin(b);
  return mm((x*cos(a)+u*sin(a))*wide,h+92+x*lift*t,(u*cos(a)-x*sin(a)+39)*length)
 }
 function skin(h,a,o=0){
  const [y,x,z,f]=loft(profile,h);
  return head((x+o)*sin(a),h,(f+o)*cos(a)+z,smooth((h-70)/21))
 }
 function coat(h,a){
  const b=abs(Math.atan2(sin(a),cos(a))),ripple=.50*sin(a*21+p)+.29*cos(a*39+p),low=50.5+6*b*b+band+ripple,high=90.4-14*b*b*b+ripple;
  let c=mix(0x30292b,wing,smooth((h-40)/38));
  c=mix(c,cap,smooth((h-70)/21));
  if(b<1.62){
   c=mix(c,rust,smooth((h-34-b*5)*.3)*smooth((1.52-b)*2.5)*smooth((68-h-7*b)*.25));
   c=mix(c,tint(white,bib*(.96+.04*cos(3*a))),smooth((h-low+1.15)*.65)*smooth((high-h+1)*.65));
  }
  return tint(c,.935+.041*sin(43*a+sin(h*.2))+.04*sin(a*89+.15*h))
 }
 // Cross sections of the belly, shoulders, nape and skull form one loft.
 const meridians=D(8,16,27,48),steps=D(6,12,20,38);
 grid(g,meridians,steps,cr,(u,v)=>{
  const h=70.06+46.06*sin((v-.5)*PI),a=(u-.5)*TAU;
  return [skin(h,a),coat(h,a)]
 });
 if(d>=2){
  const bits=rng(seed*771+135);
  // Overlapping scalloped contours on the throat, cap and mantle.
  for(let j=0;j<23;j++){
   const h0=31+j*3.63,b=loft(profile,h0)[1],n=Math.ceil(b*1.58);
   for(let i=0;i<n;i++){
    const a=TAU*(i+.5*(j%2)+.15*bits())/n,h=h0+bits(),w=(.57+.22*bits())*TAU/n,H=2.3+1.7*bits(),ink=tint(coat(h,a),.72+.5*bits());
    if(d===2&&(j%2===0||i%2===0))continue;
    const A=g.v(skin(h+H*.53,a,-.28),ink,cr),B=g.v(skin(h,a-w,.24),tint(ink,.78),cr),C=g.v(skin(h,a+w,.24),tint(ink,.85),cr);
    const E=g.v(skin(h-H,a+.08*w,.61),tint(ink,1.1),cr);
    if(d===2)g.quad(A,B,E,C);
    else{
     const O=g.v(skin(h-.42*H,a,.73),tint(ink,1.09),cr);
     g.tri(A,B,O);g.tri(O,C,A);
     for(let [side,S] of [[-1,B],[1,C]]){
      let W=g.v(skin(h-.74*H,a+side*w*.71,.49),tint(ink,.92),cr);
      if(side===-1)g.quad(S,W,E,O);else g.quad(S,O,E,W)
     }
    }
   }
  }
 }
 // Rump and undertail coverts cradle the base of the tail fan.
 g.ball(mm(0,54,-45*length),radii(20.5,13,24),wing,cr,D(4,6,10,19),D(2,3,6,10),[tail*.58,0,0]);
 // Rectrices meet behind the folded flight feathers. A dipper cocks its short tail.
 for(let i=0,n=D(1,3,7,11);i<n;i++){
  const u=n===1?0:i*2/(n-1)-1;
  const a=tail+.08*abs(u),l=(47+flight*40)*(1-.136*u*u),ink=tint(wing,.76+.15*cos(i*4.77));
  grid(g,D(1,2,3,6),D(2,3,5,8),cr,(v,t)=>{
   const f=v*2-1,s=(n===1?14:n===3?7:3.7)*(.73+.31*t)*(.99-.47*pow(t,9)),h=cos(a)*t*l;
   return [mm(u*(15+2*t)+s*f,54+sin(a)*t*l+.51*cos(f*PI)-3.6*u*u,-40*length-h),tint(ink,1+.26*abs(f)-.31*t)]
  })
 }
 for(let side of [-1,1]){
  // Shoulder to primary tips. Width and slope follow the folded wing.
  const span=[[0,25,68,1,1],[.1,26.5,67,12.3,6],[.23,28.8,65,18.8,8.5],[.43,28.7,63,19.2,9.3],[.61,26,59,15.1,7],[.79,21,56,9.8,5.7],[.93,13,55,4.8,3],[1,8.2,54.8,.86,.54]];
  function pennon(t,v,dr){
   const [_,x,y,h,w]=loft(span,t),f=Math.sqrt(Math.max(0,1-v*v));
   return mm(side*((x-4*v+w*f+dr*f)*wide),y+h*v+v*dr, (31-105*t)*length)
  }
  grid(g,D(4,7,11,19),D(4,7,12,21),cr,(u,t)=>{
   const a=u*TAU,v=sin(a),[_,x,y,h,w]=loft(span,t);
   return [mm(side*((x-4*v+w*cos(a))*wide),y+h*v,(31-105*t)*length),tint(wing,.77+.24*v-.29*t)]
  });
  // Flight feathers, tertials and three ranks of mantle coverts.
  if(d)for(let j=0;j<5;j++){
   const n=[10,9,9,7,5][j],f=rng(seed+17*j+side);
   if(d===1&&j>0)break;
   for(let b=0;b<n;b++){
    const v=(b+.5)*2/n-1,base=[.29,.22,.14,.067,.028][j],end=[.99,.69,.48,.32,.177][j]-(.06+(j===0?.12:0))*v*v+.022*f();
    const ink=tint(wing,(j===0?.65:.8)+.28*f()+.16*v),light=mix(ink,0x9da3a6,.18+.09*f());
    grid(g,D(1,1,2,5),D(1,1,3,6),cr,(x,t)=>{
     const a=2*x-1,L=.18+.82*pow(.008+sin(PI*t),.29),s=base+(end-base)*t-.009*a*a,V0=v*(.92-.19*t)+.042*sin(PI*t)+a*(1.11/n)*L;
     return [pennon(s,V0,.65+j*.27+.39*cos(a*PI)-.68*(1-t)**6),mix(ink,light,.44*a*a+.54*pow(t,8))]
    })
   }
  }
  // Thin slate legs, interlocking toe scales, three forward toes and a rear toe.
  const x=side*12.1;
  const leg=[mm(x*.79,37,-6),mm(x,21,-9),mm(x,13,-7),mm(x,2,.5)];
  g.tube(d>=2?leg:[leg[0],leg[3]],d>=2?radii(3.3,2.05,1.64,1.55):radii(2.4,1.49),boot,cr,D(3,4,6,9));
  if(d)for(let j=0;j<4;j++){
   const X=[-7,0,8,2][j]*side,Z=[13,19,15,-11.6][j],tip=mm(x+X,1,Z);
   g.tube([leg[3],mm(x+.56*X,2.1,.54*Z),tip],radii(1.13,.86,.61),boot,cr,D(3,3,4,6));
   if(d>=2){
    g.tube([tip,mm(x+1.07*X,1.38,1.08*Z),mm(x+1.16*X,-.18,1.18*Z)],radii(.63,.43,.065),0x302725,cr,D(3,3,3,5));
    if(d===3)for(let k=0;k<3;k++)g.ball(mm(x+X*(.4+.21*k),1.86-.28*k,Z*(.4+.21*k)),radii(.99-.10*k,.98-.08*k,.99),0x6d584c,cr,5,3)
   }
  }
  // A low, dark orbital ring with a tiny catchlight. No oversized white eyes.
  if(d){
   const point=(x,y,z)=>head(side*x,y,z);
   g.ball(point(16.72,97.1,52.68),radii(4.21,4.0,4.25),0x2e201e,cr,D(3,5,8,14),D(2,3,4,8));
   g.ball(point(17.81,97.1,53.56),radii(2.96,3.06,3.01),0x100f14,cr,D(3,5,9,17),D(2,3,6,10));
   if(d>=2){
    g.ball(point(19.06,98.34,55.89),radii(.55,.56,.52),0xf8f9f4,cr,D(3,4,4,7),D(2,2,2,4));
    let pts=[];for(let k=0;k<=8;k++){let q=k/8*PI;pts.push(point(17.61+1.7*cos(q),97+3.38*sin(q),53.79-2.83*cos(q)))}
    g.tube(pts,.00024,0x997c60,cr,3)
   }
  }
 }
 // Bill in two gently bowed mandibles. The lower culmen is pale at the gape.
 for(let s of [1,-1]){
  grid(g,D(3,5,8,16),D(2,3,5,11),cr,(v,t)=>{
   const a=v*TAU,w=6.1*pow(1.006-t,.79),h=(s===1?5:3.5)*pow(1.004-t,.8),z=56+32*t;
   return [head(sin(a)*w,93.66-t*5.6-2.44*t*t+s*(.026+.47*h*(1+cos(a))),z),mix(0x191a1c,s===1?0x48505b:0x88715f,(.5+.5*cos(a))*(1-.86*t))]
  })
  if(d>=2)g.ball(head(s*3.83,94.56,66.7),radii(.43,.55,1.45),0x111113,cr,6,3);
 }
 return g.done()
})
define('sign','Dipper roost stain','tiny','wet','either',16,['dipper','stone'],function build(seed,d){
 const r=rng(seed^414),g=new Geo(),p=TAU*r(),a=8+r()*3,b=13+3*r();
 const n=[5,8,12,22][d],m=[1,2,3,6][d];
 const colors=[0x594936,0x635338,0xaf996b,0xd7ceaa,0xf8f5db,0xd6d0b3,0xa29571];
 const ctr=g.v(mm(0,2.1,0),colors[0],cr);
 let old;
 for(let j=1;j<=m;j++){
  let ring=[];
  for(let i=0;i<n;i++){
   let q=TAU*i/n,t=j/m,u=1+.118*sin(q*3+p)+.107*sin(q*6+p*.31)+.07*cos(q*11)+.069*sin(q*7+p),w=t*u;
   ring.push(g.v(mm(a*w*cos(q),.12+1.9*pow(1-t,1.23)+.81*(1-t)*sin(q*5+p)*t,b*w*sin(q)*(1-.25*sin(q))),tint(colors[Math.round(t*5)],.88+.16*cos(q*5)),cr));
  }
  for(let i=0;i<n;i++){let k=(i+1)%n;if(old)g.quad(old[i],old[k],ring[k],ring[i]);else g.tri(ctr,ring[k],ring[i])}old=ring;
 }
 if(d>=2)for(let i=0;i<(d===2?4:15);i++){
  let x=TAU*r(),z=12+r()*6,u=.47+r()*.94;
  g.ball(mm(z*sin(x),.12,z*cos(x)),radii(u,.41*u,u*1.19),0xe6ddc4,cr,4,2)
 }
 return g.done()
})
define('watercress','Spring watercress','floor','wet','either',19,['rush','liverwort','dipper'],function build(seed,d){
 const r=rng(seed^501),g=new Geo(),p=TAU*r(),blade='leaf',pal=[0x4d8329,0x5f9337,0x39743f,0x80a838],D=(...a)=>a[d];
 function sheet(o,a,w,L,H,ink,kind,segments){
  const s=sin(a),c=cos(a),q=(v,t)=>o.clone().add(mm(s*L*t+c*w*v,t*H+L*.162*sin(PI*t)+w*.16*abs(v),c*L*t-s*w*v));
  const point=(v,t,col)=>g.v(q(v,t),col,kind,.5+.5*v,t);
  const base=point(0,0,tint(ink,.62));
  if(segments===1){g.tri(base,point(-1,.69,ink),point(1,.69,ink));return}
  const tip=point(0,1,tint(ink,1.24));let old;
  for(let j=1;j<segments;j++){
   const t=j/segments,b=pow(sin(PI*t),.53)*(.66+.55*t),row=[point(-b,t,tint(ink,.89)),point(b,t,tint(ink,1.17))];
   if(!old)g.tri(base,...row);else g.quad(old[0],row[0],row[1],old[1]);old=row
  }
  g.tri(old[0],tip,old[1])
 }
 for(let i=0;i<4;i++){
  const a=p+i*2.4+.37*r(),y=(i===0?148:i===1?128:68)*(.92+.17*r()),z=i<2?15+18*r():39+15*r(),ink=pal[i],f=rng(seed+671*i);
  function branch(t){
   // Keep stems attached to their individual leaves, including sparse silhouettes.
   const at=t=>mm(sin(a)*z*t*(1.38-.38*t),y*t*(.46+.54*t),cos(a)*z*t);
   const A=d<2?0:t<.35?0:t<.67?.35:.67,B=d<2?1:t<.35?.35:t<.67?.67:1;
   return at(A).lerp(at(B),(t-A)/(B-A))
  }
  if(d>1)g.tube([branch(0),branch(.35),branch(.67),branch(1)],radii(1.68,1.42,1.18,.64),0x75a741,blade,3);
  else g.tri(g.v(branch(0),ink,blade),g.v(branch(0).add(mm(3,0,1.2)),ink,blade),g.v(branch(1),ink,blade));
  for(let j=0;j<4;j++){
   let t=.164+.212*j,base=branch(t),b=a+j*2.38+.37*f(),L=(1.2-t*.47)*(.8+.38*f()),k=22*L,T=11*L;
   const on=v=>base.clone().add(mm(sin(b)*k*v,T*v,cos(b)*k*v));
   if(d===0&&j%2||!d&&i>1&&j===0)continue;
   if(d===3)g.tube([base,on(1)],radii(.74,.49),0x759932,blade,3);
   else if(d)g.tri(g.v(base,ink,blade),g.v(base.clone().add(mm(.91,0,1.13)),ink,blade),g.v(on(1),ink,blade));
   sheet(d?on(1):base,b,(d?10.6:17)*L,(d?22:41)*L,T*.54,ink,blade,D(1,2,3,7));
   for(let side of [-1,1])for(let k=0;k<D(0,0,1,2);k++){
    const u=k?.209:.648;
    sheet(on(u),b+side*(k?1.37:1.06),(k?6.3:7.8)*L,(k?14:17)*L,T*.45,tint(ink,k?.83:1.02),blade,d===3?6:3)
   }
  }
  if(i>=2)continue;
  for(let j=0;j<D(1,2,4,8);j++){
   const b=a+2.4*j,w=j?7.6:1.6,H=(1-j*.074)*10,root=branch(1).add(mm(sin(b)*w,H,cos(b)*w));
   if(d===3)g.tube([branch(.957),root],radii(.42,.28),0x7aa840,blade,3);
   else g.tri(g.v(branch(.98),ink,blade),g.v(branch(.98).add(mm(1.2,0,1.2)),ink,blade),g.v(root,ink,blade));
   for(let l=0;l<(d?4:2);l++)sheet(root,b+PI*.5*l,d?1.44:4,d?2.88:8,1.4,0xfdf8eb,'flower',d===3?4:1);
   if(d===3)g.ball(root.clone().add(mm(0,.63,0)),radii(1.16,1.22,1.16),0xe9b844,'flower',4,2)
  }
 }
 return g.done()
})
define('damselfly','Azure damselfly','tiny','wet','sun',76,['watercress','rush','stone'],function build(seed,d){
 const r=rng(seed^45333),g=new Geo(),l=26.1+3.9*r(),slope=.09+.19*r(),tip=1.16*r(),a=TAU*r(),blue=mix(0x4fbada,0x279ed7,r()),ink=0x192935;
 const D=(...n)=>n[d],mill=t=>mm(t*t*tip,3.07+2*t+t*t*sin(a),-2.3-l*t);
 if(!d){
  let pair=[-1,1].map(i=>g.v(mm(1.4*i,3,4),blue,cr));g.tri(...pair,g.v(mill(1),blue,cr));g.tri(...pair,g.v(mm(.4,0,.4),ink,cr));
 }else{
  const n=D(1,4,9,10);
  for(let j=0;j<n;j++){
   const u=j/n,t=(j+1)/n,w=j===7?.64:.54;
   g.tube(d===3?[mill(u),mill(u+.16/n),mill(u+.27/n),mill(t)]:[mill(u),mill(t)],d===3?radii(.475,w,w,.475):radii(.57,.51),(q,b)=>q<.43||j===n-1||cos(b*TAU)<-.74?ink:blue,cr,D(3,3,4,7))
  }
  g.ball(mm(0,3.34,-.19),radii(1.38,1.49,2.8),blue,cr,D(3,4,6,11),D(2,2,3,6));
  g.ball(mm(0,3.45,2.88),radii(2.11,1.05,1.15),ink,cr,D(3,4,6,9),D(2,2,3,5));
 }
 for(let side of [-1,1]){
  if(d){
   g.ball(mm(1.382*side,3.7,3.005),radii(.92,.923,1.08),0x19495c,cr,D(3,3,5,8),D(2,2,3,5));
   if(d>=2){
    g.ball(mm(side*1.72,4.34,3.51),radii(.23,.21,.23),0xb9faf4,cr,4,2);
    g.tube([mm(.68*side,4.38,1.59),mm(.57*side,4.63,.14),mm(.48*side,4.22,-1.93)],radii(.2,.26,.15),ink,cr,4);
   }
   for(let j=-1;j<=1;j++){
    let A=mm(.68*side,2.81,j*1.09),B=mm((2.68+j*.44)*side,2.37,2*j),C=mm((1.8+.56*cos(a))*side,0,3.17*j+.43);
    if(d===3)g.tube([A,B,C],radii(.142,.126,.065),ink,cr,4);
    else g.tri(g.v(A,ink,cr),g.v(B,ink,cr),g.v(C,ink,cr))
   }
  }
  for(let pair=0;pair<(d?2:1);pair++){
   const w=pair?2.65:2.11,L=pair?21.9:24,z=pair?-1.18:.5;
   function pt(u,f){
    const b=w*(.01+.91*pow(sin(u*PI),.63)*(.75+.4*u));
    return mm(side*(.7+u*(pair?3.1:7.91)+b*f),3.78+L*u*(slope+(pair?.13:.25))+.76*sin(PI*u)+f*b*.29,z-u*L+1.13*f*b)
   }
   const n=D(2,2,5,13);
   grid(g,D(1,1,2,3),n,cr,(x,t)=>{
    const c=Math.abs(x-.5)>.4?0x69949b:0xb6d8c8;
    return [pt(t,x*2-1),t>.79&&t<.9&&x===1?ink:tint(c,.74+.3*cos(8*t+a))]
   });
   if(d===3){
    for(let edge of [-1,1]){
     const pts=[];for(let j=0;j<=10;j++)pts.push(pt(j/10,edge));
     g.tube(pts,.000048,0x2a4655,cr,3);
    }
    for(let j=1;j<9;j++){
     const t=j*.105;
     g.quad(...[pt(t,-1),pt(t+.003,-1),pt(t+.05,1),pt(t+.047,1)].map(p=>g.v(p.clone().add(mm(0,.052,0)),0x4d727b,cr)))
    }
   }
  }
 }
 return g.done()
})
}

// Match small feet and needle tips to the very triangles under them.
const contour=kit.ground;
kit.ground=function(x,z){
 if(Math.max(Math.abs(x),Math.abs(z))>=5)return contour(x,z);
 const g=12.8,X=Math.floor(x*g)/g,Z=Math.floor(z*g)/g,a=(x-X)*g,b=(z-Z)*g,w=1/g;
 if(a+b<=1)return contour(X,Z)*(1-a-b)+contour(X+w,Z)*a+contour(X,Z+w)*b;
 return contour(X+w,Z+w)*(a+b-1)+contour(X+w,Z)*(1-b)+contour(X,Z+w)*(1-a)
};


// PLANTING REGISTER • coordinates in m, yaw in radians, Y up. Ground contact
// defaults to kit.ground(x,z), y is explicit on rock, water and bark.
kit.placements=[
{"piece":"brook","x":0,"z":0,"turn":0,"scale":1,"seed":247,"y":0},
{"piece":"pine","x":-2.18,"z":-1.85,"turn":-0.56,"scale":1.27,"seed":1184},
{"piece":"lean","x":1.51,"z":-1.79,"turn":-0.17,"scale":1.16,"seed":8312},
{"piece":"bridge","x":0.515,"z":3.156,"turn":-0.16,"scale":0.95,"seed":880,"y":-0.005},
{"piece":"stump","x":3.19,"z":1.03,"turn":0.8,"scale":0.82,"seed":7282},
{"piece":"boulder","x":-0.51,"z":-2.497,"turn":4.28957,"scale":1.09,"seed":7009880,"y":0.786075},
{"piece":"boulder","x":0.307,"z":-1.588,"turn":2.615995,"scale":1.272,"seed":4137405,"y":0.649767},
{"piece":"boulder","x":-1.709,"z":-1.391,"turn":1.623906,"scale":1.215,"seed":986657,"y":0.690907},
{"piece":"boulder","x":-1.496,"z":-0.504,"turn":2.916426,"scale":0.88,"seed":5017558,"y":0.374122},
{"piece":"boulder","x":0.645,"z":-0.553,"turn":0.524335,"scale":0.945,"seed":1516600,"y":0.406436},
{"piece":"boulder","x":2.29,"z":0.423,"turn":1.842696,"scale":0.912,"seed":3960369,"y":0.21264},
{"piece":"boulder","x":-2.92,"z":0.636,"turn":5.030587,"scale":1.07,"seed":4931413,"y":0.16619},
{"piece":"boulder","x":-2.69,"z":3.61,"turn":1.094742,"scale":0.873,"seed":5450099,"y":-0.056253},
{"piece":"boulder","x":2.97,"z":-2.47,"turn":5.25138,"scale":0.9,"seed":7962023,"y":0.665482},
{"piece":"fern","x":-1.22,"z":0.17,"turn":0.330773,"scale":1.26,"seed":4397489},
{"piece":"fern","x":-0.98,"z":1.55,"turn":5.682687,"scale":1.06,"seed":4677583},
{"piece":"fern","x":1.26,"z":0.114,"turn":0.750012,"scale":1.23,"seed":2828669},
{"piece":"fern","x":-1.971,"z":0.682,"turn":3.63698,"scale":1.14,"seed":3606842},
{"piece":"fern","x":1.783,"z":1.32,"turn":4.019863,"scale":1.19,"seed":6038550},
{"piece":"fern","x":-1.128,"z":-1.671,"turn":4.981166,"scale":0.9,"seed":5220018},
{"piece":"fern","x":-0.218,"z":-1.666,"turn":4.856867,"scale":0.74,"seed":6715997},
{"piece":"fern","x":1.004,"z":-0.99,"turn":5.545263,"scale":1.19,"seed":6294371},
{"piece":"fern","x":0.928,"z":2.744,"turn":0.517757,"scale":0.83,"seed":3831221},
{"piece":"fern","x":-1.023,"z":3.109,"turn":0.189071,"scale":0.91,"seed":3118089},
{"piece":"fern","x":2.71,"z":1.846,"turn":4.326055,"scale":0.97,"seed":3534868},
{"piece":"fern","x":-2.541,"z":1.883,"turn":1.968532,"scale":1.24,"seed":7799212},
{"piece":"fern","x":0.137,"z":3.383,"turn":0.392524,"scale":0.72,"seed":8076503},
{"piece":"berry","x":1.48,"z":0.53,"turn":0.413205,"scale":0.95,"seed":970003},
{"piece":"berry","x":-1.88,"z":1.64,"turn":3.363575,"scale":1,"seed":5817383},
{"piece":"berry","x":-0.985,"z":2.45,"turn":5.581628,"scale":0.91,"seed":5291034},
{"piece":"berry","x":2.32,"z":2.43,"turn":6.004969,"scale":1.04,"seed":8188024},
{"piece":"berry","x":-2.21,"z":-0.79,"turn":6.188987,"scale":0.92,"seed":1649596},
{"piece":"sapling","x":-2.81,"z":-1.061,"turn":2.770117,"scale":1.24,"seed":878767},
{"piece":"sapling","x":2.39,"z":-1.31,"turn":1.541351,"scale":1.02,"seed":3447092},
{"piece":"sapling","x":-1.212,"z":-3.66,"turn":2.556145,"scale":0.93,"seed":3886412},
{"piece":"sapling","x":-2.38,"z":3.55,"turn":1.238044,"scale":0.87,"seed":5316250},
{"piece":"sapling","x":1.96,"z":-3.318,"turn":4.604733,"scale":1.03,"seed":7505241},
{"piece":"bracken","x":-2.49,"z":-0.171,"turn":6.008462,"scale":1.03,"seed":5452054},
{"piece":"bracken","x":2.19,"z":-0.721,"turn":5.310788,"scale":1.02,"seed":4843078},
{"piece":"bracken","x":-1.316,"z":2.17,"turn":2.804956,"scale":1.06,"seed":6066108},
{"piece":"bracken","x":2.55,"z":-2.83,"turn":2.235769,"scale":0.92,"seed":1458572},
{"piece":"bracket","x":2.988407,"z":1.202932,"turn":-0.85,"scale":0.811592,"seed":8537194,"host":"stump","y":0.551265},
{"piece":"bracket","x":3.209673,"z":1.280216,"turn":-0.06,"scale":0.73867,"seed":5005507,"host":"stump","y":0.684958},
{"piece":"bracket","x":3.315772,"z":1.216142,"turn":0.73,"scale":0.753865,"seed":1595143,"host":"stump","y":0.8124},
{"piece":"perch","x":0.682,"z":0.617,"turn":0,"scale":1,"seed":247,"y":0.036},
{"piece":"dipper","x":0.707,"z":0.617,"turn":-0.86,"scale":1.1,"seed":247,"y":0.343085,"host":"perch"},
{"piece":"sign","x":0.635,"z":0.656,"turn":4.12582,"scale":0.689239,"seed":8975045,"y":0.343245,"host":"perch"},
{"piece":"sign","x":0.618,"z":0.634,"turn":6.004298,"scale":0.866805,"seed":269735,"y":0.343245,"host":"perch"},
{"piece":"sign","x":0.601,"z":0.612,"turn":5.3277,"scale":0.699995,"seed":8217786,"y":0.343245,"host":"perch"},
{"piece":"sign","x":0.584,"z":0.59,"turn":3.161277,"scale":0.533372,"seed":8254554,"y":0.343245,"host":"perch"},
{"piece":"poolstone","x":-0.593,"z":-0.42,"turn":3.996844,"scale":1.93,"seed":7983102,"y":0.318982},
{"piece":"poolstone","x":-0.855,"z":-0.714,"turn":4.372976,"scale":1.46,"seed":5336619,"y":0.384033},
{"piece":"poolstone","x":-0.438,"z":-0.681,"turn":5.929939,"scale":1.696,"seed":7134221,"y":0.358063},
{"piece":"poolstone","x":-0.273,"z":-0.28,"turn":2.345645,"scale":1.24,"seed":3588367,"y":0.312176},
{"piece":"poolstone","x":0.062,"z":-0.14,"turn":1.219184,"scale":1.392,"seed":6570275,"y":0.221197},
{"piece":"poolstone","x":-0.324,"z":0.14,"turn":0.405757,"scale":1.45,"seed":1243560,"y":0.05292},
{"piece":"poolstone","x":0.182,"z":0.25,"turn":4.13436,"scale":0.83,"seed":5561036,"y":0.0505},
{"piece":"poolstone","x":-0.44,"z":0.364,"turn":5.080699,"scale":1.22,"seed":961033,"y":0.047992},
{"piece":"poolstone","x":0.394,"z":0.617,"turn":2.332547,"scale":0.96,"seed":830571,"y":0.042426},
{"piece":"poolstone","x":0.895,"z":0.48,"turn":3.829475,"scale":1.65,"seed":3882949,"y":0.060363},
{"piece":"poolstone","x":1.07,"z":0.76,"turn":2.576264,"scale":1.24,"seed":3275864,"y":0.03928},
{"piece":"poolstone","x":-0.946,"z":0.865,"turn":0.653307,"scale":1.44,"seed":7733119,"y":0.03697},
{"piece":"poolstone","x":0.74,"z":1.934,"turn":0.634748,"scale":1.109,"seed":8356457,"y":0.012244},
{"piece":"poolstone","x":-0.524,"z":2.03,"turn":4.568726,"scale":1.55,"seed":7615113,"y":0.000137},
{"piece":"poolstone","x":0.58,"z":2.239,"turn":2.324317,"scale":1.31,"seed":1303434,"y":-0.049024},
{"piece":"poolstone","x":-0.298,"z":2.39,"turn":3.043591,"scale":1.889,"seed":7418739,"y":-0.090502},
{"piece":"poolstone","x":0.160681,"z":3.364766,"turn":4.162225,"scale":0.68111,"seed":7867675},
{"piece":"poolstone","x":0.712026,"z":3.719167,"turn":5.70628,"scale":0.910029,"seed":322130},
{"piece":"poolstone","x":-0.72681,"z":-0.139395,"turn":0.989486,"scale":1.055541,"seed":338176},
{"piece":"poolstone","x":0.982619,"z":3.514367,"turn":2.973398,"scale":0.965891,"seed":6425136},
{"piece":"poolstone","x":-1.047597,"z":0.872696,"turn":5.358211,"scale":1.288782,"seed":3112052},
{"piece":"poolstone","x":0.741465,"z":2.72998,"turn":2.588937,"scale":1.081216,"seed":1098970},
{"piece":"poolstone","x":-0.960439,"z":-0.4738,"turn":6.270256,"scale":0.893705,"seed":2235733},
{"piece":"poolstone","x":0.984717,"z":1.407052,"turn":5.837299,"scale":0.993108,"seed":4269938},
{"piece":"poolstone","x":-0.962115,"z":0.076428,"turn":1.678491,"scale":1.006838,"seed":2295243},
{"piece":"poolstone","x":-0.131307,"z":-1.174218,"turn":2.86485,"scale":0.749972,"seed":2415197},
{"piece":"poolstone","x":-0.134223,"z":3.589541,"turn":4.658709,"scale":1.037821,"seed":7399819},
{"piece":"poolstone","x":1.213431,"z":0.973357,"turn":5.14417,"scale":1.040429,"seed":3241954},
{"piece":"poolstone","x":-0.872776,"z":0.327685,"turn":5.745326,"scale":0.81944,"seed":7877983},
{"piece":"poolstone","x":0.530907,"z":2.14673,"turn":3.210703,"scale":1.072341,"seed":6097862},
{"piece":"poolstone","x":-1.367522,"z":-1.238249,"turn":4.736226,"scale":0.84097,"seed":5291839},
{"piece":"poolstone","x":0.801289,"z":0.421309,"turn":4.152323,"scale":0.869352,"seed":7794870},
{"piece":"poolstone","x":-0.598851,"z":-0.104704,"turn":5.223624,"scale":0.974784,"seed":4471043},
{"piece":"poolstone","x":1.148491,"z":1.737507,"turn":5.167963,"scale":1.260458,"seed":7109385},
{"piece":"poolstone","x":-0.871155,"z":1.087905,"turn":5.002106,"scale":0.882918,"seed":8553831},
{"piece":"poolstone","x":0.567513,"z":-0.009507,"turn":4.224308,"scale":1.080206,"seed":5637938},
{"piece":"poolstone","x":0.288951,"z":3.175912,"turn":0.699294,"scale":1.185416,"seed":8529927},
{"piece":"poolstone","x":0.001953,"z":-0.356829,"turn":1.493497,"scale":0.786762,"seed":2934178},
{"piece":"poolstone","x":-0.831593,"z":1.767203,"turn":3.487758,"scale":1.099902,"seed":3640495},
{"piece":"poolstone","x":0.892229,"z":3.092351,"turn":3.631934,"scale":1.070592,"seed":5345689},
{"piece":"poolstone","x":-0.774842,"z":0.52037,"turn":2.406404,"scale":1.196106,"seed":1803331},
{"piece":"poolstone","x":1.171985,"z":1.02314,"turn":2.078205,"scale":1.269403,"seed":5084145},
{"piece":"poolstone","x":-0.655295,"z":0.759728,"turn":5.287999,"scale":0.690259,"seed":4041636},
{"piece":"poolstone","x":0.803773,"z":0.322043,"turn":3.415121,"scale":1.171356,"seed":1831104},
{"piece":"poolstone","x":-0.815536,"z":0.582914,"turn":4.509189,"scale":0.859892,"seed":2833731},
{"piece":"poolstone","x":0.891355,"z":0.420332,"turn":1.5779,"scale":1.067144,"seed":7806394},
{"piece":"poolstone","x":-0.729424,"z":2.329119,"turn":0.223643,"scale":0.890581,"seed":2011326},
{"piece":"poolstone","x":0.995052,"z":1.886766,"turn":0.140914,"scale":1.091296,"seed":2498800},
{"piece":"poolstone","x":-1.2993,"z":1.296897,"turn":1.51802,"scale":0.736699,"seed":7868260},
{"piece":"poolstone","x":0.393849,"z":-0.074947,"turn":4.778855,"scale":1.303359,"seed":1192219},
{"piece":"poolstone","x":-1.428764,"z":-1.216708,"turn":2.881728,"scale":0.704346,"seed":751359},
{"piece":"poolstone","x":1.064734,"z":1.025337,"turn":0.894295,"scale":0.669399,"seed":8635277},
{"piece":"poolstone","x":-1.385495,"z":1.274918,"turn":2.874139,"scale":1.169058,"seed":4919862},
{"piece":"poolstone","x":-0.129044,"z":-1.100461,"turn":1.170963,"scale":0.997603,"seed":108290},
{"piece":"poolstone","x":-0.091478,"z":2.834392,"turn":5.585754,"scale":0.935298,"seed":637564},
{"piece":"poolstone","x":-0.271215,"z":-0.722833,"turn":2.277432,"scale":0.982331,"seed":2057456},
{"piece":"poolstone","x":-1.056554,"z":-1.501012,"turn":2.703868,"scale":0.702162,"seed":5689435},
{"piece":"pebbles","x":-0.492845,"z":0.079022,"turn":0.555421,"scale":2.547753,"seed":1641870},
{"piece":"pebbles","x":-0.478409,"z":-0.755527,"turn":0.461138,"scale":2.645792,"seed":4811833},
{"piece":"pebbles","x":-0.401424,"z":0.012221,"turn":4.386711,"scale":1.58968,"seed":2888869},
{"piece":"pebbles","x":0.483464,"z":1.819237,"turn":2.76256,"scale":2.938546,"seed":3383292},
{"piece":"pebbles","x":-0.459261,"z":2.111502,"turn":4.47471,"scale":1.701248,"seed":8596516},
{"piece":"pebbles","x":-0.130537,"z":-0.336639,"turn":3.941295,"scale":1.585531,"seed":2910974},
{"piece":"pebbles","x":-0.894005,"z":-0.438697,"turn":3.06959,"scale":1.393305,"seed":573430},
{"piece":"pebbles","x":-0.654241,"z":-1.154815,"turn":3.242515,"scale":1.458757,"seed":392828},
{"piece":"pebbles","x":-0.226478,"z":0.89376,"turn":0.517292,"scale":2.423709,"seed":6574510},
{"piece":"pebbles","x":1.231858,"z":1.077931,"turn":5.64262,"scale":2.55351,"seed":8684904},
{"piece":"pebbles","x":-0.177149,"z":2.634217,"turn":6.259191,"scale":2.269907,"seed":3177969},
{"piece":"pebbles","x":1.01765,"z":1.668914,"turn":3.196037,"scale":1.510272,"seed":223767},
{"piece":"pebbles","x":-0.735875,"z":-0.47686,"turn":4.108148,"scale":1.991593,"seed":2820294},
{"piece":"pebbles","x":-0.206774,"z":-0.564831,"turn":5.422919,"scale":1.698008,"seed":6910217},
{"piece":"pebbles","x":-0.360224,"z":-0.070352,"turn":1.52334,"scale":2.770657,"seed":1660209},
{"piece":"pebbles","x":0.8364,"z":2.761944,"turn":6.254235,"scale":1.71614,"seed":7964593},
{"piece":"pebbles","x":-0.405848,"z":0.573668,"turn":6.105854,"scale":1.828129,"seed":1252212},
{"piece":"pebbles","x":0.635506,"z":2.099344,"turn":3.495197,"scale":2.977924,"seed":8468737},
{"piece":"pebbles","x":-0.797903,"z":0.338793,"turn":4.809805,"scale":3.036959,"seed":3202139},
{"piece":"pebbles","x":-0.286163,"z":-0.736824,"turn":0.838096,"scale":2.895402,"seed":650768},
{"piece":"pebbles","x":-0.712442,"z":0.701982,"turn":0.014548,"scale":2.058673,"seed":4830959},
{"piece":"pebbles","x":0.173431,"z":0.06914,"turn":1.177466,"scale":2.2006,"seed":4055202},
{"piece":"pebbles","x":0.027254,"z":2.833358,"turn":3.651538,"scale":1.85296,"seed":1478367},
{"piece":"pebbles","x":0.263486,"z":2.164782,"turn":1.527539,"scale":2.653626,"seed":4507595},
{"piece":"pebbles","x":-1.057934,"z":-0.601435,"turn":1.227824,"scale":2.304693,"seed":7689912},
{"piece":"pebbles","x":0.463327,"z":1.398575,"turn":3.060929,"scale":2.866266,"seed":7268020},
{"piece":"pebbles","x":0.090495,"z":2.592079,"turn":1.593695,"scale":1.822833,"seed":5851154},
{"piece":"pebbles","x":-0.635899,"z":-1.048357,"turn":5.223165,"scale":1.911626,"seed":3376773},
{"piece":"pebbles","x":-0.483037,"z":-0.25929,"turn":2.850229,"scale":1.535063,"seed":2481682},
{"piece":"pebbles","x":0.980163,"z":0.529005,"turn":2.227071,"scale":1.348457,"seed":5291169},
{"piece":"pebbles","x":-0.359895,"z":2.089418,"turn":1.441507,"scale":2.296922,"seed":4520430},
{"piece":"pebbles","x":0.750621,"z":1.554139,"turn":5.206476,"scale":2.819239,"seed":5169688},
{"piece":"pebbles","x":-0.460252,"z":0.880953,"turn":5.202528,"scale":3.114035,"seed":4687677},
{"piece":"pebbles","x":-0.507113,"z":-0.709915,"turn":3.650691,"scale":2.998712,"seed":4650129},
{"piece":"pebbles","x":-0.606494,"z":-0.191973,"turn":4.345326,"scale":1.8563,"seed":1756354},
{"piece":"pebbles","x":-0.369818,"z":-1.241339,"turn":2.462258,"scale":2.984717,"seed":3039311},
{"piece":"pebbles","x":-0.25307,"z":0.306604,"turn":5.175885,"scale":1.519409,"seed":3006476},
{"piece":"pebbles","x":0.753718,"z":2.339225,"turn":1.491518,"scale":2.163621,"seed":6813814},
{"piece":"pebbles","x":-0.76669,"z":1.988724,"turn":0.946444,"scale":1.42896,"seed":8938529},
{"piece":"pebbles","x":0.387354,"z":2.208591,"turn":4.534229,"scale":1.476892,"seed":1592262},
{"piece":"pebbles","x":-0.924433,"z":0.999032,"turn":0.847583,"scale":2.064641,"seed":5037804},
{"piece":"pebbles","x":1.259868,"z":1.360167,"turn":2.471945,"scale":2.486666,"seed":7257888},
{"piece":"pebbles","x":-0.634564,"z":1.999215,"turn":3.246321,"scale":1.994174,"seed":1514078},
{"piece":"pebbles","x":0.560213,"z":0.07714,"turn":2.363944,"scale":2.159942,"seed":7625844},
{"piece":"pebbles","x":0.246704,"z":2.770403,"turn":0.256177,"scale":2.677587,"seed":2589140},
{"piece":"pebbles","x":0.572563,"z":2.190149,"turn":5.770803,"scale":1.457056,"seed":6163545},
{"piece":"pebbles","x":0.045818,"z":2.549016,"turn":1.867044,"scale":2.901539,"seed":3765066},
{"piece":"pebbles","x":0.581465,"z":0.951099,"turn":3.981687,"scale":2.213739,"seed":1902574},
{"piece":"pebbles","x":-0.667601,"z":1.968314,"turn":2.451603,"scale":1.985781,"seed":6145836},
{"piece":"pebbles","x":0.434779,"z":0.083707,"turn":0.184406,"scale":3.021421,"seed":4121335},
{"piece":"pebbles","x":-0.686156,"z":-0.287217,"turn":3.659957,"scale":3.049499,"seed":507887},
{"piece":"pebbles","x":-0.460651,"z":-0.562274,"turn":1.205367,"scale":2.604261,"seed":5882398},
{"piece":"pebbles","x":-0.995831,"z":-0.614252,"turn":2.043888,"scale":1.421979,"seed":8348571},
{"piece":"pebbles","x":0.320565,"z":-0.154235,"turn":2.88699,"scale":3.089842,"seed":176129},
{"piece":"pebbles","x":-0.639016,"z":-0.291562,"turn":0.795328,"scale":1.566957,"seed":4534542},
{"piece":"pebbles","x":0.613644,"z":2.961607,"turn":4.551258,"scale":2.885431,"seed":4760347},
{"piece":"pebbles","x":-1.095329,"z":1.259926,"turn":1.142946,"scale":1.509253,"seed":4215607},
{"piece":"pebbles","x":0.795752,"z":1.124261,"turn":3.714981,"scale":1.853094,"seed":2337224},
{"piece":"pebbles","x":-0.337335,"z":0.36525,"turn":6.223994,"scale":1.8944,"seed":4670727},
{"piece":"pebbles","x":0.925987,"z":0.634513,"turn":1.377623,"scale":2.861277,"seed":5595822},
{"piece":"pebbles","x":-1.271022,"z":-0.909008,"turn":1.907846,"scale":2.900036,"seed":7744919},
{"piece":"pebbles","x":0.750783,"z":0.605338,"turn":1.929788,"scale":2.402781,"seed":3157826},
{"piece":"pebbles","x":-0.935284,"z":-0.678294,"turn":4.791906,"scale":2.121657,"seed":4715780},
{"piece":"watercress","x":-0.487893,"z":2.48643,"turn":3.432646,"scale":1.080557,"seed":7602322},
{"piece":"watercress","x":0.939176,"z":2.897954,"turn":4.189114,"scale":1.208378,"seed":195533},
{"piece":"watercress","x":-0.865045,"z":0.515306,"turn":1.470556,"scale":1.007936,"seed":8811504},
{"piece":"watercress","x":0.695499,"z":2.121512,"turn":3.413904,"scale":0.848741,"seed":8596553},
{"piece":"watercress","x":-0.970571,"z":-0.478006,"turn":1.623033,"scale":1.032039,"seed":3419465},
{"piece":"watercress","x":1.38496,"z":1.110049,"turn":4.487028,"scale":0.897275,"seed":7992505},
{"piece":"watercress","x":-1.211764,"z":-0.668725,"turn":5.749515,"scale":0.918715,"seed":2477019},
{"piece":"watercress","x":0.965774,"z":0.245103,"turn":4.595987,"scale":0.89635,"seed":4479509},
{"piece":"watercress","x":-1.072003,"z":-0.627702,"turn":2.395541,"scale":1.217457,"seed":4544370},
{"piece":"watercress","x":0.099215,"z":-0.377739,"turn":5.715778,"scale":1.146124,"seed":5646249},
{"piece":"watercress","x":-1.505817,"z":-1.180374,"turn":3.037282,"scale":0.899288,"seed":5235813},
{"piece":"watercress","x":-0.089876,"z":-1.484335,"turn":2.883787,"scale":1.174275,"seed":7789312},
{"piece":"watercress","x":-0.430866,"z":2.565399,"turn":2.114689,"scale":1.092717,"seed":7819355},
{"piece":"watercress","x":-0.286169,"z":-0.84445,"turn":2.645092,"scale":1.079281,"seed":8632016},
{"piece":"watercress","x":-1.473991,"z":-0.977167,"turn":4.579106,"scale":0.976246,"seed":6053645},
{"piece":"watercress","x":1.366717,"z":1.466718,"turn":2.556116,"scale":1.10348,"seed":8168560},
{"piece":"watercress","x":-0.6745,"z":2.389762,"turn":5.706521,"scale":1.15698,"seed":5510012},
{"piece":"watercress","x":-1.187362,"z":-1.531985,"turn":4.751252,"scale":0.994127,"seed":7405145},
{"piece":"watercress","x":0.047408,"z":2.886579,"turn":3.408879,"scale":0.80364,"seed":5349909},
{"piece":"watercress","x":0.32598,"z":-0.12313,"turn":0.489198,"scale":0.863354,"seed":5804906},
{"piece":"watercress","x":-0.982742,"z":0.539219,"turn":5.613086,"scale":0.915977,"seed":5673419},
{"piece":"watercress","x":1.23648,"z":0.887045,"turn":2.920535,"scale":1.214176,"seed":5002233},
{"piece":"watercress","x":-1.216363,"z":1.372417,"turn":2.271995,"scale":0.706789,"seed":8201051},
{"piece":"watercress","x":-0.194623,"z":-0.924297,"turn":0.56175,"scale":0.778299,"seed":8900635},
{"piece":"watercress","x":0.101475,"z":2.952867,"turn":2.194009,"scale":1.095942,"seed":3322720},
{"piece":"watercress","x":0.874566,"z":2.684194,"turn":3.319978,"scale":0.945547,"seed":5507111},
{"piece":"watercress","x":-0.960523,"z":0.964383,"turn":1.99906,"scale":0.923445,"seed":4974161},
{"piece":"watercress","x":1.205906,"z":0.867473,"turn":4.55088,"scale":1.216679,"seed":8514401},
{"piece":"watercress","x":-0.884816,"z":0.080576,"turn":4.016835,"scale":1.045938,"seed":7709519},
{"piece":"watercress","x":0.289776,"z":-0.220846,"turn":5.379996,"scale":1.122848,"seed":5747090},
{"piece":"watercress","x":-0.962335,"z":0.769392,"turn":0.445345,"scale":1.028646,"seed":7922055},
{"piece":"watercress","x":-0.124597,"z":-1.558776,"turn":0.960065,"scale":0.987173,"seed":2217862},
{"piece":"watercress","x":-0.823374,"z":0.421496,"turn":4.212608,"scale":1.044393,"seed":7309048},
{"piece":"watercress","x":-0.068127,"z":-1.537925,"turn":2.971849,"scale":0.71542,"seed":3146344},
{"piece":"watercress","x":-1.028219,"z":0.779315,"turn":4.372779,"scale":0.839026,"seed":7377295},
{"piece":"watercress","x":0.902126,"z":1.984544,"turn":3.562444,"scale":0.853149,"seed":4635084},
{"piece":"watercress","x":-1.14687,"z":-0.714152,"turn":3.212294,"scale":0.785202,"seed":1618897},
{"piece":"watercress","x":0.8271,"z":2.701674,"turn":0.423198,"scale":0.946749,"seed":8181580},
{"piece":"watercress","x":-1.505829,"z":-0.93147,"turn":0.249723,"scale":1.197099,"seed":4004859},
{"piece":"watercress","x":0.85846,"z":1.93522,"turn":4.269838,"scale":1.125616,"seed":4029541},
{"piece":"watercress","x":-0.650947,"z":2.351207,"turn":3.600002,"scale":1.173385,"seed":3239066},
{"piece":"watercress","x":0.084301,"z":-0.373114,"turn":4.314378,"scale":1.136276,"seed":3015969},
{"piece":"watercress","x":-1.402116,"z":-1.390293,"turn":5.802057,"scale":1.129378,"seed":2753994},
{"piece":"watercress","x":0.921539,"z":2.363285,"turn":1.176167,"scale":0.923238,"seed":8910160},
{"piece":"watercress","x":-1.284223,"z":1.274063,"turn":0.155301,"scale":1.06557,"seed":1402822},
{"piece":"watercress","x":1.454494,"z":1.224941,"turn":6.255952,"scale":0.764868,"seed":8561194},
{"piece":"watercress","x":-1.022717,"z":0.955653,"turn":1.99376,"scale":1.086359,"seed":4672133},
{"piece":"liverwort","x":-0.748262,"z":2.155309,"turn":1.660062,"scale":0.931417,"seed":4663222},
{"piece":"velvet","x":1.004776,"z":2.991801,"turn":0.85686,"scale":1.139318,"seed":5376515},
{"piece":"velvet","x":-1.128842,"z":-0.22987,"turn":3.788162,"scale":0.821077,"seed":4348121},
{"piece":"velvet","x":0.157327,"z":-0.483174,"turn":5.199742,"scale":0.759827,"seed":381357},
{"piece":"liverwort","x":-0.248908,"z":3.411269,"turn":3.593536,"scale":1.160173,"seed":2533173},
{"piece":"velvet","x":0.943138,"z":3.813988,"turn":3.211223,"scale":0.94815,"seed":3103909},
{"piece":"velvet","x":-0.315353,"z":3.800259,"turn":2.655444,"scale":0.730634,"seed":462377},
{"piece":"velvet","x":0.247781,"z":-1.561525,"turn":1.531266,"scale":0.757526,"seed":1908552},
{"piece":"liverwort","x":-0.39468,"z":3.899407,"turn":1.47645,"scale":1.061463,"seed":8402541},
{"piece":"velvet","x":1.252964,"z":0.21882,"turn":2.321148,"scale":1.266568,"seed":6701348},
{"piece":"velvet","x":-1.152505,"z":-0.005984,"turn":3.83764,"scale":1.003985,"seed":5623376},
{"piece":"velvet","x":1.308457,"z":3.502666,"turn":0.241692,"scale":1.28667,"seed":394809},
{"piece":"liverwort","x":-0.852382,"z":2.498507,"turn":1.190594,"scale":0.724327,"seed":8364109},
{"piece":"velvet","x":1.26851,"z":0.606881,"turn":1.590602,"scale":1.064267,"seed":5023269},
{"piece":"velvet","x":-1.041664,"z":0.330036,"turn":1.076396,"scale":1.230624,"seed":7011002},
{"piece":"velvet","x":1.27274,"z":3.450699,"turn":4.489764,"scale":0.729262,"seed":8785280},
{"piece":"liverwort","x":-1.097455,"z":-0.229567,"turn":4.509745,"scale":0.854479,"seed":4322868},
{"piece":"velvet","x":1.65431,"z":1.359189,"turn":3.046404,"scale":0.769247,"seed":2259383},
{"piece":"velvet","x":0.067862,"z":3.27537,"turn":3.019773,"scale":1.252048,"seed":3512393},
{"piece":"velvet","x":-0.019202,"z":-0.895807,"turn":3.267723,"scale":0.779217,"seed":8728424},
{"piece":"liverwort","x":-0.976283,"z":1.850999,"turn":1.968288,"scale":1.006539,"seed":213416},
{"piece":"velvet","x":1.192379,"z":0.656966,"turn":0.887933,"scale":0.692703,"seed":2272059},
{"piece":"velvet","x":-1.29272,"z":1.526815,"turn":3.600944,"scale":1.103904,"seed":4834261},
{"piece":"velvet","x":0.038028,"z":-1.186195,"turn":0.543721,"scale":1.009709,"seed":8133536},
{"piece":"liverwort","x":-0.894223,"z":2.431616,"turn":3.918291,"scale":1.071377,"seed":6317100},
{"piece":"velvet","x":-0.207807,"z":-0.78818,"turn":2.351124,"scale":1.301793,"seed":3149597},
{"piece":"velvet","x":-0.735404,"z":2.533449,"turn":3.874179,"scale":1.036463,"seed":6554245},
{"piece":"velvet","x":0.981178,"z":4.02779,"turn":3.357016,"scale":1.023222,"seed":1103771},
{"piece":"liverwort","x":0.106445,"z":3.105094,"turn":5.739378,"scale":0.929889,"seed":197399},
{"piece":"velvet","x":1.144333,"z":2.902062,"turn":0.146817,"scale":1.052892,"seed":5873472},
{"piece":"velvet","x":-0.990366,"z":2.307641,"turn":3.092165,"scale":1.296791,"seed":2931139},
{"piece":"velvet","x":1.194815,"z":0.737686,"turn":4.375897,"scale":1.098563,"seed":1434790},
{"piece":"liverwort","x":-0.975696,"z":2.31368,"turn":1.193492,"scale":1.106045,"seed":3191055},
{"piece":"velvet","x":1.523954,"z":1.415395,"turn":2.444349,"scale":0.78987,"seed":4303857},
{"piece":"velvet","x":-1.139024,"z":1.908178,"turn":2.644938,"scale":0.902201,"seed":5328102},
{"piece":"velvet","x":1.174939,"z":2.61932,"turn":2.214491,"scale":0.88172,"seed":955024},
{"piece":"liverwort","x":-1.07475,"z":-0.268913,"turn":2.72291,"scale":0.949182,"seed":6396726},
{"piece":"velvet","x":1.107543,"z":1.970503,"turn":3.594458,"scale":1.093979,"seed":8993513},
{"piece":"velvet","x":-0.236229,"z":2.969641,"turn":3.787743,"scale":1.062471,"seed":3559427},
{"piece":"velvet","x":0.9955,"z":2.369796,"turn":0.977785,"scale":0.898054,"seed":1176416},
{"piece":"liverwort","x":-0.256732,"z":3.762612,"turn":1.507562,"scale":0.904203,"seed":5221120},
{"piece":"velvet","x":0.970239,"z":2.111777,"turn":0.188573,"scale":1.147958,"seed":7448401},
{"piece":"velvet","x":-1.464877,"z":-1.388073,"turn":1.012631,"scale":0.949158,"seed":462884},
{"piece":"velvet","x":1.436432,"z":0.846779,"turn":3.164608,"scale":0.706628,"seed":5321094},
{"piece":"liverwort","x":-0.985349,"z":0.287745,"turn":5.234618,"scale":1.106432,"seed":2474882},
{"piece":"velvet","x":1.161543,"z":3.379261,"turn":4.237169,"scale":1.097424,"seed":7313790},
{"piece":"velvet","x":-1.59618,"z":-1.209391,"turn":0.892943,"scale":0.992678,"seed":1919654},
{"piece":"velvet","x":1.311871,"z":3.084609,"turn":4.96754,"scale":0.915308,"seed":4668069},
{"piece":"liverwort","x":-0.162998,"z":2.919188,"turn":1.059706,"scale":1.219466,"seed":6686322},
{"piece":"velvet","x":0.11706,"z":-0.972825,"turn":4.309168,"scale":0.773648,"seed":6719716},
{"piece":"velvet","x":-1.287848,"z":1.574582,"turn":2.532386,"scale":0.845271,"seed":3081431},
{"piece":"velvet","x":0.835185,"z":4.167524,"turn":3.765467,"scale":0.999382,"seed":725178},
{"piece":"liverwort","x":-0.403952,"z":3.57489,"turn":5.237256,"scale":1.255896,"seed":4934612},
{"piece":"velvet","x":0.659313,"z":-0.14125,"turn":3.409403,"scale":1.244064,"seed":121209},
{"piece":"velvet","x":-1.066407,"z":1.732365,"turn":3.282677,"scale":0.998999,"seed":4947736},
{"piece":"velvet","x":-0.153278,"z":-0.729008,"turn":2.015563,"scale":0.817985,"seed":3583741},
{"piece":"liverwort","x":-1.763023,"z":-1.077694,"turn":0.300829,"scale":0.981023,"seed":6097958},
{"piece":"velvet","x":1.06615,"z":2.719076,"turn":2.279362,"scale":0.698839,"seed":3330827},
{"piece":"velvet","x":-0.878849,"z":2.259116,"turn":2.355832,"scale":0.800087,"seed":3983038},
{"piece":"velvet","x":1.181318,"z":3.695431,"turn":1.128942,"scale":0.84955,"seed":3722193},
{"piece":"liverwort","x":-1.214967,"z":0.358708,"turn":0.409717,"scale":0.819574,"seed":7796952},
{"piece":"velvet","x":-0.014922,"z":-1.157167,"turn":4.025288,"scale":1.040995,"seed":3721478},
{"piece":"velvet","x":-0.996346,"z":-0.094567,"turn":2.478739,"scale":0.875394,"seed":1295539},
{"piece":"velvet","x":1.229953,"z":3.422515,"turn":1.762919,"scale":0.821423,"seed":5951580},
{"piece":"liverwort","x":-0.297123,"z":3.558951,"turn":5.242372,"scale":0.770283,"seed":2432326},
{"piece":"velvet","x":0.275876,"z":-0.499343,"turn":0.981851,"scale":0.7639,"seed":6516935},
{"piece":"velvet","x":-1.251672,"z":0.158066,"turn":3.747925,"scale":1.098909,"seed":5255989},
{"piece":"velvet","x":1.103671,"z":0.419251,"turn":4.623011,"scale":1.298763,"seed":1592812},
{"piece":"liverwort","x":-1.644145,"z":-1.154896,"turn":2.664424,"scale":1.261854,"seed":2856853},
{"piece":"velvet","x":1.276961,"z":3.303894,"turn":3.035835,"scale":1.117423,"seed":1841253},
{"piece":"velvet","x":-1.508645,"z":-1.424981,"turn":4.560473,"scale":0.931301,"seed":8333569},
{"piece":"velvet","x":0.114519,"z":-1.575157,"turn":1.989235,"scale":0.994254,"seed":5605303},
{"piece":"liverwort","x":-0.411226,"z":3.936762,"turn":4.279658,"scale":1.28894,"seed":4615843},
{"piece":"velvet","x":0.493348,"z":-0.209363,"turn":3.668776,"scale":1.233185,"seed":106673},
{"piece":"velvet","x":-1.099554,"z":1.608485,"turn":1.651115,"scale":1.035804,"seed":1045713},
{"piece":"velvet","x":1.440751,"z":1.12736,"turn":1.683563,"scale":0.952092,"seed":505691},
{"piece":"liverwort","x":-1.038754,"z":0.502856,"turn":3.451817,"scale":0.8515,"seed":2275714},
{"piece":"velvet","x":1.406129,"z":1.09892,"turn":4.368091,"scale":1.098311,"seed":1129762},
{"piece":"velvet","x":-0.15752,"z":3.125384,"turn":3.879231,"scale":0.76978,"seed":5227710},
{"piece":"velvet","x":0.207042,"z":-0.934583,"turn":3.220027,"scale":1.072343,"seed":1218962},
{"piece":"liverwort","x":-1.229387,"z":1.087887,"turn":3.57676,"scale":1.060402,"seed":8115660},
{"piece":"velvet","x":0.983762,"z":2.782869,"turn":4.879124,"scale":0.743087,"seed":2313418},
{"piece":"velvet","x":-0.978074,"z":1.805054,"turn":0.233228,"scale":0.878758,"seed":1898983},
{"piece":"velvet","x":0.057828,"z":-1.518124,"turn":0.733239,"scale":0.719024,"seed":2204582},
{"piece":"liverwort","x":-1.228194,"z":1.801822,"turn":0.69783,"scale":1.294389,"seed":2614891},
{"piece":"velvet","x":-0.001645,"z":-0.972273,"turn":3.059332,"scale":0.719225,"seed":7847493},
{"piece":"velvet","x":-0.597021,"z":2.60358,"turn":5.56562,"scale":0.836914,"seed":940301},
{"piece":"velvet","x":1.097943,"z":3.047617,"turn":0.940882,"scale":1.098537,"seed":8840593},
{"piece":"liverwort","x":-1.643316,"z":-0.910218,"turn":5.057248,"scale":1.172307,"seed":6180048},
{"piece":"velvet","x":1.26527,"z":0.936833,"turn":1.186655,"scale":1.151072,"seed":305717},
{"piece":"velvet","x":-0.996978,"z":-0.012206,"turn":2.837854,"scale":0.910952,"seed":3697671},
{"piece":"velvet","x":1.361731,"z":1.781831,"turn":0.785074,"scale":1.161813,"seed":4055226},
{"piece":"liverwort","x":-1.665927,"z":-0.898122,"turn":3.401048,"scale":1.161708,"seed":3706106},
{"piece":"velvet","x":0.906888,"z":3.766392,"turn":0.054292,"scale":0.776031,"seed":1947831},
{"piece":"velvet","x":-0.48629,"z":4.126678,"turn":0.600729,"scale":0.769259,"seed":1217305},
{"piece":"velvet","x":1.182465,"z":3.459152,"turn":3.455293,"scale":1.004661,"seed":3107238},
{"piece":"liverwort","x":-0.905936,"z":1.955709,"turn":4.266905,"scale":0.848976,"seed":4406433},
{"piece":"velvet","x":1.414176,"z":1.476469,"turn":5.707744,"scale":0.923845,"seed":8137758},
{"piece":"velvet","x":-1.106001,"z":-1.643708,"turn":0.900771,"scale":1.033705,"seed":3837923},
{"piece":"velvet","x":1.343329,"z":0.967145,"turn":0.436769,"scale":1.104892,"seed":5250249},
{"piece":"liverwort","x":-1.213363,"z":0.678281,"turn":3.281698,"scale":1.284716,"seed":3609742},
{"piece":"velvet","x":1.314091,"z":3.421382,"turn":0.703204,"scale":1.211744,"seed":4606615},
{"piece":"velvet","x":-1.590786,"z":-1.214758,"turn":2.302087,"scale":1.208886,"seed":3006380},
{"piece":"velvet","x":1.298846,"z":0.648991,"turn":3.005739,"scale":1.09759,"seed":8982220},
{"piece":"liverwort","x":-0.29928,"z":3.572118,"turn":5.689133,"scale":1.073875,"seed":4779234},
{"piece":"velvet","x":1.127168,"z":1.862484,"turn":5.051126,"scale":0.773675,"seed":7355670},
{"piece":"velvet","x":-1.30784,"z":0.636903,"turn":5.765253,"scale":1.253931,"seed":8831690},
{"piece":"velvet","x":0.062945,"z":-0.501773,"turn":1.057651,"scale":1.118324,"seed":7811585},
{"piece":"liverwort","x":-1.157544,"z":-0.647007,"turn":0.281629,"scale":1.099245,"seed":6632635},
{"piece":"velvet","x":1.255251,"z":1.656454,"turn":4.692547,"scale":0.80789,"seed":2222008},
{"piece":"velvet","x":-1.038957,"z":-0.015246,"turn":0.411875,"scale":1.033016,"seed":719825},
{"piece":"velvet","x":1.579887,"z":1.454947,"turn":1.034161,"scale":1.211671,"seed":8219272},
{"piece":"liverwort","x":-1.235858,"z":-1.75934,"turn":0.313347,"scale":1.147695,"seed":3252064},
{"piece":"velvet","x":-0.110229,"z":-0.884273,"turn":1.71702,"scale":0.997574,"seed":809190},
{"piece":"velvet","x":-1.645538,"z":-1.152832,"turn":4.904172,"scale":0.774693,"seed":3371316},
{"piece":"velvet","x":1.246285,"z":0.576969,"turn":4.229875,"scale":0.85508,"seed":4771703},
{"piece":"liverwort","x":-0.976651,"z":0.598398,"turn":4.361695,"scale":0.859834,"seed":8499785},
{"piece":"velvet","x":0.799195,"z":4.215509,"turn":1.588248,"scale":0.805213,"seed":3891562},
{"piece":"velvet","x":-1.569835,"z":-0.856593,"turn":6.173729,"scale":1.01444,"seed":6764810},
{"piece":"velvet","x":0.447572,"z":-0.255273,"turn":1.176275,"scale":1.184479,"seed":800278},
{"piece":"liverwort","x":-1.437089,"z":1.446315,"turn":5.000578,"scale":0.910735,"seed":4985974},
{"piece":"velvet","x":-0.21768,"z":-0.759072,"turn":1.514643,"scale":1.187573,"seed":7186692},
{"piece":"velvet","x":-1.257155,"z":-0.618305,"turn":3.293436,"scale":1.144288,"seed":8378224},
{"piece":"velvet","x":0.221173,"z":-1.550188,"turn":6.066221,"scale":1.176053,"seed":7737917},
{"piece":"liverwort","x":-0.868306,"z":2.036513,"turn":1.053315,"scale":1.155913,"seed":3336221},
{"piece":"velvet","x":0.982513,"z":3.230211,"turn":3.13306,"scale":0.811798,"seed":8057741},
{"piece":"velvet","x":-0.842874,"z":-0.2431,"turn":4.044476,"scale":1.209344,"seed":4957585},
{"piece":"spume","x":-0.242497,"z":-0.398798,"turn":5.946322,"scale":0.881955,"seed":227720,"y":0.401915,"host":"brook"},
{"piece":"spume","x":0.178776,"z":0.285672,"turn":5.118532,"scale":0.864437,"seed":4857247,"y":0.133115,"host":"brook"},
{"piece":"spume","x":-0.516734,"z":-1.548258,"turn":0.244675,"scale":0.714793,"seed":7116593,"y":0.610948,"host":"brook"},
{"piece":"spume","x":-0.099041,"z":2.437056,"turn":0.611365,"scale":0.997664,"seed":6223320,"y":-0.018986,"host":"brook"},
{"piece":"spume","x":-0.206235,"z":-0.417467,"turn":5.730477,"scale":0.915517,"seed":3771671,"y":0.402326,"host":"brook"},
{"piece":"spume","x":-0.066905,"z":0.310809,"turn":4.130759,"scale":0.82929,"seed":7315793,"y":0.132562,"host":"brook"},
{"piece":"spume","x":-0.675896,"z":-1.519372,"turn":0.535478,"scale":1.063755,"seed":7296286,"y":0.610312,"host":"brook"},
{"piece":"spume","x":0.08545,"z":2.507994,"turn":0.387191,"scale":1.01372,"seed":361101,"y":-0.034739,"host":"brook"},
{"piece":"spume","x":-0.418376,"z":-0.399946,"turn":0.649686,"scale":0.673002,"seed":6931137,"y":0.401941,"host":"brook"},
{"piece":"spume","x":-0.180705,"z":0.273067,"turn":2.309924,"scale":0.993981,"seed":4170619,"y":0.133393,"host":"brook"},
{"piece":"spume","x":-0.85585,"z":-1.433005,"turn":0.781189,"scale":0.88381,"seed":5062619,"y":0.608412,"host":"brook"},
{"piece":"spume","x":0.401105,"z":2.435646,"turn":4.725565,"scale":0.704009,"seed":3332673,"y":-0.018644,"host":"brook"},
{"piece":"spume","x":-0.391751,"z":-0.425058,"turn":2.355764,"scale":0.756201,"seed":3747448,"y":0.402493,"host":"brook"},
{"piece":"spume","x":-0.224466,"z":0.212208,"turn":2.939453,"scale":0.69009,"seed":1677681,"y":0.134731,"host":"brook"},
{"piece":"spume","x":-0.871085,"z":-1.522986,"turn":1.079154,"scale":0.998526,"seed":5071306,"y":0.610392,"host":"brook"},
{"piece":"spume","x":0.368162,"z":2.495719,"turn":5.277959,"scale":0.641425,"seed":2223814,"y":-0.03224,"host":"brook"},
{"piece":"spume","x":-0.204564,"z":-0.41584,"turn":0.080511,"scale":0.796949,"seed":1615849,"y":0.40229,"host":"brook"},
{"piece":"spume","x":0.178384,"z":0.135499,"turn":1.032759,"scale":0.742072,"seed":8931556,"y":0.136419,"host":"brook"},
{"piece":"spume","x":-0.537199,"z":-1.571854,"turn":5.504442,"scale":1.007406,"seed":1129329,"y":0.611467,"host":"brook"},
{"piece":"spume","x":0.456447,"z":2.573336,"turn":2.382211,"scale":1.070108,"seed":26687,"y":-0.046061,"host":"brook"},
{"piece":"spume","x":-0.468452,"z":-0.415663,"turn":6.070806,"scale":1.053601,"seed":8421923,"y":0.402287,"host":"brook"},
{"piece":"spume","x":0.12401,"z":0.17295,"turn":5.361311,"scale":0.839694,"seed":1347444,"y":0.135595,"host":"brook"},
{"piece":"spume","x":-0.81114,"z":-1.455929,"turn":0.35122,"scale":1.044818,"seed":2486012,"y":0.608916,"host":"brook"},
{"piece":"needles","x":-0.925702,"z":1.376752,"turn":1.375961,"scale":0.861425,"seed":3466505,"y":0.106711,"host":"brook"},
{"piece":"needles","x":-0.750231,"z":1.752131,"turn":1.489293,"scale":0.775506,"seed":6400673,"y":0.098453,"host":"brook"},
{"piece":"needles","x":-1.358818,"z":-1.189913,"turn":1.614331,"scale":0.56135,"seed":1070878,"y":0.600664,"host":"brook"},
{"piece":"needles","x":1.033168,"z":1.043934,"turn":0.915095,"scale":0.59681,"seed":5870167,"y":0.114033,"host":"brook"},
{"piece":"needles","x":0.567186,"z":2.121182,"turn":0.932577,"scale":0.568082,"seed":7170614,"y":0.062438,"host":"brook"},
{"piece":"needles","x":-0.943242,"z":1.345862,"turn":0.725641,"scale":0.777202,"seed":5082272,"y":0.107391,"host":"brook"},
{"piece":"needles","x":-0.739297,"z":1.797522,"turn":0.971378,"scale":0.708301,"seed":1933131,"y":0.097455,"host":"brook"},
{"piece":"needles","x":-1.308098,"z":-1.253225,"turn":1.779252,"scale":0.836326,"seed":7418237,"y":0.602057,"host":"brook"},
{"piece":"needles","x":0.998138,"z":0.997132,"turn":0.351134,"scale":0.81795,"seed":3483063,"y":0.115063,"host":"brook"},
{"piece":"needles","x":0.567173,"z":2.140786,"turn":1.285753,"scale":0.596646,"seed":4384000,"y":0.057746,"host":"brook"},
{"piece":"needles","x":-0.832724,"z":1.501824,"turn":0.261923,"scale":0.872149,"seed":500771,"y":0.10396,"host":"brook"},
{"piece":"needles","x":-0.72415,"z":1.837346,"turn":1.002971,"scale":0.622628,"seed":6763867,"y":0.096578,"host":"brook"},
{"piece":"needles","x":-1.413904,"z":-1.085887,"turn":1.340361,"scale":0.510084,"seed":6431519,"y":0.598376,"host":"brook"},
{"piece":"needles","x":0.950908,"z":0.891915,"turn":0.965872,"scale":0.551648,"seed":8428750,"y":0.117378,"host":"brook"},
{"piece":"needles","x":0.577256,"z":2.185629,"turn":1.502034,"scale":0.718213,"seed":7534481,"y":0.046364,"host":"brook"},
{"piece":"needles","x":-0.85685,"z":1.469345,"turn":0.597108,"scale":0.704126,"seed":5197829,"y":0.104674,"host":"brook"},
{"piece":"needles","x":-0.745875,"z":1.773161,"turn":1.636542,"scale":0.571831,"seed":8164526,"y":0.09799,"host":"brook"},
{"piece":"needles","x":-1.383885,"z":-1.153554,"turn":1.3088,"scale":0.623867,"seed":271959,"y":0.599864,"host":"brook"},
{"piece":"needles","x":0.986278,"z":0.978119,"turn":1.042807,"scale":0.579836,"seed":8583084,"y":0.115481,"host":"brook"},
{"piece":"needles","x":0.567522,"z":2.144866,"turn":0.322053,"scale":0.551493,"seed":2457406,"y":0.056746,"host":"brook"},
{"piece":"needles","x":-0.832404,"z":1.502277,"turn":1.540793,"scale":0.641387,"seed":2844596,"y":0.10395,"host":"brook"},
{"piece":"needles","x":-0.716193,"z":1.853741,"turn":1.692898,"scale":0.51396,"seed":6465725,"y":0.096218,"host":"brook"},
{"piece":"needles","x":-1.374069,"z":-1.168596,"turn":0.947289,"scale":0.595239,"seed":8572297,"y":0.600195,"host":"brook"},
{"piece":"needles","x":1.017235,"z":1.023874,"turn":0.867319,"scale":0.64386,"seed":3204957,"y":0.114475,"host":"brook"},
{"piece":"dew","x":-1.485461,"z":0.179664,"turn":0.330773,"scale":1.367103,"seed":609582,"host":"fern","y":1.143341},
{"piece":"dew","x":-0.82733,"z":-0.224761,"turn":0.330773,"scale":1.365925,"seed":1382466,"host":"fern","y":0.784455},
{"piece":"dew","x":-1.7537,"z":0.33717,"turn":0.330773,"scale":1.090015,"seed":6076485,"host":"fern","y":0.704747},
{"piece":"dew","x":-1.154256,"z":0.66652,"turn":0.330773,"scale":1.322982,"seed":6292304,"host":"fern","y":0.825705},
{"piece":"dew","x":-1.493867,"z":0.407942,"turn":0.330773,"scale":0.958949,"seed":4866225,"host":"fern","y":0.953349},
{"piece":"dew","x":-1.266795,"z":-0.123235,"turn":0.330773,"scale":1.296652,"seed":5460949,"host":"fern","y":0.945317},
{"piece":"dew","x":-1.7537,"z":0.33717,"turn":0.330773,"scale":1.284197,"seed":1805550,"host":"fern","y":0.704747},
{"piece":"dew","x":-0.695425,"z":1.628986,"turn":5.682687,"scale":1.098602,"seed":2330942,"host":"fern","y":0.53998},
{"piece":"dew","x":-1.224807,"z":1.297577,"turn":5.682687,"scale":1.04559,"seed":4574365,"host":"fern","y":0.532248},
{"piece":"dew","x":-1.224807,"z":1.297577,"turn":5.682687,"scale":1.264713,"seed":4822050,"host":"fern","y":0.532248},
{"piece":"dew","x":-1.224735,"z":1.29875,"turn":5.682687,"scale":1.163121,"seed":3700254,"host":"fern","y":0.534413},
{"piece":"dew","x":-1.226381,"z":1.299415,"turn":5.682687,"scale":1.251379,"seed":499324,"host":"fern","y":0.532706},
{"piece":"dew","x":-1.032429,"z":1.922621,"turn":5.682687,"scale":1.363271,"seed":4980290,"host":"fern","y":0.479149},
{"piece":"dew","x":-0.842641,"z":1.318872,"turn":5.682687,"scale":1.00817,"seed":8468102,"host":"fern","y":0.704338},
{"piece":"dew","x":1.685691,"z":0.264676,"turn":0.750012,"scale":1.311268,"seed":4134429,"host":"fern","y":0.793139},
{"piece":"dew","x":1.686799,"z":0.263339,"turn":0.750012,"scale":1.280827,"seed":4673988,"host":"fern","y":0.790816},
{"piece":"dew","x":1.509505,"z":-0.007248,"turn":0.750012,"scale":0.994849,"seed":7003717,"host":"fern","y":1.100819},
{"piece":"dew","x":1.686799,"z":0.263339,"turn":0.750012,"scale":1.048333,"seed":5838405,"host":"fern","y":0.790816},
{"piece":"dew","x":1.660204,"z":0.23321,"turn":0.750012,"scale":1.133382,"seed":310262,"host":"fern","y":0.783181},
{"piece":"dew","x":1.200132,"z":0.591282,"turn":0.750012,"scale":1.036292,"seed":3538370,"host":"fern","y":0.649417},
{"piece":"dew","x":0.95502,"z":-0.248576,"turn":0.750012,"scale":1.109389,"seed":4473320,"host":"fern","y":0.724108},
{"piece":"dew","x":-1.748347,"z":1.066605,"turn":3.63698,"scale":0.966446,"seed":2047650,"host":"fern","y":0.787461},
{"piece":"dew","x":-1.625729,"z":0.543797,"turn":3.63698,"scale":1.281167,"seed":8029447,"host":"fern","y":0.893908},
{"piece":"dew","x":-1.74812,"z":1.027135,"turn":3.63698,"scale":1.412283,"seed":7977012,"host":"fern","y":0.777888},
{"piece":"dew","x":-2.069405,"z":0.394354,"turn":3.63698,"scale":1.283053,"seed":7739167,"host":"fern","y":1.015292},
{"piece":"dew","x":-1.751948,"z":0.792966,"turn":3.63698,"scale":1.152708,"seed":7852235,"host":"fern","y":1.009101},
{"piece":"dew","x":-1.774598,"z":0.257809,"turn":3.63698,"scale":1.354582,"seed":7372971,"host":"fern","y":0.721561},
{"piece":"dew","x":-2.335113,"z":1.064062,"turn":3.63698,"scale":1.357228,"seed":3410615,"host":"fern","y":0.687612},
{"piece":"dew","x":1.648842,"z":0.964119,"turn":4.019863,"scale":0.960525,"seed":5523961,"host":"fern","y":0.984606},
{"piece":"dew","x":2.027252,"z":1.765808,"turn":4.019863,"scale":0.977676,"seed":7619009,"host":"fern","y":0.748938},
{"piece":"dew","x":1.642209,"z":1.665588,"turn":4.019863,"scale":1.001784,"seed":7175111,"host":"fern","y":0.868163},
{"piece":"dew","x":1.642209,"z":1.665588,"turn":4.019863,"scale":1.217993,"seed":5040182,"host":"fern","y":0.868163},
{"piece":"dew","x":1.508417,"z":1.365249,"turn":4.019863,"scale":1.224201,"seed":7738113,"host":"fern","y":1.056374},
{"piece":"dew","x":1.649814,"z":0.962407,"turn":4.019863,"scale":1.370724,"seed":7073084,"host":"fern","y":0.982431},
{"piece":"dew","x":1.651618,"z":0.963169,"turn":4.019863,"scale":1.334075,"seed":755555,"host":"fern","y":0.984616},
{"piece":"dew","x":-1.403528,"z":-1.850125,"turn":4.981166,"scale":1.401169,"seed":6798707,"host":"fern","y":1.091849},
{"piece":"dew","x":-1.116277,"z":-1.928345,"turn":4.981166,"scale":1.188171,"seed":8375442,"host":"fern","y":1.228008},
{"piece":"dew","x":-0.959171,"z":-1.538944,"turn":4.981166,"scale":1.071932,"seed":622992,"host":"fern","y":1.234792},
{"piece":"dew","x":-1.403528,"z":-1.850125,"turn":4.981166,"scale":1.005016,"seed":4867502,"host":"fern","y":1.091849},
{"piece":"dew","x":-1.116277,"z":-1.928345,"turn":4.981166,"scale":1.245291,"seed":3309504,"host":"fern","y":1.228008},
{"piece":"dew","x":-1.109115,"z":-1.313829,"turn":4.981166,"scale":1.237348,"seed":6558001,"host":"fern","y":1.052967},
{"piece":"dew","x":-1.5359,"z":-1.571605,"turn":4.981166,"scale":1.309593,"seed":4740021,"host":"fern","y":0.979216},
{"piece":"dew","x":-0.422831,"z":-1.685904,"turn":4.856867,"scale":1.43139,"seed":3404952,"host":"fern","y":0.940703},
{"piece":"dew","x":-0.23093,"z":-1.351133,"turn":4.856867,"scale":1.384833,"seed":903362,"host":"fern","y":0.802577},
{"piece":"dew","x":0.11077,"z":-1.575696,"turn":4.856867,"scale":1.02633,"seed":8864014,"host":"fern","y":0.86312},
{"piece":"dew","x":-0.046356,"z":-1.739216,"turn":4.856867,"scale":1.121185,"seed":6744068,"host":"fern","y":0.973777},
{"piece":"dew","x":-0.104166,"z":-1.455954,"turn":4.856867,"scale":1.346327,"seed":4897250,"host":"fern","y":0.92895},
{"piece":"dew","x":-0.423288,"z":-1.68711,"turn":4.856867,"scale":1.038195,"seed":5712916,"host":"fern","y":0.939777},
{"piece":"dew","x":-0.102695,"z":-1.456517,"turn":4.856867,"scale":1.19523,"seed":8241216,"host":"fern","y":0.928373},
{"piece":"dew","x":0.885685,"z":-1.233869,"turn":5.545263,"scale":1.06553,"seed":5798116,"host":"fern","y":1.465577},
{"piece":"dew","x":0.657966,"z":-0.70196,"turn":5.545263,"scale":0.988048,"seed":5055473,"host":"fern","y":1.123066},
{"piece":"dew","x":1.460847,"z":-1.082689,"turn":5.545263,"scale":1.003626,"seed":7790057,"host":"fern","y":1.020348},
{"piece":"dew","x":0.873768,"z":-1.210872,"turn":5.545263,"scale":1.138892,"seed":6155616,"host":"fern","y":1.438048},
{"piece":"dew","x":1.222749,"z":-0.688158,"turn":5.545263,"scale":1.150822,"seed":6773914,"host":"fern","y":1.172364},
{"piece":"dew","x":0.636661,"z":-0.649025,"turn":5.545263,"scale":1.117203,"seed":4719935,"host":"fern","y":1.131253},
{"piece":"dew","x":1.220668,"z":-0.719921,"turn":5.545263,"scale":1.339701,"seed":4773996,"host":"fern","y":1.160565},
{"piece":"dew","x":0.635986,"z":2.680356,"turn":0.517757,"scale":1.229431,"seed":5202292,"host":"fern","y":0.436605},
{"piece":"dew","x":1.151754,"z":2.984238,"turn":0.517757,"scale":1.195003,"seed":1456776,"host":"fern","y":0.400652},
{"piece":"dew","x":0.908265,"z":2.415363,"turn":0.517757,"scale":1.155759,"seed":3124894,"host":"fern","y":0.335561},
{"piece":"dew","x":0.63663,"z":2.678436,"turn":0.517757,"scale":1.369357,"seed":8911987,"host":"fern","y":0.437154},
{"piece":"dew","x":0.907135,"z":2.415611,"turn":0.517757,"scale":1.209711,"seed":7819195,"host":"fern","y":0.337133},
{"piece":"dew","x":0.63663,"z":2.678436,"turn":0.517757,"scale":1.013807,"seed":7303243,"host":"fern","y":0.437154},
{"piece":"dew","x":0.920025,"z":2.977902,"turn":0.517757,"scale":1.229918,"seed":8479035,"host":"fern","y":0.491494},
{"piece":"dew","x":-1.258249,"z":2.90214,"turn":0.189071,"scale":1.108698,"seed":3697888,"host":"fern","y":0.562871},
{"piece":"dew","x":-0.657506,"z":3.224955,"turn":0.189071,"scale":1.062472,"seed":8051755,"host":"fern","y":0.3739},
{"piece":"dew","x":-0.767256,"z":3.090822,"turn":0.189071,"scale":1.092801,"seed":3200486,"host":"fern","y":0.559331},
{"piece":"dew","x":-1.227069,"z":2.773489,"turn":0.189071,"scale":1.017155,"seed":4128733,"host":"fern","y":0.383662},
{"piece":"dew","x":-0.767256,"z":3.090822,"turn":0.189071,"scale":1.328999,"seed":8361378,"host":"fern","y":0.559331},
{"piece":"dew","x":-0.870596,"z":3.223077,"turn":0.189071,"scale":1.365017,"seed":6248869,"host":"fern","y":0.697824},
{"piece":"dew","x":-1.258249,"z":2.90214,"turn":0.189071,"scale":1.2535,"seed":206498,"host":"fern","y":0.562871},
{"piece":"dew","x":2.983621,"z":1.655625,"turn":4.326055,"scale":1.407839,"seed":7092457,"host":"fern","y":0.689463},
{"piece":"dew","x":2.589579,"z":1.552606,"turn":4.326055,"scale":1.13878,"seed":7106698,"host":"fern","y":0.810848},
{"piece":"dew","x":2.589579,"z":1.552606,"turn":4.326055,"scale":0.969313,"seed":1011588,"host":"fern","y":0.810848},
{"piece":"dew","x":2.952554,"z":1.94677,"turn":4.326055,"scale":1.416289,"seed":8691113,"host":"fern","y":0.811577},
{"piece":"dew","x":2.370501,"z":1.691214,"turn":4.326055,"scale":1.277571,"seed":983431,"host":"fern","y":0.664362},
{"piece":"dew","x":2.426939,"z":1.909105,"turn":4.326055,"scale":0.990994,"seed":5338648,"host":"fern","y":0.95236},
{"piece":"dew","x":2.426939,"z":1.909105,"turn":4.326055,"scale":1.43812,"seed":7162213,"host":"fern","y":0.95236},
{"piece":"dew","x":-2.207164,"z":2.235041,"turn":1.968532,"scale":1.013431,"seed":6087927,"host":"fern","y":0.799045},
{"piece":"dew","x":-3.015197,"z":1.815056,"turn":1.968532,"scale":1.200333,"seed":8064246,"host":"fern","y":0.842301},
{"piece":"dew","x":-3.015197,"z":1.815056,"turn":1.968532,"scale":1.115385,"seed":6030743,"host":"fern","y":0.842301},
{"piece":"dew","x":-2.763014,"z":2.01583,"turn":1.968532,"scale":1.265321,"seed":3791962,"host":"fern","y":1.017411},
{"piece":"dew","x":-2.57449,"z":2.250625,"turn":1.968532,"scale":1.328144,"seed":2196017,"host":"fern","y":0.899645},
{"piece":"dew","x":-2.20346,"z":1.540597,"turn":1.968532,"scale":1.067758,"seed":5319983,"host":"fern","y":0.937281},
{"piece":"dew","x":-2.57449,"z":2.250625,"turn":1.968532,"scale":1.079068,"seed":2904555,"host":"fern","y":0.899645},
{"piece":"dew","x":0.138784,"z":3.190631,"turn":0.392524,"scale":1.386695,"seed":8656293,"host":"fern","y":0.266971},
{"piece":"dew","x":-0.008142,"z":3.583171,"turn":0.392524,"scale":1.004396,"seed":8607987,"host":"fern","y":0.287052},
{"piece":"dew","x":-0.098949,"z":3.268862,"turn":0.392524,"scale":1.005372,"seed":2477795,"host":"fern","y":0.193668},
{"piece":"dew","x":-0.098282,"z":3.267484,"turn":0.392524,"scale":1.039242,"seed":5296594,"host":"fern","y":0.193918},
{"piece":"dew","x":0.249326,"z":3.531685,"turn":0.392524,"scale":1.269201,"seed":5765630,"host":"fern","y":0.318674},
{"piece":"dew","x":-0.02405,"z":3.363964,"turn":0.392524,"scale":1.011086,"seed":3415616,"host":"fern","y":0.340487},
{"piece":"dew","x":0.120428,"z":3.701682,"turn":0.392524,"scale":1.27963,"seed":5556166,"host":"fern","y":0.192545},
{"piece":"poolstone","x":-0.59,"z":1.281,"turn":0.118,"scale":1.24,"seed":7717,"y":0.076},
{"piece":"damselfly","x":-0.59,"z":1.281,"turn":0.984,"scale":1,"seed":247,"y":0.185652,"host":"poolstone"},
{"piece":"damselfly","x":1.660204,"z":0.23321,"turn":1.460012,"scale":1,"seed":4880662,"host":"fern","y":0.785518},
{"piece":"damselfly","x":-2.330736,"z":0.575425,"turn":4.34698,"scale":1,"seed":7307232,"host":"fern","y":0.798526},
{"piece":"damselfly","x":1.503937,"z":1.333383,"turn":4.729863,"scale":1,"seed":474123,"host":"fern","y":1.043813},
{"piece":"damselfly","x":-1.271612,"z":-1.4776,"turn":5.691166,"scale":1,"seed":4715948,"host":"fern","y":1.115371},
{"piece":"liverwort","x":-0.873293,"z":0.366322,"turn":3.577835,"scale":1.360668,"seed":8494845},
{"piece":"liverwort","x":-0.866718,"z":0.347885,"turn":4.44399,"scale":1.272751,"seed":5429856},
{"piece":"liverwort","x":-0.885752,"z":0.350769,"turn":2.579106,"scale":1.301557,"seed":5101843},
{"piece":"liverwort","x":-0.86167,"z":0.337674,"turn":0.134392,"scale":1.159315,"seed":850270},
{"piece":"liverwort","x":-0.882949,"z":0.350816,"turn":1.16981,"scale":1.394913,"seed":243635},
{"piece":"liverwort","x":1.277129,"z":1.260852,"turn":5.010942,"scale":1.474123,"seed":2574882},
{"piece":"liverwort","x":1.272509,"z":1.234618,"turn":6.212785,"scale":1.250291,"seed":3758790},
{"piece":"liverwort","x":1.290363,"z":1.251925,"turn":2.296096,"scale":1.234847,"seed":8136678},
{"piece":"liverwort","x":1.259582,"z":1.236008,"turn":4.171478,"scale":1.181155,"seed":1950442},
{"piece":"liverwort","x":1.256039,"z":1.246023,"turn":4.4995,"scale":1.512357,"seed":4196230},
{"piece":"liverwort","x":-0.731479,"z":1.88218,"turn":5.083153,"scale":1.420431,"seed":6170744},
{"piece":"liverwort","x":-0.727751,"z":1.889558,"turn":5.902028,"scale":1.336538,"seed":3891331},
{"piece":"liverwort","x":-0.730245,"z":1.905077,"turn":3.923649,"scale":1.490127,"seed":5785196},
{"piece":"liverwort","x":-0.704839,"z":1.900103,"turn":2.453257,"scale":1.327525,"seed":3864868},
{"piece":"liverwort","x":-0.700425,"z":1.910991,"turn":5.386317,"scale":1.169533,"seed":7458897},
{"piece":"liverwort","x":0.782407,"z":2.524044,"turn":6.03821,"scale":1.280234,"seed":3482989},
{"piece":"liverwort","x":0.791057,"z":2.527739,"turn":5.188696,"scale":1.465795,"seed":2504990},
{"piece":"liverwort","x":0.778945,"z":2.523495,"turn":3.368983,"scale":1.236488,"seed":3560381},
{"piece":"liverwort","x":0.751936,"z":2.540375,"turn":4.181829,"scale":1.193153,"seed":2941436},
{"piece":"liverwort","x":0.749324,"z":2.535723,"turn":4.98457,"scale":1.50666,"seed":4887147},
{"piece":"liverwort","x":0.379689,"z":-0.61824,"turn":1.473498,"scale":1.391699,"seed":2805696},
{"piece":"liverwort","x":0.394023,"z":-0.608224,"turn":1.086355,"scale":1.243884,"seed":2294615},
{"piece":"liverwort","x":0.36132,"z":-0.600987,"turn":5.946881,"scale":1.449947,"seed":624742},
{"piece":"liverwort","x":0.345549,"z":-0.599349,"turn":1.912733,"scale":1.162916,"seed":4157978},
{"piece":"liverwort","x":0.36763,"z":-0.624289,"turn":5.006384,"scale":1.450298,"seed":7481998},
{"piece":"velvet","x":-2.851092,"z":4.415524,"turn":3.009701,"scale":0.98564,"seed":7189055},
{"piece":"velvet","x":-2.390837,"z":4.797613,"turn":3.804432,"scale":1.051586,"seed":5212351},
{"piece":"velvet","x":-2.681048,"z":4.598939,"turn":2.210592,"scale":0.958768,"seed":3078781},
{"piece":"velvet","x":-2.80888,"z":4.641859,"turn":4.454516,"scale":1.342826,"seed":6100741},
{"piece":"velvet","x":-2.878251,"z":4.556455,"turn":5.550539,"scale":1.308321,"seed":3202598},
{"piece":"velvet","x":-2.67839,"z":2.531479,"turn":0.612194,"scale":0.961778,"seed":2634205},
{"piece":"velvet","x":-2.837002,"z":2.135985,"turn":3.451918,"scale":1.211362,"seed":7191394},
{"piece":"velvet","x":-2.797646,"z":2.333389,"turn":3.096084,"scale":1.30562,"seed":6128487},
{"piece":"velvet","x":-2.621044,"z":2.063085,"turn":0.162011,"scale":0.933738,"seed":6927504},
{"piece":"velvet","x":-2.343431,"z":2.110767,"turn":0.113892,"scale":1.241636,"seed":4859006},
{"piece":"velvet","x":4.347357,"z":-3.241821,"turn":1.941304,"scale":1.447387,"seed":8080973},
{"piece":"velvet","x":4.267676,"z":-2.89603,"turn":2.831428,"scale":1.118278,"seed":6421425},
{"piece":"velvet","x":4.475529,"z":-3.176276,"turn":6.157372,"scale":0.945894,"seed":6815669},
{"piece":"velvet","x":4.300122,"z":-2.877345,"turn":1.822471,"scale":1.297612,"seed":2181512},
{"piece":"velvet","x":4.087406,"z":-3.004391,"turn":3.749949,"scale":1.216371,"seed":35368},
{"piece":"velvet","x":-2.649016,"z":-0.309697,"turn":3.878364,"scale":1.057329,"seed":1463916},
{"piece":"velvet","x":-2.578854,"z":-0.593472,"turn":1.320168,"scale":1.231468,"seed":8710532},
{"piece":"velvet","x":-1.960659,"z":-0.429778,"turn":4.428926,"scale":1.368768,"seed":2054385},
{"piece":"velvet","x":-2.149175,"z":-0.436905,"turn":0.995594,"scale":1.386774,"seed":806307},
{"piece":"velvet","x":-2.620606,"z":-0.796962,"turn":2.828417,"scale":1.346163,"seed":6033196},
{"piece":"velvet","x":1.893154,"z":-4.799702,"turn":1.684049,"scale":1.137487,"seed":3621859},
{"piece":"velvet","x":1.762596,"z":-4.774432,"turn":1.574203,"scale":0.961217,"seed":1075945},
{"piece":"velvet","x":1.977448,"z":-4.49784,"turn":0.319233,"scale":1.209694,"seed":1908053},
{"piece":"velvet","x":1.527361,"z":-4.665564,"turn":1.188041,"scale":1.063231,"seed":5246516},
{"piece":"velvet","x":1.65089,"z":-4.567406,"turn":2.512786,"scale":0.870607,"seed":1626866},
{"piece":"velvet","x":-2.332912,"z":-4.908819,"turn":5.352931,"scale":1.199967,"seed":4833343},
{"piece":"velvet","x":-1.788732,"z":-4.552017,"turn":2.023349,"scale":1.367144,"seed":2615698},
{"piece":"velvet","x":-2.261495,"z":-4.463276,"turn":3.055414,"scale":1.333347,"seed":2664463},
{"piece":"velvet","x":-2.404019,"z":-4.416612,"turn":0.060955,"scale":0.858954,"seed":8828909},
{"piece":"velvet","x":-2.444755,"z":-4.370886,"turn":2.084516,"scale":1.346999,"seed":3412795},
{"piece":"velvet","x":4.869534,"z":-4.817309,"turn":4.086797,"scale":1.088343,"seed":58658},
{"piece":"velvet","x":4.659917,"z":-4.377447,"turn":3.600519,"scale":0.860063,"seed":8033841},
{"piece":"velvet","x":4.821534,"z":-4.698791,"turn":2.122613,"scale":1.015435,"seed":8601998},
{"piece":"velvet","x":4.848842,"z":-4.515129,"turn":4.624974,"scale":0.894819,"seed":4959858},
{"piece":"velvet","x":4.618789,"z":-4.705951,"turn":5.548294,"scale":1.356525,"seed":6946989},
{"piece":"velvet","x":-2.478054,"z":0.149479,"turn":1.660933,"scale":1.35152,"seed":652542},
{"piece":"velvet","x":-1.895408,"z":-0.337564,"turn":0.58015,"scale":0.938397,"seed":4890964},
{"piece":"velvet","x":-2.50001,"z":-0.277046,"turn":5.348703,"scale":1.196035,"seed":4387836},
{"piece":"velvet","x":-2.407941,"z":0.130576,"turn":4.603986,"scale":0.862738,"seed":5384053},
{"piece":"velvet","x":-2.522501,"z":0.300512,"turn":1.247108,"scale":1.222167,"seed":3001484},
{"piece":"velvet","x":4.899894,"z":-3.093091,"turn":1.680419,"scale":0.965223,"seed":1150093},
{"piece":"velvet","x":4.279149,"z":-2.696025,"turn":2.723341,"scale":0.890215,"seed":2319320},
{"piece":"velvet","x":4.811561,"z":-2.944473,"turn":4.324849,"scale":1.037926,"seed":891015},
{"piece":"velvet","x":4.417147,"z":-3.296988,"turn":5.732502,"scale":0.886304,"seed":3942368},
{"piece":"velvet","x":4.690172,"z":-3.224351,"turn":0.377374,"scale":1.108626,"seed":8136035},
{"piece":"velvet","x":-0.55706,"z":-3.318552,"turn":2.002019,"scale":1.410786,"seed":2852124},
{"piece":"velvet","x":-1.006371,"z":-3.768756,"turn":2.664265,"scale":1.39491,"seed":4611094},
{"piece":"velvet","x":-1.009112,"z":-3.27029,"turn":4.473284,"scale":1.022881,"seed":3327611},
{"piece":"velvet","x":-0.917067,"z":-3.577612,"turn":0.30345,"scale":0.983703,"seed":4688871},
{"piece":"velvet","x":-0.791171,"z":-3.263553,"turn":5.943284,"scale":1.360533,"seed":2069847},
{"piece":"velvet","x":3.399738,"z":0.137869,"turn":3.592915,"scale":1.389428,"seed":5398989},
{"piece":"velvet","x":3.406211,"z":-0.008505,"turn":3.469413,"scale":1.073148,"seed":3791395},
{"piece":"velvet","x":3.171624,"z":-0.111808,"turn":1.173561,"scale":0.961504,"seed":5940571},
{"piece":"velvet","x":3.318058,"z":0.116943,"turn":0.343565,"scale":1.136708,"seed":6164318},
{"piece":"velvet","x":2.936597,"z":0.022361,"turn":4.608816,"scale":1.093263,"seed":4535200},
{"piece":"velvet","x":-4.871936,"z":4.556325,"turn":1.720128,"scale":1.225178,"seed":2175278},
{"piece":"velvet","x":-4.856798,"z":4.283258,"turn":2.712659,"scale":1.134939,"seed":2756608},
{"piece":"velvet","x":-4.652862,"z":4.297544,"turn":1.983807,"scale":1.226656,"seed":1663465},
{"piece":"velvet","x":-4.794113,"z":4.278451,"turn":5.669531,"scale":1.07573,"seed":4410482},
{"piece":"velvet","x":-4.404594,"z":4.811331,"turn":5.26041,"scale":1.246429,"seed":8512615},
{"piece":"velvet","x":1.063572,"z":-3.23774,"turn":1.419194,"scale":0.864204,"seed":8272777},
{"piece":"velvet","x":1.049417,"z":-3.174632,"turn":2.393323,"scale":1.09481,"seed":297561},
{"piece":"velvet","x":0.579319,"z":-2.996427,"turn":4.994314,"scale":1.166727,"seed":3575768},
{"piece":"velvet","x":0.605761,"z":-2.764507,"turn":6.23573,"scale":0.942775,"seed":8872933},
{"piece":"velvet","x":0.823274,"z":-3.175466,"turn":1.972778,"scale":0.855662,"seed":6512934},
{"piece":"velvet","x":2.928268,"z":-3.200088,"turn":3.493424,"scale":1.340428,"seed":1178763},
{"piece":"velvet","x":2.604914,"z":-3.205023,"turn":2.969046,"scale":0.99277,"seed":5139051},
{"piece":"velvet","x":2.709541,"z":-3.439631,"turn":1.910508,"scale":0.985728,"seed":8664817},
{"piece":"velvet","x":2.803863,"z":-2.922473,"turn":0.279213,"scale":0.911897,"seed":698120},
{"piece":"velvet","x":2.93867,"z":-3.332566,"turn":1.437769,"scale":1.222669,"seed":2029049},
{"piece":"velvet","x":-2.384693,"z":-2.769392,"turn":0.968322,"scale":1.345505,"seed":5299244},
{"piece":"velvet","x":-2.203534,"z":-2.451567,"turn":1.73585,"scale":1.056987,"seed":7345960},
{"piece":"velvet","x":-2.298387,"z":-2.560017,"turn":4.0357,"scale":0.85826,"seed":3503619},
{"piece":"velvet","x":-2.76191,"z":-2.468194,"turn":5.425437,"scale":1.114451,"seed":3653305},
{"piece":"velvet","x":-2.092466,"z":-2.394572,"turn":5.813899,"scale":1.273401,"seed":8300631},
{"piece":"velvet","x":-2.399915,"z":-3.093176,"turn":3.11807,"scale":0.898287,"seed":8588907},
{"piece":"velvet","x":-2.475045,"z":-2.948372,"turn":3.316937,"scale":1.376063,"seed":4445199},
{"piece":"velvet","x":-2.441585,"z":-2.642889,"turn":1.798102,"scale":0.863321,"seed":3674457},
{"piece":"velvet","x":-2.769116,"z":-3.018162,"turn":5.662113,"scale":0.9394,"seed":6933270},
{"piece":"velvet","x":-2.765843,"z":-3.188728,"turn":5.418681,"scale":0.854888,"seed":1554166},
{"piece":"velvet","x":2.40648,"z":2.123069,"turn":5.835764,"scale":1.434511,"seed":6631824},
{"piece":"velvet","x":2.197354,"z":2.271614,"turn":5.604291,"scale":1.426833,"seed":8867337},
{"piece":"velvet","x":2.155989,"z":1.974147,"turn":6.221907,"scale":1.166016,"seed":6433553},
{"piece":"velvet","x":2.343962,"z":2.44136,"turn":2.866668,"scale":1.322049,"seed":460896},
{"piece":"velvet","x":2.146609,"z":2.028739,"turn":3.934103,"scale":1.427093,"seed":8556823},
{"piece":"velvet","x":2.131464,"z":-4.667679,"turn":0.63922,"scale":0.987831,"seed":4307256},
{"piece":"velvet","x":2.183355,"z":-4.34422,"turn":2.084142,"scale":1.393085,"seed":510066},
{"piece":"velvet","x":2.264716,"z":-4.788519,"turn":0.611602,"scale":1.135312,"seed":7480503},
{"piece":"velvet","x":2.199926,"z":-4.62512,"turn":2.871004,"scale":1.030048,"seed":7374189},
{"piece":"velvet","x":2.2917,"z":-4.513624,"turn":3.483524,"scale":1.097136,"seed":2933868},
{"piece":"velvet","x":3.667717,"z":-4.1323,"turn":3.024758,"scale":1.249358,"seed":5552235},
{"piece":"velvet","x":3.467519,"z":-4.180809,"turn":0.484796,"scale":1.190582,"seed":1971087},
{"piece":"velvet","x":3.323665,"z":-3.762925,"turn":6.121418,"scale":0.96666,"seed":128862},
{"piece":"velvet","x":3.780492,"z":-4.14788,"turn":2.695471,"scale":1.380867,"seed":6877097},
{"piece":"velvet","x":3.393385,"z":-3.840347,"turn":5.464378,"scale":1.409097,"seed":554557},
{"piece":"velvet","x":1.446614,"z":2.779529,"turn":1.92195,"scale":1.068384,"seed":8794399},
{"piece":"velvet","x":1.062836,"z":2.525073,"turn":1.070294,"scale":1.048745,"seed":903217},
{"piece":"velvet","x":1.397734,"z":2.413915,"turn":1.769425,"scale":1.232605,"seed":7738079},
{"piece":"velvet","x":0.922227,"z":2.517787,"turn":0.335981,"scale":0.946308,"seed":3510693},
{"piece":"velvet","x":1.170665,"z":2.739413,"turn":1.251148,"scale":1.07114,"seed":8502463},
{"piece":"velvet","x":3.068888,"z":0.134937,"turn":4.540444,"scale":1.109995,"seed":6932970},
{"piece":"velvet","x":2.858916,"z":0.38962,"turn":1.328523,"scale":1.119258,"seed":6777776},
{"piece":"velvet","x":2.957947,"z":0.063996,"turn":1.576532,"scale":1.25554,"seed":148175},
{"piece":"velvet","x":2.504142,"z":-0.126733,"turn":4.160553,"scale":1.107208,"seed":7249009},
{"piece":"velvet","x":2.797774,"z":-0.038617,"turn":1.108624,"scale":1.40614,"seed":31125},
{"piece":"velvet","x":1.297206,"z":-3.613398,"turn":5.399833,"scale":1.38636,"seed":8588831},
{"piece":"velvet","x":1.121525,"z":-2.940625,"turn":1.619826,"scale":1.070148,"seed":3929254},
{"piece":"velvet","x":1.45097,"z":-3.043784,"turn":4.597877,"scale":1.136811,"seed":4777340},
{"piece":"velvet","x":1.115178,"z":-3.269008,"turn":2.855314,"scale":1.400722,"seed":856661},
{"piece":"velvet","x":1.551827,"z":-3.197594,"turn":3.110475,"scale":1.392819,"seed":1404743},
{"piece":"velvet","x":3.654916,"z":-4.212796,"turn":0.847738,"scale":1.038196,"seed":4908935},
{"piece":"velvet","x":3.445414,"z":-4.520928,"turn":5.454759,"scale":1.368181,"seed":4466964},
{"piece":"velvet","x":3.755661,"z":-4.732369,"turn":2.038972,"scale":1.009364,"seed":5884444},
{"piece":"velvet","x":3.152549,"z":-4.203441,"turn":3.216929,"scale":0.953545,"seed":3122521},
{"piece":"velvet","x":3.423398,"z":-4.567801,"turn":1.949089,"scale":1.289138,"seed":4598725},
{"piece":"velvet","x":-4.295643,"z":2.428019,"turn":5.663119,"scale":1.054447,"seed":1370478},
{"piece":"velvet","x":-4.533682,"z":2.298028,"turn":5.199525,"scale":1.279194,"seed":2049384},
{"piece":"velvet","x":-4.280563,"z":2.233473,"turn":3.791898,"scale":1.286038,"seed":2026289},
{"piece":"velvet","x":-4.628382,"z":2.000848,"turn":6.011471,"scale":1.028996,"seed":8552392},
{"piece":"velvet","x":-4.767876,"z":2.285148,"turn":0.205316,"scale":1.228983,"seed":7822776},
{"piece":"moss","x":0.311187,"z":-0.905995,"turn":5.983234,"scale":0.935668,"seed":5852435},
{"piece":"moss","x":0.107786,"z":-0.871516,"turn":0.813244,"scale":1.100353,"seed":2709533},
{"piece":"moss","x":0.593431,"z":-1.097098,"turn":1.83784,"scale":0.963255,"seed":6256041},
{"piece":"moss","x":0.083218,"z":-1.218074,"turn":2.351633,"scale":0.899528,"seed":1308743},
{"piece":"moss","x":1.080112,"z":2.824951,"turn":4.25086,"scale":0.82751,"seed":5996636},
{"piece":"moss","x":1.290853,"z":2.877659,"turn":0.462381,"scale":0.984885,"seed":989951},
{"piece":"moss","x":0.973108,"z":3.19476,"turn":1.819663,"scale":0.899361,"seed":6356504},
{"piece":"moss","x":1.208982,"z":3.052706,"turn":5.485183,"scale":1.012667,"seed":8814739},
{"piece":"moss","x":2.549533,"z":2.427319,"turn":6.088765,"scale":1.17462,"seed":1977559},
{"piece":"moss","x":2.475755,"z":2.823388,"turn":1.397112,"scale":1.148341,"seed":6180830},
{"piece":"moss","x":2.822582,"z":2.685406,"turn":4.170868,"scale":0.791864,"seed":2659034},
{"piece":"moss","x":2.375733,"z":2.751108,"turn":0.618223,"scale":0.896747,"seed":2761480},
{"piece":"moss","x":4.842713,"z":-3.786669,"turn":4.506669,"scale":1.15704,"seed":7437665},
{"piece":"moss","x":4.794745,"z":-3.644865,"turn":2.771852,"scale":1.069647,"seed":6723735},
{"piece":"moss","x":4.910241,"z":-3.614624,"turn":1.180334,"scale":0.901148,"seed":1012207},
{"piece":"moss","x":4.277344,"z":-4.197134,"turn":0.174328,"scale":0.977758,"seed":4579205},
{"piece":"moss","x":1.103083,"z":-0.870821,"turn":4.409836,"scale":0.786879,"seed":7852158},
{"piece":"moss","x":0.706816,"z":-0.921274,"turn":1.707483,"scale":0.783843,"seed":8646017},
{"piece":"moss","x":0.634519,"z":-1.140906,"turn":2.647022,"scale":1.062397,"seed":3050209},
{"piece":"moss","x":0.328375,"z":-0.687321,"turn":2.460372,"scale":0.990195,"seed":7702022},
{"piece":"moss","x":-4.193209,"z":-2.069771,"turn":2.011412,"scale":0.841324,"seed":6218710},
{"piece":"moss","x":-4.631951,"z":-2.430502,"turn":5.645694,"scale":0.96072,"seed":6246024},
{"piece":"moss","x":-4.481973,"z":-2.433588,"turn":4.510303,"scale":0.719961,"seed":617640},
{"piece":"moss","x":-4.668917,"z":-2.110546,"turn":3.224671,"scale":1.19547,"seed":4170821},
{"piece":"moss","x":-4.033065,"z":-3.52879,"turn":4.893472,"scale":0.844664,"seed":5363403},
{"piece":"moss","x":-4.303482,"z":-3.059086,"turn":0.818136,"scale":1.077837,"seed":7996920},
{"piece":"moss","x":-3.506814,"z":-3.213266,"turn":5.941921,"scale":0.971533,"seed":1812972},
{"piece":"moss","x":-4.150391,"z":-3.602984,"turn":2.078783,"scale":0.768156,"seed":6182697},
{"piece":"moss","x":3.018621,"z":-2.088627,"turn":1.179503,"scale":0.968087,"seed":1771605},
{"piece":"moss","x":2.565971,"z":-1.816226,"turn":0.395152,"scale":0.936696,"seed":1412632},
{"piece":"moss","x":2.47851,"z":-1.517486,"turn":5.253713,"scale":0.874225,"seed":6960227},
{"piece":"moss","x":2.589303,"z":-1.947483,"turn":3.821761,"scale":0.730123,"seed":7337130},
{"piece":"moss","x":-0.91447,"z":3.963627,"turn":0.791265,"scale":0.918275,"seed":3325384},
{"piece":"moss","x":-1.07706,"z":3.651082,"turn":6.120523,"scale":0.747792,"seed":4548660},
{"piece":"moss","x":-0.534362,"z":3.806281,"turn":1.300678,"scale":0.956524,"seed":3836185},
{"piece":"moss","x":-0.674593,"z":4.467642,"turn":0.924033,"scale":0.712927,"seed":7287424},
{"piece":"moss","x":3.200287,"z":4.086821,"turn":5.379209,"scale":0.818922,"seed":1494750},
{"piece":"moss","x":2.723891,"z":4.447458,"turn":3.645108,"scale":1.038186,"seed":8292061},
{"piece":"moss","x":2.590687,"z":4.1374,"turn":0.640159,"scale":0.787685,"seed":2144277},
{"piece":"moss","x":2.605937,"z":4.582294,"turn":6.118577,"scale":0.938174,"seed":1476086},
{"piece":"moss","x":-1.026369,"z":-2.063254,"turn":1.132484,"scale":0.716439,"seed":5490697},
{"piece":"moss","x":-0.704236,"z":-1.997079,"turn":4.179088,"scale":0.790769,"seed":3053337},
{"piece":"tuft","x":-3.38975,"z":-3.33485,"turn":4.725335,"scale":1.244518,"seed":2711864},
{"piece":"tuft","x":-3.519257,"z":-2.591068,"turn":2.84025,"scale":1.031134,"seed":7537040},
{"piece":"tuft","x":-2.583489,"z":-2.304597,"turn":1.835609,"scale":1.315993,"seed":4309180},
{"piece":"tuft","x":-3.353664,"z":-2.982248,"turn":3.305943,"scale":1.084432,"seed":8717883},
{"piece":"tuft","x":-3.505474,"z":-3.276978,"turn":4.783546,"scale":1.272018,"seed":3317009},
{"piece":"tuft","x":-2.759837,"z":-2.412777,"turn":2.853629,"scale":1.215197,"seed":1938830},
{"piece":"tuft","x":-3.006189,"z":-2.913254,"turn":3.765224,"scale":1.278755,"seed":4493400},
{"piece":"tuft","x":-3.506678,"z":-2.414774,"turn":2.950735,"scale":1.420715,"seed":7098720},
{"piece":"tuft","x":0.823666,"z":-3.289948,"turn":4.585264,"scale":1.285512,"seed":6164514},
{"piece":"tuft","x":0.435236,"z":-4.087674,"turn":2.655246,"scale":1.332359,"seed":5926402},
{"piece":"tuft","x":0.919214,"z":-3.098643,"turn":5.706808,"scale":1.032025,"seed":4032037},
{"piece":"tuft","x":1.184185,"z":-4.076592,"turn":2.520802,"scale":1.338026,"seed":1091112},
{"piece":"tuft","x":1.022136,"z":-3.295471,"turn":3.864683,"scale":1.354679,"seed":2371223},
{"piece":"tuft","x":0.488618,"z":-3.800636,"turn":5.809183,"scale":1.396285,"seed":451723},
{"piece":"tuft","x":0.633588,"z":-4.089616,"turn":2.119799,"scale":1.338979,"seed":2922415},
{"piece":"tuft","x":0.483932,"z":-3.656976,"turn":0.147139,"scale":1.289923,"seed":693350},
{"piece":"tuft","x":-0.475166,"z":-4.658085,"turn":3.305623,"scale":1.291421,"seed":6811754},
{"piece":"tuft","x":-0.830485,"z":-4.157532,"turn":3.830923,"scale":1.321729,"seed":8787643},
{"piece":"tuft","x":-0.339638,"z":-3.824398,"turn":2.925083,"scale":0.883553,"seed":8079620},
{"piece":"tuft","x":-0.761077,"z":-4.530049,"turn":2.642167,"scale":1.176642,"seed":8302353},
{"piece":"tuft","x":-0.555659,"z":-3.777993,"turn":1.686655,"scale":1.022364,"seed":6909542},
{"piece":"tuft","x":-1.05746,"z":-4.521749,"turn":2.615158,"scale":1.112512,"seed":8720597},
{"piece":"tuft","x":-0.901849,"z":-4.436353,"turn":1.234695,"scale":0.940825,"seed":3853168},
{"piece":"tuft","x":-0.709177,"z":-4.83589,"turn":0.667975,"scale":0.949843,"seed":6789606},
{"piece":"tuft","x":-2.706879,"z":3.044283,"turn":5.558512,"scale":0.910315,"seed":6639747},
{"piece":"tuft","x":-2.925962,"z":3.204051,"turn":2.57526,"scale":1.303968,"seed":2306361},
{"piece":"tuft","x":-2.826949,"z":2.654223,"turn":5.547973,"scale":0.895561,"seed":256630},
{"piece":"tuft","x":-2.798435,"z":3.181559,"turn":4.321677,"scale":1.306537,"seed":2494241},
{"piece":"tuft","x":-3.005541,"z":2.731007,"turn":0.146136,"scale":1.079879,"seed":4764477},
{"piece":"tuft","x":-3.342162,"z":3.460277,"turn":0.560499,"scale":1.249405,"seed":1654773},
{"piece":"tuft","x":-3.376163,"z":2.916788,"turn":0.715714,"scale":1.080724,"seed":567275},
{"piece":"tuft","x":-3.435406,"z":2.514918,"turn":1.283401,"scale":0.833718,"seed":6836221},
{"piece":"tuft","x":-3.215899,"z":1.783121,"turn":3.080547,"scale":1.08673,"seed":7748108},
{"piece":"tuft","x":-3.648934,"z":0.957737,"turn":0.596712,"scale":1.430753,"seed":4607343},
{"piece":"tuft","x":-3.633909,"z":1.190802,"turn":2.721705,"scale":1.250746,"seed":536603},
{"piece":"tuft","x":-3.294474,"z":1.589724,"turn":3.771849,"scale":1.132091,"seed":3060756},
{"piece":"tuft","x":-3.826218,"z":1.620865,"turn":3.418434,"scale":1.41994,"seed":3930613},
{"piece":"tuft","x":-3.789676,"z":0.942688,"turn":4.722565,"scale":1.374129,"seed":2059691},
{"piece":"tuft","x":-3.186448,"z":1.577228,"turn":1.676281,"scale":1.006057,"seed":1475517},
{"piece":"tuft","x":-4.001081,"z":1.363044,"turn":1.670131,"scale":0.83741,"seed":8809581},
{"piece":"tuft","x":-1.062791,"z":-4.177958,"turn":0.069104,"scale":1.322993,"seed":3618669},
{"piece":"tuft","x":-1.332141,"z":-4.063448,"turn":5.8437,"scale":1.066023,"seed":2392883},
{"piece":"tuft","x":-0.73647,"z":-3.773132,"turn":6.19632,"scale":0.865317,"seed":7327920},
{"piece":"tuft","x":-1.066089,"z":-4.04126,"turn":1.199381,"scale":1.174393,"seed":619671},
{"piece":"tuft","x":-0.78408,"z":-4.402054,"turn":3.252524,"scale":0.855142,"seed":8459965},
{"piece":"tuft","x":-1.298623,"z":-4.028119,"turn":1.03973,"scale":1.368677,"seed":4948440},
{"piece":"tuft","x":-1.338286,"z":-3.949621,"turn":0.372648,"scale":0.953554,"seed":2067371},
{"piece":"tuft","x":-0.428251,"z":-3.963432,"turn":5.874666,"scale":1.363583,"seed":7460878},
{"piece":"tuft","x":1.551887,"z":4.717382,"turn":1.924496,"scale":0.875548,"seed":5943237},
{"piece":"tuft","x":1.675022,"z":4.353941,"turn":3.370128,"scale":1.21091,"seed":1462546},
{"piece":"tuft","x":1.960804,"z":4.249198,"turn":0.995172,"scale":0.838367,"seed":6658748},
{"piece":"tuft","x":1.549417,"z":4.327123,"turn":3.1697,"scale":1.149598,"seed":894430},
{"piece":"tuft","x":1.203618,"z":4.02648,"turn":3.525746,"scale":1.089427,"seed":1167215},
{"piece":"tuft","x":1.850467,"z":4.378569,"turn":0.835537,"scale":0.967218,"seed":3463381},
{"piece":"tuft","x":1.20256,"z":4.335063,"turn":0.434917,"scale":1.012292,"seed":5661540},
{"piece":"tuft","x":1.502114,"z":4.326112,"turn":4.588967,"scale":0.957226,"seed":8886936},
{"piece":"tuft","x":4.763165,"z":0.045652,"turn":4.733093,"scale":0.980631,"seed":2171600},
{"piece":"tuft","x":4.15112,"z":0.29931,"turn":0.504393,"scale":1.091869,"seed":3614006},
{"piece":"tuft","x":4.075175,"z":0.375772,"turn":1.617148,"scale":1.412242,"seed":6172323},
{"piece":"tuft","x":4.441741,"z":0.177954,"turn":3.090303,"scale":1.056188,"seed":139486},
{"piece":"tuft","x":4.762154,"z":-0.140234,"turn":3.757056,"scale":0.962882,"seed":954796},
{"piece":"tuft","x":4.145952,"z":0.409109,"turn":1.630279,"scale":1.401917,"seed":4112667},
{"piece":"tuft","x":4.253214,"z":0.457794,"turn":0.928444,"scale":1.128981,"seed":4553530},
{"piece":"tuft","x":4.818406,"z":0.201299,"turn":5.045428,"scale":0.886556,"seed":3984831},
{"piece":"tuft","x":-1.997955,"z":4.240696,"turn":4.30207,"scale":1.168306,"seed":7820041},
{"piece":"tuft","x":-1.856001,"z":4.736318,"turn":4.838238,"scale":0.894082,"seed":1383408},
{"piece":"tuft","x":-1.628832,"z":4.150273,"turn":1.293785,"scale":1.187588,"seed":6867850},
{"piece":"tuft","x":-2.326466,"z":4.740193,"turn":1.440737,"scale":1.104324,"seed":7818724},
{"piece":"tuft","x":-1.6583,"z":4.763625,"turn":3.478359,"scale":1.395503,"seed":7772831},
{"piece":"tuft","x":-2.232899,"z":4.40939,"turn":5.285958,"scale":1.35818,"seed":7346698},
{"piece":"tuft","x":-2.484844,"z":4.761368,"turn":5.60911,"scale":0.904419,"seed":1036478},
{"piece":"tuft","x":-2.183904,"z":4.44634,"turn":0.141088,"scale":0.964203,"seed":7883123},
{"piece":"tuft","x":1.950932,"z":2.833218,"turn":5.438611,"scale":1.271328,"seed":204758},
{"piece":"tuft","x":2.460661,"z":2.373337,"turn":0.585046,"scale":1.311425,"seed":4091823},
{"piece":"tuft","x":2.140614,"z":2.599734,"turn":6.217439,"scale":1.170224,"seed":8484800},
{"piece":"tuft","x":1.852539,"z":2.4373,"turn":5.033524,"scale":0.920392,"seed":2975200},
{"piece":"tuft","x":2.432384,"z":2.266509,"turn":6.126531,"scale":0.900814,"seed":2655911},
{"piece":"tuft","x":1.965757,"z":2.961479,"turn":4.87238,"scale":1.076531,"seed":5322715},
{"piece":"tuft","x":1.901873,"z":2.640934,"turn":2.990196,"scale":1.307107,"seed":7395913},
{"piece":"tuft","x":1.605199,"z":3.01847,"turn":2.330093,"scale":0.980599,"seed":3207682},
{"piece":"tuft","x":3.049288,"z":3.404711,"turn":0.522321,"scale":1.318345,"seed":3323324},
{"piece":"tuft","x":2.596453,"z":3.593852,"turn":5.723749,"scale":1.340663,"seed":987500},
{"piece":"tuft","x":2.850924,"z":3.721873,"turn":1.841004,"scale":1.316108,"seed":123686},
{"piece":"tuft","x":2.849036,"z":3.312022,"turn":0.261017,"scale":1.409349,"seed":8816315},
{"piece":"tuft","x":2.982235,"z":3.73639,"turn":4.970314,"scale":0.831053,"seed":3055059},
{"piece":"tuft","x":2.674848,"z":3.166805,"turn":1.455266,"scale":1.024799,"seed":5398381},
{"piece":"tuft","x":2.870419,"z":3.612816,"turn":2.203443,"scale":1.190291,"seed":5257835},
{"piece":"tuft","x":3.196534,"z":3.363455,"turn":3.940896,"scale":0.930808,"seed":596154},
{"piece":"tuft","x":3.302155,"z":3.067294,"turn":3.753141,"scale":0.857446,"seed":193470},
{"piece":"tuft","x":3.581441,"z":2.901782,"turn":0.193269,"scale":0.884213,"seed":2013059},
{"piece":"tuft","x":4.123142,"z":2.670575,"turn":3.858703,"scale":1.154119,"seed":3582537},
{"piece":"tuft","x":4.146841,"z":3.082817,"turn":4.204068,"scale":1.103622,"seed":4681461},
{"piece":"tuft","x":3.76942,"z":3.239256,"turn":1.385515,"scale":0.961382,"seed":10033},
{"piece":"tuft","x":4.168654,"z":3.268842,"turn":6.010196,"scale":0.943205,"seed":6606910},
{"piece":"tuft","x":3.109155,"z":3.154965,"turn":4.629273,"scale":1.304973,"seed":1925369},
{"piece":"tuft","x":3.392555,"z":3.232452,"turn":3.889156,"scale":0.847439,"seed":840798},
{"piece":"tuft","x":-0.802228,"z":2.185125,"turn":5.54178,"scale":1.354626,"seed":5289508},
{"piece":"tuft","x":-0.986231,"z":1.906039,"turn":5.327127,"scale":1.124491,"seed":1478166},
{"piece":"tuft","x":-1.302966,"z":2.847109,"turn":5.662577,"scale":1.186868,"seed":6353390},
{"piece":"tuft","x":-1.325826,"z":2.500932,"turn":5.171632,"scale":1.053516,"seed":6513375},
{"piece":"tuft","x":-1.608124,"z":1.895075,"turn":1.934691,"scale":0.850771,"seed":1375547},
{"piece":"tuft","x":-1.18706,"z":2.303924,"turn":5.119348,"scale":1.193,"seed":5452656},
{"piece":"tuft","x":-1.225014,"z":2.011353,"turn":1.544761,"scale":1.275907,"seed":2267938},
{"piece":"tuft","x":-1.101299,"z":1.810599,"turn":1.764315,"scale":0.943571,"seed":3307556},
{"piece":"tuft","x":-0.906089,"z":3.779723,"turn":4.002668,"scale":1.18587,"seed":8362608},
{"piece":"tuft","x":-0.60833,"z":4.424406,"turn":2.49435,"scale":1.436507,"seed":275897},
{"piece":"tuft","x":-1.617698,"z":4.315009,"turn":3.064436,"scale":0.854278,"seed":140053},
{"piece":"tuft","x":-1.376093,"z":3.337774,"turn":2.429357,"scale":0.855219,"seed":5189487},
{"piece":"tuft","x":-1.546524,"z":3.662196,"turn":3.920711,"scale":0.851204,"seed":6328894},
{"piece":"tuft","x":-0.862761,"z":4.014995,"turn":4.39855,"scale":0.981372,"seed":2177615},
{"piece":"tuft","x":-1.457678,"z":3.640337,"turn":6.032109,"scale":0.897743,"seed":1343519},
{"piece":"tuft","x":-1.172907,"z":3.985867,"turn":5.196597,"scale":1.200007,"seed":1507971},
{"piece":"tuft","x":1.697758,"z":0.624161,"turn":1.179049,"scale":0.870178,"seed":6003628},
{"piece":"tuft","x":1.764663,"z":0.806061,"turn":0.694508,"scale":1.273455,"seed":7951357},
{"piece":"tuft","x":1.839788,"z":0.170959,"turn":0.022561,"scale":0.936039,"seed":7325250},
{"piece":"tuft","x":2.695748,"z":0.753934,"turn":3.989656,"scale":0.860312,"seed":365886},
{"piece":"tuft","x":2.601087,"z":0.795983,"turn":1.384796,"scale":1.237391,"seed":5433749},
{"piece":"tuft","x":1.962986,"z":0.05667,"turn":0.5512,"scale":0.880001,"seed":567882},
{"piece":"tuft","x":2.27557,"z":0.872799,"turn":4.926719,"scale":0.905732,"seed":1161798},
{"piece":"tuft","x":1.784091,"z":0.951522,"turn":3.030862,"scale":1.207106,"seed":8097531},
{"piece":"tuft","x":0.713438,"z":-3.123336,"turn":5.716185,"scale":1.309948,"seed":7047763},
{"piece":"tuft","x":0.450672,"z":-2.996779,"turn":3.476333,"scale":1.425448,"seed":8983741},
{"piece":"tuft","x":-0.205448,"z":-2.898461,"turn":3.311485,"scale":1.14178,"seed":3612776},
{"piece":"tuft","x":0.0622,"z":-2.605639,"turn":3.09769,"scale":0.964584,"seed":2542905},
{"piece":"tuft","x":0.075618,"z":-2.393545,"turn":2.485493,"scale":1.275917,"seed":4277451},
{"piece":"tuft","x":0.418044,"z":-2.426076,"turn":1.574039,"scale":1.146301,"seed":5127399},
{"piece":"tuft","x":0.241128,"z":-3.0921,"turn":5.516557,"scale":1.015622,"seed":599747},
{"piece":"tuft","x":0.645019,"z":-2.878247,"turn":5.075993,"scale":1.217155,"seed":2450920},
{"piece":"tuft","x":-3.641397,"z":0.091958,"turn":5.321927,"scale":1.253983,"seed":7555895},
{"piece":"tuft","x":-4.483666,"z":-0.003877,"turn":5.282723,"scale":1.362383,"seed":1963659},
{"piece":"tuft","x":-4.188999,"z":0.046904,"turn":2.434364,"scale":1.412686,"seed":7832054},
{"piece":"tuft","x":-3.892953,"z":0.400575,"turn":4.752645,"scale":1.040661,"seed":4899866},
{"piece":"tuft","x":-3.921851,"z":0.357333,"turn":3.978156,"scale":0.967392,"seed":2150104},
{"piece":"tuft","x":-4.485907,"z":-0.067119,"turn":0.155442,"scale":1.176401,"seed":4376420},
{"piece":"tuft","x":-4.507385,"z":0.909307,"turn":4.981017,"scale":0.944543,"seed":2092504},
{"piece":"tuft","x":-4.263463,"z":0.749031,"turn":5.772999,"scale":1.344421,"seed":3334472},
{"piece":"tuft","x":3.37833,"z":-0.653643,"turn":0.29568,"scale":1.291029,"seed":735840},
{"piece":"tuft","x":2.846296,"z":-0.280247,"turn":4.221919,"scale":1.3661,"seed":8050001},
{"piece":"tuft","x":2.637176,"z":-0.705319,"turn":4.930824,"scale":1.283646,"seed":7754257},
{"piece":"tuft","x":3.362291,"z":-0.782707,"turn":4.540949,"scale":1.284519,"seed":3300661},
{"piece":"tuft","x":2.519989,"z":-0.113072,"turn":4.093505,"scale":1.004555,"seed":1577395},
{"piece":"tuft","x":3.455811,"z":-0.54264,"turn":0.330406,"scale":0.943872,"seed":3585261},
{"piece":"tuft","x":3.216309,"z":-0.630373,"turn":0.832378,"scale":1.368699,"seed":1726230},
{"piece":"tuft","x":2.879477,"z":-0.159063,"turn":3.264421,"scale":1.001433,"seed":8714727},
{"piece":"tuft","x":-0.828756,"z":3.184439,"turn":4.447587,"scale":0.917354,"seed":575162},
{"piece":"tuft","x":-1.076644,"z":2.726283,"turn":3.769429,"scale":0.992945,"seed":2670862},
{"piece":"tuft","x":-1.523917,"z":3.589782,"turn":1.064428,"scale":1.010019,"seed":5219386},
{"piece":"tuft","x":-1.244857,"z":2.753498,"turn":2.747878,"scale":0.877471,"seed":5325488},
{"piece":"tuft","x":-1.544308,"z":3.364292,"turn":3.137881,"scale":1.434713,"seed":2250243},
{"piece":"tuft","x":-1.437186,"z":2.987733,"turn":1.619023,"scale":1.190619,"seed":8353118},
{"piece":"tuft","x":-1.374867,"z":3.329069,"turn":6.156662,"scale":1.244167,"seed":3709105},
{"piece":"tuft","x":-1.558745,"z":3.46153,"turn":4.309189,"scale":1.358621,"seed":7288837},
{"piece":"tuft","x":4.056728,"z":3.727455,"turn":5.232971,"scale":1.123499,"seed":3145682},
{"piece":"tuft","x":4.359754,"z":3.596466,"turn":4.67857,"scale":1.340992,"seed":8852207},
{"piece":"tuft","x":4.105053,"z":3.299057,"turn":6.128205,"scale":0.948072,"seed":5543867},
{"piece":"tuft","x":4.298007,"z":3.799199,"turn":1.131139,"scale":1.319752,"seed":2622046},
{"piece":"tuft","x":4.900718,"z":3.334863,"turn":0.858586,"scale":0.996978,"seed":120563},
{"piece":"tuft","x":4.700489,"z":3.488744,"turn":2.643566,"scale":1.34296,"seed":6914165},
{"piece":"tuft","x":4.478981,"z":4.016081,"turn":2.277566,"scale":1.05479,"seed":3686641},
{"piece":"tuft","x":4.508117,"z":3.779656,"turn":1.998648,"scale":1.307029,"seed":7668120},
{"piece":"tuft","x":1.653164,"z":-2.318106,"turn":1.364762,"scale":0.909921,"seed":1711947},
{"piece":"tuft","x":1.840547,"z":-2.28643,"turn":5.615554,"scale":1.161344,"seed":1277443},
{"piece":"tuft","x":1.709452,"z":-2.382011,"turn":0.228573,"scale":0.875524,"seed":2967622},
{"piece":"tuft","x":2.085087,"z":-2.221778,"turn":4.226318,"scale":0.844145,"seed":2789922},
{"piece":"tuft","x":1.991678,"z":-2.023792,"turn":4.057001,"scale":0.833147,"seed":2068999},
{"piece":"tuft","x":2.146304,"z":-1.700733,"turn":0.330588,"scale":1.38845,"seed":5047526},
{"piece":"tuft","x":2.008601,"z":-2.176041,"turn":2.008764,"scale":0.909228,"seed":3718704},
{"piece":"tuft","x":1.553242,"z":-2.450404,"turn":1.455627,"scale":0.863879,"seed":4366665},
{"piece":"tuft","x":0.827286,"z":-4.029766,"turn":0.173775,"scale":1.194358,"seed":6219028},
{"piece":"tuft","x":0.055505,"z":-4.187233,"turn":1.114041,"scale":1.093574,"seed":6981890},
{"piece":"tuft","x":0.530857,"z":-3.967413,"turn":4.333673,"scale":0.917366,"seed":2011633},
{"piece":"tuft","x":0.209369,"z":-4.589567,"turn":5.281177,"scale":0.860791,"seed":8464455},
{"piece":"tuft","x":0.220459,"z":-4.39211,"turn":3.487482,"scale":0.86938,"seed":520424},
{"piece":"tuft","x":0.750866,"z":-4.002531,"turn":1.229139,"scale":1.102589,"seed":3094706},
{"piece":"tuft","x":0.089326,"z":-4.799358,"turn":0.17983,"scale":0.994627,"seed":2471789},
{"piece":"tuft","x":0.459763,"z":-4.326942,"turn":3.447064,"scale":1.007285,"seed":8333936},
{"piece":"tuft","x":-2.021714,"z":-0.02608,"turn":0.497711,"scale":0.833281,"seed":3197194},
{"piece":"tuft","x":-2.125983,"z":-0.036244,"turn":5.83526,"scale":1.081441,"seed":991814},
{"piece":"tuft","x":-2.091239,"z":0.523954,"turn":6.101259,"scale":1.123633,"seed":5203761},
{"piece":"tuft","x":-1.854497,"z":0.053237,"turn":1.171181,"scale":0.983986,"seed":2332900},
{"piece":"tuft","x":-1.928697,"z":0.005015,"turn":5.766811,"scale":1.05922,"seed":3220925},
{"piece":"tuft","x":-1.211357,"z":0.157727,"turn":0.333352,"scale":1.02834,"seed":3458377},
{"piece":"tuft","x":-2.271699,"z":0.493154,"turn":2.760783,"scale":1.086474,"seed":6103589},
{"piece":"tuft","x":-1.730183,"z":0.073491,"turn":0.763216,"scale":1.070346,"seed":2489444},
{"piece":"tuft","x":2.879065,"z":-3.044047,"turn":1.58935,"scale":0.983792,"seed":7143734},
{"piece":"tuft","x":2.79588,"z":-3.306814,"turn":4.294187,"scale":1.060601,"seed":7369071},
{"piece":"tuft","x":3.203313,"z":-2.979337,"turn":4.710734,"scale":1.101724,"seed":4649854},
{"piece":"tuft","x":3.070185,"z":-3.159512,"turn":5.844326,"scale":1.208116,"seed":6815255},
{"piece":"tuft","x":3.444337,"z":-2.809979,"turn":5.167471,"scale":0.846057,"seed":8957752},
{"piece":"tuft","x":2.496671,"z":-3.386444,"turn":5.076639,"scale":1.065663,"seed":2141033},
{"piece":"tuft","x":2.909488,"z":-3.030499,"turn":5.00652,"scale":0.874523,"seed":4480252},
{"piece":"tuft","x":3.312846,"z":-3.551998,"turn":5.573559,"scale":1.37832,"seed":497817},
{"piece":"tuft","x":0.557033,"z":4.625352,"turn":5.020399,"scale":1.434959,"seed":3433581},
{"piece":"tuft","x":0.621941,"z":4.526278,"turn":5.987595,"scale":1.032131,"seed":8198352},
{"piece":"tuft","x":-2.210725,"z":-2.74006,"turn":4.726455,"scale":0.852773,"seed":8868612},
{"piece":"tuft","x":-1.703226,"z":-2.973879,"turn":4.737281,"scale":1.18166,"seed":2678417},
{"piece":"tuft","x":-1.948686,"z":-3.500451,"turn":1.415683,"scale":0.97777,"seed":8893326},
{"piece":"tuft","x":-2.107713,"z":-3.451412,"turn":1.259493,"scale":1.150581,"seed":2700351},
{"piece":"tuft","x":-2.499088,"z":-3.217013,"turn":0.648272,"scale":1.406004,"seed":6912189},
{"piece":"tuft","x":-2.212567,"z":-3.506571,"turn":0.049225,"scale":1.378431,"seed":8457936},
{"piece":"tuft","x":1.390135,"z":1.723487,"turn":6.173912,"scale":1.201051,"seed":8105694},
{"piece":"tuft","x":1.111698,"z":2.177319,"turn":0.759431,"scale":1.385658,"seed":4924880},
{"piece":"tuft","x":1.54335,"z":1.839655,"turn":3.523016,"scale":1.331731,"seed":2914814},
{"piece":"tuft","x":1.274436,"z":2.25895,"turn":4.745534,"scale":1.10056,"seed":3839345},
{"piece":"tuft","x":1.538421,"z":1.87723,"turn":0.824128,"scale":0.864915,"seed":265158},
{"piece":"tuft","x":2.007168,"z":1.961307,"turn":1.857974,"scale":0.852511,"seed":7018320},
{"piece":"tuft","x":1.54527,"z":2.769522,"turn":1.008249,"scale":1.132512,"seed":7648893},
{"piece":"tuft","x":1.143595,"z":2.148082,"turn":5.410986,"scale":0.975665,"seed":2243299},
{"piece":"tuft","x":2.682449,"z":2.572049,"turn":0.250135,"scale":1.269189,"seed":4821736},
{"piece":"tuft","x":2.463705,"z":2.629033,"turn":4.626157,"scale":1.204421,"seed":6315281},
{"piece":"tuft","x":2.213018,"z":2.253628,"turn":4.146705,"scale":0.910621,"seed":6544177},
{"piece":"tuft","x":1.812715,"z":1.759657,"turn":4.312826,"scale":1.338322,"seed":8661732},
{"piece":"tuft","x":2.173716,"z":1.839189,"turn":2.842335,"scale":1.204145,"seed":7300829},
{"piece":"tuft","x":2.048848,"z":2.47632,"turn":2.435158,"scale":1.153025,"seed":894463},
{"piece":"tuft","x":1.89952,"z":2.226203,"turn":0.293407,"scale":1.388442,"seed":8672606},
{"piece":"tuft","x":1.835821,"z":2.771611,"turn":3.128158,"scale":1.252482,"seed":3124914},
{"piece":"tuft","x":3.973878,"z":0.674714,"turn":4.77615,"scale":1.345174,"seed":3773125},
{"piece":"tuft","x":4.02375,"z":0.723285,"turn":0.329525,"scale":1.22032,"seed":4376275},
{"piece":"tuft","x":4.035811,"z":0.600697,"turn":5.762482,"scale":0.857421,"seed":1755716},
{"piece":"tuft","x":4.240231,"z":0.698226,"turn":0.447688,"scale":1.354841,"seed":1147793},
{"piece":"tuft","x":3.684541,"z":0.788917,"turn":2.206499,"scale":1.308592,"seed":6408848},
{"piece":"tuft","x":3.457617,"z":0.242953,"turn":0.865641,"scale":1.019408,"seed":3803794},
{"piece":"tuft","x":3.970662,"z":0.328077,"turn":0.356609,"scale":1.085182,"seed":1918963},
{"piece":"tuft","x":3.584134,"z":0.370832,"turn":2.462327,"scale":0.980373,"seed":7051888},
{"piece":"tuft","x":-0.859066,"z":2.366648,"turn":1.983015,"scale":0.981432,"seed":8306646},
{"piece":"seedling","x":2.323136,"z":2.859658,"turn":0.241316,"scale":0.894645,"seed":973301},
{"piece":"seedling","x":2.673828,"z":2.931632,"turn":5.462722,"scale":0.964959,"seed":6464760},
{"piece":"seedling","x":2.4117,"z":2.623139,"turn":3.528546,"scale":1.182615,"seed":2591358},
{"piece":"seedling","x":2.360696,"z":2.231665,"turn":2.768816,"scale":0.971587,"seed":4175872},
{"piece":"seedling","x":-1.705063,"z":3.556147,"turn":3.935771,"scale":0.95581,"seed":2834221},
{"piece":"seedling","x":2.464079,"z":3.190511,"turn":2.452627,"scale":1.080827,"seed":186825},
{"piece":"seedling","x":3.253483,"z":3.267208,"turn":3.130073,"scale":0.789155,"seed":7036664},
{"piece":"seedling","x":3.035518,"z":2.811049,"turn":0.545571,"scale":0.735632,"seed":2643136},
{"piece":"seedling","x":-3.613228,"z":-3.531092,"turn":4.988596,"scale":0.716688,"seed":2697824},
{"piece":"seedling","x":-3.896313,"z":-3.407963,"turn":3.654681,"scale":0.717511,"seed":3830810},
{"piece":"seedling","x":-3.29409,"z":-3.694639,"turn":1.737371,"scale":0.914546,"seed":7016312},
{"piece":"grass","x":-0.91125,"z":3.557318,"turn":1.545613,"scale":0.722234,"seed":5826403},
{"piece":"grass","x":-0.984436,"z":3.641209,"turn":5.324406,"scale":0.809375,"seed":5771121},
{"piece":"grass","x":-0.635735,"z":3.838722,"turn":0.53064,"scale":1.142987,"seed":6138378},
{"piece":"grass","x":-1.101933,"z":4.187331,"turn":5.706644,"scale":1.192324,"seed":1029331},
{"piece":"grass","x":3.366621,"z":2.217297,"turn":3.771475,"scale":0.973885,"seed":8837555},
{"piece":"grass","x":3.153183,"z":2.263516,"turn":5.687904,"scale":0.891386,"seed":957726},
{"piece":"grass","x":3.128429,"z":1.86571,"turn":2.447139,"scale":0.762059,"seed":3615349},
{"piece":"grass","x":2.923546,"z":2.065383,"turn":6.06687,"scale":0.872288,"seed":8873727},
{"piece":"grass","x":-1.832562,"z":-3.807239,"turn":4.35587,"scale":1.215216,"seed":3163753},
{"piece":"grass","x":-1.598106,"z":-3.840038,"turn":0.549233,"scale":0.917104,"seed":434978},
{"piece":"grass","x":-1.442179,"z":-4.044146,"turn":3.230163,"scale":0.858149,"seed":7155065},
{"piece":"grass","x":-1.728369,"z":-3.890446,"turn":1.732687,"scale":0.957748,"seed":6465083},
{"piece":"grass","x":3.095785,"z":2.852755,"turn":2.802636,"scale":1.153031,"seed":5563057},
{"piece":"grass","x":2.94692,"z":2.752786,"turn":0.833978,"scale":0.939577,"seed":8799857},
{"piece":"grass","x":3.198422,"z":2.165296,"turn":5.471979,"scale":1.104926,"seed":3146973},
{"piece":"grass","x":3.176503,"z":2.719955,"turn":1.494315,"scale":1.027722,"seed":4732897},
{"piece":"grass","x":1.356676,"z":-4.288799,"turn":2.988722,"scale":1.038361,"seed":1173332},
{"piece":"grass","x":1.180305,"z":-4.056209,"turn":5.726583,"scale":1.225778,"seed":582597},
{"piece":"grass","x":1.341581,"z":-4.382749,"turn":4.159155,"scale":1.1471,"seed":8214572},
{"piece":"grass","x":1.209348,"z":-3.690566,"turn":3.85683,"scale":1.187044,"seed":2158726},
{"piece":"grass","x":-2.235825,"z":3.040288,"turn":5.219187,"scale":0.905815,"seed":6680393},
{"piece":"grass","x":-2.591602,"z":2.791774,"turn":0.666688,"scale":0.929671,"seed":6975286},
{"piece":"grass","x":-2.163327,"z":2.821111,"turn":3.426886,"scale":0.999562,"seed":6202996},
{"piece":"grass","x":-2.628216,"z":2.388159,"turn":1.798641,"scale":1.049247,"seed":1466719},
{"piece":"rush","x":-2.340574,"z":-2.722693,"turn":1.84157,"scale":1.009599,"seed":2403209},
{"piece":"rush","x":-2.338823,"z":-2.614493,"turn":2.696915,"scale":1.099039,"seed":3148175},
{"piece":"rush","x":-2.657638,"z":-2.376876,"turn":3.293817,"scale":0.877019,"seed":1031067},
{"piece":"rush","x":-2.529953,"z":-2.333333,"turn":4.975963,"scale":1.03084,"seed":4378734},
{"piece":"rush","x":-2.616885,"z":-2.533106,"turn":0.732092,"scale":0.89127,"seed":4803765},
{"piece":"rush","x":3.614276,"z":4.145208,"turn":5.955156,"scale":1.218814,"seed":7572059},
{"piece":"rush","x":3.503262,"z":4.30699,"turn":3.505494,"scale":0.978857,"seed":7339699},
{"piece":"rush","x":3.907829,"z":4.336164,"turn":5.736829,"scale":0.866631,"seed":8901246},
{"piece":"rush","x":3.669886,"z":4.163514,"turn":0.45508,"scale":1.07796,"seed":3372060},
{"piece":"rush","x":3.759581,"z":3.884481,"turn":4.27451,"scale":0.876533,"seed":2780593},
{"piece":"rush","x":-1.197986,"z":1.619741,"turn":5.484904,"scale":1.183718,"seed":7663985},
{"piece":"rush","x":-1.351689,"z":1.436718,"turn":0.955851,"scale":0.834498,"seed":7235377},
{"piece":"rush","x":-1.432605,"z":1.148128,"turn":0.076683,"scale":1.131453,"seed":5392252},
{"piece":"rush","x":-1.483731,"z":1.777635,"turn":3.373966,"scale":1.023776,"seed":7522117},
{"piece":"rush","x":-1.624844,"z":1.196306,"turn":3.404967,"scale":1.059592,"seed":3388343},
{"piece":"rush","x":2.011085,"z":1.126989,"turn":5.190011,"scale":0.820566,"seed":3443512},
{"piece":"rush","x":2.079843,"z":0.97559,"turn":1.839305,"scale":0.73207,"seed":8505321},
{"piece":"rush","x":2.075738,"z":1.06699,"turn":3.317208,"scale":0.786422,"seed":2108663},
{"piece":"rush","x":2.530384,"z":0.812578,"turn":0.65765,"scale":0.866392,"seed":2167857},
{"piece":"rush","x":2.516687,"z":0.996274,"turn":5.996117,"scale":1.060242,"seed":3121593},
{"piece":"rush","x":-3.899836,"z":-3.122717,"turn":3.866006,"scale":1.121639,"seed":8038931},
{"piece":"rush","x":-4.716298,"z":-3.485786,"turn":4.678,"scale":0.798176,"seed":4776705},
{"piece":"rush","x":-3.870745,"z":-3.614447,"turn":4.772565,"scale":1.190084,"seed":5896285},
{"piece":"rush","x":-4.343729,"z":-3.059566,"turn":5.022752,"scale":0.952582,"seed":7757099},
{"piece":"rush","x":-3.999961,"z":-3.468179,"turn":3.371473,"scale":1.224043,"seed":3393746},
{"piece":"rush","x":-3.764961,"z":-4.567582,"turn":1.76521,"scale":0.722469,"seed":385454},
{"piece":"club","x":4.117899,"z":1.642315,"turn":2.980655,"scale":1.052723,"seed":433966},
{"piece":"club","x":3.744666,"z":1.382241,"turn":2.858971,"scale":0.863359,"seed":4187861},
{"piece":"club","x":3.488106,"z":1.611871,"turn":3.846851,"scale":0.8473,"seed":8930295},
{"piece":"club","x":-4.821382,"z":1.350382,"turn":3.767221,"scale":0.967847,"seed":3493349},
{"piece":"club","x":-4.12652,"z":1.367166,"turn":1.655165,"scale":1.133678,"seed":436783},
{"piece":"club","x":-4.57307,"z":1.082758,"turn":2.659671,"scale":1.0891,"seed":6962987},
{"piece":"club","x":2.524052,"z":-3.790287,"turn":3.779942,"scale":0.737528,"seed":1023625},
{"piece":"club","x":2.487565,"z":-3.970474,"turn":2.915326,"scale":1.083976,"seed":5535388},
{"piece":"club","x":2.809398,"z":-4.131203,"turn":4.630397,"scale":0.770741,"seed":323926},
{"piece":"club","x":-1.665961,"z":3.447067,"turn":5.720504,"scale":0.737363,"seed":4880471},
{"piece":"club","x":-1.592708,"z":4.029384,"turn":0.488671,"scale":0.97555,"seed":7839724},
{"piece":"club","x":-1.6933,"z":3.809493,"turn":2.043558,"scale":0.967523,"seed":2470552},
{"piece":"sorrel","x":4.103643,"z":0.947788,"turn":2.777371,"scale":1.208743,"seed":6067279},
{"piece":"sorrel","x":4.274556,"z":0.698371,"turn":2.757741,"scale":1.042161,"seed":6610632},
{"piece":"sorrel","x":4.32004,"z":1.025172,"turn":3.679031,"scale":0.73113,"seed":7379118},
{"piece":"sorrel","x":4.520285,"z":1.22819,"turn":5.785051,"scale":1.140633,"seed":2654324},
{"piece":"sorrel","x":3.394826,"z":4.189852,"turn":5.985991,"scale":0.893932,"seed":7358967},
{"piece":"sorrel","x":3.895623,"z":4.338602,"turn":1.46296,"scale":0.754554,"seed":8298290},
{"piece":"sorrel","x":3.787934,"z":4.30828,"turn":2.602132,"scale":1.148591,"seed":7643690},
{"piece":"sorrel","x":3.955198,"z":4.149626,"turn":0.242826,"scale":0.94072,"seed":3910723},
{"piece":"sorrel","x":-3.78243,"z":4.185251,"turn":0.02504,"scale":0.94887,"seed":6497023},
{"piece":"sorrel","x":-4.130342,"z":3.850719,"turn":3.819966,"scale":0.714652,"seed":8284824},
{"piece":"sorrel","x":-3.925483,"z":4.380199,"turn":6.008405,"scale":1.017127,"seed":7842629},
{"piece":"sorrel","x":-3.951018,"z":4.262294,"turn":0.450369,"scale":0.886171,"seed":4022229},
{"piece":"sorrel","x":-1.451274,"z":-3.120198,"turn":0.692783,"scale":0.955416,"seed":1351276},
{"piece":"sorrel","x":-1.666117,"z":-2.700091,"turn":3.59187,"scale":0.890708,"seed":4501478},
{"piece":"sorrel","x":-1.343448,"z":-2.953165,"turn":4.92744,"scale":1.134472,"seed":5465271},
{"piece":"sorrel","x":-1.33831,"z":-3.121677,"turn":6.170329,"scale":0.982745,"seed":733000},
{"piece":"sorrel","x":-4.146795,"z":-3.934888,"turn":5.869243,"scale":0.939788,"seed":3344688},
{"piece":"sorrel","x":-4.489072,"z":-4.198205,"turn":2.725603,"scale":1.133254,"seed":642132},
{"piece":"sorrel","x":-3.933552,"z":-4.466152,"turn":4.25859,"scale":1.197378,"seed":332933},
{"piece":"sorrel","x":-4.48022,"z":-4.052824,"turn":5.433592,"scale":1.075884,"seed":6826739},
{"piece":"sorrel","x":-1.322288,"z":2.579599,"turn":1.233949,"scale":0.81016,"seed":3257654},
{"piece":"sorrel","x":-1.285968,"z":2.768091,"turn":0.798262,"scale":0.808104,"seed":393028},
{"piece":"sorrel","x":-1.097099,"z":2.506127,"turn":2.060519,"scale":1.075082,"seed":4928523},
{"piece":"sorrel","x":-1.410691,"z":2.43648,"turn":3.381122,"scale":0.829427,"seed":2991893},
{"piece":"sorrel","x":-1.80512,"z":3.848459,"turn":1.838019,"scale":0.761014,"seed":6955049},
{"piece":"sorrel","x":-2.020115,"z":4.011758,"turn":0.992371,"scale":0.833455,"seed":8984450},
{"piece":"strawberry","x":-2.76695,"z":-1.659784,"turn":1.825846,"scale":0.714762,"seed":4802264},
{"piece":"strawberry","x":-2.760819,"z":-1.776143,"turn":0.431738,"scale":0.735446,"seed":5320236},
{"piece":"strawberry","x":-2.969414,"z":-1.613843,"turn":3.825616,"scale":1.184991,"seed":2743387},
{"piece":"strawberry","x":-4.556594,"z":-2.964588,"turn":1.205237,"scale":0.957804,"seed":1827490},
{"piece":"strawberry","x":-4.801475,"z":-3.394068,"turn":4.655343,"scale":0.786905,"seed":7048253},
{"piece":"strawberry","x":-4.763256,"z":-3.204007,"turn":3.12931,"scale":0.753155,"seed":6659646},
{"piece":"strawberry","x":-3.325979,"z":-3.872134,"turn":6.226962,"scale":0.822417,"seed":8138307},
{"piece":"strawberry","x":-3.276917,"z":-3.48889,"turn":0.80096,"scale":0.752124,"seed":7398784},
{"piece":"strawberry","x":-3.04158,"z":-3.742657,"turn":1.24737,"scale":0.929656,"seed":181201},
{"piece":"violet","x":-3.987858,"z":-3.514437,"turn":5.400709,"scale":1.154127,"seed":2781392},
{"piece":"violet","x":-3.864341,"z":-3.303903,"turn":1.22392,"scale":0.910059,"seed":1590991},
{"piece":"violet","x":-4.031109,"z":-3.333391,"turn":1.424943,"scale":1.194062,"seed":6640970},
{"piece":"violet","x":2.704125,"z":-0.252306,"turn":0.017341,"scale":0.749007,"seed":6163772},
{"piece":"violet","x":2.400071,"z":-0.185181,"turn":0.898463,"scale":0.896713,"seed":6644959},
{"piece":"violet","x":2.388262,"z":-0.205543,"turn":3.085632,"scale":1.166576,"seed":2646501},
{"piece":"violet","x":-1.8295,"z":2.451053,"turn":2.277951,"scale":0.903175,"seed":5270677},
{"piece":"violet","x":-1.865859,"z":2.595045,"turn":5.894004,"scale":0.905283,"seed":6692146},
{"piece":"violet","x":-1.720145,"z":2.36963,"turn":0.745962,"scale":0.736992,"seed":4231086},
{"piece":"shield","x":4.639946,"z":-0.570322,"turn":1.296068,"scale":1.117069,"seed":1888183},
{"piece":"shield","x":3.99314,"z":-0.561704,"turn":1.015316,"scale":1.137608,"seed":789494},
{"piece":"shield","x":4.503032,"z":-0.638687,"turn":0.694575,"scale":1.116409,"seed":1273867},
{"piece":"shield","x":3.963334,"z":-0.229388,"turn":3.923221,"scale":0.895595,"seed":6933338},
{"piece":"shield","x":4.557462,"z":-4.333295,"turn":4.853498,"scale":1.108729,"seed":3047821},
{"piece":"shield","x":4.339438,"z":-4.756423,"turn":5.363839,"scale":0.865406,"seed":8075988},
{"piece":"shield","x":4.303269,"z":-4.7085,"turn":5.602602,"scale":0.970587,"seed":304825},
{"piece":"shield","x":4.099523,"z":-4.908837,"turn":1.271695,"scale":1.229597,"seed":1309953},
{"piece":"shield","x":0.786532,"z":-3.565514,"turn":3.407946,"scale":0.900523,"seed":134300},
{"piece":"shield","x":0.879412,"z":-3.663679,"turn":0.792375,"scale":0.877892,"seed":4692542},
{"piece":"shield","x":0.894718,"z":-3.414628,"turn":4.214291,"scale":1.081644,"seed":1985714},
{"piece":"shield","x":1.525562,"z":-3.411578,"turn":3.956761,"scale":1.103519,"seed":6948692},
{"piece":"shield","x":1.941344,"z":4.498302,"turn":0.799857,"scale":0.889129,"seed":7947602},
{"piece":"shield","x":2.268922,"z":4.556886,"turn":1.426917,"scale":1.132469,"seed":305569},
{"piece":"shield","x":2.09287,"z":4.443262,"turn":5.804561,"scale":1.013255,"seed":4762197},
{"piece":"shield","x":1.773104,"z":4.190657,"turn":5.802311,"scale":0.912179,"seed":2849141},
{"piece":"shield","x":-2.505058,"z":0.128503,"turn":4.946554,"scale":0.949521,"seed":3183049},
{"piece":"shield","x":-2.303698,"z":0.412532,"turn":3.506406,"scale":0.905719,"seed":6634247},
{"piece":"shield","x":-2.628589,"z":0.002935,"turn":5.186098,"scale":1.080676,"seed":741009},
{"piece":"shield","x":-2.331882,"z":0.617822,"turn":0.581424,"scale":0.720131,"seed":5690348},
{"piece":"shield","x":-0.226008,"z":2.920354,"turn":0.959107,"scale":0.950896,"seed":6665165},
{"piece":"shield","x":-0.613391,"z":3.19905,"turn":3.244881,"scale":0.77707,"seed":6262810},
{"piece":"shield","x":-0.313875,"z":3.019094,"turn":2.07085,"scale":1.110994,"seed":6744048},
{"piece":"shield","x":-0.554304,"z":2.942799,"turn":3.524056,"scale":0.866899,"seed":8203286},
{"piece":"shield","x":-4.071443,"z":3.042415,"turn":3.811706,"scale":0.727073,"seed":827495},
{"piece":"shield","x":-4.23947,"z":3.071181,"turn":1.004543,"scale":0.87385,"seed":889636},
{"piece":"shield","x":-4.200644,"z":2.962989,"turn":6.039265,"scale":0.852942,"seed":360351},
{"piece":"shield","x":-4.049197,"z":3.597892,"turn":4.241643,"scale":0.954402,"seed":6550777},
{"piece":"shield","x":1.876183,"z":0.129169,"turn":5.04371,"scale":1.203485,"seed":5728160},
{"piece":"shield","x":1.788722,"z":-0.382346,"turn":1.214833,"scale":0.847251,"seed":8135918},
{"piece":"shield","x":2.328467,"z":-0.148746,"turn":0.010835,"scale":0.967081,"seed":1985643},
{"piece":"wintergreen","x":3.593918,"z":2.315167,"turn":3.429908,"scale":1.161994,"seed":5661736},
{"piece":"wintergreen","x":3.926438,"z":2.377494,"turn":3.464136,"scale":0.99505,"seed":904089},
{"piece":"wintergreen","x":3.609195,"z":2.123814,"turn":0.111022,"scale":1.057327,"seed":5360331},
{"piece":"wintergreen","x":3.970777,"z":2.121566,"turn":3.585846,"scale":0.798376,"seed":5316788},
{"piece":"wintergreen","x":3.656929,"z":1.726373,"turn":0.490698,"scale":1.055977,"seed":6612493},
{"piece":"wintergreen","x":3.468247,"z":1.542584,"turn":5.90212,"scale":0.905781,"seed":3181881},
{"piece":"wintergreen","x":3.582212,"z":1.596657,"turn":1.143313,"scale":0.719069,"seed":6064180},
{"piece":"wintergreen","x":3.336023,"z":1.841106,"turn":1.249787,"scale":0.80054,"seed":6517990},
{"piece":"wintergreen","x":1.278918,"z":4.645351,"turn":3.011555,"scale":1.031775,"seed":7977788},
{"piece":"wintergreen","x":1.256338,"z":4.211109,"turn":5.517941,"scale":0.840061,"seed":7924542},
{"piece":"wintergreen","x":1.389526,"z":4.326573,"turn":1.29173,"scale":1.198963,"seed":7044288},
{"piece":"barkflake","x":3.463275,"z":-3.362031,"turn":1.197481,"scale":1.034755,"seed":7194005},
{"piece":"barkflake","x":3.779132,"z":-4.099438,"turn":5.589665,"scale":0.846215,"seed":6442796},
{"piece":"barkflake","x":3.695651,"z":-4.206843,"turn":3.658547,"scale":1.223595,"seed":2532352},
{"piece":"barkflake","x":2.600475,"z":3.691703,"turn":1.280451,"scale":0.722824,"seed":4012418},
{"piece":"barkflake","x":2.884891,"z":3.393081,"turn":1.232168,"scale":1.197953,"seed":3498823},
{"piece":"barkflake","x":2.446395,"z":3.688004,"turn":5.223418,"scale":0.911549,"seed":7481453},
{"piece":"barkflake","x":3.100787,"z":3.883597,"turn":3.842845,"scale":1.085369,"seed":7570650},
{"piece":"barkflake","x":3.186733,"z":3.608283,"turn":5.792619,"scale":1.054417,"seed":4768840},
{"piece":"barkflake","x":3.218605,"z":4.03491,"turn":3.796961,"scale":1.218561,"seed":8570967},
{"piece":"barkflake","x":-2.771635,"z":3.981665,"turn":6.04803,"scale":0.826816,"seed":575327},
{"piece":"barkflake","x":-2.837446,"z":3.868845,"turn":0.980137,"scale":0.997637,"seed":6481197},
{"piece":"barkflake","x":-2.504729,"z":3.396576,"turn":4.0966,"scale":0.816169,"seed":3943601},
{"piece":"barkflake","x":-4.25531,"z":-2.273859,"turn":4.662743,"scale":1.198609,"seed":293360},
{"piece":"barkflake","x":-4.192436,"z":-2.033665,"turn":0.050386,"scale":0.930098,"seed":5072221},
{"piece":"barkflake","x":-3.928164,"z":-1.937581,"turn":1.697082,"scale":0.742338,"seed":1694040},
{"piece":"barkflake","x":3.96324,"z":-4.817565,"turn":0.660786,"scale":1.005544,"seed":8469236},
{"piece":"barkflake","x":3.164342,"z":-4.309704,"turn":6.224345,"scale":1.058394,"seed":4994666},
{"piece":"barkflake","x":3.942179,"z":-4.416326,"turn":1.083718,"scale":0.926927,"seed":5596595},
{"piece":"twig","x":-4.332948,"z":3.486393,"turn":5.819008,"scale":0.964298,"seed":7033993},
{"piece":"twig","x":-4.61807,"z":3.969776,"turn":5.29733,"scale":0.912056,"seed":2595441},
{"piece":"twig","x":-4.508493,"z":3.550549,"turn":2.215509,"scale":1.139791,"seed":4241746},
{"piece":"twig","x":-2.485652,"z":-3.930715,"turn":6.241745,"scale":0.847922,"seed":6979360},
{"piece":"twig","x":-2.720033,"z":-4.2729,"turn":5.007301,"scale":0.76763,"seed":8022136},
{"piece":"twig","x":-2.846868,"z":-3.897793,"turn":1.483562,"scale":0.955924,"seed":7904809},
{"piece":"twig","x":-1.283831,"z":4.216045,"turn":4.496188,"scale":0.999948,"seed":4037359},
{"piece":"twig","x":-1.635977,"z":4.230672,"turn":3.056005,"scale":1.005423,"seed":2904571},
{"piece":"twig","x":-1.474808,"z":3.809695,"turn":4.694475,"scale":1.107054,"seed":6732543},
{"piece":"twig","x":3.573632,"z":-2.243837,"turn":5.789701,"scale":1.130376,"seed":4746859},
{"piece":"twig","x":3.885731,"z":-2.37816,"turn":1.4187,"scale":0.822124,"seed":5341863},
{"piece":"twig","x":3.298433,"z":-2.856088,"turn":5.07827,"scale":0.924363,"seed":7435647},
{"piece":"twig","x":-4.44129,"z":1.356298,"turn":5.305418,"scale":1.092399,"seed":7660797},
{"piece":"twig","x":-3.923945,"z":1.668722,"turn":3.614508,"scale":1.218555,"seed":7597246},
{"piece":"twig","x":-4.481699,"z":1.386309,"turn":3.236377,"scale":1.054502,"seed":725656},
{"piece":"twig","x":2.071096,"z":4.316616,"turn":3.516959,"scale":1.01283,"seed":3996708},
{"piece":"twig","x":1.653378,"z":4.73764,"turn":0.725203,"scale":1.085085,"seed":6210016},
{"piece":"twig","x":1.40263,"z":4.133987,"turn":1.885311,"scale":1.151552,"seed":6798270},
{"piece":"twig","x":3.252625,"z":2.911263,"turn":1.533748,"scale":1.079006,"seed":6073903},
{"piece":"twig","x":3.566413,"z":2.25404,"turn":2.656107,"scale":0.830533,"seed":607168},
{"piece":"twig","x":3.047452,"z":2.391628,"turn":2.746964,"scale":0.763435,"seed":3079488},
{"piece":"twig","x":3.789774,"z":-0.955058,"turn":0.108411,"scale":1.103824,"seed":3872261},
{"piece":"twig","x":3.711339,"z":-0.737737,"turn":4.466289,"scale":1.118425,"seed":8854112},
{"piece":"stone","x":3.216293,"z":-0.460469,"turn":4.871535,"scale":1.049135,"seed":2952714},
{"piece":"stone","x":2.811103,"z":-0.547862,"turn":1.039293,"scale":1.189871,"seed":4924392},
{"piece":"stone","x":2.500416,"z":0.041805,"turn":6.130313,"scale":0.950742,"seed":697933},
{"piece":"stone","x":3.199798,"z":-0.684919,"turn":3.430685,"scale":0.802274,"seed":7397366},
{"piece":"stone","x":2.441424,"z":2.178744,"turn":0.676984,"scale":1.039809,"seed":680023},
{"piece":"stone","x":2.230485,"z":2.676137,"turn":3.096188,"scale":0.744174,"seed":7957265},
{"piece":"stone","x":2.435306,"z":2.724891,"turn":0.905811,"scale":1.177351,"seed":1064525},
{"piece":"stone","x":2.552849,"z":2.40417,"turn":0.066649,"scale":0.836887,"seed":1207123},
{"piece":"stone","x":2.355579,"z":-1.53274,"turn":0.883725,"scale":1.20384,"seed":1528657},
{"piece":"stone","x":2.030908,"z":-1.797371,"turn":0.595426,"scale":0.78909,"seed":3450533},
{"piece":"stone","x":1.9931,"z":-1.576861,"turn":2.495812,"scale":1.081079,"seed":1262864},
{"piece":"stone","x":1.967566,"z":-1.431837,"turn":1.771687,"scale":0.913728,"seed":924498},
{"piece":"stone","x":-4.203703,"z":-3.174061,"turn":4.327695,"scale":0.833501,"seed":3937827},
{"piece":"stone","x":-4.255204,"z":-3.299933,"turn":1.129914,"scale":1.208193,"seed":53118},
{"piece":"stone","x":-4.256707,"z":-3.506103,"turn":5.956698,"scale":0.803724,"seed":8180619},
{"piece":"stone","x":-3.8662,"z":-2.880861,"turn":0.176386,"scale":1.228336,"seed":3377815},
{"piece":"cap","x":1.118041,"z":-0.730032,"turn":5.369813,"scale":0.809928,"seed":6166631},
{"piece":"cap","x":1.526923,"z":-1.208939,"turn":1.597807,"scale":1.186302,"seed":850636},
{"piece":"cap","x":1.110572,"z":-1.168971,"turn":2.986481,"scale":0.795488,"seed":1053048},
{"piece":"cap","x":1.468216,"z":-1.275172,"turn":2.515834,"scale":1.182984,"seed":4764542},
{"piece":"cap","x":4.503901,"z":-1.053223,"turn":3.386778,"scale":0.743792,"seed":8174072},
{"piece":"cap","x":4.179557,"z":-1.379427,"turn":4.653264,"scale":0.710282,"seed":3974412},
{"piece":"cap","x":4.421373,"z":-1.791559,"turn":6.013665,"scale":0.778284,"seed":8361971},
{"piece":"cap","x":4.449373,"z":-1.221953,"turn":1.920493,"scale":0.769794,"seed":926984},
{"piece":"cap","x":-1.083624,"z":-2.496198,"turn":2.130316,"scale":0.731262,"seed":4301849},
{"piece":"toadstool","x":4.393621,"z":-2.102091,"turn":5.525513,"scale":1.00593,"seed":1107559},
{"piece":"toadstool","x":4.462154,"z":-2.363292,"turn":5.388328,"scale":0.894665,"seed":2471486},
{"piece":"toadstool","x":4.279539,"z":-2.450643,"turn":3.45476,"scale":1.127097,"seed":654395},
{"piece":"toadstool","x":4.577241,"z":-2.543896,"turn":6.200707,"scale":1.123432,"seed":5718300},
{"piece":"toadstool","x":-2.063515,"z":-2.637233,"turn":4.612998,"scale":0.914161,"seed":3258090},
{"piece":"toadstool","x":-2.01131,"z":-2.996744,"turn":5.443873,"scale":0.874462,"seed":7626071},
{"piece":"toadstool","x":-2.050319,"z":-3.139635,"turn":1.123081,"scale":0.833561,"seed":1720188},
{"piece":"toadstool","x":-2.174544,"z":-2.727968,"turn":1.551445,"scale":1.012263,"seed":8728285},
{"piece":"chanterelle","x":2.046231,"z":-3.971667,"turn":5.438571,"scale":0.885427,"seed":6743302},
{"piece":"chanterelle","x":2.296453,"z":-3.645868,"turn":2.931845,"scale":0.955293,"seed":3379449},
{"piece":"chanterelle","x":2.481497,"z":-3.857795,"turn":3.907479,"scale":1.119105,"seed":901008},
{"piece":"chanterelle","x":0.150627,"z":-3.25689,"turn":5.173441,"scale":1.069807,"seed":2828163},
{"piece":"chanterelle","x":0.631143,"z":-3.09589,"turn":4.602847,"scale":1.112696,"seed":3119232},
{"piece":"chanterelle","x":0.192945,"z":-3.236872,"turn":0.626318,"scale":0.76421,"seed":1857401},
{"piece":"chanterelle","x":4.378351,"z":-0.63954,"turn":1.156501,"scale":1.172223,"seed":6847422},
{"piece":"chanterelle","x":4.401281,"z":-0.304946,"turn":3.502418,"scale":0.782805,"seed":6304065},
{"piece":"chanterelle","x":4.402908,"z":-0.602519,"turn":3.106975,"scale":0.872276,"seed":5304817},
{"piece":"chanterelle","x":4.333187,"z":3.783703,"turn":0.369704,"scale":1.011829,"seed":7031841},
{"piece":"pebbles","x":3.01178,"z":-1.829173,"turn":4.278928,"scale":0.765868,"seed":7719016},
{"piece":"pebbles","x":2.779137,"z":-2.202087,"turn":4.950284,"scale":0.915458,"seed":3459110},
{"piece":"pebbles","x":2.742714,"z":-2.023607,"turn":5.532657,"scale":1.179456,"seed":224824},
{"piece":"pebbles","x":3.223639,"z":-2.313276,"turn":6.045785,"scale":0.820894,"seed":2339083},
{"piece":"pebbles","x":2.330231,"z":1.113723,"turn":1.343086,"scale":0.77377,"seed":5538235},
{"piece":"pebbles","x":2.342837,"z":1.502162,"turn":0.059247,"scale":1.006009,"seed":3077764},
{"piece":"pebbles","x":1.507185,"z":1.408714,"turn":5.775898,"scale":1.074376,"seed":8624277},
{"piece":"pebbles","x":1.978764,"z":1.239982,"turn":4.651734,"scale":1.160291,"seed":1098189},
{"piece":"pebbles","x":2.963701,"z":3.217563,"turn":0.276223,"scale":1.153564,"seed":7142585},
{"piece":"pebbles","x":2.539369,"z":3.32556,"turn":3.493824,"scale":0.891714,"seed":3273648},
{"piece":"pebbles","x":2.376362,"z":3.851983,"turn":0.754388,"scale":0.882438,"seed":6930472},
{"piece":"pebbles","x":2.500523,"z":3.046041,"turn":5.946757,"scale":0.910072,"seed":2498016},
{"piece":"pebbles","x":-2.168373,"z":-0.42115,"turn":4.433156,"scale":0.751228,"seed":8773486},
{"piece":"cone","x":3.057017,"z":-2.922642,"turn":2.745814,"scale":1.135044,"seed":4249531},
{"piece":"cone","x":3.200551,"z":-2.878285,"turn":1.137484,"scale":1.21,"seed":448648},
{"piece":"cone","x":3.434713,"z":-2.55495,"turn":1.655817,"scale":1.158386,"seed":7952636},
{"piece":"cone","x":-3.369305,"z":0.08818,"turn":4.940352,"scale":0.842654,"seed":7183472},
{"piece":"cone","x":-3.801193,"z":0.358877,"turn":1.457491,"scale":1.037882,"seed":3573961},
{"piece":"cone","x":-3.944685,"z":0.352656,"turn":1.860597,"scale":1.057164,"seed":4449041},
{"piece":"cone","x":-2.44533,"z":-1.082141,"turn":1.746949,"scale":1.095503,"seed":8422281},
{"piece":"cone","x":-3.071041,"z":-0.803842,"turn":5.076424,"scale":0.955149,"seed":3613738},
{"piece":"cone","x":-3.039898,"z":-1.32062,"turn":5.240163,"scale":1.208905,"seed":5796807},
{"piece":"cone","x":-4.456378,"z":-1.75839,"turn":3.856109,"scale":0.745258,"seed":8324105},
{"piece":"cone","x":-3.787027,"z":-1.936986,"turn":5.725072,"scale":1.036588,"seed":2065845},
{"piece":"cone","x":-3.920767,"z":-2.270738,"turn":2.184907,"scale":0.898544,"seed":5809290},
{"piece":"cone","x":3.022437,"z":-0.6876,"turn":1.864677,"scale":1.167186,"seed":6972105},
{"piece":"cone","x":2.417201,"z":-0.619517,"turn":1.321838,"scale":0.991981,"seed":6664609},
{"piece":"cone","x":2.462878,"z":-0.874578,"turn":5.958225,"scale":1.185458,"seed":1644173},
{"piece":"cone","x":-1.871083,"z":2.691315,"turn":4.365231,"scale":1.211699,"seed":7721444},
{"piece":"cone","x":-1.505769,"z":2.581286,"turn":0.666457,"scale":0.731415,"seed":5081778},
{"piece":"cone","x":-1.540358,"z":2.814515,"turn":1.810709,"scale":1.083225,"seed":3446839},
{"piece":"cone","x":-1.721669,"z":-3.464855,"turn":4.026614,"scale":0.819241,"seed":4724631},
{"piece":"cone","x":-1.861023,"z":-3.653553,"turn":2.577715,"scale":0.832677,"seed":7031857},
{"piece":"cone","x":-2.190611,"z":-3.796634,"turn":5.135035,"scale":1.097718,"seed":5759138},
{"piece":"cone","x":-0.880972,"z":3.177883,"turn":5.59546,"scale":0.850447,"seed":7804081},
{"piece":"acorn","x":-1.554292,"z":3.018808,"turn":4.595472,"scale":0.71395,"seed":2279789},
{"piece":"acorn","x":-1.185963,"z":3.685182,"turn":5.444265,"scale":0.936233,"seed":1046753},
{"piece":"acorn","x":-1.311534,"z":3.451056,"turn":0.107685,"scale":1.203681,"seed":5622343},
{"piece":"acorn","x":-1.819037,"z":3.620977,"turn":5.051846,"scale":0.908157,"seed":3373310},
{"piece":"acorn","x":-1.846213,"z":3.433111,"turn":3.992628,"scale":1.107496,"seed":2211746},
{"piece":"acorn","x":-1.837131,"z":3.400301,"turn":5.805913,"scale":1.021316,"seed":1798125},
{"piece":"acorn","x":1.797833,"z":0.232589,"turn":6.033183,"scale":1.122855,"seed":7492747},
{"piece":"acorn","x":1.511016,"z":0.385304,"turn":1.992769,"scale":1.108403,"seed":1274753},
{"piece":"acorn","x":1.614252,"z":0.136823,"turn":5.371832,"scale":0.825735,"seed":1401918},
{"piece":"acorn","x":-4.067403,"z":3.310657,"turn":3.93089,"scale":0.978428,"seed":8876471},
{"piece":"acorn","x":-4.217413,"z":3.968281,"turn":2.771738,"scale":0.96554,"seed":5208758},
{"piece":"seed","x":0.124191,"z":-2.133184,"turn":5.303929,"scale":0.841186,"seed":7264762},
{"piece":"seed","x":0.69543,"z":-2.76681,"turn":2.143611,"scale":1.224859,"seed":2519752},
{"piece":"seed","x":-3.744416,"z":1.057211,"turn":3.830343,"scale":1.044539,"seed":440021},
{"piece":"seed","x":-3.36814,"z":0.782608,"turn":3.517472,"scale":1.032418,"seed":5490159},
{"piece":"seed","x":-0.68298,"z":3.37549,"turn":3.488636,"scale":0.952964,"seed":5403086},
{"piece":"seed","x":-0.516195,"z":2.950275,"turn":4.977911,"scale":0.95948,"seed":2251131},
{"piece":"seed","x":-1.354333,"z":2.175029,"turn":4.132786,"scale":0.821429,"seed":8704482},
{"piece":"seed","x":-1.573135,"z":2.375309,"turn":0.609237,"scale":0.933617,"seed":8815424},
{"piece":"seed","x":1.235497,"z":-2.129038,"turn":0.812684,"scale":1.012262,"seed":6231400},
{"piece":"seed","x":1.053075,"z":-2.504311,"turn":1.903708,"scale":1.088171,"seed":5222446},
{"piece":"lichen","x":-3.211555,"z":2.024919,"turn":4.895983,"scale":0.965952,"seed":5358083},
{"piece":"lichen","x":-3.141755,"z":2.253834,"turn":3.959282,"scale":0.824757,"seed":2447410},
{"piece":"lichen","x":-3.667139,"z":1.770799,"turn":3.499365,"scale":1.214111,"seed":7834077},
{"piece":"lichen","x":-3.280054,"z":2.42901,"turn":2.195382,"scale":0.940604,"seed":659838},
{"piece":"lichen","x":-1.482144,"z":0.19343,"turn":1.220746,"scale":1.145109,"seed":5076616},
{"piece":"lichen","x":4.136689,"z":-3.958499,"turn":6.204479,"scale":0.806689,"seed":1205286},
{"piece":"lichen","x":3.664682,"z":-3.629537,"turn":0.671493,"scale":0.84129,"seed":386993},
{"piece":"lichen","x":4.237434,"z":-4.33256,"turn":1.145076,"scale":0.799451,"seed":1709057},
{"piece":"lichen","x":-1.684181,"z":2.952594,"turn":4.024708,"scale":0.949923,"seed":1974098},
{"piece":"lichen","x":-1.054679,"z":2.978999,"turn":1.976611,"scale":1.138104,"seed":4276060},
{"piece":"lichen","x":-1.781892,"z":3.155714,"turn":1.842022,"scale":1.03111,"seed":2757688},
{"piece":"lichen","x":-1.016732,"z":3.538851,"turn":0.462505,"scale":0.727477,"seed":7657881},
{"piece":"lichen","x":3.050391,"z":1.330443,"turn":4.406687,"scale":0.866899,"seed":2556182},
{"piece":"lichen","x":3.809329,"z":1.141287,"turn":1.984961,"scale":0.771952,"seed":6953727},
{"piece":"lichen","x":3.518118,"z":1.538199,"turn":5.338628,"scale":0.95058,"seed":8083829},
{"piece":"lichen","x":3.819108,"z":1.054021,"turn":4.184363,"scale":1.117328,"seed":7081865},
{"piece":"lichen","x":-3.559228,"z":0.412448,"turn":5.021392,"scale":1.163761,"seed":218409},
{"piece":"lichen","x":-3.978774,"z":0.613839,"turn":5.800577,"scale":1.177755,"seed":1270948},
{"piece":"lichen","x":-3.896092,"z":0.653044,"turn":3.1557,"scale":0.811915,"seed":2178013},
{"piece":"lichen","x":-3.619135,"z":0.235124,"turn":6.026873,"scale":0.965835,"seed":4468417},
{"piece":"lichen","x":-3.541424,"z":-4.495991,"turn":4.029117,"scale":1.1232,"seed":5249571},
{"piece":"lichen","x":-3.607459,"z":-4.347476,"turn":2.584058,"scale":0.966569,"seed":58341},
{"piece":"lichen","x":-3.301199,"z":-4.570745,"turn":4.382038,"scale":0.964908,"seed":549018},
{"piece":"lichen","x":-3.412248,"z":-4.658534,"turn":0.08195,"scale":1.212777,"seed":500848},
{"piece":"lichen","x":-1.35728,"z":0.483367,"turn":5.778253,"scale":1.027927,"seed":8947222},
{"piece":"lichen","x":-1.875044,"z":0.154414,"turn":5.589707,"scale":1.046388,"seed":7058349},
{"piece":"lichen","x":-1.53551,"z":0.383701,"turn":1.239798,"scale":1.015741,"seed":8382734},
{"piece":"sprout","x":0.990654,"z":-2.235768,"turn":2.815051,"scale":0.828216,"seed":2678874},
{"piece":"sprout","x":1.069676,"z":-2.663725,"turn":0.628933,"scale":0.926991,"seed":4562205},
{"piece":"sprout","x":0.984484,"z":-2.985193,"turn":3.232276,"scale":0.752263,"seed":3564040},
{"piece":"sprout","x":-4.007522,"z":2.125034,"turn":4.054769,"scale":0.786204,"seed":36243},
{"piece":"sprout","x":-3.600841,"z":1.795323,"turn":5.549301,"scale":0.84138,"seed":8283653},
{"piece":"sprout","x":-3.827428,"z":2.279971,"turn":3.296304,"scale":1.165674,"seed":7300273},
{"piece":"sprout","x":-4.440755,"z":1.766685,"turn":5.229879,"scale":1.074576,"seed":1445812},
{"piece":"sprout","x":-4.060495,"z":1.555859,"turn":0.947366,"scale":0.829958,"seed":8217236},
{"piece":"sprout","x":-4.090386,"z":1.976438,"turn":2.656623,"scale":0.983462,"seed":7418339},
{"piece":"sprout","x":4.198256,"z":3.570199,"turn":5.432399,"scale":1.153742,"seed":7621442},
{"piece":"sprout","x":4.276584,"z":3.394396,"turn":3.160799,"scale":0.712976,"seed":8436224},
{"piece":"sprout","x":3.776874,"z":3.72282,"turn":5.270288,"scale":0.723425,"seed":3801923},
{"piece":"woodlouse","x":2.262338,"z":-3.767914,"turn":0.189842,"scale":0.964009,"seed":1400702},
{"piece":"woodlouse","x":2.231122,"z":-4.557797,"turn":0.140081,"scale":1.205579,"seed":2757297},
{"piece":"woodlouse","x":2.604028,"z":-4.513621,"turn":1.357535,"scale":1.143391,"seed":8020625},
{"piece":"woodlouse","x":0.101336,"z":-3.964119,"turn":0.310717,"scale":0.890355,"seed":7907158},
{"piece":"woodlouse","x":0.444135,"z":-4.19654,"turn":4.465842,"scale":1.118531,"seed":6240224},
{"piece":"woodlouse","x":0.11313,"z":-4.003247,"turn":2.391745,"scale":0.777276,"seed":8105682},
{"piece":"woodlouse","x":-3.49385,"z":3.110253,"turn":0.772149,"scale":0.767794,"seed":8644314},
{"piece":"liverwort","x":-3.351988,"z":-4.776307,"turn":2.734202,"scale":0.898424,"seed":1462659},
{"piece":"liverwort","x":-3.184578,"z":-4.480607,"turn":2.150463,"scale":0.992985,"seed":8742840},
{"piece":"liverwort","x":-3.612947,"z":-4.653016,"turn":5.083237,"scale":1.026406,"seed":139132},
{"piece":"liverwort","x":-3.819622,"z":-4.423409,"turn":3.585685,"scale":1.051619,"seed":7039466},
{"piece":"liverwort","x":2.162381,"z":-0.288663,"turn":5.804624,"scale":1.192645,"seed":6621067},
{"piece":"liverwort","x":2.37585,"z":-0.630373,"turn":3.847031,"scale":1.115394,"seed":8270068},
{"piece":"liverwort","x":1.909697,"z":-0.515052,"turn":5.683239,"scale":0.943087,"seed":4103799},
{"piece":"liverwort","x":2.138714,"z":-0.17021,"turn":5.837477,"scale":0.799429,"seed":6560316},
{"piece":"liverwort","x":4.633245,"z":1.25072,"turn":0.048449,"scale":0.855334,"seed":4620039},
{"piece":"liverwort","x":4.217728,"z":1.200501,"turn":1.851925,"scale":1.121697,"seed":4437131},
{"piece":"liverwort","x":4.006403,"z":1.664563,"turn":4.715453,"scale":0.974737,"seed":2662544},
{"piece":"liverwort","x":4.331978,"z":0.943163,"turn":4.042817,"scale":0.999586,"seed":8248758},
{"piece":"feather","x":3.986626,"z":0.790828,"turn":4.370348,"scale":0.98844,"seed":8188240},
{"piece":"feather","x":-3.445548,"z":-2.965349,"turn":1.743772,"scale":0.788998,"seed":6425606},
{"piece":"feather","x":-4.134392,"z":4.127789,"turn":2.139148,"scale":0.830802,"seed":2539499},
{"piece":"feather","x":-0.973651,"z":2.944516,"turn":6.244799,"scale":0.976768,"seed":678675},
{"piece":"snail","x":3.462469,"z":2.869306,"turn":3.889018,"scale":1.116411,"seed":6701818},
{"piece":"snail","x":3.299591,"z":0.261851,"turn":1.076339,"scale":1.071931,"seed":2892595},
{"piece":"snail","x":-1.937582,"z":3.212707,"turn":5.829865,"scale":1.111003,"seed":1744107},
{"piece":"snail","x":-3.939977,"z":1.845549,"turn":2.780785,"scale":1.210414,"seed":5362369},
{"piece":"beetle","x":1.443614,"z":-0.650152,"turn":2.91987,"scale":0.868251,"seed":6369282},
{"piece":"beetle","x":-0.531213,"z":3.043927,"turn":0.916568,"scale":1.005762,"seed":7002161},
{"piece":"beetle","x":3.862777,"z":1.936251,"turn":5.703867,"scale":1.1313,"seed":2285920},
{"piece":"beetle","x":1.228739,"z":2.84957,"turn":3.389933,"scale":1.212271,"seed":8040093},
{"piece":"beetle","x":-2.944145,"z":-3.807195,"turn":5.542305,"scale":0.919145,"seed":3281083},
{"piece":"beetle","x":2.170094,"z":2.74437,"turn":5.934313,"scale":0.7503,"seed":1403584},
{"piece":"ant","x":3.360307,"z":1.258766,"turn":0.019479,"scale":0.740251,"seed":1891841},
{"piece":"ant","x":2.906001,"z":0.895621,"turn":4.089185,"scale":0.869659,"seed":4763736},
{"piece":"ant","x":2.926609,"z":1.227828,"turn":3.334397,"scale":0.971313,"seed":67650},
{"piece":"ant","x":2.662074,"z":1.059285,"turn":2.358767,"scale":1.068461,"seed":5610939},
{"piece":"ant","x":1.764086,"z":2.205932,"turn":1.685073,"scale":0.796627,"seed":2983319},
{"piece":"ant","x":1.801265,"z":1.951746,"turn":3.605032,"scale":1.021698,"seed":7283405},
{"piece":"ant","x":1.249989,"z":2.528483,"turn":4.01666,"scale":1.147009,"seed":6906504},
{"piece":"ant","x":1.789017,"z":1.877518,"turn":5.773346,"scale":0.969725,"seed":8069444},
{"piece":"resin","x":-2.276333,"z":-1.360907,"turn":-0.48,"scale":1.06,"seed":6946257,"host":"pine","y":1.723858},
{"piece":"resin","x":-2.325921,"z":-1.395648,"turn":-0.48,"scale":1.06,"seed":327107,"host":"pine","y":1.850886},
{"piece":"resin","x":-2.442821,"z":-1.462482,"turn":-0.48,"scale":1.06,"seed":8480841,"host":"pine","y":2.130899},
{"piece":"resin","x":1.630762,"z":-1.306446,"turn":-0.09,"scale":1.06,"seed":2720887,"host":"lean","y":1.50897},
{"piece":"resin","x":1.716704,"z":-1.30266,"turn":-0.09,"scale":1.06,"seed":2766892,"host":"lean","y":1.646854},
{"piece":"resin","x":1.714667,"z":-1.473948,"turn":-0.09,"scale":1.06,"seed":445303,"host":"lean","y":1.850696},
{"piece":"needles","x":-4.834107,"z":-4.713943,"turn":4.353386,"scale":1.119081,"seed":7739268},
{"piece":"needles","x":-4.858098,"z":-4.508683,"turn":1.434783,"scale":1.110859,"seed":2602912},
{"piece":"needles","x":-4.705019,"z":-4.054031,"turn":5.643053,"scale":1.143263,"seed":4314114},
{"piece":"needles","x":-4.83124,"z":-3.80747,"turn":5.957698,"scale":1.038472,"seed":2850167},
{"piece":"needles","x":-4.731297,"z":-3.498781,"turn":5.428352,"scale":1.189493,"seed":4908857},
{"piece":"needles","x":-4.936584,"z":-2.942203,"turn":5.438093,"scale":0.958638,"seed":4418233},
{"piece":"needles","x":-4.700844,"z":-2.782441,"turn":1.5535,"scale":1.171484,"seed":5665619},
{"piece":"needles","x":-4.701195,"z":-2.343852,"turn":1.032453,"scale":1.035201,"seed":425573},
{"piece":"needles","x":-4.755828,"z":-2.0594,"turn":0.421755,"scale":1.222244,"seed":4976185},
{"piece":"needles","x":-4.829992,"z":-1.685657,"turn":5.366653,"scale":0.986602,"seed":2672746},
{"piece":"needles","x":-4.911268,"z":-1.144294,"turn":4.372905,"scale":1.088838,"seed":6923661},
{"piece":"needles","x":-4.750805,"z":-0.986801,"turn":2.062705,"scale":0.997799,"seed":1120202},
{"piece":"needles","x":-4.791654,"z":-0.601636,"turn":0.898381,"scale":1.240528,"seed":5491808},
{"piece":"needles","x":-4.752462,"z":-0.169013,"turn":2.798894,"scale":1.100554,"seed":4775837},
{"piece":"needles","x":-4.734433,"z":0.212617,"turn":0.244809,"scale":1.027337,"seed":5265271},
{"piece":"needles","x":-4.837812,"z":0.525524,"turn":2.57838,"scale":0.985274,"seed":752763},
{"piece":"needles","x":-4.888634,"z":0.889306,"turn":1.332294,"scale":1.04219,"seed":4990115},
{"piece":"needles","x":-4.735288,"z":1.289005,"turn":2.513719,"scale":0.956024,"seed":4411859},
{"piece":"needles","x":-4.862204,"z":1.609861,"turn":5.05359,"scale":1.027573,"seed":893961},
{"piece":"needles","x":-4.783506,"z":2.077503,"turn":6.065119,"scale":0.968514,"seed":7869598},
{"piece":"needles","x":-4.8785,"z":2.244838,"turn":6.118499,"scale":1.051034,"seed":995668},
{"piece":"needles","x":-4.746593,"z":2.76935,"turn":2.035401,"scale":0.918754,"seed":4547165},
{"piece":"needles","x":-4.765945,"z":2.919321,"turn":5.389231,"scale":1.20272,"seed":3169067},
{"piece":"needles","x":-4.816977,"z":3.288161,"turn":4.220492,"scale":1.22481,"seed":751311},
{"piece":"needles","x":-4.818048,"z":3.75667,"turn":3.204331,"scale":1.21979,"seed":7561330},
{"piece":"needles","x":-4.70221,"z":4.168852,"turn":1.962382,"scale":1.255697,"seed":6640368},
{"piece":"needles","x":-4.829585,"z":4.561419,"turn":2.463638,"scale":1.11109,"seed":3944938},
{"piece":"needles","x":-4.752213,"z":4.772847,"turn":0.435284,"scale":1.142209,"seed":6675540},
{"piece":"needles","x":-4.444923,"z":-4.881254,"turn":2.22972,"scale":1.170958,"seed":5103411},
{"piece":"needles","x":-4.55934,"z":-4.48779,"turn":2.240315,"scale":1.2483,"seed":6781235},
{"piece":"needles","x":-4.459684,"z":-4.01434,"turn":2.378353,"scale":0.92855,"seed":7510412},
{"piece":"needles","x":-4.390778,"z":-3.726432,"turn":3.98035,"scale":1.246306,"seed":8747858},
{"piece":"needles","x":-4.481533,"z":-3.371793,"turn":3.115054,"scale":1.140853,"seed":5364290},
{"piece":"needles","x":-4.392737,"z":-3.141141,"turn":0.13441,"scale":0.984033,"seed":3291610},
{"piece":"needles","x":-4.367562,"z":-2.697299,"turn":4.512689,"scale":1.210636,"seed":2695381},
{"piece":"needles","x":-4.361651,"z":-2.386363,"turn":5.57815,"scale":0.926794,"seed":4007949},
{"piece":"needles","x":-4.358094,"z":-2.029664,"turn":4.466891,"scale":1.132369,"seed":2386332},
{"piece":"needles","x":-4.439056,"z":-1.632917,"turn":2.433526,"scale":1.172728,"seed":5468459},
{"piece":"needles","x":-4.343774,"z":-1.26757,"turn":5.903939,"scale":1.043547,"seed":2405737},
{"piece":"needles","x":-4.552199,"z":-1.014206,"turn":0.905996,"scale":1.241788,"seed":2412643},
{"piece":"needles","x":-4.393353,"z":-0.58372,"turn":1.389577,"scale":1.209667,"seed":5504584},
{"piece":"needles","x":-4.383891,"z":-0.141995,"turn":6.089564,"scale":0.989757,"seed":5815568},
{"piece":"needles","x":-4.567832,"z":0.086523,"turn":2.047885,"scale":1.058024,"seed":1310251},
{"piece":"needles","x":-4.516714,"z":0.453223,"turn":0.966225,"scale":1.266982,"seed":6341995},
{"piece":"needles","x":-4.472407,"z":0.970043,"turn":5.976491,"scale":0.92005,"seed":8907447},
{"piece":"needles","x":-4.435405,"z":1.300169,"turn":3.119679,"scale":1.09927,"seed":1162467},
{"piece":"needles","x":-4.579575,"z":1.519163,"turn":2.171104,"scale":1.124673,"seed":8204866},
{"piece":"needles","x":-4.36161,"z":1.91242,"turn":0.250635,"scale":1.146038,"seed":7748195},
{"piece":"needles","x":-4.446706,"z":2.362341,"turn":0.52975,"scale":1.011061,"seed":718572},
{"piece":"needles","x":-4.346593,"z":2.745402,"turn":4.343242,"scale":0.934728,"seed":6265937},
{"piece":"needles","x":-4.47685,"z":3.060547,"turn":5.192139,"scale":1.142162,"seed":1338081},
{"piece":"needles","x":-4.455214,"z":3.392392,"turn":1.055624,"scale":1.154197,"seed":7369083},
{"piece":"needles","x":-4.398201,"z":3.778084,"turn":3.049186,"scale":1.148899,"seed":285784},
{"piece":"needles","x":-4.427053,"z":4.019178,"turn":5.372311,"scale":1.054319,"seed":594780},
{"piece":"needles","x":-4.460563,"z":4.403751,"turn":5.198401,"scale":1.05133,"seed":1000723},
{"piece":"needles","x":-4.406968,"z":4.816511,"turn":3.3338,"scale":1.131731,"seed":5055127},
{"piece":"needles","x":-4.003442,"z":-4.759098,"turn":6.046807,"scale":1.037022,"seed":5643063},
{"piece":"needles","x":-4.166746,"z":-4.437697,"turn":2.661184,"scale":1.208483,"seed":6724610},
{"piece":"needles","x":-4.125526,"z":-4.199957,"turn":3.985823,"scale":0.969223,"seed":4138970},
{"piece":"needles","x":-4.05849,"z":-3.695523,"turn":1.087781,"scale":0.937857,"seed":27459},
{"piece":"needles","x":-4.041362,"z":-3.290172,"turn":1.938481,"scale":0.947248,"seed":8948338},
{"piece":"needles","x":-4.175741,"z":-3.134233,"turn":4.150584,"scale":1.14556,"seed":2834595},
{"piece":"needles","x":-4.197041,"z":-2.569621,"turn":2.260579,"scale":1.249331,"seed":2934717},
{"piece":"needles","x":-4.192482,"z":-2.223742,"turn":3.856269,"scale":1.135759,"seed":2424747},
{"piece":"needles","x":-4.139445,"z":-2.084786,"turn":3.53546,"scale":0.913175,"seed":5117017},
{"piece":"needles","x":-4.138208,"z":-1.643595,"turn":0.190168,"scale":0.994116,"seed":4729050},
{"piece":"needles","x":-4.012586,"z":-1.313883,"turn":6.251671,"scale":0.951446,"seed":4783684},
{"piece":"needles","x":-4.042266,"z":-0.915809,"turn":2.836313,"scale":1.247444,"seed":905484},
{"piece":"needles","x":-3.993231,"z":-0.483608,"turn":0.334196,"scale":1.073537,"seed":6721008},
{"piece":"needles","x":-4.219907,"z":-0.293467,"turn":5.361468,"scale":0.969328,"seed":5149522},
{"piece":"needles","x":-4.022381,"z":0.076084,"turn":2.023594,"scale":1.173939,"seed":1725788},
{"piece":"needles","x":-4.150677,"z":0.493576,"turn":0.670104,"scale":0.927099,"seed":8686377},
{"piece":"needles","x":-4.169085,"z":0.94204,"turn":3.89866,"scale":0.980263,"seed":3779871},
{"piece":"needles","x":-4.048538,"z":1.248164,"turn":1.679798,"scale":1.044719,"seed":6859618},
{"piece":"needles","x":-4.199045,"z":1.626621,"turn":3.362951,"scale":1.182226,"seed":5952014},
{"piece":"needles","x":-4.049462,"z":1.885882,"turn":6.000171,"scale":0.934911,"seed":7147590},
{"piece":"needles","x":-4.044071,"z":2.227411,"turn":2.473174,"scale":1.037148,"seed":7248752},
{"piece":"needles","x":-4.157025,"z":2.703226,"turn":3.236709,"scale":0.949527,"seed":3316196},
{"piece":"needles","x":-4.170757,"z":3.027001,"turn":5.731229,"scale":1.190667,"seed":8718010},
{"piece":"needles","x":-4.211043,"z":3.341834,"turn":4.013706,"scale":1.158996,"seed":6567286},
{"piece":"needles","x":-4.194854,"z":3.640366,"turn":0.478934,"scale":0.993567,"seed":8049311},
{"piece":"needles","x":-4.165717,"z":4.165729,"turn":1.912477,"scale":0.983465,"seed":8688592},
{"piece":"needles","x":-4.18796,"z":4.361176,"turn":5.746059,"scale":0.996482,"seed":6236183},
{"piece":"needles","x":-4.034165,"z":4.837075,"turn":5.6021,"scale":1.133667,"seed":7688567},
{"piece":"needles","x":-3.655638,"z":-4.751798,"turn":0.195194,"scale":1.262769,"seed":8998708},
{"piece":"needles","x":-3.706005,"z":-4.425377,"turn":5.739691,"scale":1.142643,"seed":7719104},
{"piece":"needles","x":-3.641179,"z":-4.202884,"turn":4.450909,"scale":1.096194,"seed":7264891},
{"piece":"needles","x":-3.788463,"z":-3.712934,"turn":4.883827,"scale":0.928021,"seed":124087},
{"piece":"needles","x":-3.688864,"z":-3.426225,"turn":2.290325,"scale":1.242695,"seed":313646},
{"piece":"needles","x":-3.675082,"z":-3.133977,"turn":4.047308,"scale":0.956831,"seed":7330143},
{"piece":"needles","x":-3.779085,"z":-2.697826,"turn":6.224013,"scale":1.214721,"seed":3518835},
{"piece":"needles","x":-3.690593,"z":-2.35982,"turn":3.37145,"scale":0.993431,"seed":6777922},
{"piece":"needles","x":-3.759506,"z":-1.949325,"turn":2.294363,"scale":1.062459,"seed":5568247},
{"piece":"needles","x":-3.691005,"z":-1.66077,"turn":0.136722,"scale":1.082252,"seed":2555806},
{"piece":"needles","x":-3.843144,"z":-1.255654,"turn":4.34353,"scale":1.004805,"seed":8272254},
{"piece":"needles","x":-3.858094,"z":-0.884582,"turn":2.262226,"scale":1.125487,"seed":1504532},
{"piece":"needles","x":-3.829596,"z":-0.566708,"turn":3.382425,"scale":1.264101,"seed":4966710},
{"piece":"needles","x":-3.855961,"z":-0.200344,"turn":0.391017,"scale":1.089674,"seed":2637403},
{"piece":"needles","x":-3.722519,"z":0.287823,"turn":3.478079,"scale":1.180989,"seed":6893297},
{"piece":"needles","x":-3.726635,"z":0.532049,"turn":5.497211,"scale":1.252668,"seed":940300},
{"piece":"needles","x":-3.648092,"z":0.778317,"turn":1.826188,"scale":1.062998,"seed":5807502},
{"piece":"needles","x":-3.748115,"z":1.303423,"turn":5.603608,"scale":0.930121,"seed":3929661},
{"piece":"needles","x":-3.826587,"z":1.625671,"turn":4.020709,"scale":1.245958,"seed":8016833},
{"piece":"needles","x":-3.667007,"z":1.891916,"turn":1.988046,"scale":1.056145,"seed":7148484},
{"piece":"needles","x":-3.855885,"z":2.285915,"turn":1.595592,"scale":0.935548,"seed":1170247},
{"piece":"needles","x":-3.668997,"z":2.725716,"turn":3.37513,"scale":0.996442,"seed":5513310},
{"piece":"needles","x":-3.731743,"z":3.042794,"turn":5.683179,"scale":1.07345,"seed":8139623},
{"piece":"needles","x":-3.635876,"z":3.451599,"turn":4.992192,"scale":0.94474,"seed":5364600},
{"piece":"needles","x":-3.750066,"z":3.708889,"turn":4.909149,"scale":1.087357,"seed":3609635},
{"piece":"needles","x":-3.81199,"z":4.009757,"turn":5.028094,"scale":1.256002,"seed":8343873},
{"piece":"needles","x":-3.738596,"z":4.542052,"turn":1.695942,"scale":1.15378,"seed":4594706},
{"piece":"needles","x":-3.822911,"z":4.751099,"turn":0.366852,"scale":1.01288,"seed":6027202},
{"piece":"needles","x":-3.390816,"z":-4.813578,"turn":2.949528,"scale":0.934827,"seed":2037541},
{"piece":"needles","x":-3.328755,"z":-4.425515,"turn":4.907243,"scale":1.15194,"seed":4522584},
{"piece":"needles","x":-3.345916,"z":-4.169556,"turn":2.313345,"scale":1.200315,"seed":6973910},
{"piece":"needles","x":-3.477395,"z":-3.755391,"turn":2.698992,"scale":1.188378,"seed":4828703},
{"piece":"needles","x":-3.450849,"z":-3.326296,"turn":4.761434,"scale":1.221484,"seed":525149},
{"piece":"needles","x":-3.505887,"z":-2.968725,"turn":3.34552,"scale":1.099642,"seed":5384551},
{"piece":"needles","x":-3.276391,"z":-2.754642,"turn":3.888768,"scale":1.248808,"seed":2625774},
{"piece":"needles","x":-3.3246,"z":-2.396559,"turn":4.311848,"scale":1.053627,"seed":6604084},
{"piece":"needles","x":-3.494246,"z":-1.986188,"turn":6.008836,"scale":1.116793,"seed":1578403},
{"piece":"needles","x":-3.490849,"z":-1.586609,"turn":2.234827,"scale":0.997074,"seed":7581962},
{"piece":"needles","x":-3.287246,"z":-1.342543,"turn":5.284619,"scale":1.05135,"seed":3486767},
{"piece":"needles","x":-3.290359,"z":-0.957347,"turn":4.334462,"scale":1.04629,"seed":3520385},
{"piece":"needles","x":-3.28064,"z":-0.43093,"turn":0.817853,"scale":1.015307,"seed":6982290},
{"piece":"needles","x":-3.396781,"z":-0.171619,"turn":4.807295,"scale":0.936685,"seed":3999726},
{"piece":"needles","x":-3.475604,"z":0.084968,"turn":2.17868,"scale":1.144668,"seed":7402516},
{"piece":"needles","x":-3.28661,"z":0.441545,"turn":5.787337,"scale":1.005669,"seed":969726},
{"piece":"needles","x":-3.462453,"z":0.89835,"turn":2.727031,"scale":0.910514,"seed":4451944},
{"piece":"needles","x":-3.395847,"z":1.242529,"turn":4.184255,"scale":1.21896,"seed":6530492},
{"piece":"needles","x":-3.411364,"z":1.622155,"turn":6.268113,"scale":1.028882,"seed":6680067},
{"piece":"needles","x":-3.478708,"z":2.008394,"turn":0.8097,"scale":1.200433,"seed":7551071},
{"piece":"needles","x":-3.429681,"z":2.263857,"turn":3.381034,"scale":1.030305,"seed":2632822},
{"piece":"needles","x":-3.477923,"z":2.70773,"turn":6.104059,"scale":1.185319,"seed":5288145},
{"piece":"needles","x":-3.450089,"z":3.014965,"turn":4.991005,"scale":1.022148,"seed":8958974},
{"piece":"needles","x":-3.288446,"z":3.40759,"turn":5.983472,"scale":1.027366,"seed":7935430},
{"piece":"needles","x":-3.503398,"z":3.728449,"turn":5.835435,"scale":1.014931,"seed":8591853},
{"piece":"needles","x":-3.394717,"z":4.12183,"turn":1.599537,"scale":1.26728,"seed":4290491},
{"piece":"needles","x":-3.311624,"z":4.363894,"turn":5.896111,"scale":1.190789,"seed":1662337},
{"piece":"needles","x":-3.403512,"z":4.841697,"turn":4.928033,"scale":1.201956,"seed":1334440},
{"piece":"needles","x":-3.045702,"z":-4.721517,"turn":3.819501,"scale":1.151724,"seed":2489166},
{"piece":"needles","x":-2.983067,"z":-4.523491,"turn":4.17155,"scale":1.13947,"seed":7878814},
{"piece":"needles","x":-2.917795,"z":-4.020253,"turn":2.063425,"scale":1.202584,"seed":1242899},
{"piece":"needles","x":-3.126652,"z":-3.787009,"turn":2.478358,"scale":0.951586,"seed":5240537},
{"piece":"needles","x":-3.032661,"z":-3.28587,"turn":3.627859,"scale":1.075021,"seed":2195094},
{"piece":"needles","x":-3.119964,"z":-3.036127,"turn":2.707294,"scale":0.957636,"seed":4245638},
{"piece":"needles","x":-2.951174,"z":-2.728168,"turn":6.164783,"scale":1.086225,"seed":6937387},
{"piece":"needles","x":-3.085657,"z":-2.207825,"turn":1.072823,"scale":1.097119,"seed":3055301},
{"piece":"needles","x":-2.962757,"z":-2.080965,"turn":2.246059,"scale":0.942723,"seed":8285009},
{"piece":"needles","x":-3.141959,"z":-1.506008,"turn":3.896809,"scale":0.982401,"seed":62472},
{"piece":"needles","x":-3.084055,"z":-1.315487,"turn":3.562478,"scale":0.960567,"seed":4319869},
{"piece":"needles","x":-3.093465,"z":-0.863726,"turn":2.083398,"scale":0.939393,"seed":6769917},
{"piece":"needles","x":-2.950006,"z":-0.422318,"turn":5.787821,"scale":1.055186,"seed":3333240},
{"piece":"needles","x":-2.952542,"z":-0.168072,"turn":3.056633,"scale":1.22644,"seed":4525181},
{"piece":"needles","x":-3.051367,"z":0.061374,"turn":2.553028,"scale":1.163595,"seed":425923},
{"piece":"needles","x":-3.127703,"z":0.638211,"turn":3.69891,"scale":0.974508,"seed":7415311},
{"piece":"needles","x":-3.060365,"z":0.868128,"turn":1.272845,"scale":0.99233,"seed":6056200},
{"piece":"needles","x":-3.050013,"z":1.257212,"turn":6.03163,"scale":0.94564,"seed":661054},
{"piece":"needles","x":-2.952606,"z":1.632234,"turn":6.227983,"scale":1.017043,"seed":2205044},
{"piece":"needles","x":-3.149483,"z":2.071284,"turn":3.964622,"scale":1.106796,"seed":1022900},
{"piece":"needles","x":-3.057581,"z":2.308347,"turn":5.253858,"scale":1.203817,"seed":5278584},
{"piece":"needles","x":-3.147814,"z":2.580115,"turn":0.744324,"scale":0.991289,"seed":6403635},
{"piece":"needles","x":-3.148305,"z":3.026498,"turn":0.918471,"scale":0.934449,"seed":3019272},
{"piece":"needles","x":-2.96191,"z":3.402669,"turn":3.512502,"scale":0.939628,"seed":8896309},
{"piece":"needles","x":-3.097425,"z":3.663078,"turn":4.947823,"scale":0.922391,"seed":869294},
{"piece":"needles","x":-3.135423,"z":4.04575,"turn":3.338367,"scale":1.227831,"seed":4934701},
{"piece":"needles","x":-3.016013,"z":4.524837,"turn":3.955009,"scale":0.916098,"seed":6236766},
{"piece":"needles","x":-3.074462,"z":4.71591,"turn":3.376647,"scale":1.269794,"seed":3698527},
{"piece":"needles","x":-2.774173,"z":-4.92643,"turn":3.656551,"scale":1.188446,"seed":7674374},
{"piece":"needles","x":-2.726339,"z":-4.556912,"turn":0.028022,"scale":1.214132,"seed":6354974},
{"piece":"needles","x":-2.567044,"z":-4.085548,"turn":2.64063,"scale":1.235375,"seed":1094061},
{"piece":"needles","x":-2.603178,"z":-3.714327,"turn":0.499176,"scale":1.229898,"seed":3137947},
{"piece":"needles","x":-2.68187,"z":-3.410664,"turn":0.840651,"scale":0.937671,"seed":2559808},
{"piece":"needles","x":-2.727439,"z":-2.952394,"turn":4.381354,"scale":1.167639,"seed":1990642},
{"piece":"needles","x":-2.694791,"z":-2.705663,"turn":2.788508,"scale":1.109462,"seed":2598820},
{"piece":"needles","x":-2.677876,"z":-2.388057,"turn":1.302078,"scale":0.984973,"seed":5394385},
{"piece":"needles","x":-2.618717,"z":-1.9416,"turn":3.846636,"scale":1.025966,"seed":669611},
{"piece":"needles","x":-2.684589,"z":-1.526653,"turn":0.354136,"scale":1.065304,"seed":3156018},
{"piece":"needles","x":-2.684579,"z":-1.206228,"turn":2.763944,"scale":1.110255,"seed":8320089},
{"piece":"needles","x":-2.582199,"z":-1.002097,"turn":2.939881,"scale":0.949696,"seed":4773070},
{"piece":"needles","x":-2.729131,"z":-0.445441,"turn":1.760358,"scale":1.051165,"seed":2492450},
{"piece":"needles","x":-2.782608,"z":-0.101618,"turn":0.041221,"scale":1.142198,"seed":1893375},
{"piece":"needles","x":-2.758499,"z":0.223081,"turn":4.079246,"scale":1.122502,"seed":4142657},
{"piece":"needles","x":-2.587623,"z":0.618396,"turn":4.859164,"scale":1.163459,"seed":6643886},
{"piece":"needles","x":-2.767439,"z":0.888242,"turn":2.173299,"scale":1.176561,"seed":6089883},
{"piece":"needles","x":-2.703831,"z":1.178503,"turn":3.186509,"scale":1.137076,"seed":6776058},
{"piece":"needles","x":-2.611741,"z":1.579303,"turn":5.207028,"scale":1.17064,"seed":3367791},
{"piece":"needles","x":-2.568291,"z":2.024249,"turn":1.425439,"scale":1.079438,"seed":5271438},
{"piece":"needles","x":-2.572207,"z":2.334086,"turn":3.119673,"scale":0.941733,"seed":3521058},
{"piece":"needles","x":-2.785685,"z":2.560267,"turn":6.282565,"scale":0.939349,"seed":4203114},
{"piece":"needles","x":-2.579661,"z":3.14223,"turn":5.447062,"scale":1.079596,"seed":5720505},
{"piece":"needles","x":-2.641022,"z":3.286883,"turn":5.888092,"scale":1.085948,"seed":7064687},
{"piece":"needles","x":-2.636925,"z":3.790799,"turn":5.542667,"scale":0.913498,"seed":154581},
{"piece":"needles","x":-2.682329,"z":4.057591,"turn":2.707874,"scale":0.929392,"seed":7431528},
{"piece":"needles","x":-2.571546,"z":4.36246,"turn":2.73965,"scale":1.12947,"seed":6410020},
{"piece":"needles","x":-2.560572,"z":4.773646,"turn":6.011723,"scale":1.19561,"seed":5243313},
{"piece":"needles","x":-2.282953,"z":-4.733018,"turn":4.8126,"scale":1.011795,"seed":6695157},
{"piece":"needles","x":-2.208233,"z":-4.488887,"turn":1.148065,"scale":1.221571,"seed":6945284},
{"piece":"needles","x":-2.380823,"z":-4.01463,"turn":6.155335,"scale":1.21825,"seed":2729942},
{"piece":"needles","x":-2.434645,"z":-3.736252,"turn":0.697057,"scale":1.107046,"seed":5687676},
{"piece":"needles","x":-2.286062,"z":-3.382793,"turn":3.631299,"scale":0.965536,"seed":1158624},
{"piece":"needles","x":-2.402226,"z":-2.916849,"turn":4.610313,"scale":1.242693,"seed":2509164},
{"piece":"needles","x":-2.279213,"z":-2.588141,"turn":5.152304,"scale":1.119306,"seed":7088781},
{"piece":"needles","x":-2.313634,"z":-2.418062,"turn":4.022637,"scale":0.941771,"seed":5681740},
{"piece":"needles","x":-2.223062,"z":-1.957523,"turn":3.247285,"scale":1.138112,"seed":1944260},
{"piece":"needles","x":-2.314646,"z":-1.720875,"turn":4.683592,"scale":1.13732,"seed":7535699},
{"piece":"needles","x":-2.247692,"z":-1.230819,"turn":5.351721,"scale":1.048804,"seed":6288489},
{"piece":"needles","x":-2.289012,"z":-0.820045,"turn":2.824709,"scale":1.093833,"seed":44879},
{"piece":"needles","x":-2.408447,"z":-0.48511,"turn":1.16663,"scale":0.930253,"seed":124436},
{"piece":"needles","x":-2.33908,"z":-0.156338,"turn":2.660456,"scale":1.153059,"seed":564074},
{"piece":"needles","x":-2.341245,"z":0.108668,"turn":5.26766,"scale":1.004226,"seed":2293334},
{"piece":"needles","x":-2.365387,"z":0.479581,"turn":1.576431,"scale":1.224482,"seed":4728336},
{"piece":"needles","x":-2.316655,"z":0.924331,"turn":5.481615,"scale":0.935631,"seed":8842610},
{"piece":"needles","x":-2.419549,"z":1.329178,"turn":6.001224,"scale":1.230484,"seed":4733560},
{"piece":"needles","x":-2.393191,"z":1.492557,"turn":1.615325,"scale":0.997439,"seed":258573},
{"piece":"needles","x":-2.371682,"z":2.021922,"turn":3.482158,"scale":1.142278,"seed":539858},
{"piece":"needles","x":-2.416002,"z":2.246643,"turn":0.868046,"scale":1.208519,"seed":5023826},
{"piece":"needles","x":-2.423587,"z":2.646852,"turn":3.261516,"scale":1.049448,"seed":8809258},
{"piece":"needles","x":-2.270029,"z":3.084943,"turn":2.634954,"scale":0.996021,"seed":7612308},
{"piece":"needles","x":-2.206358,"z":3.509329,"turn":2.880602,"scale":1.018844,"seed":5443474},
{"piece":"needles","x":-2.290532,"z":3.682777,"turn":4.287266,"scale":0.953552,"seed":5804116},
{"piece":"needles","x":-2.383843,"z":4.132439,"turn":0.908987,"scale":1.068791,"seed":1577829},
{"piece":"needles","x":-2.369559,"z":4.355951,"turn":1.547404,"scale":1.097271,"seed":5858898},
{"piece":"needles","x":-2.341321,"z":4.930384,"turn":2.459676,"scale":1.055226,"seed":591566},
{"piece":"needles","x":-1.956188,"z":-4.872452,"turn":3.420204,"scale":1.05041,"seed":6967116},
{"piece":"needles","x":-2.04455,"z":-4.52881,"turn":4.400876,"scale":0.918708,"seed":7817082},
{"piece":"needles","x":-1.991231,"z":-4.112779,"turn":1.599557,"scale":0.966487,"seed":1723392},
{"piece":"needles","x":-2.061828,"z":-3.864417,"turn":5.756708,"scale":1.051816,"seed":144251},
{"piece":"needles","x":-2.081665,"z":-3.427379,"turn":3.221699,"scale":0.976403,"seed":6819678},
{"piece":"needles","x":-1.954329,"z":-3.122029,"turn":1.808109,"scale":0.985002,"seed":8644822},
{"piece":"needles","x":-1.994404,"z":-2.597223,"turn":3.540386,"scale":0.930305,"seed":4518156},
{"piece":"needles","x":-2.067511,"z":-2.3042,"turn":4.642859,"scale":0.911537,"seed":8039497},
{"piece":"needles","x":-1.966472,"z":-2.044733,"turn":3.095516,"scale":0.91473,"seed":6275580},
{"piece":"needles","x":-2.004968,"z":-1.6512,"turn":3.750756,"scale":1.020664,"seed":6032096},
{"piece":"needles","x":-1.872314,"z":-1.255078,"turn":1.560278,"scale":1.248422,"seed":1259029},
{"piece":"needles","x":-1.958779,"z":-1.00612,"turn":5.91169,"scale":0.935545,"seed":6483424},
{"piece":"needles","x":-1.934754,"z":-0.415151,"turn":5.176856,"scale":0.979435,"seed":5337426},
{"piece":"needles","x":-2.004429,"z":-0.280419,"turn":1.504348,"scale":1.11398,"seed":5923226},
{"piece":"needles","x":-1.935927,"z":0.082108,"turn":1.029991,"scale":0.971745,"seed":3086607},
{"piece":"needles","x":-1.87979,"z":0.45948,"turn":6.07441,"scale":1.140566,"seed":81720},
{"piece":"needles","x":-1.877945,"z":0.95331,"turn":2.063602,"scale":1.249316,"seed":5022263},
{"piece":"needles","x":-1.958921,"z":1.302258,"turn":1.400784,"scale":1.175469,"seed":526214},
{"piece":"needles","x":-1.889756,"z":1.520316,"turn":4.321302,"scale":1.145318,"seed":8353425},
{"piece":"needles","x":-2.011139,"z":2.078222,"turn":0.643027,"scale":1.04135,"seed":7794624},
{"piece":"needles","x":-1.900767,"z":2.291314,"turn":6.056736,"scale":0.947491,"seed":8983700},
{"piece":"needles","x":-1.887427,"z":2.767415,"turn":5.576374,"scale":0.996004,"seed":8272138},
{"piece":"needles","x":-2.048116,"z":2.967992,"turn":2.899952,"scale":1.036725,"seed":2880618},
{"piece":"needles","x":-2.055635,"z":3.310171,"turn":1.192024,"scale":1.084567,"seed":8555331},
{"piece":"needles","x":-2.013879,"z":3.719181,"turn":1.211846,"scale":0.927723,"seed":2132395},
{"piece":"needles","x":-1.925272,"z":4.162094,"turn":1.416537,"scale":1.022336,"seed":1017525},
{"piece":"needles","x":-2.031241,"z":4.366234,"turn":3.636257,"scale":1.04931,"seed":5395510},
{"piece":"needles","x":-1.918414,"z":4.909363,"turn":2.343337,"scale":1.03669,"seed":7735915},
{"piece":"needles","x":-1.719875,"z":-4.855818,"turn":5.638089,"scale":1.064589,"seed":3326062},
{"piece":"needles","x":-1.611675,"z":-4.387887,"turn":4.882982,"scale":1.145741,"seed":4792829},
{"piece":"needles","x":-1.58046,"z":-4.221918,"turn":3.433016,"scale":0.940883,"seed":1556778},
{"piece":"needles","x":-1.588146,"z":-3.815362,"turn":4.519244,"scale":1.09675,"seed":5249792},
{"piece":"needles","x":-1.510637,"z":-3.347111,"turn":0.981775,"scale":1.15061,"seed":308657},
{"piece":"needles","x":-1.602959,"z":-3.082278,"turn":1.669459,"scale":1.02578,"seed":2749522},
{"piece":"needles","x":-1.576031,"z":-2.60233,"turn":3.688741,"scale":1.124604,"seed":2778159},
{"piece":"needles","x":-1.672006,"z":-2.250851,"turn":5.376455,"scale":0.93359,"seed":4506205},
{"piece":"needles","x":-1.598841,"z":-1.948826,"turn":3.733192,"scale":1.122606,"seed":2839848},
{"piece":"needles","x":-1.648305,"z":-1.502421,"turn":5.911291,"scale":1.038634,"seed":174224},
{"piece":"needles","x":-1.574208,"z":-1.342519,"turn":3.469449,"scale":1.221226,"seed":6781804},
{"piece":"needles","x":-1.710574,"z":-0.839474,"turn":0.881383,"scale":1.12481,"seed":2698401},
{"piece":"needles","x":-1.710589,"z":-0.572153,"turn":5.429613,"scale":1.182469,"seed":6442599},
{"piece":"needles","x":-1.657805,"z":-0.252407,"turn":3.694296,"scale":1.009158,"seed":1442134},
{"piece":"needles","x":-1.56956,"z":0.145061,"turn":6.011277,"scale":1.253324,"seed":2551439},
{"piece":"needles","x":-1.711408,"z":0.44077,"turn":4.692606,"scale":1.152028,"seed":6485661},
{"piece":"needles","x":-1.545157,"z":0.988621,"turn":1.649718,"scale":1.206814,"seed":6663139},
{"piece":"needles","x":-1.67843,"z":1.360502,"turn":1.537178,"scale":1.080562,"seed":3162493},
{"piece":"needles","x":-1.487221,"z":1.551337,"turn":1.085085,"scale":1.101612,"seed":2701382},
{"piece":"needles","x":-1.605513,"z":1.984097,"turn":5.869417,"scale":1.187153,"seed":3637419},
{"piece":"needles","x":-1.627868,"z":2.335451,"turn":1.522591,"scale":0.946804,"seed":7770160},
{"piece":"needles","x":-1.669242,"z":2.705164,"turn":1.629469,"scale":1.145709,"seed":5098145},
{"piece":"needles","x":-1.537012,"z":2.964075,"turn":4.952501,"scale":0.995262,"seed":7707649},
{"piece":"needles","x":-1.597035,"z":3.292534,"turn":5.237154,"scale":1.067246,"seed":5533044},
{"piece":"needles","x":-1.680894,"z":3.745456,"turn":3.002348,"scale":1.095972,"seed":5895153},
{"piece":"needles","x":-1.515262,"z":4.081332,"turn":1.291763,"scale":1.267942,"seed":8739458},
{"piece":"needles","x":-1.607915,"z":4.472907,"turn":4.586741,"scale":1.083196,"seed":2974905},
{"piece":"needles","x":-1.708636,"z":4.936923,"turn":0.050551,"scale":1.226378,"seed":3349160},
{"piece":"needles","x":-1.359912,"z":-4.73858,"turn":0.95968,"scale":1.188651,"seed":3296754},
{"piece":"needles","x":-1.29062,"z":-4.4859,"turn":5.323079,"scale":0.974888,"seed":1675365},
{"piece":"needles","x":-1.163625,"z":-4.166791,"turn":1.80747,"scale":1.049761,"seed":6432619},
{"piece":"needles","x":-1.355042,"z":-3.692622,"turn":4.049585,"scale":1.266747,"seed":3442933},
{"piece":"needles","x":-1.36438,"z":-3.452869,"turn":4.295033,"scale":0.98436,"seed":2324040},
{"piece":"needles","x":-1.355934,"z":-2.964275,"turn":0.87199,"scale":1.181144,"seed":8057902},
{"piece":"needles","x":-1.166069,"z":-2.75841,"turn":0.683768,"scale":1.252866,"seed":3238592},
{"piece":"needles","x":-1.248903,"z":-2.331627,"turn":4.572319,"scale":1.098655,"seed":4703031},
{"piece":"needles","x":-1.309613,"z":-2.061991,"turn":0.660693,"scale":1.007761,"seed":3005031},
{"piece":"needles","x":-1.140419,"z":-0.45144,"turn":4.065943,"scale":1.23247,"seed":6543356},
{"piece":"needles","x":-1.169148,"z":-0.104193,"turn":4.830898,"scale":1.247574,"seed":7418868},
{"piece":"needles","x":-1.223439,"z":0.236023,"turn":2.274954,"scale":1.215502,"seed":1236275},
{"piece":"needles","x":-1.265737,"z":0.647238,"turn":1.106495,"scale":1.030334,"seed":8723886},
{"piece":"needles","x":-1.15805,"z":0.863313,"turn":4.025413,"scale":0.926633,"seed":7704398},
{"piece":"needles","x":-1.332074,"z":1.525217,"turn":3.417608,"scale":1.212995,"seed":6282618},
{"piece":"needles","x":-1.256303,"z":1.883677,"turn":1.418343,"scale":1.050218,"seed":3496067},
{"piece":"needles","x":-1.162673,"z":2.340126,"turn":1.784517,"scale":0.990094,"seed":1026762},
{"piece":"needles","x":-1.300498,"z":2.617083,"turn":1.750043,"scale":1.236149,"seed":1446144},
{"piece":"needles","x":-1.262131,"z":3.144086,"turn":4.18448,"scale":1.260086,"seed":877352},
{"piece":"needles","x":-1.232403,"z":3.454964,"turn":0.710554,"scale":0.934225,"seed":4489106},
{"piece":"needles","x":-1.36055,"z":3.791726,"turn":1.039418,"scale":1.253691,"seed":8221477},
{"piece":"needles","x":-1.186816,"z":4.171505,"turn":3.771097,"scale":0.942344,"seed":2262843},
{"piece":"needles","x":-1.221158,"z":4.367004,"turn":2.06499,"scale":1.051856,"seed":223083},
{"piece":"needles","x":-1.178222,"z":4.874352,"turn":0.395248,"scale":1.038271,"seed":4805479},
{"piece":"needles","x":-0.997982,"z":-4.713824,"turn":5.184909,"scale":1.005605,"seed":7422327},
{"piece":"needles","x":-0.956573,"z":-4.50936,"turn":4.216785,"scale":1.038917,"seed":810643},
{"piece":"needles","x":-0.944212,"z":-4.00997,"turn":1.30591,"scale":1.169586,"seed":6132623},
{"piece":"needles","x":-1.003531,"z":-3.643895,"turn":2.142107,"scale":1.107845,"seed":8035459},
{"piece":"needles","x":-0.823169,"z":-3.31111,"turn":5.335424,"scale":1.019598,"seed":161457},
{"piece":"needles","x":-0.96246,"z":-3.099714,"turn":5.468585,"scale":1.135714,"seed":4949746},
{"piece":"needles","x":-0.825426,"z":-2.702359,"turn":2.154904,"scale":1.168886,"seed":5445970},
{"piece":"needles","x":-0.842982,"z":-2.315129,"turn":4.387137,"scale":1.167815,"seed":8257251},
{"piece":"needles","x":-0.85578,"z":-1.864552,"turn":3.537906,"scale":1.077184,"seed":4463482},
{"piece":"needles","x":-0.913936,"z":-0.243558,"turn":0.634852,"scale":1.144004,"seed":8174474},
{"piece":"needles","x":-0.912826,"z":2.200811,"turn":1.951476,"scale":0.910554,"seed":1950615},
{"piece":"needles","x":-0.95499,"z":2.780211,"turn":1.701062,"scale":1.055646,"seed":7420052},
{"piece":"needles","x":-0.962327,"z":3.077967,"turn":2.939232,"scale":0.961295,"seed":7103865},
{"piece":"needles","x":-0.817813,"z":3.502195,"turn":5.137915,"scale":1.179475,"seed":2650973},
{"piece":"needles","x":-0.945302,"z":3.631496,"turn":3.668455,"scale":1.195397,"seed":3814451},
{"piece":"needles","x":-0.916596,"z":4.102791,"turn":1.840882,"scale":0.923508,"seed":6103627},
{"piece":"needles","x":-0.995113,"z":4.580953,"turn":3.775399,"scale":0.947935,"seed":6477684},
{"piece":"needles","x":-0.882924,"z":4.854868,"turn":4.993237,"scale":1.087211,"seed":7662007},
{"piece":"needles","x":-0.450071,"z":-4.903301,"turn":1.814781,"scale":1.220846,"seed":4598152},
{"piece":"needles","x":-0.623638,"z":-4.5469,"turn":5.335792,"scale":0.930104,"seed":3127888},
{"piece":"needles","x":-0.506765,"z":-4.069755,"turn":0.966947,"scale":1.102765,"seed":1086223},
{"piece":"needles","x":-0.634205,"z":-3.821243,"turn":2.521824,"scale":1.001481,"seed":2111322},
{"piece":"needles","x":-0.621203,"z":-3.509101,"turn":4.580791,"scale":0.971975,"seed":5185695},
{"piece":"needles","x":-0.542088,"z":-3.050231,"turn":5.894808,"scale":1.188063,"seed":4968033},
{"piece":"needles","x":-0.510088,"z":-2.747836,"turn":2.286471,"scale":1.22661,"seed":2072186},
{"piece":"needles","x":-0.595926,"z":-2.33552,"turn":1.551564,"scale":1.197413,"seed":4127133},
{"piece":"needles","x":-0.543006,"z":2.723493,"turn":0.500789,"scale":1.184158,"seed":7121117},
{"piece":"needles","x":-0.585875,"z":3.057669,"turn":6.063292,"scale":1.120148,"seed":1711892},
{"piece":"needles","x":-0.6318,"z":3.440744,"turn":0.299446,"scale":1.070895,"seed":1845704},
{"piece":"needles","x":-0.450422,"z":3.65042,"turn":5.173217,"scale":1.253091,"seed":1301261},
{"piece":"needles","x":-0.463311,"z":4.188114,"turn":5.715118,"scale":0.935599,"seed":5401346},
{"piece":"needles","x":-0.564526,"z":4.376175,"turn":1.839644,"scale":0.930921,"seed":3537746},
{"piece":"needles","x":-0.202906,"z":-4.91345,"turn":5.364506,"scale":1.176662,"seed":7224271},
{"piece":"needles","x":-0.064727,"z":-4.380128,"turn":3.317925,"scale":1.178159,"seed":5351465},
{"piece":"needles","x":-0.12625,"z":-4.015495,"turn":2.424387,"scale":0.984357,"seed":333754},
{"piece":"needles","x":-0.167608,"z":-3.844099,"turn":1.365959,"scale":1.212339,"seed":5558133},
{"piece":"needles","x":-0.109427,"z":-3.439516,"turn":5.138946,"scale":0.996835,"seed":7952766},
{"piece":"needles","x":-0.200899,"z":-3.132904,"turn":2.191555,"scale":1.147357,"seed":8065911},
{"piece":"needles","x":-0.261184,"z":-2.724308,"turn":0.940159,"scale":1.184827,"seed":2515551},
{"piece":"needles","x":-0.28608,"z":-2.273235,"turn":0.771133,"scale":1.269164,"seed":5610075},
{"piece":"needles","x":-0.179352,"z":-2.006645,"turn":4.189485,"scale":1.182979,"seed":6351790},
{"piece":"needles","x":-0.204718,"z":2.747036,"turn":2.526001,"scale":1.105224,"seed":5510058},
{"piece":"needles","x":-0.291966,"z":3.070739,"turn":0.884743,"scale":1.134145,"seed":8317096},
{"piece":"needles","x":-0.111027,"z":3.504053,"turn":2.780927,"scale":1.244134,"seed":8889428},
{"piece":"needles","x":-0.203101,"z":3.641677,"turn":5.802734,"scale":0.990533,"seed":650967},
{"piece":"needles","x":0.270594,"z":-4.761368,"turn":2.078049,"scale":1.078061,"seed":4136756},
{"piece":"needles","x":0.059421,"z":-4.550212,"turn":6.144582,"scale":1.105592,"seed":4735562},
{"piece":"needles","x":0.19215,"z":-4.051578,"turn":2.951043,"scale":1.16436,"seed":8246810},
{"piece":"needles","x":0.241909,"z":-3.842813,"turn":0.922694,"scale":1.105037,"seed":4495935},
{"piece":"needles","x":0.284805,"z":-3.410753,"turn":1.516072,"scale":0.993523,"seed":1656365},
{"piece":"needles","x":0.279467,"z":-2.992471,"turn":1.734711,"scale":1.003715,"seed":7696730},
{"piece":"needles","x":0.07516,"z":-2.779892,"turn":3.292352,"scale":1.257405,"seed":3681370},
{"piece":"needles","x":0.06397,"z":-2.40883,"turn":1.196416,"scale":1.04383,"seed":6820008},
{"piece":"needles","x":0.128431,"z":-2.024593,"turn":0.981098,"scale":1.185568,"seed":6313409},
{"piece":"needles","x":0.290433,"z":-1.662387,"turn":5.47163,"scale":1.226858,"seed":4867835},
{"piece":"needles","x":0.076232,"z":-1.16894,"turn":2.895025,"scale":1.01194,"seed":7923364},
{"piece":"needles","x":0.136536,"z":-0.983031,"turn":1.523889,"scale":0.953616,"seed":3637839},
{"piece":"needles","x":0.176518,"z":-0.587302,"turn":3.65481,"scale":1.130425,"seed":6623155},
{"piece":"needles","x":0.100804,"z":3.071798,"turn":5.063067,"scale":0.946056,"seed":1702489},
{"piece":"needles","x":0.529584,"z":-4.77766,"turn":4.557057,"scale":1.057308,"seed":2181211},
{"piece":"needles","x":0.43967,"z":-4.454027,"turn":0.887601,"scale":1.004823,"seed":3844248},
{"piece":"needles","x":0.46734,"z":-4.072117,"turn":2.178335,"scale":0.987203,"seed":3609418},
{"piece":"needles","x":0.614431,"z":-3.786928,"turn":1.584953,"scale":0.948535,"seed":6232787},
{"piece":"needles","x":0.636059,"z":-3.362108,"turn":2.070555,"scale":1.158816,"seed":1785013},
{"piece":"needles","x":0.647995,"z":-2.995368,"turn":4.890813,"scale":0.960526,"seed":158580},
{"piece":"needles","x":0.545521,"z":-2.619278,"turn":5.007834,"scale":0.936081,"seed":8091335},
{"piece":"needles","x":0.480984,"z":-2.366736,"turn":4.887241,"scale":1.188271,"seed":8445854},
{"piece":"needles","x":0.469131,"z":-1.937007,"turn":5.734458,"scale":1.028744,"seed":2465591},
{"piece":"needles","x":0.44061,"z":-1.501164,"turn":4.643338,"scale":1.155951,"seed":7571204},
{"piece":"needles","x":0.500493,"z":-1.29368,"turn":2.444954,"scale":0.996167,"seed":8307335},
{"piece":"needles","x":0.502488,"z":-0.862469,"turn":3.189567,"scale":1.160435,"seed":3387880},
{"piece":"needles","x":0.626724,"z":-0.490757,"turn":5.901626,"scale":1.078078,"seed":373255},
{"piece":"needles","x":0.506808,"z":-0.175925,"turn":0.434358,"scale":1.018058,"seed":4547392},
{"piece":"needles","x":0.554233,"z":4.152321,"turn":3.528898,"scale":1.214249,"seed":7059067},
{"piece":"needles","x":0.615916,"z":4.507264,"turn":2.14348,"scale":1.191783,"seed":6298384},
{"piece":"needles","x":0.489522,"z":4.753927,"turn":3.186314,"scale":1.018221,"seed":6189243},
{"piece":"needles","x":0.909129,"z":-4.853408,"turn":2.501751,"scale":1.047369,"seed":8800596},
{"piece":"needles","x":0.952266,"z":-4.347157,"turn":3.140765,"scale":1.151411,"seed":1465955},
{"piece":"needles","x":0.920853,"z":-4.226124,"turn":5.128819,"scale":1.00384,"seed":7852407},
{"piece":"needles","x":0.883614,"z":-3.828861,"turn":0.326569,"scale":1.248206,"seed":1040267},
{"piece":"needles","x":0.825347,"z":-3.333412,"turn":3.326139,"scale":0.949727,"seed":125545},
{"piece":"needles","x":0.997465,"z":-2.917172,"turn":4.027267,"scale":1.118291,"seed":5650724},
{"piece":"needles","x":1.004531,"z":-2.674482,"turn":4.325883,"scale":1.168393,"seed":1505132},
{"piece":"needles","x":0.813901,"z":-2.249097,"turn":4.973528,"scale":1.043105,"seed":4586097},
{"piece":"needles","x":0.837469,"z":-1.901823,"turn":0.143662,"scale":0.933735,"seed":4337141},
{"piece":"needles","x":0.799312,"z":-1.63992,"turn":0.320331,"scale":1.151593,"seed":2851685},
{"piece":"needles","x":1.013355,"z":-1.143708,"turn":1.380631,"scale":0.937401,"seed":911029},
{"piece":"needles","x":0.782402,"z":-0.816098,"turn":2.21582,"scale":0.937801,"seed":4275369},
{"piece":"needles","x":0.997217,"z":-0.421477,"turn":2.098001,"scale":1.034632,"seed":7666706},
{"piece":"needles","x":0.890404,"z":-0.227451,"turn":5.668244,"scale":1.219596,"seed":4335184},
{"piece":"needles","x":0.991159,"z":1.977014,"turn":5.245658,"scale":0.969881,"seed":2063004},
{"piece":"needles","x":0.821699,"z":2.234276,"turn":1.994893,"scale":1.122385,"seed":7231392},
{"piece":"needles","x":0.885128,"z":2.584359,"turn":5.458354,"scale":1.23327,"seed":8718791},
{"piece":"needles","x":0.980581,"z":3.067351,"turn":5.004015,"scale":0.99573,"seed":6441507},
{"piece":"needles","x":0.839392,"z":3.814862,"turn":0.279861,"scale":1.227934,"seed":5409620},
{"piece":"needles","x":0.786231,"z":4.154179,"turn":2.774509,"scale":0.982884,"seed":4861510},
{"piece":"needles","x":0.862593,"z":4.354574,"turn":0.982366,"scale":1.022087,"seed":2687514},
{"piece":"needles","x":0.82257,"z":4.723789,"turn":6.197864,"scale":0.984284,"seed":8397167},
{"piece":"needles","x":1.328432,"z":-4.908919,"turn":4.208405,"scale":1.140951,"seed":4497017},
{"piece":"needles","x":1.290109,"z":-4.416045,"turn":4.429011,"scale":1.209339,"seed":2494740},
{"piece":"needles","x":1.141998,"z":-4.179626,"turn":4.478234,"scale":1.10627,"seed":7371125},
{"piece":"needles","x":1.279108,"z":-3.693249,"turn":3.156302,"scale":1.062806,"seed":4422594},
{"piece":"needles","x":1.340516,"z":-3.454607,"turn":3.725377,"scale":1.243013,"seed":5300067},
{"piece":"needles","x":1.233946,"z":-2.981528,"turn":6.17729,"scale":1.17566,"seed":7477343},
{"piece":"needles","x":1.360343,"z":-2.602928,"turn":2.349345,"scale":1.186577,"seed":3197713},
{"piece":"needles","x":1.211462,"z":-2.397653,"turn":5.535533,"scale":1.032918,"seed":3076418},
{"piece":"needles","x":1.350936,"z":-1.978372,"turn":3.219789,"scale":0.927344,"seed":8075501},
{"piece":"needles","x":1.239269,"z":-1.570805,"turn":2.800428,"scale":1.142074,"seed":6165400},
{"piece":"needles","x":1.258169,"z":-1.250726,"turn":3.315225,"scale":0.955351,"seed":5659537},
{"piece":"needles","x":1.24357,"z":-0.79223,"turn":1.914246,"scale":1.03094,"seed":6726815},
{"piece":"needles","x":1.243982,"z":-0.4272,"turn":1.40716,"scale":0.945143,"seed":884075},
{"piece":"needles","x":1.255703,"z":-0.177413,"turn":3.838908,"scale":1.110451,"seed":4235716},
{"piece":"needles","x":1.153793,"z":0.294616,"turn":0.974321,"scale":1.078818,"seed":6700893},
{"piece":"needles","x":1.24357,"z":0.549222,"turn":3.430841,"scale":0.949971,"seed":8641823},
{"piece":"needles","x":1.336003,"z":0.853438,"turn":5.807865,"scale":0.965037,"seed":1128222},
{"piece":"needles","x":1.303941,"z":1.616431,"turn":3.314804,"scale":0.937882,"seed":7257104},
{"piece":"needles","x":1.304847,"z":1.855388,"turn":0.73833,"scale":0.958604,"seed":132136},
{"piece":"needles","x":1.259793,"z":2.288857,"turn":0.007536,"scale":0.988248,"seed":5272995},
{"piece":"needles","x":1.25744,"z":2.693557,"turn":4.486422,"scale":1.087809,"seed":5031831},
{"piece":"needles","x":1.332143,"z":2.965685,"turn":1.609536,"scale":0.954083,"seed":4209650},
{"piece":"needles","x":1.183468,"z":3.493621,"turn":0.538293,"scale":1.089556,"seed":8751187},
{"piece":"needles","x":1.178633,"z":3.633591,"turn":6.171044,"scale":1.121833,"seed":7254785},
{"piece":"needles","x":1.230586,"z":4.133315,"turn":4.312551,"scale":1.151274,"seed":8860018},
{"piece":"needles","x":1.223189,"z":4.573951,"turn":0.692443,"scale":1.160527,"seed":3286402},
{"piece":"needles","x":1.207443,"z":4.901489,"turn":3.086186,"scale":1.041678,"seed":5798851},
{"piece":"needles","x":1.718458,"z":-4.703758,"turn":2.341471,"scale":1.060399,"seed":2465333},
{"piece":"needles","x":1.500172,"z":-4.515151,"turn":5.851289,"scale":1.14797,"seed":5728090},
{"piece":"needles","x":1.548403,"z":-4.050237,"turn":5.326627,"scale":1.189718,"seed":6155174},
{"piece":"needles","x":1.533406,"z":-3.720484,"turn":5.993911,"scale":1.256966,"seed":7235327},
{"piece":"needles","x":1.589026,"z":-3.31172,"turn":6.100012,"scale":1.03821,"seed":4859926},
{"piece":"needles","x":1.66322,"z":-3.023433,"turn":1.460868,"scale":0.940798,"seed":180452},
{"piece":"needles","x":1.656591,"z":-2.683116,"turn":4.229567,"scale":1.181557,"seed":6023900},
{"piece":"needles","x":1.672424,"z":-2.21667,"turn":2.887568,"scale":1.078232,"seed":1572020},
{"piece":"needles","x":1.698545,"z":-1.959883,"turn":5.647522,"scale":1.206778,"seed":981348},
{"piece":"needles","x":1.531436,"z":-1.606182,"turn":1.576887,"scale":1.009968,"seed":8557867},
{"piece":"needles","x":1.667595,"z":-1.310449,"turn":1.100816,"scale":0.913139,"seed":5793634},
{"piece":"needles","x":1.713988,"z":-0.90193,"turn":0.347425,"scale":0.914703,"seed":1627211},
{"piece":"needles","x":1.657081,"z":-0.482729,"turn":1.825212,"scale":1.138332,"seed":673183},
{"piece":"needles","x":1.586149,"z":-0.084806,"turn":1.852942,"scale":0.934224,"seed":540381},
{"piece":"needles","x":1.56986,"z":0.263725,"turn":2.701816,"scale":1.19054,"seed":5751087},
{"piece":"needles","x":1.492951,"z":0.433891,"turn":4.640225,"scale":1.011709,"seed":8034776},
{"piece":"needles","x":1.498581,"z":0.863193,"turn":3.196112,"scale":1.256922,"seed":2067735},
{"piece":"needles","x":1.683665,"z":1.20368,"turn":0.396343,"scale":1.152187,"seed":3306518},
{"piece":"needles","x":1.706219,"z":1.629841,"turn":0.403789,"scale":1.227054,"seed":7887254},
{"piece":"needles","x":1.565064,"z":2.016446,"turn":4.780786,"scale":0.915516,"seed":1658418},
{"piece":"needles","x":1.640684,"z":2.402201,"turn":0.484203,"scale":1.078185,"seed":1782461},
{"piece":"needles","x":1.691531,"z":2.770929,"turn":1.138769,"scale":0.915009,"seed":2249661},
{"piece":"needles","x":1.648181,"z":3.002029,"turn":3.416678,"scale":0.986495,"seed":1474380},
{"piece":"needles","x":1.722346,"z":3.498773,"turn":2.690203,"scale":1.227848,"seed":8178129},
{"piece":"needles","x":1.66125,"z":3.636758,"turn":1.005557,"scale":0.934362,"seed":4529529},
{"piece":"needles","x":1.54765,"z":4.087386,"turn":0.919063,"scale":1.024839,"seed":2584929},
{"piece":"needles","x":1.702788,"z":4.404724,"turn":1.600896,"scale":1.113681,"seed":1132104},
{"piece":"needles","x":1.559239,"z":4.849645,"turn":5.58777,"scale":1.121128,"seed":2268925},
{"piece":"needles","x":2.060651,"z":-4.877302,"turn":4.659877,"scale":0.943708,"seed":3629867},
{"piece":"needles","x":2.084784,"z":-4.460675,"turn":5.136363,"scale":1.076855,"seed":5169640},
{"piece":"needles","x":2.039026,"z":-4.019528,"turn":3.780858,"scale":0.968851,"seed":6205633},
{"piece":"needles","x":1.970294,"z":-3.72022,"turn":3.714577,"scale":1.142099,"seed":1325101},
{"piece":"needles","x":2.053261,"z":-3.424067,"turn":4.859311,"scale":0.966559,"seed":5918601},
{"piece":"needles","x":2.060507,"z":-3.061452,"turn":2.560483,"scale":1.120358,"seed":3531466},
{"piece":"needles","x":1.890669,"z":-2.679721,"turn":1.222516,"scale":1.120544,"seed":7372691},
{"piece":"needles","x":1.878284,"z":-2.433323,"turn":5.233532,"scale":1.230059,"seed":8960169},
{"piece":"needles","x":2.057913,"z":-1.999944,"turn":3.980143,"scale":0.976694,"seed":6675939},
{"piece":"needles","x":1.869902,"z":-1.607139,"turn":0.386118,"scale":0.948416,"seed":3556070},
{"piece":"needles","x":1.880699,"z":-1.303421,"turn":2.260274,"scale":0.988654,"seed":6657713},
{"piece":"needles","x":2.017006,"z":-1.014216,"turn":4.460666,"scale":1.22117,"seed":2575198},
{"piece":"needles","x":1.980082,"z":-0.463945,"turn":3.044156,"scale":1.0816,"seed":4417546},
{"piece":"needles","x":1.949913,"z":-0.129582,"turn":3.070584,"scale":1.067894,"seed":1115586},
{"piece":"needles","x":1.866959,"z":0.249897,"turn":5.007332,"scale":1.053395,"seed":3077166},
{"piece":"needles","x":1.976641,"z":0.515325,"turn":1.810968,"scale":1.248118,"seed":6975021},
{"piece":"needles","x":2.010229,"z":0.945133,"turn":3.798491,"scale":0.926202,"seed":4436799},
{"piece":"needles","x":2.056814,"z":1.333654,"turn":5.16877,"scale":0.984274,"seed":2091687},
{"piece":"needles","x":1.966915,"z":1.570368,"turn":2.410001,"scale":1.135518,"seed":6699168},
{"piece":"needles","x":1.942703,"z":1.950912,"turn":0.704894,"scale":0.943601,"seed":3302606},
{"piece":"needles","x":1.908696,"z":2.42767,"turn":5.428969,"scale":1.239171,"seed":5487778},
{"piece":"needles","x":2.023506,"z":2.565951,"turn":3.819969,"scale":1.157357,"seed":3357936},
{"piece":"needles","x":1.851554,"z":2.943616,"turn":3.659285,"scale":0.945685,"seed":3045488},
{"piece":"needles","x":1.862241,"z":3.495152,"turn":5.159034,"scale":1.208187,"seed":3002320},
{"piece":"needles","x":1.904071,"z":3.809244,"turn":1.425151,"scale":1.129863,"seed":7111159},
{"piece":"needles","x":1.944687,"z":4.223352,"turn":4.290139,"scale":1.195068,"seed":3382265},
{"piece":"needles","x":1.998869,"z":4.367813,"turn":2.744478,"scale":1.241871,"seed":2045673},
{"piece":"needles","x":1.938397,"z":4.853507,"turn":4.678446,"scale":1.206963,"seed":7678303},
{"piece":"needles","x":2.291073,"z":-4.771461,"turn":4.884713,"scale":1.076889,"seed":6760443},
{"piece":"needles","x":2.437098,"z":-4.554156,"turn":4.208502,"scale":0.945624,"seed":1211316},
{"piece":"needles","x":2.414264,"z":-4.161495,"turn":4.955207,"scale":0.966792,"seed":4285518},
{"piece":"needles","x":2.247672,"z":-3.789607,"turn":2.090022,"scale":1.235655,"seed":8865835},
{"piece":"needles","x":2.23234,"z":-3.353495,"turn":4.663484,"scale":0.941208,"seed":3053175},
{"piece":"needles","x":2.231279,"z":-2.985559,"turn":4.372461,"scale":1.112338,"seed":8509218},
{"piece":"needles","x":2.394604,"z":-2.757997,"turn":6.163718,"scale":1.126395,"seed":4303112},
{"piece":"needles","x":2.330746,"z":-2.206821,"turn":4.946991,"scale":1.121112,"seed":5061302},
{"piece":"needles","x":2.243374,"z":-2.041729,"turn":6.139191,"scale":1.152364,"seed":7395707},
{"piece":"needles","x":2.440977,"z":-1.559926,"turn":2.68395,"scale":1.165326,"seed":5942901},
{"piece":"needles","x":2.403688,"z":-1.162007,"turn":2.76937,"scale":1.108663,"seed":3909383},
{"piece":"needles","x":2.248908,"z":-0.987725,"turn":5.462736,"scale":1.075828,"seed":6088199},
{"piece":"needles","x":2.268865,"z":-0.431961,"turn":0.82586,"scale":1.02966,"seed":2614321},
{"piece":"needles","x":2.338694,"z":-0.293777,"turn":2.460114,"scale":1.002468,"seed":2775696},
{"piece":"needles","x":2.327465,"z":0.260673,"turn":2.037462,"scale":1.144563,"seed":2450672},
{"piece":"needles","x":2.291736,"z":0.455382,"turn":3.511808,"scale":1.180704,"seed":4308932},
{"piece":"needles","x":2.41798,"z":0.962848,"turn":5.538989,"scale":1.020585,"seed":3967982},
{"piece":"needles","x":2.30158,"z":1.313868,"turn":2.237865,"scale":1.24719,"seed":2889792},
{"piece":"needles","x":2.392017,"z":1.511904,"turn":1.652213,"scale":1.053584,"seed":3083205},
{"piece":"needles","x":2.200796,"z":1.98347,"turn":5.979208,"scale":1.146853,"seed":7147972},
{"piece":"needles","x":2.265057,"z":2.373817,"turn":2.569105,"scale":1.209842,"seed":1141626},
{"piece":"needles","x":2.203776,"z":2.640132,"turn":2.291763,"scale":1.1104,"seed":2025856},
{"piece":"needles","x":2.332458,"z":2.960847,"turn":5.049508,"scale":0.996208,"seed":4105540},
{"piece":"needles","x":2.292016,"z":3.49052,"turn":5.827656,"scale":1.231629,"seed":4168131},
{"piece":"needles","x":2.435735,"z":3.827754,"turn":4.422666,"scale":1.188876,"seed":3016921},
{"piece":"needles","x":2.281695,"z":4.119086,"turn":4.521006,"scale":1.251758,"seed":5389088},
{"piece":"needles","x":2.345909,"z":4.422037,"turn":1.693226,"scale":1.070984,"seed":8614474},
{"piece":"needles","x":2.22177,"z":4.900561,"turn":3.166706,"scale":1.166016,"seed":7455700},
{"piece":"needles","x":2.694975,"z":-4.74859,"turn":0.466895,"scale":1.265762,"seed":2836643},
{"piece":"needles","x":2.785393,"z":-4.496454,"turn":2.40851,"scale":1.266601,"seed":7059827},
{"piece":"needles","x":2.786006,"z":-3.997776,"turn":4.573758,"scale":1.232407,"seed":6429269},
{"piece":"needles","x":2.67553,"z":-3.707026,"turn":0.206641,"scale":1.189798,"seed":4253111},
{"piece":"needles","x":2.750829,"z":-3.366472,"turn":2.055895,"scale":1.147721,"seed":5139272},
{"piece":"needles","x":2.77741,"z":-3.045723,"turn":4.291133,"scale":1.04571,"seed":3401779},
{"piece":"needles","x":2.644037,"z":-2.7701,"turn":4.276954,"scale":1.102468,"seed":3246980},
{"piece":"needles","x":2.766091,"z":-2.221804,"turn":3.938544,"scale":1.204164,"seed":3489327},
{"piece":"needles","x":2.774217,"z":-1.999451,"turn":0.82114,"scale":1.138071,"seed":8098431},
{"piece":"needles","x":2.735366,"z":-1.673773,"turn":0.761232,"scale":1.169568,"seed":7675176},
{"piece":"needles","x":2.693086,"z":-1.262909,"turn":3.553144,"scale":0.979468,"seed":8886530},
{"piece":"needles","x":2.581952,"z":-0.885015,"turn":4.943781,"scale":1.052416,"seed":8294748},
{"piece":"needles","x":2.742022,"z":-0.494436,"turn":4.439346,"scale":1.261475,"seed":1756564},
{"piece":"needles","x":2.657814,"z":-0.199052,"turn":0.946522,"scale":0.972614,"seed":8267951},
{"piece":"needles","x":2.649504,"z":0.20786,"turn":4.842371,"scale":0.95148,"seed":6838353},
{"piece":"needles","x":2.724264,"z":0.561897,"turn":6.137274,"scale":1.261329,"seed":8163406},
{"piece":"needles","x":2.665741,"z":0.81143,"turn":3.012981,"scale":1.247586,"seed":1427988},
{"piece":"needles","x":2.726296,"z":1.237069,"turn":1.751374,"scale":0.931472,"seed":1488429},
{"piece":"needles","x":2.755417,"z":1.728043,"turn":2.651586,"scale":1.031369,"seed":8547120},
{"piece":"needles","x":2.688948,"z":1.854137,"turn":4.91163,"scale":1.24602,"seed":655317},
{"piece":"needles","x":2.590245,"z":2.428046,"turn":6.259753,"scale":1.055486,"seed":1349193},
{"piece":"needles","x":2.61034,"z":2.618122,"turn":2.171935,"scale":1.227954,"seed":34907},
{"piece":"needles","x":2.784145,"z":3.156324,"turn":2.91887,"scale":0.954767,"seed":7671903},
{"piece":"needles","x":2.617871,"z":3.492766,"turn":6.151824,"scale":0.917908,"seed":6945314},
{"piece":"needles","x":2.570159,"z":3.870776,"turn":3.254531,"scale":1.053052,"seed":6335596},
{"piece":"needles","x":2.564587,"z":4.063304,"turn":3.812235,"scale":1.063849,"seed":1722193},
{"piece":"needles","x":2.716934,"z":4.401459,"turn":4.405946,"scale":0.945638,"seed":7280461},
{"piece":"needles","x":2.629178,"z":4.702449,"turn":1.55073,"scale":1.145729,"seed":4345318},
{"piece":"needles","x":2.934553,"z":-4.789424,"turn":0.53897,"scale":1.221181,"seed":7267656},
{"piece":"needles","x":2.949267,"z":-4.48662,"turn":4.449981,"scale":0.916348,"seed":5165531},
{"piece":"needles","x":2.984938,"z":-4.026883,"turn":3.780973,"scale":1.080917,"seed":6851646},
{"piece":"needles","x":3.092814,"z":-3.650273,"turn":4.023123,"scale":1.135541,"seed":6613728},
{"piece":"needles","x":3.113414,"z":-3.332818,"turn":1.698019,"scale":1.243406,"seed":906718},
{"piece":"needles","x":2.993881,"z":-2.93167,"turn":5.83493,"scale":1.226875,"seed":7974440},
{"piece":"needles","x":3.080413,"z":-2.737667,"turn":3.38845,"scale":1.171675,"seed":8000878},
{"piece":"needles","x":2.973956,"z":-2.259551,"turn":4.008415,"scale":1.163754,"seed":5392560},
{"piece":"needles","x":3.057142,"z":-2.075145,"turn":0.164031,"scale":1.14017,"seed":611275},
{"piece":"needles","x":2.984819,"z":-1.541916,"turn":2.997868,"scale":1.050626,"seed":7282461},
{"piece":"needles","x":2.944513,"z":-1.157086,"turn":6.0662,"scale":0.967908,"seed":957573},
{"piece":"needles","x":3.12322,"z":-0.813548,"turn":3.22054,"scale":0.962137,"seed":1685000},
{"piece":"needles","x":3.053638,"z":-0.547867,"turn":5.026395,"scale":0.923905,"seed":3340473},
{"piece":"needles","x":3.01758,"z":-0.162154,"turn":2.553166,"scale":1.0718,"seed":4356510},
{"piece":"needles","x":2.996724,"z":0.164076,"turn":3.82169,"scale":1.251164,"seed":4027917},
{"piece":"needles","x":3.00378,"z":0.472793,"turn":0.503769,"scale":1.253419,"seed":5238454},
{"piece":"needles","x":3.100299,"z":0.859467,"turn":1.131144,"scale":1.196381,"seed":1613477},
{"piece":"needles","x":2.948447,"z":1.365366,"turn":5.695024,"scale":1.235129,"seed":145272},
{"piece":"needles","x":3.021243,"z":1.657268,"turn":6.034779,"scale":0.919966,"seed":2908893},
{"piece":"needles","x":3.021457,"z":1.921834,"turn":0.445305,"scale":1.213735,"seed":5286467},
{"piece":"needles","x":3.039143,"z":2.250151,"turn":1.948421,"scale":1.244837,"seed":2105088},
{"piece":"needles","x":3.041023,"z":2.558515,"turn":5.068565,"scale":1.204891,"seed":456293},
{"piece":"needles","x":3.045316,"z":2.92577,"turn":0.494388,"scale":1.021093,"seed":293954},
{"piece":"needles","x":2.929296,"z":3.289999,"turn":5.594858,"scale":0.917313,"seed":1850092},
{"piece":"needles","x":2.993716,"z":3.748347,"turn":3.174804,"scale":1.016034,"seed":5393907},
{"piece":"needles","x":2.952789,"z":4.097572,"turn":5.100499,"scale":1.18176,"seed":2244465},
{"piece":"needles","x":3.009674,"z":4.483043,"turn":0.253291,"scale":1.167488,"seed":3032606},
{"piece":"needles","x":3.000331,"z":4.782123,"turn":3.805416,"scale":1.264033,"seed":5883468},
{"piece":"needles","x":3.406095,"z":-4.842966,"turn":3.487795,"scale":1.042521,"seed":8570103},
{"piece":"needles","x":3.442844,"z":-4.538458,"turn":2.410167,"scale":0.934829,"seed":3024060},
{"piece":"needles","x":3.313127,"z":-3.991546,"turn":1.576045,"scale":1.15886,"seed":39090},
{"piece":"needles","x":3.436843,"z":-3.766919,"turn":1.81102,"scale":1.134422,"seed":977529},
{"piece":"needles","x":3.442791,"z":-3.320431,"turn":0.914747,"scale":1.172266,"seed":4994636},
{"piece":"needles","x":3.418246,"z":-3.149119,"turn":4.424449,"scale":1.2048,"seed":2630734},
{"piece":"needles","x":3.316708,"z":-2.684699,"turn":0.317301,"scale":1.030618,"seed":2167283},
{"piece":"needles","x":3.377411,"z":-2.371335,"turn":5.532183,"scale":1.021198,"seed":4687318},
{"piece":"needles","x":3.387773,"z":-1.985742,"turn":2.142295,"scale":1.042206,"seed":3313504},
{"piece":"needles","x":3.456807,"z":-1.548685,"turn":6.237725,"scale":1.035496,"seed":8877002},
{"piece":"needles","x":3.396967,"z":-1.360646,"turn":4.18465,"scale":1.115272,"seed":3461263},
{"piece":"needles","x":3.272439,"z":-1.007499,"turn":4.241358,"scale":1.108977,"seed":8273648},
{"piece":"needles","x":3.43316,"z":-0.578076,"turn":5.807832,"scale":1.110137,"seed":610846},
{"piece":"needles","x":3.506929,"z":-0.23828,"turn":4.712105,"scale":1.269405,"seed":746808},
{"piece":"needles","x":3.295159,"z":0.158194,"turn":5.47938,"scale":1.158856,"seed":8909162},
{"piece":"needles","x":3.33283,"z":0.414915,"turn":1.211577,"scale":1.069953,"seed":2561787},
{"piece":"needles","x":3.333232,"z":0.808516,"turn":1.627604,"scale":1.242872,"seed":1142960},
{"piece":"needles","x":3.327457,"z":1.3292,"turn":0.259331,"scale":1.095376,"seed":7391716},
{"piece":"needles","x":3.507216,"z":1.701038,"turn":0.592984,"scale":1.07383,"seed":1840866},
{"piece":"needles","x":3.373398,"z":1.930033,"turn":1.797426,"scale":1.221381,"seed":325870},
{"piece":"needles","x":3.429932,"z":2.273597,"turn":2.425215,"scale":0.970817,"seed":1485206},
{"piece":"needles","x":3.322558,"z":2.776128,"turn":4.162646,"scale":1.148504,"seed":333730},
{"piece":"needles","x":3.291879,"z":2.917886,"turn":1.133624,"scale":1.181614,"seed":3293634},
{"piece":"needles","x":3.314338,"z":3.317664,"turn":5.491795,"scale":1.096837,"seed":2380833},
{"piece":"needles","x":3.422612,"z":3.817029,"turn":4.567172,"scale":1.037411,"seed":4354242},
{"piece":"needles","x":3.42726,"z":4.016456,"turn":1.856256,"scale":0.954717,"seed":4353683},
{"piece":"needles","x":3.319189,"z":4.543465,"turn":6.169949,"scale":1.025381,"seed":6672566},
{"piece":"needles","x":3.42797,"z":4.715145,"turn":4.592528,"scale":0.966562,"seed":5419484},
{"piece":"needles","x":3.75569,"z":-4.927051,"turn":3.236183,"scale":1.018243,"seed":7027131},
{"piece":"needles","x":3.647748,"z":-4.508776,"turn":5.105668,"scale":0.943823,"seed":7005231},
{"piece":"needles","x":3.759669,"z":-4.177753,"turn":0.436102,"scale":1.195456,"seed":5732325},
{"piece":"needles","x":3.656935,"z":-3.859249,"turn":5.912952,"scale":1.236016,"seed":7660099},
{"piece":"needles","x":3.688882,"z":-3.469545,"turn":2.39482,"scale":1.142101,"seed":3415438},
{"piece":"needles","x":3.870942,"z":-3.143273,"turn":5.790663,"scale":1.175233,"seed":7769149},
{"piece":"needles","x":3.760886,"z":-2.713366,"turn":1.540977,"scale":0.965598,"seed":2756329},
{"piece":"needles","x":3.763391,"z":-2.225256,"turn":1.92155,"scale":1.161039,"seed":807437},
{"piece":"needles","x":3.860476,"z":-1.859524,"turn":1.030501,"scale":1.254652,"seed":1326708},
{"piece":"needles","x":3.770333,"z":-1.643606,"turn":5.124365,"scale":1.084834,"seed":670200},
{"piece":"needles","x":3.737729,"z":-1.258946,"turn":1.181803,"scale":1.223701,"seed":8466665},
{"piece":"needles","x":3.838041,"z":-0.889965,"turn":1.17799,"scale":1.057374,"seed":1463905},
{"piece":"needles","x":3.859395,"z":-0.518338,"turn":0.621863,"scale":1.076672,"seed":6920157},
{"piece":"needles","x":3.862758,"z":-0.226053,"turn":5.016371,"scale":1.261266,"seed":5921471},
{"piece":"needles","x":3.710229,"z":0.280141,"turn":4.42505,"scale":1.228346,"seed":829824},
{"piece":"needles","x":3.859927,"z":0.653774,"turn":3.594982,"scale":1.203357,"seed":5395911},
{"piece":"needles","x":3.732433,"z":0.822066,"turn":4.828159,"scale":0.974985,"seed":5040164},
{"piece":"needles","x":3.796152,"z":1.211283,"turn":4.956364,"scale":1.252894,"seed":7775324},
{"piece":"needles","x":3.690327,"z":1.612713,"turn":2.178851,"scale":0.976445,"seed":300709},
{"piece":"needles","x":3.749445,"z":2.011631,"turn":5.745457,"scale":0.924077,"seed":7154022},
{"piece":"needles","x":3.771298,"z":2.36773,"turn":3.341774,"scale":1.236559,"seed":2851404},
{"piece":"needles","x":3.780611,"z":2.782047,"turn":2.947154,"scale":0.965677,"seed":7634317},
{"piece":"needles","x":3.698575,"z":2.97002,"turn":0.578514,"scale":1.129165,"seed":7455211},
{"piece":"needles","x":3.761872,"z":3.431918,"turn":4.287817,"scale":0.969475,"seed":1039708},
{"piece":"needles","x":3.806941,"z":3.769698,"turn":5.616593,"scale":1.187051,"seed":4475584},
{"piece":"needles","x":3.871157,"z":3.99513,"turn":0.053935,"scale":0.927735,"seed":6477016},
{"piece":"needles","x":3.860396,"z":4.559137,"turn":4.919426,"scale":1.193003,"seed":7826557},
{"piece":"needles","x":3.846695,"z":4.938016,"turn":0.624921,"scale":0.951903,"seed":3631620},
{"piece":"needles","x":4.087263,"z":-4.831933,"turn":1.596251,"scale":0.962428,"seed":8137046},
{"piece":"needles","x":4.128382,"z":-4.461339,"turn":3.918402,"scale":1.144134,"seed":2450725},
{"piece":"needles","x":4.002205,"z":-4.016401,"turn":3.924696,"scale":1.190355,"seed":3793264},
{"piece":"needles","x":4.073201,"z":-3.796696,"turn":4.977444,"scale":1.165332,"seed":5536206},
{"piece":"needles","x":4.181656,"z":-3.448354,"turn":0.965547,"scale":1.099398,"seed":736503},
{"piece":"needles","x":4.040736,"z":-2.996049,"turn":4.438156,"scale":1.084968,"seed":7726327},
{"piece":"needles","x":4.027522,"z":-2.599642,"turn":3.486918,"scale":1.150181,"seed":7661382},
{"piece":"needles","x":4.050989,"z":-2.360085,"turn":1.028698,"scale":1.232474,"seed":6863760},
{"piece":"needles","x":4.045075,"z":-1.980428,"turn":3.377044,"scale":1.264846,"seed":2431618},
{"piece":"needles","x":4.065963,"z":-1.654698,"turn":3.151404,"scale":1.121537,"seed":605561},
{"piece":"needles","x":4.029313,"z":-1.177961,"turn":2.09364,"scale":0.930773,"seed":1982083},
{"piece":"needles","x":4.117283,"z":-0.943666,"turn":6.015099,"scale":1.244076,"seed":3216279},
{"piece":"needles","x":4.09216,"z":-0.502445,"turn":4.371614,"scale":1.133958,"seed":6104328},
{"piece":"needles","x":4.219152,"z":-0.282899,"turn":2.562823,"scale":1.170798,"seed":3525039},
{"piece":"needles","x":4.025204,"z":0.247318,"turn":4.854484,"scale":0.99317,"seed":7339207},
{"piece":"needles","x":4.103055,"z":0.523259,"turn":0.91132,"scale":0.997063,"seed":7780610},
{"piece":"needles","x":4.18474,"z":0.864358,"turn":2.215429,"scale":1.126606,"seed":7666723},
{"piece":"needles","x":4.202793,"z":1.214503,"turn":2.896065,"scale":1.188864,"seed":1171552},
{"piece":"needles","x":4.225387,"z":1.544024,"turn":4.307239,"scale":0.913979,"seed":8915651},
{"piece":"needles","x":4.095653,"z":1.860969,"turn":0.803687,"scale":1.01384,"seed":6336321},
{"piece":"needles","x":4.012447,"z":2.261785,"turn":3.021441,"scale":0.936319,"seed":7716140},
{"piece":"needles","x":4.193054,"z":2.601383,"turn":0.03923,"scale":0.960661,"seed":5187502},
{"piece":"needles","x":4.095759,"z":2.970541,"turn":1.456392,"scale":1.186571,"seed":1844861},
{"piece":"needles","x":4.060331,"z":3.411975,"turn":3.371781,"scale":0.912712,"seed":5142802},
{"piece":"needles","x":4.109554,"z":3.749128,"turn":1.879502,"scale":1.061074,"seed":6948581},
{"piece":"needles","x":3.998477,"z":4.110915,"turn":4.419104,"scale":1.226457,"seed":8285319},
{"piece":"needles","x":4.113382,"z":4.563905,"turn":2.146203,"scale":0.996952,"seed":72565},
{"piece":"needles","x":4.182191,"z":4.898005,"turn":3.088597,"scale":1.178015,"seed":240541},
{"piece":"needles","x":4.410102,"z":-4.719279,"turn":0.891022,"scale":0.965936,"seed":4549483},
{"piece":"needles","x":4.390781,"z":-4.395355,"turn":5.88988,"scale":0.965281,"seed":2810849},
{"piece":"needles","x":4.47682,"z":-4.150482,"turn":4.526911,"scale":1.102574,"seed":1744877},
{"piece":"needles","x":4.523567,"z":-3.673628,"turn":4.997116,"scale":1.13677,"seed":6679763},
{"piece":"needles","x":4.524035,"z":-3.367622,"turn":3.902475,"scale":1.144787,"seed":3193392},
{"piece":"needles","x":4.464032,"z":-2.926658,"turn":1.166959,"scale":1.07029,"seed":1952527},
{"piece":"needles","x":4.395991,"z":-2.752325,"turn":3.500686,"scale":0.93683,"seed":7042856},
{"piece":"needles","x":4.344118,"z":-2.314759,"turn":2.599138,"scale":1.199768,"seed":2513649},
{"piece":"needles","x":4.369323,"z":-1.974606,"turn":0.779578,"scale":0.983845,"seed":8770488},
{"piece":"needles","x":4.474982,"z":-1.699264,"turn":0.882794,"scale":1.177056,"seed":3195564},
{"piece":"needles","x":4.407903,"z":-1.259255,"turn":5.075711,"scale":1.24901,"seed":6310474},
{"piece":"needles","x":4.572038,"z":-0.853825,"turn":5.02679,"scale":1.241248,"seed":6974341},
{"piece":"needles","x":4.440608,"z":-0.571428,"turn":4.213428,"scale":1.191362,"seed":3392776},
{"piece":"needles","x":4.431212,"z":-0.214265,"turn":0.941658,"scale":1.265585,"seed":1653970},
{"piece":"needles","x":4.515377,"z":0.225738,"turn":5.19451,"scale":1.055839,"seed":8865086},
{"piece":"needles","x":4.512344,"z":0.450863,"turn":1.912653,"scale":1.100375,"seed":5418095},
{"piece":"needles","x":4.556991,"z":0.834553,"turn":1.977057,"scale":0.968347,"seed":7256782},
{"piece":"needles","x":4.432724,"z":1.319235,"turn":6.161304,"scale":1.00678,"seed":6405374},
{"piece":"needles","x":4.380828,"z":1.678384,"turn":3.336609,"scale":1.101404,"seed":5886661},
{"piece":"needles","x":4.529003,"z":1.996558,"turn":2.102064,"scale":1.212879,"seed":2808792},
{"piece":"needles","x":4.496557,"z":2.219836,"turn":2.515266,"scale":1.214948,"seed":3128847},
{"piece":"needles","x":4.351532,"z":2.66649,"turn":4.841017,"scale":1.103616,"seed":909534},
{"piece":"needles","x":4.376903,"z":2.979678,"turn":2.514598,"scale":1.048006,"seed":4975928},
{"piece":"needles","x":4.539517,"z":3.382349,"turn":5.138901,"scale":1.180046,"seed":5282285},
{"piece":"needles","x":4.376005,"z":3.731348,"turn":1.578531,"scale":0.923496,"seed":5674869},
{"piece":"needles","x":4.408654,"z":4.130057,"turn":5.713857,"scale":1.058486,"seed":3593526},
{"piece":"needles","x":4.421783,"z":4.573452,"turn":1.590123,"scale":0.988743,"seed":772667},
{"piece":"needles","x":4.528118,"z":4.792762,"turn":2.399831,"scale":0.969612,"seed":185831},
{"piece":"needles","x":4.929223,"z":-4.823485,"turn":0.100025,"scale":1.11138,"seed":5260081},
{"piece":"needles","x":4.847961,"z":-4.540229,"turn":4.339148,"scale":1.122598,"seed":2996565},
{"piece":"needles","x":4.785231,"z":-4.0394,"turn":4.523361,"scale":1.032144,"seed":7921563},
{"piece":"needles","x":4.749086,"z":-3.861969,"turn":5.191606,"scale":1.119907,"seed":4497125},
{"piece":"needles","x":4.790572,"z":-3.435252,"turn":3.710167,"scale":1.170595,"seed":7808154},
{"piece":"needles","x":4.729311,"z":-2.990496,"turn":2.472372,"scale":0.911363,"seed":5828207},
{"piece":"needles","x":4.885647,"z":-2.642557,"turn":2.744993,"scale":1.233029,"seed":8926791},
{"piece":"needles","x":4.73856,"z":-2.379971,"turn":6.017917,"scale":1.166913,"seed":4956272},
{"piece":"needles","x":4.921449,"z":-2.000926,"turn":3.945807,"scale":1.214109,"seed":4476256},
{"piece":"needles","x":4.908587,"z":-1.502522,"turn":5.088358,"scale":0.914325,"seed":5330617},
{"piece":"needles","x":4.86443,"z":-1.259504,"turn":4.681927,"scale":1.010462,"seed":8307460},
{"piece":"needles","x":4.776412,"z":-0.821668,"turn":6.049633,"scale":1.085725,"seed":5993398},
{"piece":"needles","x":4.731237,"z":-0.556616,"turn":3.144342,"scale":1.137663,"seed":8709247},
{"piece":"needles","x":4.719368,"z":-0.236521,"turn":2.04447,"scale":1.058237,"seed":3203569},
{"piece":"needles","x":4.726595,"z":0.168642,"turn":1.072163,"scale":0.954682,"seed":8985889},
{"piece":"needles","x":4.913993,"z":0.628123,"turn":6.169615,"scale":1.257325,"seed":1443225},
{"piece":"needles","x":4.777956,"z":0.880407,"turn":4.33423,"scale":0.995385,"seed":1641421},
{"piece":"needles","x":4.89274,"z":1.35731,"turn":3.15019,"scale":1.094893,"seed":982773},
{"piece":"needles","x":4.920751,"z":1.59739,"turn":0.136109,"scale":1.086453,"seed":7998426},
{"piece":"needles","x":4.793572,"z":1.958376,"turn":0.365013,"scale":1.097331,"seed":3788645},
{"piece":"needles","x":4.899603,"z":2.314776,"turn":3.550637,"scale":1.028244,"seed":3710644},
{"piece":"needles","x":4.753648,"z":2.723844,"turn":1.866913,"scale":1.041614,"seed":3389881},
{"piece":"needles","x":4.788918,"z":2.930688,"turn":0.388346,"scale":1.19358,"seed":8960355},
{"piece":"needles","x":4.746964,"z":3.274503,"turn":3.822442,"scale":1.032232,"seed":7602501},
{"piece":"needles","x":4.913918,"z":3.710236,"turn":0.443154,"scale":0.930781,"seed":2392095},
{"piece":"needles","x":4.86099,"z":4.123669,"turn":5.429426,"scale":1.248687,"seed":6360800},
{"piece":"needles","x":4.78796,"z":4.374785,"turn":0.167537,"scale":1.105768,"seed":2026236},
{"piece":"needles","x":4.897597,"z":4.720972,"turn":0.805624,"scale":0.981441,"seed":1783376},
{"piece":"velvet","x":-0.855912,"z":-1.704802,"turn":5.372351,"scale":0.786664,"seed":3878234,"host":"boulder","normal":[0.981465,-0.052431,-0.184329],"y":0.710945},
{"piece":"liverwort","x":-0.89813,"z":-1.710567,"turn":6.063095,"scale":0.976826,"seed":3499579,"host":"boulder","normal":[0.639128,0.683426,-0.352766],"y":0.817357},
{"piece":"velvet","x":-0.552665,"z":-1.713811,"turn":5.339085,"scale":0.792738,"seed":2131728,"host":"boulder","normal":[-0.980804,0.120109,-0.153613],"y":0.691547},
{"piece":"liverwort","x":-0.554483,"z":-1.717247,"turn":1.299432,"scale":1.159284,"seed":11466,"host":"boulder","normal":[-0.980804,0.120109,-0.153613],"y":0.747234},
{"piece":"velvet","x":-0.858228,"z":-1.70912,"turn":0.558892,"scale":0.765976,"seed":5368604,"host":"boulder","normal":[0.947131,-0.248703,-0.202708],"y":0.694847},
{"piece":"velvet","x":-0.565731,"z":-1.644013,"turn":0.119121,"scale":0.608517,"seed":8664823,"host":"boulder","normal":[-0.980804,0.120109,-0.153613],"y":0.674115},
{"piece":"velvet","x":-0.749023,"z":-1.654004,"turn":5.347305,"scale":0.461432,"seed":4916142,"host":"pine","normal":[-0.132575,0.073055,0.988477],"y":0.670109},
{"piece":"liverwort","x":-0.754809,"z":-1.646721,"turn":3.437574,"scale":1.133211,"seed":3643773,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.694305},
{"piece":"velvet","x":-0.608937,"z":-1.633195,"turn":2.457724,"scale":0.539761,"seed":7519529,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.667803},
{"piece":"liverwort","x":-0.569393,"z":-1.633377,"turn":1.966132,"scale":1.036507,"seed":2708644,"host":"boulder","normal":[-0.980804,0.120109,-0.153613],"y":0.732743},
{"piece":"velvet","x":-0.814229,"z":-1.59774,"turn":4.032031,"scale":0.61201,"seed":6698477,"host":"boulder","normal":[0.77281,-0.19724,-0.603209],"y":0.685088},
{"piece":"velvet","x":-0.550474,"z":-1.569299,"turn":0.742193,"scale":0.603668,"seed":561183,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.673035},
{"piece":"velvet","x":-0.802068,"z":-1.527299,"turn":6.275693,"scale":0.48252,"seed":5488891,"host":"boulder","normal":[0.918489,0.13568,0.371441],"y":0.678878},
{"piece":"liverwort","x":-0.827694,"z":-1.523857,"turn":0.460319,"scale":1.328717,"seed":6718840,"host":"boulder","normal":[0.660829,0.449934,0.60072],"y":0.775558},
{"piece":"velvet","x":-0.549107,"z":-1.567002,"turn":2.464977,"scale":0.513794,"seed":5162026,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.675606},
{"piece":"liverwort","x":-0.552054,"z":-1.565529,"turn":3.977161,"scale":1.18991,"seed":723874,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.71899},
{"piece":"velvet","x":-0.800641,"z":-1.486289,"turn":2.716415,"scale":0.778927,"seed":6191589,"host":"boulder","normal":[0.877651,0.476281,-0.053715],"y":0.656109},
{"piece":"velvet","x":-0.525502,"z":-1.504252,"turn":5.320873,"scale":0.606184,"seed":7885041,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.651386},
{"piece":"velvet","x":-0.823863,"z":-1.460311,"turn":4.098213,"scale":0.675227,"seed":4931908,"host":"boulder","normal":[0.675708,0.440712,0.590925],"y":0.653043},
{"piece":"liverwort","x":-0.838246,"z":-1.454788,"turn":4.050381,"scale":0.767416,"seed":7926548,"host":"boulder","normal":[0.958113,-0.241146,0.154496],"y":0.694376},
{"piece":"velvet","x":-0.506259,"z":-1.461483,"turn":3.656555,"scale":0.420677,"seed":4337562,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.656576},
{"piece":"liverwort","x":-0.502354,"z":-1.459138,"turn":2.621968,"scale":1.024176,"seed":856903,"host":"boulder","normal":[-0.862246,0.303777,0.40528],"y":0.737784},
{"piece":"velvet","x":-0.842246,"z":-1.454561,"turn":4.786446,"scale":0.674917,"seed":1226556,"host":"boulder","normal":[0.742761,-0.201835,0.638411],"y":0.719266},
{"piece":"velvet","x":-0.501479,"z":-1.466411,"turn":5.086576,"scale":0.42809,"seed":3846975,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.704105},
{"piece":"velvet","x":-0.880536,"z":-1.397421,"turn":2.335095,"scale":0.581694,"seed":1977533,"host":"boulder","normal":[0.750914,0.648048,0.127129],"y":0.686269},
{"piece":"liverwort","x":-0.902395,"z":-1.40126,"turn":4.092857,"scale":1.237112,"seed":807838,"host":"boulder","normal":[0.699702,0.644967,0.307301],"y":0.80121},
{"piece":"velvet","x":-0.483099,"z":-1.409596,"turn":4.165374,"scale":0.788296,"seed":2230281,"host":"boulder","normal":[-0.774977,0.316846,0.546827],"y":0.68623},
{"piece":"liverwort","x":-0.465052,"z":-1.41111,"turn":2.866244,"scale":1.287839,"seed":7188400,"host":"boulder","normal":[-0.797607,0.24017,0.5533],"y":0.774251},
{"piece":"velvet","x":-0.886575,"z":-1.344858,"turn":0.564649,"scale":0.599646,"seed":3989181,"host":"boulder","normal":[0.750467,0.463051,0.471576],"y":0.677867},
{"piece":"velvet","x":-0.479135,"z":-1.388292,"turn":2.151611,"scale":0.494528,"seed":1721806,"host":"boulder","normal":[-0.774977,0.316846,0.546827],"y":0.659158},
{"piece":"velvet","x":-0.901465,"z":-1.330837,"turn":2.211361,"scale":0.710916,"seed":2815116,"host":"boulder","normal":[0.628069,0.468486,0.621329],"y":0.684402},
{"piece":"liverwort","x":-0.942176,"z":-1.332522,"turn":3.864496,"scale":0.844378,"seed":8630675,"host":"boulder","normal":[0.676935,0.67882,0.284539],"y":0.750489},
{"piece":"velvet","x":-0.416895,"z":-1.325311,"turn":6.075326,"scale":0.799402,"seed":5231938,"host":"boulder","normal":[-0.774977,0.316846,0.546827],"y":0.702695},
{"piece":"liverwort","x":-0.394314,"z":-1.325497,"turn":0.661711,"scale":0.800355,"seed":6979211,"host":"boulder","normal":[-0.790176,0.246297,0.561212],"y":0.81107},
{"piece":"velvet","x":-1.054791,"z":-1.224378,"turn":0.553811,"scale":0.685541,"seed":6041552,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.666326},
{"piece":"velvet","x":-0.382859,"z":-1.270691,"turn":1.984134,"scale":0.772249,"seed":5815792,"host":"boulder","normal":[-0.612757,0.277328,0.740012],"y":0.679258},
{"piece":"velvet","x":-0.95991,"z":-1.302166,"turn":5.369957,"scale":0.695296,"seed":3035350,"host":"boulder","normal":[0.612157,0.528819,0.587889],"y":0.723338},
{"piece":"liverwort","x":-1.004834,"z":-1.31287,"turn":4.215021,"scale":1.162987,"seed":6148220,"host":"boulder","normal":[0.424669,0.798252,0.427141],"y":0.803538},
{"piece":"velvet","x":-0.39768,"z":-1.300795,"turn":3.171611,"scale":0.569789,"seed":3183589,"host":"boulder","normal":[-0.774977,0.316846,0.546827],"y":0.707383},
{"piece":"liverwort","x":-0.371835,"z":-1.308789,"turn":3.713159,"scale":0.971745,"seed":1576935,"host":"boulder","normal":[-0.790176,0.246297,0.561212],"y":0.845115},
{"piece":"velvet","x":-1.04582,"z":-1.153977,"turn":0.299601,"scale":0.771375,"seed":2995798,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.658646},
{"piece":"velvet","x":-0.321096,"z":-1.230825,"turn":1.315371,"scale":0.574433,"seed":6446109,"host":"boulder","normal":[-0.518739,0.33539,0.786399],"y":0.683215},
{"piece":"velvet","x":-1.041484,"z":-1.136712,"turn":2.96553,"scale":0.565904,"seed":5207355,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.691238},
{"piece":"liverwort","x":-1.060801,"z":-1.139494,"turn":2.054447,"scale":0.713874,"seed":4795656,"host":"boulder","normal":[0.948474,0.272467,-0.161735],"y":0.831761},
{"piece":"velvet","x":-0.215853,"z":-1.138925,"turn":1.967816,"scale":0.76944,"seed":3212195,"host":"boulder","normal":[-0.601115,0.347102,0.719848],"y":0.646431},
{"piece":"liverwort","x":-0.199347,"z":-1.131494,"turn":5.008934,"scale":1.010328,"seed":4714608,"host":"boulder","normal":[-0.980264,-0.098085,0.171644],"y":0.84047},
{"piece":"velvet","x":-1.030086,"z":-1.071549,"turn":4.476232,"scale":0.47491,"seed":3329325,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.73408},
{"piece":"velvet","x":-0.292237,"z":-1.217384,"turn":1.822587,"scale":0.540073,"seed":8744337,"host":"boulder","normal":[-0.518739,0.33539,0.786399],"y":0.696335},
{"piece":"velvet","x":-1.034661,"z":-1.091694,"turn":3.814363,"scale":0.690524,"seed":5820961,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.703872},
{"piece":"liverwort","x":-1.047243,"z":-1.096257,"turn":3.394757,"scale":0.74801,"seed":1817367,"host":"boulder","normal":[0.948474,0.272467,-0.161735],"y":0.81023},
{"piece":"velvet","x":-0.257055,"z":-1.184101,"turn":3.038524,"scale":0.495184,"seed":3518710,"host":"boulder","normal":[-0.518739,0.33539,0.786399],"y":0.67271},
{"piece":"liverwort","x":-0.238689,"z":-1.18522,"turn":1.607787,"scale":1.097257,"seed":3614579,"host":"boulder","normal":[-0.617734,0.12723,0.776027],"y":0.758143},
{"piece":"velvet","x":-1.038338,"z":-1.122722,"turn":2.527689,"scale":0.645008,"seed":2941190,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.711725},
{"piece":"velvet","x":-0.225547,"z":-1.170792,"turn":2.315519,"scale":0.686017,"seed":5277483,"host":"boulder","normal":[-0.912284,0.025802,0.408745],"y":0.71349},
{"piece":"velvet","x":-1.03216,"z":-1.07825,"turn":4.562451,"scale":0.491744,"seed":8009868,"host":"boulder","normal":[0.989254,-0.061285,-0.132744],"y":0.715125},
{"piece":"liverwort","x":-1.053347,"z":-1.089846,"turn":0.069391,"scale":1.311747,"seed":7764679,"host":"boulder","normal":[0.948474,0.272467,-0.161735],"y":0.835283},
{"piece":"velvet","x":-0.113634,"z":-0.971952,"turn":5.900122,"scale":0.609275,"seed":922518,"host":"boulder","normal":[-0.764414,-0.254925,0.592186],"y":0.690794},
{"piece":"liverwort","x":-0.146489,"z":-0.966021,"turn":2.29274,"scale":1.290416,"seed":3662689,"host":"boulder","normal":[-0.790934,-0.106451,0.60257],"y":0.847658},
{"piece":"velvet","x":-0.591081,"z":-1.645617,"turn":3.575566,"scale":0.714935,"seed":7259264,"host":"pine","normal":[0.149928,0.538336,0.829286],"y":0.692756},
{"piece":"velvet","x":-0.824243,"z":-1.605256,"turn":2.036821,"scale":0.717655,"seed":5718892,"host":"boulder","normal":[0.884403,-0.044351,-0.464611],"y":0.744805},
{"piece":"velvet","x":-0.611412,"z":-1.657973,"turn":4.522722,"scale":0.431724,"seed":2558409,"host":"pine","normal":[0.135153,0.50285,0.853742],"y":0.717571},
{"piece":"velvet","x":-0.641062,"z":-1.637579,"turn":1.45747,"scale":0.507841,"seed":8402780,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.695365},
{"piece":"velvet","x":-0.710103,"z":-1.648684,"turn":5.052758,"scale":0.760473,"seed":6734029,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.693937},
{"piece":"velvet","x":-0.70737,"z":-1.647581,"turn":6.018332,"scale":0.857817,"seed":7802068,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.717892},
{"piece":"velvet","x":-0.561064,"z":-1.611975,"turn":4.040038,"scale":0.610984,"seed":4162818,"host":"boulder","normal":[-0.960795,0.055454,0.271657],"y":0.698448},
{"piece":"velvet","x":-0.711245,"z":-1.649867,"turn":6.217312,"scale":0.708067,"seed":8012755,"host":"pine","normal":[0.149928,0.538336,0.829286],"y":0.732768},
{"piece":"velvet","x":-0.671618,"z":-1.6459,"turn":5.125771,"scale":0.708698,"seed":8177871,"host":"pine","normal":[0.149928,0.538336,0.829286],"y":0.715621},
{"piece":"velvet","x":-0.736384,"z":-1.652054,"turn":1.569298,"scale":0.720821,"seed":964504,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.724293},
{"piece":"velvet","x":-0.748576,"z":-1.65484,"turn":3.510182,"scale":0.724637,"seed":1529471,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.694295},
{"piece":"velvet","x":-0.659059,"z":-1.640275,"turn":5.972831,"scale":0.489522,"seed":8283816,"host":"pine","normal":[-0.158191,-0.027391,0.987029],"y":0.70215},
{"piece":"velvet","x":-0.550348,"z":-1.576664,"turn":0.09935,"scale":0.557785,"seed":4159158,"host":"boulder","normal":[-0.909838,0.132288,0.393313],"y":0.695794},
{"piece":"shield","x":-0.926201,"z":-1.288391,"turn":3.728271,"scale":1,"seed":8734328,"host":"boulder","normal":[0.215154,0.786436,0.578989],"y":0.681455},
{"piece":"shield","x":-0.560796,"z":-1.568772,"turn":0.148539,"scale":0.81,"seed":2811561,"host":"boulder","normal":[-0.592521,0.787942,0.167531],"y":0.653755},
{"piece":"watercress","x":-0.490573,"z":-1.390943,"turn":4.523777,"scale":0.91,"seed":5573782,"host":"boulder","normal":[-0.560582,0.810493,0.169851],"y":0.661579},
{"piece":"shield","x":-0.567339,"z":-1.592457,"turn":4.661394,"scale":0.92,"seed":5145032,"host":"boulder","normal":[-0.592521,0.787942,0.167531],"y":0.656421},
{"piece":"watercress","x":-0.661997,"z":-1.632542,"turn":0.276764,"scale":1.11,"seed":5924686,"host":"pine","normal":[-0.101545,0.766979,0.633587],"y":0.669201},
{"piece":"shield","x":-0.775337,"z":-1.569297,"turn":5.097486,"scale":0.74,"seed":8649552,"host":"boulder","normal":[0.370352,0.796898,-0.477277],"y":0.664696},
{"piece":"shield","x":0.269237,"z":-0.756429,"turn":1.310015,"scale":0.682,"seed":3772193,"host":"boulder","normal":[-0.372677,0.916234,-0.147062],"y":0.746306},
{"piece":"spume","x":-0.625653,"z":-1.569235,"turn":1.334491,"scale":1.275499,"seed":5210631,"host":"brook","y":0.611509},
{"piece":"spume","x":-0.599088,"z":-1.543242,"turn":5.479375,"scale":1.314101,"seed":8092872,"host":"brook","y":0.610937},
{"piece":"spume","x":-0.643833,"z":-1.439203,"turn":4.422988,"scale":1.453732,"seed":2561511,"host":"brook","y":0.608649},
{"piece":"spume","x":-0.635891,"z":-1.513687,"turn":0.258468,"scale":1.337544,"seed":7922097,"host":"brook","y":0.610287},
{"piece":"spume","x":-0.586059,"z":-1.512833,"turn":0.707526,"scale":1.496893,"seed":4442702,"host":"brook","y":0.610268},
{"piece":"spume","x":-0.650179,"z":-1.550433,"turn":3.133107,"scale":1.693946,"seed":2812635,"host":"brook","y":0.611096},
{"piece":"spume","x":-0.64587,"z":-1.462263,"turn":4.103259,"scale":1.290759,"seed":277379,"host":"brook","y":0.609156},
{"piece":"poolstone","x":-0.96,"z":-1.17,"turn":5.67663,"scale":1.548984,"seed":1166795,"y":0.536897},
{"piece":"poolstone","x":-0.864,"z":-1.332,"turn":6.085809,"scale":1.396019,"seed":898041,"y":0.52594},
{"piece":"poolstone","x":-0.845,"z":-1.494,"turn":2.201882,"scale":1.811469,"seed":2244065,"y":0.529358},
{"piece":"poolstone","x":-0.948,"z":-1.656,"turn":4.747204,"scale":1.518109,"seed":7922479,"y":0.533124},
{"piece":"poolstone","x":-0.346,"z":-1.17,"turn":4.314368,"scale":1.681638,"seed":2318960,"y":0.523003},
{"piece":"poolstone","x":-0.337,"z":-1.332,"turn":1.347084,"scale":1.672681,"seed":4546605,"y":0.545983},
{"piece":"poolstone","x":-0.423,"z":-1.494,"turn":3.768024,"scale":1.276925,"seed":2047419,"y":0.53578},
{"piece":"poolstone","x":-0.468,"z":-1.656,"turn":1.71233,"scale":1.63082,"seed":7834447,"y":0.557841},
{"piece":"shield","x":0.384601,"z":-0.058342,"turn":1.953895,"scale":1.033528,"seed":8341861,"host":"boulder","normal":[-0.628773,0.751468,0.19985],"y":0.52343},
{"piece":"shield","x":0.232915,"z":-0.163332,"turn":2.293433,"scale":1.230913,"seed":3796687,"host":"boulder","normal":[-0.586842,0.576031,0.569039],"y":0.50155},
{"piece":"shield","x":0.42568,"z":0.030037,"turn":2.49545,"scale":1.204713,"seed":8519591,"host":"boulder","normal":[-0.573124,0.748885,0.332715],"y":0.530114},
{"piece":"shield","x":0.321197,"z":-0.150676,"turn":3.232683,"scale":1.222132,"seed":4649323,"host":"boulder","normal":[-0.294579,0.838892,0.457693],"y":0.512376},
{"piece":"shield","x":0.428325,"z":0.034677,"turn":2.373556,"scale":0.950369,"seed":3118997,"host":"boulder","normal":[-0.573124,0.748885,0.332715],"y":0.530539},
{"piece":"shield","x":0.376978,"z":-0.072735,"turn":2.61326,"scale":0.886638,"seed":8316599,"host":"boulder","normal":[-0.475678,0.831793,0.286097],"y":0.521293},
{"piece":"velvet","x":0.714421,"z":0.104907,"turn":5.023487,"scale":0.656277,"seed":8931887,"host":"boulder","normal":[0.172751,0.153369,0.972952],"y":0.442354},
{"piece":"velvet","x":0.756333,"z":0.0933,"turn":4.351768,"scale":0.634311,"seed":7764089,"host":"boulder","normal":[0.445821,0.135795,0.884762],"y":0.437418},
{"piece":"velvet","x":0.366534,"z":-0.043462,"turn":3.008436,"scale":0.661668,"seed":7569088,"host":"boulder","normal":[-0.549,0.467125,0.693104],"y":0.373785},
{"piece":"velvet","x":0.503787,"z":0.089328,"turn":5.728923,"scale":0.594171,"seed":6393012,"host":"boulder","normal":[0.38062,-0.148118,0.912792],"y":0.431187},
{"piece":"velvet","x":0.68632,"z":0.109542,"turn":2.800632,"scale":0.797883,"seed":4008737,"host":"boulder","normal":[0.168923,0.148547,0.974371],"y":0.444031},
{"piece":"velvet","x":0.299265,"z":-0.084102,"turn":3.032127,"scale":0.877263,"seed":1710173,"host":"boulder","normal":[-0.549,0.467125,0.693104],"y":0.355025},
{"piece":"watercress","x":-0.678,"z":2.056,"turn":2.130641,"scale":1.15,"seed":8538663},
{"piece":"watercress","x":-0.582,"z":2.207,"turn":1.508762,"scale":1.15,"seed":4519954},
{"piece":"watercress","x":0.831,"z":2.195,"turn":6.037691,"scale":1.15,"seed":2990605},
{"piece":"watercress","x":0.922,"z":1.866,"turn":6.013551,"scale":1.15,"seed":2343014},
{"piece":"watercress","x":1.27,"z":0.913,"turn":1.814178,"scale":1.15,"seed":5155151},
{"piece":"watercress","x":1.101,"z":1.635,"turn":1.043443,"scale":1.15,"seed":5437234}
];
// Framing forest outside the plot, excluded from per100.
kit.surround=[
{"piece":"pine","x":17.257932,"z":-6.30207,"turn":3.411357,"scale":1.009313,"seed":7374047,"detail":0},
{"piece":"pine","x":-8.780182,"z":-4.252491,"turn":5.531514,"scale":1.228211,"seed":8518185,"detail":1},
{"piece":"lean","x":-24.315398,"z":16.194306,"turn":2.883136,"scale":1.342601,"seed":6779560,"detail":0},
{"piece":"pine","x":21.157574,"z":7.582539,"turn":6.222145,"scale":1.096544,"seed":7787153,"detail":0},
{"piece":"pine","x":-3.39715,"z":-6.726347,"turn":0.978896,"scale":0.900303,"seed":4387814,"detail":1},
{"piece":"pine","x":-12.705299,"z":3.691587,"turn":1.633673,"scale":1.141929,"seed":8664797,"detail":0},
{"piece":"pine","x":10.633742,"z":-2.28289,"turn":6.170754,"scale":0.618792,"seed":7317569,"detail":1},
{"piece":"pine","x":8.328198,"z":7.082553,"turn":5.904717,"scale":0.965551,"seed":1789969,"detail":1},
{"piece":"pine","x":-10.272719,"z":-19.786023,"turn":0.580371,"scale":0.832056,"seed":8338205,"detail":0},
{"piece":"lean","x":17.614967,"z":9.69747,"turn":6.19152,"scale":0.932799,"seed":406040,"detail":0},
{"piece":"lean","x":17.470223,"z":-20.996458,"turn":0.853096,"scale":1.062938,"seed":6772081,"detail":0},
{"piece":"lean","x":14.557785,"z":5.378496,"turn":4.476575,"scale":0.764,"seed":1373654,"detail":0},
{"piece":"pine","x":4.84751,"z":-10.935977,"turn":0.690794,"scale":1.019074,"seed":231496,"detail":1},
{"piece":"pine","x":8.542669,"z":26.086168,"turn":1.344372,"scale":0.762603,"seed":3425522,"detail":0},
{"piece":"pine","x":9.50329,"z":-3.909182,"turn":3.537989,"scale":0.705463,"seed":7081658,"detail":1},
{"piece":"pine","x":-8.717177,"z":-11.72216,"turn":0.551573,"scale":0.98345,"seed":520690,"detail":0},
{"piece":"pine","x":24.951049,"z":1.725949,"turn":5.443926,"scale":1.3764,"seed":974498,"detail":0},
{"piece":"pine","x":2.535651,"z":-16.961926,"turn":0.080167,"scale":1.142168,"seed":2994335,"detail":0},
{"piece":"pine","x":7.834117,"z":18.945495,"turn":2.347951,"scale":0.984225,"seed":6111258,"detail":0},
{"piece":"pine","x":-4.411864,"z":27.397573,"turn":6.255661,"scale":1.430606,"seed":130554,"detail":0},
{"piece":"pine","x":3.711695,"z":10.462664,"turn":4.907412,"scale":1.257318,"seed":1348194,"detail":1},
{"piece":"pine","x":4.618342,"z":-17.406604,"turn":0.157502,"scale":1.438602,"seed":88867,"detail":0},
{"piece":"pine","x":-2.703583,"z":26.140754,"turn":1.540167,"scale":1.347944,"seed":2730900,"detail":0},
{"piece":"pine","x":-16.196578,"z":-20.283888,"turn":0.660415,"scale":1.420802,"seed":7963047,"detail":0},
{"piece":"lean","x":9.262249,"z":-27.348746,"turn":1.987672,"scale":0.85439,"seed":3017679,"detail":0},
{"piece":"lean","x":9.352276,"z":-5.883778,"turn":6.032717,"scale":1.009454,"seed":1782610,"detail":1},
{"piece":"pine","x":-9.939359,"z":-13.468364,"turn":3.609275,"scale":0.923807,"seed":4202485,"detail":0},
{"piece":"pine","x":-7.889196,"z":16.102641,"turn":0.84734,"scale":1.125622,"seed":1444104,"detail":0},
{"piece":"lean","x":-6.913816,"z":18.046893,"turn":3.290749,"scale":1.13539,"seed":8864617,"detail":0},
{"piece":"pine","x":19.520656,"z":-2.431531,"turn":3.324854,"scale":1.317891,"seed":4109221,"detail":0},
{"piece":"pine","x":-11.668955,"z":-4.921698,"turn":5.574999,"scale":0.92299,"seed":8533776,"detail":0},
{"piece":"pine","x":-5.007491,"z":-24.746218,"turn":3.408699,"scale":0.762919,"seed":7066046,"detail":0},
{"piece":"pine","x":15.477799,"z":-1.015151,"turn":6.032199,"scale":0.65806,"seed":114257,"detail":0},
{"piece":"pine","x":6.252355,"z":9.410682,"turn":1.833778,"scale":1.215623,"seed":6530639,"detail":1},
{"piece":"pine","x":-18.900346,"z":-8.778303,"turn":4.441527,"scale":1.210058,"seed":2036679,"detail":0},
{"piece":"pine","x":4.138154,"z":14.836495,"turn":5.897822,"scale":1.060262,"seed":6816850,"detail":0},
{"piece":"pine","x":-7.387668,"z":5.087033,"turn":1.080244,"scale":0.62179,"seed":5697497,"detail":1},
{"piece":"lean","x":-19.015945,"z":-5.774518,"turn":4.213979,"scale":1.158919,"seed":7704665,"detail":0},
{"piece":"pine","x":-11.896351,"z":6.977463,"turn":6.042149,"scale":0.701225,"seed":2423582,"detail":0},
{"piece":"lean","x":26.514204,"z":-10.770317,"turn":5.05567,"scale":0.986347,"seed":7358484,"detail":0},
{"piece":"pine","x":-6.283909,"z":-5.415796,"turn":4.072945,"scale":1.0744,"seed":6678353,"detail":1},
{"piece":"pine","x":14.571806,"z":6.912996,"turn":0.930727,"scale":0.744901,"seed":6915616,"detail":0},
{"piece":"pine","x":10.005105,"z":-10.851257,"turn":1.249618,"scale":1.241533,"seed":4160525,"detail":0},
{"piece":"pine","x":1.23914,"z":-15.890372,"turn":2.994653,"scale":0.780319,"seed":7824796,"detail":0},
{"piece":"pine","x":16.479558,"z":-4.212285,"turn":0.841576,"scale":1.335792,"seed":3280355,"detail":0},
{"piece":"lean","x":8.228186,"z":-6.914132,"turn":0.196969,"scale":1.111282,"seed":8290822,"detail":1},
{"piece":"pine","x":-8.371664,"z":0.85507,"turn":0.684094,"scale":0.692398,"seed":873867,"detail":1},
{"piece":"pine","x":-14.106179,"z":8.711379,"turn":3.258767,"scale":1.11617,"seed":2482935,"detail":0},
{"piece":"pine","x":-16.734964,"z":23.66929,"turn":5.765229,"scale":0.932063,"seed":554862,"detail":0},
{"piece":"pine","x":21.626414,"z":-1.937943,"turn":4.057322,"scale":0.876593,"seed":1258859,"detail":0},
{"piece":"pine","x":12.693932,"z":4.596943,"turn":5.763856,"scale":0.863091,"seed":5093480,"detail":0},
{"piece":"pine","x":-5.97426,"z":15.250455,"turn":1.936247,"scale":1.071008,"seed":1689542,"detail":0},
{"piece":"pine","x":-15.918895,"z":21.014189,"turn":0.590789,"scale":1.20672,"seed":6890248,"detail":0},
{"piece":"pine","x":2.026793,"z":-14.316009,"turn":4.860459,"scale":0.822017,"seed":8954975,"detail":0},
{"piece":"pine","x":-25.715112,"z":7.980597,"turn":1.112936,"scale":0.970758,"seed":1548934,"detail":0},
{"piece":"pine","x":23.672952,"z":12.571013,"turn":4.232862,"scale":1.485329,"seed":6780996,"detail":0},
{"piece":"pine","x":-7.286023,"z":8.551813,"turn":5.231718,"scale":0.636882,"seed":2489308,"detail":1},
{"piece":"pine","x":-8.863931,"z":7.394631,"turn":1.24464,"scale":0.944272,"seed":2256286,"detail":1},
{"piece":"pine","x":-12.071271,"z":11.462463,"turn":2.085654,"scale":0.844832,"seed":8919359,"detail":0},
{"piece":"pine","x":-7.446343,"z":10.526956,"turn":6.223469,"scale":0.877731,"seed":4395558,"detail":0},
{"piece":"lean","x":27.867836,"z":6.083244,"turn":5.122412,"scale":1.365277,"seed":8251600,"detail":0},
{"piece":"pine","x":-18.949868,"z":-20.938885,"turn":1.537066,"scale":1.039052,"seed":4471769,"detail":0},
{"piece":"pine","x":-15.228576,"z":-8.77004,"turn":3.717294,"scale":0.814517,"seed":3772293,"detail":0},
{"piece":"pine","x":-18.148062,"z":9.568599,"turn":3.312142,"scale":1.355599,"seed":7610659,"detail":0},
{"piece":"pine","x":9.552699,"z":-7.797112,"turn":5.851592,"scale":0.71373,"seed":8691353,"detail":0},
{"piece":"pine","x":29.528163,"z":-2.690595,"turn":3.121645,"scale":1.357151,"seed":4896375,"detail":0},
{"piece":"pine","x":-7.576341,"z":-3.134338,"turn":5.582841,"scale":0.972268,"seed":3831549,"detail":1},
{"piece":"lean","x":16.350089,"z":15.66875,"turn":2.122961,"scale":1.032255,"seed":871645,"detail":0},
{"piece":"pine","x":10.240219,"z":0.643123,"turn":2.220819,"scale":0.626096,"seed":386067,"detail":1},
{"piece":"pine","x":-5.367751,"z":-7.337639,"turn":4.52581,"scale":0.97068,"seed":5805839,"detail":1},
{"piece":"pine","x":-3.951874,"z":10.703885,"turn":1.045792,"scale":1.132167,"seed":5919757,"detail":1},
{"piece":"pine","x":18.753617,"z":7.662905,"turn":1.963858,"scale":1.389038,"seed":7285480,"detail":0},
{"piece":"lean","x":8.315798,"z":-22.998515,"turn":0.091274,"scale":1.006279,"seed":6794296,"detail":0},
{"piece":"lean","x":-15.703996,"z":-12.769655,"turn":0.035519,"scale":0.950403,"seed":1865487,"detail":0},
{"piece":"pine","x":-17.801628,"z":-10.48591,"turn":2.50043,"scale":1.272654,"seed":3036188,"detail":0},
{"piece":"pine","x":11.174916,"z":-26.833954,"turn":1.681808,"scale":0.749495,"seed":3928927,"detail":0},
{"piece":"lean","x":-3.761661,"z":-14.00041,"turn":5.768029,"scale":1.054885,"seed":1339325,"detail":0},
{"piece":"pine","x":-0.154314,"z":25.854894,"turn":5.379379,"scale":0.81214,"seed":8375761,"detail":0},
{"piece":"pine","x":14.193875,"z":21.136344,"turn":2.932624,"scale":1.362631,"seed":7918898,"detail":0},
{"piece":"pine","x":12.698017,"z":-11.200446,"turn":4.380667,"scale":0.782914,"seed":6600567,"detail":0},
{"piece":"pine","x":-11.090302,"z":15.187449,"turn":0.249419,"scale":1.041628,"seed":2930571,"detail":0},
{"piece":"pine","x":-3.685379,"z":17.983587,"turn":0.557763,"scale":0.910674,"seed":7168934,"detail":0},
{"piece":"pine","x":1.572607,"z":-6.476385,"turn":1.269646,"scale":0.653564,"seed":4909791,"detail":1},
{"piece":"lean","x":22.858608,"z":7.098686,"turn":2.25405,"scale":1.064937,"seed":5082122,"detail":0},
{"piece":"pine","x":-0.726932,"z":18.120292,"turn":5.724932,"scale":1.27609,"seed":5948174,"detail":0},
{"piece":"pine","x":-13.526726,"z":1.783583,"turn":1.372448,"scale":0.969388,"seed":1930845,"detail":0},
{"piece":"pine","x":2.349179,"z":8.419864,"turn":2.703873,"scale":0.64209,"seed":4219744,"detail":1},
{"piece":"pine","x":0.155263,"z":-10.599201,"turn":3.519118,"scale":1.025432,"seed":1689427,"detail":1},
{"piece":"pine","x":5.56101,"z":-7.317703,"turn":5.418559,"scale":1.014292,"seed":110042,"detail":1},
{"piece":"pine","x":18.445774,"z":3.672852,"turn":3.237306,"scale":0.746324,"seed":3108361,"detail":0},
{"piece":"pine","x":4.781441,"z":-14.63271,"turn":5.49517,"scale":1.180141,"seed":7896540,"detail":0},
{"piece":"pine","x":-20.869448,"z":0.104746,"turn":3.352385,"scale":1.234173,"seed":21183,"detail":0},
{"piece":"pine","x":8.355792,"z":-19.07024,"turn":3.864929,"scale":1.208153,"seed":2145480,"detail":0},
{"piece":"pine","x":22.210809,"z":2.242648,"turn":5.70705,"scale":0.760345,"seed":6441827,"detail":0},
{"piece":"pine","x":23.647004,"z":14.384272,"turn":2.380606,"scale":0.960143,"seed":6508155,"detail":0},
{"piece":"pine","x":6.437304,"z":-0.713337,"turn":2.314691,"scale":0.93696,"seed":4461779,"detail":1},
{"piece":"pine","x":5.139847,"z":22.728887,"turn":5.950028,"scale":1.169826,"seed":7339793,"detail":0},
{"piece":"pine","x":8.800113,"z":-12.372861,"turn":4.812833,"scale":0.737541,"seed":7007182,"detail":0},
{"piece":"lean","x":-9.733627,"z":25.642444,"turn":1.320748,"scale":1.361409,"seed":5778367,"detail":0},
{"piece":"pine","x":-8.18644,"z":3.221814,"turn":2.668538,"scale":0.799272,"seed":6092905,"detail":1},
{"piece":"pine","x":5.992361,"z":-25.378646,"turn":4.541814,"scale":0.829785,"seed":1303695,"detail":0},
{"piece":"pine","x":-0.897522,"z":-24.667963,"turn":4.264913,"scale":0.815001,"seed":173335,"detail":0},
{"piece":"pine","x":14.585653,"z":-18.382999,"turn":2.603986,"scale":0.752502,"seed":7778344,"detail":0},
{"piece":"pine","x":15.657821,"z":-22.14227,"turn":4.953526,"scale":1.245744,"seed":3604074,"detail":0},
{"piece":"pine","x":-0.49245,"z":7.826633,"turn":5.688218,"scale":1.172594,"seed":1877597,"detail":1},
{"piece":"pine","x":-4.616696,"z":-21.51812,"turn":3.820305,"scale":0.777592,"seed":6620546,"detail":0},
{"piece":"pine","x":-1.484425,"z":9.813044,"turn":4.455008,"scale":0.710169,"seed":7205241,"detail":1},
{"piece":"lean","x":-9.680471,"z":14.50605,"turn":3.694807,"scale":1.455308,"seed":3486987,"detail":0},
{"piece":"pine","x":12.0726,"z":-17.897677,"turn":3.736847,"scale":1.171038,"seed":4057771,"detail":0},
{"piece":"pine","x":-5.13158,"z":-9.759754,"turn":5.132289,"scale":0.767249,"seed":7009155,"detail":1},
{"piece":"pine","x":11.271274,"z":-8.922621,"turn":2.743289,"scale":0.702293,"seed":7763241,"detail":0},
{"piece":"pine","x":-23.763789,"z":12.428938,"turn":2.824653,"scale":0.750481,"seed":494046,"detail":0},
{"piece":"lean","x":-12.19716,"z":-0.603518,"turn":0.09366,"scale":0.638381,"seed":5499466,"detail":0},
{"piece":"pine","x":12.802995,"z":-23.24359,"turn":6.118057,"scale":1.070411,"seed":3248486,"detail":0},
{"piece":"lean","x":29.261541,"z":2.752284,"turn":4.235452,"scale":1.431395,"seed":1043705,"detail":0},
{"piece":"pine","x":-3.713055,"z":15.886716,"turn":2.740688,"scale":0.772281,"seed":3781413,"detail":0},
{"piece":"pine","x":-15.650855,"z":-24.111607,"turn":1.740571,"scale":1.45418,"seed":6107000,"detail":0},
{"piece":"pine","x":-18.189344,"z":-3.17205,"turn":1.710191,"scale":1.210614,"seed":8725190,"detail":0},
{"piece":"pine","x":1.580078,"z":-22.510328,"turn":5.427272,"scale":1.253263,"seed":7486518,"detail":0},
{"piece":"pine","x":-22.704585,"z":-3.894463,"turn":0.926943,"scale":1.112581,"seed":1761530,"detail":0},
{"piece":"lean","x":7.401151,"z":-3.720774,"turn":4.580468,"scale":1.046716,"seed":6043413,"detail":1},
{"piece":"pine","x":-25.762428,"z":-7.691049,"turn":1.614069,"scale":1.265992,"seed":5291405,"detail":0},
{"piece":"pine","x":22.109654,"z":-5.467229,"turn":1.369944,"scale":0.918516,"seed":6576921,"detail":0},
{"piece":"pine","x":10.505996,"z":2.346783,"turn":0.89349,"scale":0.625017,"seed":3322730,"detail":1},
{"piece":"pine","x":-25.957249,"z":13.310881,"turn":3.570901,"scale":0.910696,"seed":4631960,"detail":0},
{"piece":"pine","x":2.463081,"z":-19.393477,"turn":4.161712,"scale":0.870552,"seed":8625804,"detail":0},
{"piece":"pine","x":-15.344404,"z":-0.151671,"turn":4.029546,"scale":0.990672,"seed":4091223,"detail":0},
{"piece":"pine","x":-19.221857,"z":16.437458,"turn":0.888672,"scale":1.428833,"seed":3870250,"detail":0},
{"piece":"pine","x":-11.24555,"z":2.083097,"turn":1.371454,"scale":0.917163,"seed":8891035,"detail":1},
{"piece":"pine","x":-4.293663,"z":22.807891,"turn":0.525894,"scale":0.824475,"seed":8113920,"detail":0},
{"piece":"pine","x":6.336604,"z":1.666762,"turn":1.766015,"scale":0.934377,"seed":1327916,"detail":1},
{"piece":"pine","x":-19.265432,"z":4.638592,"turn":2.628631,"scale":0.849003,"seed":6229299,"detail":0},
{"piece":"pine","x":-1.308048,"z":-20.246059,"turn":5.660389,"scale":1.000423,"seed":2764601,"detail":0},
{"piece":"lean","x":-19.777123,"z":-12.417588,"turn":1.750028,"scale":0.732712,"seed":6775387,"detail":0},
{"piece":"pine","x":25.235158,"z":-4.262621,"turn":5.188701,"scale":0.848534,"seed":3749996,"detail":0},
{"piece":"pine","x":-2.905439,"z":14.116606,"turn":1.99319,"scale":1.099603,"seed":8351430,"detail":0},
{"piece":"pine","x":18.748782,"z":5.71408,"turn":2.672691,"scale":1.322093,"seed":2942337,"detail":0},
{"piece":"lean","x":-6.704283,"z":-19.903757,"turn":0.26521,"scale":1.309479,"seed":358902,"detail":0},
{"piece":"pine","x":-29.998587,"z":-0.061295,"turn":5.923574,"scale":1.428371,"seed":8516529,"detail":0},
{"piece":"pine","x":3.211028,"z":-12.160063,"turn":2.999792,"scale":0.909415,"seed":2081048,"detail":0},
{"piece":"pine","x":-18.910736,"z":0.553238,"turn":3.00492,"scale":0.837925,"seed":7679047,"detail":0},
{"piece":"pine","x":-27.203387,"z":7.51899,"turn":0.196097,"scale":1.195295,"seed":8496692,"detail":0},
{"piece":"pine","x":1.936507,"z":-9.592521,"turn":5.709002,"scale":1.047476,"seed":1364505,"detail":1},
{"piece":"pine","x":-17.611502,"z":10.987216,"turn":4.621121,"scale":0.977961,"seed":285968,"detail":0},
{"piece":"pine","x":-29.768912,"z":2.974531,"turn":5.551516,"scale":0.998865,"seed":2861691,"detail":0},
{"piece":"pine","x":-17.756662,"z":22.461214,"turn":1.413476,"scale":1.18948,"seed":1612655,"detail":0},
{"piece":"pine","x":23.199529,"z":-0.742582,"turn":2.054068,"scale":0.801387,"seed":8003838,"detail":0},
{"piece":"pine","x":9.013681,"z":21.342054,"turn":1.366232,"scale":0.981352,"seed":6823905,"detail":0},
{"piece":"pine","x":16.763724,"z":24.559028,"turn":1.544218,"scale":1.190479,"seed":1951164,"detail":0},
{"piece":"lean","x":-9.257546,"z":21.853734,"turn":5.712024,"scale":0.861423,"seed":8362319,"detail":0},
{"piece":"lean","x":11.161373,"z":-16.304859,"turn":2.101525,"scale":1.13592,"seed":1053201,"detail":0},
{"piece":"lean","x":5.977787,"z":17.838125,"turn":2.234631,"scale":0.782536,"seed":3226780,"detail":0},
{"piece":"pine","x":15.336971,"z":12.900947,"turn":0.748136,"scale":1.217355,"seed":514701,"detail":0},
{"piece":"pine","x":-3.32805,"z":-19.080662,"turn":4.293013,"scale":0.894425,"seed":6263024,"detail":0},
{"piece":"pine","x":23.814402,"z":10.857066,"turn":5.007,"scale":1.08166,"seed":8270957,"detail":0},
{"piece":"pine","x":-7.937401,"z":-18.85806,"turn":4.09637,"scale":1.116586,"seed":2907642,"detail":0},
{"piece":"pine","x":4.905184,"z":6.37478,"turn":5.390675,"scale":1.008027,"seed":673071,"detail":1},
{"piece":"lean","x":14.790438,"z":-12.281184,"turn":2.072058,"scale":1.039632,"seed":7240962,"detail":0},
{"piece":"pine","x":-15.860505,"z":-4.570363,"turn":4.101598,"scale":1.080267,"seed":4392508,"detail":0},
{"piece":"pine","x":19.03909,"z":-4.396202,"turn":4.755767,"scale":0.811846,"seed":2430830,"detail":0},
{"piece":"pine","x":-8.569628,"z":18.65116,"turn":4.460741,"scale":0.904805,"seed":6760064,"detail":0},
{"piece":"pine","x":20.700663,"z":19.271024,"turn":2.95743,"scale":1.015952,"seed":5312668,"detail":0},
{"piece":"pine","x":-20.931067,"z":3.918128,"turn":6.268779,"scale":1.168586,"seed":5210542,"detail":0},
{"piece":"pine","x":11.139573,"z":16.707595,"turn":2.614853,"scale":0.943839,"seed":5838679,"detail":0},
{"piece":"lean","x":8.469916,"z":23.583952,"turn":4.369674,"scale":0.8648,"seed":4002200,"detail":0},
{"piece":"lean","x":-23.885966,"z":-11.023467,"turn":2.902477,"scale":1.018296,"seed":8201062,"detail":0},
{"piece":"pine","x":-0.520941,"z":21.94134,"turn":5.788652,"scale":0.762662,"seed":1309052,"detail":0},
{"piece":"pine","x":-11.011236,"z":-8.902576,"turn":2.356075,"scale":1.19141,"seed":4787289,"detail":0},
{"piece":"lean","x":20.023954,"z":13.410374,"turn":5.849809,"scale":1.229213,"seed":7859007,"detail":0},
{"piece":"pine","x":0.497491,"z":-13.678416,"turn":3.465068,"scale":0.72663,"seed":6939911,"detail":0},
{"piece":"pine","x":1.309454,"z":23.628482,"turn":1.796555,"scale":1.018212,"seed":1110097,"detail":0},
{"piece":"lean","x":-1.924859,"z":23.275249,"turn":4.861693,"scale":0.913756,"seed":2333602,"detail":0},
{"piece":"lean","x":19.00456,"z":-10.789882,"turn":2.134836,"scale":1.064152,"seed":1805428,"detail":0},
{"piece":"lean","x":6.481463,"z":4.203189,"turn":2.008783,"scale":1.118698,"seed":7142327,"detail":1},
{"piece":"pine","x":-13.282641,"z":6.324013,"turn":2.168417,"scale":1.1284,"seed":218344,"detail":0},
{"piece":"pine","x":10.426059,"z":4.249961,"turn":6.112326,"scale":0.663138,"seed":2567244,"detail":1},
{"piece":"lean","x":-8.719813,"z":27.7943,"turn":5.167733,"scale":1.179571,"seed":856390,"detail":0},
{"piece":"lean","x":-17.710689,"z":4.751834,"turn":3.824842,"scale":1.437191,"seed":6753933,"detail":0},
{"piece":"pine","x":21.917342,"z":4.968315,"turn":5.002678,"scale":1.316463,"seed":3333613,"detail":0},
{"piece":"pine","x":-1.915926,"z":-13.83682,"turn":5.626792,"scale":1.01654,"seed":8020607,"detail":0},
{"piece":"pine","x":13.850473,"z":-7.863571,"turn":1.930591,"scale":0.72516,"seed":7358503,"detail":0},
{"piece":"pine","x":-11.703024,"z":-15.705827,"turn":3.510137,"scale":1.011764,"seed":7755638,"detail":0},
{"piece":"pine","x":16.505733,"z":19.592964,"turn":3.137024,"scale":1.260169,"seed":1941761,"detail":0},
{"piece":"pine","x":2.680134,"z":29.703992,"turn":4.398481,"scale":1.328692,"seed":4361429,"detail":0},
{"piece":"pine","x":-28.244126,"z":4.749226,"turn":1.587025,"scale":0.765904,"seed":8865875,"detail":0},
{"piece":"pine","x":-16.195261,"z":7.107772,"turn":4.552478,"scale":1.305698,"seed":2480049,"detail":0},
{"piece":"pine","x":9.324967,"z":14.323762,"turn":1.165751,"scale":1.163757,"seed":1356101,"detail":0},
{"piece":"pine","x":-9.081268,"z":-8.317012,"turn":1.62831,"scale":0.742161,"seed":2622308,"detail":0},
{"piece":"pine","x":-14.035037,"z":-3.599316,"turn":4.261935,"scale":0.611425,"seed":7842231,"detail":0},
{"piece":"lean","x":-14.57461,"z":7.281295,"turn":5.892476,"scale":1.180618,"seed":6609470,"detail":0},
{"piece":"pine","x":-23.74648,"z":-6.347825,"turn":5.023635,"scale":1.011502,"seed":1534620,"detail":0},
{"piece":"lean","x":2.383247,"z":-29.240877,"turn":4.815836,"scale":1.11797,"seed":6646395,"detail":0},
{"piece":"pine","x":-12.129542,"z":8.974145,"turn":0.009938,"scale":1.138393,"seed":2349326,"detail":0},
{"piece":"pine","x":19.034729,"z":18.128285,"turn":1.761238,"scale":1.258756,"seed":566014,"detail":0},
{"piece":"pine","x":-6.497243,"z":12.498547,"turn":4.115665,"scale":0.968028,"seed":5339586,"detail":0},
{"piece":"pine","x":0.407898,"z":10.859253,"turn":4.78431,"scale":1.105123,"seed":8036583,"detail":1},
{"piece":"pine","x":-21.878167,"z":20.16767,"turn":0.883773,"scale":1.460231,"seed":7195516,"detail":0},
{"piece":"pine","x":-14.85555,"z":13.568421,"turn":0.300224,"scale":0.822023,"seed":1518230,"detail":0},
{"piece":"pine","x":-12.517685,"z":20.53294,"turn":1.947539,"scale":0.892302,"seed":5666990,"detail":0},
{"piece":"pine","x":7.22939,"z":13.488106,"turn":1.140647,"scale":1.044513,"seed":4832336,"detail":0},
{"piece":"lean","x":21.577953,"z":15.482717,"turn":5.704539,"scale":0.984974,"seed":1397734,"detail":0},
{"piece":"pine","x":12.434746,"z":17.718456,"turn":0.114512,"scale":1.47944,"seed":5085545,"detail":0},
{"piece":"pine","x":1.634117,"z":13.917612,"turn":2.029626,"scale":0.946445,"seed":3723794,"detail":0},
{"piece":"pine","x":16.627055,"z":-13.619503,"turn":3.034175,"scale":1.236265,"seed":7690049,"detail":0},
{"piece":"pine","x":8.019301,"z":-10.724077,"turn":1.010592,"scale":0.994878,"seed":3425419,"detail":0},
{"piece":"lean","x":-11.659994,"z":-17.601034,"turn":0.644949,"scale":1.404111,"seed":5720816,"detail":0},
{"piece":"pine","x":-20.110379,"z":-17.837478,"turn":3.377809,"scale":0.775184,"seed":8695298,"detail":0},
{"piece":"pine","x":-16.323915,"z":1.584764,"turn":5.402547,"scale":0.890038,"seed":6494766,"detail":0},
{"piece":"pine","x":-2.663316,"z":6.836287,"turn":2.258693,"scale":1.13689,"seed":4042766,"detail":1},
{"piece":"pine","x":-2.175814,"z":-29.507536,"turn":0.398329,"scale":1.073971,"seed":8483539,"detail":0},
{"piece":"lean","x":13.289898,"z":22.62363,"turn":4.863669,"scale":0.890326,"seed":4397719,"detail":0},
{"piece":"lean","x":-10.418797,"z":0.301958,"turn":4.983484,"scale":0.720897,"seed":6232185,"detail":1},
{"piece":"pine","x":-14.640394,"z":-1.544791,"turn":0.319794,"scale":1.083317,"seed":374669,"detail":0},
{"piece":"pine","x":11.178259,"z":6.363321,"turn":2.987911,"scale":1.166043,"seed":2607653,"detail":0},
{"piece":"pine","x":-11.659309,"z":18.191524,"turn":2.151762,"scale":1.413106,"seed":3833248,"detail":0},
{"piece":"lean","x":19.977175,"z":3.003067,"turn":4.906818,"scale":1.225982,"seed":4247011,"detail":0},
{"piece":"pine","x":-7.077014,"z":-1.605729,"turn":5.680619,"scale":1.1907,"seed":3873350,"detail":1},
{"piece":"lean","x":20.638436,"z":-20.53788,"turn":1.699511,"scale":1.350501,"seed":118966,"detail":0},
{"piece":"pine","x":-0.807208,"z":-17.4197,"turn":0.250512,"scale":1.026339,"seed":7469740,"detail":0},
{"piece":"lean","x":15.508884,"z":-5.460575,"turn":0.638512,"scale":0.766651,"seed":5864493,"detail":0},
{"piece":"lean","x":3.384972,"z":17.591599,"turn":3.80453,"scale":1.412722,"seed":3352735,"detail":0},
{"piece":"pine","x":13.582432,"z":-5.944893,"turn":3.032808,"scale":0.774709,"seed":1113037,"detail":0},
{"piece":"pine","x":-12.761671,"z":-22.418825,"turn":1.298226,"scale":1.274938,"seed":1904456,"detail":0},
{"piece":"pine","x":-2.344133,"z":-11.816744,"turn":0.071483,"scale":1.147586,"seed":1248680,"detail":0},
{"piece":"lean","x":7.618499,"z":-28.051372,"turn":2.947133,"scale":1.041578,"seed":2909002,"detail":0},
{"piece":"lean","x":6.439699,"z":11.751942,"turn":3.993089,"scale":1.039793,"seed":8536543,"detail":0},
{"piece":"pine","x":-22.006657,"z":16.134407,"turn":3.496462,"scale":1.163084,"seed":4594080,"detail":0},
{"piece":"pine","x":-14.642886,"z":-11.150413,"turn":1.145017,"scale":0.734478,"seed":3719355,"detail":0},
{"piece":"velvet","x":11.379766,"z":0.819118,"turn":2.579818,"scale":1.316531,"seed":896297,"detail":0},
{"piece":"rush","x":-6.380913,"z":12.091266,"turn":6.247966,"scale":1.522183,"seed":1713853,"detail":0},
{"piece":"bracken","x":14.636833,"z":-2.401909,"turn":1.036467,"scale":1.624008,"seed":3057653,"detail":0},
{"piece":"fern","x":-10.76198,"z":11.715349,"turn":1.034184,"scale":1.38135,"seed":5555429,"detail":0},
{"piece":"bracken","x":6.751924,"z":-9.11749,"turn":3.27629,"scale":2.208146,"seed":3169728,"detail":0},
{"piece":"fern","x":-10.101296,"z":9.696379,"turn":0.341181,"scale":1.217815,"seed":849590,"detail":0},
{"piece":"rush","x":10.316905,"z":-3.762271,"turn":2.106298,"scale":1.874187,"seed":8179803,"detail":0},
{"piece":"shield","x":-12.098092,"z":10.817489,"turn":4.843366,"scale":2.227986,"seed":5602727,"detail":0},
{"piece":"sapling","x":-6.633309,"z":12.799558,"turn":2.849541,"scale":1.883558,"seed":1786765,"detail":0},
{"piece":"shield","x":-17.765878,"z":1.13302,"turn":1.853912,"scale":2.211702,"seed":6814166,"detail":0},
{"piece":"velvet","x":17.019966,"z":-8.068504,"turn":5.176403,"scale":1.6975,"seed":2502643,"detail":0},
{"piece":"sapling","x":-9.713487,"z":5.428147,"turn":0.454872,"scale":0.97807,"seed":5806811,"detail":0},
{"piece":"boulder","x":-6.812959,"z":0.30664,"turn":4.634894,"scale":1.365201,"seed":4558725,"detail":0},
{"piece":"sapling","x":-16.213533,"z":8.877966,"turn":3.811767,"scale":1.708005,"seed":8296550,"detail":0},
{"piece":"velvet","x":-12.254775,"z":-12.221471,"turn":4.110437,"scale":2.112431,"seed":8945700,"detail":0},
{"piece":"fern","x":5.286772,"z":7.136845,"turn":2.877384,"scale":1.371957,"seed":3542593,"detail":1},
{"piece":"boulder","x":-12.70446,"z":-11.431428,"turn":4.879254,"scale":1.037627,"seed":5395593,"detail":0},
{"piece":"velvet","x":-6.015912,"z":1.501146,"turn":2.759034,"scale":1.904892,"seed":961616,"detail":1},
{"piece":"shield","x":1.641704,"z":8.539405,"turn":2.263758,"scale":1.903532,"seed":2006957,"detail":1},
{"piece":"grass","x":-1.803852,"z":-8.787277,"turn":3.39195,"scale":1.752566,"seed":5184638,"detail":1},
{"piece":"fern","x":-7.300316,"z":7.972396,"turn":3.917212,"scale":1.993067,"seed":671379,"detail":0},
{"piece":"sapling","x":6.102193,"z":-18.169606,"turn":3.287942,"scale":1.183504,"seed":2415330,"detail":0},
{"piece":"shield","x":-16.378852,"z":18.846965,"turn":5.34296,"scale":1.245828,"seed":6874812,"detail":0},
{"piece":"boulder","x":-11.722632,"z":9.643317,"turn":3.521137,"scale":1.986349,"seed":6129457,"detail":0},
{"piece":"berry","x":-14.862977,"z":-3.947981,"turn":5.751221,"scale":2.161354,"seed":6232342,"detail":0},
{"piece":"grass","x":9.734724,"z":-1.152796,"turn":6.081475,"scale":2.210921,"seed":4450652,"detail":1},
{"piece":"berry","x":1.508724,"z":-7.661487,"turn":4.222573,"scale":1.295672,"seed":8440233,"detail":1},
{"piece":"velvet","x":-9.660038,"z":-3.416082,"turn":0.24001,"scale":1.447034,"seed":4724443,"detail":0},
{"piece":"sapling","x":-9.151921,"z":6.650274,"turn":3.496618,"scale":2.223135,"seed":1767572,"detail":0},
{"piece":"rush","x":-8.091491,"z":-1.50335,"turn":4.404913,"scale":1.431953,"seed":6108461,"detail":1},
{"piece":"sapling","x":-12.6639,"z":-7.271314,"turn":0.499256,"scale":1.969088,"seed":3937380,"detail":0},
{"piece":"velvet","x":12.590646,"z":-4.111868,"turn":2.494428,"scale":1.041794,"seed":5562151,"detail":0},
{"piece":"grass","x":-15.754845,"z":-17.830685,"turn":4.729306,"scale":1.621649,"seed":7088917,"detail":0},
{"piece":"fern","x":14.683862,"z":12.425629,"turn":6.172061,"scale":1.396622,"seed":4697117,"detail":0},
{"piece":"velvet","x":18.139729,"z":-15.972177,"turn":5.066836,"scale":1.842732,"seed":170984,"detail":0},
{"piece":"shield","x":-8.052599,"z":8.784042,"turn":0.104524,"scale":2.189211,"seed":2151054,"detail":0},
{"piece":"berry","x":7.281522,"z":5.510941,"turn":2.27918,"scale":1.330013,"seed":8722733,"detail":1},
{"piece":"shield","x":9.108291,"z":-6.897629,"turn":0.855483,"scale":1.966319,"seed":7572498,"detail":0},
{"piece":"fern","x":-8.256835,"z":-1.307102,"turn":4.997263,"scale":1.432899,"seed":3470861,"detail":1},
{"piece":"fern","x":-14.809902,"z":-18.488012,"turn":0.061877,"scale":1.75694,"seed":1410494,"detail":0},
{"piece":"shield","x":-11.218843,"z":-3.115473,"turn":0.815524,"scale":1.666737,"seed":8626385,"detail":0},
{"piece":"fern","x":17.761859,"z":16.45669,"turn":6.231251,"scale":2.253777,"seed":8745682,"detail":0},
{"piece":"shield","x":-4.713892,"z":11.141146,"turn":2.8812,"scale":0.971128,"seed":3247926,"detail":0},
{"piece":"rush","x":8.689062,"z":-11.052884,"turn":2.451708,"scale":2.217768,"seed":8083065,"detail":0},
{"piece":"sapling","x":8.930663,"z":-9.624695,"turn":5.920972,"scale":1.63841,"seed":7091492,"detail":0},
{"piece":"grass","x":8.727668,"z":18.376949,"turn":5.809753,"scale":2.18013,"seed":2729673,"detail":0},
{"piece":"boulder","x":3.330081,"z":16.18042,"turn":1.034623,"scale":1.410296,"seed":341323,"detail":0},
{"piece":"bracken","x":7.459114,"z":-2.372836,"turn":3.126237,"scale":1.043769,"seed":4479172,"detail":1},
{"piece":"bracken","x":-18.66218,"z":12.402589,"turn":5.707091,"scale":1.189766,"seed":476576,"detail":0},
{"piece":"sapling","x":-7.576583,"z":6.348685,"turn":4.969315,"scale":1.871663,"seed":1033390,"detail":1},
{"piece":"rush","x":-10.205091,"z":5.851365,"turn":4.710543,"scale":1.159267,"seed":3173834,"detail":0},
{"piece":"berry","x":4.80336,"z":-5.443891,"turn":4.666103,"scale":1.392158,"seed":1384225,"detail":1},
{"piece":"fern","x":-12.10566,"z":13.125704,"turn":5.325587,"scale":1.037099,"seed":7053610,"detail":0},
{"piece":"boulder","x":-18.761462,"z":-15.421175,"turn":2.292129,"scale":1.357593,"seed":6622407,"detail":0},
{"piece":"bracken","x":13.822556,"z":4.35244,"turn":1.112147,"scale":1.744587,"seed":1769102,"detail":0},
{"piece":"sapling","x":-1.183702,"z":11.364037,"turn":5.631841,"scale":0.987738,"seed":6650635,"detail":0},
{"piece":"boulder","x":-7.047643,"z":4.397533,"turn":4.549143,"scale":1.715725,"seed":4130360,"detail":0},
{"piece":"rush","x":-6.802641,"z":15.267082,"turn":1.232548,"scale":2.274323,"seed":6648534,"detail":0},
{"piece":"boulder","x":17.124786,"z":-3.342707,"turn":4.402791,"scale":1.435117,"seed":4786819,"detail":0},
{"piece":"rush","x":-6.299228,"z":15.045129,"turn":4.690586,"scale":1.419368,"seed":7815929,"detail":0},
{"piece":"shield","x":0.918896,"z":7.237307,"turn":5.892454,"scale":1.350206,"seed":5022479,"detail":1},
{"piece":"velvet","x":18.998119,"z":4.523668,"turn":5.650994,"scale":1.233407,"seed":786313,"detail":0},
{"piece":"velvet","x":2.305848,"z":-18.886889,"turn":2.766145,"scale":1.843818,"seed":8645789,"detail":0},
{"piece":"rush","x":15.907198,"z":-2.789312,"turn":5.764948,"scale":1.492605,"seed":4387663,"detail":0},
{"piece":"bracken","x":8.652333,"z":16.305077,"turn":5.539178,"scale":1.748296,"seed":6936939,"detail":0},
{"piece":"bracken","x":-7.473154,"z":-13.430503,"turn":4.402015,"scale":1.992768,"seed":4909419,"detail":0},
{"piece":"bracken","x":-16.749483,"z":5.67018,"turn":1.417023,"scale":2.152409,"seed":5182082,"detail":0},
{"piece":"rush","x":18.853967,"z":7.671746,"turn":3.309756,"scale":1.049068,"seed":8221947,"detail":0},
{"piece":"boulder","x":-9.123644,"z":-1.373535,"turn":2.180976,"scale":1.906225,"seed":4571629,"detail":0},
{"piece":"grass","x":-10.462648,"z":18.903975,"turn":1.712733,"scale":1.623282,"seed":480984,"detail":0},
{"piece":"boulder","x":8.518005,"z":-8.501652,"turn":2.962148,"scale":1.294946,"seed":7747773,"detail":0},
{"piece":"boulder","x":-15.40738,"z":5.577366,"turn":3.192814,"scale":1.1597,"seed":3589891,"detail":0},
{"piece":"bracken","x":-3.748477,"z":-9.870344,"turn":2.508686,"scale":1.588232,"seed":5341094,"detail":0},
{"piece":"bracken","x":-0.297092,"z":12.695545,"turn":5.342953,"scale":1.930943,"seed":2929133,"detail":0},
{"piece":"sapling","x":-8.045462,"z":14.221463,"turn":4.432198,"scale":1.658755,"seed":1898332,"detail":0},
{"piece":"fern","x":13.722056,"z":-8.616521,"turn":3.115483,"scale":1.074025,"seed":2833883,"detail":0},
{"piece":"bracken","x":9.230643,"z":-8.677112,"turn":3.382902,"scale":1.105095,"seed":7205346,"detail":0},
{"piece":"bracken","x":-9.192146,"z":-18.269763,"turn":2.265059,"scale":1.173776,"seed":5993755,"detail":0},
{"piece":"rush","x":16.958734,"z":8.70106,"turn":3.92015,"scale":2.227285,"seed":5273004,"detail":0},
{"piece":"fern","x":9.825041,"z":2.552208,"turn":0.137833,"scale":2.110703,"seed":932615,"detail":0},
{"piece":"berry","x":16.138209,"z":0.910459,"turn":0.542793,"scale":1.397787,"seed":323524,"detail":0},
{"piece":"berry","x":4.795301,"z":15.72208,"turn":3.901622,"scale":1.147139,"seed":5469337,"detail":0},
{"piece":"velvet","x":0.723686,"z":15.889403,"turn":2.671418,"scale":1.466745,"seed":2157191,"detail":0},
{"piece":"fern","x":12.326534,"z":18.544073,"turn":0.840812,"scale":1.267434,"seed":2312616,"detail":0},
{"piece":"berry","x":14.708515,"z":7.325441,"turn":0.334677,"scale":1.694309,"seed":8415075,"detail":0},
{"piece":"shield","x":-5.418151,"z":-7.467149,"turn":5.577244,"scale":1.33398,"seed":4451868,"detail":1},
{"piece":"velvet","x":-5.453947,"z":-2.595749,"turn":4.739241,"scale":2.212156,"seed":4354453,"detail":1},
{"piece":"grass","x":13.42907,"z":9.447698,"turn":0.186723,"scale":1.734158,"seed":8972589,"detail":0},
{"piece":"boulder","x":-18.628421,"z":6.313651,"turn":6.210137,"scale":1.380683,"seed":1986657,"detail":0},
{"piece":"fern","x":12.657851,"z":16.316049,"turn":2.671196,"scale":1.586531,"seed":1367151,"detail":0},
{"piece":"bracken","x":-9.295088,"z":18.089942,"turn":3.166499,"scale":1.8881,"seed":6428027,"detail":0},
{"piece":"fern","x":-18.144921,"z":-4.36014,"turn":4.337709,"scale":1.40203,"seed":6523361,"detail":0},
{"piece":"sapling","x":-4.515387,"z":-6.78139,"turn":0.654088,"scale":1.448688,"seed":4300662,"detail":1},
{"piece":"velvet","x":8.416794,"z":-6.761976,"turn":3.000412,"scale":1.271104,"seed":566930,"detail":0},
{"piece":"velvet","x":-3.743663,"z":-9.448973,"turn":2.437728,"scale":1.343787,"seed":849889,"detail":0},
{"piece":"grass","x":3.749732,"z":6.841544,"turn":6.136311,"scale":1.357518,"seed":6102812,"detail":1},
{"piece":"bracken","x":11.28384,"z":10.076272,"turn":2.119412,"scale":1.593591,"seed":5693888,"detail":0},
{"piece":"berry","x":5.540538,"z":-10.709877,"turn":6.269857,"scale":1.404051,"seed":1340792,"detail":0},
{"piece":"fern","x":15.865767,"z":12.576009,"turn":1.475587,"scale":1.22147,"seed":7385861,"detail":0},
{"piece":"velvet","x":11.878757,"z":-12.522528,"turn":1.03263,"scale":1.600718,"seed":4842746,"detail":0},
{"piece":"fern","x":-0.891709,"z":6.02541,"turn":4.99546,"scale":1.125799,"seed":6089400,"detail":1},
{"piece":"fern","x":-15.607962,"z":5.24239,"turn":1.464621,"scale":1.826368,"seed":7467937,"detail":0},
{"piece":"bracken","x":11.77443,"z":3.6292,"turn":4.735068,"scale":2.162896,"seed":955128,"detail":0},
{"piece":"fern","x":7.763322,"z":-0.380081,"turn":2.827669,"scale":1.839774,"seed":4538582,"detail":1},
{"piece":"bracken","x":-5.284081,"z":13.807998,"turn":1.101433,"scale":2.095546,"seed":3102407,"detail":0},
{"piece":"shield","x":7.361979,"z":9.988657,"turn":3.758485,"scale":1.697531,"seed":6891877,"detail":0},
{"piece":"grass","x":14.657861,"z":-8.091767,"turn":3.311913,"scale":1.614188,"seed":3976150,"detail":0},
{"piece":"sapling","x":6.43018,"z":18.974151,"turn":6.278985,"scale":1.6202,"seed":8006957,"detail":0},
{"piece":"sapling","x":-12.196327,"z":-1.327046,"turn":0.013651,"scale":0.967837,"seed":7108171,"detail":0},
{"piece":"boulder","x":11.584623,"z":10.001879,"turn":4.518581,"scale":2.042382,"seed":198682,"detail":0},
{"piece":"shield","x":-10.718508,"z":-3.971874,"turn":2.221091,"scale":1.610942,"seed":2459952,"detail":0},
{"piece":"boulder","x":-4.679614,"z":14.492334,"turn":5.179137,"scale":2.031996,"seed":2353934,"detail":0},
{"piece":"shield","x":16.781993,"z":-12.941091,"turn":5.248434,"scale":1.779597,"seed":2222775,"detail":0},
{"piece":"sapling","x":-11.399508,"z":-15.440232,"turn":4.973986,"scale":2.022688,"seed":17319,"detail":0},
{"piece":"shield","x":-10.254154,"z":10.694826,"turn":1.250969,"scale":2.19427,"seed":7100383,"detail":0},
{"piece":"velvet","x":12.338883,"z":-9.142571,"turn":2.925754,"scale":1.150143,"seed":5632916,"detail":0},
{"piece":"sapling","x":-8.545238,"z":-8.54241,"turn":4.748115,"scale":2.146679,"seed":6897889,"detail":0},
{"piece":"bracken","x":-0.688099,"z":17.147303,"turn":1.434882,"scale":1.419062,"seed":5724449,"detail":0},
{"piece":"rush","x":-5.425235,"z":-14.202847,"turn":5.027885,"scale":1.559877,"seed":1764433,"detail":0},
{"piece":"boulder","x":6.696094,"z":-2.721323,"turn":1.036379,"scale":1.040059,"seed":590163,"detail":0},
{"piece":"grass","x":15.498926,"z":15.776526,"turn":0.152196,"scale":1.741955,"seed":3748908,"detail":0},
{"piece":"grass","x":18.519869,"z":-18.014919,"turn":3.929822,"scale":1.957386,"seed":959315,"detail":0},
{"piece":"berry","x":3.144574,"z":10.678325,"turn":2.850704,"scale":0.959405,"seed":3808120,"detail":0},
{"piece":"grass","x":3.452877,"z":16.140368,"turn":0.277243,"scale":1.824052,"seed":2189444,"detail":0},
{"piece":"boulder","x":-7.47066,"z":2.494177,"turn":0.578544,"scale":1.179326,"seed":4174324,"detail":0},
{"piece":"shield","x":0.908006,"z":9.753607,"turn":1.988045,"scale":1.831509,"seed":407757,"detail":1},
{"piece":"bracken","x":16.518886,"z":0.67118,"turn":6.126242,"scale":1.013783,"seed":4030892,"detail":0},
{"piece":"velvet","x":5.825499,"z":2.942365,"turn":0.644306,"scale":1.224237,"seed":8273686,"detail":1},
{"piece":"bracken","x":-4.205634,"z":-16.950329,"turn":0.820936,"scale":1.793113,"seed":2648031,"detail":0},
{"piece":"velvet","x":-9.551691,"z":-10.968988,"turn":2.398138,"scale":2.217343,"seed":2689925,"detail":0},
{"piece":"rush","x":-12.657321,"z":-7.829921,"turn":0.448843,"scale":1.040742,"seed":5421004,"detail":0},
{"piece":"grass","x":2.32834,"z":7.707035,"turn":2.203677,"scale":1.502787,"seed":4957896,"detail":1},
{"piece":"shield","x":-11.087887,"z":-2.835897,"turn":4.188222,"scale":1.772496,"seed":3077367,"detail":0},
{"piece":"shield","x":-16.561371,"z":12.337612,"turn":4.57706,"scale":1.42137,"seed":6940351,"detail":0},
{"piece":"boulder","x":-6.311311,"z":-4.478571,"turn":4.1765,"scale":1.665349,"seed":2214787,"detail":0},
{"piece":"sapling","x":-9.820982,"z":17.699927,"turn":0.266501,"scale":2.27761,"seed":2292070,"detail":0},
{"piece":"grass","x":10.350641,"z":-14.377434,"turn":0.086116,"scale":0.942272,"seed":898092,"detail":0},
{"piece":"shield","x":-8.408977,"z":-1.986923,"turn":0.915167,"scale":1.019369,"seed":2873044,"detail":1},
{"piece":"bracken","x":4.494521,"z":9.769185,"turn":4.055022,"scale":1.90824,"seed":7659352,"detail":0},
{"piece":"rush","x":-12.375955,"z":-18.822165,"turn":0.426104,"scale":1.763434,"seed":5980880,"detail":0},
{"piece":"shield","x":-15.713149,"z":-13.164467,"turn":4.812961,"scale":2.172628,"seed":1171619,"detail":0},
{"piece":"rush","x":-18.043079,"z":3.923003,"turn":2.165822,"scale":1.096759,"seed":2886535,"detail":0},
{"piece":"velvet","x":15.961671,"z":6.682625,"turn":0.901225,"scale":1.314131,"seed":6488873,"detail":0},
{"piece":"velvet","x":-4.499513,"z":10.028582,"turn":5.970836,"scale":1.779785,"seed":7873594,"detail":0},
{"piece":"berry","x":11.85953,"z":-4.612084,"turn":1.608862,"scale":2.276071,"seed":704852,"detail":0},
{"piece":"bracken","x":9.770059,"z":-1.132078,"turn":1.575719,"scale":2.004542,"seed":1272537,"detail":1},
{"piece":"shield","x":2.914082,"z":-12.243154,"turn":1.882622,"scale":2.177339,"seed":7924447,"detail":0},
{"piece":"fern","x":15.987379,"z":-2.424725,"turn":1.472864,"scale":1.17777,"seed":6742091,"detail":0},
{"piece":"rush","x":14.02721,"z":-16.682374,"turn":4.272625,"scale":1.544683,"seed":2345027,"detail":0},
{"piece":"grass","x":5.455565,"z":7.724104,"turn":3.580033,"scale":2.197879,"seed":5175359,"detail":1},
{"piece":"fern","x":-2.283101,"z":-11.896449,"turn":0.495699,"scale":1.110358,"seed":528176,"detail":0},
{"piece":"rush","x":-13.894764,"z":17.989831,"turn":5.443649,"scale":1.5839,"seed":6100670,"detail":0},
{"piece":"boulder","x":-3.891051,"z":-6.344624,"turn":5.108059,"scale":1.459582,"seed":5402038,"detail":0},
{"piece":"berry","x":8.342001,"z":-0.589583,"turn":3.802837,"scale":1.362503,"seed":8189279,"detail":1},
{"piece":"berry","x":18.550198,"z":-18.066389,"turn":5.556791,"scale":1.437227,"seed":8070840,"detail":0},
{"piece":"fern","x":-2.33814,"z":9.579201,"turn":5.498084,"scale":1.676494,"seed":6191061,"detail":1},
{"piece":"velvet","x":1.947042,"z":-17.720339,"turn":2.605291,"scale":1.427697,"seed":3433079,"detail":0},
{"piece":"grass","x":0.143303,"z":-17.525511,"turn":2.663282,"scale":1.067597,"seed":7642672,"detail":0},
{"piece":"bracken","x":11.308262,"z":-4.60433,"turn":5.576702,"scale":1.284393,"seed":5986474,"detail":0},
{"piece":"velvet","x":18.845663,"z":-6.206814,"turn":5.956247,"scale":1.633479,"seed":1878998,"detail":0},
{"piece":"fern","x":-17.239422,"z":10.878925,"turn":1.577917,"scale":1.658496,"seed":1212997,"detail":0},
{"piece":"shield","x":-16.679976,"z":0.466277,"turn":3.615763,"scale":1.970912,"seed":163810,"detail":0},
{"piece":"velvet","x":-13.657621,"z":14.074651,"turn":5.758411,"scale":1.921531,"seed":7903909,"detail":0},
{"piece":"velvet","x":-10.62558,"z":14.038741,"turn":0.789492,"scale":1.921674,"seed":4979117,"detail":0},
{"piece":"berry","x":-4.321966,"z":-18.983845,"turn":3.463816,"scale":0.987625,"seed":4137135,"detail":0},
{"piece":"rush","x":-18.70976,"z":-5.861391,"turn":3.146981,"scale":1.298524,"seed":8370127,"detail":0},
{"piece":"sapling","x":17.91956,"z":-3.11828,"turn":4.445525,"scale":1.021087,"seed":11207,"detail":0},
{"piece":"sapling","x":-6.252993,"z":-9.918141,"turn":2.815911,"scale":1.410983,"seed":1783819,"detail":0},
{"piece":"boulder","x":7.449406,"z":-4.418734,"turn":1.906511,"scale":2.153953,"seed":3595581,"detail":0},
{"piece":"sapling","x":-11.029131,"z":-2.51349,"turn":1.916989,"scale":1.350989,"seed":3701848,"detail":0},
{"piece":"velvet","x":1.592299,"z":9.962184,"turn":4.661913,"scale":2.025889,"seed":8429268,"detail":0},
{"piece":"grass","x":11.123064,"z":-14.709416,"turn":0.900007,"scale":2.194895,"seed":1795429,"detail":0},
{"piece":"grass","x":-4.493406,"z":7.83052,"turn":4.008661,"scale":1.824252,"seed":6331140,"detail":1},
{"piece":"shield","x":7.244693,"z":-9.221128,"turn":2.19668,"scale":2.096715,"seed":3715712,"detail":0},
{"piece":"fern","x":-16.928322,"z":-0.520279,"turn":4.021146,"scale":2.231268,"seed":4036702,"detail":0},
{"piece":"grass","x":4.980246,"z":6.463998,"turn":1.059149,"scale":1.08554,"seed":7679264,"detail":1},
{"piece":"boulder","x":14.397736,"z":10.201316,"turn":1.142984,"scale":1.952294,"seed":7272370,"detail":0},
{"piece":"rush","x":17.046895,"z":-2.39843,"turn":4.09976,"scale":2.244984,"seed":7946942,"detail":0},
{"piece":"grass","x":-0.605288,"z":-11.174219,"turn":2.826188,"scale":1.207091,"seed":5901901,"detail":0},
{"piece":"grass","x":-6.560679,"z":-11.700596,"turn":0.543063,"scale":1.970679,"seed":7290935,"detail":0},
{"piece":"rush","x":0.626773,"z":-10.256102,"turn":2.330154,"scale":1.091743,"seed":6050903,"detail":0},
{"piece":"berry","x":16.017995,"z":-18.269799,"turn":3.328438,"scale":1.568161,"seed":1708087,"detail":0},
{"piece":"fern","x":-16.956587,"z":-15.609132,"turn":4.977162,"scale":1.088993,"seed":4440666,"detail":0},
{"piece":"rush","x":-18.904544,"z":12.954598,"turn":5.819083,"scale":1.401182,"seed":946305,"detail":0},
{"piece":"rush","x":3.620323,"z":-12.870792,"turn":3.589673,"scale":1.960249,"seed":7921757,"detail":0},
{"piece":"grass","x":-8.706962,"z":1.071492,"turn":5.671924,"scale":1.004963,"seed":8328758,"detail":1},
{"piece":"boulder","x":-2.24944,"z":-12.117966,"turn":1.84963,"scale":1.415249,"seed":1589734,"detail":0},
{"piece":"boulder","x":-5.378736,"z":-0.21959,"turn":1.639025,"scale":1.362057,"seed":7061474,"detail":0},
{"piece":"bracken","x":-13.253595,"z":9.105839,"turn":1.471299,"scale":1.304782,"seed":371122,"detail":0},
{"piece":"shield","x":3.158522,"z":11.966322,"turn":3.641717,"scale":1.228828,"seed":1013477,"detail":0},
{"piece":"rush","x":9.519733,"z":-7.195276,"turn":5.104476,"scale":1.580108,"seed":6976737,"detail":0},
{"piece":"fern","x":-10.013141,"z":-0.181052,"turn":2.940393,"scale":1.791497,"seed":6300630,"detail":0},
{"piece":"boulder","x":5.982852,"z":-14.692129,"turn":4.703085,"scale":1.991776,"seed":5396563,"detail":0},
{"piece":"berry","x":-6.416216,"z":6.034592,"turn":4.721368,"scale":1.182885,"seed":7590353,"detail":1},
{"piece":"sapling","x":5.821821,"z":17.000831,"turn":2.71932,"scale":2.009388,"seed":6413726,"detail":0},
{"piece":"rush","x":18.645078,"z":4.541666,"turn":0.635703,"scale":1.365787,"seed":7351521,"detail":0},
{"piece":"velvet","x":-14.043891,"z":-17.969894,"turn":1.4539,"scale":1.175782,"seed":531214,"detail":0},
{"piece":"berry","x":5.575161,"z":15.041357,"turn":2.15106,"scale":1.523713,"seed":6964303,"detail":0},
{"piece":"bracken","x":6.69267,"z":-1.575354,"turn":5.301331,"scale":1.288995,"seed":493530,"detail":1},
{"piece":"boulder","x":0.507427,"z":15.721655,"turn":1.731203,"scale":1.609871,"seed":3224355,"detail":0},
{"piece":"sapling","x":7.500698,"z":11.093393,"turn":1.130263,"scale":1.741214,"seed":6165386,"detail":0},
{"piece":"grass","x":4.107575,"z":13.880587,"turn":0.736565,"scale":1.164691,"seed":4017088,"detail":0},
{"piece":"bracken","x":6.750413,"z":-14.694578,"turn":3.26715,"scale":1.436375,"seed":6121625,"detail":0},
{"piece":"berry","x":12.857624,"z":9.560472,"turn":5.406543,"scale":1.810374,"seed":1082003,"detail":0},
{"piece":"shield","x":-15.073185,"z":0.953288,"turn":4.171368,"scale":1.841737,"seed":2725783,"detail":0},
{"piece":"sapling","x":-6.76512,"z":17.200484,"turn":0.215882,"scale":2.278339,"seed":7634791,"detail":0},
{"piece":"fern","x":18.673063,"z":12.263492,"turn":5.168666,"scale":1.622447,"seed":3162048,"detail":0},
{"piece":"velvet","x":1.949108,"z":18.361653,"turn":3.225055,"scale":1.875903,"seed":1533600,"detail":0},
{"piece":"grass","x":-7.772984,"z":-11.024776,"turn":1.808277,"scale":1.503511,"seed":6477386,"detail":0},
{"piece":"sapling","x":-14.539914,"z":-1.049481,"turn":1.499807,"scale":1.3484,"seed":6300832,"detail":0},
{"piece":"berry","x":-8.073679,"z":-8.237789,"turn":2.88188,"scale":1.035704,"seed":6066709,"detail":0},
{"piece":"velvet","x":18.813824,"z":-10.124721,"turn":3.512831,"scale":1.486412,"seed":2017729,"detail":0},
{"piece":"bracken","x":2.949202,"z":-7.845128,"turn":4.651547,"scale":2.091839,"seed":7088777,"detail":1},
{"piece":"bracken","x":-17.859529,"z":7.15719,"turn":0.446854,"scale":0.998774,"seed":7151713,"detail":0},
{"piece":"shield","x":8.432157,"z":-7.711752,"turn":1.463616,"scale":1.765286,"seed":5294314,"detail":0},
{"piece":"shield","x":-11.351505,"z":-6.036971,"turn":6.151829,"scale":1.036656,"seed":762410,"detail":0},
{"piece":"shield","x":12.526965,"z":-10.443088,"turn":3.774567,"scale":1.235974,"seed":8489622,"detail":0},
{"piece":"berry","x":6.391956,"z":5.66391,"turn":6.282652,"scale":1.745018,"seed":7725466,"detail":1},
{"piece":"sapling","x":-16.008756,"z":1.15089,"turn":5.843912,"scale":1.410079,"seed":318754,"detail":0},
{"piece":"grass","x":15.878994,"z":9.372493,"turn":2.035129,"scale":1.666522,"seed":1197679,"detail":0},
{"piece":"sapling","x":3.016129,"z":7.58625,"turn":4.435228,"scale":1.231069,"seed":3566648,"detail":1},
{"piece":"bracken","x":4.160558,"z":5.727998,"turn":1.02014,"scale":2.085244,"seed":5389208,"detail":1},
{"piece":"rush","x":10.471247,"z":-14.840996,"turn":1.05794,"scale":1.490667,"seed":4113411,"detail":0},
{"piece":"sapling","x":1.599672,"z":14.755304,"turn":2.83661,"scale":1.705661,"seed":1738225,"detail":0},
{"piece":"rush","x":13.326739,"z":-18.556979,"turn":2.174131,"scale":2.003973,"seed":5380915,"detail":0},
{"piece":"sapling","x":-14.7591,"z":14.236479,"turn":4.354759,"scale":2.149162,"seed":5460918,"detail":0},
{"piece":"boulder","x":-18.016106,"z":-1.752091,"turn":1.226932,"scale":1.836342,"seed":983910,"detail":0},
{"piece":"shield","x":-14.508501,"z":3.036853,"turn":2.171595,"scale":1.851066,"seed":7281213,"detail":0},
{"piece":"shield","x":11.083992,"z":2.589342,"turn":4.466585,"scale":2.129248,"seed":8431019,"detail":0},
{"piece":"fern","x":14.935918,"z":-17.18444,"turn":6.097259,"scale":1.745097,"seed":2471132,"detail":0},
{"piece":"shield","x":-14.394059,"z":-8.891631,"turn":4.480173,"scale":1.074162,"seed":1424130,"detail":0},
{"piece":"fern","x":2.503241,"z":9.621088,"turn":2.929792,"scale":1.696023,"seed":2079239,"detail":1},
{"piece":"berry","x":4.390294,"z":5.748343,"turn":3.163486,"scale":1.384664,"seed":8708111,"detail":1},
{"piece":"sapling","x":-10.084057,"z":-3.239944,"turn":3.964876,"scale":2.060786,"seed":4645828,"detail":0},
{"piece":"berry","x":16.752515,"z":8.892887,"turn":0.66309,"scale":1.41815,"seed":6003881,"detail":0},
{"piece":"velvet","x":11.531545,"z":16.611508,"turn":2.157103,"scale":1.156155,"seed":8638496,"detail":0},
{"piece":"grass","x":12.314563,"z":6.842512,"turn":4.894832,"scale":2.051541,"seed":7932812,"detail":0},
{"piece":"bracken","x":7.280011,"z":3.735087,"turn":3.738121,"scale":1.04778,"seed":6925939,"detail":1},
{"piece":"boulder","x":-6.25954,"z":-1.839174,"turn":1.858816,"scale":0.962347,"seed":428021,"detail":0},
{"piece":"berry","x":-14.917605,"z":17.164551,"turn":0.49318,"scale":2.157567,"seed":8583412,"detail":0},
{"piece":"shield","x":-14.521482,"z":12.824098,"turn":0.309809,"scale":1.892288,"seed":5369587,"detail":0},
{"piece":"rush","x":16.826875,"z":-18.802559,"turn":0.18665,"scale":1.391397,"seed":6367110,"detail":0},
{"piece":"shield","x":-6.577181,"z":-8.020703,"turn":5.324789,"scale":1.571231,"seed":8416958,"detail":0},
{"piece":"boulder","x":0.717772,"z":-15.370841,"turn":4.379296,"scale":1.308641,"seed":1141534,"detail":0},
{"piece":"boulder","x":16.652618,"z":12.529828,"turn":5.545644,"scale":1.542364,"seed":4434170,"detail":0},
{"piece":"boulder","x":13.329209,"z":-0.716412,"turn":2.651735,"scale":2.031966,"seed":6999557,"detail":0},
{"piece":"grass","x":-15.826023,"z":0.202513,"turn":4.009728,"scale":2.141484,"seed":4696060,"detail":0},
{"piece":"shield","x":-11.834597,"z":-1.69709,"turn":3.143782,"scale":1.814566,"seed":3552882,"detail":0},
{"piece":"grass","x":-14.319413,"z":17.662423,"turn":2.113841,"scale":2.201254,"seed":5915591,"detail":0},
{"piece":"boulder","x":6.341479,"z":-3.369152,"turn":2.424714,"scale":1.575768,"seed":1970302,"detail":0},
{"piece":"boulder","x":-17.698178,"z":4.631777,"turn":5.304714,"scale":2.188573,"seed":1506320,"detail":0},
{"piece":"boulder","x":3.959,"z":-9.508382,"turn":0.720325,"scale":1.415645,"seed":8631799,"detail":0},
{"piece":"rush","x":15.48631,"z":-17.92986,"turn":2.817378,"scale":1.546731,"seed":3827519,"detail":0},
{"piece":"boulder","x":-2.030378,"z":7.126437,"turn":2.41602,"scale":2.064653,"seed":2947099,"detail":0},
{"piece":"velvet","x":14.016913,"z":7.858428,"turn":1.697648,"scale":1.309855,"seed":5785632,"detail":0},
{"piece":"rush","x":18.656005,"z":-15.130351,"turn":5.554032,"scale":1.323453,"seed":5830107,"detail":0},
{"piece":"grass","x":-15.676738,"z":-16.709196,"turn":5.558904,"scale":1.469335,"seed":321248,"detail":0},
{"piece":"boulder","x":14.600098,"z":-6.192873,"turn":5.657384,"scale":2.274303,"seed":8876495,"detail":0},
{"piece":"velvet","x":-18.404196,"z":-5.797523,"turn":0.884491,"scale":1.009561,"seed":4319643,"detail":0},
{"piece":"rush","x":-18.218014,"z":11.513811,"turn":3.043391,"scale":1.936759,"seed":3781714,"detail":0},
{"piece":"boulder","x":1.641362,"z":15.700869,"turn":4.991462,"scale":1.520718,"seed":6403526,"detail":0},
{"piece":"sapling","x":-1.921123,"z":-5.646201,"turn":4.536581,"scale":1.27124,"seed":923327,"detail":1},
{"piece":"berry","x":4.333411,"z":12.228485,"turn":1.846623,"scale":2.253177,"seed":3493032,"detail":0},
{"piece":"rush","x":6.659761,"z":-6.317448,"turn":0.914104,"scale":1.110216,"seed":1209696,"detail":1},
{"piece":"grass","x":-4.831176,"z":-16.180229,"turn":6.262586,"scale":1.751935,"seed":3093472,"detail":0},
{"piece":"grass","x":-13.407007,"z":-7.171163,"turn":0.58217,"scale":1.922999,"seed":4870157,"detail":0},
{"piece":"berry","x":-11.44439,"z":1.376386,"turn":3.534411,"scale":1.032549,"seed":3442573,"detail":0},
{"piece":"velvet","x":-3.257332,"z":-6.800016,"turn":3.310694,"scale":1.425332,"seed":2563685,"detail":1},
{"piece":"velvet","x":-6.833848,"z":5.831934,"turn":3.342013,"scale":1.945426,"seed":2118557,"detail":1},
{"piece":"bracken","x":5.95962,"z":8.531777,"turn":5.471038,"scale":1.709548,"seed":2714721,"detail":0},
{"piece":"fern","x":-2.880554,"z":13.075024,"turn":5.373886,"scale":2.252857,"seed":3901234,"detail":0},
{"piece":"fern","x":17.538598,"z":-3.605125,"turn":4.39485,"scale":1.83969,"seed":3949540,"detail":0},
{"piece":"bracken","x":7.011459,"z":3.650935,"turn":4.558097,"scale":2.274059,"seed":947322,"detail":1},
{"piece":"boulder","x":17.558331,"z":0.695787,"turn":3.852749,"scale":1.01085,"seed":4138279,"detail":0},
{"piece":"berry","x":-12.634943,"z":-6.849685,"turn":2.159845,"scale":0.958823,"seed":6432818,"detail":0},
{"piece":"shield","x":-12.652917,"z":-5.483947,"turn":5.466789,"scale":2.177924,"seed":4786045,"detail":0},
{"piece":"sapling","x":-11.038379,"z":16.804898,"turn":4.142062,"scale":1.685336,"seed":7821698,"detail":0},
{"piece":"berry","x":-3.544402,"z":10.154628,"turn":3.595415,"scale":1.174875,"seed":2264894,"detail":0},
{"piece":"bracken","x":-9.760631,"z":-14.555284,"turn":2.176303,"scale":1.838976,"seed":5637738,"detail":0},
{"piece":"berry","x":17.351509,"z":1.148568,"turn":2.320601,"scale":1.271279,"seed":2568660,"detail":0},
{"piece":"shield","x":10.125446,"z":-1.376737,"turn":2.412191,"scale":1.463787,"seed":498166,"detail":0},
{"piece":"berry","x":-6.827574,"z":-17.937951,"turn":6.20795,"scale":1.301394,"seed":5720339,"detail":0},
{"piece":"rush","x":-5.356685,"z":1.671047,"turn":5.210128,"scale":1.831252,"seed":3299647,"detail":1},
{"piece":"fern","x":8.888755,"z":-4.520898,"turn":4.260447,"scale":1.541761,"seed":8597066,"detail":1},
{"piece":"berry","x":9.687047,"z":1.871507,"turn":4.239833,"scale":1.736804,"seed":8709017,"detail":1},
{"piece":"bracken","x":-18.371419,"z":-8.169527,"turn":0.968137,"scale":1.130513,"seed":6314274,"detail":0},
{"piece":"fern","x":6.538988,"z":-3.518143,"turn":0.240883,"scale":2.055171,"seed":8302160,"detail":1},
{"piece":"velvet","x":-6.407408,"z":9.994138,"turn":1.577747,"scale":1.119313,"seed":1226971,"detail":0},
{"piece":"sapling","x":15.592592,"z":14.591281,"turn":1.343726,"scale":1.497331,"seed":7935960,"detail":0},
{"piece":"velvet","x":2.374439,"z":10.447094,"turn":1.15925,"scale":1.189716,"seed":7150002,"detail":0},
{"piece":"shield","x":12.059586,"z":18.406864,"turn":0.469763,"scale":1.596986,"seed":4942609,"detail":0},
{"piece":"shield","x":-2.144645,"z":-15.591272,"turn":1.051371,"scale":1.703776,"seed":5824823,"detail":0},
{"piece":"rush","x":-12.637955,"z":-2.538515,"turn":5.708769,"scale":1.628922,"seed":6065583,"detail":0},
{"piece":"sapling","x":9.708672,"z":-6.76509,"turn":2.256385,"scale":1.711114,"seed":3206801,"detail":0},
{"piece":"berry","x":-13.434377,"z":-4.628098,"turn":2.151393,"scale":1.953209,"seed":6775364,"detail":0},
{"piece":"sapling","x":-15.308548,"z":10.995777,"turn":2.293122,"scale":1.299304,"seed":1736255,"detail":0},
{"piece":"boulder","x":-3.494618,"z":-6.250989,"turn":1.953021,"scale":1.827194,"seed":1595307,"detail":0},
{"piece":"rush","x":14.117081,"z":14.468559,"turn":0.65125,"scale":1.424007,"seed":2913345,"detail":0},
{"piece":"fern","x":-12.9821,"z":-4.674188,"turn":1.266631,"scale":2.117685,"seed":6872717,"detail":0},
{"piece":"berry","x":12.574011,"z":2.513412,"turn":0.90648,"scale":1.771421,"seed":6529279,"detail":0},
{"piece":"bracken","x":-8.255092,"z":13.387751,"turn":4.753637,"scale":0.999053,"seed":5219137,"detail":0},
{"piece":"rush","x":18.195512,"z":-7.824363,"turn":6.256005,"scale":1.907012,"seed":7322047,"detail":0},
{"piece":"velvet","x":-9.452624,"z":-1.158849,"turn":3.640863,"scale":2.093515,"seed":1662112,"detail":1},
{"piece":"shield","x":9.100956,"z":-18.727069,"turn":2.613828,"scale":1.353615,"seed":412235,"detail":0},
{"piece":"boulder","x":-16.213701,"z":0.055153,"turn":4.44691,"scale":1.140773,"seed":6430888,"detail":0},
{"piece":"sapling","x":-7.610641,"z":-2.608936,"turn":0.017766,"scale":1.360843,"seed":5433300,"detail":1},
{"piece":"rush","x":-9.36472,"z":4.126921,"turn":5.284543,"scale":2.117395,"seed":1230220,"detail":0},
{"piece":"boulder","x":-9.122066,"z":-9.399431,"turn":2.662034,"scale":2.090719,"seed":3570586,"detail":0},
{"piece":"grass","x":-9.860629,"z":-4.816409,"turn":4.441587,"scale":1.569623,"seed":5603484,"detail":0},
{"piece":"fern","x":5.478149,"z":-8.933824,"turn":1.124745,"scale":1.331373,"seed":4709992,"detail":0},
{"piece":"grass","x":-8.185207,"z":11.507831,"turn":3.453559,"scale":2.251802,"seed":2171664,"detail":0},
{"piece":"grass","x":15.236537,"z":18.081866,"turn":3.071153,"scale":1.556037,"seed":3125543,"detail":0},
{"piece":"berry","x":-8.097001,"z":-16.079053,"turn":2.92419,"scale":1.46834,"seed":5865671,"detail":0},
{"piece":"velvet","x":-5.604778,"z":14.431382,"turn":2.591063,"scale":1.900917,"seed":2006195,"detail":0},
{"piece":"boulder","x":3.905995,"z":10.5299,"turn":2.716509,"scale":1.357727,"seed":6936079,"detail":0},
{"piece":"boulder","x":-4.915279,"z":-8.463054,"turn":2.89266,"scale":1.845409,"seed":6780151,"detail":0},
{"piece":"shield","x":9.332927,"z":-17.615468,"turn":3.203301,"scale":1.158132,"seed":4450746,"detail":0},
{"piece":"berry","x":3.764336,"z":-9.216742,"turn":4.026826,"scale":1.319129,"seed":6981422,"detail":1},
{"piece":"velvet","x":10.430182,"z":9.704978,"turn":1.7962,"scale":1.6245,"seed":7256850,"detail":0},
{"piece":"velvet","x":-4.593375,"z":-9.710927,"turn":4.742989,"scale":1.276116,"seed":322713,"detail":0},
{"piece":"rush","x":-2.031133,"z":9.358985,"turn":0.980225,"scale":1.39475,"seed":2765878,"detail":1},
{"piece":"shield","x":-17.486461,"z":17.186509,"turn":3.173546,"scale":1.92534,"seed":7961634,"detail":0},
{"piece":"boulder","x":12.814036,"z":-4.204025,"turn":3.656821,"scale":1.40921,"seed":7587059,"detail":0},
{"piece":"sapling","x":-14.067955,"z":-8.940424,"turn":5.703189,"scale":1.434653,"seed":1761416,"detail":0},
{"piece":"bracken","x":4.953554,"z":-9.709086,"turn":1.649295,"scale":1.060375,"seed":6803504,"detail":0},
{"piece":"berry","x":18.949582,"z":-15.656111,"turn":3.81232,"scale":2.256812,"seed":5430962,"detail":0},
{"piece":"sapling","x":11.711693,"z":-13.533272,"turn":0.754434,"scale":1.634269,"seed":405472,"detail":0},
{"piece":"shield","x":-11.77758,"z":6.725115,"turn":1.069108,"scale":1.866692,"seed":6908797,"detail":0},
{"piece":"fern","x":-15.199863,"z":-13.729072,"turn":4.494949,"scale":1.279743,"seed":5103614,"detail":0},
{"piece":"shield","x":13.432392,"z":16.664548,"turn":5.124178,"scale":2.187451,"seed":2505952,"detail":0},
{"piece":"berry","x":16.110791,"z":-0.217529,"turn":5.313193,"scale":1.039765,"seed":4612597,"detail":0},
{"piece":"boulder","x":1.59885,"z":7.91662,"turn":1.359668,"scale":1.658762,"seed":2573174,"detail":0},
{"piece":"berry","x":16.918751,"z":2.657159,"turn":3.476485,"scale":1.413779,"seed":5124182,"detail":0},
{"piece":"bracken","x":1.638678,"z":-9.702546,"turn":5.889247,"scale":1.161996,"seed":5666471,"detail":1},
{"piece":"bracken","x":-8.771142,"z":-4.078509,"turn":6.011702,"scale":1.974272,"seed":8941864,"detail":1},
{"piece":"boulder","x":6.022123,"z":3.074019,"turn":0.568405,"scale":2.190711,"seed":2571158,"detail":0},
{"piece":"boulder","x":-5.613913,"z":4.831827,"turn":3.29383,"scale":1.244885,"seed":6201536,"detail":0},
{"piece":"grass","x":10.205946,"z":-12.445133,"turn":2.715289,"scale":1.990775,"seed":4329456,"detail":0},
{"piece":"shield","x":-9.38826,"z":11.30282,"turn":1.46927,"scale":2.194036,"seed":8491438,"detail":0},
{"piece":"grass","x":17.435577,"z":4.519076,"turn":4.984477,"scale":1.043397,"seed":2941813,"detail":0},
{"piece":"rush","x":-7.078841,"z":0.050048,"turn":4.461635,"scale":2.085286,"seed":8402263,"detail":1},
{"piece":"boulder","x":-16.587345,"z":-13.582531,"turn":2.558602,"scale":2.156675,"seed":8357851,"detail":0},
{"piece":"berry","x":16.621728,"z":-2.045089,"turn":1.147107,"scale":1.177855,"seed":1862504,"detail":0},
{"piece":"berry","x":-10.939021,"z":6.630227,"turn":2.511572,"scale":2.140776,"seed":4636896,"detail":0},
{"piece":"velvet","x":4.875795,"z":18.199551,"turn":0.840232,"scale":1.506115,"seed":8810662,"detail":0},
{"piece":"velvet","x":16.119431,"z":-14.175536,"turn":4.904774,"scale":1.205918,"seed":8365370,"detail":0},
{"piece":"bracken","x":1.973948,"z":7.808631,"turn":5.673372,"scale":1.947092,"seed":2145957,"detail":1},
{"piece":"fern","x":-12.120351,"z":8.724964,"turn":5.584453,"scale":2.059383,"seed":7873596,"detail":0},
{"piece":"shield","x":4.410748,"z":-6.150445,"turn":5.450351,"scale":1.158457,"seed":7621172,"detail":1},
{"piece":"velvet","x":-3.215559,"z":17.914163,"turn":5.464864,"scale":1.431049,"seed":2212362,"detail":0},
{"piece":"bracken","x":-6.799225,"z":-1.239913,"turn":3.957257,"scale":1.066813,"seed":8826315,"detail":1},
{"piece":"fern","x":8.464745,"z":10.770412,"turn":5.491829,"scale":1.844675,"seed":5905220,"detail":0},
{"piece":"boulder","x":-11.974273,"z":-16.730565,"turn":3.178368,"scale":2.202129,"seed":8138435,"detail":0},
{"piece":"fern","x":8.873955,"z":3.008917,"turn":1.862589,"scale":1.551451,"seed":8333607,"detail":1},
{"piece":"sapling","x":-3.526047,"z":-12.456621,"turn":6.276247,"scale":0.969849,"seed":7932169,"detail":0},
{"piece":"sapling","x":-5.306062,"z":-12.497204,"turn":2.915127,"scale":2.281132,"seed":8746065,"detail":0},
{"piece":"berry","x":-17.677114,"z":18.815035,"turn":0.716414,"scale":1.347379,"seed":6118508,"detail":0},
{"piece":"grass","x":-16.978129,"z":-7.718619,"turn":0.067496,"scale":1.195302,"seed":1344133,"detail":0},
{"piece":"rush","x":-7.442187,"z":-11.967812,"turn":4.955075,"scale":1.888847,"seed":3542551,"detail":0},
{"piece":"boulder","x":-13.861059,"z":-3.359273,"turn":5.05529,"scale":2.209692,"seed":7053157,"detail":0},
{"piece":"boulder","x":-15.251257,"z":9.648608,"turn":0.639557,"scale":1.786527,"seed":2052096,"detail":0},
{"piece":"boulder","x":-16.392416,"z":-17.385609,"turn":1.3255,"scale":1.1805,"seed":6884903,"detail":0},
{"piece":"shield","x":-11.102265,"z":-17.100214,"turn":1.777507,"scale":1.657373,"seed":7922715,"detail":0},
{"piece":"sapling","x":18.585147,"z":0.655448,"turn":5.011769,"scale":1.213901,"seed":3113102,"detail":0},
{"piece":"grass","x":12.736703,"z":0.611267,"turn":2.998227,"scale":1.1919,"seed":956570,"detail":0},
{"piece":"berry","x":-8.216144,"z":-18.512788,"turn":0.361615,"scale":1.568826,"seed":8882717,"detail":0},
{"piece":"shield","x":-5.590339,"z":-1.903058,"turn":2.077012,"scale":0.984788,"seed":7767208,"detail":1},
{"piece":"boulder","x":-7.976844,"z":-16.60527,"turn":3.902341,"scale":2.004156,"seed":5465465,"detail":0},
{"piece":"velvet","x":-11.065639,"z":9.126105,"turn":4.633951,"scale":1.682615,"seed":4733680,"detail":0},
{"piece":"bracken","x":18.270468,"z":-7.724511,"turn":4.737261,"scale":1.01084,"seed":3498717,"detail":0},
{"piece":"fern","x":16.854112,"z":17.385078,"turn":4.455833,"scale":1.270086,"seed":4034182,"detail":0},
{"piece":"berry","x":-1.532669,"z":18.293736,"turn":0.634673,"scale":1.517237,"seed":944627,"detail":0},
{"piece":"berry","x":3.065385,"z":-5.19631,"turn":5.050987,"scale":1.292936,"seed":8031007,"detail":1},
{"piece":"berry","x":5.298723,"z":-4.627483,"turn":1.535782,"scale":1.694861,"seed":2889294,"detail":1},
{"piece":"grass","x":-6.266855,"z":-2.662546,"turn":4.158537,"scale":1.919342,"seed":3257870,"detail":1},
{"piece":"sapling","x":-0.705689,"z":-18.503352,"turn":3.6187,"scale":1.697006,"seed":7163944,"detail":0},
{"piece":"berry","x":-2.193206,"z":-8.216451,"turn":3.115849,"scale":1.28973,"seed":5134054,"detail":1},
{"piece":"berry","x":14.375716,"z":-5.318019,"turn":0.237143,"scale":2.137019,"seed":6119258,"detail":0},
{"piece":"grass","x":-13.696951,"z":-12.70822,"turn":4.001403,"scale":1.788204,"seed":5359839,"detail":0},
{"piece":"rush","x":-15.888995,"z":4.90514,"turn":5.810471,"scale":0.994016,"seed":2491089,"detail":0},
{"piece":"shield","x":-16.987544,"z":17.844678,"turn":3.359495,"scale":2.267138,"seed":3520583,"detail":0},
{"piece":"fern","x":-17.029227,"z":-10.244823,"turn":0.847501,"scale":2.23693,"seed":5618288,"detail":0},
{"piece":"fern","x":-4.695305,"z":10.474015,"turn":4.859048,"scale":1.680508,"seed":7072910,"detail":0},
{"piece":"sapling","x":-15.711631,"z":-4.820323,"turn":5.073254,"scale":1.944674,"seed":84844,"detail":0},
{"piece":"velvet","x":-4.253538,"z":6.038501,"turn":4.492721,"scale":1.822108,"seed":6586863,"detail":1},
{"piece":"shield","x":-8.010498,"z":17.732641,"turn":0.699939,"scale":1.759654,"seed":5317566,"detail":0},
{"piece":"boulder","x":-11.642665,"z":4.570115,"turn":0.34173,"scale":1.475674,"seed":2361760,"detail":0},
{"piece":"boulder","x":-16.58159,"z":14.857939,"turn":0.494745,"scale":1.700735,"seed":2133135,"detail":0},
{"piece":"grass","x":-6.81933,"z":-18.744065,"turn":5.254345,"scale":2.063998,"seed":268307,"detail":0},
{"piece":"sapling","x":6.849016,"z":-15.846109,"turn":5.79756,"scale":1.974643,"seed":155749,"detail":0},
{"piece":"bracken","x":-4.699512,"z":5.692438,"turn":2.24905,"scale":1.439818,"seed":7489781,"detail":1},
{"piece":"berry","x":-5.474396,"z":-15.600287,"turn":3.201041,"scale":2.230572,"seed":8352481,"detail":0},
{"piece":"boulder","x":4.305001,"z":18.672917,"turn":0.823506,"scale":1.346187,"seed":1848616,"detail":0},
{"piece":"velvet","x":6.783429,"z":-12.347633,"turn":5.805827,"scale":2.000552,"seed":6578606,"detail":0},
{"piece":"boulder","x":-18.218785,"z":12.205084,"turn":6.045702,"scale":1.713358,"seed":4098289,"detail":0},
{"piece":"sapling","x":11.137105,"z":11.516808,"turn":0.406952,"scale":1.421888,"seed":519694,"detail":0},
{"piece":"velvet","x":1.310828,"z":13.613361,"turn":1.858879,"scale":0.998962,"seed":6589009,"detail":0},
{"piece":"shield","x":10.095769,"z":18.952202,"turn":3.48236,"scale":1.969449,"seed":2234325,"detail":0},
{"piece":"berry","x":11.596728,"z":-6.35339,"turn":3.060965,"scale":1.702934,"seed":1420558,"detail":0},
{"piece":"bracken","x":7.723978,"z":7.050241,"turn":5.78136,"scale":1.201579,"seed":1612866,"detail":0},
{"piece":"rush","x":7.174185,"z":4.493065,"turn":1.016247,"scale":1.823016,"seed":6124267,"detail":1},
{"piece":"bracken","x":13.165233,"z":-2.00873,"turn":1.840387,"scale":1.361839,"seed":65472,"detail":0},
{"piece":"shield","x":17.087666,"z":0.015276,"turn":1.52956,"scale":1.191317,"seed":1800596,"detail":0},
{"piece":"sapling","x":11.271366,"z":12.975666,"turn":5.063453,"scale":2.069654,"seed":7352453,"detail":0},
{"piece":"sapling","x":1.038166,"z":-15.991223,"turn":2.284563,"scale":1.132279,"seed":5729091,"detail":0},
{"piece":"sapling","x":-0.641416,"z":-5.862839,"turn":4.903438,"scale":1.774511,"seed":4954924,"detail":1},
{"piece":"boulder","x":-2.801487,"z":-14.599286,"turn":5.93419,"scale":1.548965,"seed":8551836,"detail":0},
{"piece":"berry","x":-17.089434,"z":1.341171,"turn":2.547031,"scale":1.461031,"seed":1068363,"detail":0},
{"piece":"bracken","x":-18.669576,"z":5.187652,"turn":5.842039,"scale":1.697973,"seed":5924538,"detail":0},
{"piece":"sapling","x":-2.514435,"z":5.611857,"turn":3.798881,"scale":0.970823,"seed":8391277,"detail":1},
{"piece":"velvet","x":3.249724,"z":-7.482431,"turn":3.529079,"scale":1.959927,"seed":4567034,"detail":1},
{"piece":"shield","x":-14.452267,"z":-17.63101,"turn":4.356507,"scale":2.207009,"seed":1186503,"detail":0},
{"piece":"berry","x":18.327692,"z":-7.680203,"turn":3.194426,"scale":2.029666,"seed":2275331,"detail":0},
{"piece":"velvet","x":-18.103551,"z":11.681941,"turn":4.162899,"scale":1.236783,"seed":1277502,"detail":0},
{"piece":"rush","x":10.161013,"z":12.550453,"turn":3.631629,"scale":1.398399,"seed":3286893,"detail":0},
{"piece":"bracken","x":-3.824377,"z":9.63882,"turn":0.257353,"scale":1.851992,"seed":1743593,"detail":0},
{"piece":"grass","x":-6.963718,"z":-0.392158,"turn":2.241614,"scale":2.055258,"seed":881007,"detail":1},
{"piece":"velvet","x":-15.052272,"z":16.52913,"turn":2.785,"scale":1.615647,"seed":8757456,"detail":0},
{"piece":"velvet","x":-10.265188,"z":18.792506,"turn":4.662927,"scale":1.6071,"seed":8644267,"detail":0},
{"piece":"boulder","x":-18.857539,"z":0.927844,"turn":5.197655,"scale":1.476525,"seed":5783869,"detail":0},
{"piece":"grass","x":-1.263797,"z":-15.512383,"turn":6.072803,"scale":0.96961,"seed":5144628,"detail":0},
{"piece":"bracken","x":-5.581434,"z":6.458632,"turn":3.182096,"scale":2.225045,"seed":5483946,"detail":1},
{"piece":"shield","x":9.507757,"z":18.017909,"turn":4.755656,"scale":1.304761,"seed":8350338,"detail":0},
{"piece":"shield","x":14.279751,"z":-17.850927,"turn":1.218813,"scale":1.712797,"seed":7935669,"detail":0},
{"piece":"shield","x":2.245194,"z":-7.244847,"turn":3.307021,"scale":1.955097,"seed":7445510,"detail":1},
{"piece":"bracken","x":2.507623,"z":-6.90424,"turn":5.117941,"scale":1.78969,"seed":6567273,"detail":1},
{"piece":"sapling","x":-11.399691,"z":5.346754,"turn":2.677164,"scale":2.100669,"seed":4053111,"detail":0},
{"piece":"bracken","x":3.06165,"z":-13.667395,"turn":0.964798,"scale":1.135405,"seed":1186197,"detail":0},
{"piece":"grass","x":16.132133,"z":17.79298,"turn":3.017717,"scale":1.034703,"seed":643931,"detail":0},
{"piece":"rush","x":13.687638,"z":-9.975941,"turn":5.745489,"scale":1.370528,"seed":5482595,"detail":0},
{"piece":"berry","x":-16.807076,"z":-7.172746,"turn":6.191707,"scale":1.586689,"seed":5325914,"detail":0},
{"piece":"boulder","x":-14.420873,"z":-17.563582,"turn":3.327166,"scale":2.277571,"seed":999045,"detail":0},
{"piece":"boulder","x":-6.880577,"z":-6.526696,"turn":3.285691,"scale":1.744131,"seed":5114922,"detail":0},
{"piece":"bracken","x":-12.67618,"z":18.215664,"turn":4.158997,"scale":1.106786,"seed":3651839,"detail":0},
{"piece":"rush","x":9.601596,"z":6.472612,"turn":5.161623,"scale":1.574017,"seed":6058674,"detail":0},
{"piece":"velvet","x":18.490953,"z":-7.708916,"turn":3.856608,"scale":1.457794,"seed":2390369,"detail":0},
{"piece":"fern","x":11.052657,"z":0.696513,"turn":2.784126,"scale":1.622342,"seed":7660748,"detail":0},
{"piece":"sapling","x":12.216838,"z":2.497169,"turn":2.935957,"scale":2.116814,"seed":5379545,"detail":0},
{"piece":"grass","x":4.113269,"z":-13.85561,"turn":1.49633,"scale":1.033056,"seed":579367,"detail":0},
{"piece":"grass","x":-17.440789,"z":2.798593,"turn":4.120024,"scale":1.335182,"seed":1644791,"detail":0},
{"piece":"bracken","x":-17.938815,"z":3.163593,"turn":6.224921,"scale":1.26637,"seed":8738191,"detail":0},
{"piece":"boulder","x":16.111188,"z":8.362834,"turn":5.356525,"scale":0.971694,"seed":71123,"detail":0},
{"piece":"boulder","x":-12.629773,"z":-17.582657,"turn":2.283953,"scale":2.047824,"seed":2314093,"detail":0},
{"piece":"berry","x":-16.906983,"z":-9.054791,"turn":1.082858,"scale":1.787717,"seed":2608479,"detail":0},
{"piece":"bracken","x":8.741187,"z":9.921991,"turn":4.097243,"scale":1.760022,"seed":4722445,"detail":0},
{"piece":"bracken","x":-0.28505,"z":-13.997819,"turn":5.528752,"scale":1.446278,"seed":5067136,"detail":0},
{"piece":"sapling","x":-15.425829,"z":-12.04002,"turn":5.385329,"scale":1.940601,"seed":6602371,"detail":0},
{"piece":"berry","x":-9.949792,"z":17.786393,"turn":3.005375,"scale":1.031768,"seed":8867398,"detail":0},
{"piece":"berry","x":10.156497,"z":6.039453,"turn":3.728957,"scale":1.664627,"seed":8220438,"detail":0},
{"piece":"grass","x":-1.600795,"z":-16.217764,"turn":3.977674,"scale":1.237825,"seed":2821780,"detail":0},
{"piece":"bracken","x":11.992476,"z":-18.263312,"turn":2.629105,"scale":1.469943,"seed":5691021,"detail":0},
{"piece":"shield","x":9.777784,"z":15.514769,"turn":0.427667,"scale":1.01262,"seed":303988,"detail":0},
{"piece":"boulder","x":-13.278842,"z":-12.359235,"turn":3.735185,"scale":1.765521,"seed":8467090,"detail":0},
{"piece":"bracken","x":0.631993,"z":18.868958,"turn":5.113537,"scale":2.125102,"seed":2641000,"detail":0},
{"piece":"shield","x":15.843969,"z":-12.708122,"turn":1.299482,"scale":1.160665,"seed":186545,"detail":0},
{"piece":"rush","x":2.003113,"z":-14.481087,"turn":5.497082,"scale":1.374927,"seed":112596,"detail":0},
{"piece":"berry","x":16.185491,"z":13.820264,"turn":1.8885,"scale":1.364748,"seed":1925781,"detail":0},
{"piece":"boulder","x":4.975485,"z":-18.431374,"turn":5.795452,"scale":1.885261,"seed":2447684,"detail":0},
{"piece":"fern","x":13.492333,"z":17.00958,"turn":6.193568,"scale":1.567485,"seed":8490850,"detail":0},
{"piece":"shield","x":-7.347155,"z":-13.78585,"turn":4.30521,"scale":1.388157,"seed":8639983,"detail":0},
{"piece":"shield","x":16.305809,"z":-12.563692,"turn":5.006207,"scale":1.40601,"seed":5811204,"detail":0},
{"piece":"bracken","x":-10.601915,"z":-4.98908,"turn":4.292576,"scale":2.104284,"seed":8450605,"detail":0},
{"piece":"rush","x":17.290231,"z":-14.755066,"turn":0.482598,"scale":2.277001,"seed":1450810,"detail":0},
{"piece":"sapling","x":8.150782,"z":-16.365702,"turn":3.190503,"scale":1.38352,"seed":7060073,"detail":0},
{"piece":"sapling","x":-5.562735,"z":2.054626,"turn":4.242376,"scale":1.861947,"seed":7837500,"detail":1},
{"piece":"sapling","x":7.821611,"z":14.608144,"turn":2.119946,"scale":1.932821,"seed":6016725,"detail":0},
{"piece":"bracken","x":6.630895,"z":17.626833,"turn":1.885223,"scale":1.914897,"seed":6070775,"detail":0},
{"piece":"fern","x":17.917035,"z":-5.719972,"turn":5.451572,"scale":1.991886,"seed":5756896,"detail":0},
{"piece":"boulder","x":7.42603,"z":-15.686259,"turn":4.379819,"scale":0.954768,"seed":3563746,"detail":0},
{"piece":"rush","x":-2.507559,"z":-7.82834,"turn":5.725978,"scale":2.155574,"seed":1255386,"detail":1},
{"piece":"rush","x":10.367841,"z":13.522844,"turn":0.079316,"scale":1.216845,"seed":2502739,"detail":0},
{"piece":"sapling","x":17.478046,"z":18.214675,"turn":3.168574,"scale":1.891329,"seed":762220,"detail":0},
{"piece":"berry","x":-17.597168,"z":-3.1587,"turn":1.045475,"scale":2.106851,"seed":6732543,"detail":0},
{"piece":"boulder","x":8.124328,"z":-12.958256,"turn":5.29348,"scale":1.966614,"seed":1925435,"detail":0},
{"piece":"rush","x":16.13224,"z":-0.320324,"turn":2.926317,"scale":2.074744,"seed":8153094,"detail":0},
{"piece":"grass","x":18.692281,"z":-10.317052,"turn":5.985682,"scale":1.951981,"seed":3413984,"detail":0},
{"piece":"velvet","x":-13.354194,"z":16.06942,"turn":3.683566,"scale":1.014511,"seed":2447382,"detail":0},
{"piece":"fern","x":14.10625,"z":-4.252283,"turn":6.09813,"scale":1.013551,"seed":7765154,"detail":0},
{"piece":"velvet","x":10.585226,"z":-7.254707,"turn":2.13922,"scale":2.043589,"seed":2482960,"detail":0},
{"piece":"grass","x":-5.700965,"z":12.572601,"turn":3.347688,"scale":1.302024,"seed":1979226,"detail":0},
{"piece":"sapling","x":15.998788,"z":12.868332,"turn":3.163649,"scale":1.210412,"seed":6343191,"detail":0},
{"piece":"bracken","x":-17.026492,"z":5.78591,"turn":5.261306,"scale":1.156322,"seed":1234293,"detail":0},
{"piece":"rush","x":-4.345782,"z":-15.392806,"turn":4.945362,"scale":1.38449,"seed":6231452,"detail":0},
{"piece":"fern","x":9.369596,"z":-17.204503,"turn":0.405094,"scale":1.73453,"seed":3194345,"detail":0},
{"piece":"velvet","x":-8.648466,"z":-7.694172,"turn":2.490262,"scale":1.198651,"seed":4085080,"detail":0},
{"piece":"boulder","x":9.758794,"z":-13.18963,"turn":5.062588,"scale":1.369397,"seed":4867248,"detail":0},
{"piece":"berry","x":13.699087,"z":11.475895,"turn":6.029554,"scale":1.662977,"seed":8527299,"detail":0},
{"piece":"fern","x":3.987469,"z":16.424996,"turn":1.035505,"scale":1.186828,"seed":3338181,"detail":0},
{"piece":"bracken","x":-16.281053,"z":18.734058,"turn":3.349426,"scale":2.130149,"seed":8579302,"detail":0},
{"piece":"sapling","x":15.434793,"z":-3.238974,"turn":4.041381,"scale":1.847163,"seed":6703066,"detail":0},
{"piece":"fern","x":-9.155682,"z":4.584981,"turn":6.040573,"scale":1.725602,"seed":7603036,"detail":0},
{"piece":"grass","x":18.032916,"z":12.961264,"turn":5.187172,"scale":1.918852,"seed":3564033,"detail":0},
{"piece":"velvet","x":4.794719,"z":12.244545,"turn":3.88334,"scale":2.091764,"seed":1074343,"detail":0},
{"piece":"bracken","x":-6.823814,"z":14.735965,"turn":0.933333,"scale":2.165048,"seed":439045,"detail":0},
{"piece":"rush","x":-13.351072,"z":-11.179483,"turn":2.99032,"scale":2.032843,"seed":3273085,"detail":0},
{"piece":"grass","x":16.178249,"z":8.984536,"turn":2.676454,"scale":1.317818,"seed":5310695,"detail":0},
{"piece":"fern","x":2.410245,"z":11.160341,"turn":5.808587,"scale":1.798137,"seed":8772318,"detail":0},
{"piece":"berry","x":-8.604836,"z":9.087465,"turn":0.167262,"scale":1.751026,"seed":1517951,"detail":0},
{"piece":"bracken","x":-0.402426,"z":-18.644467,"turn":5.839104,"scale":1.378458,"seed":384465,"detail":0},
{"piece":"shield","x":-7.401999,"z":0.739597,"turn":2.917601,"scale":1.278134,"seed":3656309,"detail":1},
{"piece":"velvet","x":14.512513,"z":-15.66993,"turn":5.500059,"scale":1.432726,"seed":1588365,"detail":0},
{"piece":"shield","x":-13.739378,"z":6.46748,"turn":1.751966,"scale":1.292019,"seed":1492223,"detail":0},
{"piece":"fern","x":-7.333553,"z":9.758863,"turn":5.986765,"scale":1.004198,"seed":2000715,"detail":0},
{"piece":"fern","x":0.530696,"z":-10.80281,"turn":1.968989,"scale":1.505277,"seed":8828935,"detail":0},
{"piece":"fern","x":-7.03216,"z":2.416585,"turn":5.10632,"scale":1.768688,"seed":1273055,"detail":1},
{"piece":"velvet","x":16.333769,"z":2.658709,"turn":4.692919,"scale":1.082892,"seed":3923155,"detail":0},
{"piece":"rush","x":-11.799894,"z":1.470001,"turn":0.982451,"scale":1.53219,"seed":8316286,"detail":0},
{"piece":"grass","x":-15.044659,"z":-18.505786,"turn":2.476427,"scale":1.729325,"seed":568234,"detail":0},
{"piece":"bracken","x":-10.799839,"z":-18.466116,"turn":4.126276,"scale":1.885905,"seed":8637996,"detail":0},
{"piece":"fern","x":5.258078,"z":5.041028,"turn":0.371694,"scale":1.554212,"seed":5115111,"detail":1},
{"piece":"berry","x":-10.87458,"z":-17.605252,"turn":3.744058,"scale":2.068787,"seed":2378442,"detail":0},
{"piece":"fern","x":9.831988,"z":-15.345818,"turn":5.743973,"scale":1.650614,"seed":2120179,"detail":0},
{"piece":"sapling","x":-6.313473,"z":-12.901929,"turn":0.303962,"scale":1.364505,"seed":105167,"detail":0},
{"piece":"berry","x":3.200567,"z":-12.022245,"turn":0.924146,"scale":1.974473,"seed":4986445,"detail":0},
{"piece":"bracken","x":9.170667,"z":4.723743,"turn":4.316085,"scale":1.644247,"seed":58465,"detail":0},
{"piece":"grass","x":-6.086889,"z":7.171466,"turn":3.868234,"scale":1.322724,"seed":6610789,"detail":1},
{"piece":"sapling","x":-17.755739,"z":12.410407,"turn":3.712647,"scale":1.561297,"seed":2722660,"detail":0},
{"piece":"bracken","x":-7.23048,"z":10.491525,"turn":3.624097,"scale":1.81344,"seed":6944625,"detail":0},
{"piece":"boulder","x":0.921583,"z":-5.84902,"turn":3.705506,"scale":2.104608,"seed":7271210,"detail":0},
{"piece":"velvet","x":12.701176,"z":12.012132,"turn":3.53722,"scale":1.581268,"seed":7891099,"detail":0},
{"piece":"shield","x":10.895433,"z":5.431506,"turn":0.257924,"scale":1.002552,"seed":6471930,"detail":0},
{"piece":"boulder","x":-6.662079,"z":0.956012,"turn":3.913023,"scale":1.712329,"seed":2238175,"detail":0},
{"piece":"shield","x":-5.452052,"z":13.519488,"turn":2.17432,"scale":1.872921,"seed":3327662,"detail":0},
{"piece":"sapling","x":5.229921,"z":10.367223,"turn":6.254963,"scale":1.509134,"seed":7017773,"detail":0},
{"piece":"boulder","x":10.420811,"z":8.852453,"turn":5.501696,"scale":2.242332,"seed":1939903,"detail":0},
{"piece":"fern","x":9.64441,"z":-9.626978,"turn":2.237209,"scale":2.096101,"seed":7748167,"detail":0},
{"piece":"berry","x":-11.919136,"z":-9.085054,"turn":2.76298,"scale":2.197808,"seed":4038865,"detail":0},
{"piece":"grass","x":-12.583854,"z":-12.625034,"turn":0.708157,"scale":1.002189,"seed":5427190,"detail":0},
{"piece":"berry","x":-11.777425,"z":1.325597,"turn":1.605251,"scale":2.239717,"seed":4790449,"detail":0},
{"piece":"sapling","x":0.184387,"z":-16.06497,"turn":4.549833,"scale":1.937236,"seed":379236,"detail":0},
{"piece":"sapling","x":17.413762,"z":-9.795479,"turn":1.329385,"scale":2.036993,"seed":6527948,"detail":0},
{"piece":"sapling","x":18.060747,"z":-2.631955,"turn":2.380524,"scale":1.981675,"seed":21703,"detail":0},
{"piece":"rush","x":17.953102,"z":5.281198,"turn":2.384961,"scale":1.867574,"seed":5971715,"detail":0},
{"piece":"grass","x":-13.117328,"z":0.598203,"turn":3.800676,"scale":1.111171,"seed":7956218,"detail":0},
{"piece":"boulder","x":-13.508878,"z":2.093073,"turn":0.344895,"scale":1.736003,"seed":1535760,"detail":0},
{"piece":"bracken","x":17.81954,"z":13.17928,"turn":4.707121,"scale":1.044144,"seed":1037695,"detail":0},
{"piece":"sapling","x":6.737627,"z":16.696864,"turn":2.365077,"scale":1.816681,"seed":2418902,"detail":0},
{"piece":"fern","x":16.584024,"z":-13.90873,"turn":3.100399,"scale":1.381404,"seed":2707788,"detail":0},
{"piece":"bracken","x":-0.457225,"z":-5.34219,"turn":5.412547,"scale":2.16299,"seed":5793020,"detail":1},
{"piece":"velvet","x":16.066077,"z":-5.518267,"turn":4.336304,"scale":1.591867,"seed":2572068,"detail":0},
{"piece":"shield","x":-16.148118,"z":-9.757826,"turn":5.277472,"scale":1.079379,"seed":2925964,"detail":0},
{"piece":"berry","x":17.302767,"z":2.038715,"turn":3.486774,"scale":1.252899,"seed":7808426,"detail":0},
{"piece":"rush","x":-5.04755,"z":13.685371,"turn":4.201562,"scale":1.143726,"seed":3485719,"detail":0},
{"piece":"shield","x":0.187451,"z":-14.898748,"turn":3.626135,"scale":1.091549,"seed":4732082,"detail":0},
{"piece":"shield","x":13.08301,"z":0.66102,"turn":2.895342,"scale":1.215626,"seed":1804341,"detail":0},
{"piece":"bracken","x":14.160568,"z":-12.956813,"turn":3.929825,"scale":2.286497,"seed":4234280,"detail":0},
{"piece":"shield","x":12.282893,"z":10.263659,"turn":2.272747,"scale":1.23282,"seed":6209888,"detail":0},
{"piece":"bracken","x":8.239568,"z":15.847305,"turn":2.812264,"scale":1.316432,"seed":3330932,"detail":0},
{"piece":"rush","x":17.695979,"z":7.398495,"turn":6.143781,"scale":2.240539,"seed":6339518,"detail":0},
{"piece":"bracken","x":14.049316,"z":-1.687805,"turn":1.777755,"scale":2.053752,"seed":3660197,"detail":0},
{"piece":"boulder","x":11.049418,"z":-2.229217,"turn":5.341768,"scale":1.61875,"seed":2656871,"detail":0},
{"piece":"grass","x":16.179833,"z":-16.865305,"turn":1.050117,"scale":2.150104,"seed":2013986,"detail":0},
{"piece":"velvet","x":15.666074,"z":8.641417,"turn":3.85589,"scale":1.137815,"seed":6770320,"detail":0},
{"piece":"velvet","x":-10.509119,"z":9.859856,"turn":2.567235,"scale":1.748132,"seed":5362975,"detail":0},
{"piece":"sapling","x":9.74974,"z":-8.467885,"turn":3.442547,"scale":1.034204,"seed":1278734,"detail":0},
{"piece":"velvet","x":-15.767564,"z":15.143937,"turn":4.845636,"scale":1.265873,"seed":2627105,"detail":0},
{"piece":"boulder","x":-7.776306,"z":6.992282,"turn":1.855546,"scale":1.450681,"seed":3267523,"detail":0},
{"piece":"berry","x":-10.682813,"z":18.777992,"turn":0.603732,"scale":1.316769,"seed":7737767,"detail":0},
{"piece":"shield","x":-12.787109,"z":-13.492785,"turn":1.206825,"scale":1.19865,"seed":8319078,"detail":0},
{"piece":"velvet","x":11.484835,"z":11.038965,"turn":5.682657,"scale":1.698792,"seed":6420081,"detail":0},
{"piece":"grass","x":-13.832972,"z":-0.115082,"turn":4.48615,"scale":1.116012,"seed":1487504,"detail":0},
{"piece":"bracken","x":18.820511,"z":9.486989,"turn":2.563535,"scale":1.926401,"seed":1421229,"detail":0},
{"piece":"rush","x":-6.44532,"z":17.893332,"turn":4.270989,"scale":1.539749,"seed":3189342,"detail":0},
{"piece":"fern","x":3.446889,"z":18.417079,"turn":4.262954,"scale":1.578017,"seed":8640017,"detail":0},
{"piece":"bracken","x":16.360614,"z":-11.52618,"turn":3.41376,"scale":1.543251,"seed":6743751,"detail":0},
{"piece":"grass","x":-13.558382,"z":6.741358,"turn":2.93137,"scale":1.995964,"seed":1216357,"detail":0},
{"piece":"bracken","x":-4.607333,"z":6.727333,"turn":1.727329,"scale":1.826768,"seed":6431221,"detail":1},
{"piece":"boulder","x":1.705912,"z":17.546948,"turn":2.957927,"scale":1.243965,"seed":6002215,"detail":0},
{"piece":"grass","x":-3.796712,"z":-6.14041,"turn":4.982603,"scale":1.176411,"seed":3888276,"detail":1},
{"piece":"rush","x":14.538665,"z":7.863986,"turn":3.452706,"scale":1.698214,"seed":6929094,"detail":0},
{"piece":"fern","x":1.692272,"z":-11.676242,"turn":2.503185,"scale":1.958197,"seed":3767380,"detail":0},
{"piece":"boulder","x":9.372894,"z":0.719268,"turn":4.379467,"scale":1.167797,"seed":2057396,"detail":0},
{"piece":"berry","x":-12.882775,"z":15.828615,"turn":1.02269,"scale":1.616398,"seed":4364389,"detail":0},
{"piece":"sapling","x":-14.608998,"z":-1.862624,"turn":2.134852,"scale":1.055562,"seed":8062203,"detail":0},
{"piece":"bracken","x":11.356994,"z":7.645254,"turn":0.808759,"scale":2.000612,"seed":6493216,"detail":0},
{"piece":"sapling","x":6.591985,"z":-17.110843,"turn":3.576473,"scale":1.271603,"seed":8871258,"detail":0},
{"piece":"grass","x":-14.242524,"z":8.294604,"turn":4.439847,"scale":1.073688,"seed":611436,"detail":0},
{"piece":"rush","x":-13.834702,"z":6.546029,"turn":4.505735,"scale":1.053502,"seed":6265377,"detail":0},
{"piece":"rush","x":-3.390353,"z":-12.374108,"turn":0.04295,"scale":1.184788,"seed":7232260,"detail":0},
{"piece":"boulder","x":-14.734545,"z":-3.249876,"turn":0.590166,"scale":1.299533,"seed":5826754,"detail":0},
{"piece":"rush","x":11.412743,"z":-8.84569,"turn":5.878142,"scale":2.167786,"seed":393226,"detail":0},
{"piece":"grass","x":4.414974,"z":-16.551949,"turn":0.776497,"scale":1.705065,"seed":3392317,"detail":0},
{"piece":"shield","x":-1.334568,"z":13.550943,"turn":0.977244,"scale":1.310432,"seed":6526858,"detail":0},
{"piece":"grass","x":8.90684,"z":-13.43845,"turn":4.90118,"scale":1.817955,"seed":6382775,"detail":0},
{"piece":"bracken","x":-2.412394,"z":9.876136,"turn":2.217433,"scale":2.277177,"seed":1510957,"detail":0},
{"piece":"velvet","x":18.252644,"z":-2.955603,"turn":2.207061,"scale":1.557218,"seed":548295,"detail":0},
{"piece":"shield","x":2.231915,"z":17.609092,"turn":6.030122,"scale":2.109023,"seed":3129477,"detail":0},
{"piece":"rush","x":7.832403,"z":11.85164,"turn":2.495988,"scale":0.99359,"seed":7180630,"detail":0},
{"piece":"shield","x":-5.431756,"z":-10.766077,"turn":2.661227,"scale":2.163295,"seed":7998936,"detail":0},
{"piece":"bracken","x":6.183454,"z":18.861308,"turn":0.937236,"scale":2.005338,"seed":6161398,"detail":0},
{"piece":"velvet","x":-17.792956,"z":3.685642,"turn":5.19061,"scale":2.008006,"seed":239219,"detail":0},
{"piece":"rush","x":5.982704,"z":-2.250231,"turn":5.045967,"scale":1.28824,"seed":4346550,"detail":1},
{"piece":"sapling","x":5.645594,"z":-5.004678,"turn":3.794377,"scale":1.136115,"seed":7874048,"detail":1},
{"piece":"grass","x":5.612101,"z":-12.222594,"turn":5.099953,"scale":1.553776,"seed":8785568,"detail":0},
{"piece":"fern","x":-9.929537,"z":-11.10043,"turn":1.684206,"scale":2.216195,"seed":7468596,"detail":0},
{"piece":"shield","x":2.703299,"z":-11.157576,"turn":3.112982,"scale":1.255053,"seed":3188287,"detail":0},
{"piece":"sapling","x":13.471974,"z":-12.073594,"turn":4.181497,"scale":1.614783,"seed":5056339,"detail":0},
{"piece":"grass","x":-1.599873,"z":12.010724,"turn":5.634314,"scale":1.185799,"seed":5351635,"detail":0},
{"piece":"boulder","x":13.344172,"z":-13.209243,"turn":1.13636,"scale":1.111449,"seed":2098455,"detail":0},
{"piece":"shield","x":-0.862239,"z":6.03847,"turn":4.408074,"scale":1.434092,"seed":803435,"detail":1},
{"piece":"shield","x":-15.426535,"z":2.320029,"turn":3.110943,"scale":1.523611,"seed":2227604,"detail":0},
{"piece":"velvet","x":-15.927222,"z":-8.263719,"turn":1.03899,"scale":2.269574,"seed":5680667,"detail":0},
{"piece":"shield","x":7.933247,"z":-3.032266,"turn":2.604275,"scale":1.845583,"seed":5189445,"detail":1},
{"piece":"shield","x":16.282505,"z":-10.704279,"turn":0.178718,"scale":1.539409,"seed":2294704,"detail":0},
{"piece":"shield","x":-15.974786,"z":2.471012,"turn":5.249356,"scale":1.724185,"seed":4054864,"detail":0},
{"piece":"shield","x":-1.339848,"z":-9.311026,"turn":2.502432,"scale":1.150609,"seed":7924930,"detail":1},
{"piece":"berry","x":2.839292,"z":14.96089,"turn":5.073816,"scale":2.032584,"seed":4993026,"detail":0},
{"piece":"berry","x":-8.460319,"z":11.968206,"turn":3.045867,"scale":1.347175,"seed":8198757,"detail":0},
{"piece":"shield","x":-8.615473,"z":0.719548,"turn":3.540395,"scale":2.026904,"seed":5348187,"detail":1},
{"piece":"boulder","x":14.946945,"z":5.915474,"turn":5.402333,"scale":1.66973,"seed":7033618,"detail":0},
{"piece":"sapling","x":-7.280242,"z":-6.233139,"turn":0.950251,"scale":1.96021,"seed":1487860,"detail":1},
{"piece":"sapling","x":-12.622899,"z":-8.06348,"turn":1.867402,"scale":1.716091,"seed":393273,"detail":0},
{"piece":"grass","x":14.168847,"z":18.972413,"turn":2.418852,"scale":1.238691,"seed":7767092,"detail":0},
{"piece":"boulder","x":-16.549547,"z":5.606166,"turn":0.575059,"scale":1.539261,"seed":6904872,"detail":0},
{"piece":"shield","x":18.32727,"z":-10.008338,"turn":4.746628,"scale":1.325439,"seed":5007556,"detail":0},
{"piece":"rush","x":-12.83099,"z":1.54736,"turn":0.349483,"scale":1.792857,"seed":7486904,"detail":0},
{"piece":"bracken","x":10.815149,"z":3.638858,"turn":5.654729,"scale":1.159886,"seed":6092761,"detail":0},
{"piece":"bracken","x":-4.619978,"z":-16.007964,"turn":4.826308,"scale":2.209684,"seed":1218059,"detail":0},
{"piece":"berry","x":-16.093475,"z":-4.997817,"turn":4.488785,"scale":1.221332,"seed":2882083,"detail":0},
{"piece":"sapling","x":17.745031,"z":-6.443243,"turn":2.693172,"scale":1.157076,"seed":6351932,"detail":0},
{"piece":"fern","x":-10.460564,"z":-13.214467,"turn":2.068911,"scale":0.982949,"seed":8530653,"detail":0},
{"piece":"sapling","x":-14.133874,"z":-6.703357,"turn":1.915493,"scale":1.608546,"seed":8692591,"detail":0},
{"piece":"rush","x":9.436164,"z":-9.302034,"turn":3.230696,"scale":1.534004,"seed":2076423,"detail":0},
{"piece":"berry","x":-14.282097,"z":18.4971,"turn":2.733584,"scale":1.622477,"seed":5063032,"detail":0},
{"piece":"velvet","x":-6.332414,"z":-7.632567,"turn":1.86041,"scale":1.523978,"seed":7084921,"detail":1},
{"piece":"bracken","x":11.154181,"z":17.190258,"turn":2.645568,"scale":2.075333,"seed":7428420,"detail":0},
{"piece":"velvet","x":2.590022,"z":16.306268,"turn":3.386103,"scale":2.204228,"seed":2554005,"detail":0},
{"piece":"velvet","x":9.077903,"z":1.512351,"turn":6.207714,"scale":1.247214,"seed":800485,"detail":1},
{"piece":"grass","x":-12.471623,"z":-17.40592,"turn":3.44618,"scale":1.550882,"seed":1098061,"detail":0},
{"piece":"fern","x":18.285683,"z":7.072187,"turn":5.094934,"scale":2.089417,"seed":8780519,"detail":0},
{"piece":"shield","x":-1.600822,"z":11.094137,"turn":1.820629,"scale":1.379635,"seed":1350972,"detail":0},
{"piece":"velvet","x":-14.046872,"z":-15.893516,"turn":2.061096,"scale":1.241683,"seed":243523,"detail":0},
{"piece":"sapling","x":12.068938,"z":-18.859667,"turn":2.599275,"scale":1.380007,"seed":4434164,"detail":0},
{"piece":"sapling","x":-2.810147,"z":5.864436,"turn":0.352474,"scale":1.866592,"seed":1018450,"detail":1},
{"piece":"fern","x":13.083949,"z":-5.960002,"turn":0.953796,"scale":1.880099,"seed":2051779,"detail":0},
{"piece":"sapling","x":-7.350512,"z":6.689206,"turn":0.933925,"scale":1.261821,"seed":8021904,"detail":1},
{"piece":"rush","x":4.079066,"z":-13.156802,"turn":4.483222,"scale":2.043963,"seed":206314,"detail":0},
{"piece":"shield","x":8.869839,"z":-1.256949,"turn":0.364497,"scale":1.245013,"seed":6296521,"detail":1},
{"piece":"bracken","x":13.834884,"z":-2.165879,"turn":3.558852,"scale":1.637582,"seed":8846102,"detail":0},
{"piece":"berry","x":-1.177335,"z":17.688418,"turn":1.211857,"scale":1.136526,"seed":831715,"detail":0},
{"piece":"berry","x":8.213567,"z":2.610165,"turn":5.352878,"scale":1.512253,"seed":4309741,"detail":1},
{"piece":"velvet","x":3.710552,"z":-11.23939,"turn":0.49781,"scale":0.983206,"seed":5131864,"detail":0},
{"piece":"rush","x":-2.805686,"z":-9.395101,"turn":2.319159,"scale":1.378411,"seed":308226,"detail":1},
{"piece":"sapling","x":10.554872,"z":11.308535,"turn":6.056815,"scale":1.851736,"seed":5285963,"detail":0},
{"piece":"fern","x":-15.183601,"z":6.958557,"turn":1.198828,"scale":1.548869,"seed":2949145,"detail":0},
{"piece":"berry","x":-17.737548,"z":11.318065,"turn":1.854815,"scale":2.133948,"seed":2495309,"detail":0},
{"piece":"grass","x":3.881592,"z":-17.218223,"turn":0.4481,"scale":2.232221,"seed":4513347,"detail":0},
{"piece":"grass","x":4.622972,"z":-5.81438,"turn":1.129332,"scale":2.223923,"seed":1517389,"detail":1},
{"piece":"berry","x":12.653628,"z":-1.663059,"turn":2.85462,"scale":1.811391,"seed":7082459,"detail":0},
{"piece":"fern","x":-4.475312,"z":12.07122,"turn":2.149061,"scale":2.212952,"seed":725781,"detail":0},
{"piece":"rush","x":-9.138379,"z":-9.101123,"turn":3.572839,"scale":1.131768,"seed":6151977,"detail":0},
{"piece":"berry","x":3.977831,"z":18.560208,"turn":3.017887,"scale":2.135772,"seed":3641941,"detail":0},
{"piece":"fern","x":-12.896787,"z":-11.039835,"turn":5.937446,"scale":1.580001,"seed":6585990,"detail":0},
{"piece":"rush","x":-7.733799,"z":5.844798,"turn":5.345426,"scale":1.732982,"seed":3926048,"detail":1},
{"piece":"grass","x":-16.068996,"z":-0.634588,"turn":3.609218,"scale":1.806324,"seed":767520,"detail":0},
{"piece":"shield","x":-9.605957,"z":3.170744,"turn":3.298267,"scale":1.519614,"seed":3769745,"detail":0},
{"piece":"rush","x":-6.636632,"z":-8.387363,"turn":2.143081,"scale":1.766117,"seed":3455689,"detail":0},
{"piece":"bracken","x":17.699914,"z":12.574538,"turn":5.517084,"scale":1.885844,"seed":8480434,"detail":0},
{"piece":"velvet","x":-5.464061,"z":-12.77957,"turn":0.010684,"scale":1.992259,"seed":7790204,"detail":0},
{"piece":"shield","x":11.936923,"z":-10.170055,"turn":2.972391,"scale":1.494095,"seed":602146,"detail":0},
{"piece":"rush","x":-1.70673,"z":-11.35982,"turn":3.619282,"scale":2.280786,"seed":5924819,"detail":0},
{"piece":"shield","x":14.137653,"z":-3.11024,"turn":2.545058,"scale":1.611947,"seed":798912,"detail":0},
{"piece":"velvet","x":13.581299,"z":13.15608,"turn":4.889478,"scale":1.695973,"seed":2795227,"detail":0},
{"piece":"rush","x":-6.189901,"z":16.755908,"turn":0.245514,"scale":1.97478,"seed":8600140,"detail":0},
{"piece":"shield","x":8.086081,"z":4.726939,"turn":0.482168,"scale":1.482901,"seed":7262163,"detail":1},
{"piece":"boulder","x":-0.046568,"z":17.50523,"turn":2.551812,"scale":1.979277,"seed":1503807,"detail":0},
{"piece":"berry","x":9.142536,"z":-8.589678,"turn":0.39993,"scale":2.253674,"seed":6029391,"detail":0},
{"piece":"velvet","x":-9.262916,"z":16.087023,"turn":6.199112,"scale":1.851233,"seed":3158177,"detail":0},
{"piece":"shield","x":15.302121,"z":1.427317,"turn":2.429958,"scale":2.117101,"seed":6485497,"detail":0},
{"piece":"sapling","x":-2.10891,"z":17.115073,"turn":1.992396,"scale":1.978238,"seed":7554059,"detail":0},
{"piece":"grass","x":-8.329199,"z":3.268128,"turn":2.707728,"scale":1.124697,"seed":5741086,"detail":1},
{"piece":"grass","x":-13.052785,"z":8.013882,"turn":1.177355,"scale":1.842349,"seed":2490698,"detail":0},
{"piece":"bracken","x":-1.764749,"z":-15.832241,"turn":3.488682,"scale":1.320087,"seed":7888858,"detail":0},
{"piece":"grass","x":13.007991,"z":1.502974,"turn":0.929764,"scale":2.198369,"seed":7641411,"detail":0},
{"piece":"boulder","x":15.544556,"z":18.045099,"turn":2.220011,"scale":1.920327,"seed":6900325,"detail":0},
{"piece":"berry","x":5.647139,"z":-13.582646,"turn":0.218385,"scale":1.025446,"seed":360873,"detail":0},
{"piece":"bracken","x":-17.704906,"z":-4.778857,"turn":4.642793,"scale":1.530848,"seed":3861448,"detail":0},
{"piece":"boulder","x":16.697409,"z":17.112981,"turn":0.689923,"scale":2.049016,"seed":8729747,"detail":0},
{"piece":"velvet","x":-16.190557,"z":-11.598987,"turn":1.83877,"scale":1.533118,"seed":1927190,"detail":0},
{"piece":"boulder","x":-12.288194,"z":-5.109302,"turn":1.070285,"scale":2.028516,"seed":2268212,"detail":0},
{"piece":"shield","x":-3.154632,"z":-14.701483,"turn":4.879202,"scale":2.215168,"seed":8316582,"detail":0},
{"piece":"boulder","x":13.185138,"z":12.815329,"turn":2.18439,"scale":1.786908,"seed":7949651,"detail":0},
{"piece":"berry","x":10.162146,"z":-14.192858,"turn":4.141344,"scale":2.148587,"seed":6321878,"detail":0},
{"piece":"velvet","x":-4.68432,"z":11.178527,"turn":4.13524,"scale":1.07284,"seed":1977670,"detail":0},
{"piece":"velvet","x":-15.365696,"z":8.791728,"turn":5.922217,"scale":2.170336,"seed":3355066,"detail":0},
{"piece":"boulder","x":-11.754224,"z":15.789633,"turn":1.178538,"scale":2.24276,"seed":4894277,"detail":0},
{"piece":"berry","x":-17.038122,"z":15.126014,"turn":0.89549,"scale":1.268147,"seed":3161358,"detail":0},
{"piece":"fern","x":14.120874,"z":16.84609,"turn":1.422876,"scale":1.944454,"seed":8321501,"detail":0},
{"piece":"rush","x":-5.241397,"z":2.476554,"turn":1.420999,"scale":1.530797,"seed":329036,"detail":1},
{"piece":"shield","x":8.966763,"z":4.897652,"turn":5.877241,"scale":1.244379,"seed":6208830,"detail":0},
{"piece":"fern","x":-0.430344,"z":-5.784463,"turn":6.136936,"scale":1.097129,"seed":6854041,"detail":1},
{"piece":"velvet","x":-12.44014,"z":-5.920571,"turn":1.519335,"scale":1.171677,"seed":7635446,"detail":0},
{"piece":"sapling","x":-7.046426,"z":-2.563939,"turn":5.736393,"scale":1.919287,"seed":2722827,"detail":1},
{"piece":"grass","x":-15.337277,"z":-14.943046,"turn":6.279078,"scale":2.258402,"seed":200185,"detail":0},
{"piece":"rush","x":-15.261456,"z":16.054144,"turn":4.698734,"scale":1.022896,"seed":7304521,"detail":0},
{"piece":"sapling","x":8.734305,"z":11.357621,"turn":4.378199,"scale":1.878648,"seed":17411,"detail":0},
{"piece":"grass","x":-9.8599,"z":-6.955849,"turn":1.62512,"scale":1.784909,"seed":3569417,"detail":0},
{"piece":"shield","x":4.356644,"z":-13.761132,"turn":0.181084,"scale":1.260581,"seed":6788493,"detail":0},
{"piece":"sapling","x":-7.014191,"z":-1.83419,"turn":1.994369,"scale":2.277209,"seed":8039404,"detail":1},
{"piece":"sapling","x":9.695914,"z":-8.643922,"turn":0.44621,"scale":1.677146,"seed":4657475,"detail":0},
{"piece":"boulder","x":-12.394051,"z":5.80107,"turn":1.366805,"scale":2.26035,"seed":5346800,"detail":0},
{"piece":"fern","x":5.466799,"z":6.572648,"turn":3.531651,"scale":1.945457,"seed":5765805,"detail":1},
{"piece":"sapling","x":-13.76725,"z":-6.686033,"turn":0.791166,"scale":1.541604,"seed":5130410,"detail":0},
{"piece":"boulder","x":18.377948,"z":3.19267,"turn":3.066028,"scale":1.042248,"seed":5366823,"detail":0},
{"piece":"grass","x":-5.693393,"z":8.177307,"turn":5.694339,"scale":1.613198,"seed":1526424,"detail":1},
{"piece":"grass","x":-18.775013,"z":-4.121416,"turn":1.381783,"scale":1.343843,"seed":831398,"detail":0},
{"piece":"shield","x":15.967136,"z":8.824597,"turn":6.076606,"scale":1.067055,"seed":8409320,"detail":0},
{"piece":"velvet","x":-9.115434,"z":-6.631577,"turn":1.783759,"scale":2.206002,"seed":1961583,"detail":0},
{"piece":"grass","x":10.855634,"z":-12.325065,"turn":2.296825,"scale":1.201287,"seed":653679,"detail":0},
{"piece":"grass","x":5.190099,"z":1.924953,"turn":3.352546,"scale":2.054346,"seed":6259222,"detail":1},
{"piece":"velvet","x":-9.482526,"z":-17.198476,"turn":4.516991,"scale":2.085522,"seed":3149780,"detail":0},
{"piece":"rush","x":-0.981634,"z":10.133051,"turn":2.719242,"scale":1.274239,"seed":1174842,"detail":0},
{"piece":"sapling","x":-12.784309,"z":-18.719074,"turn":2.373399,"scale":1.609259,"seed":2893719,"detail":0},
{"piece":"velvet","x":-4.867097,"z":-10.935353,"turn":1.978607,"scale":2.231136,"seed":3699465,"detail":0},
{"piece":"grass","x":-17.873642,"z":-7.553958,"turn":2.133834,"scale":1.880864,"seed":2673233,"detail":0},
{"piece":"sapling","x":10.043023,"z":-18.277118,"turn":0.25254,"scale":1.700913,"seed":5084436,"detail":0},
{"piece":"bracken","x":17.502345,"z":-15.17145,"turn":5.055888,"scale":1.022352,"seed":4564345,"detail":0},
{"piece":"berry","x":-13.789812,"z":18.821193,"turn":0.270504,"scale":2.003535,"seed":4380796,"detail":0},
{"piece":"velvet","x":18.718953,"z":10.134228,"turn":2.540265,"scale":1.832557,"seed":3472699,"detail":0},
{"piece":"rush","x":1.050084,"z":8.826903,"turn":0.737847,"scale":1.717993,"seed":1911690,"detail":1},
{"piece":"fern","x":9.246465,"z":16.617155,"turn":0.497072,"scale":1.854989,"seed":6555195,"detail":0},
{"piece":"boulder","x":-12.750003,"z":2.361418,"turn":5.757032,"scale":1.809425,"seed":2694765,"detail":0},
{"piece":"grass","x":-2.076487,"z":-18.467227,"turn":0.243386,"scale":2.091163,"seed":5720549,"detail":0},
{"piece":"rush","x":-17.968705,"z":16.904142,"turn":4.435195,"scale":1.842543,"seed":3732110,"detail":0},
{"piece":"berry","x":-2.019242,"z":10.546833,"turn":0.294358,"scale":2.058116,"seed":892398,"detail":0},
{"piece":"grass","x":-12.380292,"z":-1.606447,"turn":5.20388,"scale":1.823864,"seed":8013670,"detail":0},
{"piece":"boulder","x":0.544206,"z":9.934178,"turn":1.170532,"scale":1.902668,"seed":5004123,"detail":0},
{"piece":"fern","x":9.977154,"z":-1.223088,"turn":2.471632,"scale":1.636773,"seed":2093558,"detail":0},
{"piece":"sapling","x":-15.99878,"z":-10.00265,"turn":6.025726,"scale":1.499853,"seed":1586851,"detail":0},
{"piece":"boulder","x":-17.792901,"z":0.554336,"turn":3.980483,"scale":1.255158,"seed":8304090,"detail":0},
{"piece":"fern","x":15.947931,"z":6.155843,"turn":1.562387,"scale":1.269704,"seed":7983361,"detail":0},
{"piece":"berry","x":-13.221579,"z":17.242201,"turn":3.594175,"scale":1.160934,"seed":4547876,"detail":0},
{"piece":"sapling","x":-6.723583,"z":-9.713039,"turn":5.538835,"scale":1.015411,"seed":1502416,"detail":0},
{"piece":"velvet","x":-13.147209,"z":-3.506391,"turn":2.784037,"scale":1.125324,"seed":4387427,"detail":0},
{"piece":"berry","x":3.234438,"z":-13.908804,"turn":0.464798,"scale":1.895842,"seed":5337042,"detail":0},
{"piece":"velvet","x":8.316973,"z":-0.992346,"turn":5.745746,"scale":2.279261,"seed":1359873,"detail":1},
{"piece":"shield","x":18.909836,"z":-6.443595,"turn":1.956797,"scale":1.481894,"seed":5839986,"detail":0},
{"piece":"sapling","x":-6.895131,"z":1.861306,"turn":4.58808,"scale":1.067533,"seed":8833949,"detail":1},
{"piece":"berry","x":-7.28608,"z":-4.168304,"turn":0.478948,"scale":0.978143,"seed":7205098,"detail":1},
{"piece":"sapling","x":14.274262,"z":1.307286,"turn":4.914586,"scale":1.791049,"seed":5138850,"detail":0},
{"piece":"grass","x":-7.175077,"z":-10.081034,"turn":2.464513,"scale":2.03031,"seed":7386114,"detail":0},
{"piece":"fern","x":12.628543,"z":-10.809702,"turn":4.578276,"scale":1.202934,"seed":8708065,"detail":0},
{"piece":"berry","x":-15.49024,"z":18.779461,"turn":2.435422,"scale":1.552214,"seed":6911184,"detail":0},
{"piece":"grass","x":-11.699607,"z":7.232226,"turn":0.781626,"scale":1.842356,"seed":5914560,"detail":0},
{"piece":"sapling","x":-14.35478,"z":0.949067,"turn":3.023691,"scale":2.123814,"seed":285314,"detail":0},
{"piece":"shield","x":-3.577223,"z":16.787037,"turn":3.842353,"scale":1.623524,"seed":6531773,"detail":0},
{"piece":"grass","x":14.880952,"z":16.090058,"turn":6.232226,"scale":1.437796,"seed":1333804,"detail":0},
{"piece":"grass","x":5.691704,"z":-4.720676,"turn":5.509289,"scale":1.673559,"seed":2672141,"detail":1},
{"piece":"boulder","x":8.800619,"z":1.145722,"turn":6.121461,"scale":2.048882,"seed":7439265,"detail":0},
{"piece":"rush","x":-7.861198,"z":-2.192877,"turn":1.618931,"scale":1.663128,"seed":3085576,"detail":1},
{"piece":"fern","x":16.456701,"z":-11.190082,"turn":6.28,"scale":1.171797,"seed":6768969,"detail":0},
{"piece":"berry","x":-6.335123,"z":3.428139,"turn":2.315344,"scale":1.596635,"seed":4740635,"detail":1},
{"piece":"berry","x":6.015116,"z":-13.448188,"turn":0.399911,"scale":1.792686,"seed":2489661,"detail":0},
{"piece":"bracken","x":-17.490091,"z":1.153505,"turn":0.335909,"scale":2.215684,"seed":2366309,"detail":0},
{"piece":"boulder","x":-10.906672,"z":-10.343958,"turn":6.157942,"scale":1.163311,"seed":966702,"detail":0},
{"piece":"grass","x":-16.352698,"z":-3.736292,"turn":5.358579,"scale":1.863034,"seed":7168045,"detail":0},
{"piece":"sapling","x":-14.48627,"z":-7.44774,"turn":3.94411,"scale":2.075502,"seed":5606524,"detail":0},
{"piece":"rush","x":-0.457619,"z":-11.088457,"turn":4.561148,"scale":0.956138,"seed":5640438,"detail":0},
{"piece":"fern","x":16.540365,"z":-4.890733,"turn":2.678823,"scale":0.970151,"seed":855124,"detail":0},
{"piece":"berry","x":-18.914351,"z":1.02056,"turn":3.949281,"scale":1.75505,"seed":3008876,"detail":0},
{"piece":"rush","x":-15.656016,"z":1.166434,"turn":0.908362,"scale":1.513293,"seed":1134417,"detail":0},
{"piece":"velvet","x":-7.260883,"z":-0.685369,"turn":2.158046,"scale":1.277036,"seed":7270501,"detail":1},
{"piece":"shield","x":7.258318,"z":1.370628,"turn":1.322944,"scale":2.12312,"seed":6778577,"detail":1},
{"piece":"shield","x":17.918298,"z":18.406512,"turn":2.711286,"scale":1.211385,"seed":6633853,"detail":0},
{"piece":"fern","x":9.159644,"z":4.366048,"turn":5.339204,"scale":2.252349,"seed":3679553,"detail":0},
{"piece":"berry","x":12.66597,"z":-6.535867,"turn":1.110948,"scale":1.546535,"seed":6930244,"detail":0},
{"piece":"boulder","x":11.072018,"z":-10.175492,"turn":2.966123,"scale":1.504678,"seed":6946672,"detail":0},
{"piece":"sapling","x":12.181509,"z":16.785721,"turn":4.926084,"scale":1.090963,"seed":1552513,"detail":0},
{"piece":"fern","x":-10.215979,"z":-14.222974,"turn":1.141951,"scale":0.989722,"seed":2528970,"detail":0}
];
kit.inventory={"lean":{"per100":1,"counts":[222,1149,5170,24570],"triangles":24826},"pine":{"per100":1,"counts":[222,1149,5170,24570],"triangles":24682},"stump":{"per100":1,"counts":[72,244,1256,3968],"triangles":3856},"boulder":{"per100":9,"counts":[24,176,888,9440],"triangles":84960},"fern":{"per100":13,"counts":[24,144,896,5864],"triangles":76232},"shield":{"per100":42,"counts":[16,48,224,1632],"triangles":68544},"bracken":{"per100":4,"counts":[35,185,800,4780],"triangles":19120},"sapling":{"per100":5,"counts":[40,326,906,4554],"triangles":22770},"seedling":{"per100":11,"counts":[16,90,330,1578],"triangles":17358},"berry":{"per100":5,"counts":[35,140,901,5436],"triangles":28700},"sorrel":{"per100":26,"counts":[10,68,286,1132],"triangles":29432},"strawberry":{"per100":9,"counts":[9,53,187,1380],"triangles":12420},"wintergreen":{"per100":11,"counts":[17,60,260,1186],"triangles":13046},"violet":{"per100":9,"counts":[10,36,142,1052],"triangles":9468},"grass":{"per100":24,"counts":[23,54,294,1284],"triangles":30816},"rush":{"per100":26,"counts":[22,50,242,1282],"triangles":33332},"club":{"per100":12,"counts":[14,54,246,874],"triangles":10488},"moss":{"per100":42,"counts":[8,36,102,699],"triangles":29358},"liverwort":{"per100":89,"counts":[7,14,112,518],"triangles":46102},"sprout":{"per100":12,"counts":[5,10,60,288],"triangles":3456},"velvet":{"per100":272,"counts":[8,42,144,478],"triangles":130016},"tuft":{"per100":225,"counts":[3,6,42,111],"triangles":24975},"woodlouse":{"per100":7,"counts":[10,24,220,1656],"triangles":11592},"bracket":{"per100":3,"counts":[18,60,240,1950],"triangles":5850},"chanterelle":{"per100":10,"counts":[36,90,330,2028],"triangles":20280},"toadstool":{"per100":8,"counts":[24,84,340,1956],"triangles":15648},"twig":{"per100":23,"counts":[18,40,276,892],"triangles":20516},"barkflake":{"per100":18,"counts":[8,24,176,892],"triangles":16008},"stone":{"per100":16,"counts":[20,49,164,1426],"triangles":22816},"cone":{"per100":22,"counts":[12,30,112,598],"triangles":13156},"acorn":{"per100":11,"counts":[24,48,164,488],"triangles":5368},"needles":{"per100":733,"counts":[4,12,48,152],"triangles":111416},"lichen":{"per100":27,"counts":[18,60,168,704],"triangles":19008},"dew":{"per100":91,"counts":[12,24,56,388],"triangles":35308},"resin":{"per100":6,"counts":[12,42,112,588],"triangles":3528},"beetle":{"per100":6,"counts":[26,54,140,848],"triangles":5088},"ant":{"per100":8,"counts":[18,30,98,616],"triangles":4928},"cap":{"per100":9,"counts":[21,51,162,540],"triangles":4860},"snail":{"per100":4,"counts":[18,24,244,706],"triangles":2824},"pebbles":{"per100":76,"counts":[12,32,120,512],"triangles":38912},"feather":{"per100":4,"counts":[12,24,88,546],"triangles":2184},"seed":{"per100":10,"counts":[10,32,86,328],"triangles":3280},"brook":{"per100":1,"counts":[240,1408,7008,35264],"triangles":35264},"perch":{"per100":1,"counts":[36,100,380,2112],"triangles":2112},"poolstone":{"per100":66,"counts":[36,100,380,2112],"triangles":139392},"bridge":{"per100":1,"counts":[48,246,1260,4896],"triangles":4896},"spume":{"per100":30,"counts":[6,24,160,1104],"triangles":33120},"dipper":{"per100":1,"counts":[208,932,4252,20306],"triangles":20306},"sign":{"per100":4,"counts":[5,24,92,362],"triangles":1448},"watercress":{"per100":55,"counts":[16,72,320,1608],"triangles":88440},"damselfly":{"per100":5,"counts":[10,74,294,1730],"triangles":8650}};
kit.audit={"kinds":51,"byLayer":{"giant":3,"middle":8,"floor":21,"tiny":19},"placements":2105,"full":1440155,"ground":32768,"total":1472923,"layers":{"giant":84772,"middle":242646,"floor":840567,"tiny":272170},"out":118777,"verts":1582272,"fringe":997,"counts":[1780,7948,36148,183984],"roles":10};
kit.anchors={"bird":[0.707,0.413085,0.617],"fly":[-0.59,0.191652,1.281]};
for(const [key,p] of Object.entries(pieces)){ Object.assign(p,kit.inventory[key]);p.beside=[...new Set(p.beside.map(k=>pieces[k]?k:"stump").filter(k=>k!==key))] }
return kit;
}
