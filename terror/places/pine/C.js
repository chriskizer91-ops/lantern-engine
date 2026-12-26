// THARIEA  /  PINE WOOD   •   C   THE SUNLIT GAP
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
define('snag','Silver woodpecker snag','giant','dry','sun',32,['pine','bracken','ant'],function build(seed,d){return standard(seed,d,1)});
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
 const {sin,cos,min,max,hypot}=Math;
 kit.ground=function(x,z){
  const k=min(1,max(0,(hypot(x+.33,z-.29)-.67)/1.05)),r=hypot(x,z);
  const t=.046*sin(x*1.44+z*2.12)+.052*cos(z*1.58-.42*x)+.013*sin(6.51*x+1.76*z)*cos(3.25*z)+.006*cos(11.74*z-7*x);
  return k*k*(3-2*k)*(t+.032*max(0,r-2)**1.45+.069*max(0,-z-1))+.46*min(1,max(0,(r-5)/5))*(sin(.53*x+z*.42)+cos(.34*z-x*.62))
 }
}

{
// Clearings. All dimensions are metres. The positive Z side of the
// Digitalis spire carries the bells, so it can be turned toward the gap.
const {PI,sin,cos,sqrt,pow,abs,max,min}=Math,gold=2.39996322973,Y=V(0,1,0);
const radial=a=>V(sin(a),0,cos(a)),cross=a=>V(cos(a),0,-sin(a));
function point(o,a,l,h=0,z=0){return V(o.x+sin(a)*l+cos(a)*z,o.y+h,o.z+cos(a)*l-sin(a)*z)}
function mix(c,p,t){return tint(c).lerp(rgb(p),t)}
function strand(g,path,w,end,c,quality,k='leaf'){
 if(quality>1){g.tube(path,path.map((v,j)=>w+(end-w)*j/(path.length-1)),(t,u)=>tint(c,.76+.24*t+.08*sin(TAU*u)),k,quality);return}
 let prior;
 const b=path[path.length-1].clone().sub(path[0]),side=(abs(b.x)>abs(b.y)?V(0,1,0):V(1,0,0)).cross(b).normalize();
 for(let i=0;i<path.length;i++){
  let t=i/(path.length-1),scale=(w+(end-w)*t)*(quality?1.52:2.33);
  let row=[-1,1].map(s=>g.v(path[i].clone().addScaledVector(side,s*scale),c,k,.5+s*.5,t));
  if(prior)g.quad(prior[0],prior[1],row[1],row[0]);prior=row
 }
}
// A continuous midrib, rolled tips and opposing teeth. UVs follow the rib.
function blade(g,o,a,l,h,w,arch,twist,c,steps,teeth=0,fuzz=false){
 const k='leaf',b=g.v(o,tint(c,.67),k,.5,0);
 let last;
 for(let i=1;i<steps;i++){
  const t=i/steps,s=sin(PI*t),phase=cos(19*t+a*5),f=teeth&&steps>6&&i%2,
   half=w*pow(s,teeth>.17?.73:.85)*(teeth>.17?1.3-.73*t:.79+.37*t)*(f?1-teeth:1),
   x=point(o,a,l*t,h*t+arch*s,w*.34*sin(a*4)*s),fold=w*(.22*s+.059*phase),
   v=(side)=>point(x,a,f?-.033*l:0,-fold+side*half*twist*(2*t-.6)+half*.08*sin(a*3+i+side),side*half),
   L=v(-1),R=v(1),edge=tint(c,.69+.39*t+.054*phase),color=tint(c,1.11+.35*t);
  const rr=[g.v(L,edge,k,0,t),g.v(x,color,k,.5,t),g.v(R,tint(edge,.95+.08*sin(a+i)),k,1,t)];
  if(i===1){g.tri(b,rr[0],rr[1]);g.tri(b,rr[1],rr[2])}
  else {g.quad(last[0],rr[0],rr[1],last[1]);g.quad(last[1],rr[1],rr[2],last[2])}
  if(fuzz&&i%2)for(let s of [-1,1]){
   const root=s===-1?L:R,F=0xc1c897;
   g.tri(g.v(root,F,k),g.v(point(root,a,.00043,0,0),F,k),g.v(point(root,a,.001,.0014,.00087*s),F,k));
  }
  last=rr;
 }
 const tip=g.v(point(o,a,l,h),tint(c,1.31),k,.5,1);
 if(steps===1)g.tri(b,g.v(point(o,a,.46*l,.46*h+arch,w),c,k,1,.41),tip);
 else{g.tri(last[0],tip,last[1]);g.tri(last[1],tip,last[2])}
}
function basal(g,seed,d,flowering){
 const r=rng(seed^822679),a0=TAU*r(),r0=.225+.075*r(),N=flowering?16:19,height=.146+.067*r();
 for(let i=0;i<N;i++){
  const t=i/(N-1),a=a0+i*gold+.17*r(),L=r0*(1-.85*t*t)*(.88+.17*r()),
   h=height*(.083+.92*t)*(.87+.22*r()),w=(.047+.015*r())*(1-.6*t*t),
   c=tint(mix(0x537039,0x87a649,.78*t),.76+.48*r()),
   o=V(0,.002+(flowering?.057:.013)*t,0),twist=(r()-.5)*.75;
  if(!d&&i%2)continue;
  blade(g,o,a,L,h,w,d===0?.033:(.056-.034*t),twist,c,[1,2,flowering?5:6,flowering?16:18][d],.114,d===3);
 }
}
define('rosette','Silver foxglove rosette','floor','either','sun',42,['foxglove','grass','bramble'],function build(seed,d){
 let g=new Geo();basal(g,seed,d,false);return g.done()
});
// Cup-shaped corollas. Their pale throats roll over into a broad lower
// lip. Wine-coloured flecks follow the curvature of each inner petal.
function bell(g,o,a,len,drop,c,d,num){
 const front=radial(a).multiplyScalar(cos(drop)).addScaledVector(Y,-sin(drop)),
   up=radial(a).multiplyScalar(sin(drop)).addScaledVector(Y,cos(drop)),side=cross(a),k='flower';
 const at=(t,x,h)=>o.clone().addScaledVector(front,t*len).addScaledVector(side,x*len).addScaledVector(up,h*len);
 const shell=(t,theta,R,lip=0)=>{
  const b=cos(theta),j=sin(theta),wave=.018*cos(5*theta+.22)+.121*pow(max(0,-b),3)-.037*b;
  return at(t+lip*wave,j*R*(1+.14*b),b*R*1.16+.07*sin(PI*t)-.059*t*t-lip*.034*b*b)
 };
 if(!d){
  g.tri(g.v(at(.012,0,0),tint(c,.68),k),g.v(at(.99,-.31,-.044),tint(c,1.21),k),g.v(at(.97,.29,.04),c,k));return
 }
 const n=[0,3,6,16][d],bands=d===3?[[0,.055],[.27,.132],[.51,.212],[.72,.237],[.915,.203,.24],[1,.218,1],[1.003,.204,.99],[.86,.186],[.72,.217],[.54,.194],[.324,.005]]:
     d===2?[[0,.054],[.42,.187],[.71,.235],[1,.22,1],[.86,.165],[.43,.049]]:[[0,.053],[.58,.209],[1,.21,1]];
 let prev;
 for(let i=0;i<bands.length;i++){
  const [t,R,f=0]=bands[i],row=[],ring=d===3&&(i===5||i===6)?2*n:n;
  for(let j=0;j<ring;j++){
   let b=j*TAU/ring,z=cos(b);
   let interior=d===3?i>=6:d===2?i>=4:false;
   let shade=interior?mix(0x702149,0xffe7e3,min(1,max(0,t*1.7-.35))):tint(c,.73+.29*t+.11*cos(5*b)+.083*z);
   if(t>.91)shade=mix(shade,0xffcbc9,.29+.25*(-z));
   row.push(g.v(shell(t,b,R,f),shade,k,j/ring,t))
  }
  if(prev){
   if(prev.length===ring)for(let j=0;j<ring;j++){const b=(j+1)%ring;g.quad(prev[j],prev[b],row[b],row[j])}
   else for(let j=0;j<n;j++){
    const b=(j+1)%n;
    if(prev.length<ring){
     g.tri(prev[j],prev[b],row[2*j+1]);g.tri(prev[j],row[2*j+1],row[2*j]);g.tri(prev[b],row[2*b],row[2*j+1])
    }else{
     g.tri(prev[2*j+1],row[b],row[j]);g.tri(prev[2*j],prev[2*j+1],row[j]);g.tri(prev[2*j+1],prev[2*b],row[b])
    }
   }
  }
  prev=row
 }
 if(d>=2){
  for(let i=0;i<5;i++){
   const b=TAU*i/5+.31;
   g.tri(g.v(shell(0,b-.98,.055),0x557b3d,'leaf'),g.v(shell(0,b+.98,.055),0x48642b,'leaf'),g.v(shell(.25,b,.167),0xa2ab51,'leaf'))
  }
 }
 if(d===3){
  const r=rng(8411+num);
  // Pale margins echo the wrinkled patches inside each bell. Each
  // pigment island follows the surface of the curved inner throat.
  for(let i=0;i<11;i++){
   const b=PI+((i%4)-1.5)*.61+.13*(r()-.5)+(i>=8?.27:0),
     t=.703+.088*(i/4|0)+r()*.033,w=.018+.012*r(),z=.084+.067*r(),
     pigment=mix(0x7b153f,0xb82a63,.61*r()),phase=r()*TAU;
   const stroke=(angle,scale)=>{
    const h=t+scale*w*sin(angle),
      R=(h<.72?.194+.023*(h-.54)/.18:h<.86?.217-.031*(h-.72)/.14:.186+.018*(h-.86)/.143)-.012;
    return shell(h,b+z*scale*cos(angle),R,h>.86?(h-.86)/.143:0)
   };
   const core=[],halo=[];
   for(let s=0;s<7;s++){
    const angle=phase+TAU*s/7,step=.93+.12*r();
    core.push(g.v(stroke(angle,step*.87),pigment,k));
    halo.push(g.v(stroke(angle,step*1.42),0xfffdf2,k))
   }
   for(let s=0;s<7;s++){
    const t=(s+1)%7;g.quad(halo[s],halo[t],core[t],core[s])
   }
   for(let s=1;s<6;s++)g.tri(core[0],core[s],core[s+1])
  }
  g.tube([at(.50,0,.21),at(.65,0,.138),at(.74,0,.106),at(.805,0,.09)],[.012*len,.009*len,.008*len,.006*len],0xffdc9b,k,3);
  for(const s of [-1,1])g.ball(at(.808,s*.012,.09),[.015*len,.028*len,.022*len],s>0?0xf3aa3f:0xffcd69,k,4,3,[.43,0,-s*.25])
 }
}
define('foxglove','Speckled foxglove','middle','either','sun',37,['rosette','bramble','heather'],function build(seed,d){
 const r=rng(seed^172340),g=new Geo(),H=1.112+.31*r(),a0=TAU*r(),lean=.065+.093*r(),face=.74*(r()-.5),
   colour=mix(0x8731aa,0xe84e8a,r()*.76),head=t=>point(V(),a0,lean*t*t+.018*sin(t*5.7),H*t,.031*sin(t*8)),
   N=[5,9,16,27][d],green=0x688345;
 basal(g,seed,d,true);
 strand(g,Array.from({length:N+1},(_,i)=>head(i/N)),.0076,.00174,green,[0,1,3,6][d]);
 for(let j=0;j<9;j++){
  const a=a0+gold*j,t=.108+.044*j,L=.148-.01*j;
  if(d||j%2===0)blade(g,head(t),a,L,.057,L*.27,.034,.29*cos(a),0x61873a,[1,2,4,10][d],.076)
 }
 for(let j=0;j<24;j++){
  let t=j/23,bud=j>=16,u=.535+.464*t,q=head(u),
   a=face+[1.19,-.16,-1.25,1.03,-.78,0,1.04,-1.21,.764,-.326,-1.06,1.141,-1.24,.48,-.573,1.209][j%16]+.31*(r()-.5),w=(.074-.024*t)*(.91+.16*r()),
   c=mix(tint(colour,.89+.28*r()),0xffafce,t*.39),drop=.67+.115*r()-.39*t-.32*sin(j*6.721),
   o=point(q,a,w*.29,.006+w*.056*t),tip=point(o,a,w*.33,w*.24);
  if(!d&&bud&&j%2===0)continue;
  if(d>=2)strand(g,[q,o],.00162,.0017,green,d===2?0:3);
  if(!bud){
   bell(g,d>=2?o:q,a,d>=2?w:w*1.224,drop,c,d,j+seed)
  }else{
   const s=(1-.64*(j-16)/8)*w*.291;
   if(d<2)g.tri(g.v(q,green,'leaf'),g.v(point(tip,a,0,0,-s),c,'leaf'),g.v(point(tip,a,0,.014,s),c,'leaf'));
   else{
    g.ball(o,[s,s*1.61,s],mix(c,0x809952,(j-16)*.085),'flower',d===3?8:4,d===3?5:2,[.9*cos(a),0,-.9*sin(a)]);
    blade(g,q,a,.022,.022,.004,.001,.1,green,d===3?3:1)
   }
  }
  if(d===3&&j<16)blade(g,q,a+.29,.021,.034,.006,.004,.24,0x8c9747,4)
 }
 return g.done()
});
// A mat of woody heather. Each upright carries a short, crowded raceme
// and tiny overlapping scale leaves on a spray of lateral twigs.
define('heather','Rose-bud heather','floor','dry','sun',50,['bramble','grass','pine'],function build(seed,d){
 const r=rng(seed^510999),g=new Geo(),a0=r()*TAU,h=.306+.113*r(),colour=mix(0x994687,0xe071b5,r()),oak=0x79473c;
 for(let j=0;j<15;j++){
  const a=a0+gold*j+.24*r(),t=j/14,bend=(r()-.5)*.082,H=h*(.54+.48*t)*(.88+.24*r()),L=(.204-.148*t)*(.71+.43*r()),
   base=point(V(),a,L*.141,0),path=u=>point(base,a,L*(1.38*u-.38*u*u),H*(.53*u+.47*u*u),bend*sin(u*PI)),
   c=tint(colour,.76+.52*r()),green=tint(0x5b7131,.63+.51*r()),bract=.0145+.004*r();
  if(!d){
   const x=path(.62);
   g.tri(g.v(base,tint(green,.54),'leaf'),g.v(point(x,a,0,0,-.029),green,'leaf'),g.v(point(x,a,0,0,.029),green,'leaf'));
   g.tri(g.v(point(x,a,0,0,-.019),c,'flower'),g.v(point(x,a,0,0,.019),c,'flower'),g.v(path(1.03),tint(c,1.42),'flower'));
   continue
  }
  const M=[0,2,4,7][d];
  strand(g,Array.from({length:M+1},(_,i)=>path(i/M)),.0033,.00072,oak,d===3?3:1,'bark');
  for(let i=0;i<6;i++){
   const u=.126+.089*i,f=path(u),b=a+i*gold,L2=.047+.021*sin(a+i),
    tip=point(f,b,L2,.051-.004*i);
   if(d>=2){
    strand(g,[f,tip],.0016,.00087,green,1);
    for(let m=0;m<(d===3?8:3);m++){
     const v=m/(d===3?8:3),x=f.clone().lerp(tip,v),side=b+m*gold;
     blade(g,x,side,bract*1.33,.022,.0051,0,0,tint(green,.9+.58*v),1)
    }
   }else blade(g,f,b,L2,.063,.024,0,0,green,1)
  }
  for(let i=0;i<13;i++){
   const u=.603+.397*i/12,az=a+i*gold,p=path(u),s=bract*(.77-.016*i),q=point(p,az,s*.60,s*.38),shade=mix(c,0xffcce1,.28*i/12);
   if(d===1){
    if(i%2===0){g.tri(g.v(point(p,az,0,0,-.011),shade,'flower'),g.v(point(p,az,0,0,.011),shade,'flower'),g.v(point(p,az,.005,.026),tint(shade,1.21),'flower'))}
    continue
   }
   const ring=[];
   let center=g.v(p,tint(shade,.48),'flower'),tip=d===3?g.v(point(q,az,s*.48,s*.53),tint(shade,1.49),'flower'):null,N=d===3?5:3;
   for(let b=0;b<N;b++){
    const x=TAU*b/N;
    ring.push(g.v(point(q,az,s*.56*cos(x),-.31*s*cos(x),s*.68*sin(x)),tint(shade,.86+.31*cos(x)),'flower',b/N,.5))
   }
   for(let b=0;b<N;b++){
    const c=ring[b],e=ring[(b+1)%N];g.tri(center,c,e);
    if(d===3){
     const x=TAU*(b+.5)/N,rim=g.v(point(q,az,s*(.58+.38*cos(x)),s*(.78-.25*cos(x)),s*.45*sin(x)),mix(shade,0xffd8e3,.51),'flower',b/N,1);
     g.tri(c,rim,e);g.tri(c,tip,rim);g.tri(rim,tip,e)
    }
   }
   if(d===3)blade(g,p,az+.71,.006,.009,.003,.002,.3,green,1)
  }
 }
 return g.done()
});
// The rounded drupelets in each blackberry are fixed to a tapered core.
function cluster(g,p,a,d,ripe){
 const c=ripe?0x302139:0x9e2236;
 if(!d){g.tri(g.v(point(p,a,0,.004,-.018),c,'flower'),g.v(point(p,a,0,.004,.018),c,'flower'),g.v(point(p,a,0,-.032),c,'flower'));return}
 const m=point(p,a,0,-.011);
 g.ball(m,[.012,.016,.012],tint(c,.84),'flower',d===3?6:4,d===3?4:d===2?3:2);
 if(d===3)for(let j=0;j<23;j++){
  const t=(j+.35)/23,b=a+j*gold,q=point(m,b,.0105*pow(sin(PI*t),.46),.015*(1-2*t));
  g.ball(q,[.0047,.0045,.0047],mix(c,ripe?0x72527b:0xeb6243,.26+.21*cos(j*17+a)),'flower',4,3);
 }
 if(d>1)for(let s=0;s<5;s++)blade(g,p,a+s*TAU/5,.014,.004,.0045,.003,.08,0x83934b,d===3?2:1)
}
function blossom(g,p,a,d){
 const k='flower',c=0xffeee5;
 if(!d){g.tri(g.v(point(p,a,-.018,-.005,-.02),c,k),g.v(point(p,a,-.018,-.005,.02),c,k),g.v(point(p,a,.021,.02),c,k));return}
 for(let j=0;j<5;j++){
  const b=a+j*TAU/5,q=point(p,b,.013,.003);
  if(d<=2){
   g.tri(g.v(p,0xf9aabc,k),g.v(point(q,b,.006,.002,-.008),c,k),g.v(point(q,b,.006,.002,.008),c,k));continue
  }
  const r=g.v(p,0xe790ab,k,.5,0),x=g.v(q,c,k,.5,.56);
  let prev;
  for(let i=0;i<=6;i++){
   let u=(i/6-.5)*4.6;
   let v=g.v(point(q,b,.007*cos(u),.003+.003*abs(sin(u)),.0075*sin(u)),tint(c,.96+.08*cos(u)),k,.5+.5*sin(u),.67+.32*cos(u));
   if(i)g.tri(prev,v,x);if(!i)g.tri(r,v,x);if(i===6)g.tri(x,v,r);prev=v
  }
 }
 if(d>=2)g.ball(point(p,a,0,.003),[.005,.004,.005],0xf4cf6b,k,d===3?6:3,d===3?3:2)
 if(d===3)for(let j=0;j<12;j++){
  const b=a+j*gold,q=point(p,b,.005,.009+.001*cos(11*b));
  g.tri(g.v(p,0xf6d499,k),g.v(point(p,b,.003,.001,.001),0xf3d47a,k),g.v(q,0xefb642,k))
 }
}
define('bramble','Arching blackberry','middle','either','sun',41,['heather','berry','foxglove'],function build(seed,d){
 const g=new Geo(),r=rng(seed^8960),a0=r()*TAU,H=.546+.142*r();
 for(let j=0;j<3;j++){
  const a=a0+j*2.094+.36*r(),l=.49+.115*r(),h=H-.092*j,bend=r()*.134-.067,cane=tint(0x834939,.77+.44*r()),
   stem=t=>point(V(),a,l*(.39*t+.61*t*t),h*(1.11*sin(2.31*t)-.171*t),bend*sin(5*t));
  const M=[3,5,8,13][d];
  strand(g,Array.from({length:M+1},(_,i)=>stem(i/M)),.006,.0025,cane,[0,1,3,5][d],'bark');
  if(d===3)for(let i=0;i<17;i++){
   const t=.135+.046*i,p=stem(t),q=stem(t+.013),b=a+gold*i,
    u=point(p,b,.015,-.009),x=point(p,b,0,0,.0039),v=point(p,b,0,0,-.0039),k='bark',
    r=g.v(u,0xb57150,k),a1=g.v(x,cane,k),a2=g.v(v,cane,k),a3=g.v(q,cane,k);
   g.tri(a1,a2,r);g.tri(a2,a3,r);g.tri(a3,a1,r)
  }
  for(let i=0;i<6;i++){
   const t=.14+i*.156,p=stem(t),b=a+(i%2?1:-1)*(1.02+r()*.63),
    len=.101+.047*r(),rise=.02+.065*r(),q=point(p,b,.064,rise),C=tint(0x3e6933,.76+r()*.57);
   if(!d)blade(g,p,b,.205,rise,.129,.031,.29,C,1);
   else{
    strand(g,[p,q],.0021,.0014,0x768143,d===3?3:1);
    for(let k=-1;k<=1;k++){
     const z=b+k*1.203,w=k?.046:.053;
     blade(g,q,z,len*(k?.87:1.19),.051*sin(3*b+2*i+k)-.003,w,.023,.39*cos(k+b),tint(C,.95+.145*k),[0,2,5,14][d],.23)
    }
   }
  }
  for(let i=0;i<4;i++){
   const a1=a+(i%2?-1:1)*(.43+.72*r()),u=stem(.61+.13*i),bloom=i<2,
    q=point(u,a1,.054+.019*r(),bloom?.069:.013),p=point(q,a1,.018,bloom?.013:-.042);
   if(d)strand(g,[u,q,p],.0021,.0012,0x799041,d===3?3:1);
   if(bloom)blossom(g,p,a1,d);else cluster(g,p,a1,d,i===3||j===1)
  }
 }
 return g.done()
});
}

{
// The colony. Every thatch fibre, entrance, foot and trail samples the same
// triangular surface. A path winds from crown to forest floor on each arm.
const {sin,cos,atan2,hypot,PI,sqrt,min,max,abs}=Math;
const sat=x=>max(0,min(x,1)),cedars=[0x8d5830,0x71422c,0x9a5027,0xb36938,0x7a4128,0xb4864c,0xb05e30,0x964623,0xc5894a,0x6b4129];
let cache;
function colony(seed,d){
 if(cache&&cache.seed===seed&&cache.d===d)return cache;
 const r=rng(seed^644931),h=.888+r()*.056,w=1.13+.099*r(),p=TAU*r(),u=TAU*r(),v=TAU*r();
 const n=[24,42,74,124][d],m=[10,20,34,56][d],q=TAU/n;
 const radius=a=>w*(1+.048*cos(3*a+p)+.041*sin(2*a-u)+.024*sin(6*a+v)+.012*sin(11*a-p));
 const route=Array.from({length:6},(_,arm)=>[arm*TAU/6+(r()-.5)*(.06+(arm?.28:0)),r()*TAU,r()*TAU,arm%2?1:-1]);
 const throat=[],bars=new Float64Array((m+1)*n),rim=Float64Array.from({length:n},(_,i)=>radius(i*q));
 const road=(arm,t,branch=false)=>{
  const [a,b,c,s]=route[arm];return a+.114*sin(7*t+b)+.038*sin(18*t+c)+.014*sin(37*t-b)+(branch?s*.44*sat((t-.32)*2.9):0)
 };
 function dist(a,t){
  let l=1;
  for(let k=0;k<6;k++){
   let f=abs(a-road(k,t)),z=min(f,abs(f-TAU));
   if(t>.31&&t<.75){let b=abs(a-road(k,t,true));z=min(z,b,abs(b-TAU))}
   l=min(l,z)
  }
  return l*max(.105,t)*w
 }
 for(let j=0;j<=m;j++)for(let i=0;i<n;i++){
  const a=i*q,t=j/m,l=t*rim[i],x=l*sin(a),z=l*cos(a);
  const rug=.026*sin(7*x+2*z+p)*cos(4*z-u)+.018*sin(11*z-6*x+v)+.008*sin(26*x+cos(26*z))*sin(17*z+u)+.005*cos(x*42+u)*sin(z*49+v);
  bars[j*n+i]=h*(1-t**1.82)**1.62 + (.043*sin(a+p)*sin(PI*t))+
    rug*sat(1.3-t) - .072*sat((t-.865)/.135)**2-.006*(1-sat(dist(a,t)*40))*sat(t*10)
 }
 // Barycentric height on the actual triangular faces, including below 1 cm.
 function at(x,z){
  const a=(atan2(x,z)+TAU)%TAU,i=min(n-1,Math.floor(a/q)),k=(i+1)%n,l=hypot(x,z)*m/sin(q);
  const A=sin((i+1)*q-a)*l/rim[i],B=sin(a-i*q)*l/rim[k],T=A+B;
  if(T>=m)return -.072;
  const j=Math.floor(T),s=T-j,a0=j*n+i,b0=j*n+k;
  if(j&&B<j*(1-s))return (1-s-B/j)*bars[a0]+B/j*bars[b0]+s*bars[a0+n];
  const b=(B-j*(1-s))/(j+1);return (1-s)*bars[b0]+(s-b)*bars[a0+n]+b*bars[b0+n]
 }
 function path(arm,t,branch=false){
  const a=road(arm,t,branch),r=t*radius(a),x=r*sin(a),z=r*cos(a);
  return [x,at(x,z),z]
 }
 for(let k=0;k<6;k++)for(let j=0;j<4;j++){
  const t=[.15,.398,.59,.794][j]+.064*(r()-.5);
  throat.push({point:path(k,t,j===2),k,t,width:.009+r()*.0075})
 }
 return cache={seed,d,n,m,rim,bars,radius,at,path,dist,throat}
}
kit.moundPoint=(seed,x,z)=>colony(seed,3).at(x,z);
kit.moundPath=(seed,arm,t,branch=false)=>colony(seed,3).path(arm,t,branch);
define('mound','Wood ant citadel','middle','dry','sun',22,['ant','pine','needles'],function build(seed,d){
 const {n,m,rim,bars,radius,at,path,dist,throat}=colony(seed,d),g=new Geo(),r=rng(seed^5391);
 const Vt=(x,z,dr,col,role='needle',u=0,v=0)=>g.v([x,at(x,z)+dr,z],col,role,u,v);
 const root=g.v([0,bars[0],0],0x704329,'bark');
 let last;
 for(let j=1;j<=m;j++){
  const row=[];
  for(let i=0;i<n;i++){
   const t=j/m,a=i*TAU/n,x=t*rim[i]*sin(a),z=t*rim[i]*cos(a);
   const age=.84+.15*cos(7*a+6*t)+.12*cos(13*a-7*t);
   let c=tint(d<2?0x915632:0x774128,(.7+.6*r())*(1.13-.46*t)*age*(.89+.11*sat(dist(a,t)*47)));
   row.push(g.v([x,bars[j*n+i],z],c,'bark',i/n,t))
  }
  for(let i=0;i<n;i++){
   const k=(i+1)%n;
   if(!last)g.tri(root,row[i],row[k]);
   else g.quad(last[i],row[i],row[k],last[k])
  }
  last=row
 }
 // Scuffed trails fork at the shoulder. Dark humus shows beneath the straw.
 if(d>1)for(let k=0;k<6;k++)for(let f=0;f<2;f++){
  const z=rng(seed^((k*2+f)*32019+5410));let old;
  const lim=(f?.75:.92),start=f?.315:.125,N=d===3?(f?28:52):(f?9:18);
  for(let i=0;i<=N;i++){
   const t=start+(lim-start)*i/N,[x,y,w]=path(k,t,!!f),[a,b,c]=path(k,t+.0008,!!f),len=hypot(x-a,w-c);
   const width=(.006+.009*z())*(.26+.74*sat((N-i)/6))*sat((i+.04)/3),dx=(c-w)/len*width,dz=(x-a)/len*width;
   const colors=[0x703f22,0x52341e,0x60351f,0x472717];
   const row=[-1,0,1].map(v=>Vt(x+dx*v,w+dz*v,.0011,abs(v)?0x744225:colors[Math.floor(z()*4)],'bark'));
   if(old)for(let j=0;j<2;j++)g.quad(old[j],old[j+1],row[j+1],row[j]);old=row
  }
 }
 // Raised collars around inset black galleries, each with a splintered lip.
 if(d)for(const [i,e] of throat.entries()){
  if(d===1&&i%2)continue;
  const q=rng(seed+i*4091),[x,y,z]=e.point,N=[0,5,7,13][d],w=e.width;
  let last;
  const ring=Array.from({length:N},()=>.76+.39*q());
  const layers=[[.004,.0017,0x160d0c],[.62,.002,0x100907],[.77,.008,0x281813],[.94,.012,0x8b512a],[1.23,.008,0xaa6938],[1.72,.0001,0x76442a]];
  for(let j of [[0],[0,2,5],[0,2,3,5],[0,1,2,3,4,5]][d]){
   const [rad,dy,c]=layers[j],row=[];
   for(let b=0;b<N;b++){
    const a=TAU*b/N,t=ring[b]*rad*w;
    row.push(Vt(x+t*sin(a),z+.8*t*cos(a),dy*(1+.24*q()),tint(c,.66+.6*q()),'bark'))
   }
   if(last)for(let b=0;b<N;b++)g.quad(last[b],row[b],row[(b+1)%N],last[(b+1)%N]);last=row
  }
 }
 function clear(x,z,h){
  for(let {point:p,width} of throat)if(abs(p[0]-x)<width+h&&abs(p[2]-z)<width+h)return false;
  return true
 }
 // Individual rust, honey and umber needles. Width, ridges and snapped tips
 // vary, but the first needles have the same positions at each resolution.
 let seedstraw=rng(seed^468839);
 for(let j=0;j<[24,461,3280,15030][d];j++){
  const s=seedstraw,a=s()*TAU,t=sqrt(s())*.941,l=t*radius(a),x=l*sin(a),z=l*cos(a);
  const b=TAU*s(),dx=sin(b),dz=cos(b),len=.026+.076*s(),f=s(),q=s(),c=cedars[Math.floor(s()*cedars.length)],bend=(s()-.5)*.014;
  const width=(.00078+.0015*f)*[3,2.15,1.47,1][d],widthZ=-dz*width,widthX=dx*width;
  if(dist(a,t)<.011+.003*f||!clear(x,z,.006))continue;
  const x1=x-dx*len*.5,z1=z-dz*len*.5,x2=x+dx*len*.5,z2=z+dz*len*.5;
  const A=Vt(x1,z1,.0016,tint(c,.59),'needle',.5,0),B=Vt(x+widthZ+bend*dz,z+widthX-bend*dx,.0015+.004*q,c,'needle',0,.48);
  const C=Vt(x2,z2,.003+.002*f,tint(c,1.19),'needle',.5,1);
  if(d<=1){g.tri(A,B,C);continue}
  const D=Vt(x-widthZ+bend*dz,z-widthX-bend*dx,.002+.004*q,tint(c,.79),'needle',1,.48);
  if(d===2||j%2)g.quad(A,D,C,B);
  else{
   const M=Vt(x+bend*dz,z-bend*dx,.0029+.0048*q,tint(c,1.25),'needle',.5,.48);
   g.tri(A,D,M);g.tri(D,C,M);g.tri(C,B,M);g.tri(B,A,M)
  }
 }
 // Resin scales, bits of twig and the curved shingle-like plates of pine cones.
 const q=rng(seed^716039);
 for(let i=0;i<[0,36,155,476][d];i++){
  const a=q()*TAU,t=sqrt(q())*.922,l=t*radius(a),x=l*sin(a),z=l*cos(a),b=q()*TAU,L=.012+.036*q(),W=L*(.13+.24*q());
  const c=cedars[Math.floor(q()*cedars.length)],v=q();
  if(dist(a,t)<.017||!clear(x,z,.016))continue;
  function pt(h,m,dy){let X=x+cos(b)*L*h+sin(b)*W*m,Z=z+sin(b)*L*h-cos(b)*W*m;return [X,at(X,Z)+dy,Z]}
  if(v<.26&&d>1){
   g.tube([pt(-1,.05,.004),pt(.05,.19,.008),pt(1,-.11,.004)],[.0031,.0027,.0016],tint(c,.74),'bark',d+1,d===3)
  }else{
   let old;
   for(let h of d>2?[-.55,.29,.43,.57]:[-.51,.47]){
    const row=[-1,0,1].map(m=>g.v(pt(h,m,h<0?.001:.009+.008*h-.003*abs(m)),tint(c,.66+.43*h+.12*m+(h===.43?.32:0)),'wood',m*.5+.5,h+.5));
    if(old)for(let j=0;j<2;j++)g.quad(old[j],row[j],row[j+1],old[j+1]);old=row
   }
  }
 }
 // Workers around the doors. The separate hero wood-ant model can join
 // them anywhere using kit.moundPath(seed,arm,t[,fork]).
 if(d>1)for(let j=0;j<(d===3?92:22);j++){
  const f=rng(seed+j*9793),k=j%6,t=.109+.72*f(),fork=t>.36&&t<.7&&f()>.63;
  const [X,Y,Z]=path(k,t,fork),x=X+.014*(f()-.5),z=Z+.014*(f()-.5),[x2,,z2]=path(k,t+.005,fork);
  if(!clear(x,z,.003)||k<3&&!fork&&Math.abs(t-.13-.0712*Math.round((t-.13)/.0712))<.013)continue;
  let b=atan2(z2-Z,x2-X)+(f()>.48?PI:0)+(f()-.5)*.95,s=.83+.44*f();
  const loc=(h,w,dy)=>{let a=x+s*(h*cos(b)-w*sin(b)),c=z+s*(h*sin(b)+w*cos(b));return [a,at(a,c)+dy*s+.0011,c]};
  for(let [h,W,H,c] of [[-.003,.00229,.00152,0x291416],[.00051,.00159,.00098,0x9d3918],[.0034,.0014,.00127,0x582919]]){
   let p=loc(h,0,.00167);
   g.ball(p,[s*W,s*H,s*H],c,'creature',d===3?5:3,d===3?3:2,[0,-b,0])
  }
  if(d===3)g.tube([-.003,.00052,.0034].map(v=>loc(v,0,.00164)),[.00058,.00072,.00041],0x622114,'creature',4);
  if(d===3)for(let side of [-1,1]){
   for(let i=-1;i<=1;i++){
    const foot=loc(i*.00356,side*.0032,.0001),knee=loc(i*.0024,side*.00234,.00184);
    const a=g.v(loc(i*.00121,0,.00138),0x481c10,'creature'),b=g.v(knee,0x482511,'creature'),c=g.v(foot,0x321816,'creature'),e=g.v([knee[0]+.0003,knee[1]+.00018,knee[2]],0x442511,'creature');
    g.tri(a,b,e);g.tri(b,c,e)
   }
   g.tri(g.v(loc(.0043,.0003*side,.00148),0x281211,'creature'),g.v(loc(.0044,.00047*side,.00167),0x47241a,'creature'),g.v(loc(.0065,.0018*side,.00267),0x281211,'creature'))
  }
 }
 return g.done()
})
}
{
// Window gnats in fresh sap. Wings fold back along X and meet at the thorax.
// A captured individual follows the curved interior just under the glaze.
const {sin,cos,abs,max,min,sqrt,PI}=Math;
function gnat(seed,d,sealed){
 const g=new Geo(),r=rng(seed^77675),len=.0072+.0019*r(),a=len*.5,W=.56+.28*r(),H=.0019;
 const pigment=sealed?0x582511:0x306464,ink=sealed?0x492313:0x191d22,wing=sealed?0xad4f16:0xa9c1bb,k='creature';
 const n=[3,4,7,11][d],m=[2,2,3,6][d];
 g.ball([-.344*a,H,0],[a*.61,a*.266,a*.281],ink,k,n,m,[0,0,.124]);
 g.ball([.263*a,H+.00026,0],[a*.33,a*.344,a*.358],pigment,k,n,m);
 g.ball([.736*a,H,0],[a*.242,a*.269,a*.313],ink,k,n,m);
 for(let sign of [-1,1]){
  const sway=r()*.24+.35;
  function at(t,m){
   const bend=sin(t*PI),w=(t<1?.12+bend**.54:.018);
   return [a*(.31-t*1.575-.114*m*w),H+.00043+a*(.14+t*sway*.38+bend*.067-.052*m*m),sign*a*(.25+t*W*1.49+.362*m*w)]
  }
  const N=[0,2,5,10][d];let prev;
  if(!N){
   g.tri(g.v(at(0,0),wing,k),g.v(at(1,0),wing,k),g.v(at(.62,1),wing,k))
  }else for(let i=0;i<=N;i++){
   const t=i/N,row=(d===3?[-1,-.46,.17,.78,1]:[-1,1]).map(b=>g.v(at(t,b),tint(wing,.86+.29*cos(b*3+t*4)),k,(b+1)/2,t));
   if(prev)for(let j=0;j<row.length-1;j++)g.quad(prev[j],row[j],row[j+1],prev[j+1]);prev=row
  }
  if(d>1){
   const eye=[a*.746,H+a*.081,a*.229*sign];
   g.ball(eye,[a*.193,a*.207,a*.169],sealed?0x8c3312:0x9c4129,k,d+3,d+1);
   if(d===3)g.ball([eye[0]+a*.054,eye[1]+a*.182,eye[2]+a*.046*sign],[.000109,.000077,.000104],0xffda90,k,4,2)
  }
  if(d>=1)for(let i=-1;i<=1;i++){
   const X=a*(.19+.19*i),u=a*(.72*i+.059*(r()-.5)),w=sign*a;
   const b=[X,H,w*.19],K=[X+u*.44,H+.00042,w*.56],t=[X+u,0,.77*w];
   if(d===3)g.tube([b,K,t,[X+u-.00032,.00005,.91*w]],[.000129,.000091,.000035,.000012],ink,k,3);
   else g.tri(g.v(b,ink,k),g.v(K,ink,k),g.v(t,ink,k))
  }
  if(d===3){
   g.tube([[.91*a,H,.057*a*sign],[1.04*a,H+.0004,.147*a*sign],[1.127*a,H+.0008,.254*a*sign]],[.000071,.000045,.000014],ink,k,3);
   for(const line of [[0,.1,.48,.73,.85],[0,-.21,-.39,-.56,-.97],[0,.0,.07,.146,.27]]){
    g.tube(line.map((v,i)=>{const p=at(i*.247,v);p[1]+=.00001;return p}),[.000053,.000039,.000032,.000018,.000008],sealed?0x68240c:0x4a5247,k,3)
   }
  }
 }
 if(d===3)for(let i=0;i<3;i++){
   const p=[],x=i*.171-.596,w=sqrt(1-((x+.344)/.61)**2);
   for(let j=0;j<=7;j++){let b=j*PI/7;p.push([a*x,H+a*(.28*w*sin(b)+.124*(x+.344)),a*.282*w*cos(b)])}
   g.tube(p,.000053,sealed?0x9e481e:0x91804c,k,3)
 }
 return g
}
define('fly','Iridescent window gnat','tiny','either','sun',90,['amber','pine','resin'],function build(seed,d){return gnat(seed,d,false).done()});
define('amber','Amber with captive gnats','floor','dry','sun',90,['pine','fly','resin'],function build(seed,d){
 const g=new Geo(),r=rng(seed^35131),p=r()*TAU,H=.204+.017*r(),w=.014+r()*.0024;
 const curve=[[0,.006,.68],[.012,.54,.7],[.042,.867,.8],[.098,1.,.872],[.134,.968,.852],[.191,.64,.59],[.264,.39,.41],[.371,.317,.35],[.391,.45,.33],[.444,.304,.37],[.585,.371,.32],[.681,.239,.31],[.746,.373,.33],[.891,.557,.41],[.932,.85,.44],[.976,.73,.31],[1,.012,.29]];
 const points=[[0,0,H,w,0],[-.027,.066,H-.072,.008,-.003],[.025,.029,H-.037,.0088,.002],[-.016,.123,H-.137,.006,-.001],[.013,.128,H-.126,.005,-.002],[.035,.113,H-.117,.0039,.0]];
 function surface(c,t,theta){
  let j=1;while(j<curve.length-1&&curve[j][0]<t)j++;
  const [x,y,h,W,o]=points[c],a=curve[j-1],b=curve[j],f=(t-a[0])/(b[0]-a[0]),rw=W*(a[1]+(b[1]-a[1])*f);
  const u=t*t*(3-2*t),cx=x+W*(.248*sin(13*t+c+p)+.147*cos(22*t+c-p))*min(1,t*2.16)-u*x*.29;
  const swell=1+.063*sin(4*theta+8*t+p)+.028*sin(11*theta-16*t+c);
  const cz=o+W*(a[2]+(b[2]-a[2])*f)+.0015;
  return [cx+rw*swell*sin(theta),y+t*h,cz+rw*swell*cos(theta)]
 }
 function resin(pt,color,u=0,v=0){return g.v(pt,color,'water',12+u,v)}
 for(let c=0;c<[2,3,5,6][d];c++){
  const n=c?[3,4,7,11][d]:[4,7,12,26][d];
  const samples=d===0?[0,.098,.264,.681,.932,1]:d===1?[0,.042,.098,.191,.264,.444,.585,.746,.932,1]:curve.map(x=>x[0]);
  if(!c&&d===3)for(let j=samples.length-1;j>0;j--)samples.splice(j,0,(samples[j]+samples[j-1])*.5);
  let last;
  for(let t of samples){
   let row=[];
   for(let i=0;i<n;i++){
    let a=i*TAU/n,glow=.5+.5*sin(a*2.27+3*t+.61*c+.28*sin(t*17+p)),edge=max(0,cos(a));
    const col=tint(0x8c3211).lerp(rgb(0xffa516),min(.97,.21+.42*edge+.38*glow));
    col.lerp(rgb(0xffdf77),(.65*max(0,cos(a+.85))**28+.8*max(0,cos(a-1.23))**23)*(.53+.34*sin(t*23+p)));
    col.multiplyScalar(.83+.21*sin(8*t-1.12*a)+.18*glow);
    row.push(resin(surface(c,t,a),col,i/n,t))
   }
   if(last)for(let i=0;i<n;i++)g.quad(last[i],last[(i+1)%n],row[(i+1)%n],row[i]);last=row
  }
 }
 if(d>=2)for(let j=0;j<2;j++){
  const c=j?2:0,T=j?.118:.109,angle=j?-1.04:.71,s=j?.773:1.16,h=points[c][2],f=gnat(seed+176*j,d===2?1:j?2:3,true);
  const first=g.roles.length;
  for(let i=0;i<f.roles.length;i++){
   const x=f.pos[i*3]*s,y=f.pos[i*3+1],z=f.pos[i*3+2]*s,t=T+(sin(angle)*x+cos(angle)*z)/h;
   const q=surface(c,t,0),a=(x*cos(angle)-z*sin(angle))/points[c][3];
   const loc=surface(c,t,a);loc[2]+=y*.27+.00027;
   const color=new THREE.Color().fromArray(f.col,i*3).lerp(rgb(0xcd5e12),.048);
   g.v(loc,color,'creature',f.uv[2*i],f.uv[2*i+1]);
  }
  for(let i=0;i<f.idx.length;i+=3)g.tri(first+f.idx[i],first+f.idx[i+1],first+f.idx[i+2])
 }
 if(d===3){
  // A few trapped air bubbles and narrow streaks of reflected sky.
  for(let j=0;j<42;j++){
   const c=j%3,t=.018+r()*.91,a=r()*2.65-1.4,pos=surface(c,t,a),s=.00029+.00077*r();
   const b=g.roles.length;
   g.ball(pos,[s*.73,s*(.81+r()*.85),s*.63],j%3?0xffdd61:0xfff9ca,'water',5,3);
   for(let i=b;i<g.roles.length;i++)g.uv[i*2]+=12
  }
  for(let j=0;j<12;j++){
   const c=j%3,a=j<6?-.77:1.08,t=j%2?.04:.31+r()*.37,len=j%2?.108:.189;
   let prev;
   for(let k=0;k<=9;k++){
    const t0=t+len*k/9,angle=a+.081*sin(t0*14+p),w=.003+.052*sin(k*PI/9),row=[];
    for(let side of [-1,1]){
     const q=surface(c,t0,angle+w*side);q[2]+=.00019;
     row.push(resin(q,j%2?0xfff9c3:0xffda65,.5,t0))
    }
    if(prev)g.quad(prev[0],prev[1],row[1],row[0]);prev=row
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
{"piece":"snag","x":-1.13,"z":-1.644,"turn":0.355,"scale":1.078,"seed":247},
{"piece":"pine","x":1.834,"z":-0.04,"turn":0,"scale":1.01,"seed":771},
{"piece":"lean","x":-3.381,"z":0.485,"turn":2.92,"scale":0.95,"seed":527},
{"piece":"pine","x":2.728,"z":-3.651,"turn":-0.67,"scale":0.92,"seed":891},
{"piece":"mound","x":-0.33,"z":0.29,"turn":0,"scale":1,"seed":247,"y":0},
{"piece":"stump","x":-2.693,"z":2.58,"turn":0.793,"scale":0.82,"seed":693},
{"piece":"boulder","x":-2.367,"z":-1.51,"turn":4.704768,"scale":1.01,"seed":1010904},
{"piece":"boulder","x":2.7,"z":1.41,"turn":1.292927,"scale":0.69,"seed":322577},
{"piece":"boulder","x":-3.52,"z":-2.72,"turn":0.452289,"scale":0.98,"seed":8884269},
{"piece":"sapling","x":-0.066,"z":-1.973,"turn":4.84817,"scale":1.42,"seed":2147277},
{"piece":"sapling","x":0.74,"z":-1.603,"turn":4.910502,"scale":0.88,"seed":5379214},
{"piece":"sapling","x":0.48,"z":-2.785,"turn":1.942483,"scale":1.64,"seed":5774674},
{"piece":"sapling","x":-0.586,"z":-2.633,"turn":2.726816,"scale":1.13,"seed":6765552},
{"piece":"sapling","x":1.86,"z":-2.26,"turn":3.625358,"scale":1.27,"seed":6356864},
{"piece":"sapling","x":-2.41,"z":-0.32,"turn":4.584885,"scale":0.87,"seed":2433012},
{"piece":"sapling","x":-3.16,"z":-1.76,"turn":4.133105,"scale":1.29,"seed":234975},
{"piece":"sapling","x":-2.11,"z":1.53,"turn":6.119671,"scale":1.13,"seed":771686},
{"piece":"sapling","x":3.19,"z":1.806,"turn":3.878638,"scale":1.19,"seed":6554884},
{"piece":"sapling","x":-1.497,"z":-0.79,"turn":1.063212,"scale":0.69,"seed":2870728},
{"piece":"bramble","x":-1.878,"z":0.29,"turn":5.017902,"scale":1,"seed":8440223},
{"piece":"bramble","x":0.896,"z":-0.96,"turn":5.67036,"scale":1,"seed":6217828},
{"piece":"bramble","x":-1.769,"z":1.25,"turn":4.186232,"scale":0.83,"seed":8254940},
{"piece":"bramble","x":1.661,"z":1.44,"turn":1.952456,"scale":0.88,"seed":2571815},
{"piece":"bramble","x":-2.554,"z":-2.262,"turn":4.115136,"scale":0.93,"seed":8577239},
{"piece":"bramble","x":2.161,"z":2.139,"turn":0.425809,"scale":0.84,"seed":5914949},
{"piece":"foxglove","x":-1.558,"z":0.659,"turn":0.29,"scale":1.041,"seed":247},
{"piece":"foxglove","x":-1.25,"z":1.129,"turn":0.738,"scale":0.813,"seed":7287595},
{"piece":"foxglove","x":-1.912,"z":0.941,"turn":-0.116,"scale":1.239,"seed":1804709},
{"piece":"foxglove","x":0.989,"z":0.437,"turn":-0.528,"scale":0.994,"seed":8361383},
{"piece":"foxglove","x":1.127,"z":0.859,"turn":0.294,"scale":0.881,"seed":5011858},
{"piece":"foxglove","x":1.117,"z":-0.639,"turn":0.25,"scale":1.068,"seed":1469565},
{"piece":"foxglove","x":-0.484,"z":-1.01,"turn":0.859,"scale":0.912,"seed":6887792},
{"piece":"foxglove","x":1.691,"z":2.466,"turn":0.57,"scale":1.132,"seed":1837819},
{"piece":"foxglove","x":-2.334,"z":2.038,"turn":0.16,"scale":0.891,"seed":3789685},
{"piece":"berry","x":1.062,"z":1.778,"turn":4.653987,"scale":0.867,"seed":2438877},
{"piece":"berry","x":-1.767,"z":-0.635,"turn":4.112203,"scale":0.94,"seed":1226071},
{"piece":"berry","x":1.58,"z":-1.589,"turn":5.086837,"scale":1.08,"seed":3739015},
{"piece":"fern","x":-2.763,"z":-0.848,"turn":3.040745,"scale":0.89,"seed":6796878},
{"piece":"fern","x":2.77,"z":0.359,"turn":0.948658,"scale":1.049,"seed":7376218},
{"piece":"fern","x":-1.909,"z":-2.36,"turn":5.883659,"scale":1.15,"seed":3591657},
{"piece":"bracken","x":-2.344,"z":1.407,"turn":5.551549,"scale":1.029,"seed":6455479},
{"piece":"bracken","x":0.403,"z":-1.135,"turn":1.408485,"scale":1.014,"seed":8883864},
{"piece":"bracken","x":1.574,"z":0.883,"turn":5.486264,"scale":0.819,"seed":8453672},
{"piece":"heather","x":-0.882,"z":1.576,"turn":0.562476,"scale":0.94,"seed":3955894},
{"piece":"heather","x":-1.198,"z":1.687,"turn":5.241857,"scale":1.09,"seed":6771356},
{"piece":"heather","x":0.754,"z":1.285,"turn":3.910189,"scale":1.11,"seed":2663250},
{"piece":"heather","x":0.944,"z":1.173,"turn":1.976712,"scale":0.96,"seed":1818561},
{"piece":"heather","x":0.62,"z":1.601,"turn":5.805963,"scale":0.79,"seed":8333293},
{"piece":"heather","x":1.387,"z":1.27,"turn":1.464493,"scale":0.891,"seed":6340185},
{"piece":"heather","x":-1.599,"z":-0.093,"turn":4.047198,"scale":1.249,"seed":1742120},
{"piece":"heather","x":-0.88,"z":-0.914,"turn":2.034523,"scale":1.07,"seed":3127113},
{"piece":"heather","x":1.18,"z":1.626,"turn":1.11286,"scale":1.21,"seed":6676076},
{"piece":"heather","x":-1.513,"z":1.426,"turn":3.890759,"scale":0.97,"seed":8377117},
{"piece":"heather","x":-0.838,"z":2.319,"turn":2.283913,"scale":0.91,"seed":5704637},
{"piece":"rosette","x":0.023,"z":1.888,"turn":3.765565,"scale":1,"seed":2061250},
{"piece":"rosette","x":0.359,"z":1.63,"turn":2.309385,"scale":0.847,"seed":8571801},
{"piece":"rosette","x":-0.672,"z":1.498,"turn":0.320946,"scale":0.88,"seed":8660138},
{"piece":"rosette","x":0.783,"z":1.97,"turn":2.802146,"scale":1.13,"seed":6653014},
{"piece":"bracket","x":-2.929569,"z":2.780839,"turn":-0.85,"scale":0.822241,"seed":6005916,"host":"stump","y":0.366956},
{"piece":"bracket","x":-2.773638,"z":2.88033,"turn":-0.06,"scale":0.676167,"seed":8348563,"host":"stump","y":0.452804},
{"piece":"bracket","x":-2.505428,"z":2.835373,"turn":0.73,"scale":0.771482,"seed":3530844,"host":"stump","y":0.522132},
{"piece":"ant","x":-0.340114,"z":0.456484,"turn":1.646148,"scale":1.18,"seed":7003743,"y":0.866652,"host":"mound","normal":[0.101695,0.961294,0.25607]},
{"piece":"ant","x":-0.347404,"z":0.54796,"turn":4.380998,"scale":1.18,"seed":5683657,"y":0.835292,"host":"mound","normal":[0.232045,0.922413,0.308721]},
{"piece":"ant","x":-0.350689,"z":0.638763,"turn":4.927975,"scale":1.18,"seed":8675008,"y":0.802992,"host":"mound","normal":[0.092227,0.861643,0.499064]},
{"piece":"ant","x":-0.358396,"z":0.730312,"turn":2.859379,"scale":1.18,"seed":601637,"y":0.741598,"host":"mound","normal":[0.019611,0.765764,0.642822]},
{"piece":"ant","x":-0.338726,"z":0.816888,"turn":0.917122,"scale":1.18,"seed":5925972,"y":0.673286,"host":"mound","normal":[-0.100551,0.70996,0.697027]},
{"piece":"ant","x":-0.267965,"z":0.892498,"turn":0.59412,"scale":1.18,"seed":8109434,"y":0.593406,"host":"mound","normal":[-0.002344,0.666188,0.74578]},
{"piece":"ant","x":-0.233862,"z":0.97502,"turn":1.902166,"scale":1.18,"seed":4869464,"y":0.505339,"host":"mound","normal":[0.006198,0.670495,0.741888]},
{"piece":"ant","x":-0.21257,"z":1.060328,"turn":5.095434,"scale":1.18,"seed":4460874,"y":0.399733,"host":"mound","normal":[0.093313,0.704198,0.703845]},
{"piece":"ant","x":-0.258518,"z":1.161138,"turn":5.333865,"scale":1.18,"seed":4547816,"y":0.307794,"host":"mound","normal":[0.221078,0.680743,0.698365]},
{"piece":"ant","x":-0.270796,"z":1.253891,"turn":5.237032,"scale":1.18,"seed":100430,"y":0.217758,"host":"mound","normal":[0.104305,0.734629,0.670404]},
{"piece":"ant","x":-0.265269,"z":1.342915,"turn":2.021354,"scale":1.18,"seed":2826337,"y":0.129159,"host":"mound","normal":[0.122112,0.695532,0.708043]},
{"piece":"ant","x":-0.210795,"z":0.402607,"turn":2.145811,"scale":1.18,"seed":2743936,"y":0.889835,"host":"mound","normal":[0.100591,0.922105,0.373636]},
{"piece":"ant","x":-0.13953,"z":0.459021,"turn":1.059672,"scale":1.18,"seed":4271001,"y":0.833198,"host":"mound","normal":[0.164319,0.938871,0.302524]},
{"piece":"ant","x":-0.053283,"z":0.494995,"turn":0.31869,"scale":1.18,"seed":8662391,"y":0.796439,"host":"mound","normal":[0.218666,0.854023,0.472048]},
{"piece":"ant","x":0.031024,"z":0.52531,"turn":6.249206,"scale":1.18,"seed":1268673,"y":0.732387,"host":"mound","normal":[0.632031,0.767028,0.110479]},
{"piece":"ant","x":0.103409,"z":0.579411,"turn":1.248071,"scale":1.18,"seed":7151463,"y":0.665621,"host":"mound","normal":[0.668042,0.701092,0.249378]},
{"piece":"ant","x":0.188832,"z":0.603059,"turn":1.633818,"scale":1.18,"seed":2373322,"y":0.574867,"host":"mound","normal":[0.640112,0.683054,0.351701]},
{"piece":"ant","x":0.270673,"z":0.633496,"turn":1.352159,"scale":1.18,"seed":463052,"y":0.479254,"host":"mound","normal":[0.674932,0.696724,0.242986]},
{"piece":"ant","x":0.359925,"z":0.642506,"turn":0.979036,"scale":1.18,"seed":6456435,"y":0.389724,"host":"mound","normal":[0.675916,0.663563,0.320659]},
{"piece":"ant","x":0.422489,"z":0.725856,"turn":0.017713,"scale":1.18,"seed":3256541,"y":0.281875,"host":"mound","normal":[0.734615,0.637188,0.233094]},
{"piece":"ant","x":0.456973,"z":0.863364,"turn":2.610725,"scale":1.18,"seed":4491885,"y":0.184829,"host":"mound","normal":[0.604622,0.702314,0.37575]},
{"piece":"ant","x":0.498112,"z":0.963051,"turn":1.160742,"scale":1.18,"seed":8025273,"y":0.105302,"host":"mound","normal":[0.498294,0.797522,0.340091]},
{"piece":"ant","x":-0.187824,"z":0.218096,"turn":4.629484,"scale":1.18,"seed":5793103,"y":0.894457,"host":"mound","normal":[0.393971,0.797751,-0.456486]},
{"piece":"ant","x":-0.123209,"z":0.166691,"turn":1.645642,"scale":1.18,"seed":6768092,"y":0.829128,"host":"mound","normal":[0.432893,0.649614,-0.624984]},
{"piece":"ant","x":-0.035465,"z":0.135831,"turn":4.104414,"scale":1.18,"seed":5180849,"y":0.745849,"host":"mound","normal":[0.451082,0.709185,-0.541831]},
{"piece":"ant","x":0.062659,"z":0.122014,"turn":5.686946,"scale":1.18,"seed":7453734,"y":0.652106,"host":"mound","normal":[0.609369,0.746101,-0.268333]},
{"piece":"ant","x":0.155641,"z":0.109726,"turn":3.226362,"scale":1.18,"seed":458573,"y":0.581228,"host":"mound","normal":[0.517481,0.83782,-0.173988]},
{"piece":"ant","x":0.245762,"z":0.096998,"turn":1.872908,"scale":1.18,"seed":8843143,"y":0.515423,"host":"mound","normal":[0.653772,0.746979,-0.120846]},
{"piece":"ant","x":0.327791,"z":0.061846,"turn":3.734924,"scale":1.18,"seed":3097111,"y":0.438503,"host":"mound","normal":[0.48801,0.83138,-0.265806]},
{"piece":"ant","x":0.426272,"z":0.088796,"turn":1.577143,"scale":1.18,"seed":4998161,"y":0.370064,"host":"mound","normal":[0.680667,0.728976,-0.072708]},
{"piece":"ant","x":0.51426,"z":0.079728,"turn":1.799378,"scale":1.18,"seed":4033458,"y":0.286925,"host":"mound","normal":[0.703265,0.677949,-0.214017]},
{"piece":"ant","x":0.595611,"z":0.032455,"turn":4.297473,"scale":1.18,"seed":5706059,"y":0.197823,"host":"mound","normal":[0.583178,0.793108,-0.175739]},
{"piece":"ant","x":0.65349,"z":-0.08126,"turn":1.43658,"scale":1.18,"seed":8643064,"y":0.102066,"host":"mound","normal":[0.49631,0.831136,-0.250778]},
{"piece":"amber","x":1.714164,"z":0.287275,"turn":-0.351,"scale":1.12,"seed":573013,"host":"pine","y":1.114987},
{"piece":"amber","x":1.703376,"z":0.296779,"turn":-0.37,"scale":0.59,"seed":5034663,"host":"pine","y":1.362437},
{"piece":"amber","x":1.783861,"z":0.313235,"turn":-0.141,"scale":0.887,"seed":2463597,"host":"pine","y":0.838247},
{"piece":"amber","x":1.96202,"z":0.333754,"turn":0.33,"scale":0.77,"seed":2763539,"host":"pine","y":1.549287},
{"piece":"fly","x":-1.562727,"z":0.689812,"turn":4.124606,"scale":1.07,"seed":3308229,"host":"foxglove","y":1.065467},
{"piece":"fly","x":-1.204734,"z":1.146502,"turn":1.991737,"scale":1.07,"seed":2574451,"host":"foxglove","y":0.781239},
{"piece":"fly","x":-1.867599,"z":1.062367,"turn":1.163253,"scale":1.07,"seed":7127808,"host":"foxglove","y":1.192004},
{"piece":"fly","x":0.925767,"z":0.473113,"turn":2.109489,"scale":1.07,"seed":6853117,"host":"foxglove","y":1.091233},
{"piece":"ant","x":-0.195325,"z":1.514,"turn":2.1,"scale":1.107189,"seed":7462061},
{"piece":"ant","x":-0.108044,"z":1.546,"turn":2.579426,"scale":1.185591,"seed":965711},
{"piece":"ant","x":-0.035653,"z":1.578,"turn":2.941471,"scale":0.936697,"seed":6773091},
{"piece":"ant","x":-0.004218,"z":1.61,"turn":3.097495,"scale":0.855079,"seed":7644083},
{"piece":"ant","x":-0.007327,"z":1.642,"turn":3.009297,"scale":0.959783,"seed":6372463},
{"piece":"ant","x":-0.051623,"z":1.674,"turn":2.698472,"scale":1.170118,"seed":5649999},
{"piece":"ant","x":-0.133869,"z":1.706,"turn":2.24112,"scale":1.09503,"seed":1820413},
{"piece":"ant","x":-0.225185,"z":1.738,"turn":1.749217,"scale":1.023082,"seed":3557338},
{"piece":"ant","x":-0.306971,"z":1.77,"turn":1.343198,"scale":1.175643,"seed":1138860},
{"piece":"ant","x":-0.354022,"z":1.802,"turn":1.12247,"scale":0.964975,"seed":1535234},
{"piece":"ant","x":-0.362332,"z":1.834,"turn":1.141076,"scale":1.177208,"seed":1913800},
{"piece":"ant","x":-0.358511,"z":1.866,"turn":1.39446,"scale":0.986711,"seed":7426270},
{"piece":"ant","x":-0.298851,"z":1.898,"turn":1.820585,"scale":1.108122,"seed":362367},
{"piece":"ant","x":-0.220814,"z":1.93,"turn":2.31512,"scale":0.956625,"seed":232094},
{"piece":"ant","x":-0.139043,"z":1.962,"turn":2.756987,"scale":1.168636,"seed":2046637},
{"piece":"ant","x":-0.048281,"z":1.994,"turn":3.038,"scale":1.140418,"seed":214329},
{"piece":"ant","x":-0.011355,"z":2.026,"turn":3.089358,"scale":1.005034,"seed":4306506},
{"piece":"ant","x":-0.002508,"z":2.058,"turn":2.898487,"scale":0.849193,"seed":7241040},
{"piece":"ant","x":-0.052662,"z":2.09,"turn":2.512118,"scale":1.033208,"seed":1057898},
{"piece":"ant","x":-0.107732,"z":2.122,"turn":2.024849,"scale":0.886389,"seed":2999737},
{"piece":"ant","x":-0.196733,"z":2.154,"turn":1.555979,"scale":1.129869,"seed":2851123},
{"piece":"ant","x":-0.275809,"z":2.186,"turn":1.220304,"scale":0.998055,"seed":5025088},
{"piece":"ant","x":-0.329133,"z":2.218,"turn":1.10001,"scale":1.158005,"seed":1722654},
{"piece":"ant","x":-0.374727,"z":2.25,"turn":1.224548,"scale":0.974186,"seed":6646816},
{"piece":"ant","x":-0.368857,"z":2.282,"turn":1.563427,"scale":0.992451,"seed":5663127},
{"piece":"ant","x":-0.320816,"z":2.314,"turn":2.033678,"scale":1.162053,"seed":8957314},
{"piece":"ant","x":-0.230881,"z":2.346,"turn":2.520167,"scale":0.888103,"seed":1451962},
{"piece":"ant","x":-0.162583,"z":2.378,"turn":2.903784,"scale":0.972738,"seed":1064532},
{"piece":"ant","x":-0.070316,"z":2.41,"turn":3.090607,"scale":0.866977,"seed":2660276},
{"piece":"grass","x":1.058273,"z":-0.286388,"turn":2.900534,"scale":0.962329,"seed":1059174},
{"piece":"grass","x":-0.738859,"z":-1.192114,"turn":3.718896,"scale":0.728007,"seed":380952},
{"piece":"tuft","x":-1.809595,"z":1.073717,"turn":3.193608,"scale":0.731773,"seed":4972902},
{"piece":"tuft","x":1.04176,"z":0.419882,"turn":3.145755,"scale":0.725891,"seed":3442249},
{"piece":"grass","x":-1.859099,"z":1.335579,"turn":3.565748,"scale":0.847652,"seed":2622088},
{"piece":"tuft","x":-1.079515,"z":-0.827996,"turn":2.98855,"scale":0.798214,"seed":4952064},
{"piece":"tuft","x":-1.742594,"z":1.505663,"turn":5.031228,"scale":1.227746,"seed":3595156},
{"piece":"grass","x":-0.627837,"z":-1.193244,"turn":1.56621,"scale":1.144814,"seed":3356169},
{"piece":"tuft","x":1.051477,"z":-0.152063,"turn":4.626687,"scale":0.985993,"seed":1823301},
{"piece":"tuft","x":-1.718295,"z":0.594065,"turn":2.206224,"scale":0.660781,"seed":6921274},
{"piece":"grass","x":1.034646,"z":-0.893403,"turn":1.732103,"scale":0.769516,"seed":4624274},
{"piece":"tuft","x":-0.885943,"z":1.527782,"turn":0.445482,"scale":0.797622,"seed":2476418},
{"piece":"tuft","x":1.431214,"z":0.826431,"turn":0.676744,"scale":1.003502,"seed":5884927},
{"piece":"grass","x":-0.467653,"z":-1.375935,"turn":1.074798,"scale":1.170831,"seed":2359330},
{"piece":"tuft","x":0.476835,"z":-1.127477,"turn":2.048393,"scale":0.843805,"seed":5982113},
{"piece":"grass","x":1.03483,"z":-0.08971,"turn":6.180898,"scale":1.130601,"seed":2611473},
{"piece":"tuft","x":-2.065449,"z":0.743314,"turn":0.958305,"scale":0.969702,"seed":6187551},
{"piece":"tuft","x":1.099575,"z":1.518348,"turn":4.057714,"scale":0.810115,"seed":1759548},
{"piece":"grass","x":-0.824508,"z":-1.125327,"turn":5.130045,"scale":1.005458,"seed":5435310},
{"piece":"tuft","x":-2.033853,"z":0.773743,"turn":2.818108,"scale":0.787751,"seed":6719420},
{"piece":"tuft","x":0.261554,"z":-0.88676,"turn":2.037583,"scale":0.982337,"seed":4251562},
{"piece":"tuft","x":-1.265627,"z":1.713555,"turn":3.958725,"scale":1.134002,"seed":5339798},
{"piece":"tuft","x":1.130972,"z":1.069257,"turn":4.920088,"scale":0.905934,"seed":5801581},
{"piece":"grass","x":-1.706318,"z":1.520972,"turn":2.250987,"scale":1.178697,"seed":7479894},
{"piece":"tuft","x":-1.934717,"z":1.132592,"turn":3.220894,"scale":0.647397,"seed":4010620},
{"piece":"tuft","x":1.218072,"z":0.498411,"turn":5.830175,"scale":0.765097,"seed":8274652},
{"piece":"grass","x":1.224895,"z":0.389105,"turn":2.626845,"scale":0.73502,"seed":1762662},
{"piece":"tuft","x":1.215229,"z":0.261084,"turn":3.848524,"scale":0.684371,"seed":2325442},
{"piece":"tuft","x":1.03789,"z":1.545502,"turn":4.284861,"scale":0.975399,"seed":747536},
{"piece":"grass","x":1.256745,"z":0.826167,"turn":0.508195,"scale":0.676823,"seed":222735},
{"piece":"tuft","x":1.032074,"z":0.646172,"turn":3.010898,"scale":1.171279,"seed":8757504},
{"piece":"tuft","x":1.091624,"z":0.692822,"turn":2.095486,"scale":1.081434,"seed":8294449},
{"piece":"grass","x":1.189308,"z":1.169868,"turn":3.479968,"scale":0.691305,"seed":2749970},
{"piece":"tuft","x":1.116159,"z":-0.008005,"turn":1.291153,"scale":0.981753,"seed":7296359},
{"piece":"tuft","x":0.618689,"z":-1.179814,"turn":0.006951,"scale":1.009026,"seed":4446716},
{"piece":"grass","x":-1.739084,"z":0.506997,"turn":3.271967,"scale":0.72443,"seed":7217267},
{"piece":"tuft","x":-1.095251,"z":-1.341984,"turn":3.79753,"scale":0.783989,"seed":6854379},
{"piece":"tuft","x":1.143657,"z":-0.401609,"turn":0.114148,"scale":0.994547,"seed":7202599},
{"piece":"grass","x":-1.648836,"z":0.351451,"turn":0.250687,"scale":0.722917,"seed":1718011},
{"piece":"tuft","x":-0.76279,"z":-1.220142,"turn":2.474181,"scale":0.655561,"seed":1927390},
{"piece":"velvet","x":-4.012339,"z":-0.965348,"turn":2.414508,"scale":1.179711,"seed":3374895},
{"piece":"velvet","x":-3.734072,"z":-0.588019,"turn":2.349769,"scale":1.363508,"seed":7123289},
{"piece":"velvet","x":-3.464425,"z":-0.620888,"turn":5.916653,"scale":1.074501,"seed":3521158},
{"piece":"velvet","x":-4.176314,"z":-0.983013,"turn":3.339789,"scale":1.156699,"seed":2654084},
{"piece":"velvet","x":-3.896658,"z":-0.914056,"turn":2.325198,"scale":1.426579,"seed":7520199},
{"piece":"velvet","x":-3.252003,"z":-3.041066,"turn":5.705411,"scale":0.946779,"seed":1450931},
{"piece":"velvet","x":-3.388509,"z":-3.34634,"turn":4.883701,"scale":1.055488,"seed":5552506},
{"piece":"velvet","x":-3.558843,"z":-3.559126,"turn":3.402226,"scale":1.359623,"seed":2205969},
{"piece":"velvet","x":-3.493027,"z":-3.474511,"turn":3.151679,"scale":0.961043,"seed":6448307},
{"piece":"velvet","x":-3.034047,"z":-3.352296,"turn":1.151337,"scale":1.072656,"seed":4419741},
{"piece":"velvet","x":0.423443,"z":2.097634,"turn":2.222337,"scale":1.373347,"seed":4352844},
{"piece":"velvet","x":0.616389,"z":2.36576,"turn":4.091091,"scale":1.321037,"seed":5357640},
{"piece":"velvet","x":0.471346,"z":2.035468,"turn":0.84776,"scale":1.184868,"seed":548826},
{"piece":"velvet","x":0.566316,"z":1.90214,"turn":2.960495,"scale":0.877992,"seed":3800699},
{"piece":"velvet","x":0.668426,"z":1.848424,"turn":6.023381,"scale":1.165739,"seed":5762965},
{"piece":"velvet","x":-3.804533,"z":2.761626,"turn":1.755705,"scale":1.37016,"seed":1355097},
{"piece":"velvet","x":-3.892276,"z":2.920589,"turn":2.801361,"scale":0.848986,"seed":916246},
{"piece":"velvet","x":-4.057065,"z":3.217559,"turn":0.31827,"scale":1.171489,"seed":3289116},
{"piece":"velvet","x":-4.527062,"z":3.291401,"turn":5.291889,"scale":1.448845,"seed":6750618},
{"piece":"velvet","x":-4.46481,"z":2.982606,"turn":3.866474,"scale":1.379884,"seed":3760833},
{"piece":"velvet","x":-0.625761,"z":-4.031669,"turn":3.371539,"scale":0.912112,"seed":2891622},
{"piece":"velvet","x":-0.973711,"z":-4.127926,"turn":5.571811,"scale":1.054881,"seed":1486779},
{"piece":"velvet","x":-0.946464,"z":-4.716168,"turn":5.519271,"scale":1.147282,"seed":3930084},
{"piece":"velvet","x":-1.12453,"z":-4.330697,"turn":0.903053,"scale":0.989475,"seed":561509},
{"piece":"velvet","x":-0.524477,"z":-4.47404,"turn":3.452734,"scale":0.976561,"seed":4091004},
{"piece":"velvet","x":-3.315272,"z":1.988292,"turn":4.395076,"scale":1.216313,"seed":3497750},
{"piece":"velvet","x":-3.409593,"z":1.537451,"turn":2.198061,"scale":0.927246,"seed":721998},
{"piece":"velvet","x":-3.82284,"z":2.042616,"turn":1.892966,"scale":0.977311,"seed":8027757},
{"piece":"velvet","x":-3.853106,"z":1.557431,"turn":4.963038,"scale":1.433325,"seed":4879783},
{"piece":"velvet","x":-3.457958,"z":1.909835,"turn":3.735526,"scale":1.394806,"seed":5734551},
{"piece":"velvet","x":-3.988085,"z":-2.896726,"turn":2.531734,"scale":1.103933,"seed":7434386},
{"piece":"velvet","x":-4.004822,"z":-2.892727,"turn":6.200445,"scale":0.99218,"seed":868119},
{"piece":"velvet","x":-4.038935,"z":-3.129662,"turn":0.54624,"scale":1.332415,"seed":45865},
{"piece":"velvet","x":-3.961616,"z":-2.979226,"turn":5.716376,"scale":0.945583,"seed":2271651},
{"piece":"velvet","x":-3.444287,"z":-3.204069,"turn":2.017752,"scale":0.908434,"seed":6408313},
{"piece":"velvet","x":2.296599,"z":4.188411,"turn":2.107226,"scale":1.354112,"seed":3220539},
{"piece":"velvet","x":2.332101,"z":3.755959,"turn":1.799361,"scale":1.137692,"seed":6685014},
{"piece":"velvet","x":2.594303,"z":3.907481,"turn":4.242884,"scale":1.268478,"seed":1132109},
{"piece":"velvet","x":1.993115,"z":3.766925,"turn":3.143334,"scale":1.233236,"seed":5390220},
{"piece":"velvet","x":2.499971,"z":3.790749,"turn":1.013901,"scale":1.108503,"seed":5290167},
{"piece":"velvet","x":-3.976665,"z":0.078414,"turn":1.741563,"scale":1.043334,"seed":1406091},
{"piece":"velvet","x":-4.124038,"z":-0.221888,"turn":4.99085,"scale":0.867667,"seed":6417440},
{"piece":"velvet","x":-4.479309,"z":0.084248,"turn":3.35374,"scale":1.419669,"seed":611181},
{"piece":"velvet","x":-4.077662,"z":-0.504226,"turn":5.087207,"scale":1.403411,"seed":1992314},
{"piece":"velvet","x":-4.100866,"z":-0.124066,"turn":4.094917,"scale":1.220248,"seed":814271},
{"piece":"velvet","x":-3.6023,"z":4.372878,"turn":0.707249,"scale":1.028792,"seed":5367168},
{"piece":"velvet","x":-3.326063,"z":4.212117,"turn":4.854127,"scale":1.152761,"seed":5062246},
{"piece":"velvet","x":-3.139387,"z":4.800765,"turn":0.604679,"scale":1.154139,"seed":5582650},
{"piece":"velvet","x":-3.562353,"z":4.203144,"turn":1.687339,"scale":0.896651,"seed":7187257},
{"piece":"velvet","x":-3.65804,"z":4.203764,"turn":4.483738,"scale":0.904045,"seed":7862080},
{"piece":"velvet","x":-3.475814,"z":-0.101387,"turn":4.385408,"scale":1.329114,"seed":6139883},
{"piece":"velvet","x":-3.196379,"z":-0.133026,"turn":3.933517,"scale":1.11095,"seed":5793893},
{"piece":"velvet","x":-3.230288,"z":-0.316785,"turn":4.261132,"scale":0.9187,"seed":7298894},
{"piece":"velvet","x":-3.759074,"z":0.141629,"turn":3.301988,"scale":1.132155,"seed":57363},
{"piece":"velvet","x":-3.420211,"z":-0.225439,"turn":3.413356,"scale":1.225473,"seed":5017471},
{"piece":"velvet","x":-4.377689,"z":0.458585,"turn":1.076058,"scale":1.44581,"seed":6629119},
{"piece":"velvet","x":-4.2955,"z":0.141411,"turn":4.207838,"scale":1.147013,"seed":7361731},
{"piece":"velvet","x":-3.650326,"z":0.282866,"turn":1.712509,"scale":1.035639,"seed":1536807},
{"piece":"velvet","x":-4.268341,"z":0.205416,"turn":4.568817,"scale":1.411848,"seed":820622},
{"piece":"velvet","x":-3.835108,"z":0.165548,"turn":4.134864,"scale":1.170607,"seed":6690430},
{"piece":"velvet","x":-0.691617,"z":-3.064077,"turn":4.870059,"scale":1.282573,"seed":1496286},
{"piece":"velvet","x":-0.582725,"z":-2.834022,"turn":3.020905,"scale":1.401544,"seed":1821687},
{"piece":"velvet","x":-0.810856,"z":-3.093229,"turn":2.514061,"scale":1.360585,"seed":992149},
{"piece":"velvet","x":-0.947192,"z":-2.883739,"turn":1.570663,"scale":1.054997,"seed":6419704},
{"piece":"velvet","x":-0.850756,"z":-2.680276,"turn":6.153906,"scale":1.269506,"seed":6325626},
{"piece":"velvet","x":-4.3025,"z":-3.315239,"turn":6.068333,"scale":1.268347,"seed":3012326},
{"piece":"velvet","x":-4.702444,"z":-3.158446,"turn":2.040108,"scale":1.090063,"seed":1092577},
{"piece":"velvet","x":-4.542487,"z":-3.01741,"turn":1.990521,"scale":0.893941,"seed":2749639},
{"piece":"velvet","x":-4.59912,"z":-2.878797,"turn":5.708112,"scale":1.422985,"seed":5037457},
{"piece":"velvet","x":-4.872668,"z":-3.077872,"turn":1.516733,"scale":1.383994,"seed":3090039},
{"piece":"velvet","x":-4.117969,"z":3.216482,"turn":2.427231,"scale":1.375208,"seed":5552331},
{"piece":"velvet","x":-4.160456,"z":2.756429,"turn":1.932944,"scale":1.052305,"seed":7832049},
{"piece":"velvet","x":-4.255351,"z":2.61991,"turn":1.501092,"scale":0.884918,"seed":1919755},
{"piece":"velvet","x":-4.337872,"z":3.017706,"turn":5.415518,"scale":1.43869,"seed":1016009},
{"piece":"velvet","x":-4.366775,"z":2.614836,"turn":2.915651,"scale":0.984916,"seed":2092922},
{"piece":"velvet","x":-1.029072,"z":-4.795316,"turn":6.074014,"scale":1.413486,"seed":6377950},
{"piece":"velvet","x":-1.624508,"z":-4.875395,"turn":4.261215,"scale":1.296733,"seed":1296785},
{"piece":"velvet","x":-1.36143,"z":-4.473304,"turn":1.799193,"scale":0.889327,"seed":8966827},
{"piece":"velvet","x":-1.508388,"z":-4.807178,"turn":5.279332,"scale":1.415998,"seed":8964741},
{"piece":"velvet","x":-1.463955,"z":-4.605594,"turn":5.410085,"scale":0.855742,"seed":5243008},
{"piece":"velvet","x":3.888053,"z":-3.861006,"turn":1.370979,"scale":1.217908,"seed":7490843},
{"piece":"velvet","x":3.854155,"z":-3.994906,"turn":2.34324,"scale":1.326442,"seed":752227},
{"piece":"velvet","x":3.505827,"z":-3.920583,"turn":4.103517,"scale":1.026569,"seed":2396050},
{"piece":"velvet","x":3.894559,"z":-3.99298,"turn":3.911415,"scale":1.381465,"seed":1568990},
{"piece":"velvet","x":3.460107,"z":-4.279914,"turn":5.304165,"scale":0.865574,"seed":2412859},
{"piece":"velvet","x":4.300998,"z":0.492199,"turn":5.015678,"scale":1.158308,"seed":4825231},
{"piece":"velvet","x":4.448844,"z":0.928464,"turn":1.043802,"scale":1.090363,"seed":1738681},
{"piece":"velvet","x":4.777804,"z":0.58063,"turn":0.633395,"scale":1.101957,"seed":1725167},
{"piece":"velvet","x":4.74797,"z":1.03296,"turn":1.5065,"scale":0.877724,"seed":2581112},
{"piece":"velvet","x":4.454968,"z":1.038092,"turn":0.506914,"scale":0.919987,"seed":2039968},
{"piece":"velvet","x":-1.639521,"z":1.160242,"turn":4.638392,"scale":1.075533,"seed":83119},
{"piece":"velvet","x":-1.638406,"z":1.177471,"turn":3.841075,"scale":1.000304,"seed":3718558},
{"piece":"velvet","x":-1.152857,"z":1.125386,"turn":0.620119,"scale":1.42447,"seed":2765676},
{"piece":"moss","x":1.611852,"z":2.985414,"turn":3.527323,"scale":0.792404,"seed":7852641},
{"piece":"moss","x":0.988757,"z":2.81318,"turn":2.506029,"scale":0.947306,"seed":325188},
{"piece":"moss","x":1.529776,"z":2.693688,"turn":1.208063,"scale":0.770794,"seed":8629682},
{"piece":"moss","x":1.058398,"z":3.023582,"turn":2.558571,"scale":1.191018,"seed":8706062},
{"piece":"moss","x":-1.24145,"z":-4.405787,"turn":3.132889,"scale":1.030525,"seed":2746036},
{"piece":"moss","x":-1.634712,"z":-4.491862,"turn":0.669288,"scale":0.991777,"seed":6002658},
{"piece":"moss","x":-1.394249,"z":-3.956774,"turn":3.119665,"scale":1.127104,"seed":5003917},
{"piece":"moss","x":-1.573846,"z":-4.306718,"turn":0.906056,"scale":0.888511,"seed":7919919},
{"piece":"moss","x":2.043952,"z":3.14501,"turn":5.750087,"scale":1.022621,"seed":3791550},
{"piece":"moss","x":2.30344,"z":3.099482,"turn":4.231827,"scale":1.131691,"seed":6881692},
{"piece":"moss","x":2.531576,"z":2.430993,"turn":5.729935,"scale":0.816179,"seed":2597237},
{"piece":"moss","x":2.122772,"z":3.185263,"turn":3.442066,"scale":1.223445,"seed":4637525},
{"piece":"moss","x":-1.260223,"z":4.026359,"turn":0.023693,"scale":0.963984,"seed":2954932},
{"piece":"moss","x":-1.045988,"z":3.747426,"turn":1.234144,"scale":1.039782,"seed":7375000},
{"piece":"moss","x":-1.682172,"z":4.127119,"turn":4.204684,"scale":0.835141,"seed":848201},
{"piece":"moss","x":-1.731047,"z":3.812335,"turn":6.165969,"scale":1.155839,"seed":1877082},
{"piece":"moss","x":1.39647,"z":3.783079,"turn":5.631427,"scale":0.826552,"seed":4406774},
{"piece":"moss","x":0.739144,"z":3.232609,"turn":0.379828,"scale":0.789,"seed":223178},
{"piece":"moss","x":0.959086,"z":3.868689,"turn":4.426365,"scale":0.770047,"seed":2304988},
{"piece":"moss","x":0.701294,"z":3.32919,"turn":4.955048,"scale":1.189552,"seed":1701638},
{"piece":"moss","x":-0.257585,"z":-3.137895,"turn":2.804128,"scale":0.865719,"seed":6310667},
{"piece":"moss","x":-0.2375,"z":-2.774163,"turn":5.362739,"scale":0.843937,"seed":8936340},
{"piece":"moss","x":-0.017553,"z":-2.47465,"turn":3.370797,"scale":0.865991,"seed":6708778},
{"piece":"moss","x":0.34796,"z":-3.273905,"turn":1.492032,"scale":1.101623,"seed":2939613},
{"piece":"moss","x":1.08774,"z":1.963018,"turn":5.775661,"scale":1.193677,"seed":351174},
{"piece":"moss","x":0.873014,"z":2.239053,"turn":4.640558,"scale":0.846338,"seed":4849828},
{"piece":"moss","x":0.748902,"z":1.881452,"turn":5.124903,"scale":1.182748,"seed":6351384},
{"piece":"tuft","x":4.026263,"z":3.629487,"turn":2.649886,"scale":0.924072,"seed":7554129},
{"piece":"tuft","x":4.169547,"z":4.007952,"turn":4.855287,"scale":0.971469,"seed":6522236},
{"piece":"tuft","x":4.896042,"z":4.092427,"turn":3.7117,"scale":1.43451,"seed":3219440},
{"piece":"tuft","x":4.842383,"z":3.488584,"turn":4.685029,"scale":1.193746,"seed":720343},
{"piece":"tuft","x":4.295049,"z":3.601462,"turn":0.101807,"scale":1.389673,"seed":839652},
{"piece":"tuft","x":4.253802,"z":3.675257,"turn":2.74649,"scale":1.092427,"seed":3358878},
{"piece":"tuft","x":4.076728,"z":3.813381,"turn":4.154946,"scale":0.848317,"seed":5987642},
{"piece":"tuft","x":4.560557,"z":3.214367,"turn":6.049765,"scale":1.05627,"seed":3701751},
{"piece":"tuft","x":-4.298727,"z":-1.874294,"turn":3.613898,"scale":1.376632,"seed":3366705},
{"piece":"tuft","x":-4.085929,"z":-1.536197,"turn":3.498036,"scale":1.396824,"seed":8330452},
{"piece":"tuft","x":-3.581132,"z":-2.028232,"turn":5.128509,"scale":1.43727,"seed":3000354},
{"piece":"tuft","x":-3.935319,"z":-1.510246,"turn":4.072064,"scale":0.889121,"seed":1277503},
{"piece":"tuft","x":-3.941029,"z":-1.824918,"turn":4.29622,"scale":1.02727,"seed":3144153},
{"piece":"tuft","x":-4.091942,"z":-2.049083,"turn":5.820829,"scale":1.321973,"seed":1418152},
{"piece":"tuft","x":-3.936739,"z":-1.619153,"turn":5.921199,"scale":1.167165,"seed":8121154},
{"piece":"tuft","x":-3.854449,"z":-1.962188,"turn":1.73038,"scale":1.094207,"seed":3120193},
{"piece":"tuft","x":3.453724,"z":-2.486324,"turn":3.279266,"scale":1.217434,"seed":192929},
{"piece":"tuft","x":3.518683,"z":-2.670091,"turn":0.514816,"scale":1.021101,"seed":6202994},
{"piece":"tuft","x":3.894523,"z":-1.75467,"turn":1.209097,"scale":1.387564,"seed":6569199},
{"piece":"tuft","x":3.653176,"z":-2.057213,"turn":5.136701,"scale":0.885881,"seed":2154243},
{"piece":"tuft","x":3.390677,"z":-2.564984,"turn":3.369902,"scale":1.189729,"seed":2709492},
{"piece":"tuft","x":3.763602,"z":-2.639663,"turn":5.218824,"scale":1.361751,"seed":3570743},
{"piece":"tuft","x":2.980384,"z":-2.433379,"turn":3.1413,"scale":1.253772,"seed":4321470},
{"piece":"tuft","x":3.853979,"z":-1.859946,"turn":4.277166,"scale":0.959777,"seed":8702447},
{"piece":"tuft","x":0.313484,"z":-2.088676,"turn":0.598241,"scale":1.398471,"seed":7064841},
{"piece":"tuft","x":-0.273931,"z":-1.662941,"turn":3.717691,"scale":1.35442,"seed":8466213},
{"piece":"tuft","x":0.738058,"z":-2.305168,"turn":1.958815,"scale":1.41836,"seed":8144349},
{"piece":"tuft","x":0.54953,"z":-1.601055,"turn":3.674741,"scale":1.199584,"seed":4670443},
{"piece":"tuft","x":-0.045295,"z":-2.427308,"turn":1.619827,"scale":1.342025,"seed":7355715},
{"piece":"tuft","x":0.736561,"z":-1.85295,"turn":4.257636,"scale":1.230796,"seed":3463913},
{"piece":"tuft","x":0.11416,"z":-1.80063,"turn":0.276886,"scale":1.102203,"seed":3182337},
{"piece":"tuft","x":-0.07527,"z":-1.871835,"turn":0.392323,"scale":1.153417,"seed":5060626},
{"piece":"tuft","x":4.911039,"z":3.689415,"turn":3.134885,"scale":1.209625,"seed":4202634},
{"piece":"tuft","x":3.927564,"z":3.747085,"turn":2.990838,"scale":1.17051,"seed":231403},
{"piece":"tuft","x":4.422729,"z":3.819376,"turn":3.70191,"scale":1.348104,"seed":6407249},
{"piece":"tuft","x":4.554053,"z":3.950889,"turn":6.253982,"scale":1.052935,"seed":3315798},
{"piece":"tuft","x":4.602558,"z":3.295234,"turn":3.638832,"scale":0.951848,"seed":6155156},
{"piece":"tuft","x":3.89949,"z":3.053541,"turn":1.780292,"scale":1.334723,"seed":69049},
{"piece":"tuft","x":4.569843,"z":3.664259,"turn":6.21541,"scale":1.414051,"seed":3049889},
{"piece":"tuft","x":4.416061,"z":3.767488,"turn":2.193633,"scale":0.937487,"seed":3078427},
{"piece":"tuft","x":1.408744,"z":-0.246041,"turn":1.369766,"scale":1.087729,"seed":186860},
{"piece":"tuft","x":1.019097,"z":-0.583844,"turn":5.052848,"scale":0.941711,"seed":5139253},
{"piece":"tuft","x":0.630976,"z":-0.759949,"turn":0.329747,"scale":0.948336,"seed":8172146},
{"piece":"tuft","x":0.733629,"z":-0.806833,"turn":2.544444,"scale":1.420757,"seed":2330894},
{"piece":"tuft","x":1.16606,"z":-0.311834,"turn":0.471234,"scale":1.359699,"seed":3074547},
{"piece":"tuft","x":1.431937,"z":-0.589926,"turn":2.655247,"scale":1.140395,"seed":2895717},
{"piece":"tuft","x":1.224445,"z":0.007611,"turn":4.76735,"scale":0.853282,"seed":4686621},
{"piece":"tuft","x":1.428439,"z":-0.781808,"turn":5.938553,"scale":1.214113,"seed":4900710},
{"piece":"tuft","x":-0.665623,"z":3.213796,"turn":0.403378,"scale":1.204049,"seed":2753555},
{"piece":"tuft","x":-1.603664,"z":2.963718,"turn":0.46266,"scale":1.155506,"seed":4038672},
{"piece":"tuft","x":-1.127681,"z":3.275563,"turn":4.76651,"scale":1.413932,"seed":6148790},
{"piece":"tuft","x":-0.678369,"z":2.864417,"turn":1.927399,"scale":1.234612,"seed":1561605},
{"piece":"tuft","x":-1.179636,"z":3.199963,"turn":0.179961,"scale":1.030484,"seed":8259169},
{"piece":"tuft","x":-0.839425,"z":3.341389,"turn":3.169211,"scale":0.84423,"seed":7974204},
{"piece":"tuft","x":-1.388599,"z":2.757597,"turn":1.117203,"scale":1.361747,"seed":2203776},
{"piece":"tuft","x":-0.696704,"z":2.967258,"turn":0.113691,"scale":1.386005,"seed":667260},
{"piece":"tuft","x":-2.094425,"z":-2.874321,"turn":2.690162,"scale":1.311837,"seed":186330},
{"piece":"tuft","x":-1.980686,"z":-2.68611,"turn":5.516492,"scale":1.307546,"seed":3522077},
{"piece":"tuft","x":-2.480445,"z":-2.405494,"turn":6.160036,"scale":1.40172,"seed":3659994},
{"piece":"tuft","x":-2.415074,"z":-2.247085,"turn":3.582846,"scale":1.074976,"seed":7917161},
{"piece":"tuft","x":-2.062173,"z":-2.430789,"turn":4.063895,"scale":0.924192,"seed":2750133},
{"piece":"tuft","x":-2.1719,"z":-2.16339,"turn":4.63081,"scale":0.918864,"seed":6720274},
{"piece":"tuft","x":-2.491658,"z":-3.10292,"turn":1.143282,"scale":1.385661,"seed":2681529},
{"piece":"tuft","x":-2.074885,"z":-2.612823,"turn":1.40012,"scale":1.427768,"seed":8339250},
{"piece":"tuft","x":1.141066,"z":-2.483299,"turn":2.385385,"scale":1.236826,"seed":2694624},
{"piece":"tuft","x":1.279934,"z":-2.667492,"turn":4.227189,"scale":1.429943,"seed":7747936},
{"piece":"tuft","x":0.388042,"z":-3.26934,"turn":2.867211,"scale":1.179576,"seed":2331006},
{"piece":"tuft","x":1.389214,"z":-2.460665,"turn":4.793722,"scale":0.985424,"seed":5758101},
{"piece":"tuft","x":0.669909,"z":-2.306806,"turn":3.777279,"scale":1.243078,"seed":2647484},
{"piece":"tuft","x":1.004532,"z":-2.720641,"turn":2.591967,"scale":1.256055,"seed":2241369},
{"piece":"tuft","x":1.455783,"z":-2.780866,"turn":1.549772,"scale":1.35792,"seed":5219678},
{"piece":"tuft","x":1.326999,"z":-2.824969,"turn":0.144864,"scale":0.8945,"seed":6406825},
{"piece":"tuft","x":4.494747,"z":3.843582,"turn":2.348082,"scale":1.32048,"seed":6361829},
{"piece":"tuft","x":4.739152,"z":3.890804,"turn":5.498981,"scale":1.125065,"seed":4792187},
{"piece":"tuft","x":4.455452,"z":4.445906,"turn":4.398792,"scale":0.854925,"seed":6222371},
{"piece":"tuft","x":4.740695,"z":3.625868,"turn":5.941297,"scale":1.047654,"seed":7288721},
{"piece":"tuft","x":4.214394,"z":4.571282,"turn":2.389259,"scale":1.224428,"seed":4350415},
{"piece":"tuft","x":4.028346,"z":4.006212,"turn":5.216937,"scale":0.941043,"seed":3235382},
{"piece":"tuft","x":4.86939,"z":4.526339,"turn":1.897053,"scale":0.924022,"seed":1842799},
{"piece":"tuft","x":4.204593,"z":3.921584,"turn":3.572375,"scale":0.979749,"seed":7948042},
{"piece":"tuft","x":-0.647188,"z":-3.376737,"turn":2.241308,"scale":0.85619,"seed":3352393},
{"piece":"tuft","x":-1.434801,"z":-3.387446,"turn":1.482216,"scale":1.223867,"seed":6888637},
{"piece":"tuft","x":-0.86879,"z":-2.695806,"turn":5.551597,"scale":1.184239,"seed":8304264},
{"piece":"tuft","x":-0.78785,"z":-3.437364,"turn":0.871172,"scale":0.884658,"seed":7819558},
{"piece":"tuft","x":-0.768088,"z":-3.46024,"turn":2.617001,"scale":1.438157,"seed":2540471},
{"piece":"tuft","x":-0.710959,"z":-2.612074,"turn":0.204002,"scale":1.402365,"seed":6522900},
{"piece":"tuft","x":-0.708251,"z":-2.692434,"turn":5.218104,"scale":0.871496,"seed":7085532},
{"piece":"tuft","x":-1.233757,"z":-3.094882,"turn":4.278721,"scale":0.921585,"seed":8203950},
{"piece":"tuft","x":4.278369,"z":-2.966439,"turn":0.869691,"scale":1.379667,"seed":6743516},
{"piece":"tuft","x":3.983053,"z":-3.058456,"turn":1.981082,"scale":1.164035,"seed":1109716},
{"piece":"tuft","x":4.511539,"z":-2.902906,"turn":6.163109,"scale":1.32986,"seed":6656256},
{"piece":"tuft","x":4.176356,"z":-3.476714,"turn":2.813209,"scale":1.227284,"seed":1634503},
{"piece":"tuft","x":4.015224,"z":-3.158649,"turn":4.631101,"scale":1.064866,"seed":8390856},
{"piece":"tuft","x":4.526994,"z":-3.05338,"turn":1.2116,"scale":1.235352,"seed":186901},
{"piece":"tuft","x":4.438965,"z":-3.077912,"turn":0.906958,"scale":1.291868,"seed":5520084},
{"piece":"tuft","x":3.942732,"z":-3.350535,"turn":5.980049,"scale":1.127203,"seed":535735},
{"piece":"tuft","x":-4.178597,"z":3.400403,"turn":1.949368,"scale":1.431459,"seed":1850728},
{"piece":"tuft","x":-3.619207,"z":3.660739,"turn":6.207112,"scale":0.900511,"seed":8165788},
{"piece":"tuft","x":-4.275986,"z":3.429756,"turn":1.892347,"scale":1.027991,"seed":4324162},
{"piece":"tuft","x":-4.463929,"z":3.450604,"turn":1.338315,"scale":1.169076,"seed":3443326},
{"piece":"tuft","x":-3.858682,"z":3.009151,"turn":3.846498,"scale":1.016815,"seed":7683510},
{"piece":"tuft","x":-3.706802,"z":3.888905,"turn":1.622091,"scale":1.069659,"seed":8604009},
{"piece":"tuft","x":-3.947371,"z":3.879081,"turn":2.383572,"scale":1.202679,"seed":5968380},
{"piece":"tuft","x":-4.323468,"z":3.6268,"turn":1.876294,"scale":1.2834,"seed":7951990},
{"piece":"tuft","x":1.088162,"z":1.860014,"turn":0.17012,"scale":1.050758,"seed":5033466},
{"piece":"tuft","x":0.749817,"z":1.776086,"turn":4.619524,"scale":1.036726,"seed":4923116},
{"piece":"tuft","x":0.601338,"z":1.406144,"turn":4.565628,"scale":0.971144,"seed":8551910},
{"piece":"tuft","x":0.419531,"z":1.667088,"turn":0.910584,"scale":0.96179,"seed":4109425},
{"piece":"tuft","x":1.189579,"z":1.785134,"turn":2.328467,"scale":1.259144,"seed":3960738},
{"piece":"tuft","x":0.831437,"z":1.515206,"turn":3.178443,"scale":1.118864,"seed":2731624},
{"piece":"tuft","x":0.779917,"z":1.81072,"turn":0.435916,"scale":0.953953,"seed":1949957},
{"piece":"tuft","x":0.755654,"z":1.487815,"turn":0.366191,"scale":1.364966,"seed":2302914},
{"piece":"tuft","x":-2.074122,"z":-3.838607,"turn":0.729799,"scale":1.25068,"seed":8435047},
{"piece":"tuft","x":-1.374228,"z":-3.570241,"turn":6.080386,"scale":1.201497,"seed":5031779},
{"piece":"tuft","x":-1.632525,"z":-3.61582,"turn":3.149434,"scale":1.339132,"seed":1676196},
{"piece":"tuft","x":-1.696434,"z":-3.24051,"turn":1.167923,"scale":1.229189,"seed":1208321},
{"piece":"tuft","x":-1.281836,"z":-3.341247,"turn":0.40978,"scale":0.83119,"seed":2268213},
{"piece":"tuft","x":-1.562653,"z":-3.389256,"turn":4.39635,"scale":0.924599,"seed":272409},
{"piece":"tuft","x":-1.066027,"z":-3.238448,"turn":1.43217,"scale":1.212071,"seed":5477049},
{"piece":"tuft","x":-1.997851,"z":-4.035666,"turn":1.761988,"scale":1.337415,"seed":6313155},
{"piece":"tuft","x":0.176972,"z":4.148622,"turn":3.845281,"scale":1.331179,"seed":7314307},
{"piece":"tuft","x":0.599785,"z":4.006008,"turn":1.213402,"scale":1.311615,"seed":7670270},
{"piece":"tuft","x":0.592591,"z":4.449259,"turn":4.719559,"scale":0.998357,"seed":3543278},
{"piece":"tuft","x":0.027671,"z":4.267307,"turn":5.038115,"scale":1.210844,"seed":4842826},
{"piece":"tuft","x":0.594958,"z":4.764547,"turn":4.36027,"scale":0.956322,"seed":7512763},
{"piece":"tuft","x":0.273852,"z":4.560613,"turn":6.025095,"scale":1.126148,"seed":8938118},
{"piece":"tuft","x":-0.037945,"z":3.751748,"turn":3.989464,"scale":1.087514,"seed":3250505},
{"piece":"tuft","x":0.224397,"z":3.809115,"turn":4.7598,"scale":1.433634,"seed":7337475},
{"piece":"tuft","x":2.349225,"z":-0.8319,"turn":1.387352,"scale":1.17624,"seed":3314385},
{"piece":"tuft","x":2.942103,"z":-0.992283,"turn":2.357363,"scale":1.437846,"seed":271404},
{"piece":"tuft","x":3.037926,"z":-1.474313,"turn":3.776092,"scale":1.165206,"seed":3713358},
{"piece":"tuft","x":2.686298,"z":-1.186625,"turn":3.4281,"scale":0.833025,"seed":8708815},
{"piece":"tuft","x":3.00215,"z":-0.633376,"turn":2.976232,"scale":1.088081,"seed":7970973},
{"piece":"tuft","x":2.720566,"z":-0.844939,"turn":4.756939,"scale":0.926364,"seed":1810191},
{"piece":"tuft","x":2.551984,"z":-0.957429,"turn":3.479218,"scale":1.386978,"seed":788973},
{"piece":"tuft","x":2.265852,"z":-0.873718,"turn":4.039499,"scale":1.356783,"seed":777878},
{"piece":"tuft","x":1.981972,"z":-1.7058,"turn":3.249155,"scale":0.87595,"seed":6665813},
{"piece":"tuft","x":1.149322,"z":-2.449751,"turn":3.357392,"scale":1.365106,"seed":3575141},
{"piece":"tuft","x":1.22735,"z":-2.424801,"turn":0.492705,"scale":0.973127,"seed":566425},
{"piece":"tuft","x":1.847769,"z":-2.222302,"turn":4.338951,"scale":0.942662,"seed":2179261},
{"piece":"tuft","x":1.692079,"z":-1.548518,"turn":5.904189,"scale":1.302148,"seed":1929647},
{"piece":"tuft","x":1.569815,"z":-1.582693,"turn":4.395048,"scale":1.250833,"seed":2937510},
{"piece":"tuft","x":1.208721,"z":-1.440743,"turn":3.472021,"scale":1.234406,"seed":6944824},
{"piece":"tuft","x":1.206423,"z":-2.163594,"turn":5.94733,"scale":1.375983,"seed":2595282},
{"piece":"tuft","x":3.306143,"z":-0.704787,"turn":1.540228,"scale":0.882827,"seed":3280634},
{"piece":"tuft","x":3.345486,"z":-0.31341,"turn":6.116157,"scale":1.027298,"seed":736489},
{"piece":"tuft","x":3.319952,"z":-0.281678,"turn":3.777818,"scale":1.38418,"seed":3227679},
{"piece":"tuft","x":3.736189,"z":0.228179,"turn":2.835324,"scale":1.297911,"seed":1931218},
{"piece":"tuft","x":3.714441,"z":0.063654,"turn":4.12459,"scale":1.089939,"seed":2641692},
{"piece":"tuft","x":3.316008,"z":-0.418198,"turn":2.102763,"scale":1.251612,"seed":434234},
{"piece":"tuft","x":2.868699,"z":-0.677404,"turn":1.026596,"scale":1.330882,"seed":5698358},
{"piece":"tuft","x":3.181043,"z":-0.324804,"turn":4.827365,"scale":0.907994,"seed":8671298},
{"piece":"tuft","x":-4.022934,"z":-2.568816,"turn":3.732447,"scale":1.151355,"seed":726469},
{"piece":"tuft","x":-4.101816,"z":-2.838437,"turn":5.612609,"scale":1.313895,"seed":3661379},
{"piece":"tuft","x":-3.574059,"z":-2.079063,"turn":1.030743,"scale":0.851113,"seed":5536799},
{"piece":"tuft","x":-3.165798,"z":-3.064033,"turn":5.614882,"scale":0.834362,"seed":5149461},
{"piece":"tuft","x":-3.41787,"z":-2.097631,"turn":5.477286,"scale":1.140067,"seed":6423678},
{"piece":"tuft","x":-3.313376,"z":-2.130226,"turn":4.130237,"scale":0.979554,"seed":6079222},
{"piece":"tuft","x":-4.14942,"z":-2.046792,"turn":5.736555,"scale":0.894554,"seed":1153319},
{"piece":"tuft","x":-4.055741,"z":-2.596612,"turn":5.597058,"scale":1.358643,"seed":4790829},
{"piece":"tuft","x":0.446047,"z":-3.86401,"turn":3.10505,"scale":1.336011,"seed":7473498},
{"piece":"tuft","x":0.572201,"z":-4.102414,"turn":4.202155,"scale":1.130377,"seed":2910648},
{"piece":"tuft","x":0.521209,"z":-4.289786,"turn":2.170846,"scale":1.196356,"seed":6047483},
{"piece":"tuft","x":1.040308,"z":-3.33268,"turn":1.840747,"scale":0.868421,"seed":4997621},
{"piece":"tuft","x":0.710094,"z":-3.437604,"turn":5.815008,"scale":1.115554,"seed":5491752},
{"piece":"tuft","x":1.507896,"z":-3.729253,"turn":0.21252,"scale":1.318743,"seed":92382},
{"piece":"tuft","x":0.684862,"z":-3.751979,"turn":3.536729,"scale":1.102466,"seed":8069486},
{"piece":"tuft","x":0.614298,"z":-3.572458,"turn":0.026675,"scale":1.006057,"seed":4781686},
{"piece":"tuft","x":-4.133451,"z":-1.524516,"turn":1.392091,"scale":1.129392,"seed":7446574},
{"piece":"tuft","x":-4.204134,"z":-1.399263,"turn":3.196569,"scale":1.049441,"seed":7733503},
{"piece":"tuft","x":-4.155378,"z":-2.087343,"turn":0.32198,"scale":1.065483,"seed":415451},
{"piece":"tuft","x":-4.534513,"z":-2.085071,"turn":5.816795,"scale":1.212071,"seed":6157529},
{"piece":"tuft","x":-4.878866,"z":-1.795845,"turn":5.83548,"scale":1.373601,"seed":334259},
{"piece":"tuft","x":-4.848223,"z":-1.653131,"turn":4.467922,"scale":1.300328,"seed":2701136},
{"piece":"tuft","x":-4.589507,"z":-1.365251,"turn":5.695576,"scale":1.154128,"seed":662198},
{"piece":"tuft","x":-4.067201,"z":-2.064193,"turn":5.279284,"scale":1.321325,"seed":2260323},
{"piece":"tuft","x":-0.114037,"z":4.694788,"turn":3.304348,"scale":1.092384,"seed":6328485},
{"piece":"tuft","x":-0.151476,"z":4.279429,"turn":4.353038,"scale":1.008128,"seed":6039170},
{"piece":"tuft","x":-0.451421,"z":4.783719,"turn":2.515736,"scale":0.91962,"seed":7956369},
{"piece":"tuft","x":-0.950828,"z":4.887408,"turn":2.723573,"scale":0.869544,"seed":7494971},
{"piece":"tuft","x":-0.897799,"z":4.352059,"turn":5.129887,"scale":1.250429,"seed":7912711},
{"piece":"tuft","x":-0.454261,"z":4.452458,"turn":2.551053,"scale":1.391599,"seed":3645722},
{"piece":"tuft","x":-0.935016,"z":4.202012,"turn":0.44713,"scale":1.165823,"seed":2545700},
{"piece":"tuft","x":-0.383369,"z":4.53415,"turn":4.474747,"scale":1.086113,"seed":2981427},
{"piece":"tuft","x":-3.606357,"z":-1.275207,"turn":1.107016,"scale":1.009906,"seed":3074263},
{"piece":"tuft","x":-3.411847,"z":-1.091589,"turn":1.875174,"scale":1.010683,"seed":103284},
{"piece":"tuft","x":-3.183251,"z":-0.498547,"turn":2.472811,"scale":1.318594,"seed":4753567},
{"piece":"tuft","x":-3.423618,"z":-0.785461,"turn":1.283682,"scale":1.387206,"seed":5999964},
{"piece":"tuft","x":-2.742737,"z":-1.002615,"turn":0.182019,"scale":1.361698,"seed":3422691},
{"piece":"tuft","x":-3.201616,"z":-1.014547,"turn":0.810148,"scale":1.084434,"seed":8359795},
{"piece":"tuft","x":-2.88645,"z":-0.701411,"turn":1.039601,"scale":1.316502,"seed":4950376},
{"piece":"tuft","x":-3.462812,"z":-0.748057,"turn":0.805583,"scale":1.27849,"seed":7699710},
{"piece":"tuft","x":-1.636504,"z":3.47627,"turn":2.635651,"scale":0.895727,"seed":8970287},
{"piece":"tuft","x":-0.764896,"z":3.49244,"turn":4.091256,"scale":0.855736,"seed":5647189},
{"piece":"tuft","x":-1.652452,"z":3.887321,"turn":5.078069,"scale":1.119518,"seed":3260027},
{"piece":"tuft","x":-1.291335,"z":3.65534,"turn":4.418848,"scale":0.932358,"seed":4201891},
{"piece":"tuft","x":-1.62924,"z":4.144985,"turn":2.841669,"scale":0.940325,"seed":733554},
{"piece":"tuft","x":-0.954857,"z":3.366503,"turn":5.677537,"scale":1.414988,"seed":2120209},
{"piece":"tuft","x":-0.657978,"z":3.460524,"turn":3.819236,"scale":1.331286,"seed":4602261},
{"piece":"tuft","x":-1.001366,"z":4.377987,"turn":0.63524,"scale":0.974929,"seed":206062},
{"piece":"tuft","x":3.600092,"z":-3.378116,"turn":3.88576,"scale":1.162779,"seed":6570957},
{"piece":"tuft","x":3.497289,"z":-3.234264,"turn":4.40103,"scale":1.321483,"seed":4793763},
{"piece":"tuft","x":4.31392,"z":-2.511902,"turn":0.612111,"scale":1.299321,"seed":5204596},
{"piece":"tuft","x":3.661054,"z":-3.451878,"turn":1.502051,"scale":0.970045,"seed":8581483},
{"piece":"tuft","x":4.296188,"z":-3.457112,"turn":4.863301,"scale":0.878285,"seed":1437896},
{"piece":"tuft","x":4.168143,"z":-3.425732,"turn":2.42949,"scale":1.333062,"seed":7906833},
{"piece":"tuft","x":3.972283,"z":-3.1266,"turn":2.05059,"scale":1.239464,"seed":779244},
{"piece":"tuft","x":3.71934,"z":-2.937119,"turn":1.882669,"scale":1.350618,"seed":3074928},
{"piece":"tuft","x":-0.078278,"z":2.778864,"turn":4.667382,"scale":1.067784,"seed":4562387},
{"piece":"tuft","x":-0.333069,"z":3.380123,"turn":6.129838,"scale":0.905771,"seed":3337017},
{"piece":"tuft","x":-0.379242,"z":3.150618,"turn":1.34366,"scale":0.952365,"seed":1969710},
{"piece":"tuft","x":-0.776784,"z":2.658156,"turn":1.357154,"scale":0.85122,"seed":4497699},
{"piece":"tuft","x":0.09201,"z":3.160369,"turn":1.50026,"scale":1.037053,"seed":6494265},
{"piece":"tuft","x":-0.254337,"z":2.995245,"turn":1.101446,"scale":0.842053,"seed":7218648},
{"piece":"tuft","x":-0.540602,"z":2.979632,"turn":3.069725,"scale":1.193522,"seed":2380344},
{"piece":"tuft","x":0.267617,"z":3.507146,"turn":0.637839,"scale":1.191721,"seed":3999760},
{"piece":"tuft","x":-3.297899,"z":-4.40127,"turn":6.034273,"scale":0.86037,"seed":4517477},
{"piece":"tuft","x":-3.690961,"z":-4.686546,"turn":4.753282,"scale":1.040558,"seed":5182205},
{"piece":"tuft","x":-4.160891,"z":-4.27584,"turn":1.503694,"scale":0.924351,"seed":982559},
{"piece":"tuft","x":-3.237016,"z":-4.611528,"turn":4.150558,"scale":1.032632,"seed":1559020},
{"piece":"tuft","x":-3.29916,"z":-4.413153,"turn":5.823704,"scale":1.423698,"seed":7974835},
{"piece":"tuft","x":-3.238592,"z":-4.509174,"turn":5.30211,"scale":1.089714,"seed":2066034},
{"piece":"tuft","x":-3.783421,"z":-4.248045,"turn":5.168832,"scale":0.862939,"seed":7027546},
{"piece":"tuft","x":-3.540494,"z":-4.601478,"turn":5.112279,"scale":1.234188,"seed":8306855},
{"piece":"tuft","x":-0.946696,"z":-3.993515,"turn":1.726033,"scale":1.315145,"seed":1114715},
{"piece":"tuft","x":-1.286478,"z":-4.083397,"turn":3.284464,"scale":1.413794,"seed":7517943},
{"piece":"tuft","x":-1.272444,"z":-4.6383,"turn":6.257785,"scale":1.317042,"seed":3999818},
{"piece":"tuft","x":-1.093124,"z":-4.396228,"turn":3.358523,"scale":1.401175,"seed":4475386},
{"piece":"tuft","x":-1.536077,"z":-4.712488,"turn":2.310125,"scale":1.182772,"seed":3953691},
{"piece":"tuft","x":-1.137434,"z":-4.899992,"turn":5.324449,"scale":1.336306,"seed":8595980},
{"piece":"tuft","x":-0.713449,"z":-4.659288,"turn":3.038113,"scale":1.153203,"seed":3903359},
{"piece":"tuft","x":-1.609531,"z":-4.682698,"turn":0.486126,"scale":0.935402,"seed":2673053},
{"piece":"tuft","x":1.853548,"z":3.623178,"turn":4.175397,"scale":1.217421,"seed":4837122},
{"piece":"tuft","x":1.173825,"z":3.141575,"turn":0.215869,"scale":1.24849,"seed":4882344},
{"piece":"tuft","x":1.47266,"z":2.871883,"turn":4.270292,"scale":0.99002,"seed":1796699},
{"piece":"tuft","x":1.83021,"z":3.032247,"turn":5.08889,"scale":1.170002,"seed":8551578},
{"piece":"tuft","x":1.695232,"z":2.896062,"turn":1.598979,"scale":1.189509,"seed":8270676},
{"piece":"tuft","x":1.516555,"z":3.795001,"turn":5.255474,"scale":1.358498,"seed":4295569},
{"piece":"tuft","x":1.545413,"z":3.342957,"turn":5.579503,"scale":1.360826,"seed":2863320},
{"piece":"tuft","x":1.796403,"z":3.167791,"turn":4.207696,"scale":0.902684,"seed":8729217},
{"piece":"tuft","x":0.386866,"z":3.962998,"turn":1.702018,"scale":1.368829,"seed":2747677},
{"piece":"tuft","x":-0.088812,"z":3.173187,"turn":0.643587,"scale":1.325057,"seed":3050815},
{"piece":"tuft","x":0.362347,"z":3.536191,"turn":0.64508,"scale":0.963067,"seed":4566766},
{"piece":"tuft","x":0.367981,"z":4.169581,"turn":2.642771,"scale":1.191485,"seed":3027568},
{"piece":"tuft","x":0.472532,"z":3.898283,"turn":4.848878,"scale":1.430037,"seed":8473469},
{"piece":"tuft","x":0.555648,"z":3.250972,"turn":2.339963,"scale":1.081637,"seed":2256514},
{"piece":"tuft","x":0.48242,"z":3.606196,"turn":2.920766,"scale":0.902772,"seed":4005154},
{"piece":"tuft","x":0.245895,"z":4.111293,"turn":4.366689,"scale":0.869387,"seed":1022130},
{"piece":"tuft","x":2.915666,"z":-1.208526,"turn":5.666106,"scale":0.901362,"seed":6715628},
{"piece":"tuft","x":3.363783,"z":-1.951552,"turn":0.123289,"scale":1.102291,"seed":7063221},
{"piece":"tuft","x":3.589118,"z":-1.663494,"turn":5.827426,"scale":1.23608,"seed":1128300},
{"piece":"tuft","x":3.050644,"z":-1.76153,"turn":0.802654,"scale":1.046385,"seed":2469081},
{"piece":"tuft","x":3.745816,"z":-2.302554,"turn":1.946364,"scale":1.040409,"seed":7903000},
{"piece":"tuft","x":2.944421,"z":-2.093285,"turn":0.664243,"scale":0.912082,"seed":380798},
{"piece":"tuft","x":3.412206,"z":-1.861284,"turn":2.69098,"scale":1.132577,"seed":4547252},
{"piece":"tuft","x":2.698367,"z":-1.575179,"turn":2.703621,"scale":1.403058,"seed":2154370},
{"piece":"tuft","x":3.704484,"z":-2.033538,"turn":1.277288,"scale":1.208871,"seed":5828868},
{"piece":"tuft","x":4.276454,"z":-2.509346,"turn":0.097954,"scale":1.113444,"seed":2471417},
{"piece":"tuft","x":3.832151,"z":-2.724164,"turn":4.333892,"scale":1.19869,"seed":5532561},
{"piece":"tuft","x":4.227123,"z":-2.148442,"turn":4.089964,"scale":1.289212,"seed":3129657},
{"piece":"tuft","x":4.7442,"z":-3.025189,"turn":0.16145,"scale":1.236675,"seed":5621419},
{"piece":"tuft","x":3.784145,"z":-2.179291,"turn":1.708367,"scale":0.85473,"seed":3464493},
{"piece":"tuft","x":3.698491,"z":-2.750797,"turn":4.059289,"scale":0.872271,"seed":3709641},
{"piece":"tuft","x":3.847565,"z":-2.64584,"turn":2.640432,"scale":1.008271,"seed":813786},
{"piece":"tuft","x":-0.310676,"z":-3.610555,"turn":0.198023,"scale":1.33399,"seed":7972794},
{"piece":"tuft","x":-0.503481,"z":-2.87357,"turn":4.636713,"scale":1.037955,"seed":6655271},
{"piece":"tuft","x":-0.171917,"z":-2.87124,"turn":4.610866,"scale":0.889514,"seed":808118},
{"piece":"tuft","x":-1.130611,"z":-3.390229,"turn":3.526435,"scale":1.051006,"seed":3576513},
{"piece":"tuft","x":-0.495168,"z":-3.550143,"turn":0.74842,"scale":1.199409,"seed":5730667},
{"piece":"tuft","x":-0.770057,"z":-3.60669,"turn":5.371796,"scale":1.397747,"seed":543039},
{"piece":"tuft","x":-0.91193,"z":-3.412071,"turn":3.593858,"scale":1.261846,"seed":2931336},
{"piece":"tuft","x":-1.019463,"z":-3.13149,"turn":3.328561,"scale":1.398589,"seed":1893563},
{"piece":"tuft","x":2.527639,"z":-4.238057,"turn":0.24445,"scale":1.148555,"seed":7231059},
{"piece":"tuft","x":2.19191,"z":-3.974677,"turn":2.902171,"scale":1.005031,"seed":5245507},
{"piece":"tuft","x":2.561632,"z":-4.224834,"turn":2.472043,"scale":1.01704,"seed":1937124},
{"piece":"tuft","x":2.419474,"z":-4.879056,"turn":0.59005,"scale":1.360642,"seed":3355556},
{"piece":"tuft","x":1.765753,"z":-4.579293,"turn":2.982126,"scale":1.383053,"seed":2453747},
{"piece":"tuft","x":2.205409,"z":-4.246386,"turn":0.297818,"scale":0.845517,"seed":1150182},
{"piece":"tuft","x":1.843526,"z":-4.233564,"turn":1.05297,"scale":1.098162,"seed":3498636},
{"piece":"tuft","x":1.909324,"z":-4.345383,"turn":2.409565,"scale":1.065949,"seed":655203},
{"piece":"tuft","x":-0.031361,"z":-2.712165,"turn":0.442963,"scale":1.16597,"seed":3924934},
{"piece":"tuft","x":-0.069567,"z":-2.608465,"turn":1.900225,"scale":1.088812,"seed":2015847},
{"piece":"tuft","x":-0.337491,"z":-2.254841,"turn":4.883409,"scale":0.949288,"seed":5528182},
{"piece":"tuft","x":-0.4501,"z":-2.824155,"turn":6.219476,"scale":1.084262,"seed":5184683},
{"piece":"tuft","x":-0.540953,"z":-3.286201,"turn":3.074134,"scale":1.002364,"seed":6166801},
{"piece":"tuft","x":-0.425241,"z":-2.830082,"turn":2.335197,"scale":1.293144,"seed":1447678},
{"piece":"tuft","x":-0.011409,"z":-3.287595,"turn":0.740283,"scale":1.402708,"seed":8361310},
{"piece":"tuft","x":-0.381529,"z":-2.838952,"turn":1.27725,"scale":1.086457,"seed":7164652},
{"piece":"tuft","x":-4.508889,"z":3.707655,"turn":4.490758,"scale":1.079173,"seed":8346101},
{"piece":"tuft","x":-4.491259,"z":4.254967,"turn":2.046464,"scale":1.362822,"seed":6344613},
{"piece":"tuft","x":-4.790433,"z":4.356023,"turn":2.291211,"scale":1.045021,"seed":3033503},
{"piece":"tuft","x":-4.854987,"z":3.701655,"turn":0.1719,"scale":1.368826,"seed":7729878},
{"piece":"tuft","x":-4.409659,"z":4.470966,"turn":2.128066,"scale":1.126461,"seed":4940830},
{"piece":"tuft","x":-3.917043,"z":3.733933,"turn":6.250487,"scale":1.125693,"seed":1224895},
{"piece":"tuft","x":-4.010811,"z":3.530626,"turn":2.849687,"scale":0.945432,"seed":8650630},
{"piece":"tuft","x":-3.932334,"z":4.034719,"turn":5.364144,"scale":0.952776,"seed":6714162},
{"piece":"tuft","x":2.354243,"z":0.609464,"turn":0.867937,"scale":1.010076,"seed":2729754},
{"piece":"tuft","x":2.681693,"z":0.01201,"turn":0.103901,"scale":1.308947,"seed":278983},
{"piece":"tuft","x":3.104831,"z":0.086947,"turn":4.873062,"scale":0.891756,"seed":3074402},
{"piece":"tuft","x":2.760269,"z":-0.005734,"turn":0.052451,"scale":0.862054,"seed":6179955},
{"piece":"tuft","x":2.502606,"z":0.129809,"turn":5.001683,"scale":1.333594,"seed":1931794},
{"piece":"tuft","x":2.636677,"z":0.049348,"turn":1.23288,"scale":1.269696,"seed":8432284},
{"piece":"tuft","x":2.986012,"z":0.155274,"turn":1.700538,"scale":1.432159,"seed":5496907},
{"piece":"tuft","x":3.022055,"z":0.310927,"turn":2.731356,"scale":1.279892,"seed":6981227},
{"piece":"tuft","x":3.53584,"z":2.919973,"turn":2.482401,"scale":1.257603,"seed":3219773},
{"piece":"tuft","x":3.080279,"z":3.107573,"turn":2.498753,"scale":0.854205,"seed":6726861},
{"piece":"tuft","x":2.829938,"z":3.12027,"turn":0.998607,"scale":1.389306,"seed":5437374},
{"piece":"tuft","x":3.89091,"z":3.784111,"turn":0.485283,"scale":1.327906,"seed":6733301},
{"piece":"tuft","x":3.08415,"z":2.860027,"turn":3.251421,"scale":1.289636,"seed":7477304},
{"piece":"tuft","x":3.12421,"z":2.702647,"turn":3.636724,"scale":0.847735,"seed":6063552},
{"piece":"tuft","x":3.691934,"z":3.453985,"turn":4.558367,"scale":1.368145,"seed":3319302},
{"piece":"seedling","x":1.139497,"z":-2.14018,"turn":4.002845,"scale":0.810599,"seed":7099184},
{"piece":"seedling","x":1.789542,"z":-2.281717,"turn":1.971731,"scale":0.892345,"seed":3423692},
{"piece":"seedling","x":1.156719,"z":-2.624785,"turn":4.488026,"scale":0.854823,"seed":6921814},
{"piece":"seedling","x":1.478196,"z":-1.806919,"turn":2.108655,"scale":1.155754,"seed":6765780},
{"piece":"seedling","x":3.540803,"z":-2.261254,"turn":0.691154,"scale":1.016952,"seed":6602415},
{"piece":"seedling","x":3.652951,"z":-2.321548,"turn":6.076403,"scale":1.112789,"seed":6642343},
{"piece":"seedling","x":3.628102,"z":-1.903133,"turn":1.175556,"scale":1.214432,"seed":869608},
{"piece":"seedling","x":-0.287077,"z":-3.094222,"turn":5.51721,"scale":0.858498,"seed":7852117},
{"piece":"seedling","x":1.062723,"z":-0.148094,"turn":4.451299,"scale":0.745869,"seed":8690749},
{"piece":"seedling","x":1.150067,"z":-0.296464,"turn":1.185138,"scale":1.074489,"seed":6846460},
{"piece":"seedling","x":0.851497,"z":-1.046075,"turn":1.695701,"scale":1.109229,"seed":5883047},
{"piece":"seedling","x":1.050189,"z":-0.533776,"turn":2.263421,"scale":0.774034,"seed":3020365},
{"piece":"seedling","x":1.395426,"z":1.593954,"turn":3.065927,"scale":1.216105,"seed":5257467},
{"piece":"seedling","x":1.153199,"z":1.778861,"turn":4.449206,"scale":0.717352,"seed":2823110},
{"piece":"seedling","x":1.296101,"z":2.30357,"turn":1.910508,"scale":1.105747,"seed":6419877},
{"piece":"seedling","x":0.882902,"z":2.451739,"turn":0.515364,"scale":0.970433,"seed":4764797},
{"piece":"seedling","x":1.114798,"z":-3.391465,"turn":1.31028,"scale":1.041134,"seed":8661065},
{"piece":"seedling","x":1.442163,"z":-3.198852,"turn":4.741011,"scale":0.801311,"seed":3102394},
{"piece":"seedling","x":1.635543,"z":-3.450402,"turn":3.080181,"scale":1.074056,"seed":1400258},
{"piece":"seedling","x":1.040864,"z":-3.366385,"turn":3.798491,"scale":0.850833,"seed":2862094},
{"piece":"seedling","x":1.343119,"z":-2.639413,"turn":0.55366,"scale":0.956769,"seed":5451136},
{"piece":"seedling","x":1.303974,"z":-2.81714,"turn":4.547866,"scale":1.012969,"seed":5264596},
{"piece":"seedling","x":0.880617,"z":-2.309766,"turn":1.344913,"scale":0.764845,"seed":129369},
{"piece":"seedling","x":1.471421,"z":-2.923404,"turn":4.972926,"scale":1.095961,"seed":8229907},
{"piece":"seedling","x":0.520848,"z":3.870277,"turn":1.082874,"scale":1.024341,"seed":3882165},
{"piece":"seedling","x":-0.258061,"z":3.482421,"turn":3.867508,"scale":1.178356,"seed":4271722},
{"piece":"seedling","x":0.504162,"z":3.711362,"turn":1.317593,"scale":1.046659,"seed":6339276},
{"piece":"seedling","x":0.010186,"z":3.365042,"turn":1.577309,"scale":1.151494,"seed":8628500},
{"piece":"seedling","x":-0.915804,"z":-0.939596,"turn":1.592068,"scale":1.221117,"seed":3831671},
{"piece":"grass","x":-4.332727,"z":-0.576296,"turn":3.989476,"scale":1.177089,"seed":5181287},
{"piece":"grass","x":-4.313763,"z":-0.528316,"turn":0.692908,"scale":1.183477,"seed":1589341},
{"piece":"grass","x":-4.231619,"z":-0.764206,"turn":1.447049,"scale":0.779245,"seed":6732894},
{"piece":"grass","x":-4.136188,"z":-0.899529,"turn":1.961495,"scale":1.178995,"seed":1650221},
{"piece":"grass","x":4.157644,"z":1.252052,"turn":5.080215,"scale":1.021177,"seed":4863143},
{"piece":"grass","x":3.826776,"z":1.64395,"turn":1.110621,"scale":0.893365,"seed":6417222},
{"piece":"grass","x":3.737171,"z":1.495551,"turn":3.512253,"scale":1.04973,"seed":7160139},
{"piece":"grass","x":3.910493,"z":1.427773,"turn":3.017135,"scale":0.830995,"seed":3054422},
{"piece":"grass","x":1.404247,"z":3.135912,"turn":3.790951,"scale":1.013444,"seed":1347020},
{"piece":"grass","x":1.515869,"z":2.969387,"turn":0.553686,"scale":1.093819,"seed":3323918},
{"piece":"grass","x":2.042216,"z":2.857314,"turn":4.225055,"scale":1.114633,"seed":3374200},
{"piece":"grass","x":1.944757,"z":3.258442,"turn":3.727869,"scale":0.733577,"seed":1636361},
{"piece":"grass","x":2.793535,"z":-0.910741,"turn":0.248731,"scale":1.223497,"seed":4018281},
{"piece":"grass","x":2.789394,"z":-1.025718,"turn":3.122804,"scale":0.713523,"seed":2155568},
{"piece":"grass","x":2.645181,"z":-1.357371,"turn":2.745061,"scale":1.040288,"seed":7095583},
{"piece":"grass","x":2.602951,"z":-0.713141,"turn":3.708671,"scale":0.812472,"seed":2919883},
{"piece":"grass","x":1.724919,"z":2.371124,"turn":1.357194,"scale":0.783681,"seed":2231954},
{"piece":"grass","x":1.836739,"z":1.598952,"turn":2.798876,"scale":0.75732,"seed":6463346},
{"piece":"grass","x":2.122715,"z":2.161269,"turn":5.834104,"scale":0.863491,"seed":3231732},
{"piece":"grass","x":2.457863,"z":1.852102,"turn":3.087984,"scale":0.956291,"seed":4265260},
{"piece":"grass","x":-1.24469,"z":-3.954974,"turn":0.777546,"scale":0.753446,"seed":4945374},
{"piece":"grass","x":-1.886596,"z":-3.7533,"turn":0.781376,"scale":0.962351,"seed":8641646},
{"piece":"grass","x":-1.979745,"z":-3.870297,"turn":2.689355,"scale":0.88203,"seed":514167},
{"piece":"grass","x":-2.016675,"z":-3.680904,"turn":1.440859,"scale":0.770154,"seed":5853859},
{"piece":"grass","x":1.564207,"z":1.430218,"turn":5.903497,"scale":1.02969,"seed":6843823},
{"piece":"grass","x":1.221762,"z":1.863069,"turn":5.098964,"scale":1.024081,"seed":6657110},
{"piece":"grass","x":1.949751,"z":2.19515,"turn":2.79532,"scale":0.948927,"seed":6622958},
{"piece":"grass","x":1.260607,"z":1.500438,"turn":0.398846,"scale":0.7911,"seed":5907709},
{"piece":"grass","x":-2.793978,"z":4.653027,"turn":4.25225,"scale":0.745505,"seed":1503610},
{"piece":"grass","x":-4.149964,"z":-0.370134,"turn":4.090801,"scale":0.920303,"seed":3477002},
{"piece":"grass","x":-4.00489,"z":-0.721136,"turn":6.191622,"scale":1.211656,"seed":8038150},
{"piece":"grass","x":-4.71085,"z":-0.40805,"turn":0.320675,"scale":1.109422,"seed":3445678},
{"piece":"grass","x":1.684772,"z":-1.584931,"turn":1.781235,"scale":0.815116,"seed":7894891},
{"piece":"grass","x":1.37721,"z":-1.440794,"turn":6.224431,"scale":1.080835,"seed":2441996},
{"piece":"grass","x":1.703269,"z":-1.777483,"turn":0.624119,"scale":1.010309,"seed":4785787},
{"piece":"grass","x":1.8018,"z":-1.435561,"turn":0.080169,"scale":1.045158,"seed":4030945},
{"piece":"grass","x":-3.883835,"z":-1.959892,"turn":2.831303,"scale":0.990993,"seed":7227981},
{"piece":"grass","x":-4.394891,"z":-2.467234,"turn":2.955583,"scale":1.128276,"seed":6617838},
{"piece":"grass","x":-3.979051,"z":-2.693581,"turn":2.813495,"scale":0.879169,"seed":4987313},
{"piece":"grass","x":-0.01081,"z":-3.080507,"turn":4.327763,"scale":0.977064,"seed":4185129},
{"piece":"grass","x":-0.039316,"z":-3.672076,"turn":1.27667,"scale":0.859248,"seed":5256055},
{"piece":"grass","x":0.080596,"z":-3.801294,"turn":4.604529,"scale":0.911445,"seed":2142146},
{"piece":"grass","x":0.245485,"z":-3.61384,"turn":1.06151,"scale":0.819642,"seed":4957361},
{"piece":"grass","x":0.523197,"z":-4.056676,"turn":4.563671,"scale":1.224529,"seed":2625887},
{"piece":"grass","x":-2.8405,"z":-2.074263,"turn":6.22774,"scale":0.771393,"seed":4750026},
{"piece":"grass","x":-2.83475,"z":-2.069478,"turn":6.006165,"scale":1.088101,"seed":3608394},
{"piece":"grass","x":-2.92099,"z":-1.442672,"turn":2.447885,"scale":0.886933,"seed":4070364},
{"piece":"grass","x":-2.861205,"z":-1.793485,"turn":5.794639,"scale":0.822973,"seed":5295954},
{"piece":"grass","x":1.048711,"z":0.865629,"turn":2.747765,"scale":0.845313,"seed":2454304},
{"piece":"rush","x":1.5601,"z":-4.191208,"turn":4.319212,"scale":1.192646,"seed":5788226},
{"piece":"rush","x":2.017574,"z":-4.203455,"turn":1.867936,"scale":1.012587,"seed":5334556},
{"piece":"rush","x":1.944735,"z":-4.454293,"turn":6.061789,"scale":1.012303,"seed":2598564},
{"piece":"rush","x":2.267263,"z":-4.581545,"turn":2.558671,"scale":0.894577,"seed":3934098},
{"piece":"rush","x":1.838997,"z":-4.550234,"turn":1.215281,"scale":0.985233,"seed":3405897},
{"piece":"rush","x":0.786584,"z":-4.388516,"turn":3.75314,"scale":0.789745,"seed":7197530},
{"piece":"rush","x":0.393102,"z":-4.554156,"turn":2.251421,"scale":0.996056,"seed":252771},
{"piece":"rush","x":1.008645,"z":-4.328363,"turn":1.588758,"scale":1.122501,"seed":7396398},
{"piece":"rush","x":0.20777,"z":-4.398468,"turn":1.252356,"scale":1.145266,"seed":2627948},
{"piece":"club","x":3.369835,"z":0.670618,"turn":0.34564,"scale":0.795209,"seed":2114070},
{"piece":"club","x":2.840841,"z":0.740873,"turn":5.094228,"scale":1.130687,"seed":4064631},
{"piece":"club","x":2.665323,"z":1.008777,"turn":5.070176,"scale":1.04078,"seed":3659429},
{"piece":"club","x":1.777608,"z":3.102605,"turn":4.335184,"scale":0.965134,"seed":2421970},
{"piece":"club","x":1.459128,"z":3.640965,"turn":5.001154,"scale":0.712027,"seed":4653805},
{"piece":"club","x":1.756057,"z":3.598993,"turn":6.20954,"scale":0.947132,"seed":3307919},
{"piece":"club","x":4.311865,"z":1.316522,"turn":3.240517,"scale":1.171129,"seed":4684104},
{"piece":"club","x":4.902819,"z":1.601228,"turn":1.357917,"scale":1.168357,"seed":3245930},
{"piece":"club","x":4.691128,"z":1.324834,"turn":3.516365,"scale":1.147348,"seed":8634776},
{"piece":"club","x":0.764858,"z":4.345617,"turn":2.047963,"scale":0.856733,"seed":5100270},
{"piece":"club","x":-0.083839,"z":4.407885,"turn":2.30899,"scale":0.887242,"seed":1185982},
{"piece":"club","x":0.663312,"z":4.237702,"turn":6.028063,"scale":0.917275,"seed":4974370},
{"piece":"sorrel","x":3.350721,"z":1.477975,"turn":5.549243,"scale":0.958311,"seed":4930758},
{"piece":"sorrel","x":3.23829,"z":1.009215,"turn":1.158333,"scale":0.948602,"seed":3955879},
{"piece":"sorrel","x":3.295066,"z":1.030731,"turn":2.54274,"scale":1.229171,"seed":7941282},
{"piece":"sorrel","x":3.280721,"z":1.264956,"turn":0.339671,"scale":0.7606,"seed":823179},
{"piece":"sorrel","x":0.02483,"z":2.665832,"turn":4.722357,"scale":1.158978,"seed":2662235},
{"piece":"sorrel","x":0.32968,"z":2.907208,"turn":4.748764,"scale":1.037117,"seed":2423712},
{"piece":"sorrel","x":-0.237814,"z":2.488968,"turn":1.261277,"scale":0.785281,"seed":6037087},
{"piece":"sorrel","x":0.305476,"z":2.766587,"turn":2.724874,"scale":1.127825,"seed":4293837},
{"piece":"sorrel","x":0.984657,"z":-2.437322,"turn":2.855749,"scale":0.880388,"seed":4806253},
{"piece":"sorrel","x":0.86374,"z":-2.593407,"turn":4.17628,"scale":1.223204,"seed":6182260},
{"piece":"sorrel","x":1.155752,"z":-2.642952,"turn":4.667068,"scale":0.830015,"seed":7631702},
{"piece":"sorrel","x":0.991155,"z":-2.280386,"turn":4.722651,"scale":0.957391,"seed":2164023},
{"piece":"sorrel","x":-1.977406,"z":1.739719,"turn":2.876813,"scale":0.723409,"seed":6994707},
{"piece":"sorrel","x":-2.414617,"z":1.547053,"turn":3.388463,"scale":0.948255,"seed":2535404},
{"piece":"sorrel","x":-2.275163,"z":1.78092,"turn":5.689093,"scale":0.979931,"seed":8723818},
{"piece":"sorrel","x":-2.263763,"z":1.650665,"turn":1.143161,"scale":0.72817,"seed":6547472},
{"piece":"strawberry","x":-3.053059,"z":1.149007,"turn":1.779207,"scale":1.162044,"seed":5627037},
{"piece":"strawberry","x":-3.076852,"z":1.277709,"turn":5.568639,"scale":0.724888,"seed":49945},
{"piece":"strawberry","x":-2.758543,"z":0.861847,"turn":1.38848,"scale":1.173751,"seed":4808334},
{"piece":"strawberry","x":-0.40744,"z":-3.76,"turn":3.401788,"scale":1.002546,"seed":1857139},
{"piece":"strawberry","x":-0.26926,"z":-3.426268,"turn":1.568356,"scale":1.05234,"seed":663562},
{"piece":"strawberry","x":-0.384942,"z":-3.236882,"turn":5.270022,"scale":0.907246,"seed":3276567},
{"piece":"strawberry","x":0.529783,"z":-3.509112,"turn":2.372914,"scale":0.710195,"seed":6718265},
{"piece":"strawberry","x":0.400482,"z":-3.750058,"turn":4.019381,"scale":0.879257,"seed":2108210},
{"piece":"strawberry","x":0.46032,"z":-3.959483,"turn":3.284741,"scale":0.756318,"seed":4933804},
{"piece":"violet","x":1.981055,"z":2.961025,"turn":3.667863,"scale":0.889827,"seed":99600},
{"piece":"violet","x":2.335936,"z":3.104031,"turn":0.806071,"scale":1.182403,"seed":488128},
{"piece":"violet","x":2.449315,"z":2.875782,"turn":5.91892,"scale":1.047746,"seed":354496},
{"piece":"violet","x":4.672556,"z":0.82316,"turn":5.555655,"scale":0.747329,"seed":8192301},
{"piece":"violet","x":4.375711,"z":0.735713,"turn":4.218557,"scale":0.808808,"seed":3700799},
{"piece":"violet","x":4.290894,"z":0.477798,"turn":2.415989,"scale":0.877849,"seed":362773},
{"piece":"violet","x":1.34963,"z":4.567789,"turn":1.270412,"scale":1.072339,"seed":2859106},
{"piece":"violet","x":1.348159,"z":4.357942,"turn":0.299896,"scale":1.161439,"seed":7282140},
{"piece":"violet","x":1.093303,"z":4.35076,"turn":5.694307,"scale":0.926273,"seed":6489746},
{"piece":"shield","x":-3.725284,"z":1.397141,"turn":0.465451,"scale":0.807597,"seed":7196718},
{"piece":"shield","x":-3.071747,"z":1.150955,"turn":6.248444,"scale":0.919912,"seed":6037576},
{"piece":"shield","x":-3.481887,"z":1.633223,"turn":3.056356,"scale":0.749541,"seed":7788027},
{"piece":"shield","x":-3.279611,"z":1.139849,"turn":5.293006,"scale":1.196844,"seed":7635297},
{"piece":"shield","x":3.43765,"z":-4.190904,"turn":3.54171,"scale":0.946201,"seed":587714},
{"piece":"shield","x":3.50957,"z":-4.015059,"turn":5.531311,"scale":0.908703,"seed":1066751},
{"piece":"shield","x":3.0536,"z":-4.010487,"turn":5.837014,"scale":0.872417,"seed":3673726},
{"piece":"shield","x":3.216009,"z":-3.947534,"turn":5.330685,"scale":1.100143,"seed":7926672},
{"piece":"shield","x":1.113102,"z":1.803006,"turn":0.503382,"scale":0.936161,"seed":2871063},
{"piece":"shield","x":1.336942,"z":2.214753,"turn":1.521093,"scale":0.768325,"seed":1789963},
{"piece":"shield","x":1.44831,"z":1.709613,"turn":0.270328,"scale":0.942705,"seed":847772},
{"piece":"shield","x":1.123392,"z":1.742602,"turn":3.343987,"scale":0.877297,"seed":430748},
{"piece":"shield","x":3.870033,"z":-2.291598,"turn":0.090936,"scale":0.783037,"seed":774384},
{"piece":"shield","x":4.34323,"z":-2.203103,"turn":5.608911,"scale":1.001946,"seed":2913330},
{"piece":"shield","x":4.283687,"z":-1.966215,"turn":1.975013,"scale":0.821194,"seed":683412},
{"piece":"wintergreen","x":4.392875,"z":-1.24964,"turn":0.301208,"scale":0.74799,"seed":990834},
{"piece":"wintergreen","x":4.232333,"z":-1.316897,"turn":4.801563,"scale":0.89141,"seed":7191479},
{"piece":"wintergreen","x":4.369228,"z":-1.077699,"turn":5.221596,"scale":1.124213,"seed":6378711},
{"piece":"wintergreen","x":4.563354,"z":-1.021346,"turn":5.473312,"scale":0.892868,"seed":8237311},
{"piece":"wintergreen","x":4.522109,"z":2.054602,"turn":2.488407,"scale":0.885216,"seed":5344783},
{"piece":"wintergreen","x":4.636985,"z":1.61098,"turn":2.865811,"scale":0.789598,"seed":5832348},
{"piece":"wintergreen","x":4.489337,"z":1.712438,"turn":1.830209,"scale":0.974542,"seed":83759},
{"piece":"wintergreen","x":4.510927,"z":1.719914,"turn":5.142478,"scale":0.875775,"seed":1957882},
{"piece":"wintergreen","x":4.120269,"z":0.871827,"turn":3.66921,"scale":1.105564,"seed":1497705},
{"piece":"wintergreen","x":3.864856,"z":0.967015,"turn":2.446117,"scale":0.762265,"seed":7869868},
{"piece":"wintergreen","x":4.262126,"z":1.204549,"turn":5.821617,"scale":0.884973,"seed":7845249},
{"piece":"barkflake","x":2.868128,"z":-3.320268,"turn":1.234285,"scale":1.161547,"seed":6314080},
{"piece":"barkflake","x":3.058602,"z":-3.286072,"turn":2.384993,"scale":1.037002,"seed":6299578},
{"piece":"barkflake","x":3.274041,"z":-3.250564,"turn":3.341074,"scale":1.129861,"seed":1735131},
{"piece":"barkflake","x":-3.394772,"z":-3.057409,"turn":5.68664,"scale":1.213329,"seed":2992574},
{"piece":"barkflake","x":-3.788361,"z":-2.369198,"turn":2.215791,"scale":1.034214,"seed":8668684},
{"piece":"barkflake","x":-3.197154,"z":-2.844178,"turn":2.196296,"scale":0.853006,"seed":3814831},
{"piece":"barkflake","x":-1.130767,"z":4.194018,"turn":2.220673,"scale":1.19514,"seed":1418235},
{"piece":"barkflake","x":-1.222957,"z":3.957655,"turn":5.061093,"scale":0.946244,"seed":7994932},
{"piece":"barkflake","x":-0.912276,"z":4.337817,"turn":0.2462,"scale":0.752178,"seed":5176722},
{"piece":"barkflake","x":-2.836075,"z":3.081575,"turn":5.433181,"scale":0.747814,"seed":4116558},
{"piece":"barkflake","x":-2.910004,"z":2.839024,"turn":5.172286,"scale":0.852562,"seed":559530},
{"piece":"barkflake","x":-3.071693,"z":2.741944,"turn":4.214179,"scale":1.136013,"seed":2986039},
{"piece":"barkflake","x":-1.586913,"z":-3.575573,"turn":3.104643,"scale":0.927278,"seed":8027452},
{"piece":"barkflake","x":-1.883286,"z":-3.525122,"turn":1.218571,"scale":1.184286,"seed":816369},
{"piece":"barkflake","x":-2.113364,"z":-3.745278,"turn":1.095934,"scale":0.772727,"seed":6627149},
{"piece":"barkflake","x":0.674044,"z":-0.350326,"turn":0.380735,"scale":0.940964,"seed":7936698},
{"piece":"barkflake","x":0.761423,"z":-0.711233,"turn":2.010825,"scale":0.935411,"seed":2295136},
{"piece":"barkflake","x":0.838284,"z":-0.68202,"turn":5.958756,"scale":0.807103,"seed":8496836},
{"piece":"twig","x":-1.579574,"z":3.242523,"turn":3.261671,"scale":1.227968,"seed":7158743},
{"piece":"twig","x":-1.991655,"z":3.594317,"turn":4.425283,"scale":0.873206,"seed":1875818},
{"piece":"twig","x":-1.342152,"z":3.517984,"turn":4.150523,"scale":0.951321,"seed":3273168},
{"piece":"twig","x":-0.386537,"z":1.473562,"turn":3.277229,"scale":0.8475,"seed":6964927},
{"piece":"twig","x":-0.786594,"z":1.445532,"turn":1.542,"scale":1.153329,"seed":8676187},
{"piece":"twig","x":-0.250495,"z":1.760117,"turn":5.201526,"scale":0.850608,"seed":3793609},
{"piece":"twig","x":-0.19037,"z":-4.295718,"turn":0.324289,"scale":1.092258,"seed":1331446},
{"piece":"twig","x":-0.03372,"z":-4.434896,"turn":2.640355,"scale":0.744321,"seed":6654934},
{"piece":"twig","x":-0.556328,"z":-4.531362,"turn":0.992698,"scale":1.029517,"seed":6001455},
{"piece":"twig","x":-1.619271,"z":0.072561,"turn":4.724364,"scale":0.829687,"seed":1166294},
{"piece":"twig","x":-1.674585,"z":0.334224,"turn":2.739402,"scale":1.059545,"seed":3823242},
{"piece":"twig","x":-1.602456,"z":0.240056,"turn":0.283326,"scale":0.884831,"seed":1789385},
{"piece":"twig","x":0.169262,"z":-2.773545,"turn":5.517886,"scale":0.875131,"seed":5255762},
{"piece":"twig","x":0.401479,"z":-3.494509,"turn":4.879596,"scale":0.950105,"seed":7445866},
{"piece":"twig","x":0.907007,"z":-3.596534,"turn":0.239749,"scale":0.742875,"seed":1745448},
{"piece":"twig","x":-1.880239,"z":-2.38662,"turn":0.426489,"scale":1.146383,"seed":781522},
{"piece":"twig","x":-1.277151,"z":-2.248955,"turn":3.902131,"scale":1.138098,"seed":2407920},
{"piece":"twig","x":-1.538664,"z":-2.293815,"turn":2.191189,"scale":0.7344,"seed":557434},
{"piece":"twig","x":0.193886,"z":-2.684569,"turn":3.901426,"scale":0.729552,"seed":4075166},
{"piece":"twig","x":0.272272,"z":-2.501516,"turn":0.22692,"scale":0.944029,"seed":553072},
{"piece":"twig","x":0.10396,"z":-2.165166,"turn":3.55808,"scale":1.074268,"seed":4291529},
{"piece":"twig","x":0.403507,"z":-1.64807,"turn":4.759892,"scale":0.819595,"seed":3211107},
{"piece":"twig","x":0.908579,"z":-1.788368,"turn":3.747455,"scale":0.861179,"seed":5269347},
{"piece":"stone","x":-2.18375,"z":-3.091107,"turn":5.659043,"scale":0.965718,"seed":24021},
{"piece":"stone","x":-2.648522,"z":-2.97591,"turn":5.527852,"scale":1.07575,"seed":411943},
{"piece":"stone","x":-2.137336,"z":-3.367496,"turn":3.559778,"scale":0.820003,"seed":2494365},
{"piece":"stone","x":-2.166551,"z":-3.394265,"turn":2.041288,"scale":1.122711,"seed":1349936},
{"piece":"stone","x":3.418792,"z":-0.987639,"turn":1.102664,"scale":0.720292,"seed":6897191},
{"piece":"stone","x":3.990647,"z":-1.287794,"turn":4.759002,"scale":1.065156,"seed":5517482},
{"piece":"stone","x":3.55074,"z":-0.878388,"turn":2.917128,"scale":0.791381,"seed":5015297},
{"piece":"stone","x":3.599728,"z":-0.839886,"turn":0.451835,"scale":1.063353,"seed":118071},
{"piece":"stone","x":-4.365022,"z":2.066191,"turn":2.229969,"scale":1.062392,"seed":5114731},
{"piece":"stone","x":-3.909236,"z":2.249957,"turn":5.27277,"scale":1.059711,"seed":3032859},
{"piece":"stone","x":-4.146476,"z":2.561098,"turn":3.65351,"scale":1.059747,"seed":6771900},
{"piece":"stone","x":-4.023066,"z":2.545652,"turn":5.707299,"scale":1.096331,"seed":5867012},
{"piece":"stone","x":-3.231174,"z":-3.588058,"turn":2.327536,"scale":0.973377,"seed":1248392},
{"piece":"stone","x":-2.800273,"z":-3.738978,"turn":5.31673,"scale":0.800923,"seed":3266283},
{"piece":"stone","x":-2.968464,"z":-3.904879,"turn":3.146503,"scale":1.044478,"seed":1711759},
{"piece":"stone","x":-3.075502,"z":-3.684702,"turn":4.176443,"scale":1.020405,"seed":1149540},
{"piece":"stone","x":2.998288,"z":-3.095187,"turn":3.935615,"scale":1.176199,"seed":7426281},
{"piece":"stone","x":3.513708,"z":-2.605621,"turn":4.910954,"scale":0.905959,"seed":7368},
{"piece":"stone","x":3.067846,"z":-3.219997,"turn":2.696479,"scale":1.167223,"seed":3201000},
{"piece":"stone","x":3.37347,"z":-3.384811,"turn":0.781018,"scale":1.001511,"seed":5827149},
{"piece":"stone","x":0.656224,"z":-1.253117,"turn":3.996806,"scale":0.869325,"seed":4407644},
{"piece":"stone","x":0.751731,"z":-1.648498,"turn":0.765356,"scale":1.117426,"seed":2371285},
{"piece":"stone","x":0.523789,"z":-1.190702,"turn":3.075382,"scale":0.717376,"seed":3799665},
{"piece":"cap","x":1.20317,"z":2.157963,"turn":3.390021,"scale":0.865309,"seed":3450227},
{"piece":"cap","x":0.992552,"z":1.69938,"turn":0.170794,"scale":1.229146,"seed":893784},
{"piece":"cap","x":0.901444,"z":1.893056,"turn":5.782438,"scale":1.185368,"seed":5539122},
{"piece":"cap","x":0.996398,"z":2.422609,"turn":4.331717,"scale":0.761647,"seed":971566},
{"piece":"cap","x":-4.562869,"z":4.25626,"turn":3.922402,"scale":1.121567,"seed":8339992},
{"piece":"cap","x":-4.454405,"z":3.722937,"turn":6.139352,"scale":1.222339,"seed":1607496},
{"piece":"cap","x":-4.486514,"z":3.924942,"turn":3.558801,"scale":0.999399,"seed":623350},
{"piece":"cap","x":-4.293461,"z":3.776471,"turn":3.466762,"scale":0.790639,"seed":4988708},
{"piece":"cap","x":-3.277641,"z":1.286058,"turn":0.781741,"scale":1.202113,"seed":1736837},
{"piece":"toadstool","x":-3.975819,"z":2.077555,"turn":3.649999,"scale":0.726441,"seed":6836924},
{"piece":"toadstool","x":-3.777895,"z":2.383081,"turn":3.690424,"scale":0.860212,"seed":7457068},
{"piece":"toadstool","x":-3.749503,"z":2.120853,"turn":1.147929,"scale":0.792367,"seed":5436265},
{"piece":"toadstool","x":-3.674123,"z":2.051391,"turn":3.186184,"scale":1.219581,"seed":297303},
{"piece":"toadstool","x":-2.208293,"z":-3.772739,"turn":2.581673,"scale":1.213796,"seed":7921288},
{"piece":"toadstool","x":-2.363292,"z":-3.855655,"turn":0.415888,"scale":1.011572,"seed":8730039},
{"piece":"toadstool","x":-2.374327,"z":-3.702378,"turn":2.759936,"scale":1.074221,"seed":1062412},
{"piece":"toadstool","x":-1.956822,"z":-3.926973,"turn":3.386223,"scale":1.018762,"seed":3256374},
{"piece":"chanterelle","x":-1.475279,"z":4.093285,"turn":1.110837,"scale":0.780658,"seed":5895512},
{"piece":"chanterelle","x":-1.330915,"z":4.045379,"turn":4.834468,"scale":0.779511,"seed":4861780},
{"piece":"chanterelle","x":-1.567699,"z":4.207047,"turn":1.018445,"scale":1.13467,"seed":3681234},
{"piece":"chanterelle","x":-4.742682,"z":1.548448,"turn":1.470711,"scale":0.737884,"seed":5716119},
{"piece":"chanterelle","x":-4.412127,"z":1.611479,"turn":3.377224,"scale":0.949091,"seed":4472035},
{"piece":"chanterelle","x":-4.393198,"z":1.150383,"turn":3.980192,"scale":0.952694,"seed":2620963},
{"piece":"chanterelle","x":0.66668,"z":2.418194,"turn":0.524363,"scale":1.051489,"seed":6535518},
{"piece":"chanterelle","x":0.70812,"z":2.947057,"turn":5.661661,"scale":0.853472,"seed":7586110},
{"piece":"chanterelle","x":1.227628,"z":2.545485,"turn":1.041892,"scale":0.914982,"seed":8697453},
{"piece":"chanterelle","x":1.054985,"z":2.486642,"turn":3.55392,"scale":0.847778,"seed":3849537},
{"piece":"pebbles","x":-0.304437,"z":-1.67482,"turn":2.660392,"scale":1.180088,"seed":8549376},
{"piece":"pebbles","x":0.454623,"z":-2.283744,"turn":3.645592,"scale":0.826064,"seed":1460103},
{"piece":"pebbles","x":0.266216,"z":-2.296982,"turn":6.183255,"scale":1.008822,"seed":8843025},
{"piece":"pebbles","x":0.432171,"z":-2.273188,"turn":3.435782,"scale":1.029003,"seed":8294451},
{"piece":"pebbles","x":0.904129,"z":1.278851,"turn":4.721246,"scale":1.032999,"seed":7791801},
{"piece":"pebbles","x":0.447565,"z":1.281105,"turn":5.74541,"scale":1.179359,"seed":6845907},
{"piece":"pebbles","x":0.993433,"z":1.51947,"turn":0.421714,"scale":1.083704,"seed":6554947},
{"piece":"pebbles","x":0.578971,"z":1.30258,"turn":4.412702,"scale":1.116493,"seed":1931791},
{"piece":"pebbles","x":0.504222,"z":-2.007933,"turn":1.845673,"scale":1.209937,"seed":1361403},
{"piece":"pebbles","x":0.21045,"z":-2.09394,"turn":4.72092,"scale":1.197196,"seed":1688832},
{"piece":"pebbles","x":0.45925,"z":-1.998753,"turn":1.907779,"scale":0.954931,"seed":1941434},
{"piece":"pebbles","x":0.762621,"z":-2.64688,"turn":5.253937,"scale":1.090641,"seed":7053880},
{"piece":"pebbles","x":2.419589,"z":2.297059,"turn":0.602671,"scale":1.115623,"seed":6716809},
{"piece":"cone","x":-3.587336,"z":-2.309193,"turn":5.872568,"scale":0.797407,"seed":3214697},
{"piece":"cone","x":-2.968447,"z":-2.824355,"turn":3.146045,"scale":1.009241,"seed":4205147},
{"piece":"cone","x":-3.276059,"z":-2.208128,"turn":5.297289,"scale":0.812537,"seed":5524960},
{"piece":"cone","x":0.024776,"z":3.785534,"turn":4.049403,"scale":0.784059,"seed":1236951},
{"piece":"cone","x":0.142413,"z":4.141249,"turn":2.936294,"scale":1.045757,"seed":2879718},
{"piece":"cone","x":0.408661,"z":4.341629,"turn":4.16613,"scale":0.779137,"seed":8007304},
{"piece":"cone","x":-0.861426,"z":3.703782,"turn":2.92937,"scale":1.039312,"seed":7866009},
{"piece":"cone","x":-0.931706,"z":3.298618,"turn":5.987712,"scale":1.085191,"seed":2865152},
{"piece":"cone","x":-0.738949,"z":3.616858,"turn":3.958147,"scale":0.973286,"seed":8338768},
{"piece":"cone","x":-4.4486,"z":-1.088192,"turn":1.544019,"scale":1.001477,"seed":3671601},
{"piece":"cone","x":-4.600684,"z":-1.21189,"turn":4.386499,"scale":1.170879,"seed":6638766},
{"piece":"cone","x":-3.839743,"z":-1.070253,"turn":3.895869,"scale":1.184196,"seed":1258343},
{"piece":"cone","x":1.823906,"z":4.343161,"turn":2.893631,"scale":0.831648,"seed":1191235},
{"piece":"cone","x":2.506261,"z":4.175795,"turn":2.932215,"scale":0.754524,"seed":3984529},
{"piece":"cone","x":2.003234,"z":4.334688,"turn":1.446775,"scale":0.733899,"seed":4788458},
{"piece":"cone","x":-3.400282,"z":-1.087314,"turn":5.288844,"scale":1.179823,"seed":2306},
{"piece":"cone","x":-2.70677,"z":-1.191221,"turn":2.107728,"scale":0.786427,"seed":1065252},
{"piece":"cone","x":-2.953305,"z":-0.514576,"turn":4.880866,"scale":1.099264,"seed":2030152},
{"piece":"cone","x":0.41705,"z":3.344777,"turn":1.887006,"scale":1.08184,"seed":6334962},
{"piece":"cone","x":0.684081,"z":3.663448,"turn":0.143197,"scale":0.92867,"seed":3947101},
{"piece":"cone","x":0.859659,"z":2.906898,"turn":2.13616,"scale":1.075142,"seed":4244643},
{"piece":"cone","x":1.621567,"z":-0.726623,"turn":5.636805,"scale":0.917267,"seed":459573},
{"piece":"cone","x":1.941905,"z":-0.894114,"turn":3.780322,"scale":1.171834,"seed":1400379},
{"piece":"cone","x":2.193056,"z":-0.781951,"turn":3.548603,"scale":1.063964,"seed":7944768},
{"piece":"acorn","x":0.940455,"z":-0.067573,"turn":3.187039,"scale":1.035701,"seed":1142383},
{"piece":"acorn","x":0.902515,"z":-0.446778,"turn":2.815097,"scale":1.219117,"seed":6315424},
{"piece":"acorn","x":0.969487,"z":0.201127,"turn":0.103957,"scale":0.802469,"seed":1788308},
{"piece":"acorn","x":-0.276297,"z":-2.175465,"turn":0.943249,"scale":1.172129,"seed":1292801},
{"piece":"acorn","x":-0.345147,"z":-2.143115,"turn":1.995096,"scale":1.080422,"seed":8686518},
{"piece":"acorn","x":-0.713723,"z":-2.280685,"turn":5.596455,"scale":0.920543,"seed":6629553},
{"piece":"acorn","x":0.264238,"z":1.515526,"turn":0.590701,"scale":1.031391,"seed":6767350},
{"piece":"acorn","x":0.641801,"z":1.383289,"turn":2.711861,"scale":0.870728,"seed":107172},
{"piece":"acorn","x":0.368606,"z":1.967148,"turn":1.192503,"scale":0.936056,"seed":5644249},
{"piece":"acorn","x":3.987685,"z":2.963263,"turn":5.649656,"scale":1.187887,"seed":2490649},
{"piece":"acorn","x":3.508173,"z":2.777896,"turn":0.890943,"scale":0.754373,"seed":6880787},
{"piece":"seed","x":-0.858419,"z":-3.470035,"turn":1.657005,"scale":0.835785,"seed":7240307},
{"piece":"seed","x":-0.029479,"z":-3.324122,"turn":3.482433,"scale":1.078122,"seed":7258432},
{"piece":"seed","x":4.235845,"z":0.480107,"turn":5.882097,"scale":1.016464,"seed":6560545},
{"piece":"seed","x":3.881929,"z":0.039473,"turn":4.785577,"scale":1.094033,"seed":2757491},
{"piece":"seed","x":2.319382,"z":0.826348,"turn":5.839623,"scale":1.097297,"seed":3719923},
{"piece":"seed","x":2.090587,"z":0.826198,"turn":2.325787,"scale":0.84964,"seed":2208475},
{"piece":"seed","x":3.739942,"z":1.922591,"turn":5.568262,"scale":1.183943,"seed":490080},
{"piece":"seed","x":3.388961,"z":1.856215,"turn":1.640962,"scale":1.160114,"seed":5354458},
{"piece":"seed","x":4.160994,"z":4.430083,"turn":1.936622,"scale":1.010533,"seed":178901},
{"piece":"seed","x":4.114242,"z":4.772673,"turn":1.056598,"scale":0.950163,"seed":7557252},
{"piece":"lichen","x":-2.572146,"z":-0.325229,"turn":2.086039,"scale":0.998639,"seed":7850093},
{"piece":"lichen","x":-2.695472,"z":-0.609214,"turn":3.965176,"scale":1.206109,"seed":7618678},
{"piece":"lichen","x":-3.201876,"z":-0.665265,"turn":2.367082,"scale":0.814016,"seed":8166442},
{"piece":"lichen","x":-2.816874,"z":-0.815248,"turn":1.650595,"scale":0.779099,"seed":7505800},
{"piece":"lichen","x":-2.573577,"z":-1.148199,"turn":5.670004,"scale":0.766549,"seed":1957097},
{"piece":"lichen","x":-2.742267,"z":-1.021521,"turn":1.929897,"scale":1.144645,"seed":4258354},
{"piece":"lichen","x":-2.863821,"z":-0.987619,"turn":0.771179,"scale":0.801932,"seed":419050},
{"piece":"lichen","x":-2.647551,"z":-1.19042,"turn":0.968681,"scale":0.73106,"seed":4837319},
{"piece":"lichen","x":2.564271,"z":-0.259516,"turn":4.151631,"scale":1.023557,"seed":1974277},
{"piece":"lichen","x":3.076807,"z":-0.447937,"turn":1.977726,"scale":0.780807,"seed":2989551},
{"piece":"lichen","x":2.434301,"z":-0.208765,"turn":2.111314,"scale":1.184115,"seed":7052580},
{"piece":"lichen","x":2.669447,"z":-0.163002,"turn":3.117199,"scale":1.134811,"seed":5717320},
{"piece":"lichen","x":3.080277,"z":-2.517303,"turn":4.975623,"scale":0.906213,"seed":5218094},
{"piece":"lichen","x":2.911022,"z":-2.768346,"turn":5.68491,"scale":1.068155,"seed":7596691},
{"piece":"lichen","x":3.493274,"z":-2.246624,"turn":4.508321,"scale":1.115019,"seed":2668269},
{"piece":"sprout","x":-2.639091,"z":3.181234,"turn":3.022456,"scale":0.773117,"seed":4037580},
{"piece":"sprout","x":-2.385352,"z":3.831595,"turn":0.898835,"scale":1.05296,"seed":832523},
{"piece":"sprout","x":-2.339101,"z":3.1923,"turn":6.258504,"scale":0.997525,"seed":8273007},
{"piece":"sprout","x":-2.568206,"z":-1.77381,"turn":0.091864,"scale":1.174155,"seed":3186531},
{"piece":"sprout","x":-2.174829,"z":-1.818441,"turn":3.55959,"scale":0.876174,"seed":1615803},
{"piece":"sprout","x":-1.947406,"z":-1.422249,"turn":3.238929,"scale":0.787789,"seed":3280747},
{"piece":"sprout","x":1.741852,"z":-2.866645,"turn":0.641951,"scale":1.051045,"seed":5091583},
{"piece":"sprout","x":1.853267,"z":-3.088706,"turn":1.664437,"scale":0.80825,"seed":689862},
{"piece":"sprout","x":2.345772,"z":-3.044259,"turn":2.285163,"scale":1.014656,"seed":3513511},
{"piece":"sprout","x":3.158643,"z":3.110734,"turn":0.043642,"scale":1.165333,"seed":6745986},
{"piece":"sprout","x":2.821934,"z":2.99504,"turn":5.902059,"scale":1.214844,"seed":2341618},
{"piece":"sprout","x":3.484405,"z":3.718853,"turn":5.256281,"scale":1.070987,"seed":5873583},
{"piece":"woodlouse","x":3.466646,"z":1.971001,"turn":1.276137,"scale":1.206534,"seed":5299438},
{"piece":"woodlouse","x":4.004797,"z":2.621363,"turn":1.018974,"scale":0.928899,"seed":1995811},
{"piece":"woodlouse","x":3.508152,"z":2.589658,"turn":4.950793,"scale":0.753699,"seed":1349512},
{"piece":"woodlouse","x":-2.516898,"z":-3.468382,"turn":5.019517,"scale":0.882543,"seed":1053956},
{"piece":"woodlouse","x":-3.082472,"z":-3.451092,"turn":0.761225,"scale":1.064985,"seed":6485584},
{"piece":"woodlouse","x":-2.701048,"z":-3.277076,"turn":0.733471,"scale":0.91861,"seed":6811351},
{"piece":"woodlouse","x":-2.453125,"z":-0.829811,"turn":3.130058,"scale":1.058195,"seed":4897371},
{"piece":"liverwort","x":-2.752346,"z":-2.563366,"turn":5.909863,"scale":1.118124,"seed":5683089},
{"piece":"liverwort","x":-2.452173,"z":-2.717055,"turn":5.262596,"scale":0.843321,"seed":4161760},
{"piece":"liverwort","x":-2.117818,"z":-2.415123,"turn":0.129318,"scale":1.012905,"seed":8626507},
{"piece":"liverwort","x":-2.526038,"z":-3.056826,"turn":2.038074,"scale":0.800207,"seed":3229077},
{"piece":"liverwort","x":3.308767,"z":4.663325,"turn":2.247978,"scale":0.909645,"seed":1918975},
{"piece":"liverwort","x":3.251151,"z":4.834233,"turn":1.063935,"scale":0.972235,"seed":2676406},
{"piece":"liverwort","x":3.940074,"z":4.775839,"turn":3.401133,"scale":0.94157,"seed":392829},
{"piece":"liverwort","x":3.409729,"z":4.75951,"turn":3.771708,"scale":1.108714,"seed":618953},
{"piece":"liverwort","x":4.214501,"z":1.411955,"turn":5.928086,"scale":1.146887,"seed":8947775},
{"piece":"liverwort","x":4.225301,"z":0.788357,"turn":3.791112,"scale":0.789944,"seed":3749342},
{"piece":"liverwort","x":4.602268,"z":1.126772,"turn":1.110211,"scale":1.222977,"seed":3371670},
{"piece":"liverwort","x":4.542825,"z":1.291832,"turn":2.545052,"scale":0.959087,"seed":3250128},
{"piece":"feather","x":2.693548,"z":-3.169765,"turn":1.241879,"scale":1.15124,"seed":4207437},
{"piece":"feather","x":-2.541559,"z":-0.332679,"turn":3.356846,"scale":0.987413,"seed":7398971},
{"piece":"feather","x":1.85674,"z":4.796182,"turn":5.194847,"scale":0.894561,"seed":4692913},
{"piece":"feather","x":-4.534613,"z":4.485049,"turn":4.117079,"scale":0.722475,"seed":4229430},
{"piece":"snail","x":0.019632,"z":1.439554,"turn":2.96231,"scale":0.869224,"seed":2370211},
{"piece":"snail","x":2.036448,"z":-3.147199,"turn":2.288749,"scale":1.191759,"seed":5448216},
{"piece":"snail","x":1.576984,"z":1.739334,"turn":1.583668,"scale":0.936722,"seed":4308476},
{"piece":"snail","x":-4.296599,"z":-2.455975,"turn":1.870951,"scale":0.777268,"seed":1064203},
{"piece":"beetle","x":3.531673,"z":-4.145205,"turn":4.337581,"scale":1.101069,"seed":3359285},
{"piece":"beetle","x":3.308272,"z":-3.462854,"turn":1.691903,"scale":1.125466,"seed":4546797},
{"piece":"beetle","x":-2.99599,"z":-4.734085,"turn":4.232838,"scale":0.869133,"seed":3808146},
{"piece":"beetle","x":2.334165,"z":-2.669905,"turn":1.199232,"scale":0.771338,"seed":6128756},
{"piece":"beetle","x":-1.478555,"z":-2.068848,"turn":4.590711,"scale":1.096271,"seed":5586859},
{"piece":"beetle","x":4.384229,"z":-3.242806,"turn":0.751681,"scale":1.10465,"seed":3859095},
{"piece":"rosette","x":2.309899,"z":0.691302,"turn":5.832571,"scale":0.824933,"seed":2098226},
{"piece":"rosette","x":2.271011,"z":1.048627,"turn":4.646363,"scale":1.011882,"seed":425569},
{"piece":"rosette","x":2.289256,"z":0.880754,"turn":2.363551,"scale":1.098251,"seed":7296204},
{"piece":"rosette","x":2.11124,"z":0.641937,"turn":3.432528,"scale":0.925925,"seed":5670913},
{"piece":"rosette","x":-3.003773,"z":-0.309357,"turn":2.948052,"scale":0.736223,"seed":6877123},
{"piece":"rosette","x":-2.808065,"z":-0.852749,"turn":4.976076,"scale":0.828134,"seed":7067847},
{"piece":"rosette","x":-3.025397,"z":-0.68636,"turn":2.285031,"scale":0.866981,"seed":2310916},
{"piece":"rosette","x":-3.312696,"z":-0.33053,"turn":2.269768,"scale":0.887008,"seed":5772782},
{"piece":"rosette","x":-2.256028,"z":0.211986,"turn":0.819189,"scale":0.955461,"seed":7505913},
{"piece":"rosette","x":-2.288795,"z":-0.109904,"turn":1.812375,"scale":0.943348,"seed":4237413},
{"piece":"rosette","x":-1.861655,"z":0.455936,"turn":1.06403,"scale":1.113692,"seed":8213902},
{"piece":"rosette","x":-2.210161,"z":-0.22068,"turn":4.450161,"scale":0.998177,"seed":1626330},
{"piece":"rosette","x":1.430712,"z":-2.683813,"turn":3.190768,"scale":0.855241,"seed":8896131},
{"piece":"heather","x":3.202535,"z":-1.69113,"turn":2.578569,"scale":0.747129,"seed":2052545},
{"piece":"heather","x":2.80105,"z":-1.581584,"turn":0.491247,"scale":1.159217,"seed":3919112},
{"piece":"heather","x":2.780093,"z":-1.965833,"turn":2.163896,"scale":1.177992,"seed":2070639},
{"piece":"heather","x":3.385639,"z":-2.822236,"turn":1.405328,"scale":1.129176,"seed":7390156},
{"piece":"heather","x":3.890478,"z":-3.355741,"turn":5.119488,"scale":0.907554,"seed":8334202},
{"piece":"heather","x":3.861249,"z":-3.165878,"turn":5.171302,"scale":1.005681,"seed":786452},
{"piece":"heather","x":-3.253662,"z":-0.615922,"turn":1.245229,"scale":1.055402,"seed":6008743},
{"piece":"heather","x":-3.350798,"z":-0.409283,"turn":0.664274,"scale":0.713006,"seed":4274567},
{"piece":"resin","x":1.934714,"z":0.382678,"turn":0.08,"scale":1.06,"seed":8571811,"host":"pine","y":0.850411},
{"piece":"resin","x":1.931815,"z":0.373567,"turn":0.08,"scale":1.06,"seed":2512197,"host":"pine","y":0.955509},
{"piece":"resin","x":1.754326,"z":0.334548,"turn":0.08,"scale":1.06,"seed":6087791,"host":"pine","y":1.201714},
{"piece":"resin","x":-3.501402,"z":0.155542,"turn":3,"scale":1.06,"seed":4373908,"host":"lean","y":0.70525},
{"piece":"resin","x":-3.477307,"z":0.230705,"turn":3,"scale":1.06,"seed":3837869,"host":"lean","y":0.851183},
{"piece":"resin","x":-3.458832,"z":0.276429,"turn":3,"scale":1.06,"seed":5894095,"host":"lean","y":0.937564},
{"piece":"resin","x":2.604592,"z":-3.350122,"turn":-0.59,"scale":1.06,"seed":1530421,"host":"pine","y":1.040067},
{"piece":"resin","x":2.625603,"z":-3.355483,"turn":-0.59,"scale":1.06,"seed":5071523,"host":"pine","y":1.214901},
{"piece":"resin","x":2.557957,"z":-3.42682,"turn":-0.59,"scale":1.06,"seed":108850,"host":"pine","y":1.380098},
{"piece":"dew","x":-1.532686,"z":0.795134,"turn":0.29,"scale":1.15,"seed":2703670,"host":"foxglove","y":0.083508},
{"piece":"dew","x":-1.446197,"z":0.587251,"turn":0.29,"scale":1.15,"seed":7063387,"host":"foxglove","y":0.145215},
{"piece":"dew","x":-1.698738,"z":0.651567,"turn":0.29,"scale":1.15,"seed":968864,"host":"foxglove","y":0.102968},
{"piece":"dew","x":-1.181614,"z":1.208958,"turn":0.738,"scale":1.15,"seed":5455170,"host":"foxglove","y":0.099457},
{"piece":"dew","x":-1.221949,"z":1.007099,"turn":0.738,"scale":1.15,"seed":429047,"host":"foxglove","y":0.107952},
{"piece":"dew","x":-1.385991,"z":1.14596,"turn":0.738,"scale":1.15,"seed":22221,"host":"foxglove","y":0.096685},
{"piece":"dew","x":-1.934417,"z":1.121015,"turn":-0.116,"scale":1.15,"seed":4689691,"host":"foxglove","y":0.063301},
{"piece":"dew","x":-1.727229,"z":0.916508,"turn":-0.116,"scale":1.15,"seed":1316198,"host":"foxglove","y":0.14935},
{"piece":"dew","x":-2.073467,"z":0.854695,"turn":-0.116,"scale":1.15,"seed":3218063,"host":"foxglove","y":0.060151},
{"piece":"dew","x":0.937519,"z":0.543794,"turn":-0.528,"scale":1.15,"seed":5318735,"host":"foxglove","y":0.203308},
{"piece":"dew","x":1.144312,"z":0.478329,"turn":-0.528,"scale":1.15,"seed":317975,"host":"foxglove","y":0.189308},
{"piece":"dew","x":0.923164,"z":0.315885,"turn":-0.528,"scale":1.15,"seed":2135719,"host":"foxglove","y":0.189289},
{"piece":"dew","x":1.168115,"z":0.955536,"turn":0.294,"scale":1.15,"seed":3510455,"host":"foxglove","y":0.132108},
{"piece":"dew","x":1.248383,"z":0.771316,"turn":0.294,"scale":1.15,"seed":2546661,"host":"foxglove","y":0.121975},
{"piece":"dew","x":0.991801,"z":0.810443,"turn":0.294,"scale":1.15,"seed":1054204,"host":"foxglove","y":0.118942},
{"piece":"dew","x":1.166508,"z":-0.524139,"turn":0.25,"scale":1.15,"seed":8880903,"host":"foxglove","y":0.152728},
{"piece":"dew","x":1.263235,"z":-0.731208,"turn":0.25,"scale":1.15,"seed":6512441,"host":"foxglove","y":0.142827},
{"piece":"dew","x":0.957333,"z":-0.687499,"turn":0.25,"scale":1.15,"seed":3537853,"host":"foxglove","y":0.161539},
{"piece":"dew","x":-0.381511,"z":-0.936732,"turn":0.859,"scale":1.15,"seed":7019182,"host":"foxglove","y":0.129127},
{"piece":"dew","x":-0.402256,"z":-1.135757,"turn":0.859,"scale":1.15,"seed":2836439,"host":"foxglove","y":0.106599},
{"piece":"dew","x":-0.621879,"z":-0.978507,"turn":0.859,"scale":1.15,"seed":445346,"host":"foxglove","y":0.111022},
{"piece":"dew","x":1.755745,"z":2.59905,"turn":0.57,"scale":1.15,"seed":1700022,"host":"foxglove","y":0.174557},
{"piece":"dew","x":1.764244,"z":2.325151,"turn":0.57,"scale":1.15,"seed":6487838,"host":"foxglove","y":0.204313},
{"piece":"dew","x":1.555879,"z":2.497028,"turn":0.57,"scale":1.15,"seed":771201,"host":"foxglove","y":0.199029},
{"piece":"dew","x":-2.33392,"z":2.162834,"turn":0.16,"scale":1.15,"seed":3065214,"host":"foxglove","y":0.165665},
{"piece":"dew","x":-2.209332,"z":1.957762,"turn":0.16,"scale":1.15,"seed":6875472,"host":"foxglove","y":0.180446},
{"piece":"dew","x":-2.439445,"z":1.996451,"turn":0.16,"scale":1.15,"seed":1677607,"host":"foxglove","y":0.19274},
{"piece":"needles","x":-4.828606,"z":-4.936189,"turn":5.360875,"scale":1.105106,"seed":90019},
{"piece":"needles","x":-4.929635,"z":-4.667576,"turn":3.009935,"scale":0.973962,"seed":4516646},
{"piece":"needles","x":-4.872741,"z":-4.326681,"turn":3.933163,"scale":1.155778,"seed":797052},
{"piece":"needles","x":-4.935412,"z":-4.103246,"turn":4.79564,"scale":0.9767,"seed":576836},
{"piece":"needles","x":-4.882913,"z":-3.706617,"turn":2.498395,"scale":1.019522,"seed":7517619},
{"piece":"needles","x":-4.801507,"z":-3.55739,"turn":4.181133,"scale":0.952071,"seed":3865545},
{"piece":"needles","x":-4.823782,"z":-3.199613,"turn":0.249424,"scale":1.015032,"seed":5809161},
{"piece":"needles","x":-4.876088,"z":-2.926702,"turn":0.27638,"scale":0.985941,"seed":7339744},
{"piece":"needles","x":-4.805257,"z":-2.680457,"turn":1.311678,"scale":0.934003,"seed":3892056},
{"piece":"needles","x":-4.794648,"z":-2.383499,"turn":4.15823,"scale":1.119454,"seed":1438976},
{"piece":"needles","x":-4.796006,"z":-2.102566,"turn":4.124036,"scale":1.053165,"seed":7215070},
{"piece":"needles","x":-4.948735,"z":-1.885079,"turn":5.127796,"scale":1.15811,"seed":3645227},
{"piece":"needles","x":-4.906096,"z":-1.708463,"turn":1.866999,"scale":1.032353,"seed":6133226},
{"piece":"needles","x":-4.874018,"z":-1.286519,"turn":3.128782,"scale":1.147003,"seed":8392104},
{"piece":"needles","x":-4.872065,"z":-1.026286,"turn":0.438067,"scale":1.259518,"seed":5726633},
{"piece":"needles","x":-4.899452,"z":-0.877982,"turn":1.318075,"scale":1.233393,"seed":6710206},
{"piece":"needles","x":-4.836948,"z":-0.559034,"turn":4.904426,"scale":1.147362,"seed":905875},
{"piece":"needles","x":-4.828154,"z":-0.221298,"turn":6.108204,"scale":1.267478,"seed":623645},
{"piece":"needles","x":-4.94848,"z":0.086699,"turn":2.968232,"scale":1.164827,"seed":6720969},
{"piece":"needles","x":-4.929981,"z":0.261138,"turn":2.780202,"scale":1.006572,"seed":1389789},
{"piece":"needles","x":-4.790284,"z":0.614861,"turn":3.922213,"scale":1.025323,"seed":7739850},
{"piece":"needles","x":-4.866486,"z":0.749208,"turn":3.432435,"scale":0.918598,"seed":3840431},
{"piece":"needles","x":-4.876197,"z":1.135367,"turn":5.356942,"scale":1.203151,"seed":6504307},
{"piece":"needles","x":-4.941672,"z":1.427873,"turn":2.917483,"scale":1.254999,"seed":6773492},
{"piece":"needles","x":-4.80699,"z":1.530412,"turn":5.387726,"scale":1.133906,"seed":7319742},
{"piece":"needles","x":-4.940188,"z":1.937408,"turn":6.022999,"scale":1.139136,"seed":3659452},
{"piece":"needles","x":-4.843505,"z":2.218441,"turn":5.288232,"scale":1.23492,"seed":8035643},
{"piece":"needles","x":-4.830684,"z":2.483506,"turn":4.639519,"scale":0.95804,"seed":6223465},
{"piece":"needles","x":-4.868929,"z":2.756656,"turn":4.96069,"scale":1.148517,"seed":2429356},
{"piece":"needles","x":-4.942817,"z":3.030968,"turn":0.573463,"scale":1.038046,"seed":2845885},
{"piece":"needles","x":-4.902618,"z":3.174737,"turn":2.24767,"scale":1.000715,"seed":5862539},
{"piece":"needles","x":-4.892773,"z":3.468245,"turn":0.308118,"scale":1.261073,"seed":4853281},
{"piece":"needles","x":-4.926849,"z":3.694727,"turn":2.602932,"scale":1.026576,"seed":4513926},
{"piece":"needles","x":-4.92395,"z":4.137855,"turn":1.965245,"scale":1.006842,"seed":1458692},
{"piece":"needles","x":-4.779927,"z":4.254236,"turn":3.445452,"scale":1.242664,"seed":5450894},
{"piece":"needles","x":-4.796331,"z":4.6723,"turn":6.031835,"scale":1.239475,"seed":6767973},
{"piece":"needles","x":-4.779705,"z":4.882698,"turn":3.098867,"scale":1.165937,"seed":6861433},
{"piece":"needles","x":-4.63051,"z":-4.9361,"turn":2.822799,"scale":1.03064,"seed":6269465},
{"piece":"needles","x":-4.51938,"z":-4.642389,"turn":0.101867,"scale":0.990044,"seed":7728728},
{"piece":"needles","x":-4.505452,"z":-4.372091,"turn":1.75596,"scale":1.109672,"seed":5120610},
{"piece":"needles","x":-4.588714,"z":-4.044895,"turn":6.239994,"scale":1.12399,"seed":8969998},
{"piece":"needles","x":-4.667829,"z":-3.746647,"turn":4.226391,"scale":0.951563,"seed":8454429},
{"piece":"needles","x":-4.675898,"z":-3.524309,"turn":0.762811,"scale":1.224708,"seed":2783092},
{"piece":"needles","x":-4.561079,"z":-3.175603,"turn":1.66747,"scale":0.922229,"seed":8074188},
{"piece":"needles","x":-4.542713,"z":-3.012914,"turn":5.185071,"scale":0.978293,"seed":4813499},
{"piece":"needles","x":-4.613038,"z":-2.742994,"turn":3.209307,"scale":1.101602,"seed":5515541},
{"piece":"needles","x":-4.581659,"z":-2.392383,"turn":0.108838,"scale":1.079779,"seed":1922579},
{"piece":"needles","x":-4.550054,"z":-2.154066,"turn":3.603576,"scale":1.017839,"seed":5639749},
{"piece":"needles","x":-4.548271,"z":-1.845836,"turn":2.034462,"scale":1.067249,"seed":691217},
{"piece":"needles","x":-4.6206,"z":-1.603068,"turn":2.6334,"scale":0.99833,"seed":8555007},
{"piece":"needles","x":-4.591401,"z":-1.422674,"turn":5.641201,"scale":1.261916,"seed":2259955},
{"piece":"needles","x":-4.610595,"z":-1.094214,"turn":0.938889,"scale":1.143584,"seed":8494059},
{"piece":"needles","x":-4.65026,"z":-0.852067,"turn":4.813594,"scale":0.937346,"seed":5847904},
{"piece":"needles","x":-4.592304,"z":-0.5758,"turn":0.288932,"scale":0.978534,"seed":8586227},
{"piece":"needles","x":-4.664446,"z":-0.285603,"turn":3.457732,"scale":0.924175,"seed":2044566},
{"piece":"needles","x":-4.642742,"z":0.011973,"turn":2.593989,"scale":0.924718,"seed":6209132},
{"piece":"needles","x":-4.601706,"z":0.216958,"turn":4.215834,"scale":1.177573,"seed":7580346},
{"piece":"needles","x":-4.652116,"z":0.626312,"turn":0.067569,"scale":0.934538,"seed":5525054},
{"piece":"needles","x":-4.509161,"z":0.771862,"turn":4.847941,"scale":0.971965,"seed":1618278},
{"piece":"needles","x":-4.646183,"z":1.054527,"turn":1.065158,"scale":1.139306,"seed":6889753},
{"piece":"needles","x":-4.510393,"z":1.307948,"turn":1.625591,"scale":1.034437,"seed":2794473},
{"piece":"needles","x":-4.668504,"z":1.620453,"turn":0.855312,"scale":1.262652,"seed":5826391},
{"piece":"needles","x":-4.669363,"z":1.912533,"turn":1.148777,"scale":1.127532,"seed":6308964},
{"piece":"needles","x":-4.628321,"z":2.097503,"turn":3.069485,"scale":0.945334,"seed":6334526},
{"piece":"needles","x":-4.600585,"z":2.46875,"turn":3.625193,"scale":0.974353,"seed":6548111},
{"piece":"needles","x":-4.608138,"z":2.619872,"turn":2.245689,"scale":1.174906,"seed":2449602},
{"piece":"needles","x":-4.620538,"z":3.007097,"turn":1.74399,"scale":0.988447,"seed":6188283},
{"piece":"needles","x":-4.547702,"z":3.235197,"turn":1.679356,"scale":1.158809,"seed":8705378},
{"piece":"needles","x":-4.523763,"z":3.571962,"turn":4.351424,"scale":1.117952,"seed":3025078},
{"piece":"needles","x":-4.526345,"z":3.757841,"turn":1.951345,"scale":0.985149,"seed":4734004},
{"piece":"needles","x":-4.534002,"z":4.140011,"turn":3.093749,"scale":1.21024,"seed":7796162},
{"piece":"needles","x":-4.681637,"z":4.398397,"turn":3.946722,"scale":0.982534,"seed":5714031},
{"piece":"needles","x":-4.54977,"z":4.532023,"turn":1.881334,"scale":1.176818,"seed":2720526},
{"piece":"needles","x":-4.648742,"z":4.920315,"turn":3.892676,"scale":1.122769,"seed":1282522},
{"piece":"needles","x":-4.331832,"z":-4.798355,"turn":1.887998,"scale":1.152392,"seed":3052792},
{"piece":"needles","x":-4.357241,"z":-4.538337,"turn":1.791616,"scale":1.190772,"seed":2303343},
{"piece":"needles","x":-4.380167,"z":-4.264257,"turn":1.399114,"scale":0.936336,"seed":8717916},
{"piece":"needles","x":-4.290272,"z":-4.038697,"turn":1.497884,"scale":1.060928,"seed":4341618},
{"piece":"needles","x":-4.359867,"z":-3.834062,"turn":5.78294,"scale":1.217807,"seed":7665670},
{"piece":"needles","x":-4.383585,"z":-3.493234,"turn":2.232226,"scale":0.968421,"seed":6802863},
{"piece":"needles","x":-4.369924,"z":-3.162504,"turn":4.624807,"scale":1.195852,"seed":2763974},
{"piece":"needles","x":-4.3221,"z":-2.933784,"turn":4.514912,"scale":0.995818,"seed":5522159},
{"piece":"needles","x":-4.232767,"z":-2.637554,"turn":1.411026,"scale":1.210493,"seed":242250},
{"piece":"needles","x":-4.322411,"z":-2.418355,"turn":3.957453,"scale":1.233562,"seed":7692147},
{"piece":"needles","x":-4.372562,"z":-2.112396,"turn":6.039965,"scale":1.22875,"seed":214533},
{"piece":"needles","x":-4.406571,"z":-1.86334,"turn":4.154206,"scale":0.948865,"seed":6766423},
{"piece":"needles","x":-4.301636,"z":-1.584729,"turn":5.499962,"scale":1.141065,"seed":6991335},
{"piece":"needles","x":-4.325068,"z":-1.304621,"turn":1.759763,"scale":1.045611,"seed":5242337},
{"piece":"needles","x":-4.380109,"z":-1.155298,"turn":2.058665,"scale":0.993775,"seed":4653873},
{"piece":"needles","x":-4.238307,"z":-0.888222,"turn":3.925427,"scale":1.267194,"seed":5231283},
{"piece":"needles","x":-4.321331,"z":-0.482575,"turn":0.722225,"scale":0.930473,"seed":961205},
{"piece":"needles","x":-4.274528,"z":-0.275024,"turn":1.258051,"scale":1.059919,"seed":82461},
{"piece":"needles","x":-4.238758,"z":-0.076073,"turn":3.686745,"scale":1.244521,"seed":5242154},
{"piece":"needles","x":-4.273791,"z":0.211964,"turn":1.966157,"scale":1.016734,"seed":5923013},
{"piece":"needles","x":-4.319262,"z":0.466171,"turn":5.736484,"scale":1.18605,"seed":1063674},
{"piece":"needles","x":-4.366625,"z":0.736441,"turn":4.495846,"scale":0.92399,"seed":3034167},
{"piece":"needles","x":-4.328989,"z":1.06799,"turn":5.137441,"scale":1.057175,"seed":1178276},
{"piece":"needles","x":-4.266035,"z":1.303619,"turn":2.444677,"scale":0.962534,"seed":7123146},
{"piece":"needles","x":-4.255382,"z":1.625021,"turn":0.763612,"scale":1.085423,"seed":6172918},
{"piece":"needles","x":-4.286814,"z":1.825325,"turn":0.600497,"scale":0.950319,"seed":2285115},
{"piece":"needles","x":-4.236722,"z":2.152396,"turn":0.903829,"scale":0.981718,"seed":4666953},
{"piece":"needles","x":-4.31341,"z":2.383341,"turn":4.14367,"scale":1.120139,"seed":8159906},
{"piece":"needles","x":-4.261738,"z":2.779485,"turn":4.783185,"scale":0.944198,"seed":8099559},
{"piece":"needles","x":-4.334874,"z":2.954011,"turn":1.762844,"scale":0.935605,"seed":1394928},
{"piece":"needles","x":-4.35194,"z":3.228703,"turn":2.184979,"scale":1.058845,"seed":8567337},
{"piece":"needles","x":-4.252813,"z":3.496151,"turn":4.594359,"scale":0.963046,"seed":8027114},
{"piece":"needles","x":-4.287494,"z":3.71282,"turn":4.935569,"scale":1.016383,"seed":1562215},
{"piece":"needles","x":-4.281453,"z":4.043117,"turn":3.078814,"scale":1.056944,"seed":7295278},
{"piece":"needles","x":-4.298788,"z":4.370847,"turn":5.412575,"scale":0.989443,"seed":2665475},
{"piece":"needles","x":-4.279471,"z":4.612544,"turn":2.691673,"scale":1.20498,"seed":5625073},
{"piece":"needles","x":-4.30944,"z":4.805886,"turn":1.508702,"scale":1.104289,"seed":3011303},
{"piece":"needles","x":-4.013014,"z":-4.944831,"turn":1.651208,"scale":1.054243,"seed":393186},
{"piece":"needles","x":-3.982524,"z":-4.651875,"turn":4.542676,"scale":1.104886,"seed":3560247},
{"piece":"needles","x":-4.139443,"z":-4.350137,"turn":0.879809,"scale":1.25331,"seed":8352276},
{"piece":"needles","x":-4.013164,"z":-4.041312,"turn":5.274526,"scale":1.05492,"seed":8595063},
{"piece":"needles","x":-4.029355,"z":-3.72966,"turn":1.332164,"scale":1.177417,"seed":5597570},
{"piece":"needles","x":-3.971616,"z":-3.478555,"turn":2.86297,"scale":0.98298,"seed":3572784},
{"piece":"needles","x":-4.058257,"z":-3.222959,"turn":5.848151,"scale":1.206395,"seed":2694814},
{"piece":"needles","x":-4.130665,"z":-2.901328,"turn":5.634681,"scale":1.183935,"seed":7140298},
{"piece":"needles","x":-4.084166,"z":-2.713835,"turn":0.341891,"scale":1.007914,"seed":432837},
{"piece":"needles","x":-4.140925,"z":-2.410471,"turn":5.655032,"scale":1.182074,"seed":3435225},
{"piece":"needles","x":-4.002788,"z":-2.17173,"turn":4.099416,"scale":1.131435,"seed":4763524},
{"piece":"needles","x":-4.131535,"z":-1.859419,"turn":3.3423,"scale":1.124472,"seed":1075737},
{"piece":"needles","x":-3.972923,"z":-1.606026,"turn":1.612822,"scale":0.973013,"seed":7295939},
{"piece":"needles","x":-4.136705,"z":-1.315897,"turn":2.182355,"scale":1.121484,"seed":3860548},
{"piece":"needles","x":-4.009591,"z":-1.153679,"turn":5.563044,"scale":0.918491,"seed":1410871},
{"piece":"needles","x":-3.964943,"z":-0.810554,"turn":0.839349,"scale":1.101211,"seed":5424012},
{"piece":"needles","x":-4.037347,"z":-0.485967,"turn":0.306471,"scale":1.196574,"seed":3668674},
{"piece":"needles","x":-4.12806,"z":-0.261792,"turn":3.909052,"scale":1.218155,"seed":5040580},
{"piece":"needles","x":-4.048547,"z":0.056127,"turn":0.08303,"scale":1.168317,"seed":7477510},
{"piece":"needles","x":-3.987422,"z":0.290416,"turn":2.629409,"scale":0.924688,"seed":3625677},
{"piece":"needles","x":-3.963869,"z":0.481037,"turn":3.744615,"scale":1.084404,"seed":639574},
{"piece":"needles","x":-4.024367,"z":0.742342,"turn":3.81179,"scale":1.259379,"seed":3066409},
{"piece":"needles","x":-4.103192,"z":1.032241,"turn":2.8981,"scale":1.000158,"seed":9010},
{"piece":"needles","x":-4.138208,"z":1.381087,"turn":3.172147,"scale":1.101221,"seed":5010506},
{"piece":"needles","x":-4.012385,"z":1.661392,"turn":0.794355,"scale":1.020111,"seed":1604364},
{"piece":"needles","x":-4.117141,"z":1.831098,"turn":2.814809,"scale":1.142527,"seed":8748863},
{"piece":"needles","x":-4.108349,"z":2.091454,"turn":5.836917,"scale":0.969713,"seed":1911018},
{"piece":"needles","x":-4.125796,"z":2.390448,"turn":1.96149,"scale":0.962796,"seed":98578},
{"piece":"needles","x":-4.049409,"z":2.619283,"turn":4.354585,"scale":0.924208,"seed":2457995},
{"piece":"needles","x":-4.038995,"z":2.903902,"turn":3.060011,"scale":1.017581,"seed":5917822},
{"piece":"needles","x":-4.099854,"z":3.189972,"turn":1.523836,"scale":0.965137,"seed":4628483},
{"piece":"needles","x":-4.039616,"z":3.470831,"turn":5.715121,"scale":1.191516,"seed":511356},
{"piece":"needles","x":-4.105967,"z":3.765685,"turn":1.608966,"scale":1.016752,"seed":4094744},
{"piece":"needles","x":-3.964867,"z":4.141105,"turn":0.81348,"scale":1.216214,"seed":3581712},
{"piece":"needles","x":-4.024045,"z":4.396473,"turn":1.445378,"scale":0.994625,"seed":6367852},
{"piece":"needles","x":-4.028844,"z":4.531903,"turn":6.168307,"scale":1.043695,"seed":544768},
{"piece":"needles","x":-4.10824,"z":4.847072,"turn":5.444155,"scale":0.977808,"seed":3315110},
{"piece":"needles","x":-3.828269,"z":-4.858818,"turn":1.604728,"scale":0.936139,"seed":423614},
{"piece":"needles","x":-3.736706,"z":-4.558649,"turn":4.83403,"scale":1.140015,"seed":5769083},
{"piece":"needles","x":-3.739302,"z":-4.234897,"turn":3.635138,"scale":1.061017,"seed":6097833},
{"piece":"needles","x":-3.767483,"z":-4.02809,"turn":5.105593,"scale":0.983109,"seed":215010},
{"piece":"needles","x":-3.74209,"z":-3.844827,"turn":3.880612,"scale":1.171966,"seed":543496},
{"piece":"needles","x":-3.744602,"z":-3.459039,"turn":4.615568,"scale":0.991999,"seed":286066},
{"piece":"needles","x":-3.704958,"z":-3.270109,"turn":5.250795,"scale":1.075633,"seed":5983039},
{"piece":"needles","x":-3.779154,"z":-2.915266,"turn":2.858401,"scale":1.061912,"seed":1547461},
{"piece":"needles","x":-3.771839,"z":-2.657049,"turn":2.063914,"scale":1.111228,"seed":8818181},
{"piece":"needles","x":-3.738932,"z":-2.4455,"turn":0.825014,"scale":1.220906,"seed":1363700},
{"piece":"needles","x":-3.841776,"z":-2.119381,"turn":1.74819,"scale":1.017876,"seed":4114348},
{"piece":"needles","x":-3.819444,"z":-1.913585,"turn":0.259539,"scale":0.917454,"seed":8202298},
{"piece":"needles","x":-3.725127,"z":-1.580157,"turn":3.523493,"scale":1.020327,"seed":8054734},
{"piece":"needles","x":-3.817347,"z":-1.296415,"turn":1.54916,"scale":1.025381,"seed":28928},
{"piece":"needles","x":-3.819089,"z":-1.09701,"turn":4.150681,"scale":1.222191,"seed":6169160},
{"piece":"needles","x":-3.777831,"z":-0.765826,"turn":3.775464,"scale":1.238864,"seed":5839225},
{"piece":"needles","x":-3.809286,"z":-0.516291,"turn":3.582013,"scale":0.954316,"seed":7171466},
{"piece":"needles","x":-3.844418,"z":-0.20989,"turn":5.69793,"scale":0.997931,"seed":2030551},
{"piece":"needles","x":-3.695534,"z":0.043279,"turn":0.819783,"scale":0.995452,"seed":3108449},
{"piece":"needles","x":-3.709755,"z":0.255966,"turn":5.108637,"scale":1.15809,"seed":1103148},
{"piece":"needles","x":-3.867945,"z":0.499126,"turn":4.855357,"scale":1.070203,"seed":1396483},
{"piece":"needles","x":-3.695413,"z":0.894958,"turn":3.852092,"scale":1.140601,"seed":4708927},
{"piece":"needles","x":-3.803455,"z":1.037168,"turn":2.652547,"scale":1.12676,"seed":196136},
{"piece":"needles","x":-3.803909,"z":1.313248,"turn":1.152069,"scale":0.942522,"seed":1860192},
{"piece":"needles","x":-3.815609,"z":1.547499,"turn":3.800216,"scale":1.111601,"seed":8070029},
{"piece":"needles","x":-3.874465,"z":1.832042,"turn":4.350939,"scale":1.15055,"seed":8631194},
{"piece":"needles","x":-3.837977,"z":2.250395,"turn":3.204607,"scale":1.016916,"seed":151719},
{"piece":"needles","x":-3.750532,"z":2.376175,"turn":1.492802,"scale":1.101977,"seed":7574959},
{"piece":"needles","x":-3.69235,"z":2.670996,"turn":2.285813,"scale":1.244262,"seed":7208839},
{"piece":"needles","x":-3.733294,"z":2.969877,"turn":2.881674,"scale":1.269207,"seed":3393932},
{"piece":"needles","x":-3.794448,"z":3.24415,"turn":0.776077,"scale":1.019783,"seed":2794900},
{"piece":"needles","x":-3.841326,"z":3.492183,"turn":3.395446,"scale":1.183456,"seed":8448141},
{"piece":"needles","x":-3.849688,"z":3.83437,"turn":3.737774,"scale":1.208362,"seed":7511888},
{"piece":"needles","x":-3.720462,"z":4.145375,"turn":4.495291,"scale":1.039957,"seed":5557889},
{"piece":"needles","x":-3.726588,"z":4.379233,"turn":4.649446,"scale":1.022007,"seed":8735514},
{"piece":"needles","x":-3.710764,"z":4.504792,"turn":0.273547,"scale":1.061431,"seed":2885775},
{"piece":"needles","x":-3.783632,"z":4.92829,"turn":2.295691,"scale":1.131917,"seed":2787997},
{"piece":"needles","x":-3.51088,"z":-4.912889,"turn":0.517054,"scale":1.26986,"seed":2269630},
{"piece":"needles","x":-3.432228,"z":-4.637641,"turn":5.914897,"scale":1.230408,"seed":7891421},
{"piece":"needles","x":-3.494765,"z":-4.411856,"turn":4.637217,"scale":1.135514,"seed":6680394},
{"piece":"needles","x":-3.468165,"z":-4.013768,"turn":0.981468,"scale":1.219429,"seed":3657402},
{"piece":"needles","x":-3.483647,"z":-3.81509,"turn":4.569794,"scale":1.134396,"seed":547124},
{"piece":"needles","x":-3.522758,"z":-3.570976,"turn":5.17414,"scale":1.24302,"seed":2373794},
{"piece":"needles","x":-3.559281,"z":-3.271263,"turn":3.135895,"scale":1.213205,"seed":6654916},
{"piece":"needles","x":-3.511679,"z":-2.898071,"turn":1.116636,"scale":1.12233,"seed":7620452},
{"piece":"needles","x":-3.594112,"z":-2.71168,"turn":1.473048,"scale":1.157456,"seed":3263573},
{"piece":"needles","x":-3.473394,"z":-2.446606,"turn":2.162198,"scale":1.159204,"seed":5746353},
{"piece":"needles","x":-3.438758,"z":-2.114332,"turn":3.724776,"scale":1.189485,"seed":573280},
{"piece":"needles","x":-3.502809,"z":-1.841459,"turn":5.533554,"scale":0.989965,"seed":4041763},
{"piece":"needles","x":-3.589345,"z":-1.594323,"turn":2.49285,"scale":1.034825,"seed":7705822},
{"piece":"needles","x":-3.563165,"z":-1.292965,"turn":0.588623,"scale":1.017513,"seed":6695645},
{"piece":"needles","x":-3.510384,"z":-1.107018,"turn":1.705541,"scale":1.257337,"seed":4929921},
{"piece":"needles","x":-3.5026,"z":-0.883908,"turn":2.404264,"scale":0.997705,"seed":1151308},
{"piece":"needles","x":-3.580744,"z":-0.50235,"turn":5.445992,"scale":1.155346,"seed":26607},
{"piece":"needles","x":-3.432568,"z":-0.231621,"turn":0.212558,"scale":0.927475,"seed":5921791},
{"piece":"needles","x":-3.429085,"z":-0.042143,"turn":2.819756,"scale":1.023022,"seed":8747095},
{"piece":"needles","x":-3.575923,"z":0.274355,"turn":4.329426,"scale":1.257845,"seed":3691979},
{"piece":"needles","x":-3.504015,"z":0.550866,"turn":6.226972,"scale":1.254495,"seed":1279090},
{"piece":"needles","x":-3.578071,"z":0.732021,"turn":3.068979,"scale":0.925614,"seed":1940028},
{"piece":"needles","x":-3.52768,"z":1.018368,"turn":0.952367,"scale":1.26369,"seed":400575},
{"piece":"needles","x":-3.596233,"z":1.340017,"turn":4.964048,"scale":1.039215,"seed":5166377},
{"piece":"needles","x":-3.582448,"z":1.573609,"turn":4.681792,"scale":0.968396,"seed":5326173},
{"piece":"needles","x":-3.50301,"z":1.875484,"turn":5.13768,"scale":0.986977,"seed":964561},
{"piece":"needles","x":-3.492878,"z":2.223955,"turn":0.682469,"scale":1.043202,"seed":2092907},
{"piece":"needles","x":-3.562343,"z":2.497745,"turn":4.638989,"scale":1.101337,"seed":1993100},
{"piece":"needles","x":-3.591231,"z":2.663089,"turn":1.482701,"scale":1.117746,"seed":7669035},
{"piece":"needles","x":-3.462581,"z":2.948791,"turn":3.335199,"scale":1.209292,"seed":24847},
{"piece":"needles","x":-3.520704,"z":3.213686,"turn":3.663921,"scale":1.211178,"seed":3028191},
{"piece":"needles","x":-3.431326,"z":3.456846,"turn":3.721095,"scale":0.970388,"seed":4628212},
{"piece":"needles","x":-3.500098,"z":3.699776,"turn":5.638479,"scale":1.054751,"seed":1180682},
{"piece":"needles","x":-3.493196,"z":4.094659,"turn":3.799112,"scale":1.074604,"seed":6491070},
{"piece":"needles","x":-3.501187,"z":4.38643,"turn":4.667049,"scale":1.260464,"seed":8931023},
{"piece":"needles","x":-3.459941,"z":4.519278,"turn":3.563039,"scale":0.919121,"seed":608368},
{"piece":"needles","x":-3.585217,"z":4.828307,"turn":2.662682,"scale":0.915385,"seed":546503},
{"piece":"needles","x":-3.190427,"z":-4.840708,"turn":1.895756,"scale":1.221864,"seed":4610454},
{"piece":"needles","x":-3.201328,"z":-4.572103,"turn":0.345161,"scale":1.160561,"seed":5133567},
{"piece":"needles","x":-3.151547,"z":-4.240823,"turn":4.730934,"scale":1.209896,"seed":5787843},
{"piece":"needles","x":-3.225845,"z":-3.990109,"turn":5.46836,"scale":0.968783,"seed":1932893},
{"piece":"needles","x":-3.17834,"z":-3.755437,"turn":0.276073,"scale":1.081091,"seed":4646729},
{"piece":"needles","x":-3.288795,"z":-3.474778,"turn":6.145811,"scale":1.191655,"seed":1001653},
{"piece":"needles","x":-3.196534,"z":-3.166973,"turn":0.275839,"scale":1.223833,"seed":3122299},
{"piece":"needles","x":-3.300682,"z":-2.934603,"turn":4.077732,"scale":1.233123,"seed":714500},
{"piece":"needles","x":-3.167862,"z":-2.730406,"turn":5.865416,"scale":1.063406,"seed":4433864},
{"piece":"needles","x":-3.30027,"z":-2.466323,"turn":2.862032,"scale":1.010232,"seed":7230745},
{"piece":"needles","x":-3.313886,"z":-2.239275,"turn":4.608725,"scale":1.146237,"seed":570609},
{"piece":"needles","x":-3.17765,"z":-1.840698,"turn":4.66493,"scale":1.204558,"seed":8861098},
{"piece":"needles","x":-3.212927,"z":-1.629122,"turn":4.653963,"scale":1.141269,"seed":2814452},
{"piece":"needles","x":-3.320805,"z":-1.320578,"turn":2.254448,"scale":1.132016,"seed":238907},
{"piece":"needles","x":-3.168743,"z":-1.11284,"turn":3.627841,"scale":0.958363,"seed":2305611},
{"piece":"needles","x":-3.275938,"z":-0.788266,"turn":1.145235,"scale":0.920179,"seed":3756096},
{"piece":"needles","x":-3.215477,"z":-0.58689,"turn":5.455555,"scale":1.200512,"seed":8382555},
{"piece":"needles","x":-3.233016,"z":-0.271567,"turn":3.754077,"scale":0.997885,"seed":2924540},
{"piece":"needles","x":-3.159477,"z":0.046586,"turn":1.085561,"scale":1.152704,"seed":3915260},
{"piece":"needles","x":-3.168436,"z":0.245188,"turn":2.490333,"scale":1.131051,"seed":729622},
{"piece":"needles","x":-3.152112,"z":0.459019,"turn":1.001858,"scale":1.217986,"seed":7363314},
{"piece":"needles","x":-3.193862,"z":0.835884,"turn":1.932256,"scale":1.192319,"seed":7840879},
{"piece":"needles","x":-3.306346,"z":1.087551,"turn":0.581912,"scale":1.206087,"seed":7722594},
{"piece":"needles","x":-3.190398,"z":1.26505,"turn":3.437383,"scale":1.263242,"seed":1002678},
{"piece":"needles","x":-3.205045,"z":1.667409,"turn":6.121103,"scale":1.101306,"seed":876656},
{"piece":"needles","x":-3.254787,"z":1.874427,"turn":1.687428,"scale":1.059417,"seed":945785},
{"piece":"needles","x":-3.3321,"z":2.219363,"turn":0.900338,"scale":1.041151,"seed":5071716},
{"piece":"needles","x":-3.190284,"z":2.400883,"turn":4.234339,"scale":1.159552,"seed":6911938},
{"piece":"needles","x":-3.235805,"z":2.717581,"turn":4.435,"scale":1.115104,"seed":8595073},
{"piece":"needles","x":-3.264024,"z":2.915582,"turn":3.87665,"scale":1.005485,"seed":1358140},
{"piece":"needles","x":-3.220067,"z":3.214515,"turn":5.977711,"scale":0.980516,"seed":4711307},
{"piece":"needles","x":-3.183288,"z":3.506542,"turn":1.454254,"scale":1.056552,"seed":7296943},
{"piece":"needles","x":-3.21179,"z":3.80698,"turn":4.086394,"scale":1.187217,"seed":3511894},
{"piece":"needles","x":-3.323548,"z":4.114438,"turn":1.866877,"scale":1.018612,"seed":2660620},
{"piece":"needles","x":-3.191436,"z":4.382774,"turn":3.107817,"scale":1.184481,"seed":3038017},
{"piece":"needles","x":-3.282675,"z":4.641614,"turn":0.967619,"scale":1.008381,"seed":1810636},
{"piece":"needles","x":-3.304974,"z":4.885012,"turn":1.890823,"scale":1.007111,"seed":2645197},
{"piece":"needles","x":-2.905414,"z":-4.796083,"turn":4.539186,"scale":1.018659,"seed":2259375},
{"piece":"needles","x":-3.017568,"z":-4.602628,"turn":1.471395,"scale":1.131217,"seed":7842561},
{"piece":"needles","x":-2.908297,"z":-4.267505,"turn":2.574442,"scale":0.947921,"seed":786764},
{"piece":"needles","x":-2.970018,"z":-4.106329,"turn":5.26941,"scale":0.925879,"seed":7397173},
{"piece":"needles","x":-2.960842,"z":-3.840237,"turn":2.635325,"scale":1.03776,"seed":4808406},
{"piece":"needles","x":-2.959079,"z":-3.450531,"turn":0.973742,"scale":1.263891,"seed":8497144},
{"piece":"needles","x":-3.021496,"z":-3.179094,"turn":4.833226,"scale":1.201654,"seed":1742986},
{"piece":"needles","x":-2.930403,"z":-3.009949,"turn":3.15226,"scale":1.041416,"seed":125281},
{"piece":"needles","x":-2.969452,"z":-2.688977,"turn":5.595013,"scale":1.244483,"seed":7569072},
{"piece":"needles","x":-2.955952,"z":-2.390125,"turn":5.388118,"scale":1.05495,"seed":1402769},
{"piece":"needles","x":-2.998533,"z":-2.203548,"turn":5.665759,"scale":0.932758,"seed":7912324},
{"piece":"needles","x":-2.938783,"z":-1.937326,"turn":2.670023,"scale":1.241244,"seed":496190},
{"piece":"needles","x":-2.9746,"z":-1.579042,"turn":2.513148,"scale":1.133355,"seed":2292967},
{"piece":"needles","x":-2.99674,"z":-1.364825,"turn":2.458499,"scale":1.211609,"seed":6424962},
{"piece":"needles","x":-2.93313,"z":-1.096412,"turn":6.02122,"scale":0.928104,"seed":5693824},
{"piece":"needles","x":-2.985137,"z":-0.859018,"turn":5.296412,"scale":1.148189,"seed":3234413},
{"piece":"needles","x":-2.912364,"z":-0.534856,"turn":1.772635,"scale":1.221113,"seed":4361416},
{"piece":"needles","x":-3.002137,"z":-0.25182,"turn":4.440631,"scale":1.01297,"seed":5029269},
{"piece":"needles","x":-2.916963,"z":-0.046647,"turn":3.480912,"scale":1.1115,"seed":3797849},
{"piece":"needles","x":-3.05161,"z":0.361674,"turn":0.873211,"scale":1.074942,"seed":8252120},
{"piece":"needles","x":-2.927721,"z":0.456127,"turn":4.019009,"scale":1.131031,"seed":2239903},
{"piece":"needles","x":-2.973172,"z":0.786311,"turn":5.600138,"scale":1.043893,"seed":3749806},
{"piece":"needles","x":-2.967513,"z":1.079733,"turn":5.790568,"scale":1.188499,"seed":423914},
{"piece":"needles","x":-2.905652,"z":1.351629,"turn":5.305419,"scale":1.134021,"seed":4210340},
{"piece":"needles","x":-2.881781,"z":1.608755,"turn":2.437178,"scale":1.209958,"seed":527544},
{"piece":"needles","x":-2.90369,"z":1.916965,"turn":4.774465,"scale":1.251777,"seed":3187975},
{"piece":"needles","x":-2.881535,"z":2.186917,"turn":2.029422,"scale":1.050697,"seed":5078518},
{"piece":"needles","x":-2.926329,"z":2.442879,"turn":3.636073,"scale":0.915794,"seed":2001931},
{"piece":"needles","x":-3.043001,"z":2.706406,"turn":1.672086,"scale":1.109914,"seed":3965660},
{"piece":"needles","x":-3.005406,"z":2.939693,"turn":5.745152,"scale":1.024432,"seed":7367501},
{"piece":"needles","x":-2.921422,"z":3.27975,"turn":2.436012,"scale":1.263129,"seed":7379803},
{"piece":"needles","x":-3.039157,"z":3.520655,"turn":5.497806,"scale":1.117347,"seed":8137937},
{"piece":"needles","x":-3.043064,"z":3.705536,"turn":5.55032,"scale":1.196035,"seed":8702610},
{"piece":"needles","x":-3.04801,"z":4.078272,"turn":2.667493,"scale":0.988968,"seed":50291},
{"piece":"needles","x":-2.889164,"z":4.344346,"turn":0.579549,"scale":1.236352,"seed":872321},
{"piece":"needles","x":-2.917119,"z":4.505159,"turn":3.124052,"scale":1.015313,"seed":5798066},
{"piece":"needles","x":-2.902684,"z":4.8244,"turn":4.684269,"scale":1.18928,"seed":3044289},
{"piece":"needles","x":-2.627668,"z":-4.812065,"turn":5.675732,"scale":1.263948,"seed":6266866},
{"piece":"needles","x":-2.668646,"z":-4.634796,"turn":4.465111,"scale":1.007935,"seed":1259462},
{"piece":"needles","x":-2.760105,"z":-4.405831,"turn":2.384546,"scale":1.247673,"seed":3204804},
{"piece":"needles","x":-2.746973,"z":-4.004001,"turn":0.357298,"scale":0.924888,"seed":7536819},
{"piece":"needles","x":-2.725898,"z":-3.76688,"turn":1.553391,"scale":1.228336,"seed":4847477},
{"piece":"needles","x":-2.717684,"z":-3.595967,"turn":0.371343,"scale":1.111944,"seed":5927983},
{"piece":"needles","x":-2.744926,"z":-3.317374,"turn":1.07852,"scale":1.255157,"seed":5687474},
{"piece":"needles","x":-2.622452,"z":-3.036234,"turn":4.928871,"scale":0.936838,"seed":4457240},
{"piece":"needles","x":-2.7729,"z":-2.791103,"turn":2.21303,"scale":0.911979,"seed":8318240},
{"piece":"needles","x":-2.661772,"z":-2.500517,"turn":0.568775,"scale":0.960337,"seed":7263305},
{"piece":"needles","x":-2.62354,"z":-2.122098,"turn":3.124452,"scale":1.108826,"seed":404182},
{"piece":"needles","x":-2.741079,"z":-1.90601,"turn":4.585042,"scale":1.19745,"seed":3854337},
{"piece":"needles","x":-2.631689,"z":-1.535428,"turn":3.650933,"scale":1.079539,"seed":1576943},
{"piece":"needles","x":-2.700314,"z":-1.34489,"turn":0.626341,"scale":1.232415,"seed":1107610},
{"piece":"needles","x":-2.781694,"z":-1.017714,"turn":5.728558,"scale":1.012639,"seed":149363},
{"piece":"needles","x":-2.669192,"z":-0.873822,"turn":6.195521,"scale":1.222498,"seed":3020621},
{"piece":"needles","x":-2.653814,"z":-0.526692,"turn":3.89736,"scale":0.976496,"seed":4725521},
{"piece":"needles","x":-2.678349,"z":-0.21498,"turn":4.334437,"scale":1.20517,"seed":3664427},
{"piece":"needles","x":-2.770118,"z":0.083004,"turn":0.420599,"scale":1.248206,"seed":4795891},
{"piece":"needles","x":-2.775561,"z":0.333595,"turn":5.758368,"scale":1.037131,"seed":8988793},
{"piece":"needles","x":-2.644578,"z":0.498565,"turn":1.34084,"scale":1.010359,"seed":1481509},
{"piece":"needles","x":-2.75292,"z":0.802265,"turn":4.959572,"scale":0.964637,"seed":953443},
{"piece":"needles","x":-2.637068,"z":1.03736,"turn":1.372497,"scale":1.14647,"seed":6046209},
{"piece":"needles","x":-2.627696,"z":1.330603,"turn":1.949666,"scale":0.95181,"seed":1531257},
{"piece":"needles","x":-2.620362,"z":1.696337,"turn":1.713071,"scale":1.11316,"seed":853105},
{"piece":"needles","x":-2.657858,"z":1.84032,"turn":5.480979,"scale":1.238271,"seed":4582597},
{"piece":"needles","x":-2.775404,"z":2.101534,"turn":5.219115,"scale":0.916801,"seed":7904227},
{"piece":"needles","x":-2.639398,"z":2.360443,"turn":2.913669,"scale":1.080521,"seed":562935},
{"piece":"needles","x":-2.77798,"z":2.768206,"turn":2.935336,"scale":1.087456,"seed":2143774},
{"piece":"needles","x":-2.687383,"z":2.899052,"turn":0.162662,"scale":1.040177,"seed":7235957},
{"piece":"needles","x":-2.793087,"z":3.292128,"turn":4.556672,"scale":1.209717,"seed":5480143},
{"piece":"needles","x":-2.638971,"z":3.592585,"turn":0.441129,"scale":1.002919,"seed":4915603},
{"piece":"needles","x":-2.735861,"z":3.804905,"turn":4.355452,"scale":1.208043,"seed":168463},
{"piece":"needles","x":-2.685504,"z":3.97125,"turn":2.367825,"scale":1.125858,"seed":4501667},
{"piece":"needles","x":-2.746899,"z":4.373126,"turn":3.660482,"scale":1.157808,"seed":8372296},
{"piece":"needles","x":-2.746082,"z":4.504902,"turn":1.286211,"scale":1.043017,"seed":3591009},
{"piece":"needles","x":-2.788267,"z":4.877699,"turn":6.274819,"scale":1.127779,"seed":2564957},
{"piece":"needles","x":-2.369224,"z":-4.87048,"turn":0.733792,"scale":0.914785,"seed":2224190},
{"piece":"needles","x":-2.471264,"z":-4.680929,"turn":3.371027,"scale":1.111241,"seed":7678767},
{"piece":"needles","x":-2.467927,"z":-4.294417,"turn":5.55761,"scale":1.07215,"seed":5110810},
{"piece":"needles","x":-2.476029,"z":-4.103308,"turn":4.970601,"scale":1.093737,"seed":8406547},
{"piece":"needles","x":-2.385002,"z":-3.859653,"turn":2.527404,"scale":0.965049,"seed":4710652},
{"piece":"needles","x":-2.341197,"z":-3.564828,"turn":5.831323,"scale":1.076537,"seed":179836},
{"piece":"needles","x":-2.411974,"z":-3.273084,"turn":1.721924,"scale":1.120629,"seed":1988187},
{"piece":"needles","x":-2.416886,"z":-2.895996,"turn":1.015192,"scale":1.077964,"seed":2779365},
{"piece":"needles","x":-2.399179,"z":-2.785017,"turn":1.864852,"scale":1.081641,"seed":1733653},
{"piece":"needles","x":-2.446004,"z":-2.453958,"turn":5.471039,"scale":1.115787,"seed":8395947},
{"piece":"needles","x":-2.384507,"z":-2.186101,"turn":4.391973,"scale":1.210433,"seed":7303168},
{"piece":"needles","x":-2.342545,"z":-1.817753,"turn":3.488502,"scale":1.024888,"seed":6683911},
{"piece":"needles","x":-2.352209,"z":-1.614634,"turn":3.484793,"scale":1.216733,"seed":2633567},
{"piece":"needles","x":-2.444259,"z":-1.314426,"turn":1.050736,"scale":1.168092,"seed":8289365},
{"piece":"needles","x":-2.416553,"z":-1.085204,"turn":1.541953,"scale":1.231002,"seed":5608434},
{"piece":"needles","x":-2.47023,"z":-0.824064,"turn":0.904819,"scale":1.089276,"seed":897731},
{"piece":"needles","x":-2.379312,"z":-0.497556,"turn":4.891568,"scale":1.13614,"seed":3676060},
{"piece":"needles","x":-2.361509,"z":-0.20287,"turn":3.16203,"scale":0.919228,"seed":6586218},
{"piece":"needles","x":-2.438827,"z":-0.052402,"turn":2.628683,"scale":1.042791,"seed":3402965},
{"piece":"needles","x":-2.451864,"z":0.348775,"turn":1.449702,"scale":1.105073,"seed":6513493},
{"piece":"needles","x":-2.361505,"z":0.477507,"turn":1.838819,"scale":0.957943,"seed":2610240},
{"piece":"needles","x":-2.452378,"z":0.822608,"turn":2.144754,"scale":1.069401,"seed":5026604},
{"piece":"needles","x":-2.489484,"z":1.069359,"turn":1.942769,"scale":1.227991,"seed":8440710},
{"piece":"needles","x":-2.514475,"z":1.396933,"turn":1.696944,"scale":0.91392,"seed":67224},
{"piece":"needles","x":-2.341473,"z":1.656205,"turn":5.985883,"scale":0.961663,"seed":6732414},
{"piece":"needles","x":-2.503262,"z":1.941764,"turn":3.908939,"scale":0.914989,"seed":875686},
{"piece":"needles","x":-2.401251,"z":2.071945,"turn":4.893736,"scale":1.082081,"seed":4112820},
{"piece":"needles","x":-2.509935,"z":2.51864,"turn":0.586629,"scale":1.073891,"seed":7154440},
{"piece":"needles","x":-2.357267,"z":2.745842,"turn":0.651625,"scale":0.913552,"seed":6264527},
{"piece":"needles","x":-2.448524,"z":3.005732,"turn":2.501233,"scale":0.992517,"seed":2907580},
{"piece":"needles","x":-2.48669,"z":3.317721,"turn":3.913691,"scale":0.962066,"seed":1184477},
{"piece":"needles","x":-2.394124,"z":3.572229,"turn":0.39939,"scale":1.167678,"seed":4009602},
{"piece":"needles","x":-2.352874,"z":3.816627,"turn":1.510549,"scale":1.008227,"seed":5146404},
{"piece":"needles","x":-2.504031,"z":4.015153,"turn":2.203775,"scale":0.954729,"seed":5038892},
{"piece":"needles","x":-2.367777,"z":4.246458,"turn":3.710766,"scale":1.12017,"seed":8540490},
{"piece":"needles","x":-2.366347,"z":4.621537,"turn":2.20773,"scale":1.21206,"seed":6523258},
{"piece":"needles","x":-2.378812,"z":4.94781,"turn":1.160707,"scale":1.175988,"seed":1478354},
{"piece":"needles","x":-2.117206,"z":-4.936668,"turn":2.474791,"scale":1.1912,"seed":7098128},
{"piece":"needles","x":-2.203859,"z":-4.617927,"turn":5.416078,"scale":0.945419,"seed":2070536},
{"piece":"needles","x":-2.225017,"z":-4.260307,"turn":0.635669,"scale":1.046722,"seed":261716},
{"piece":"needles","x":-2.217629,"z":-4.006346,"turn":5.565063,"scale":1.162291,"seed":5652780},
{"piece":"needles","x":-2.185198,"z":-3.794522,"turn":5.604025,"scale":1.075375,"seed":880385},
{"piece":"needles","x":-2.171057,"z":-3.579399,"turn":5.541898,"scale":1.209507,"seed":2287476},
{"piece":"needles","x":-2.180243,"z":-3.256214,"turn":4.253008,"scale":1.109179,"seed":677593},
{"piece":"needles","x":-2.169468,"z":-2.908888,"turn":3.419082,"scale":1.224681,"seed":2353929},
{"piece":"needles","x":-2.129573,"z":-2.662954,"turn":5.68805,"scale":1.083086,"seed":7537326},
{"piece":"needles","x":-2.222872,"z":-2.354554,"turn":0.001543,"scale":1.01178,"seed":6663113},
{"piece":"needles","x":-2.167984,"z":-2.23424,"turn":0.374105,"scale":0.917826,"seed":7242558},
{"piece":"needles","x":-2.238114,"z":-1.808944,"turn":0.054439,"scale":1.086574,"seed":2241011},
{"piece":"needles","x":-2.183954,"z":-1.687117,"turn":3.240311,"scale":1.163362,"seed":908646},
{"piece":"needles","x":-2.098145,"z":-1.282667,"turn":2.236778,"scale":1.173366,"seed":262871},
{"piece":"needles","x":-2.090803,"z":-1.094454,"turn":3.081572,"scale":1.100759,"seed":783382},
{"piece":"needles","x":-2.214716,"z":-0.751372,"turn":1.334359,"scale":0.972535,"seed":2885905},
{"piece":"needles","x":-2.182056,"z":-0.621186,"turn":1.118828,"scale":1.182004,"seed":2015739},
{"piece":"needles","x":-2.10625,"z":-0.317141,"turn":1.082301,"scale":1.065389,"seed":4180665},
{"piece":"needles","x":-2.165518,"z":-0.037874,"turn":1.17746,"scale":1.058856,"seed":4477737},
{"piece":"needles","x":-2.145829,"z":0.263208,"turn":1.511604,"scale":1.009756,"seed":8774188},
{"piece":"needles","x":-2.113826,"z":0.512494,"turn":4.610486,"scale":1.155887,"seed":8407374},
{"piece":"needles","x":-2.110361,"z":0.78086,"turn":4.9914,"scale":1.185143,"seed":269318},
{"piece":"needles","x":-2.126886,"z":1.164816,"turn":5.103789,"scale":1.019298,"seed":4902911},
{"piece":"needles","x":-2.113149,"z":1.303871,"turn":0.634809,"scale":1.046722,"seed":8942355},
{"piece":"needles","x":-2.242612,"z":1.669025,"turn":5.156533,"scale":1.171159,"seed":5706200},
{"piece":"needles","x":-2.111623,"z":1.817311,"turn":0.257362,"scale":0.986087,"seed":1392061},
{"piece":"needles","x":-2.148082,"z":2.213853,"turn":1.201071,"scale":0.939793,"seed":4948071},
{"piece":"needles","x":-2.127875,"z":2.452182,"turn":4.671522,"scale":1.161001,"seed":2482834},
{"piece":"needles","x":-2.080677,"z":2.757083,"turn":1.540533,"scale":1.025767,"seed":2216514},
{"piece":"needles","x":-2.11545,"z":2.980963,"turn":3.468701,"scale":1.002443,"seed":2149784},
{"piece":"needles","x":-2.232103,"z":3.162768,"turn":2.711327,"scale":1.095707,"seed":3655771},
{"piece":"needles","x":-2.195543,"z":3.477126,"turn":6.022834,"scale":1.18287,"seed":181510},
{"piece":"needles","x":-2.19359,"z":3.693573,"turn":5.751318,"scale":1.113105,"seed":7846697},
{"piece":"needles","x":-2.111587,"z":4.031172,"turn":5.696942,"scale":1.035219,"seed":6106880},
{"piece":"needles","x":-2.252297,"z":4.342339,"turn":4.317532,"scale":0.98749,"seed":7118427},
{"piece":"needles","x":-2.1921,"z":4.534613,"turn":4.078793,"scale":1.22651,"seed":7605466},
{"piece":"needles","x":-2.225656,"z":4.77912,"turn":0.041079,"scale":1.073041,"seed":6387798},
{"piece":"needles","x":-1.939819,"z":-4.926273,"turn":1.214417,"scale":1.024189,"seed":427351},
{"piece":"needles","x":-1.838535,"z":-4.520586,"turn":3.05072,"scale":0.936809,"seed":6885629},
{"piece":"needles","x":-1.957059,"z":-4.383056,"turn":3.118322,"scale":1.015196,"seed":7649638},
{"piece":"needles","x":-1.950834,"z":-4.059401,"turn":3.159872,"scale":0.990983,"seed":2290702},
{"piece":"needles","x":-1.871404,"z":-3.845649,"turn":1.166811,"scale":1.212505,"seed":4781611},
{"piece":"needles","x":-1.895104,"z":-3.555563,"turn":4.236791,"scale":0.925749,"seed":4563098},
{"piece":"needles","x":-1.946259,"z":-3.33395,"turn":2.906067,"scale":0.93781,"seed":6391875},
{"piece":"needles","x":-1.980826,"z":-3.06158,"turn":3.185622,"scale":1.03148,"seed":8167883},
{"piece":"needles","x":-1.872917,"z":-2.703842,"turn":3.037961,"scale":1.134165,"seed":4984744},
{"piece":"needles","x":-1.923563,"z":-2.464426,"turn":1.026346,"scale":1.116678,"seed":102887},
{"piece":"needles","x":-1.846268,"z":-2.235987,"turn":2.133162,"scale":1.146255,"seed":5518023},
{"piece":"needles","x":-1.893935,"z":-1.939507,"turn":2.116341,"scale":1.249832,"seed":1540188},
{"piece":"needles","x":-1.952018,"z":-1.583795,"turn":1.989619,"scale":1.201489,"seed":6870355},
{"piece":"needles","x":-1.853741,"z":-1.315709,"turn":2.269949,"scale":0.973557,"seed":3632292},
{"piece":"needles","x":-1.891586,"z":-1.157721,"turn":2.624512,"scale":0.92809,"seed":3004846},
{"piece":"needles","x":-1.89038,"z":-0.812447,"turn":4.067038,"scale":0.982976,"seed":3972558},
{"piece":"needles","x":-1.920495,"z":-0.569679,"turn":4.776146,"scale":0.979378,"seed":1029314},
{"piece":"needles","x":-1.841486,"z":-0.346664,"turn":3.564194,"scale":1.032651,"seed":168716},
{"piece":"needles","x":-1.908326,"z":0.083051,"turn":4.014904,"scale":1.088842,"seed":196951},
{"piece":"needles","x":-1.816484,"z":0.231725,"turn":5.598616,"scale":1.151233,"seed":3501204},
{"piece":"needles","x":-1.858121,"z":0.566226,"turn":3.019727,"scale":0.988252,"seed":5452121},
{"piece":"needles","x":-1.843874,"z":0.813016,"turn":0.143945,"scale":1.007574,"seed":2710996},
{"piece":"needles","x":-1.899219,"z":1.158487,"turn":5.576274,"scale":1.197973,"seed":7324920},
{"piece":"needles","x":-1.928219,"z":1.38158,"turn":5.970862,"scale":0.987302,"seed":4418274},
{"piece":"needles","x":-1.801684,"z":1.53719,"turn":0.976728,"scale":0.915814,"seed":1953678},
{"piece":"needles","x":-1.844997,"z":1.912631,"turn":1.910436,"scale":0.986069,"seed":192019},
{"piece":"needles","x":-1.946704,"z":2.249274,"turn":0.068201,"scale":1.146806,"seed":4392458},
{"piece":"needles","x":-1.877143,"z":2.358844,"turn":3.376165,"scale":1.035763,"seed":4094736},
{"piece":"needles","x":-1.98352,"z":2.698865,"turn":2.562871,"scale":1.244664,"seed":1150567},
{"piece":"needles","x":-1.970377,"z":2.901037,"turn":4.22102,"scale":1.188116,"seed":2317991},
{"piece":"needles","x":-1.958709,"z":3.305854,"turn":4.291984,"scale":1.016509,"seed":7423935},
{"piece":"needles","x":-1.874739,"z":3.448407,"turn":4.110858,"scale":1.262239,"seed":3362048},
{"piece":"needles","x":-1.92577,"z":3.749107,"turn":5.527276,"scale":0.954079,"seed":44920},
{"piece":"needles","x":-1.812278,"z":4.038228,"turn":3.452227,"scale":0.96971,"seed":5984070},
{"piece":"needles","x":-1.884845,"z":4.372942,"turn":3.259181,"scale":0.911067,"seed":6854983},
{"piece":"needles","x":-1.963555,"z":4.607058,"turn":4.248223,"scale":1.218358,"seed":1346063},
{"piece":"needles","x":-1.81381,"z":4.851002,"turn":1.381751,"scale":1.130915,"seed":880571},
{"piece":"needles","x":-1.688129,"z":-4.794496,"turn":3.043141,"scale":1.194658,"seed":1634772},
{"piece":"needles","x":-1.601996,"z":-4.523943,"turn":0.464414,"scale":1.214898,"seed":7633670},
{"piece":"needles","x":-1.531435,"z":-4.299272,"turn":0.77568,"scale":1.023468,"seed":454993},
{"piece":"needles","x":-1.699722,"z":-3.963233,"turn":1.367391,"scale":1.199759,"seed":235063},
{"piece":"needles","x":-1.713086,"z":-3.706704,"turn":4.382215,"scale":1.010257,"seed":2883103},
{"piece":"needles","x":-1.645353,"z":-3.477959,"turn":2.561924,"scale":1.232377,"seed":6245224},
{"piece":"needles","x":-1.698677,"z":-3.216478,"turn":0.272903,"scale":0.928401,"seed":5297474},
{"piece":"needles","x":-1.709276,"z":-2.948326,"turn":2.424954,"scale":1.004486,"seed":3273596},
{"piece":"needles","x":-1.71002,"z":-2.6613,"turn":4.009894,"scale":1.008955,"seed":4309293},
{"piece":"needles","x":-1.538468,"z":-2.502523,"turn":0.207832,"scale":1.102796,"seed":535876},
{"piece":"needles","x":-1.676632,"z":-2.199877,"turn":3.984477,"scale":0.977363,"seed":1903978},
{"piece":"needles","x":-1.634474,"z":-1.840569,"turn":3.947868,"scale":0.939368,"seed":7131768},
{"piece":"needles","x":-1.559964,"z":-1.681065,"turn":4.203184,"scale":1.099589,"seed":5246205},
{"piece":"needles","x":-1.692438,"z":-1.317393,"turn":1.05342,"scale":1.217242,"seed":1566050},
{"piece":"needles","x":-1.636498,"z":-1.135564,"turn":1.10763,"scale":1.151006,"seed":8936169},
{"piece":"needles","x":-1.54228,"z":-0.806175,"turn":0.133912,"scale":1.231155,"seed":5229417},
{"piece":"needles","x":-1.530523,"z":-0.562614,"turn":2.100059,"scale":1.003785,"seed":7130288},
{"piece":"needles","x":-1.582803,"z":-0.181263,"turn":0.17714,"scale":1.203776,"seed":2216819},
{"piece":"needles","x":-1.629167,"z":0.065654,"turn":5.811282,"scale":1.091831,"seed":3717884},
{"piece":"needles","x":-1.594811,"z":0.331417,"turn":1.170397,"scale":1.050751,"seed":8048914},
{"piece":"needles","x":-1.654602,"z":0.478827,"turn":4.179292,"scale":0.987188,"seed":8161274},
{"piece":"needles","x":-1.677893,"z":0.788345,"turn":2.626669,"scale":0.971313,"seed":5635666},
{"piece":"needles","x":-1.592709,"z":1.090063,"turn":1.313344,"scale":0.923356,"seed":7055329},
{"piece":"needles","x":-1.57498,"z":1.334292,"turn":4.019646,"scale":1.127903,"seed":574237},
{"piece":"needles","x":-1.572564,"z":1.57755,"turn":0.307813,"scale":1.220624,"seed":953258},
{"piece":"needles","x":-1.530579,"z":1.815817,"turn":4.204673,"scale":1.159352,"seed":2653043},
{"piece":"needles","x":-1.557731,"z":2.095093,"turn":2.842358,"scale":1.250129,"seed":8733566},
{"piece":"needles","x":-1.699147,"z":2.43007,"turn":4.394604,"scale":1.22353,"seed":397947},
{"piece":"needles","x":-1.550337,"z":2.736441,"turn":5.218705,"scale":0.964992,"seed":3575828},
{"piece":"needles","x":-1.574175,"z":2.956663,"turn":5.831583,"scale":1.078158,"seed":4908845},
{"piece":"needles","x":-1.632998,"z":3.32381,"turn":6.234646,"scale":1.099624,"seed":5771642},
{"piece":"needles","x":-1.703029,"z":3.581792,"turn":0.909375,"scale":1.184872,"seed":7622038},
{"piece":"needles","x":-1.667192,"z":3.783231,"turn":2.040119,"scale":1.029441,"seed":2093194},
{"piece":"needles","x":-1.556314,"z":3.987571,"turn":0.967405,"scale":1.037052,"seed":1774310},
{"piece":"needles","x":-1.688901,"z":4.274532,"turn":5.191183,"scale":1.002615,"seed":2469723},
{"piece":"needles","x":-1.704651,"z":4.600988,"turn":3.705403,"scale":1.186797,"seed":7395506},
{"piece":"needles","x":-1.596942,"z":4.9025,"turn":2.632064,"scale":1.186197,"seed":1792180},
{"piece":"needles","x":-1.320787,"z":-4.817898,"turn":6.011184,"scale":0.95427,"seed":4101139},
{"piece":"needles","x":-1.337595,"z":-4.515805,"turn":3.953343,"scale":0.95512,"seed":7470756},
{"piece":"needles","x":-1.272341,"z":-4.317182,"turn":3.358559,"scale":1.037226,"seed":6260951},
{"piece":"needles","x":-1.412155,"z":-4.118361,"turn":1.096483,"scale":1.254478,"seed":2825670},
{"piece":"needles","x":-1.265798,"z":-3.828195,"turn":5.952744,"scale":1.233688,"seed":373276},
{"piece":"needles","x":-1.311777,"z":-3.436655,"turn":3.681464,"scale":0.993818,"seed":5789389},
{"piece":"needles","x":-1.415306,"z":-3.209742,"turn":0.104902,"scale":1.089901,"seed":3798595},
{"piece":"needles","x":-1.330587,"z":-3.048474,"turn":3.085358,"scale":0.986146,"seed":8088272},
{"piece":"needles","x":-1.350029,"z":-2.6427,"turn":1.657979,"scale":1.124788,"seed":3336009},
{"piece":"needles","x":-1.350971,"z":-2.388428,"turn":5.222417,"scale":0.941494,"seed":3367096},
{"piece":"needles","x":-1.311568,"z":-2.12944,"turn":0.728275,"scale":0.985196,"seed":4285466},
{"piece":"needles","x":-1.405306,"z":-1.925409,"turn":4.013532,"scale":1.253263,"seed":7933093},
{"piece":"needles","x":-1.370707,"z":-1.567882,"turn":6.274415,"scale":1.018284,"seed":8613},
{"piece":"needles","x":-1.298211,"z":-1.261578,"turn":1.234537,"scale":0.999991,"seed":2816312},
{"piece":"needles","x":-1.295942,"z":-1.132112,"turn":2.799232,"scale":1.08845,"seed":1734039},
{"piece":"needles","x":-1.270603,"z":-0.836706,"turn":6.171829,"scale":0.997709,"seed":7751493},
{"piece":"needles","x":-1.298681,"z":-0.460169,"turn":4.69599,"scale":1.183066,"seed":956847},
{"piece":"needles","x":-1.270847,"z":-0.32294,"turn":3.965022,"scale":1.203615,"seed":1712343},
{"piece":"needles","x":-1.40933,"z":-0.057987,"turn":6.129681,"scale":1.020629,"seed":5553832},
{"piece":"needles","x":-1.421921,"z":0.577439,"turn":1.74356,"scale":1.065513,"seed":6047726},
{"piece":"needles","x":-1.298631,"z":1.16168,"turn":5.339937,"scale":1.007773,"seed":503945},
{"piece":"needles","x":-1.324307,"z":1.320061,"turn":3.385689,"scale":1.006725,"seed":3391073},
{"piece":"needles","x":-1.335002,"z":1.568424,"turn":4.542068,"scale":1.155131,"seed":2604914},
{"piece":"needles","x":-1.336503,"z":1.907897,"turn":0.497658,"scale":1.047914,"seed":1083625},
{"piece":"needles","x":-1.388435,"z":2.173853,"turn":5.962241,"scale":1.056291,"seed":2232966},
{"piece":"needles","x":-1.330388,"z":2.449747,"turn":4.831905,"scale":0.955447,"seed":2973923},
{"piece":"needles","x":-1.259992,"z":2.790813,"turn":5.099873,"scale":0.979539,"seed":1100064},
{"piece":"needles","x":-1.431616,"z":3.016343,"turn":4.770046,"scale":1.106449,"seed":2624064},
{"piece":"needles","x":-1.40159,"z":3.16185,"turn":6.156666,"scale":1.08674,"seed":6817353},
{"piece":"needles","x":-1.376592,"z":3.570396,"turn":0.410221,"scale":1.166595,"seed":7689296},
{"piece":"needles","x":-1.385942,"z":3.83596,"turn":3.002763,"scale":0.984313,"seed":7108992},
{"piece":"needles","x":-1.39186,"z":4.044382,"turn":5.605048,"scale":1.235516,"seed":4616452},
{"piece":"needles","x":-1.291233,"z":4.265448,"turn":4.400618,"scale":1.159364,"seed":5029595},
{"piece":"needles","x":-1.4406,"z":4.576122,"turn":2.90577,"scale":1.09932,"seed":1341106},
{"piece":"needles","x":-1.298919,"z":4.805473,"turn":2.827986,"scale":0.981987,"seed":7817240},
{"piece":"needles","x":-1.100474,"z":-4.79561,"turn":5.9808,"scale":1.2627,"seed":1263392},
{"piece":"needles","x":-1.007638,"z":-4.581965,"turn":5.545216,"scale":0.968129,"seed":7709660},
{"piece":"needles","x":-0.992296,"z":-4.393063,"turn":3.760412,"scale":1.104765,"seed":7338479},
{"piece":"needles","x":-1.030386,"z":-3.971311,"turn":0.363302,"scale":0.987283,"seed":379797},
{"piece":"needles","x":-1.153974,"z":-3.778118,"turn":5.488997,"scale":1.054406,"seed":4362404},
{"piece":"needles","x":-0.990918,"z":-3.603633,"turn":0.853114,"scale":1.232691,"seed":7057690},
{"piece":"needles","x":-1.115198,"z":-3.256329,"turn":3.63618,"scale":1.002498,"seed":5382374},
{"piece":"needles","x":-1.123911,"z":-2.992371,"turn":3.676041,"scale":1.269255,"seed":3632260},
{"piece":"needles","x":-1.04637,"z":-2.646944,"turn":5.649692,"scale":0.989909,"seed":2873553},
{"piece":"needles","x":-1.087657,"z":-2.509162,"turn":2.113961,"scale":1.120891,"seed":5115575},
{"piece":"needles","x":-1.146999,"z":-2.212362,"turn":0.200977,"scale":1.041515,"seed":7925321},
{"piece":"needles","x":-1.113119,"z":-1.807916,"turn":4.954531,"scale":1.259822,"seed":5944326},
{"piece":"needles","x":-1.060793,"z":-1.696215,"turn":6.256228,"scale":1.242115,"seed":8947599},
{"piece":"needles","x":-1.138336,"z":-1.277419,"turn":3.232822,"scale":1.028854,"seed":7249351},
{"piece":"needles","x":-1.133068,"z":-1.054218,"turn":3.870161,"scale":1.169,"seed":3978544},
{"piece":"needles","x":-1.161159,"z":-0.863666,"turn":3.129239,"scale":0.953388,"seed":6948035},
{"piece":"needles","x":-1.075576,"z":-0.576514,"turn":0.597503,"scale":0.940134,"seed":7162300},
{"piece":"needles","x":-1.153437,"z":1.024108,"turn":1.590664,"scale":1.18687,"seed":3416227},
{"piece":"needles","x":-1.068316,"z":1.368538,"turn":0.246854,"scale":1.018367,"seed":3266820},
{"piece":"needles","x":-1.145083,"z":1.623515,"turn":0.01913,"scale":1.179983,"seed":3504688},
{"piece":"needles","x":-1.090063,"z":1.853941,"turn":2.955537,"scale":1.115996,"seed":3126314},
{"piece":"needles","x":-1.03051,"z":2.175781,"turn":3.306709,"scale":0.979664,"seed":6903115},
{"piece":"needles","x":-1.007017,"z":2.415321,"turn":2.851805,"scale":1.08824,"seed":5882029},
{"piece":"needles","x":-1.098318,"z":2.69063,"turn":5.159115,"scale":0.945109,"seed":238380},
{"piece":"needles","x":-1.145578,"z":2.989159,"turn":2.109481,"scale":0.935046,"seed":2073964},
{"piece":"needles","x":-1.084752,"z":3.333072,"turn":2.091577,"scale":1.185325,"seed":691962},
{"piece":"needles","x":-0.999665,"z":3.472264,"turn":3.80475,"scale":1.103014,"seed":7826723},
{"piece":"needles","x":-1.172407,"z":3.693262,"turn":5.727913,"scale":1.259214,"seed":4889550},
{"piece":"needles","x":-1.08359,"z":4.068314,"turn":6.279392,"scale":1.059744,"seed":1776556},
{"piece":"needles","x":-1.055759,"z":4.293761,"turn":1.577566,"scale":1.189003,"seed":1907112},
{"piece":"needles","x":-1.164956,"z":4.673733,"turn":1.319273,"scale":0.993872,"seed":4133911},
{"piece":"needles","x":-1.020189,"z":4.928507,"turn":3.158545,"scale":1.095754,"seed":8461639},
{"piece":"needles","x":-0.832305,"z":-4.80327,"turn":3.18154,"scale":1.193136,"seed":498557},
{"piece":"needles","x":-0.881804,"z":-4.620765,"turn":5.830047,"scale":1.213373,"seed":7793009},
{"piece":"needles","x":-0.892843,"z":-4.243819,"turn":1.489341,"scale":0.953201,"seed":2654031},
{"piece":"needles","x":-0.899365,"z":-4.057523,"turn":3.235645,"scale":1.106513,"seed":950694},
{"piece":"needles","x":-0.816963,"z":-3.707426,"turn":1.310007,"scale":0.911794,"seed":1092218},
{"piece":"needles","x":-0.890584,"z":-3.46657,"turn":5.92126,"scale":1.052939,"seed":6240976},
{"piece":"needles","x":-0.777462,"z":-3.32482,"turn":0.660962,"scale":1.203196,"seed":1645049},
{"piece":"needles","x":-0.77462,"z":-3.029342,"turn":0.290512,"scale":1.171699,"seed":4309061},
{"piece":"needles","x":-0.729935,"z":-2.788752,"turn":2.282401,"scale":0.981019,"seed":4074245},
{"piece":"needles","x":-0.75995,"z":-2.400594,"turn":2.95163,"scale":1.047337,"seed":1230345},
{"piece":"needles","x":-0.743727,"z":-2.152125,"turn":0.183371,"scale":0.991131,"seed":864720},
{"piece":"needles","x":-0.882448,"z":-1.829777,"turn":2.356351,"scale":1.104891,"seed":7095509},
{"piece":"needles","x":-0.852974,"z":-1.674043,"turn":1.591559,"scale":0.921406,"seed":3451296},
{"piece":"needles","x":-0.888251,"z":-1.398776,"turn":4.9513,"scale":1.257594,"seed":5359814},
{"piece":"needles","x":-0.854117,"z":-1.040453,"turn":4.046812,"scale":0.929191,"seed":2055972},
{"piece":"needles","x":-0.805022,"z":-0.7366,"turn":0.525302,"scale":1.135473,"seed":1768110},
{"piece":"needles","x":-0.869703,"z":1.301656,"turn":6.189152,"scale":1.228895,"seed":3464624},
{"piece":"needles","x":-0.805603,"z":1.578251,"turn":4.422132,"scale":1.253497,"seed":8283803},
{"piece":"needles","x":-0.767503,"z":1.951708,"turn":1.467447,"scale":1.099236,"seed":7451214},
{"piece":"needles","x":-0.780126,"z":2.10389,"turn":5.901407,"scale":1.196138,"seed":445065},
{"piece":"needles","x":-0.843708,"z":2.446207,"turn":0.628109,"scale":1.086858,"seed":6473485},
{"piece":"needles","x":-0.811925,"z":2.716332,"turn":0.994749,"scale":1.125063,"seed":6792902},
{"piece":"needles","x":-0.762705,"z":2.962315,"turn":1.231014,"scale":1.191436,"seed":1687493},
{"piece":"needles","x":-0.899665,"z":3.323821,"turn":2.221139,"scale":1.085821,"seed":392919},
{"piece":"needles","x":-0.884075,"z":3.444109,"turn":0.966109,"scale":1.240845,"seed":1407561},
{"piece":"needles","x":-0.883456,"z":3.746142,"turn":1.02503,"scale":1.13252,"seed":4632966},
{"piece":"needles","x":-0.778328,"z":4.015649,"turn":0.037269,"scale":1.039629,"seed":4445262},
{"piece":"needles","x":-0.819615,"z":4.3983,"turn":3.433609,"scale":0.930221,"seed":5489537},
{"piece":"needles","x":-0.890645,"z":4.660331,"turn":2.58564,"scale":1.173158,"seed":1493111},
{"piece":"needles","x":-0.896392,"z":4.812877,"turn":3.412092,"scale":0.920159,"seed":2542855},
{"piece":"needles","x":-0.577152,"z":-4.867808,"turn":4.283529,"scale":1.118053,"seed":2810622},
{"piece":"needles","x":-0.528534,"z":-4.509419,"turn":2.594672,"scale":1.069004,"seed":4098367},
{"piece":"needles","x":-0.534173,"z":-4.290522,"turn":2.109145,"scale":0.939822,"seed":7531153},
{"piece":"needles","x":-0.632277,"z":-4.04401,"turn":3.638098,"scale":1.176449,"seed":6359617},
{"piece":"needles","x":-0.488995,"z":-3.864186,"turn":1.370823,"scale":1.041554,"seed":3718143},
{"piece":"needles","x":-0.595379,"z":-3.599427,"turn":4.231722,"scale":1.229601,"seed":188375},
{"piece":"needles","x":-0.625388,"z":-3.216107,"turn":3.072347,"scale":1.073416,"seed":3711858},
{"piece":"needles","x":-0.458923,"z":-2.913643,"turn":3.926594,"scale":0.986591,"seed":2832919},
{"piece":"needles","x":-0.478214,"z":-2.635898,"turn":2.195152,"scale":1.059336,"seed":5643012},
{"piece":"needles","x":-0.534865,"z":-2.350586,"turn":1.111896,"scale":1.22733,"seed":990904},
{"piece":"needles","x":-0.531981,"z":-2.133591,"turn":4.565968,"scale":1.144281,"seed":6799609},
{"piece":"needles","x":-0.486222,"z":-1.921685,"turn":5.772409,"scale":1.055167,"seed":2024463},
{"piece":"needles","x":-0.495393,"z":-1.546238,"turn":4.982175,"scale":0.984261,"seed":3386730},
{"piece":"needles","x":-0.565787,"z":-1.384052,"turn":2.297486,"scale":1.248456,"seed":1984734},
{"piece":"needles","x":-0.471191,"z":-1.021386,"turn":4.805551,"scale":0.966768,"seed":243540},
{"piece":"needles","x":-0.47208,"z":-0.844728,"turn":0.866532,"scale":0.91054,"seed":2611204},
{"piece":"needles","x":-0.59852,"z":1.641068,"turn":2.857701,"scale":0.921978,"seed":426333},
{"piece":"needles","x":-0.532121,"z":1.87478,"turn":4.990737,"scale":1.143393,"seed":6887510},
{"piece":"needles","x":-0.57714,"z":2.216826,"turn":2.979943,"scale":1.068093,"seed":5026411},
{"piece":"needles","x":-0.573768,"z":2.376141,"turn":2.29632,"scale":0.951164,"seed":3985536},
{"piece":"needles","x":-0.539034,"z":2.689157,"turn":1.984454,"scale":1.057982,"seed":1194368},
{"piece":"needles","x":-0.481861,"z":2.893824,"turn":4.546123,"scale":0.992327,"seed":5891616},
{"piece":"needles","x":-0.501159,"z":3.308991,"turn":0.966055,"scale":1.190358,"seed":508924},
{"piece":"needles","x":-0.5465,"z":3.581789,"turn":3.989964,"scale":1.057281,"seed":3439345},
{"piece":"needles","x":-0.482787,"z":3.862166,"turn":5.97666,"scale":1.03719,"seed":4893330},
{"piece":"needles","x":-0.501611,"z":4.085767,"turn":5.365824,"scale":1.122568,"seed":5355479},
{"piece":"needles","x":-0.538738,"z":4.298461,"turn":5.753316,"scale":0.910354,"seed":1248435},
{"piece":"needles","x":-0.590299,"z":4.627096,"turn":5.871337,"scale":1.078762,"seed":8987929},
{"piece":"needles","x":-0.487106,"z":4.851911,"turn":1.04262,"scale":1.134004,"seed":8919409},
{"piece":"needles","x":-0.259326,"z":-4.845282,"turn":4.389859,"scale":1.146772,"seed":1535200},
{"piece":"needles","x":-0.279589,"z":-4.623889,"turn":5.322757,"scale":0.910409,"seed":7209764},
{"piece":"needles","x":-0.221431,"z":-4.394167,"turn":5.481987,"scale":1.080823,"seed":5769034},
{"piece":"needles","x":-0.29473,"z":-3.969155,"turn":6.164222,"scale":1.175183,"seed":6246468},
{"piece":"needles","x":-0.353089,"z":-3.788389,"turn":5.841251,"scale":1.22438,"seed":6923328},
{"piece":"needles","x":-0.30614,"z":-3.445278,"turn":1.679452,"scale":1.162198,"seed":1186399},
{"piece":"needles","x":-0.240029,"z":-3.278678,"turn":2.750853,"scale":1.261859,"seed":1777599},
{"piece":"needles","x":-0.3211,"z":-2.903073,"turn":5.739336,"scale":1.083802,"seed":3788231},
{"piece":"needles","x":-0.313439,"z":-2.641781,"turn":2.932494,"scale":1.04286,"seed":1138482},
{"piece":"needles","x":-0.307438,"z":-2.458485,"turn":4.475564,"scale":0.948962,"seed":472415},
{"piece":"needles","x":-0.343955,"z":-2.22653,"turn":0.573353,"scale":1.033392,"seed":1879246},
{"piece":"needles","x":-0.234598,"z":-1.910058,"turn":1.3792,"scale":1.178819,"seed":8037667},
{"piece":"needles","x":-0.19832,"z":-1.622348,"turn":5.49305,"scale":1.078831,"seed":6342631},
{"piece":"needles","x":-0.325093,"z":-1.437348,"turn":4.335419,"scale":1.003379,"seed":1367697},
{"piece":"needles","x":-0.254003,"z":-1.073221,"turn":3.817328,"scale":1.175774,"seed":4812534},
{"piece":"needles","x":-0.184596,"z":1.400114,"turn":0.340363,"scale":0.96304,"seed":8072673},
{"piece":"needles","x":-0.346181,"z":1.599887,"turn":5.014866,"scale":0.9153,"seed":2258750},
{"piece":"needles","x":-0.260397,"z":1.921492,"turn":4.74758,"scale":1.217975,"seed":2974375},
{"piece":"needles","x":-0.296863,"z":2.227289,"turn":4.9069,"scale":0.952887,"seed":6355681},
{"piece":"needles","x":-0.345916,"z":2.388471,"turn":5.10471,"scale":1.082119,"seed":8349753},
{"piece":"needles","x":-0.246705,"z":2.756195,"turn":4.434491,"scale":1.133295,"seed":2626629},
{"piece":"needles","x":-0.300032,"z":3.050183,"turn":4.886306,"scale":1.034234,"seed":2761764},
{"piece":"needles","x":-0.178398,"z":3.317645,"turn":5.131702,"scale":1.126642,"seed":7689402},
{"piece":"needles","x":-0.212579,"z":3.494761,"turn":3.163006,"scale":1.161272,"seed":4917477},
{"piece":"needles","x":-0.244139,"z":3.808934,"turn":4.812318,"scale":1.028422,"seed":5257244},
{"piece":"needles","x":-0.304329,"z":3.963684,"turn":4.24696,"scale":1.25851,"seed":2520321},
{"piece":"needles","x":-0.279006,"z":4.2463,"turn":3.867594,"scale":0.948286,"seed":8176681},
{"piece":"needles","x":-0.253465,"z":4.564826,"turn":4.887011,"scale":0.919909,"seed":6444013},
{"piece":"needles","x":-0.235494,"z":4.867969,"turn":4.481921,"scale":1.198801,"seed":3195740},
{"piece":"needles","x":-0.000842,"z":-4.887969,"turn":0.22676,"scale":0.970334,"seed":7149460},
{"piece":"needles","x":0.072191,"z":-4.58198,"turn":5.843347,"scale":1.238228,"seed":1847679},
{"piece":"needles","x":-0.015145,"z":-4.309277,"turn":2.401513,"scale":1.074405,"seed":4298796},
{"piece":"needles","x":0.027142,"z":-3.997007,"turn":4.033544,"scale":0.941735,"seed":4099512},
{"piece":"needles","x":-0.080373,"z":-3.854681,"turn":5.4605,"scale":1.164301,"seed":2521709},
{"piece":"needles","x":-0.082356,"z":-3.457223,"turn":1.552398,"scale":1.094309,"seed":8399573},
{"piece":"needles","x":-0.031353,"z":-3.166472,"turn":0.548569,"scale":1.224074,"seed":6498225},
{"piece":"needles","x":-0.061683,"z":-2.893687,"turn":1.814754,"scale":1.026189,"seed":3524039},
{"piece":"needles","x":0.070462,"z":-2.762979,"turn":3.110879,"scale":1.096426,"seed":4321506},
{"piece":"needles","x":0.044685,"z":-2.501571,"turn":0.027952,"scale":1.219636,"seed":3208300},
{"piece":"needles","x":0.052919,"z":-2.086957,"turn":4.08031,"scale":0.966075,"seed":8625236},
{"piece":"needles","x":0.066341,"z":-1.870021,"turn":5.168275,"scale":1.088292,"seed":2392666},
{"piece":"needles","x":0.049277,"z":-1.541873,"turn":4.27288,"scale":1.131531,"seed":8593247},
{"piece":"needles","x":-0.034741,"z":-1.412134,"turn":2.092086,"scale":1.176796,"seed":3359790},
{"piece":"needles","x":0.048382,"z":-1.059024,"turn":4.831573,"scale":1.067475,"seed":5910535},
{"piece":"needles","x":0.06608,"z":1.314689,"turn":1.107502,"scale":1.183217,"seed":5236933},
{"piece":"needles","x":-0.012536,"z":1.707886,"turn":5.831319,"scale":1.185489,"seed":3388737},
{"piece":"needles","x":0.064773,"z":1.952483,"turn":3.368365,"scale":0.939661,"seed":8548614},
{"piece":"needles","x":-0.035353,"z":2.148019,"turn":1.866552,"scale":1.101558,"seed":6519741},
{"piece":"needles","x":0.0821,"z":2.417998,"turn":2.362043,"scale":1.052675,"seed":3164651},
{"piece":"needles","x":0.004095,"z":2.692281,"turn":5.131824,"scale":1.248955,"seed":7008783},
{"piece":"needles","x":0.086474,"z":2.944775,"turn":3.175106,"scale":1.152195,"seed":1633704},
{"piece":"needles","x":0.060604,"z":3.236071,"turn":4.414289,"scale":1.177835,"seed":2729150},
{"piece":"needles","x":-0.010047,"z":3.485624,"turn":1.939491,"scale":1.072253,"seed":2121490},
{"piece":"needles","x":-0.025052,"z":3.875153,"turn":5.881028,"scale":0.986513,"seed":7323967},
{"piece":"needles","x":-0.038864,"z":4.057972,"turn":1.738605,"scale":1.216219,"seed":5045999},
{"piece":"needles","x":-0.042124,"z":4.278712,"turn":4.044219,"scale":1.131627,"seed":1117591},
{"piece":"needles","x":0.087727,"z":4.685913,"turn":3.628284,"scale":1.264565,"seed":4153124},
{"piece":"needles","x":-0.005171,"z":4.784084,"turn":1.966679,"scale":0.980199,"seed":6526468},
{"piece":"needles","x":0.193794,"z":-4.84301,"turn":4.671504,"scale":0.959326,"seed":2888076},
{"piece":"needles","x":0.329472,"z":-4.668607,"turn":1.638165,"scale":1.115406,"seed":5926062},
{"piece":"needles","x":0.27177,"z":-4.319281,"turn":4.51372,"scale":1.147044,"seed":8540703},
{"piece":"needles","x":0.324973,"z":-4.022031,"turn":1.702189,"scale":1.086375,"seed":8182938},
{"piece":"needles","x":0.203291,"z":-3.800497,"turn":4.58009,"scale":1.152704,"seed":8532121},
{"piece":"needles","x":0.31185,"z":-3.516612,"turn":4.422484,"scale":1.154581,"seed":6515078},
{"piece":"needles","x":0.236843,"z":-3.234211,"turn":2.933472,"scale":1.18909,"seed":8357891},
{"piece":"needles","x":0.259764,"z":-2.97056,"turn":5.981394,"scale":0.959764,"seed":1697377},
{"piece":"needles","x":0.340495,"z":-2.783787,"turn":0.87004,"scale":1.136911,"seed":3556481},
{"piece":"needles","x":0.186898,"z":-2.466859,"turn":6.194459,"scale":1.008046,"seed":3801526},
{"piece":"needles","x":0.34222,"z":-2.19884,"turn":2.313271,"scale":1.094549,"seed":6212880},
{"piece":"needles","x":0.333528,"z":-1.814162,"turn":5.049968,"scale":1.026148,"seed":2756630},
{"piece":"needles","x":0.22472,"z":-1.583698,"turn":0.31555,"scale":1.110317,"seed":5761907},
{"piece":"needles","x":0.278572,"z":-1.303878,"turn":0.924266,"scale":0.979435,"seed":3552753},
{"piece":"needles","x":0.338792,"z":-1.080807,"turn":0.759977,"scale":1.235674,"seed":1196641},
{"piece":"needles","x":0.356822,"z":-0.729219,"turn":4.715101,"scale":1.235961,"seed":3962997},
{"piece":"needles","x":0.352135,"z":1.272385,"turn":0.73036,"scale":1.115198,"seed":4478368},
{"piece":"needles","x":0.271251,"z":1.675354,"turn":1.930181,"scale":1.138622,"seed":8386618},
{"piece":"needles","x":0.323948,"z":1.897768,"turn":4.642284,"scale":1.135517,"seed":1177329},
{"piece":"needles","x":0.190094,"z":2.186257,"turn":3.484853,"scale":1.108128,"seed":7752393},
{"piece":"needles","x":0.298522,"z":2.42031,"turn":2.534198,"scale":1.00108,"seed":5452125},
{"piece":"needles","x":0.344371,"z":2.787632,"turn":2.486824,"scale":1.15289,"seed":7048745},
{"piece":"needles","x":0.216415,"z":2.882774,"turn":4.83801,"scale":1.156341,"seed":3007092},
{"piece":"needles","x":0.334904,"z":3.244499,"turn":4.857966,"scale":1.23231,"seed":7894221},
{"piece":"needles","x":0.26255,"z":3.450972,"turn":1.274051,"scale":1.116314,"seed":8402773},
{"piece":"needles","x":0.304483,"z":3.705947,"turn":4.433065,"scale":1.150011,"seed":7049544},
{"piece":"needles","x":0.343901,"z":4.101866,"turn":0.061891,"scale":1.251919,"seed":3458451},
{"piece":"needles","x":0.211173,"z":4.379601,"turn":4.546179,"scale":1.237908,"seed":1120298},
{"piece":"needles","x":0.261317,"z":4.639337,"turn":5.177913,"scale":1.024097,"seed":244043},
{"piece":"needles","x":0.200846,"z":4.800885,"turn":1.599546,"scale":1.11931,"seed":1961618},
{"piece":"needles","x":0.574701,"z":-4.918491,"turn":2.710796,"scale":1.089275,"seed":7826139},
{"piece":"needles","x":0.598388,"z":-4.573977,"turn":4.299228,"scale":1.01743,"seed":5934588},
{"piece":"needles","x":0.56633,"z":-4.322779,"turn":3.196767,"scale":1.112075,"seed":7188979},
{"piece":"needles","x":0.601275,"z":-3.991112,"turn":6.108673,"scale":1.001692,"seed":2748225},
{"piece":"needles","x":0.581906,"z":-3.781321,"turn":4.708115,"scale":1.197523,"seed":8455533},
{"piece":"needles","x":0.461659,"z":-3.465091,"turn":3.979086,"scale":1.001622,"seed":7635503},
{"piece":"needles","x":0.565794,"z":-3.271084,"turn":5.436709,"scale":1.136102,"seed":3824925},
{"piece":"needles","x":0.559939,"z":-2.914381,"turn":1.331239,"scale":1.126598,"seed":5808787},
{"piece":"needles","x":0.551403,"z":-2.689832,"turn":2.526771,"scale":1.090148,"seed":6987062},
{"piece":"needles","x":0.565203,"z":-2.341973,"turn":4.517286,"scale":1.014159,"seed":3008575},
{"piece":"needles","x":0.617652,"z":-2.180648,"turn":5.484417,"scale":1.023631,"seed":4504306},
{"piece":"needles","x":0.597547,"z":-1.806915,"turn":2.318327,"scale":1.259102,"seed":8711825},
{"piece":"needles","x":0.589779,"z":-1.591525,"turn":1.915412,"scale":0.990087,"seed":2841886},
{"piece":"needles","x":0.628228,"z":-1.300451,"turn":5.098999,"scale":1.054327,"seed":6378556},
{"piece":"needles","x":0.530293,"z":-1.131414,"turn":0.315835,"scale":1.051268,"seed":2893628},
{"piece":"needles","x":0.460013,"z":-0.722434,"turn":3.835973,"scale":0.982746,"seed":6169647},
{"piece":"needles","x":0.565107,"z":-0.458709,"turn":1.369749,"scale":1.074972,"seed":1296732},
{"piece":"needles","x":0.54747,"z":1.17189,"turn":5.885489,"scale":0.95388,"seed":220592},
{"piece":"needles","x":0.462722,"z":1.302488,"turn":0.524585,"scale":0.941612,"seed":1677355},
{"piece":"needles","x":0.593251,"z":1.533243,"turn":6.020167,"scale":1.14668,"seed":7065653},
{"piece":"needles","x":0.506072,"z":1.868012,"turn":2.857158,"scale":1.242378,"seed":6465417},
{"piece":"needles","x":0.597918,"z":2.106533,"turn":3.004144,"scale":1.146467,"seed":5876310},
{"piece":"needles","x":0.601767,"z":2.514592,"turn":3.957635,"scale":1.104594,"seed":4314454},
{"piece":"needles","x":0.507816,"z":2.742146,"turn":4.076061,"scale":1.006535,"seed":5465596},
{"piece":"needles","x":0.501573,"z":2.918675,"turn":2.493067,"scale":0.949822,"seed":6425008},
{"piece":"needles","x":0.538936,"z":3.221452,"turn":0.164424,"scale":1.060824,"seed":2695300},
{"piece":"needles","x":0.462041,"z":3.457594,"turn":4.114183,"scale":0.946727,"seed":6601845},
{"piece":"needles","x":0.519087,"z":3.832937,"turn":3.319808,"scale":1.072938,"seed":8789306},
{"piece":"needles","x":0.534647,"z":4.009193,"turn":3.029678,"scale":0.927919,"seed":3281646},
{"piece":"needles","x":0.542194,"z":4.267292,"turn":2.828022,"scale":0.967752,"seed":6314091},
{"piece":"needles","x":0.540039,"z":4.566402,"turn":4.652195,"scale":0.964421,"seed":5318685},
{"piece":"needles","x":0.534366,"z":4.908091,"turn":3.936215,"scale":0.944725,"seed":6557442},
{"piece":"needles","x":0.769883,"z":-4.822101,"turn":2.74933,"scale":0.964647,"seed":6623944},
{"piece":"needles","x":0.813597,"z":-4.521257,"turn":3.406531,"scale":1.078519,"seed":4517240},
{"piece":"needles","x":0.808872,"z":-4.340305,"turn":4.823687,"scale":1.269024,"seed":472308},
{"piece":"needles","x":0.750214,"z":-4.013523,"turn":0.100677,"scale":1.078133,"seed":5574112},
{"piece":"needles","x":0.727216,"z":-3.725432,"turn":2.344222,"scale":0.942776,"seed":363},
{"piece":"needles","x":0.819683,"z":-3.445882,"turn":2.652177,"scale":1.054307,"seed":5573962},
{"piece":"needles","x":0.778931,"z":-3.224771,"turn":5.647184,"scale":1.24486,"seed":4988880},
{"piece":"needles","x":0.728938,"z":-2.993682,"turn":6.085475,"scale":1.009982,"seed":6187372},
{"piece":"needles","x":0.851664,"z":-2.623684,"turn":4.458205,"scale":1.196513,"seed":928220},
{"piece":"needles","x":0.785287,"z":-2.348099,"turn":1.141935,"scale":0.946452,"seed":8015788},
{"piece":"needles","x":0.828906,"z":-2.132243,"turn":0.872594,"scale":1.110902,"seed":5129971},
{"piece":"needles","x":0.822127,"z":-1.936075,"turn":4.228197,"scale":1.166489,"seed":8109795},
{"piece":"needles","x":0.895146,"z":-1.571865,"turn":3.699976,"scale":0.964028,"seed":509752},
{"piece":"needles","x":0.865846,"z":-1.360114,"turn":0.451533,"scale":1.105492,"seed":8364741},
{"piece":"needles","x":0.776788,"z":-1.138947,"turn":5.353454,"scale":1.060734,"seed":7263552},
{"piece":"needles","x":0.767051,"z":-0.795715,"turn":0.048397,"scale":1.075988,"seed":4623180},
{"piece":"needles","x":0.813508,"z":-0.501298,"turn":5.223874,"scale":1.201651,"seed":4628620},
{"piece":"needles","x":0.821818,"z":-0.311401,"turn":5.017325,"scale":1.267025,"seed":2316239},
{"piece":"needles","x":0.896183,"z":-0.080255,"turn":4.370454,"scale":1.127898,"seed":3415496},
{"piece":"needles","x":0.867524,"z":0.268929,"turn":4.256599,"scale":1.267912,"seed":1853973},
{"piece":"needles","x":0.807014,"z":0.596298,"turn":3.536296,"scale":0.995744,"seed":6352378},
{"piece":"needles","x":0.87623,"z":0.900776,"turn":6.120395,"scale":1.247912,"seed":8220847},
{"piece":"needles","x":0.898788,"z":1.010978,"turn":1.733993,"scale":1.083805,"seed":3080082},
{"piece":"needles","x":0.812245,"z":1.268108,"turn":0.132752,"scale":0.997438,"seed":5005666},
{"piece":"needles","x":0.773786,"z":1.589513,"turn":4.830018,"scale":1.231783,"seed":1813574},
{"piece":"needles","x":0.796822,"z":1.818895,"turn":1.550994,"scale":0.959123,"seed":8914871},
{"piece":"needles","x":0.805627,"z":2.078891,"turn":0.774716,"scale":1.169158,"seed":5487125},
{"piece":"needles","x":0.794318,"z":2.382633,"turn":2.29525,"scale":0.957501,"seed":6208513},
{"piece":"needles","x":0.804172,"z":2.705681,"turn":5.424264,"scale":1.151505,"seed":7204729},
{"piece":"needles","x":0.851296,"z":3.016272,"turn":5.803365,"scale":0.935472,"seed":8127037},
{"piece":"needles","x":0.774385,"z":3.224279,"turn":1.579728,"scale":1.199555,"seed":4496671},
{"piece":"needles","x":0.798972,"z":3.56567,"turn":1.826904,"scale":0.943537,"seed":5391583},
{"piece":"needles","x":0.757413,"z":3.725991,"turn":1.9947,"scale":0.98043,"seed":6522715},
{"piece":"needles","x":0.87912,"z":4.064401,"turn":0.117872,"scale":0.940956,"seed":4228027},
{"piece":"needles","x":0.866875,"z":4.315299,"turn":2.342923,"scale":1.266411,"seed":8726778},
{"piece":"needles","x":0.781477,"z":4.669291,"turn":0.412225,"scale":0.966492,"seed":7079806},
{"piece":"needles","x":0.830116,"z":4.780906,"turn":0.484621,"scale":0.973658,"seed":4739447},
{"piece":"needles","x":1.13779,"z":-4.934206,"turn":4.362968,"scale":1.065157,"seed":6638261},
{"piece":"needles","x":1.097786,"z":-4.606764,"turn":6.072269,"scale":1.126087,"seed":2104020},
{"piece":"needles","x":1.105825,"z":-4.316468,"turn":2.438196,"scale":1.080484,"seed":4420910},
{"piece":"needles","x":1.096887,"z":-4.120008,"turn":0.384796,"scale":1.054113,"seed":3208649},
{"piece":"needles","x":1.09385,"z":-3.77465,"turn":3.392191,"scale":0.989909,"seed":4183798},
{"piece":"needles","x":1.119164,"z":-3.540019,"turn":4.49798,"scale":1.041335,"seed":56461},
{"piece":"needles","x":1.030502,"z":-3.15526,"turn":5.37067,"scale":1.25123,"seed":2453427},
{"piece":"needles","x":1.127897,"z":-2.911248,"turn":4.522473,"scale":0.984587,"seed":39298},
{"piece":"needles","x":1.070589,"z":-2.627544,"turn":1.007934,"scale":0.935203,"seed":346636},
{"piece":"needles","x":1.033229,"z":-2.517308,"turn":0.241052,"scale":1.012017,"seed":4081824},
{"piece":"needles","x":1.091355,"z":-2.209412,"turn":4.689208,"scale":1.124624,"seed":2135164},
{"piece":"needles","x":1.096665,"z":-1.983557,"turn":1.530379,"scale":1.178093,"seed":5760090},
{"piece":"needles","x":1.08641,"z":-1.56726,"turn":1.835173,"scale":1.014957,"seed":934625},
{"piece":"needles","x":1.005747,"z":-1.431371,"turn":0.372499,"scale":1.105298,"seed":5992288},
{"piece":"needles","x":0.996028,"z":-1.110319,"turn":1.019419,"scale":1.255099,"seed":2607362},
{"piece":"needles","x":1.037243,"z":-0.748271,"turn":5.461906,"scale":0.979057,"seed":2630482},
{"piece":"needles","x":1.067048,"z":-0.56993,"turn":4.905593,"scale":1.182168,"seed":5540520},
{"piece":"needles","x":1.10713,"z":-0.2609,"turn":2.35687,"scale":0.997223,"seed":3276547},
{"piece":"needles","x":1.101632,"z":0.020474,"turn":0.101768,"scale":1.105952,"seed":6623172},
{"piece":"needles","x":1.113407,"z":0.238677,"turn":2.133049,"scale":1.123391,"seed":6089547},
{"piece":"needles","x":1.079853,"z":0.525211,"turn":0.631966,"scale":1.053688,"seed":740850},
{"piece":"needles","x":1.051486,"z":0.745894,"turn":3.510507,"scale":1.095197,"seed":2535452},
{"piece":"needles","x":1.141047,"z":1.13496,"turn":4.255479,"scale":1.093148,"seed":1821671},
{"piece":"needles","x":1.027505,"z":1.29863,"turn":1.115908,"scale":1.242476,"seed":1945626},
{"piece":"needles","x":1.0387,"z":1.696425,"turn":3.826704,"scale":1.127792,"seed":8047363},
{"piece":"needles","x":1.10752,"z":1.876033,"turn":3.155583,"scale":1.214657,"seed":8357117},
{"piece":"needles","x":1.050941,"z":2.115087,"turn":3.45874,"scale":1.101622,"seed":8079053},
{"piece":"needles","x":1.169998,"z":2.346558,"turn":0.225889,"scale":1.031759,"seed":4718242},
{"piece":"needles","x":1.017562,"z":2.788598,"turn":0.330253,"scale":0.974223,"seed":2955257},
{"piece":"needles","x":0.996079,"z":2.940357,"turn":1.470537,"scale":0.992973,"seed":3553473},
{"piece":"needles","x":1.00863,"z":3.260711,"turn":0.57839,"scale":1.201907,"seed":4214877},
{"piece":"needles","x":1.034581,"z":3.498304,"turn":0.012535,"scale":1.136256,"seed":8167088},
{"piece":"needles","x":1.081364,"z":3.872722,"turn":4.363382,"scale":1.098,"seed":1239628},
{"piece":"needles","x":1.060403,"z":4.126155,"turn":1.545396,"scale":0.944823,"seed":5445791},
{"piece":"needles","x":1.055335,"z":4.342594,"turn":3.441731,"scale":1.045493,"seed":6277193},
{"piece":"needles","x":1.100047,"z":4.564145,"turn":2.582453,"scale":1.2582,"seed":287821},
{"piece":"needles","x":1.140647,"z":4.819117,"turn":5.145265,"scale":1.006459,"seed":7635555},
{"piece":"needles","x":1.347614,"z":-4.862397,"turn":3.673821,"scale":1.246717,"seed":1463266},
{"piece":"needles","x":1.368208,"z":-4.673275,"turn":0.213998,"scale":0.988827,"seed":1412713},
{"piece":"needles","x":1.27032,"z":-4.314927,"turn":1.1564,"scale":0.961342,"seed":3078602},
{"piece":"needles","x":1.384009,"z":-3.992939,"turn":2.629418,"scale":0.964364,"seed":8943413},
{"piece":"needles","x":1.414102,"z":-3.701404,"turn":2.729812,"scale":1.161861,"seed":2086088},
{"piece":"needles","x":1.442788,"z":-3.572864,"turn":2.945951,"scale":0.911105,"seed":2673578},
{"piece":"needles","x":1.422008,"z":-3.306731,"turn":5.357723,"scale":1.115473,"seed":8862629},
{"piece":"needles","x":1.432419,"z":-2.980671,"turn":3.570216,"scale":0.938411,"seed":8812438},
{"piece":"needles","x":1.342248,"z":-2.651636,"turn":0.403236,"scale":1.115994,"seed":6468121},
{"piece":"needles","x":1.274283,"z":-2.37744,"turn":3.076689,"scale":1.089923,"seed":3343475},
{"piece":"needles","x":1.345724,"z":-2.134442,"turn":0.214146,"scale":0.927671,"seed":3611572},
{"piece":"needles","x":1.414926,"z":-1.95031,"turn":4.019246,"scale":1.036884,"seed":6399678},
{"piece":"needles","x":1.275966,"z":-1.698538,"turn":6.171734,"scale":1.070358,"seed":5889755},
{"piece":"needles","x":1.392149,"z":-1.365288,"turn":1.290305,"scale":1.238627,"seed":6590068},
{"piece":"needles","x":1.430507,"z":-1.052304,"turn":3.778264,"scale":1.047181,"seed":3971943},
{"piece":"needles","x":1.347775,"z":-0.893486,"turn":1.985672,"scale":1.239714,"seed":6087723},
{"piece":"needles","x":1.309063,"z":-0.617733,"turn":5.413156,"scale":1.209818,"seed":4464100},
{"piece":"needles","x":1.286666,"z":-0.337475,"turn":5.8904,"scale":1.24358,"seed":2284465},
{"piece":"needles","x":1.360754,"z":-0.073988,"turn":1.013764,"scale":1.006977,"seed":2446119},
{"piece":"needles","x":1.273986,"z":0.202877,"turn":6.274648,"scale":0.918857,"seed":5562200},
{"piece":"needles","x":1.415527,"z":0.458182,"turn":2.128628,"scale":0.941412,"seed":1290149},
{"piece":"needles","x":1.272698,"z":0.762667,"turn":5.611565,"scale":1.107847,"seed":1040800},
{"piece":"needles","x":1.398865,"z":1.160408,"turn":4.940926,"scale":1.128226,"seed":5479680},
{"piece":"needles","x":1.394637,"z":1.339556,"turn":0.724442,"scale":1.255584,"seed":8552310},
{"piece":"needles","x":1.304197,"z":1.572318,"turn":2.405054,"scale":1.105546,"seed":2366032},
{"piece":"needles","x":1.435083,"z":1.863883,"turn":3.567153,"scale":1.207474,"seed":5509016},
{"piece":"needles","x":1.29035,"z":2.189263,"turn":4.528889,"scale":1.075054,"seed":6662555},
{"piece":"needles","x":1.324089,"z":2.480987,"turn":3.600851,"scale":0.965169,"seed":3677468},
{"piece":"needles","x":1.313196,"z":2.67865,"turn":6.039583,"scale":1.021558,"seed":1879004},
{"piece":"needles","x":1.441823,"z":2.923208,"turn":5.373019,"scale":0.954237,"seed":7885999},
{"piece":"needles","x":1.283274,"z":3.185111,"turn":5.622041,"scale":1.232086,"seed":7277697},
{"piece":"needles","x":1.412712,"z":3.482024,"turn":0.794384,"scale":0.999731,"seed":3704635},
{"piece":"needles","x":1.38076,"z":3.694965,"turn":0.326143,"scale":0.997957,"seed":7187723},
{"piece":"needles","x":1.276041,"z":4.03446,"turn":3.33136,"scale":1.030376,"seed":2243211},
{"piece":"needles","x":1.433253,"z":4.37861,"turn":5.034583,"scale":1.225286,"seed":8671671},
{"piece":"needles","x":1.261961,"z":4.51723,"turn":4.731248,"scale":0.928948,"seed":1204460},
{"piece":"needles","x":1.373739,"z":4.909141,"turn":6.232986,"scale":1.007744,"seed":1885108},
{"piece":"needles","x":1.616657,"z":-4.898102,"turn":0.025856,"scale":0.993176,"seed":7641229},
{"piece":"needles","x":1.554794,"z":-4.574311,"turn":5.364243,"scale":1.186459,"seed":2063473},
{"piece":"needles","x":1.658193,"z":-4.3947,"turn":2.303782,"scale":1.056277,"seed":1575997},
{"piece":"needles","x":1.591192,"z":-4.032233,"turn":5.190254,"scale":1.2362,"seed":571263},
{"piece":"needles","x":1.653473,"z":-3.762395,"turn":5.394929,"scale":1.083806,"seed":2759736},
{"piece":"needles","x":1.55431,"z":-3.505563,"turn":3.644404,"scale":0.947799,"seed":4124343},
{"piece":"needles","x":1.542878,"z":-3.320368,"turn":3.119036,"scale":1.008765,"seed":7464923},
{"piece":"needles","x":1.59518,"z":-2.910136,"turn":1.61424,"scale":1.206996,"seed":1303593},
{"piece":"needles","x":1.572754,"z":-2.684466,"turn":5.767417,"scale":1.103951,"seed":7969604},
{"piece":"needles","x":1.59882,"z":-2.486719,"turn":4.135017,"scale":1.170366,"seed":6043745},
{"piece":"needles","x":1.684847,"z":-2.106838,"turn":0.163737,"scale":1.125605,"seed":5706763},
{"piece":"needles","x":1.557396,"z":-1.938573,"turn":2.94983,"scale":1.245356,"seed":5348269},
{"piece":"needles","x":1.565172,"z":-1.669468,"turn":1.791448,"scale":1.009481,"seed":1042220},
{"piece":"needles","x":1.691662,"z":-1.419672,"turn":3.790174,"scale":1.126484,"seed":6970342},
{"piece":"needles","x":1.662739,"z":-0.994818,"turn":0.59341,"scale":1.010453,"seed":2482324},
{"piece":"needles","x":1.671007,"z":-0.763112,"turn":4.956791,"scale":1.228062,"seed":8492605},
{"piece":"needles","x":1.687392,"z":-0.563803,"turn":4.280436,"scale":1.138439,"seed":4206630},
{"piece":"needles","x":1.547902,"z":-0.251428,"turn":3.478297,"scale":0.940328,"seed":5991381},
{"piece":"needles","x":1.548446,"z":0.004718,"turn":0.306355,"scale":1.235641,"seed":5027214},
{"piece":"needles","x":1.645363,"z":0.183124,"turn":0.304166,"scale":0.978327,"seed":2148052},
{"piece":"needles","x":1.626014,"z":0.632001,"turn":5.299919,"scale":0.924559,"seed":4704263},
{"piece":"needles","x":1.66649,"z":0.764941,"turn":0.710008,"scale":1.16875,"seed":8034077},
{"piece":"needles","x":1.593843,"z":1.101538,"turn":2.33143,"scale":1.189957,"seed":8180792},
{"piece":"needles","x":1.609908,"z":1.380421,"turn":0.019921,"scale":0.955802,"seed":315698},
{"piece":"needles","x":1.547462,"z":1.609354,"turn":5.181226,"scale":1.204133,"seed":8429709},
{"piece":"needles","x":1.618194,"z":1.844201,"turn":1.6668,"scale":1.065301,"seed":8956803},
{"piece":"needles","x":1.673621,"z":2.105783,"turn":2.451672,"scale":0.978356,"seed":8277658},
{"piece":"needles","x":1.633232,"z":2.521717,"turn":4.073182,"scale":1.167152,"seed":15168},
{"piece":"needles","x":1.541411,"z":2.630365,"turn":1.95006,"scale":1.150725,"seed":2845335},
{"piece":"needles","x":1.700226,"z":2.890353,"turn":5.342638,"scale":1.114203,"seed":1839752},
{"piece":"needles","x":1.651934,"z":3.24162,"turn":6.148333,"scale":1.164394,"seed":1071871},
{"piece":"needles","x":1.623564,"z":3.452422,"turn":3.965768,"scale":1.139932,"seed":7561677},
{"piece":"needles","x":1.684362,"z":3.755631,"turn":6.148964,"scale":1.022679,"seed":8109950},
{"piece":"needles","x":1.618648,"z":4.088639,"turn":1.890016,"scale":1.054568,"seed":3965608},
{"piece":"needles","x":1.54745,"z":4.372203,"turn":2.5415,"scale":0.936412,"seed":7888348},
{"piece":"needles","x":1.575221,"z":4.606317,"turn":5.444089,"scale":1.106644,"seed":7202770},
{"piece":"needles","x":1.557094,"z":4.797088,"turn":0.013358,"scale":1.072092,"seed":5153686},
{"piece":"needles","x":1.91681,"z":-4.926835,"turn":4.973998,"scale":1.146741,"seed":7983934},
{"piece":"needles","x":1.870272,"z":-4.646767,"turn":5.885877,"scale":0.919228,"seed":5649008},
{"piece":"needles","x":1.947747,"z":-4.404337,"turn":1.16923,"scale":1.183336,"seed":8971717},
{"piece":"needles","x":1.974189,"z":-4.025473,"turn":0.281667,"scale":1.140537,"seed":8766824},
{"piece":"needles","x":1.904154,"z":-3.797884,"turn":3.998905,"scale":0.93144,"seed":3754992},
{"piece":"needles","x":1.926538,"z":-3.463944,"turn":3.210492,"scale":0.943446,"seed":2177036},
{"piece":"needles","x":1.879966,"z":-3.252638,"turn":4.237129,"scale":0.986252,"seed":8577948},
{"piece":"needles","x":1.862127,"z":-3.019044,"turn":2.505885,"scale":1.128918,"seed":2070866},
{"piece":"needles","x":1.92719,"z":-2.628549,"turn":6.045785,"scale":1.236421,"seed":6238794},
{"piece":"needles","x":1.883932,"z":-2.477997,"turn":2.283142,"scale":1.145835,"seed":7503017},
{"piece":"needles","x":1.8818,"z":-2.242951,"turn":3.662293,"scale":1.11041,"seed":471359},
{"piece":"needles","x":1.908476,"z":-1.948398,"turn":0.183469,"scale":1.160986,"seed":2108005},
{"piece":"needles","x":1.83205,"z":-1.575234,"turn":3.577945,"scale":1.136714,"seed":3894172},
{"piece":"needles","x":1.894407,"z":-1.435178,"turn":2.826295,"scale":1.015833,"seed":2775351},
{"piece":"needles","x":1.980717,"z":-1.050749,"turn":0.938331,"scale":1.174204,"seed":4982908},
{"piece":"needles","x":1.931992,"z":-0.831793,"turn":5.430289,"scale":1.09195,"seed":5989560},
{"piece":"needles","x":1.914936,"z":-0.536274,"turn":3.85621,"scale":1.08852,"seed":3578323},
{"piece":"needles","x":1.918602,"z":-0.308846,"turn":1.450669,"scale":1.134713,"seed":2514754},
{"piece":"needles","x":1.922103,"z":0.08122,"turn":3.38601,"scale":1.157134,"seed":804816},
{"piece":"needles","x":1.972828,"z":0.336195,"turn":2.731581,"scale":0.974818,"seed":3386205},
{"piece":"needles","x":1.81544,"z":0.472868,"turn":0.566435,"scale":1.258176,"seed":947533},
{"piece":"needles","x":1.848578,"z":0.794671,"turn":2.228968,"scale":0.922377,"seed":1811336},
{"piece":"needles","x":1.936795,"z":1.059911,"turn":6.018758,"scale":1.225782,"seed":8380498},
{"piece":"needles","x":1.891751,"z":1.413978,"turn":2.027465,"scale":1.085144,"seed":8597355},
{"piece":"needles","x":1.914924,"z":1.677635,"turn":4.829534,"scale":1.210969,"seed":7011797},
{"piece":"needles","x":1.829257,"z":1.832682,"turn":0.950427,"scale":1.123507,"seed":7405504},
{"piece":"needles","x":1.960343,"z":2.136261,"turn":5.102791,"scale":1.064145,"seed":4093522},
{"piece":"needles","x":1.80346,"z":2.44402,"turn":1.060031,"scale":0.925866,"seed":8680846},
{"piece":"needles","x":1.847162,"z":2.771214,"turn":3.566428,"scale":1.153415,"seed":5678253},
{"piece":"needles","x":1.872776,"z":2.984293,"turn":3.969558,"scale":0.991638,"seed":5018775},
{"piece":"needles","x":1.873857,"z":3.314503,"turn":0.028135,"scale":1.130614,"seed":4778954},
{"piece":"needles","x":1.920971,"z":3.571363,"turn":5.00796,"scale":0.934537,"seed":2539429},
{"piece":"needles","x":1.923508,"z":3.869856,"turn":2.569271,"scale":0.940027,"seed":8534463},
{"piece":"needles","x":1.933934,"z":4.117692,"turn":3.980665,"scale":1.245852,"seed":1717953},
{"piece":"needles","x":1.957507,"z":4.385982,"turn":1.883189,"scale":1.112553,"seed":2827248},
{"piece":"needles","x":1.884907,"z":4.582234,"turn":3.571368,"scale":1.00089,"seed":6736710},
{"piece":"needles","x":1.82475,"z":4.896612,"turn":0.71769,"scale":0.951486,"seed":3348972},
{"piece":"needles","x":2.201958,"z":-4.932636,"turn":0.063789,"scale":1.076548,"seed":6807292},
{"piece":"needles","x":2.111323,"z":-4.553572,"turn":0.280643,"scale":0.99767,"seed":8942949},
{"piece":"needles","x":2.214328,"z":-4.286111,"turn":4.832587,"scale":1.212492,"seed":7386722},
{"piece":"needles","x":2.232782,"z":-4.021391,"turn":4.925357,"scale":1.069997,"seed":8898947},
{"piece":"needles","x":2.08694,"z":-3.851688,"turn":3.573132,"scale":1.206188,"seed":6800870},
{"piece":"needles","x":2.089202,"z":-3.587192,"turn":4.753432,"scale":0.930232,"seed":1776458},
{"piece":"needles","x":2.088654,"z":-3.284386,"turn":5.01754,"scale":1.133656,"seed":7471721},
{"piece":"needles","x":2.221483,"z":-3.051606,"turn":5.73395,"scale":1.077626,"seed":771608},
{"piece":"needles","x":2.212008,"z":-2.642365,"turn":5.71489,"scale":1.24147,"seed":674220},
{"piece":"needles","x":2.136386,"z":-2.345957,"turn":0.665131,"scale":1.213248,"seed":3409485},
{"piece":"needles","x":2.199488,"z":-2.095121,"turn":4.768978,"scale":1.129354,"seed":4751864},
{"piece":"needles","x":2.132031,"z":-1.935797,"turn":0.088359,"scale":1.208528,"seed":960958},
{"piece":"needles","x":2.20624,"z":-1.54,"turn":6.142011,"scale":1.166871,"seed":4788923},
{"piece":"needles","x":2.071285,"z":-1.372834,"turn":3.837885,"scale":1.237763,"seed":1272085},
{"piece":"needles","x":2.205191,"z":-1.151276,"turn":4.364139,"scale":1.103576,"seed":397773},
{"piece":"needles","x":2.115178,"z":-0.890622,"turn":2.58242,"scale":0.98569,"seed":3798527},
{"piece":"needles","x":2.161971,"z":-0.553336,"turn":2.665931,"scale":1.014569,"seed":4481585},
{"piece":"needles","x":2.153404,"z":-0.239081,"turn":3.23443,"scale":0.988834,"seed":2761869},
{"piece":"needles","x":2.191032,"z":-0.041759,"turn":0.173583,"scale":1.242176,"seed":1462774},
{"piece":"needles","x":2.208808,"z":0.18435,"turn":1.980473,"scale":1.202848,"seed":8535116},
{"piece":"needles","x":2.175063,"z":0.602654,"turn":0.870055,"scale":0.951099,"seed":8976467},
{"piece":"needles","x":2.131636,"z":0.835503,"turn":1.81994,"scale":1.05584,"seed":1229505},
{"piece":"needles","x":2.218551,"z":1.0152,"turn":5.890224,"scale":1.237244,"seed":1028860},
{"piece":"needles","x":2.182633,"z":1.391987,"turn":0.29118,"scale":1.004034,"seed":2551076},
{"piece":"needles","x":2.147811,"z":1.62381,"turn":6.023534,"scale":1.008308,"seed":1160962},
{"piece":"needles","x":2.071508,"z":1.850955,"turn":4.699356,"scale":1.228611,"seed":7295134},
{"piece":"needles","x":2.135444,"z":2.128435,"turn":5.938717,"scale":1.197581,"seed":4526342},
{"piece":"needles","x":2.099642,"z":2.399037,"turn":0.004623,"scale":1.219799,"seed":4310653},
{"piece":"needles","x":2.104585,"z":2.723952,"turn":5.902557,"scale":1.25651,"seed":7471733},
{"piece":"needles","x":2.214445,"z":2.882892,"turn":3.453571,"scale":1.183781,"seed":7552568},
{"piece":"needles","x":2.230396,"z":3.160794,"turn":5.027311,"scale":1.203036,"seed":3628672},
{"piece":"needles","x":2.082435,"z":3.471552,"turn":3.036701,"scale":1.093115,"seed":8106804},
{"piece":"needles","x":2.11397,"z":3.828052,"turn":1.726652,"scale":1.155338,"seed":2234509},
{"piece":"needles","x":2.166404,"z":3.967686,"turn":5.761083,"scale":1.017235,"seed":4616315},
{"piece":"needles","x":2.138046,"z":4.324574,"turn":2.272669,"scale":1.242598,"seed":5665160},
{"piece":"needles","x":2.21679,"z":4.656941,"turn":2.395976,"scale":0.965297,"seed":1900213},
{"piece":"needles","x":2.211933,"z":4.804354,"turn":3.36854,"scale":1.052283,"seed":4410108},
{"piece":"needles","x":2.503787,"z":-4.919245,"turn":3.480776,"scale":0.957349,"seed":378468},
{"piece":"needles","x":2.451189,"z":-4.585501,"turn":1.81175,"scale":1.133511,"seed":8693482},
{"piece":"needles","x":2.387273,"z":-4.321292,"turn":2.823179,"scale":1.005587,"seed":7778144},
{"piece":"needles","x":2.512863,"z":-4.108437,"turn":0.386666,"scale":1.114014,"seed":7491335},
{"piece":"needles","x":2.378217,"z":-3.771564,"turn":6.20624,"scale":1.214332,"seed":8726051},
{"piece":"needles","x":2.41195,"z":-3.523858,"turn":1.180986,"scale":0.977539,"seed":8111261},
{"piece":"needles","x":2.479062,"z":-3.322681,"turn":2.69178,"scale":0.98834,"seed":2829582},
{"piece":"needles","x":2.352898,"z":-2.925199,"turn":3.328211,"scale":1.151405,"seed":5500286},
{"piece":"needles","x":2.497194,"z":-2.732834,"turn":2.20036,"scale":1.136893,"seed":6938471},
{"piece":"needles","x":2.461395,"z":-2.390018,"turn":2.293376,"scale":0.926961,"seed":5784343},
{"piece":"needles","x":2.44611,"z":-2.12884,"turn":3.134165,"scale":1.087658,"seed":7529814},
{"piece":"needles","x":2.407164,"z":-1.907954,"turn":5.240644,"scale":1.259023,"seed":3654219},
{"piece":"needles","x":2.355774,"z":-1.581055,"turn":4.547508,"scale":1.002844,"seed":7627956},
{"piece":"needles","x":2.361224,"z":-1.381286,"turn":4.467417,"scale":0.973753,"seed":399264},
{"piece":"needles","x":2.503545,"z":-1.013954,"turn":3.594389,"scale":1.214264,"seed":8557482},
{"piece":"needles","x":2.507507,"z":-0.891608,"turn":3.339681,"scale":1.216385,"seed":8209050},
{"piece":"needles","x":2.423162,"z":-0.489387,"turn":1.41561,"scale":1.243053,"seed":8635670},
{"piece":"needles","x":2.370987,"z":-0.224228,"turn":1.903639,"scale":1.182135,"seed":8804219},
{"piece":"needles","x":2.491205,"z":-0.021205,"turn":1.74336,"scale":0.922857,"seed":3390391},
{"piece":"needles","x":2.448255,"z":0.344989,"turn":0.880988,"scale":1.038944,"seed":844580},
{"piece":"needles","x":2.476351,"z":0.502182,"turn":3.536184,"scale":0.987166,"seed":6436358},
{"piece":"needles","x":2.466561,"z":0.891229,"turn":4.929085,"scale":1.073442,"seed":2359576},
{"piece":"needles","x":2.35964,"z":1.012923,"turn":5.192107,"scale":1.07226,"seed":326591},
{"piece":"needles","x":2.406916,"z":1.38966,"turn":2.306783,"scale":1.213457,"seed":5100561},
{"piece":"needles","x":2.516821,"z":1.632144,"turn":3.137421,"scale":1.022677,"seed":48782},
{"piece":"needles","x":2.393883,"z":1.93803,"turn":4.886125,"scale":0.972349,"seed":6065371},
{"piece":"needles","x":2.46077,"z":2.109294,"turn":4.987899,"scale":1.108477,"seed":8213203},
{"piece":"needles","x":2.454125,"z":2.399696,"turn":5.804182,"scale":1.067605,"seed":2843598},
{"piece":"needles","x":2.513243,"z":2.698302,"turn":5.986298,"scale":1.216596,"seed":1086986},
{"piece":"needles","x":2.404007,"z":2.972903,"turn":1.794285,"scale":1.078471,"seed":3121648},
{"piece":"needles","x":2.487259,"z":3.262642,"turn":4.339858,"scale":0.998151,"seed":61676},
{"piece":"needles","x":2.472051,"z":3.534204,"turn":2.286355,"scale":1.233024,"seed":8555292},
{"piece":"needles","x":2.473684,"z":3.711323,"turn":0.267492,"scale":1.021235,"seed":325330},
{"piece":"needles","x":2.34777,"z":4.109028,"turn":3.336157,"scale":0.943711,"seed":6156929},
{"piece":"needles","x":2.469884,"z":4.255413,"turn":5.581062,"scale":0.954117,"seed":6442632},
{"piece":"needles","x":2.39922,"z":4.618565,"turn":3.104823,"scale":1.080549,"seed":3277488},
{"piece":"needles","x":2.520074,"z":4.778676,"turn":2.148012,"scale":0.928948,"seed":5478608},
{"piece":"needles","x":2.662004,"z":-4.840567,"turn":2.994075,"scale":0.991344,"seed":3673814},
{"piece":"needles","x":2.726397,"z":-4.542875,"turn":6.147611,"scale":1.002856,"seed":427506},
{"piece":"needles","x":2.644926,"z":-4.295702,"turn":5.970364,"scale":1.120473,"seed":1177363},
{"piece":"needles","x":2.742261,"z":-4.072817,"turn":4.734689,"scale":0.925708,"seed":2375447},
{"piece":"needles","x":2.728837,"z":-3.726164,"turn":3.816441,"scale":0.919549,"seed":8893071},
{"piece":"needles","x":2.653498,"z":-3.447594,"turn":1.015327,"scale":1.130203,"seed":321809},
{"piece":"needles","x":2.732685,"z":-3.330789,"turn":1.163858,"scale":1.087338,"seed":3988046},
{"piece":"needles","x":2.746643,"z":-2.897093,"turn":2.581703,"scale":1.164696,"seed":6879847},
{"piece":"needles","x":2.666306,"z":-2.717514,"turn":3.045383,"scale":0.935222,"seed":8240041},
{"piece":"needles","x":2.645677,"z":-2.394419,"turn":0.9713,"scale":1.019118,"seed":1973080},
{"piece":"needles","x":2.626685,"z":-2.130673,"turn":6.257994,"scale":1.249323,"seed":970409},
{"piece":"needles","x":2.670262,"z":-1.980538,"turn":4.318069,"scale":0.957868,"seed":7601155},
{"piece":"needles","x":2.716156,"z":-1.589389,"turn":5.478938,"scale":1.193519,"seed":6269742},
{"piece":"needles","x":2.661152,"z":-1.308668,"turn":3.611255,"scale":0.990271,"seed":7928565},
{"piece":"needles","x":2.712297,"z":-1.117661,"turn":1.033201,"scale":0.931996,"seed":1904788},
{"piece":"needles","x":2.722298,"z":-0.88734,"turn":1.86124,"scale":1.065625,"seed":6875960},
{"piece":"needles","x":2.757786,"z":-0.492321,"turn":3.183972,"scale":1.241823,"seed":7015703},
{"piece":"needles","x":2.684117,"z":-0.303936,"turn":6.17711,"scale":0.985151,"seed":3044498},
{"piece":"needles","x":2.63102,"z":-0.036998,"turn":3.594432,"scale":1.072242,"seed":4072173},
{"piece":"needles","x":2.731325,"z":0.320346,"turn":5.870569,"scale":1.044618,"seed":6082671},
{"piece":"needles","x":2.748233,"z":0.537222,"turn":5.97373,"scale":0.947853,"seed":7635199},
{"piece":"needles","x":2.615481,"z":0.819506,"turn":0.988059,"scale":0.932617,"seed":3390865},
{"piece":"needles","x":2.729768,"z":1.101776,"turn":1.453374,"scale":0.96514,"seed":4282351},
{"piece":"needles","x":2.791834,"z":1.260992,"turn":5.275506,"scale":1.177223,"seed":2347804},
{"piece":"needles","x":2.634183,"z":1.583398,"turn":3.409409,"scale":0.9347,"seed":532445},
{"piece":"needles","x":2.619659,"z":1.904997,"turn":5.290211,"scale":1.229273,"seed":5484368},
{"piece":"needles","x":2.768292,"z":2.082941,"turn":1.210357,"scale":0.983369,"seed":3218476},
{"piece":"needles","x":2.726734,"z":2.369838,"turn":1.929345,"scale":1.017921,"seed":5855928},
{"piece":"needles","x":2.704678,"z":2.627477,"turn":4.632077,"scale":1.059221,"seed":725911},
{"piece":"needles","x":2.681354,"z":3.045309,"turn":4.217047,"scale":1.098201,"seed":3238328},
{"piece":"needles","x":2.670132,"z":3.193393,"turn":1.239966,"scale":1.203403,"seed":4584047},
{"piece":"needles","x":2.646313,"z":3.441956,"turn":0.096363,"scale":1.0892,"seed":1314942},
{"piece":"needles","x":2.776269,"z":3.776896,"turn":1.695415,"scale":1.105651,"seed":7018255},
{"piece":"needles","x":2.628115,"z":4.142777,"turn":4.164735,"scale":1.001589,"seed":1569388},
{"piece":"needles","x":2.645006,"z":4.338714,"turn":0.66123,"scale":1.252967,"seed":5865933},
{"piece":"needles","x":2.766471,"z":4.651552,"turn":4.635077,"scale":0.980904,"seed":2780941},
{"piece":"needles","x":2.781049,"z":4.886135,"turn":0.903009,"scale":1.118325,"seed":6926974},
{"piece":"needles","x":3.016273,"z":-4.779063,"turn":0.744866,"scale":1.23036,"seed":8088184},
{"piece":"needles","x":2.942356,"z":-4.556812,"turn":0.148941,"scale":1.137018,"seed":8582331},
{"piece":"needles","x":2.955992,"z":-4.325037,"turn":2.711675,"scale":1.226074,"seed":3709363},
{"piece":"needles","x":2.970142,"z":-4.132734,"turn":4.371348,"scale":1.11372,"seed":8424418},
{"piece":"needles","x":2.907355,"z":-3.84905,"turn":5.056896,"scale":1.077648,"seed":2243354},
{"piece":"needles","x":2.96112,"z":-3.547062,"turn":0.107023,"scale":1.263328,"seed":6211954},
{"piece":"needles","x":2.897594,"z":-3.260974,"turn":5.109622,"scale":1.164432,"seed":776010},
{"piece":"needles","x":3.01316,"z":-2.907094,"turn":1.600222,"scale":0.993441,"seed":2340116},
{"piece":"needles","x":2.905972,"z":-2.642997,"turn":4.702824,"scale":1.117805,"seed":476858},
{"piece":"needles","x":2.974663,"z":-2.461764,"turn":4.169901,"scale":1.052226,"seed":8683814},
{"piece":"needles","x":2.988091,"z":-2.185328,"turn":2.734204,"scale":1.006889,"seed":6659798},
{"piece":"needles","x":3.038222,"z":-1.940102,"turn":4.887116,"scale":0.964572,"seed":189384},
{"piece":"needles","x":2.981371,"z":-1.641046,"turn":3.259127,"scale":1.039946,"seed":5924557},
{"piece":"needles","x":3.020621,"z":-1.396087,"turn":2.124951,"scale":1.154321,"seed":5872745},
{"piece":"needles","x":2.926182,"z":-1.16418,"turn":2.688327,"scale":1.255113,"seed":4934210},
{"piece":"needles","x":2.920081,"z":-0.849401,"turn":0.464953,"scale":1.241287,"seed":8726440},
{"piece":"needles","x":2.946849,"z":-0.482286,"turn":2.632154,"scale":0.960652,"seed":7554954},
{"piece":"needles","x":2.906243,"z":-0.264173,"turn":3.554398,"scale":1.102839,"seed":408761},
{"piece":"needles","x":2.987869,"z":-0.015564,"turn":1.254626,"scale":1.155294,"seed":1706791},
{"piece":"needles","x":3.053843,"z":0.301303,"turn":5.34687,"scale":1.066245,"seed":3032566},
{"piece":"needles","x":2.941987,"z":0.505491,"turn":3.413975,"scale":1.148478,"seed":7229191},
{"piece":"needles","x":2.883339,"z":0.865593,"turn":5.698369,"scale":1.112208,"seed":7959528},
{"piece":"needles","x":2.933112,"z":0.997199,"turn":5.047809,"scale":1.138788,"seed":1691195},
{"piece":"needles","x":3.052746,"z":1.324911,"turn":3.195153,"scale":1.045401,"seed":6770126},
{"piece":"needles","x":2.984388,"z":1.68121,"turn":5.736086,"scale":1.187106,"seed":2534027},
{"piece":"needles","x":2.984375,"z":1.898566,"turn":2.199016,"scale":0.961423,"seed":4353729},
{"piece":"needles","x":2.962992,"z":2.24608,"turn":1.405691,"scale":1.039887,"seed":8913871},
{"piece":"needles","x":2.899212,"z":2.379004,"turn":2.858762,"scale":1.144504,"seed":6216508},
{"piece":"needles","x":2.974988,"z":2.725331,"turn":3.075038,"scale":1.122574,"seed":647449},
{"piece":"needles","x":2.881966,"z":3.00041,"turn":2.51644,"scale":1.21176,"seed":6251856},
{"piece":"needles","x":3.036796,"z":3.224727,"turn":5.349379,"scale":0.985654,"seed":6168901},
{"piece":"needles","x":2.901814,"z":3.585556,"turn":4.012722,"scale":0.940497,"seed":7703737},
{"piece":"needles","x":2.998091,"z":3.727945,"turn":1.744512,"scale":1.239373,"seed":4054804},
{"piece":"needles","x":3.013625,"z":4.110749,"turn":5.992793,"scale":1.17217,"seed":8317522},
{"piece":"needles","x":2.962542,"z":4.334805,"turn":0.269805,"scale":1.049383,"seed":3109781},
{"piece":"needles","x":3.061155,"z":4.502722,"turn":0.370434,"scale":1.256283,"seed":2393526},
{"piece":"needles","x":2.987991,"z":4.840336,"turn":3.986022,"scale":1.254025,"seed":7040286},
{"piece":"needles","x":3.255498,"z":-4.785086,"turn":4.881208,"scale":0.962101,"seed":4271001},
{"piece":"needles","x":3.230021,"z":-4.583253,"turn":0.517666,"scale":1.091041,"seed":7133544},
{"piece":"needles","x":3.270987,"z":-4.257934,"turn":4.756023,"scale":1.196898,"seed":2121699},
{"piece":"needles","x":3.164462,"z":-4.051046,"turn":2.604209,"scale":1.215054,"seed":7439231},
{"piece":"needles","x":3.320775,"z":-3.733756,"turn":3.153048,"scale":1.173109,"seed":5566098},
{"piece":"needles","x":3.261682,"z":-3.510114,"turn":4.819542,"scale":1.026825,"seed":6704855},
{"piece":"needles","x":3.317259,"z":-3.198733,"turn":2.905468,"scale":1.107318,"seed":8911004},
{"piece":"needles","x":3.180232,"z":-2.98563,"turn":0.327168,"scale":1.15228,"seed":7879872},
{"piece":"needles","x":3.319609,"z":-2.689382,"turn":0.679388,"scale":1.071236,"seed":1910193},
{"piece":"needles","x":3.277093,"z":-2.467002,"turn":0.006945,"scale":1.24246,"seed":1261165},
{"piece":"needles","x":3.204519,"z":-2.231146,"turn":4.601052,"scale":1.060023,"seed":6872574},
{"piece":"needles","x":3.327375,"z":-1.899246,"turn":0.780653,"scale":1.002536,"seed":2988312},
{"piece":"needles","x":3.239353,"z":-1.693795,"turn":2.233696,"scale":1.119983,"seed":5264662},
{"piece":"needles","x":3.333912,"z":-1.392195,"turn":0.095524,"scale":1.088096,"seed":8140475},
{"piece":"needles","x":3.30399,"z":-1.151967,"turn":1.757309,"scale":1.030572,"seed":5386191},
{"piece":"needles","x":3.152044,"z":-0.747068,"turn":4.439708,"scale":0.992415,"seed":1963085},
{"piece":"needles","x":3.16206,"z":-0.515368,"turn":3.408258,"scale":1.063082,"seed":4475214},
{"piece":"needles","x":3.279386,"z":-0.285203,"turn":5.074456,"scale":1.260462,"seed":5155885},
{"piece":"needles","x":3.279846,"z":-0.081461,"turn":2.567236,"scale":1.24896,"seed":847376},
{"piece":"needles","x":3.259305,"z":0.220673,"turn":1.499344,"scale":0.990307,"seed":3328652},
{"piece":"needles","x":3.243943,"z":0.591785,"turn":4.349834,"scale":1.249293,"seed":5430380},
{"piece":"needles","x":3.165762,"z":0.81022,"turn":5.647846,"scale":1.235796,"seed":1604739},
{"piece":"needles","x":3.253126,"z":1.064465,"turn":1.797311,"scale":1.127324,"seed":5314500},
{"piece":"needles","x":3.330682,"z":1.26658,"turn":6.250333,"scale":1.026691,"seed":3570903},
{"piece":"needles","x":3.269308,"z":1.610439,"turn":1.360025,"scale":1.195216,"seed":7450401},
{"piece":"needles","x":3.196651,"z":1.81416,"turn":4.744024,"scale":0.971953,"seed":3809107},
{"piece":"needles","x":3.169442,"z":2.07698,"turn":0.197193,"scale":1.102246,"seed":6236730},
{"piece":"needles","x":3.226452,"z":2.465915,"turn":6.135213,"scale":1.219853,"seed":7061191},
{"piece":"needles","x":3.278065,"z":2.746923,"turn":2.373872,"scale":1.000661,"seed":3291658},
{"piece":"needles","x":3.19959,"z":2.957634,"turn":1.330311,"scale":1.186366,"seed":497087},
{"piece":"needles","x":3.241615,"z":3.314826,"turn":5.17255,"scale":1.133114,"seed":1893631},
{"piece":"needles","x":3.328001,"z":3.539267,"turn":2.968119,"scale":0.988312,"seed":4890266},
{"piece":"needles","x":3.318476,"z":3.77924,"turn":1.723604,"scale":1.027225,"seed":924061},
{"piece":"needles","x":3.244222,"z":3.967517,"turn":2.149659,"scale":0.928184,"seed":6527319},
{"piece":"needles","x":3.162955,"z":4.328207,"turn":2.257683,"scale":1.080806,"seed":8677093},
{"piece":"needles","x":3.245238,"z":4.607058,"turn":1.989704,"scale":0.95756,"seed":2813645},
{"piece":"needles","x":3.329962,"z":4.7947,"turn":1.357247,"scale":1.016959,"seed":7631666},
{"piece":"needles","x":3.522322,"z":-4.889015,"turn":3.694174,"scale":1.161792,"seed":3208025},
{"piece":"needles","x":3.51201,"z":-4.590257,"turn":4.224952,"scale":1.16161,"seed":8302815},
{"piece":"needles","x":3.587635,"z":-4.402155,"turn":4.39546,"scale":0.955068,"seed":4600555},
{"piece":"needles","x":3.572668,"z":-4.084186,"turn":2.113086,"scale":1.006704,"seed":3713078},
{"piece":"needles","x":3.522382,"z":-3.742817,"turn":4.220824,"scale":1.196076,"seed":7337234},
{"piece":"needles","x":3.53527,"z":-3.438718,"turn":2.584829,"scale":1.186922,"seed":4907775},
{"piece":"needles","x":3.604258,"z":-3.173101,"turn":0.152697,"scale":1.266129,"seed":7221079},
{"piece":"needles","x":3.579206,"z":-2.973436,"turn":4.794728,"scale":1.028298,"seed":5464854},
{"piece":"needles","x":3.471672,"z":-2.778753,"turn":4.565552,"scale":1.021025,"seed":2747554},
{"piece":"needles","x":3.485518,"z":-2.505247,"turn":1.447348,"scale":1.231722,"seed":7242325},
{"piece":"needles","x":3.598751,"z":-2.144612,"turn":1.492675,"scale":1.052148,"seed":6620004},
{"piece":"needles","x":3.495084,"z":-1.928766,"turn":1.193763,"scale":1.214115,"seed":4156764},
{"piece":"needles","x":3.55823,"z":-1.531832,"turn":0.038624,"scale":1.243131,"seed":1171464},
{"piece":"needles","x":3.426342,"z":-1.407051,"turn":0.867319,"scale":0.985024,"seed":4950735},
{"piece":"needles","x":3.583644,"z":-1.069183,"turn":4.36027,"scale":0.946163,"seed":7770761},
{"piece":"needles","x":3.583316,"z":-0.75503,"turn":1.516497,"scale":1.004128,"seed":1064663},
{"piece":"needles","x":3.458946,"z":-0.511712,"turn":0.570508,"scale":0.999412,"seed":2136048},
{"piece":"needles","x":3.599968,"z":-0.182482,"turn":2.292598,"scale":1.210786,"seed":3685015},
{"piece":"needles","x":3.504166,"z":-0.053389,"turn":1.029067,"scale":1.249068,"seed":4214764},
{"piece":"needles","x":3.604279,"z":0.315106,"turn":5.903111,"scale":0.912084,"seed":1665055},
{"piece":"needles","x":3.558449,"z":0.59074,"turn":2.907584,"scale":0.92601,"seed":6963597},
{"piece":"needles","x":3.469159,"z":0.773167,"turn":4.994751,"scale":1.029658,"seed":8709090},
{"piece":"needles","x":3.43727,"z":1.047888,"turn":1.754046,"scale":1.126627,"seed":4048197},
{"piece":"needles","x":3.506157,"z":1.306625,"turn":3.274015,"scale":1.210943,"seed":7626737},
{"piece":"needles","x":3.515256,"z":1.654912,"turn":0.638093,"scale":1.188113,"seed":7855398},
{"piece":"needles","x":3.57101,"z":1.920864,"turn":4.859679,"scale":1.222069,"seed":5519357},
{"piece":"needles","x":3.448558,"z":2.253761,"turn":1.365144,"scale":1.136994,"seed":2199373},
{"piece":"needles","x":3.562009,"z":2.385607,"turn":4.173891,"scale":0.965451,"seed":1546580},
{"piece":"needles","x":3.578731,"z":2.72928,"turn":2.192047,"scale":0.940346,"seed":6206585},
{"piece":"needles","x":3.591687,"z":2.927067,"turn":6.063155,"scale":1.113401,"seed":209648},
{"piece":"needles","x":3.462644,"z":3.322736,"turn":3.695606,"scale":1.084338,"seed":6272569},
{"piece":"needles","x":3.58022,"z":3.603137,"turn":5.772484,"scale":0.984116,"seed":4598456},
{"piece":"needles","x":3.564497,"z":3.728759,"turn":3.653581,"scale":1.141061,"seed":4365642},
{"piece":"needles","x":3.438775,"z":4.054877,"turn":5.590912,"scale":0.975297,"seed":4746800},
{"piece":"needles","x":3.586864,"z":4.283494,"turn":5.33607,"scale":1.224109,"seed":6299466},
{"piece":"needles","x":3.426005,"z":4.683447,"turn":3.670153,"scale":1.13116,"seed":2393471},
{"piece":"needles","x":3.533038,"z":4.899155,"turn":1.939767,"scale":1.260805,"seed":8465438},
{"piece":"needles","x":3.759137,"z":-4.831382,"turn":5.264618,"scale":1.23368,"seed":6263311},
{"piece":"needles","x":3.706685,"z":-4.534467,"turn":4.210266,"scale":0.94309,"seed":3231980},
{"piece":"needles","x":3.824,"z":-4.31451,"turn":5.477802,"scale":0.961436,"seed":4491897},
{"piece":"needles","x":3.826448,"z":-4.105857,"turn":2.434768,"scale":1.113754,"seed":7442758},
{"piece":"needles","x":3.740832,"z":-3.749007,"turn":5.829967,"scale":0.984064,"seed":5901242},
{"piece":"needles","x":3.696098,"z":-3.595182,"turn":3.57401,"scale":1.255223,"seed":2773550},
{"piece":"needles","x":3.778943,"z":-3.213042,"turn":4.670851,"scale":1.267857,"seed":3008963},
{"piece":"needles","x":3.842903,"z":-3.028612,"turn":5.479275,"scale":1.154619,"seed":878446},
{"piece":"needles","x":3.712868,"z":-2.67246,"turn":2.426601,"scale":1.060377,"seed":1297427},
{"piece":"needles","x":3.70121,"z":-2.507496,"turn":4.168152,"scale":1.116436,"seed":6430728},
{"piece":"needles","x":3.809747,"z":-2.082729,"turn":1.468594,"scale":1.101287,"seed":2480373},
{"piece":"needles","x":3.728873,"z":-1.870665,"turn":3.596405,"scale":1.224962,"seed":6699650},
{"piece":"needles","x":3.832615,"z":-1.595796,"turn":3.409316,"scale":1.029821,"seed":7268445},
{"piece":"needles","x":3.857901,"z":-1.346848,"turn":6.150822,"scale":1.200386,"seed":3124187},
{"piece":"needles","x":3.717602,"z":-1.126445,"turn":4.117296,"scale":0.947191,"seed":7308515},
{"piece":"needles","x":3.870675,"z":-0.827811,"turn":3.659827,"scale":1.12312,"seed":162653},
{"piece":"needles","x":3.753898,"z":-0.485037,"turn":0.789333,"scale":1.136497,"seed":1315616},
{"piece":"needles","x":3.755049,"z":-0.223971,"turn":0.42809,"scale":1.019469,"seed":1469936},
{"piece":"needles","x":3.843349,"z":0.047643,"turn":3.552337,"scale":0.923623,"seed":6488072},
{"piece":"needles","x":3.759285,"z":0.217786,"turn":0.928221,"scale":1.269675,"seed":8884082},
{"piece":"needles","x":3.779539,"z":0.556189,"turn":3.787269,"scale":1.231093,"seed":1170898},
{"piece":"needles","x":3.746461,"z":0.762092,"turn":4.908057,"scale":0.930712,"seed":6258147},
{"piece":"needles","x":3.807794,"z":1.073761,"turn":5.810825,"scale":0.913717,"seed":2313056},
{"piece":"needles","x":3.699341,"z":1.40406,"turn":5.739616,"scale":0.962612,"seed":109447},
{"piece":"needles","x":3.791397,"z":1.536929,"turn":3.973563,"scale":1.110241,"seed":4430739},
{"piece":"needles","x":3.6942,"z":1.983266,"turn":0.790791,"scale":1.083237,"seed":6999413},
{"piece":"needles","x":3.772909,"z":2.14718,"turn":4.913251,"scale":0.992041,"seed":3089441},
{"piece":"needles","x":3.722589,"z":2.517326,"turn":1.767614,"scale":1.159121,"seed":3512446},
{"piece":"needles","x":3.808472,"z":2.777139,"turn":2.364023,"scale":1.005677,"seed":285168},
{"piece":"needles","x":3.732715,"z":3.013395,"turn":1.457208,"scale":1.266693,"seed":7711526},
{"piece":"needles","x":3.759384,"z":3.236845,"turn":0.603675,"scale":1.250006,"seed":2214994},
{"piece":"needles","x":3.76482,"z":3.558448,"turn":0.037512,"scale":1.229128,"seed":2949644},
{"piece":"needles","x":3.79837,"z":3.696606,"turn":0.575012,"scale":0.917527,"seed":1707821},
{"piece":"needles","x":3.771134,"z":4.051203,"turn":1.744919,"scale":1.258211,"seed":8983641},
{"piece":"needles","x":3.762456,"z":4.302066,"turn":5.846858,"scale":1.261059,"seed":3630945},
{"piece":"needles","x":3.843178,"z":4.667069,"turn":0.014656,"scale":1.074353,"seed":4281367},
{"piece":"needles","x":3.751466,"z":4.79364,"turn":6.013792,"scale":1.108677,"seed":5454742},
{"piece":"needles","x":4.045426,"z":-4.849776,"turn":5.571697,"scale":1.068194,"seed":6180749},
{"piece":"needles","x":4.106988,"z":-4.645944,"turn":5.118712,"scale":1.027458,"seed":1750925},
{"piece":"needles","x":4.097051,"z":-4.407589,"turn":3.633642,"scale":1.041932,"seed":8575821},
{"piece":"needles","x":3.977367,"z":-4.005603,"turn":1.11855,"scale":1.087847,"seed":8146768},
{"piece":"needles","x":4.106572,"z":-3.77013,"turn":6.026108,"scale":1.216301,"seed":997876},
{"piece":"needles","x":4.078728,"z":-3.586157,"turn":3.592822,"scale":1.103557,"seed":4964734},
{"piece":"needles","x":4.036085,"z":-3.218128,"turn":1.021481,"scale":0.9169,"seed":4941522},
{"piece":"needles","x":3.991511,"z":-2.88358,"turn":2.195885,"scale":1.082068,"seed":5843575},
{"piece":"needles","x":3.981799,"z":-2.726873,"turn":4.526763,"scale":0.963137,"seed":3684131},
{"piece":"needles","x":4.09808,"z":-2.439583,"turn":4.082941,"scale":0.927638,"seed":6684390},
{"piece":"needles","x":4.075975,"z":-2.222844,"turn":4.540038,"scale":1.00979,"seed":4376337},
{"piece":"needles","x":4.051461,"z":-1.959209,"turn":3.052494,"scale":0.933065,"seed":3792554},
{"piece":"needles","x":4.115618,"z":-1.643985,"turn":2.331844,"scale":0.934961,"seed":7274057},
{"piece":"needles","x":4.145114,"z":-1.331049,"turn":4.822678,"scale":1.040704,"seed":7634005},
{"piece":"needles","x":4.120256,"z":-1.129319,"turn":4.846989,"scale":1.198502,"seed":777290},
{"piece":"needles","x":3.977693,"z":-0.891079,"turn":3.669535,"scale":0.95566,"seed":1929335},
{"piece":"needles","x":4.001483,"z":-0.458806,"turn":4.3413,"scale":1.075507,"seed":6087376},
{"piece":"needles","x":4.023217,"z":-0.356454,"turn":1.043112,"scale":1.043165,"seed":1560380},
{"piece":"needles","x":3.985186,"z":-0.047456,"turn":0.359864,"scale":1.059956,"seed":5005382},
{"piece":"needles","x":4.040622,"z":0.218845,"turn":5.246044,"scale":1.185389,"seed":2352592},
{"piece":"needles","x":4.0265,"z":0.580836,"turn":1.22297,"scale":1.233039,"seed":5586178},
{"piece":"needles","x":4.001344,"z":0.832735,"turn":0.66688,"scale":1.049867,"seed":2125904},
{"piece":"needles","x":4.056584,"z":1.044406,"turn":2.939468,"scale":1.249896,"seed":4171250},
{"piece":"needles","x":4.018295,"z":1.323102,"turn":5.084875,"scale":1.110863,"seed":1266017},
{"piece":"needles","x":3.996487,"z":1.562538,"turn":4.495072,"scale":1.006979,"seed":6347111},
{"piece":"needles","x":3.969573,"z":1.864468,"turn":1.711529,"scale":0.975724,"seed":8111425},
{"piece":"needles","x":3.974595,"z":2.189298,"turn":1.857594,"scale":1.169554,"seed":5209373},
{"piece":"needles","x":4.074687,"z":2.521797,"turn":3.264749,"scale":1.210441,"seed":5475643},
{"piece":"needles","x":4.105456,"z":2.663143,"turn":2.880181,"scale":1.206004,"seed":4272189},
{"piece":"needles","x":3.963027,"z":3.030175,"turn":3.042622,"scale":1.26092,"seed":6716581},
{"piece":"needles","x":3.99161,"z":3.31291,"turn":1.028293,"scale":0.915749,"seed":2801178},
{"piece":"needles","x":4.047141,"z":3.434115,"turn":2.999762,"scale":0.917152,"seed":1351339},
{"piece":"needles","x":4.062276,"z":3.7082,"turn":2.549427,"scale":1.172213,"seed":607340},
{"piece":"needles","x":4.020736,"z":3.991932,"turn":5.054716,"scale":1.136244,"seed":5379824},
{"piece":"needles","x":3.997078,"z":4.338333,"turn":3.847,"scale":1.065306,"seed":6578942},
{"piece":"needles","x":4.122622,"z":4.566131,"turn":5.046781,"scale":1.112897,"seed":3276421},
{"piece":"needles","x":4.100953,"z":4.942826,"turn":3.771345,"scale":1.006588,"seed":7033134},
{"piece":"needles","x":4.393695,"z":-4.93757,"turn":1.031425,"scale":1.108728,"seed":6960135},
{"piece":"needles","x":4.367369,"z":-4.629171,"turn":4.818739,"scale":1.252872,"seed":5303413},
{"piece":"needles","x":4.29444,"z":-4.271086,"turn":5.339421,"scale":1.153885,"seed":4774491},
{"piece":"needles","x":4.381543,"z":-4.058094,"turn":0.069365,"scale":0.930584,"seed":6516955},
{"piece":"needles","x":4.398617,"z":-3.70187,"turn":2.770991,"scale":1.113611,"seed":1983750},
{"piece":"needles","x":4.31059,"z":-3.541071,"turn":0.79136,"scale":1.267163,"seed":7214866},
{"piece":"needles","x":4.358112,"z":-3.2122,"turn":3.221995,"scale":1.091706,"seed":1131835},
{"piece":"needles","x":4.413467,"z":-3.012511,"turn":2.940913,"scale":1.021293,"seed":5049672},
{"piece":"needles","x":4.273187,"z":-2.665688,"turn":4.4876,"scale":1.014156,"seed":7980800},
{"piece":"needles","x":4.247496,"z":-2.507328,"turn":4.419315,"scale":1.076075,"seed":4566435},
{"piece":"needles","x":4.278139,"z":-2.084609,"turn":0.323958,"scale":1.204204,"seed":5411996},
{"piece":"needles","x":4.387107,"z":-1.866774,"turn":5.874061,"scale":1.068812,"seed":6997658},
{"piece":"needles","x":4.376561,"z":-1.686637,"turn":4.341731,"scale":1.197535,"seed":5022695},
{"piece":"needles","x":4.234386,"z":-1.431415,"turn":5.8905,"scale":0.954471,"seed":3157813},
{"piece":"needles","x":4.266159,"z":-1.119328,"turn":4.352737,"scale":0.915045,"seed":3203355},
{"piece":"needles","x":4.302718,"z":-0.832012,"turn":0.291046,"scale":1.021997,"seed":8839667},
{"piece":"needles","x":4.389149,"z":-0.471387,"turn":5.042833,"scale":1.203409,"seed":6403376},
{"piece":"needles","x":4.301309,"z":-0.216741,"turn":4.814243,"scale":0.972738,"seed":7472211},
{"piece":"needles","x":4.236309,"z":-0.058849,"turn":0.940512,"scale":1.176114,"seed":2854269},
{"piece":"needles","x":4.244781,"z":0.189604,"turn":0.413747,"scale":1.001361,"seed":2528412},
{"piece":"needles","x":4.380436,"z":0.55829,"turn":2.359096,"scale":1.146225,"seed":1601351},
{"piece":"needles","x":4.288407,"z":0.819524,"turn":1.102181,"scale":0.9399,"seed":2100662},
{"piece":"needles","x":4.275178,"z":1.15819,"turn":3.887762,"scale":1.16162,"seed":2426268},
{"piece":"needles","x":4.246584,"z":1.390782,"turn":0.702752,"scale":1.172099,"seed":8504018},
{"piece":"needles","x":4.349176,"z":1.691362,"turn":2.447875,"scale":1.023047,"seed":8040802},
{"piece":"needles","x":4.307899,"z":1.859478,"turn":2.848646,"scale":1.017445,"seed":6454034},
{"piece":"needles","x":4.358969,"z":2.232865,"turn":0.837299,"scale":0.979865,"seed":3084061},
{"piece":"needles","x":4.339353,"z":2.415199,"turn":2.016543,"scale":1.053357,"seed":1171664},
{"piece":"needles","x":4.373763,"z":2.788159,"turn":2.608102,"scale":0.95133,"seed":7938678},
{"piece":"needles","x":4.38441,"z":3.051844,"turn":5.009771,"scale":0.918763,"seed":2174601},
{"piece":"needles","x":4.330724,"z":3.16852,"turn":3.610166,"scale":1.169878,"seed":1312229},
{"piece":"needles","x":4.279769,"z":3.480488,"turn":1.722675,"scale":1.0786,"seed":2462083},
{"piece":"needles","x":4.235274,"z":3.701126,"turn":5.861815,"scale":1.034681,"seed":8201326},
{"piece":"needles","x":4.291733,"z":4.003582,"turn":2.138788,"scale":1.010921,"seed":2940072},
{"piece":"needles","x":4.31913,"z":4.398806,"turn":3.624059,"scale":0.939003,"seed":7019855},
{"piece":"needles","x":4.405717,"z":4.544249,"turn":0.103017,"scale":1.201162,"seed":6521412},
{"piece":"needles","x":4.381052,"z":4.81683,"turn":6.272638,"scale":1.236473,"seed":5626356},
{"piece":"needles","x":4.507479,"z":-4.811311,"turn":3.568458,"scale":1.106005,"seed":6396452},
{"piece":"needles","x":4.560235,"z":-4.630355,"turn":3.099321,"scale":1.201153,"seed":8983294},
{"piece":"needles","x":4.520975,"z":-4.317297,"turn":3.035409,"scale":1.018604,"seed":2362769},
{"piece":"needles","x":4.583337,"z":-4.039097,"turn":2.680299,"scale":1.237478,"seed":2032361},
{"piece":"needles","x":4.560156,"z":-3.714493,"turn":1.953303,"scale":1.112036,"seed":6321451},
{"piece":"needles","x":4.594266,"z":-3.544281,"turn":2.620532,"scale":1.247631,"seed":7211208},
{"piece":"needles","x":4.617317,"z":-3.276943,"turn":0.957797,"scale":1.264704,"seed":3254298},
{"piece":"needles","x":4.664556,"z":-2.98828,"turn":3.849506,"scale":1.130284,"seed":3604133},
{"piece":"needles","x":4.578232,"z":-2.657648,"turn":3.582931,"scale":1.144023,"seed":7600000},
{"piece":"needles","x":4.668262,"z":-2.404417,"turn":0.187191,"scale":0.954011,"seed":5764997},
{"piece":"needles","x":4.603418,"z":-2.230313,"turn":3.587778,"scale":1.144252,"seed":3243795},
{"piece":"needles","x":4.523264,"z":-1.95509,"turn":5.988621,"scale":0.94975,"seed":8536694},
{"piece":"needles","x":4.53582,"z":-1.557644,"turn":1.992424,"scale":1.250024,"seed":97482},
{"piece":"needles","x":4.681646,"z":-1.340965,"turn":4.471701,"scale":1.032754,"seed":1865283},
{"piece":"needles","x":4.658586,"z":-1.017736,"turn":5.513268,"scale":1.258249,"seed":3254194},
{"piece":"needles","x":4.615379,"z":-0.78956,"turn":2.80125,"scale":1.013131,"seed":5106798},
{"piece":"needles","x":4.659664,"z":-0.581292,"turn":1.538916,"scale":1.048657,"seed":1186492},
{"piece":"needles","x":4.647442,"z":-0.222373,"turn":2.108691,"scale":0.918993,"seed":4939949},
{"piece":"needles","x":4.646215,"z":-0.051617,"turn":2.375428,"scale":1.201659,"seed":4412599},
{"piece":"needles","x":4.656906,"z":0.2117,"turn":1.684557,"scale":1.21889,"seed":6442044},
{"piece":"needles","x":4.52612,"z":0.483856,"turn":5.036566,"scale":0.996464,"seed":3069473},
{"piece":"needles","x":4.603823,"z":0.742978,"turn":4.266283,"scale":1.006603,"seed":1485706},
{"piece":"needles","x":4.660445,"z":1.03479,"turn":3.764147,"scale":1.083498,"seed":2594923},
{"piece":"needles","x":4.657846,"z":1.337324,"turn":0.605664,"scale":1.226089,"seed":5318220},
{"piece":"needles","x":4.678601,"z":1.565834,"turn":3.846657,"scale":1.166255,"seed":4888656},
{"piece":"needles","x":4.529961,"z":1.821494,"turn":3.799567,"scale":0.919499,"seed":3796521},
{"piece":"needles","x":4.537834,"z":2.140197,"turn":2.534519,"scale":1.151531,"seed":2970945},
{"piece":"needles","x":4.646595,"z":2.377891,"turn":1.621038,"scale":1.207735,"seed":2619283},
{"piece":"needles","x":4.644254,"z":2.620196,"turn":3.437646,"scale":1.264722,"seed":5564383},
{"piece":"needles","x":4.559477,"z":2.929878,"turn":2.078925,"scale":1.129186,"seed":7852490},
{"piece":"needles","x":4.665457,"z":3.274626,"turn":0.501639,"scale":1.018606,"seed":2765403},
{"piece":"needles","x":4.587578,"z":3.536323,"turn":2.674146,"scale":1.024312,"seed":1749623},
{"piece":"needles","x":4.533891,"z":3.763421,"turn":1.65106,"scale":1.246128,"seed":6746369},
{"piece":"needles","x":4.653493,"z":4.056937,"turn":2.673118,"scale":1.182208,"seed":8478416},
{"piece":"needles","x":4.643621,"z":4.413448,"turn":5.39028,"scale":1.243276,"seed":5975815},
{"piece":"needles","x":4.608888,"z":4.567021,"turn":0.744418,"scale":1.143104,"seed":6155753},
{"piece":"needles","x":4.559123,"z":4.87578,"turn":2.931562,"scale":1.258991,"seed":5599576},
{"piece":"needles","x":4.894996,"z":-4.910825,"turn":6.265475,"scale":1.164856,"seed":3428768},
{"piece":"needles","x":4.863404,"z":-4.590157,"turn":2.562331,"scale":1.221705,"seed":4072047},
{"piece":"needles","x":4.935126,"z":-4.353454,"turn":3.339734,"scale":1.17887,"seed":8546708},
{"piece":"needles","x":4.871172,"z":-3.983492,"turn":5.085619,"scale":1.047008,"seed":2385874},
{"piece":"needles","x":4.91155,"z":-3.865257,"turn":3.189885,"scale":1.042659,"seed":4831078},
{"piece":"needles","x":4.839903,"z":-3.58802,"turn":5.136547,"scale":1.007208,"seed":3208917},
{"piece":"needles","x":4.827249,"z":-3.281151,"turn":5.100257,"scale":1.188115,"seed":8333368},
{"piece":"needles","x":4.945117,"z":-3.03655,"turn":2.650778,"scale":1.020434,"seed":898198},
{"piece":"needles","x":4.789093,"z":-2.783669,"turn":4.103844,"scale":1.032175,"seed":2539955},
{"piece":"needles","x":4.813589,"z":-2.466794,"turn":5.552294,"scale":0.955041,"seed":4698203},
{"piece":"needles","x":4.952238,"z":-2.102895,"turn":3.215507,"scale":0.94308,"seed":7353439},
{"piece":"needles","x":4.942638,"z":-1.919577,"turn":0.011079,"scale":0.963461,"seed":5097936},
{"piece":"needles","x":4.773427,"z":-1.694035,"turn":2.329911,"scale":1.260062,"seed":2263838},
{"piece":"needles","x":4.902532,"z":-1.399044,"turn":0.778258,"scale":1.00017,"seed":5225058},
{"piece":"needles","x":4.924173,"z":-1.093301,"turn":3.694464,"scale":1.165271,"seed":8420953},
{"piece":"needles","x":4.877476,"z":-0.847095,"turn":3.349716,"scale":1.266742,"seed":7535563},
{"piece":"needles","x":4.876879,"z":-0.520116,"turn":4.701312,"scale":1.09768,"seed":7729027},
{"piece":"needles","x":4.845877,"z":-0.296797,"turn":0.713193,"scale":1.066884,"seed":8057973},
{"piece":"needles","x":4.813427,"z":0.060408,"turn":0.065373,"scale":0.965473,"seed":6554429},
{"piece":"needles","x":4.940755,"z":0.342688,"turn":0.169329,"scale":1.157592,"seed":521529},
{"piece":"needles","x":4.927276,"z":0.592836,"turn":6.270803,"scale":0.955898,"seed":7553869},
{"piece":"needles","x":4.895787,"z":0.784288,"turn":0.796124,"scale":1.086858,"seed":8189709},
{"piece":"needles","x":4.921376,"z":1.052941,"turn":0.291595,"scale":0.986428,"seed":7834063},
{"piece":"needles","x":4.889317,"z":1.381787,"turn":4.374798,"scale":1.182401,"seed":5792130},
{"piece":"needles","x":4.867716,"z":1.555192,"turn":3.814902,"scale":1.144587,"seed":1354906},
{"piece":"needles","x":4.842809,"z":1.957045,"turn":2.99906,"scale":1.22224,"seed":283260},
{"piece":"needles","x":4.939371,"z":2.106446,"turn":2.939839,"scale":1.226035,"seed":2668698},
{"piece":"needles","x":4.882294,"z":2.367015,"turn":3.449307,"scale":0.942088,"seed":2971446},
{"piece":"needles","x":4.834628,"z":2.697863,"turn":0.164686,"scale":1.005221,"seed":8124501},
{"piece":"needles","x":4.79098,"z":2.990657,"turn":2.034837,"scale":1.047515,"seed":3972616},
{"piece":"needles","x":4.860485,"z":3.251371,"turn":0.832336,"scale":1.194028,"seed":2430294},
{"piece":"needles","x":4.926059,"z":3.443722,"turn":2.386412,"scale":1.263045,"seed":4488342},
{"piece":"needles","x":4.819318,"z":3.800084,"turn":3.481338,"scale":0.92811,"seed":7784661},
{"piece":"needles","x":4.794762,"z":4.134041,"turn":5.793545,"scale":0.95439,"seed":399100},
{"piece":"needles","x":4.87823,"z":4.236534,"turn":5.637621,"scale":1.147339,"seed":7794046},
{"piece":"needles","x":4.790371,"z":4.511234,"turn":1.782779,"scale":1.163145,"seed":3876138},
{"piece":"needles","x":4.919555,"z":4.956313,"turn":2.179009,"scale":1.090274,"seed":4610674}
];
// Framing forest outside the plot, excluded from per100.
kit.surround=[
{"piece":"pine","x":-15.970392,"z":-4.563384,"turn":4.052055,"scale":1.110566,"seed":6240799,"detail":0},
{"piece":"pine","x":-17.506951,"z":-8.315018,"turn":5.682418,"scale":1.392533,"seed":2107296,"detail":0},
{"piece":"lean","x":-9.296184,"z":-16.390172,"turn":5.235974,"scale":0.830512,"seed":4031288,"detail":0},
{"piece":"lean","x":16.349577,"z":15.100236,"turn":5.49194,"scale":1.112068,"seed":785038,"detail":0},
{"piece":"pine","x":11.398696,"z":-19.988423,"turn":1.577033,"scale":1.481716,"seed":317212,"detail":0},
{"piece":"pine","x":11.924765,"z":21.042777,"turn":5.222621,"scale":1.398268,"seed":417236,"detail":0},
{"piece":"pine","x":27.951259,"z":4.624095,"turn":0.692325,"scale":1.005488,"seed":234701,"detail":0},
{"piece":"pine","x":7.439053,"z":15.381518,"turn":3.822316,"scale":1.265671,"seed":521705,"detail":0},
{"piece":"lean","x":-12.25623,"z":19.273705,"turn":1.424989,"scale":1.002177,"seed":3962855,"detail":0},
{"piece":"pine","x":14.00091,"z":25.825682,"turn":1.756186,"scale":0.744936,"seed":6269986,"detail":0},
{"piece":"pine","x":11.909686,"z":9.110695,"turn":0.57994,"scale":1.088849,"seed":8280734,"detail":0},
{"piece":"pine","x":-7.802762,"z":1.866864,"turn":0.756214,"scale":0.662965,"seed":8074754,"detail":1},
{"piece":"pine","x":-14.025316,"z":3.075095,"turn":6.123752,"scale":0.977148,"seed":8257559,"detail":0},
{"piece":"pine","x":8.86436,"z":27.480796,"turn":0.08411,"scale":1.312091,"seed":8899820,"detail":0},
{"piece":"pine","x":-6.806193,"z":-12.074709,"turn":3.503223,"scale":1.250418,"seed":7416073,"detail":0},
{"piece":"pine","x":-7.955711,"z":-3.636549,"turn":0.795179,"scale":0.761591,"seed":6366779,"detail":1},
{"piece":"pine","x":6.941287,"z":5.918862,"turn":3.815541,"scale":1.230238,"seed":3878199,"detail":1},
{"piece":"pine","x":-9.482322,"z":-14.619551,"turn":4.138299,"scale":1.190168,"seed":1388276,"detail":0},
{"piece":"pine","x":15.325414,"z":-9.363371,"turn":1.183829,"scale":1.280077,"seed":4754431,"detail":0},
{"piece":"pine","x":-14.982526,"z":16.663697,"turn":2.161771,"scale":1.107656,"seed":427543,"detail":0},
{"piece":"pine","x":5.674243,"z":8.296011,"turn":4.104176,"scale":0.758558,"seed":7588990,"detail":1},
{"piece":"pine","x":-3.633264,"z":22.490217,"turn":4.609002,"scale":0.914574,"seed":7842731,"detail":0},
{"piece":"pine","x":-21.954444,"z":-1.397472,"turn":4.453642,"scale":1.03278,"seed":1363234,"detail":0},
{"piece":"pine","x":-20.149336,"z":-20.07635,"turn":5.806516,"scale":0.918579,"seed":4878731,"detail":0},
{"piece":"pine","x":14.489749,"z":16.904676,"turn":6.088588,"scale":1.14759,"seed":1102114,"detail":0},
{"piece":"pine","x":11.510238,"z":-21.821009,"turn":0.206154,"scale":0.75722,"seed":1359721,"detail":0},
{"piece":"pine","x":-6.641941,"z":11.086271,"turn":4.405597,"scale":0.99742,"seed":1125423,"detail":0},
{"piece":"pine","x":-7.327722,"z":-8.519939,"turn":0.120419,"scale":1.094732,"seed":8692817,"detail":1},
{"piece":"pine","x":17.128319,"z":12.318443,"turn":1.349108,"scale":1.440376,"seed":1736567,"detail":0},
{"piece":"lean","x":-3.616099,"z":6.883588,"turn":5.722622,"scale":1.065138,"seed":6057113,"detail":1},
{"piece":"lean","x":-9.585646,"z":14.742707,"turn":5.596407,"scale":1.422686,"seed":7658004,"detail":0},
{"piece":"pine","x":-7.33249,"z":-28.013553,"turn":2.138006,"scale":0.965351,"seed":5695358,"detail":0},
{"piece":"pine","x":0.764114,"z":20.931985,"turn":4.326628,"scale":1.342485,"seed":8840235,"detail":0},
{"piece":"pine","x":-26.929,"z":11.788384,"turn":3.971548,"scale":1.444954,"seed":6268428,"detail":0},
{"piece":"pine","x":17.313865,"z":9.813594,"turn":5.148138,"scale":0.801899,"seed":3119180,"detail":0},
{"piece":"lean","x":-19.788449,"z":17.090841,"turn":1.908256,"scale":0.923988,"seed":150563,"detail":0},
{"piece":"pine","x":20.019663,"z":-15.614278,"turn":5.536757,"scale":1.053638,"seed":3596031,"detail":0},
{"piece":"pine","x":-2.963633,"z":12.276431,"turn":5.54263,"scale":0.757271,"seed":7384341,"detail":0},
{"piece":"pine","x":13.760167,"z":-25.55389,"turn":3.33372,"scale":1.170113,"seed":2772121,"detail":0},
{"piece":"pine","x":17.077937,"z":-3.511333,"turn":5.63015,"scale":1.040378,"seed":2769243,"detail":0},
{"piece":"pine","x":-1.885238,"z":-9.775599,"turn":3.354274,"scale":0.68493,"seed":4164317,"detail":1},
{"piece":"pine","x":18.586207,"z":19.067777,"turn":3.955109,"scale":0.892196,"seed":5330791,"detail":0},
{"piece":"pine","x":-27.554796,"z":4.542117,"turn":0.418988,"scale":1.362,"seed":2030848,"detail":0},
{"piece":"pine","x":2.504322,"z":8.151274,"turn":4.836921,"scale":1.017641,"seed":2614889,"detail":1},
{"piece":"pine","x":13.602267,"z":-22.988879,"turn":0.246745,"scale":1.032851,"seed":4736733,"detail":0},
{"piece":"pine","x":-5.041816,"z":11.852327,"turn":4.462636,"scale":0.911295,"seed":3823172,"detail":0},
{"piece":"pine","x":-12.017837,"z":-13.20508,"turn":6.077026,"scale":1.479509,"seed":991615,"detail":0},
{"piece":"lean","x":-13.868835,"z":-5.521755,"turn":1.99476,"scale":0.797249,"seed":2463307,"detail":0},
{"piece":"pine","x":9.223182,"z":7.712974,"turn":3.949117,"scale":0.951198,"seed":8587873,"detail":0},
{"piece":"lean","x":9.495124,"z":-23.985668,"turn":6.150628,"scale":1.426978,"seed":8021804,"detail":0},
{"piece":"pine","x":7.283405,"z":-14.46078,"turn":2.432153,"scale":0.802146,"seed":8634706,"detail":0},
{"piece":"pine","x":6.063379,"z":-5.616229,"turn":4.00269,"scale":1.176267,"seed":8983761,"detail":1},
{"piece":"pine","x":23.679595,"z":-5.638928,"turn":6.234483,"scale":1.452809,"seed":2480847,"detail":0},
{"piece":"pine","x":-18.644111,"z":-6.0388,"turn":3.622995,"scale":0.978073,"seed":1420915,"detail":0},
{"piece":"pine","x":-17.32396,"z":12.103211,"turn":1.379133,"scale":0.976243,"seed":4538395,"detail":0},
{"piece":"pine","x":18.381539,"z":7.089526,"turn":6.084776,"scale":1.223163,"seed":713383,"detail":0},
{"piece":"pine","x":-13.389985,"z":14.451427,"turn":2.481353,"scale":1.255152,"seed":1556886,"detail":0},
{"piece":"pine","x":21.869007,"z":-5.466776,"turn":1.437039,"scale":0.90856,"seed":1728454,"detail":0},
{"piece":"pine","x":-1.762345,"z":-17.764234,"turn":4.403926,"scale":0.911025,"seed":5444952,"detail":0},
{"piece":"lean","x":3.595004,"z":27.754181,"turn":1.769477,"scale":1.314934,"seed":8198681,"detail":0},
{"piece":"pine","x":-13.1152,"z":0.326443,"turn":0.402089,"scale":1.127446,"seed":7692175,"detail":0},
{"piece":"pine","x":19.624711,"z":-5.134353,"turn":1.20677,"scale":1.137754,"seed":476648,"detail":0},
{"piece":"pine","x":-8.860361,"z":17.218259,"turn":0.413998,"scale":1.144605,"seed":5971158,"detail":0},
{"piece":"pine","x":10.929505,"z":-18.108505,"turn":0.590469,"scale":1.354149,"seed":8353259,"detail":0},
{"piece":"lean","x":-29.291637,"z":-4.456377,"turn":3.32538,"scale":1.0772,"seed":6366417,"detail":0},
{"piece":"pine","x":-0.920455,"z":13.619855,"turn":2.77425,"scale":0.730662,"seed":1352765,"detail":0},
{"piece":"pine","x":-9.087971,"z":8.761167,"turn":0.515087,"scale":1.058175,"seed":5037785,"detail":0},
{"piece":"pine","x":-6.917489,"z":-10.271502,"turn":4.116715,"scale":1.243553,"seed":514897,"detail":0},
{"piece":"pine","x":4.373194,"z":-23.705833,"turn":1.256597,"scale":1.113734,"seed":6621616,"detail":0},
{"piece":"pine","x":-6.604986,"z":25.524533,"turn":5.469352,"scale":1.164646,"seed":6820522,"detail":0},
{"piece":"lean","x":10.271685,"z":0.289798,"turn":0.053445,"scale":0.860655,"seed":886310,"detail":1},
{"piece":"pine","x":12.16995,"z":24.273414,"turn":0.196114,"scale":1.0848,"seed":3075574,"detail":0},
{"piece":"pine","x":8.826217,"z":-15.565625,"turn":0.894806,"scale":1.199908,"seed":2335844,"detail":0},
{"piece":"pine","x":-14.418212,"z":-15.577662,"turn":5.019681,"scale":0.778272,"seed":4956643,"detail":0},
{"piece":"pine","x":8.700955,"z":5.273114,"turn":3.594452,"scale":0.64076,"seed":732009,"detail":1},
{"piece":"pine","x":10.452188,"z":-16.429926,"turn":4.957475,"scale":1.102878,"seed":5922443,"detail":0},
{"piece":"lean","x":-13.17589,"z":-20.809477,"turn":5.317056,"scale":1.093903,"seed":2245989,"detail":0},
{"piece":"pine","x":-1.129109,"z":18.50236,"turn":1.556253,"scale":1.396004,"seed":6970008,"detail":0},
{"piece":"lean","x":20.799993,"z":-13.500256,"turn":5.034625,"scale":1.183105,"seed":1888364,"detail":0},
{"piece":"pine","x":-13.194217,"z":10.049781,"turn":4.439876,"scale":0.643774,"seed":5146659,"detail":0},
{"piece":"lean","x":11.896495,"z":11.475922,"turn":2.145692,"scale":1.191427,"seed":7062410,"detail":0},
{"piece":"pine","x":-11.333048,"z":0.425437,"turn":3.368642,"scale":0.962678,"seed":4865292,"detail":1},
{"piece":"pine","x":-29.672436,"z":3.514118,"turn":3.668252,"scale":0.734696,"seed":446664,"detail":0},
{"piece":"pine","x":23.139454,"z":-15.516196,"turn":4.753246,"scale":1.237849,"seed":8999961,"detail":0},
{"piece":"pine","x":-9.870781,"z":4.225247,"turn":4.274212,"scale":0.86427,"seed":5063302,"detail":1},
{"piece":"pine","x":14.206974,"z":14.359232,"turn":2.030428,"scale":1.391184,"seed":48868,"detail":0},
{"piece":"pine","x":-27.675289,"z":-11.122548,"turn":1.033703,"scale":0.782557,"seed":7650692,"detail":0},
{"piece":"pine","x":1.867022,"z":-27.768269,"turn":3.105757,"scale":0.804314,"seed":5806440,"detail":0},
{"piece":"pine","x":-8.259951,"z":-21.99451,"turn":0.32297,"scale":1.214202,"seed":7799013,"detail":0},
{"piece":"pine","x":-5.156572,"z":-6.358719,"turn":0.902017,"scale":1.222962,"seed":7481831,"detail":1},
{"piece":"pine","x":7.238704,"z":-3.057891,"turn":2.98122,"scale":1.113095,"seed":8424613,"detail":1},
{"piece":"pine","x":0.438494,"z":26.344752,"turn":0.392992,"scale":1.007858,"seed":2163466,"detail":0},
{"piece":"pine","x":27.666785,"z":1.712806,"turn":2.412463,"scale":1.412418,"seed":5374813,"detail":0},
{"piece":"pine","x":-10.56154,"z":-10.074984,"turn":5.247692,"scale":1.098244,"seed":8434215,"detail":0},
{"piece":"lean","x":-7.978064,"z":-13.259957,"turn":0.607635,"scale":0.881669,"seed":7617381,"detail":0},
{"piece":"pine","x":-0.691906,"z":-8.324121,"turn":3.054367,"scale":0.756027,"seed":4581256,"detail":1},
{"piece":"pine","x":20.304358,"z":0.439872,"turn":1.878626,"scale":1.164745,"seed":7071046,"detail":0},
{"piece":"pine","x":0.725507,"z":7.571256,"turn":3.625172,"scale":1.173704,"seed":7786176,"detail":1},
{"piece":"pine","x":18.504144,"z":-6.670966,"turn":2.147722,"scale":0.761057,"seed":2920495,"detail":0},
{"piece":"pine","x":-20.485628,"z":-5.082002,"turn":3.363918,"scale":1.121781,"seed":1783559,"detail":0},
{"piece":"pine","x":-9.156619,"z":-2.407133,"turn":1.552877,"scale":0.653234,"seed":4679454,"detail":1},
{"piece":"pine","x":25.850364,"z":11.76758,"turn":3.787233,"scale":1.062701,"seed":7843586,"detail":0},
{"piece":"pine","x":19.403016,"z":-18.080533,"turn":3.837718,"scale":1.20261,"seed":3246943,"detail":0},
{"piece":"pine","x":-23.279873,"z":11.839909,"turn":4.003012,"scale":1.397322,"seed":8507503,"detail":0},
{"piece":"pine","x":-5.983452,"z":-24.235794,"turn":1.820034,"scale":1.010912,"seed":1307364,"detail":0},
{"piece":"pine","x":14.767614,"z":23.74318,"turn":3.492067,"scale":1.391855,"seed":6795758,"detail":0},
{"piece":"pine","x":21.277936,"z":11.772933,"turn":2.373717,"scale":1.132141,"seed":8606663,"detail":0},
{"piece":"pine","x":-15.64332,"z":7.138431,"turn":5.959788,"scale":0.954421,"seed":2812968,"detail":0},
{"piece":"pine","x":19.39523,"z":-8.875572,"turn":5.826702,"scale":0.822939,"seed":5367026,"detail":0},
{"piece":"pine","x":-6.333095,"z":-5.206161,"turn":3.505284,"scale":0.629243,"seed":5242603,"detail":1},
{"piece":"pine","x":-11.779665,"z":2.702693,"turn":0.809461,"scale":0.8469,"seed":5197592,"detail":0},
{"piece":"pine","x":-0.674635,"z":22.962006,"turn":2.441629,"scale":0.961999,"seed":2267254,"detail":0},
{"piece":"lean","x":-6.486639,"z":13.285012,"turn":3.711446,"scale":0.880483,"seed":1353288,"detail":0},
{"piece":"pine","x":21.159652,"z":-7.028997,"turn":3.801002,"scale":1.181173,"seed":2756767,"detail":0},
{"piece":"lean","x":-10.013314,"z":20.593009,"turn":2.714947,"scale":1.269773,"seed":1298817,"detail":0},
{"piece":"lean","x":11.010451,"z":26.485968,"turn":4.829634,"scale":1.132229,"seed":4749769,"detail":0},
{"piece":"lean","x":-21.634042,"z":8.480348,"turn":3.398769,"scale":1.180431,"seed":12309,"detail":0},
{"piece":"pine","x":18.973455,"z":9.051565,"turn":0.322842,"scale":0.941276,"seed":8684757,"detail":0},
{"piece":"pine","x":-2.675758,"z":20.183011,"turn":3.120036,"scale":1.228899,"seed":7829035,"detail":0},
{"piece":"lean","x":-16.117688,"z":-25.166764,"turn":4.292363,"scale":1.013465,"seed":3245308,"detail":0},
{"piece":"pine","x":-17.597411,"z":-4.627196,"turn":1.562043,"scale":0.963515,"seed":1885412,"detail":0},
{"piece":"pine","x":17.763769,"z":3.517769,"turn":4.28811,"scale":1.133498,"seed":2300726,"detail":0},
{"piece":"pine","x":-17.403992,"z":4.229249,"turn":5.593775,"scale":1.165198,"seed":1314162,"detail":0},
{"piece":"pine","x":-21.792965,"z":-18.851735,"turn":2.308964,"scale":1.206952,"seed":2054378,"detail":0},
{"piece":"pine","x":-3.824846,"z":17.485499,"turn":4.693002,"scale":1.44223,"seed":3757360,"detail":0},
{"piece":"pine","x":3.690274,"z":6.658418,"turn":1.043621,"scale":0.732291,"seed":2834940,"detail":1},
{"piece":"pine","x":29.703789,"z":-3.723713,"turn":1.190398,"scale":1.108721,"seed":8668072,"detail":0},
{"piece":"pine","x":-1.812159,"z":-6.564331,"turn":4.463362,"scale":0.788212,"seed":6515210,"detail":1},
{"piece":"lean","x":7.444914,"z":-20.642927,"turn":0.837749,"scale":1.456292,"seed":7801709,"detail":0},
{"piece":"pine","x":-13.31538,"z":-10.382371,"turn":1.627887,"scale":1.123005,"seed":7434099,"detail":0},
{"piece":"pine","x":-7.370127,"z":7.300849,"turn":3.88104,"scale":0.881626,"seed":2675642,"detail":1},
{"piece":"pine","x":11.461752,"z":5.974772,"turn":6.280844,"scale":0.87498,"seed":5254164,"detail":0},
{"piece":"pine","x":7.391625,"z":1.949162,"turn":0.120225,"scale":0.732245,"seed":8050924,"detail":1},
{"piece":"lean","x":-4.207733,"z":-13.35874,"turn":1.532863,"scale":0.996691,"seed":2724987,"detail":0},
{"piece":"lean","x":-10.485622,"z":7.153084,"turn":0.024354,"scale":0.853217,"seed":8161528,"detail":0},
{"piece":"lean","x":9.357865,"z":-11.150398,"turn":1.40372,"scale":1.237101,"seed":4707067,"detail":0},
{"piece":"lean","x":-9.315614,"z":-4.96216,"turn":3.215318,"scale":0.96956,"seed":2390275,"detail":1},
{"piece":"pine","x":14.257993,"z":18.680089,"turn":2.423821,"scale":1.327579,"seed":1955443,"detail":0},
{"piece":"pine","x":-12.116963,"z":-2.954197,"turn":5.953028,"scale":0.879216,"seed":6360161,"detail":0},
{"piece":"pine","x":-5.961367,"z":-15.771831,"turn":3.065657,"scale":0.761081,"seed":6593091,"detail":0},
{"piece":"lean","x":-16.670583,"z":-16.220169,"turn":2.436,"scale":0.962881,"seed":1020623,"detail":0},
{"piece":"pine","x":-19.345822,"z":-3.996881,"turn":6.230596,"scale":0.975963,"seed":5382432,"detail":0},
{"piece":"pine","x":-22.252177,"z":16.96404,"turn":3.838928,"scale":0.873939,"seed":8712882,"detail":0},
{"piece":"lean","x":-20.170185,"z":7.711982,"turn":1.675393,"scale":1.035202,"seed":5437370,"detail":0},
{"piece":"lean","x":10.460811,"z":19.778546,"turn":4.91775,"scale":0.782742,"seed":1641501,"detail":0},
{"piece":"pine","x":9.420745,"z":-8.42196,"turn":0.874782,"scale":1.20923,"seed":7536252,"detail":0},
{"piece":"pine","x":12.112015,"z":13.457929,"turn":4.969117,"scale":0.82352,"seed":8969365,"detail":0},
{"piece":"pine","x":14.810903,"z":-24.278851,"turn":1.792344,"scale":1.100398,"seed":2420017,"detail":0},
{"piece":"pine","x":-19.476881,"z":0.633024,"turn":2.720175,"scale":0.822437,"seed":1075109,"detail":0},
{"piece":"pine","x":5.567094,"z":-21.46491,"turn":1.823529,"scale":1.444973,"seed":232376,"detail":0},
{"piece":"pine","x":-11.4473,"z":-24.437862,"turn":3.021292,"scale":0.850697,"seed":5894352,"detail":0},
{"piece":"pine","x":6.035083,"z":25.798432,"turn":4.476381,"scale":0.853937,"seed":4347239,"detail":0},
{"piece":"pine","x":13.946374,"z":-3.571765,"turn":4.359032,"scale":1.191889,"seed":6964865,"detail":0},
{"piece":"lean","x":-10.554212,"z":22.842191,"turn":0.663815,"scale":0.960829,"seed":4249324,"detail":0},
{"piece":"pine","x":-24.706578,"z":-2.039655,"turn":1.601826,"scale":1.150606,"seed":3110555,"detail":0},
{"piece":"pine","x":11.005885,"z":2.220793,"turn":1.427993,"scale":0.805902,"seed":2542565,"detail":1},
{"piece":"pine","x":-18.42154,"z":-14.254408,"turn":0.646748,"scale":1.407646,"seed":7217948,"detail":0},
{"piece":"pine","x":-7.509881,"z":-25.267176,"turn":1.960651,"scale":1.483823,"seed":7466497,"detail":0},
{"piece":"lean","x":20.352907,"z":5.304423,"turn":0.100061,"scale":1.133749,"seed":2129068,"detail":0},
{"piece":"lean","x":20.696735,"z":-3.387202,"turn":1.476982,"scale":0.957173,"seed":354200,"detail":0},
{"piece":"pine","x":-6.832993,"z":-1.96651,"turn":4.321209,"scale":0.910921,"seed":2580801,"detail":1},
{"piece":"pine","x":6.159554,"z":-7.775486,"turn":6.044394,"scale":1.012385,"seed":4484613,"detail":1},
{"piece":"pine","x":-6.165128,"z":-20.176984,"turn":6.205613,"scale":1.349669,"seed":4539502,"detail":0},
{"piece":"pine","x":-2.586072,"z":-21.010736,"turn":4.230702,"scale":0.808701,"seed":6970039,"detail":0},
{"piece":"pine","x":18.922479,"z":20.981224,"turn":0.479331,"scale":0.903408,"seed":7866611,"detail":0},
{"piece":"pine","x":2.166945,"z":22.892874,"turn":2.410887,"scale":0.956568,"seed":4442997,"detail":0},
{"piece":"pine","x":-15.553834,"z":5.412287,"turn":4.941437,"scale":0.781041,"seed":8194119,"detail":0},
{"piece":"pine","x":-11.854953,"z":16.543531,"turn":2.662089,"scale":1.126294,"seed":6098420,"detail":0},
{"piece":"pine","x":-9.419513,"z":23.827271,"turn":2.773246,"scale":0.88757,"seed":1703758,"detail":0},
{"piece":"pine","x":-28.145936,"z":-1.845947,"turn":0.86682,"scale":1.213125,"seed":4098941,"detail":0},
{"piece":"pine","x":21.016797,"z":17.973054,"turn":5.181575,"scale":0.902049,"seed":1343782,"detail":0},
{"piece":"pine","x":2.796168,"z":-21.737942,"turn":0.416941,"scale":1.173773,"seed":2956211,"detail":0},
{"piece":"pine","x":-24.762397,"z":-6.920978,"turn":0.482382,"scale":0.945927,"seed":234702,"detail":0},
{"piece":"pine","x":5.842503,"z":24.177319,"turn":2.220557,"scale":0.847964,"seed":8682310,"detail":0},
{"piece":"pine","x":3.337992,"z":11.143111,"turn":4.815819,"scale":0.698767,"seed":23759,"detail":1},
{"piece":"pine","x":7.260115,"z":-6.635677,"turn":1.770297,"scale":0.888384,"seed":1094943,"detail":1},
{"piece":"pine","x":-14.491565,"z":18.723704,"turn":0.676537,"scale":1.230813,"seed":5747653,"detail":0},
{"piece":"pine","x":-8.272556,"z":5.573075,"turn":0.159131,"scale":0.811087,"seed":4267534,"detail":1},
{"piece":"pine","x":-9.852604,"z":-8.368241,"turn":2.274863,"scale":1.220171,"seed":1431285,"detail":0},
{"piece":"pine","x":-22.871639,"z":-7.231076,"turn":5.254935,"scale":1.087946,"seed":6126447,"detail":0},
{"piece":"lean","x":20.463649,"z":15.169487,"turn":2.282608,"scale":1.370574,"seed":222942,"detail":0},
{"piece":"pine","x":-4.4176,"z":15.284744,"turn":3.576095,"scale":0.837259,"seed":5874344,"detail":0},
{"piece":"pine","x":-4.906165,"z":-9.165477,"turn":0.003766,"scale":1.041818,"seed":7590739,"detail":1},
{"piece":"pine","x":8.282517,"z":10.237908,"turn":3.493344,"scale":0.909057,"seed":8860239,"detail":0},
{"piece":"lean","x":-25.251268,"z":-9.618914,"turn":3.631049,"scale":1.443948,"seed":5746452,"detail":0},
{"piece":"pine","x":-2.110214,"z":-23.212435,"turn":3.524919,"scale":1.476163,"seed":2897121,"detail":0},
{"piece":"pine","x":2.140017,"z":17.212263,"turn":1.80111,"scale":1.401825,"seed":8786586,"detail":0},
{"piece":"pine","x":-9.794398,"z":-25.124963,"turn":2.087659,"scale":1.051111,"seed":2448536,"detail":0},
{"piece":"lean","x":11.780374,"z":-13.00694,"turn":4.01561,"scale":0.992637,"seed":7107307,"detail":0},
{"piece":"lean","x":19.923426,"z":-22.270199,"turn":2.087642,"scale":1.020997,"seed":8693011,"detail":0},
{"piece":"lean","x":-4.56891,"z":27.739767,"turn":4.902809,"scale":1.469253,"seed":8136859,"detail":0},
{"piece":"lean","x":-26.080876,"z":5.841166,"turn":4.884888,"scale":1.216683,"seed":8159217,"detail":0},
{"piece":"pine","x":-8.430856,"z":28.482039,"turn":3.588796,"scale":1.436083,"seed":3658400,"detail":0},
{"piece":"lean","x":25.157811,"z":-14.735871,"turn":4.290807,"scale":0.828891,"seed":78053,"detail":0},
{"piece":"lean","x":12.937995,"z":0.453757,"turn":2.753598,"scale":0.795752,"seed":2344829,"detail":0},
{"piece":"pine","x":-4.272526,"z":-16.379671,"turn":3.905233,"scale":0.632278,"seed":2571277,"detail":0},
{"piece":"pine","x":0.486421,"z":-6.834127,"turn":5.114555,"scale":0.626277,"seed":73078,"detail":1},
{"piece":"lean","x":8.14449,"z":25.960241,"turn":5.084843,"scale":1.258031,"seed":6320137,"detail":0},
{"piece":"pine","x":-1.176316,"z":-13.591801,"turn":1.806984,"scale":1.106548,"seed":5530994,"detail":0},
{"piece":"lean","x":-27.976487,"z":-5.771994,"turn":1.179934,"scale":1.09645,"seed":5356047,"detail":0},
{"piece":"lean","x":-20.957152,"z":11.209318,"turn":4.868789,"scale":1.110562,"seed":6960322,"detail":0},
{"piece":"lean","x":13.411433,"z":2.979243,"turn":3.564783,"scale":0.859109,"seed":5133985,"detail":0},
{"piece":"pine","x":-4.461151,"z":23.8673,"turn":0.832462,"scale":1.429238,"seed":384916,"detail":0},
{"piece":"lean","x":-16.551367,"z":0.196121,"turn":4.507501,"scale":1.076063,"seed":1348819,"detail":0},
{"piece":"pine","x":8.026028,"z":23.216553,"turn":4.366256,"scale":1.110789,"seed":7749420,"detail":0},
{"piece":"lean","x":14.165301,"z":-8.00294,"turn":0.058922,"scale":0.692415,"seed":1687317,"detail":0},
{"piece":"pine","x":16.972935,"z":-20.465423,"turn":3.084912,"scale":0.918202,"seed":7973322,"detail":0},
{"piece":"pine","x":11.273508,"z":17.319664,"turn":4.923325,"scale":0.880348,"seed":1837765,"detail":0},
{"piece":"pine","x":15.793629,"z":-22.471251,"turn":0.986022,"scale":1.046617,"seed":4520577,"detail":0},
{"piece":"pine","x":-0.674091,"z":-28.197372,"turn":5.676114,"scale":1.11592,"seed":1565778,"detail":0},
{"piece":"lean","x":23.428468,"z":8.202451,"turn":0.882952,"scale":0.929909,"seed":4865392,"detail":0},
{"piece":"pine","x":10.589031,"z":22.345047,"turn":1.23359,"scale":0.731859,"seed":7659467,"detail":0},
{"piece":"pine","x":9.723975,"z":18.351807,"turn":2.461452,"scale":0.741331,"seed":4747562,"detail":0},
{"piece":"pine","x":14.328956,"z":5.778016,"turn":4.883463,"scale":0.862923,"seed":4667768,"detail":0},
{"piece":"pine","x":-9.016711,"z":-18.015265,"turn":5.332471,"scale":1.337129,"seed":3796484,"detail":0},
{"piece":"pine","x":-10.0269,"z":-27.088547,"turn":5.310705,"scale":1.349273,"seed":1633240,"detail":0},
{"piece":"sapling","x":7.905814,"z":-10.756095,"turn":3.629983,"scale":1.555503,"seed":311756,"detail":0},
{"piece":"berry","x":5.755494,"z":9.17357,"turn":6.053197,"scale":1.398723,"seed":4385330,"detail":0},
{"piece":"bracken","x":8.986333,"z":-12.561003,"turn":5.158737,"scale":1.461945,"seed":5505083,"detail":0},
{"piece":"rush","x":1.737359,"z":18.354754,"turn":0.894572,"scale":2.218261,"seed":4641171,"detail":0},
{"piece":"shield","x":9.118973,"z":-4.384671,"turn":1.791528,"scale":1.869076,"seed":1610449,"detail":0},
{"piece":"velvet","x":-7.086032,"z":9.93988,"turn":1.298051,"scale":1.302861,"seed":843166,"detail":0},
{"piece":"bracken","x":17.63507,"z":2.994192,"turn":0.600782,"scale":1.375903,"seed":3999998,"detail":0},
{"piece":"sapling","x":-12.113619,"z":-8.079049,"turn":2.615315,"scale":1.382336,"seed":5292460,"detail":0},
{"piece":"bracken","x":7.830129,"z":7.170567,"turn":2.83451,"scale":1.739883,"seed":7309621,"detail":0},
{"piece":"velvet","x":-10.460368,"z":-18.951757,"turn":0.839482,"scale":0.99703,"seed":1304402,"detail":0},
{"piece":"bracken","x":13.021481,"z":6.390941,"turn":2.348931,"scale":2.078681,"seed":956778,"detail":0},
{"piece":"berry","x":6.861365,"z":17.824056,"turn":5.419831,"scale":1.26555,"seed":4311305,"detail":0},
{"piece":"sapling","x":-4.845432,"z":-7.544672,"turn":3.049526,"scale":1.125094,"seed":4236233,"detail":1},
{"piece":"fern","x":-18.821403,"z":-10.354863,"turn":1.581402,"scale":1.579315,"seed":4633074,"detail":0},
{"piece":"grass","x":-0.493302,"z":16.868318,"turn":3.912627,"scale":1.514579,"seed":4492185,"detail":0},
{"piece":"sapling","x":-15.356747,"z":-9.233044,"turn":6.202491,"scale":2.125691,"seed":6017792,"detail":0},
{"piece":"rush","x":-14.03589,"z":10.829516,"turn":5.044917,"scale":1.16448,"seed":1548501,"detail":0},
{"piece":"velvet","x":-0.631929,"z":-17.665551,"turn":2.376618,"scale":1.617955,"seed":793775,"detail":0},
{"piece":"fern","x":3.387742,"z":15.565147,"turn":5.537352,"scale":1.019286,"seed":1816363,"detail":0},
{"piece":"sapling","x":5.376473,"z":-13.218251,"turn":0.203103,"scale":1.287072,"seed":6064407,"detail":0},
{"piece":"boulder","x":13.898482,"z":8.998136,"turn":4.913486,"scale":1.874182,"seed":7935776,"detail":0},
{"piece":"bracken","x":6.665541,"z":-4.145393,"turn":3.440921,"scale":2.242538,"seed":1038844,"detail":1},
{"piece":"sapling","x":7.750318,"z":12.541563,"turn":1.535685,"scale":0.99202,"seed":8807196,"detail":0},
{"piece":"grass","x":10.664146,"z":-12.912554,"turn":5.815576,"scale":1.672098,"seed":934205,"detail":0},
{"piece":"velvet","x":15.595669,"z":-2.951578,"turn":5.82689,"scale":1.2942,"seed":755304,"detail":0},
{"piece":"boulder","x":2.264249,"z":-6.434091,"turn":4.232301,"scale":1.044961,"seed":1816573,"detail":0},
{"piece":"rush","x":9.491662,"z":-5.104456,"turn":3.58209,"scale":1.319898,"seed":4780001,"detail":0},
{"piece":"bracken","x":1.465411,"z":7.333618,"turn":0.049079,"scale":1.665102,"seed":99004,"detail":1},
{"piece":"rush","x":-15.611266,"z":18.017225,"turn":1.562283,"scale":1.156918,"seed":1277077,"detail":0},
{"piece":"berry","x":-15.893668,"z":-14.471431,"turn":1.128237,"scale":1.629732,"seed":6736476,"detail":0},
{"piece":"berry","x":-0.084876,"z":12.141394,"turn":0.346782,"scale":1.560402,"seed":6243796,"detail":0},
{"piece":"berry","x":-12.002936,"z":3.236744,"turn":1.681364,"scale":1.00296,"seed":7638377,"detail":0},
{"piece":"fern","x":7.543208,"z":10.550044,"turn":5.973664,"scale":1.202632,"seed":5513171,"detail":0},
{"piece":"bracken","x":-15.543219,"z":-8.104201,"turn":5.91545,"scale":1.101961,"seed":5048653,"detail":0},
{"piece":"fern","x":-14.876201,"z":-7.780155,"turn":4.912126,"scale":1.316875,"seed":3373443,"detail":0},
{"piece":"grass","x":8.722717,"z":-8.361137,"turn":1.268861,"scale":1.383777,"seed":418765,"detail":0},
{"piece":"berry","x":15.02516,"z":-0.03472,"turn":5.885308,"scale":0.994821,"seed":6464092,"detail":0},
{"piece":"boulder","x":-9.422483,"z":4.70945,"turn":3.669813,"scale":1.899549,"seed":410951,"detail":0},
{"piece":"fern","x":16.013278,"z":15.52465,"turn":2.837234,"scale":1.529668,"seed":6565458,"detail":0},
{"piece":"rush","x":-9.151357,"z":-16.663386,"turn":5.634318,"scale":1.140118,"seed":2496232,"detail":0},
{"piece":"berry","x":-8.780095,"z":6.920599,"turn":2.589046,"scale":1.076665,"seed":8296126,"detail":0},
{"piece":"grass","x":14.458467,"z":-16.039646,"turn":4.34684,"scale":2.21785,"seed":5601291,"detail":0},
{"piece":"boulder","x":-7.075967,"z":15.136847,"turn":5.510471,"scale":1.293492,"seed":6776306,"detail":0},
{"piece":"boulder","x":9.80425,"z":12.337125,"turn":0.909263,"scale":2.284903,"seed":209857,"detail":0},
{"piece":"grass","x":-16.70843,"z":-18.492274,"turn":6.241885,"scale":2.11541,"seed":7991194,"detail":0},
{"piece":"boulder","x":-10.653715,"z":18.642611,"turn":1.97897,"scale":1.341819,"seed":7522926,"detail":0},
{"piece":"boulder","x":-10.593649,"z":-14.434473,"turn":6.15903,"scale":1.180433,"seed":824444,"detail":0},
{"piece":"velvet","x":-9.126178,"z":-3.388277,"turn":5.14811,"scale":0.992441,"seed":5477051,"detail":1},
{"piece":"boulder","x":17.293922,"z":-10.555628,"turn":2.256605,"scale":1.538204,"seed":2638154,"detail":0},
{"piece":"velvet","x":3.455172,"z":8.483725,"turn":5.912172,"scale":1.833388,"seed":3792633,"detail":1},
{"piece":"fern","x":0.672124,"z":-15.845257,"turn":0.000078,"scale":1.452789,"seed":1084698,"detail":0},
{"piece":"fern","x":-12.295385,"z":18.999525,"turn":3.637865,"scale":1.665442,"seed":2731410,"detail":0},
{"piece":"bracken","x":6.448184,"z":-6.563545,"turn":1.558954,"scale":1.501192,"seed":929637,"detail":1},
{"piece":"shield","x":7.370226,"z":-15.978105,"turn":5.106713,"scale":2.022284,"seed":6866876,"detail":0},
{"piece":"velvet","x":8.901346,"z":-18.167228,"turn":0.290417,"scale":1.099565,"seed":2702570,"detail":0},
{"piece":"berry","x":17.894329,"z":17.826181,"turn":5.707276,"scale":1.066613,"seed":1956277,"detail":0},
{"piece":"fern","x":13.484628,"z":-8.497987,"turn":2.662264,"scale":2.106457,"seed":76221,"detail":0},
{"piece":"grass","x":-5.642408,"z":11.187887,"turn":0.445417,"scale":1.383761,"seed":6016580,"detail":0},
{"piece":"shield","x":-12.097399,"z":-15.659089,"turn":2.405417,"scale":0.967301,"seed":2510352,"detail":0},
{"piece":"fern","x":8.418813,"z":-9.914663,"turn":0.028989,"scale":1.913414,"seed":2407529,"detail":0},
{"piece":"velvet","x":-16.369616,"z":15.27154,"turn":3.893425,"scale":1.769626,"seed":5278170,"detail":0},
{"piece":"fern","x":6.482737,"z":-12.826997,"turn":2.596579,"scale":1.929959,"seed":4881104,"detail":0},
{"piece":"bracken","x":18.624205,"z":-16.307139,"turn":6.107636,"scale":2.000895,"seed":6905787,"detail":0},
{"piece":"sapling","x":14.190352,"z":-10.017063,"turn":3.604041,"scale":1.713539,"seed":3371509,"detail":0},
{"piece":"grass","x":3.255169,"z":-18.683735,"turn":2.747018,"scale":1.17783,"seed":4057789,"detail":0},
{"piece":"fern","x":-4.275572,"z":-18.220291,"turn":0.019792,"scale":1.028744,"seed":6326252,"detail":0},
{"piece":"fern","x":-11.949802,"z":4.160443,"turn":4.79631,"scale":0.990938,"seed":7501702,"detail":0},
{"piece":"sapling","x":7.836829,"z":12.974369,"turn":6.214337,"scale":1.393529,"seed":8404172,"detail":0},
{"piece":"boulder","x":8.583549,"z":6.061127,"turn":0.553738,"scale":1.912806,"seed":1566441,"detail":0},
{"piece":"berry","x":-3.22904,"z":11.021456,"turn":0.626088,"scale":2.021158,"seed":1620862,"detail":0},
{"piece":"boulder","x":-16.82908,"z":13.697377,"turn":5.159005,"scale":1.318946,"seed":7204882,"detail":0},
{"piece":"shield","x":13.910714,"z":-0.889782,"turn":5.069201,"scale":2.237014,"seed":8887008,"detail":0},
{"piece":"velvet","x":3.73995,"z":8.50572,"turn":1.242777,"scale":1.020126,"seed":1804449,"detail":1},
{"piece":"velvet","x":-8.654634,"z":-1.511632,"turn":0.858083,"scale":1.322844,"seed":6628091,"detail":1},
{"piece":"velvet","x":10.072035,"z":7.900806,"turn":4.458653,"scale":0.946956,"seed":5281225,"detail":0},
{"piece":"berry","x":-3.211536,"z":17.823462,"turn":5.107705,"scale":1.102157,"seed":788077,"detail":0},
{"piece":"grass","x":4.827124,"z":-6.343135,"turn":3.919413,"scale":1.321668,"seed":2048943,"detail":1},
{"piece":"boulder","x":-4.27983,"z":-14.153106,"turn":2.369408,"scale":1.195426,"seed":7568911,"detail":0},
{"piece":"boulder","x":12.459341,"z":9.322718,"turn":5.262921,"scale":1.228832,"seed":8598481,"detail":0},
{"piece":"fern","x":17.412423,"z":-11.69041,"turn":3.615789,"scale":1.771619,"seed":6731255,"detail":0},
{"piece":"berry","x":-14.514216,"z":-10.254447,"turn":5.603682,"scale":1.797668,"seed":5143125,"detail":0},
{"piece":"boulder","x":-10.215072,"z":-9.447519,"turn":0.448276,"scale":1.107716,"seed":7887824,"detail":0},
{"piece":"boulder","x":17.496268,"z":-6.828782,"turn":2.513463,"scale":1.165337,"seed":4430013,"detail":0},
{"piece":"fern","x":17.063498,"z":-15.098092,"turn":2.863089,"scale":2.287339,"seed":5034639,"detail":0},
{"piece":"grass","x":0.423062,"z":-11.139315,"turn":4.418402,"scale":2.000896,"seed":2100841,"detail":0},
{"piece":"fern","x":18.693805,"z":1.091423,"turn":2.24486,"scale":1.097003,"seed":6165903,"detail":0},
{"piece":"fern","x":4.380872,"z":-5.845975,"turn":5.923875,"scale":2.236574,"seed":6243244,"detail":1},
{"piece":"fern","x":-10.294103,"z":-8.327297,"turn":3.606617,"scale":0.951162,"seed":8176571,"detail":0},
{"piece":"bracken","x":13.822816,"z":-16.264391,"turn":0.537885,"scale":1.815077,"seed":8681180,"detail":0},
{"piece":"grass","x":17.518315,"z":-18.674117,"turn":2.92271,"scale":2.051681,"seed":2594487,"detail":0},
{"piece":"rush","x":6.340272,"z":13.333978,"turn":2.901783,"scale":1.471873,"seed":95933,"detail":0},
{"piece":"sapling","x":10.151692,"z":-2.891725,"turn":3.956282,"scale":2.136548,"seed":2022689,"detail":0},
{"piece":"boulder","x":-11.226409,"z":17.527444,"turn":3.279242,"scale":1.674443,"seed":5966349,"detail":0},
{"piece":"shield","x":-17.496588,"z":12.239248,"turn":3.077622,"scale":1.893019,"seed":8980048,"detail":0},
{"piece":"berry","x":10.973066,"z":12.527969,"turn":1.05387,"scale":1.288003,"seed":948109,"detail":0},
{"piece":"shield","x":-16.52328,"z":16.637095,"turn":0.521695,"scale":2.240227,"seed":577557,"detail":0},
{"piece":"sapling","x":4.801386,"z":-16.105704,"turn":2.736304,"scale":1.806968,"seed":6437100,"detail":0},
{"piece":"sapling","x":15.628604,"z":-2.245646,"turn":0.478581,"scale":1.853303,"seed":575525,"detail":0},
{"piece":"sapling","x":-7.124994,"z":1.04204,"turn":5.783276,"scale":1.058305,"seed":976581,"detail":1},
{"piece":"grass","x":-15.205789,"z":11.922306,"turn":3.872729,"scale":1.299401,"seed":2757399,"detail":0},
{"piece":"rush","x":-12.015979,"z":-6.774237,"turn":4.297064,"scale":1.025296,"seed":8612813,"detail":0},
{"piece":"sapling","x":-0.109345,"z":14.710634,"turn":5.375957,"scale":1.962262,"seed":7726738,"detail":0},
{"piece":"fern","x":6.335593,"z":8.71108,"turn":5.440944,"scale":1.51785,"seed":1663986,"detail":0},
{"piece":"sapling","x":17.3612,"z":-11.671839,"turn":4.538321,"scale":1.371071,"seed":6554816,"detail":0},
{"piece":"berry","x":-10.406215,"z":1.345005,"turn":1.187319,"scale":1.487492,"seed":3301433,"detail":0},
{"piece":"fern","x":1.843494,"z":-18.080715,"turn":3.560675,"scale":2.101192,"seed":3504826,"detail":0},
{"piece":"shield","x":-7.583801,"z":6.677761,"turn":1.241243,"scale":2.168363,"seed":6649297,"detail":0},
{"piece":"fern","x":-4.092854,"z":15.811106,"turn":5.192097,"scale":1.795259,"seed":1193328,"detail":0},
{"piece":"boulder","x":-0.930265,"z":-13.052432,"turn":3.731606,"scale":1.305707,"seed":8279004,"detail":0},
{"piece":"boulder","x":15.667394,"z":6.285968,"turn":2.998961,"scale":2.071808,"seed":3012297,"detail":0},
{"piece":"fern","x":15.42324,"z":-17.004802,"turn":5.030087,"scale":1.94023,"seed":2573807,"detail":0},
{"piece":"rush","x":3.147682,"z":-9.997693,"turn":4.608027,"scale":1.790854,"seed":6711202,"detail":0},
{"piece":"grass","x":-6.108813,"z":17.261522,"turn":3.88441,"scale":1.78861,"seed":6197727,"detail":0},
{"piece":"berry","x":-10.336107,"z":7.806124,"turn":3.768274,"scale":1.291653,"seed":8808707,"detail":0},
{"piece":"bracken","x":7.444329,"z":-2.892235,"turn":6.052183,"scale":1.774434,"seed":5720823,"detail":1},
{"piece":"berry","x":7.39372,"z":10.408371,"turn":4.532082,"scale":1.885002,"seed":6973198,"detail":0},
{"piece":"fern","x":18.512278,"z":11.917452,"turn":0.093557,"scale":1.077028,"seed":5170565,"detail":0},
{"piece":"boulder","x":5.732565,"z":12.675436,"turn":6.261207,"scale":1.327728,"seed":6125370,"detail":0},
{"piece":"velvet","x":-15.951854,"z":-0.451454,"turn":2.474318,"scale":1.29888,"seed":8720704,"detail":0},
{"piece":"velvet","x":-16.838508,"z":15.442929,"turn":0.162263,"scale":2.035843,"seed":4223290,"detail":0},
{"piece":"grass","x":15.63982,"z":0.319499,"turn":4.085032,"scale":1.119313,"seed":35149,"detail":0},
{"piece":"sapling","x":16.620094,"z":10.682727,"turn":5.954299,"scale":1.301476,"seed":496207,"detail":0},
{"piece":"fern","x":-0.251681,"z":5.840006,"turn":1.605386,"scale":1.176224,"seed":255665,"detail":1},
{"piece":"shield","x":-15.106901,"z":-4.191927,"turn":3.780703,"scale":1.262693,"seed":8979397,"detail":0},
{"piece":"shield","x":-5.424726,"z":2.094681,"turn":6.043784,"scale":1.862509,"seed":3601767,"detail":1},
{"piece":"fern","x":-0.238529,"z":9.950321,"turn":1.252541,"scale":1.474624,"seed":3186767,"detail":1},
{"piece":"velvet","x":-11.124081,"z":6.742316,"turn":1.597179,"scale":1.360036,"seed":5493520,"detail":0},
{"piece":"velvet","x":-13.293706,"z":-3.591413,"turn":0.769092,"scale":1.121485,"seed":3855267,"detail":0},
{"piece":"shield","x":18.804686,"z":10.552999,"turn":4.137005,"scale":1.893889,"seed":1683367,"detail":0},
{"piece":"fern","x":1.903467,"z":7.152998,"turn":1.936986,"scale":2.145678,"seed":2964439,"detail":1},
{"piece":"boulder","x":7.671715,"z":-5.7254,"turn":1.415597,"scale":1.580596,"seed":2544302,"detail":0},
{"piece":"berry","x":-18.887636,"z":-17.929616,"turn":3.470624,"scale":1.890698,"seed":3937375,"detail":0},
{"piece":"berry","x":-13.587399,"z":-14.092966,"turn":2.981882,"scale":1.773652,"seed":5061422,"detail":0},
{"piece":"rush","x":-3.702692,"z":-10.457575,"turn":3.725589,"scale":1.225252,"seed":2342580,"detail":0},
{"piece":"bracken","x":14.972171,"z":-8.734576,"turn":1.174219,"scale":1.648527,"seed":4594562,"detail":0},
{"piece":"berry","x":0.639084,"z":-17.959923,"turn":5.583934,"scale":0.981519,"seed":6292854,"detail":0},
{"piece":"rush","x":-6.581179,"z":13.106387,"turn":5.681433,"scale":2.267881,"seed":7036260,"detail":0},
{"piece":"boulder","x":-6.957284,"z":-8.970954,"turn":4.980179,"scale":1.282445,"seed":8084466,"detail":0},
{"piece":"shield","x":17.650391,"z":-11.310498,"turn":0.692704,"scale":2.074756,"seed":2658319,"detail":0},
{"piece":"shield","x":16.584023,"z":-13.369252,"turn":3.421641,"scale":2.241959,"seed":8822361,"detail":0},
{"piece":"shield","x":18.205933,"z":17.739867,"turn":4.198232,"scale":1.655385,"seed":3010925,"detail":0},
{"piece":"fern","x":13.692742,"z":-6.658005,"turn":2.264781,"scale":1.276991,"seed":947264,"detail":0},
{"piece":"rush","x":-18.070001,"z":-4.009028,"turn":2.366137,"scale":0.949799,"seed":8780029,"detail":0},
{"piece":"rush","x":-5.559198,"z":1.201878,"turn":1.938922,"scale":2.058613,"seed":277473,"detail":1},
{"piece":"sapling","x":-7.989468,"z":-0.933682,"turn":4.361694,"scale":2.171257,"seed":5543307,"detail":1},
{"piece":"fern","x":18.775933,"z":-15.488262,"turn":6.104834,"scale":2.125569,"seed":1895788,"detail":0},
{"piece":"shield","x":-14.953276,"z":18.139623,"turn":3.207712,"scale":1.067457,"seed":5935652,"detail":0},
{"piece":"rush","x":-12.001447,"z":-5.44311,"turn":4.801081,"scale":1.17208,"seed":8433740,"detail":0},
{"piece":"rush","x":-8.897954,"z":16.028047,"turn":5.143749,"scale":2.076971,"seed":6036169,"detail":0},
{"piece":"boulder","x":15.098008,"z":-9.187143,"turn":3.555625,"scale":2.236826,"seed":3648592,"detail":0},
{"piece":"fern","x":-9.812815,"z":3.702757,"turn":5.87405,"scale":1.547752,"seed":6709236,"detail":0},
{"piece":"sapling","x":-18.249968,"z":-15.298086,"turn":3.163501,"scale":1.641167,"seed":818071,"detail":0},
{"piece":"bracken","x":-15.154167,"z":-5.902669,"turn":5.285863,"scale":1.145531,"seed":3824143,"detail":0},
{"piece":"fern","x":-7.599186,"z":-6.776023,"turn":2.252111,"scale":1.121688,"seed":414997,"detail":0},
{"piece":"bracken","x":-16.36027,"z":-7.424507,"turn":4.800051,"scale":1.560871,"seed":5546924,"detail":0},
{"piece":"bracken","x":2.996406,"z":13.621073,"turn":0.206102,"scale":1.380327,"seed":6283705,"detail":0},
{"piece":"grass","x":-13.19754,"z":7.234893,"turn":2.425006,"scale":2.073311,"seed":2858302,"detail":0},
{"piece":"grass","x":-13.833473,"z":-8.297182,"turn":5.663937,"scale":2.197605,"seed":8942058,"detail":0},
{"piece":"fern","x":0.777304,"z":10.319391,"turn":3.103608,"scale":2.129678,"seed":5721369,"detail":0},
{"piece":"shield","x":-16.782843,"z":11.266402,"turn":3.439732,"scale":1.084373,"seed":7120256,"detail":0},
{"piece":"boulder","x":-18.531153,"z":15.257877,"turn":0.726896,"scale":1.583897,"seed":8247528,"detail":0},
{"piece":"rush","x":-18.687527,"z":-18.147698,"turn":1.43393,"scale":1.612439,"seed":8644102,"detail":0},
{"piece":"velvet","x":-8.14018,"z":0.725901,"turn":1.580977,"scale":2.208422,"seed":3832296,"detail":1},
{"piece":"sapling","x":-1.507833,"z":11.335893,"turn":4.964955,"scale":1.418251,"seed":5082247,"detail":0},
{"piece":"bracken","x":-7.175362,"z":7.846858,"turn":4.675079,"scale":1.371719,"seed":674367,"detail":0},
{"piece":"boulder","x":14.225595,"z":-14.823749,"turn":4.137695,"scale":1.573087,"seed":1705864,"detail":0},
{"piece":"velvet","x":3.867821,"z":-12.234033,"turn":1.575324,"scale":1.808947,"seed":7343232,"detail":0},
{"piece":"bracken","x":-12.96096,"z":5.08849,"turn":5.454078,"scale":2.106445,"seed":7842620,"detail":0},
{"piece":"sapling","x":7.291749,"z":-10.845398,"turn":3.459568,"scale":2.050872,"seed":4992812,"detail":0},
{"piece":"berry","x":-10.366255,"z":9.742759,"turn":3.983171,"scale":1.823482,"seed":2224974,"detail":0},
{"piece":"velvet","x":-11.950033,"z":12.445358,"turn":1.619298,"scale":1.210695,"seed":6856287,"detail":0},
{"piece":"sapling","x":14.971256,"z":12.497177,"turn":1.03029,"scale":2.060056,"seed":5466764,"detail":0},
{"piece":"fern","x":-17.520713,"z":-8.966763,"turn":1.292027,"scale":1.230332,"seed":2463263,"detail":0},
{"piece":"grass","x":10.60584,"z":5.905159,"turn":1.824576,"scale":1.196082,"seed":761095,"detail":0},
{"piece":"rush","x":-5.060672,"z":10.681035,"turn":2.632565,"scale":1.009438,"seed":7836753,"detail":0},
{"piece":"sapling","x":7.259467,"z":1.313037,"turn":0.503951,"scale":1.215103,"seed":4370153,"detail":1},
{"piece":"rush","x":17.202621,"z":-12.705658,"turn":5.913719,"scale":1.380872,"seed":6599866,"detail":0},
{"piece":"velvet","x":9.403412,"z":-17.018079,"turn":2.237421,"scale":1.402413,"seed":3123341,"detail":0},
{"piece":"grass","x":17.421808,"z":10.021995,"turn":4.701748,"scale":1.328946,"seed":1488715,"detail":0},
{"piece":"berry","x":-16.280928,"z":12.898425,"turn":4.594423,"scale":2.287819,"seed":7050247,"detail":0},
{"piece":"boulder","x":-8.377153,"z":-12.878492,"turn":1.92919,"scale":1.221695,"seed":2450484,"detail":0},
{"piece":"bracken","x":-8.218916,"z":0.151368,"turn":0.111448,"scale":1.829219,"seed":3373104,"detail":1},
{"piece":"shield","x":18.254316,"z":13.238611,"turn":0.720506,"scale":1.769972,"seed":2979032,"detail":0},
{"piece":"sapling","x":13.53143,"z":16.365089,"turn":3.697579,"scale":2.179768,"seed":6669704,"detail":0},
{"piece":"velvet","x":11.358412,"z":10.996888,"turn":0.564154,"scale":1.348851,"seed":4261569,"detail":0},
{"piece":"rush","x":13.82602,"z":6.338816,"turn":4.099734,"scale":1.680295,"seed":8745382,"detail":0},
{"piece":"grass","x":-12.311792,"z":14.90893,"turn":4.890698,"scale":1.900425,"seed":2597108,"detail":0},
{"piece":"sapling","x":8.777772,"z":4.499882,"turn":2.560018,"scale":2.241996,"seed":6271964,"detail":1},
{"piece":"bracken","x":-14.988019,"z":-5.600194,"turn":0.365304,"scale":1.114141,"seed":829960,"detail":0},
{"piece":"fern","x":-15.041049,"z":-16.498704,"turn":3.163031,"scale":1.450547,"seed":1945877,"detail":0},
{"piece":"velvet","x":-13.065185,"z":-4.357994,"turn":2.417915,"scale":1.411326,"seed":4159676,"detail":0},
{"piece":"velvet","x":11.623484,"z":7.613228,"turn":2.64136,"scale":1.413017,"seed":2169387,"detail":0},
{"piece":"grass","x":10.874269,"z":-8.889067,"turn":6.129854,"scale":1.864381,"seed":4430648,"detail":0},
{"piece":"sapling","x":13.312831,"z":0.664147,"turn":2.282764,"scale":2.056804,"seed":1319566,"detail":0},
{"piece":"sapling","x":14.529476,"z":15.519366,"turn":2.17393,"scale":1.681625,"seed":3795074,"detail":0},
{"piece":"boulder","x":-15.975691,"z":0.490856,"turn":3.667605,"scale":1.324558,"seed":6573156,"detail":0},
{"piece":"boulder","x":-6.403041,"z":-9.821347,"turn":4.106686,"scale":2.134764,"seed":4253687,"detail":0},
{"piece":"grass","x":9.081318,"z":-1.978958,"turn":3.140863,"scale":1.207705,"seed":7492067,"detail":1},
{"piece":"fern","x":-4.032128,"z":-18.176928,"turn":1.490204,"scale":1.905964,"seed":152351,"detail":0},
{"piece":"sapling","x":-16.431434,"z":7.884358,"turn":3.80368,"scale":1.082552,"seed":3981414,"detail":0},
{"piece":"shield","x":-5.164358,"z":12.495809,"turn":6.036552,"scale":1.273688,"seed":2713009,"detail":0},
{"piece":"bracken","x":-15.127674,"z":-1.342802,"turn":5.790133,"scale":1.357234,"seed":2980482,"detail":0},
{"piece":"rush","x":-0.822983,"z":18.247048,"turn":3.343827,"scale":0.995181,"seed":2231546,"detail":0},
{"piece":"velvet","x":-18.214386,"z":11.462769,"turn":5.496877,"scale":1.584744,"seed":7701526,"detail":0},
{"piece":"rush","x":11.190975,"z":-17.391886,"turn":3.341115,"scale":1.908376,"seed":2162046,"detail":0},
{"piece":"sapling","x":-8.110162,"z":-10.118192,"turn":5.339762,"scale":1.199813,"seed":3946060,"detail":0},
{"piece":"berry","x":2.691751,"z":-7.110286,"turn":3.105865,"scale":1.522683,"seed":8975791,"detail":1},
{"piece":"fern","x":-10.520981,"z":-0.628173,"turn":3.917961,"scale":1.068778,"seed":8507433,"detail":0},
{"piece":"shield","x":-8.445218,"z":-17.754275,"turn":5.10101,"scale":1.184674,"seed":54440,"detail":0},
{"piece":"berry","x":-5.458583,"z":8.807419,"turn":3.033151,"scale":1.220891,"seed":4120610,"detail":0},
{"piece":"rush","x":7.129743,"z":1.640687,"turn":3.877041,"scale":2.235792,"seed":1066687,"detail":1},
{"piece":"boulder","x":-10.052652,"z":18.123379,"turn":5.551366,"scale":1.787945,"seed":8311059,"detail":0},
{"piece":"rush","x":-14.830689,"z":6.024963,"turn":5.858228,"scale":1.289522,"seed":5602197,"detail":0},
{"piece":"berry","x":8.202181,"z":0.337486,"turn":1.965709,"scale":1.879523,"seed":5267757,"detail":1},
{"piece":"boulder","x":8.419452,"z":-18.782825,"turn":5.178842,"scale":1.899656,"seed":7477527,"detail":0},
{"piece":"fern","x":0.405081,"z":14.016051,"turn":1.657848,"scale":2.068664,"seed":326250,"detail":0},
{"piece":"fern","x":0.059985,"z":-18.305942,"turn":4.848532,"scale":1.888225,"seed":5138826,"detail":0},
{"piece":"boulder","x":5.928081,"z":4.434041,"turn":0.905857,"scale":1.776183,"seed":4329434,"detail":0},
{"piece":"velvet","x":11.984259,"z":0.170931,"turn":0.085862,"scale":1.448256,"seed":7638384,"detail":0},
{"piece":"berry","x":8.326983,"z":10.005252,"turn":2.614887,"scale":1.450428,"seed":4282046,"detail":0},
{"piece":"shield","x":-6.156663,"z":11.137907,"turn":0.980045,"scale":0.98745,"seed":2139189,"detail":0},
{"piece":"shield","x":0.646586,"z":-5.332535,"turn":5.291381,"scale":1.009881,"seed":5022177,"detail":1},
{"piece":"sapling","x":14.638456,"z":-3.42232,"turn":3.382348,"scale":1.321747,"seed":3221012,"detail":0},
{"piece":"boulder","x":11.227128,"z":-8.556202,"turn":5.803673,"scale":1.468093,"seed":1319985,"detail":0},
{"piece":"sapling","x":-17.340143,"z":-15.290335,"turn":0.106087,"scale":1.968249,"seed":2457002,"detail":0},
{"piece":"bracken","x":-13.208214,"z":0.084517,"turn":1.251571,"scale":1.584888,"seed":2200426,"detail":0},
{"piece":"berry","x":5.368864,"z":-18.994512,"turn":6.12505,"scale":1.940438,"seed":8570284,"detail":0},
{"piece":"grass","x":16.105098,"z":17.903718,"turn":2.961213,"scale":1.544377,"seed":8995176,"detail":0},
{"piece":"shield","x":-12.508083,"z":-17.60424,"turn":2.819174,"scale":1.621724,"seed":2402934,"detail":0},
{"piece":"velvet","x":7.448055,"z":-0.550599,"turn":2.812145,"scale":1.006895,"seed":2828718,"detail":1},
{"piece":"fern","x":-10.705245,"z":-5.541574,"turn":1.721333,"scale":1.799842,"seed":7661101,"detail":0},
{"piece":"velvet","x":-14.491392,"z":-1.153823,"turn":2.885599,"scale":1.280421,"seed":8539563,"detail":0},
{"piece":"grass","x":-8.117112,"z":10.374576,"turn":2.862698,"scale":1.784578,"seed":4949944,"detail":0},
{"piece":"berry","x":-4.552376,"z":-18.986128,"turn":5.823445,"scale":1.068052,"seed":5838535,"detail":0},
{"piece":"shield","x":18.279611,"z":-3.868805,"turn":2.354067,"scale":1.86346,"seed":4873981,"detail":0},
{"piece":"fern","x":-6.789395,"z":-4.366625,"turn":3.388744,"scale":1.397788,"seed":4717519,"detail":1},
{"piece":"velvet","x":-15.132125,"z":8.986299,"turn":0.734717,"scale":1.103645,"seed":7499307,"detail":0},
{"piece":"bracken","x":7.369753,"z":2.287411,"turn":1.216158,"scale":2.050708,"seed":8235387,"detail":1},
{"piece":"rush","x":-11.53692,"z":-8.76592,"turn":4.130498,"scale":1.159151,"seed":1811354,"detail":0},
{"piece":"velvet","x":-9.77886,"z":-13.848214,"turn":5.867515,"scale":1.410322,"seed":2011807,"detail":0},
{"piece":"velvet","x":18.623991,"z":-5.018054,"turn":3.110776,"scale":1.863486,"seed":1949352,"detail":0},
{"piece":"grass","x":15.732807,"z":17.473626,"turn":4.970785,"scale":0.983844,"seed":7865884,"detail":0},
{"piece":"bracken","x":11.354936,"z":0.58548,"turn":1.580163,"scale":1.297134,"seed":8111010,"detail":0},
{"piece":"boulder","x":-9.482092,"z":-14.592607,"turn":3.029621,"scale":1.535355,"seed":6493905,"detail":0},
{"piece":"boulder","x":18.747325,"z":-3.071784,"turn":2.862537,"scale":2.1725,"seed":1145733,"detail":0},
{"piece":"boulder","x":-16.929453,"z":-4.999198,"turn":1.547852,"scale":2.008673,"seed":8219196,"detail":0},
{"piece":"shield","x":-9.01561,"z":15.306118,"turn":3.853463,"scale":1.093457,"seed":6333722,"detail":0},
{"piece":"grass","x":-4.781688,"z":-9.948115,"turn":2.132934,"scale":2.150042,"seed":1898293,"detail":0},
{"piece":"sapling","x":-17.077341,"z":-1.589201,"turn":1.564902,"scale":1.244724,"seed":1780264,"detail":0},
{"piece":"berry","x":-12.500382,"z":17.312572,"turn":5.095101,"scale":1.464808,"seed":3088868,"detail":0},
{"piece":"bracken","x":-2.97382,"z":-14.293935,"turn":3.003902,"scale":2.029234,"seed":7095684,"detail":0},
{"piece":"velvet","x":11.703462,"z":4.151813,"turn":1.829092,"scale":1.481467,"seed":2608246,"detail":0},
{"piece":"shield","x":-1.221369,"z":5.621792,"turn":3.042163,"scale":1.339437,"seed":2082193,"detail":1},
{"piece":"bracken","x":5.591852,"z":-15.00159,"turn":4.747062,"scale":1.291301,"seed":1707559,"detail":0},
{"piece":"bracken","x":-16.836195,"z":-5.535688,"turn":2.264535,"scale":1.437139,"seed":6433642,"detail":0},
{"piece":"bracken","x":10.195036,"z":15.183328,"turn":1.357944,"scale":1.909235,"seed":6152676,"detail":0},
{"piece":"grass","x":-18.46325,"z":-7.006663,"turn":3.930199,"scale":2.0742,"seed":2991391,"detail":0},
{"piece":"sapling","x":7.119538,"z":13.078712,"turn":5.262661,"scale":1.373008,"seed":3052262,"detail":0},
{"piece":"fern","x":-15.460526,"z":4.382135,"turn":3.285785,"scale":1.238949,"seed":4695807,"detail":0},
{"piece":"rush","x":-14.227933,"z":7.159688,"turn":2.691614,"scale":1.811656,"seed":6032422,"detail":0},
{"piece":"bracken","x":10.271727,"z":5.184591,"turn":0.052987,"scale":1.853017,"seed":1340944,"detail":0},
{"piece":"velvet","x":-17.713166,"z":-6.360827,"turn":5.483912,"scale":1.366338,"seed":263,"detail":0},
{"piece":"sapling","x":7.005856,"z":-12.699034,"turn":2.487856,"scale":1.036162,"seed":8271129,"detail":0},
{"piece":"grass","x":-10.304149,"z":-18.471924,"turn":0.038273,"scale":1.469483,"seed":1898166,"detail":0},
{"piece":"berry","x":-15.10348,"z":6.349834,"turn":2.249828,"scale":1.529022,"seed":1430621,"detail":0},
{"piece":"berry","x":6.646658,"z":14.851981,"turn":1.885816,"scale":1.373066,"seed":7796273,"detail":0},
{"piece":"bracken","x":-11.285608,"z":-5.80961,"turn":2.075859,"scale":1.382712,"seed":5789010,"detail":0},
{"piece":"rush","x":7.210184,"z":-16.424069,"turn":6.074433,"scale":1.238299,"seed":6185628,"detail":0},
{"piece":"sapling","x":-14.761725,"z":-13.523913,"turn":3.284037,"scale":1.370176,"seed":7744344,"detail":0},
{"piece":"grass","x":-16.512083,"z":9.273488,"turn":1.641801,"scale":1.188605,"seed":825834,"detail":0},
{"piece":"berry","x":-15.615088,"z":-18.586264,"turn":0.765051,"scale":1.632121,"seed":597797,"detail":0},
{"piece":"berry","x":-6.631435,"z":8.734599,"turn":1.20444,"scale":1.718621,"seed":3996516,"detail":0},
{"piece":"sapling","x":9.212673,"z":5.194244,"turn":2.765171,"scale":1.917239,"seed":5137503,"detail":0},
{"piece":"rush","x":7.097901,"z":17.826127,"turn":3.676846,"scale":1.092444,"seed":2685446,"detail":0},
{"piece":"grass","x":14.93623,"z":18.155652,"turn":4.0645,"scale":1.076465,"seed":1220547,"detail":0},
{"piece":"velvet","x":8.561147,"z":15.59718,"turn":0.689549,"scale":1.390267,"seed":1116358,"detail":0},
{"piece":"berry","x":9.048637,"z":-12.349033,"turn":0.207902,"scale":1.151708,"seed":363528,"detail":0},
{"piece":"boulder","x":12.955446,"z":-7.508739,"turn":0.136708,"scale":0.977212,"seed":6753459,"detail":0},
{"piece":"rush","x":16.124037,"z":-17.166259,"turn":1.9148,"scale":2.066621,"seed":4090146,"detail":0},
{"piece":"berry","x":-18.791847,"z":-10.515304,"turn":4.638581,"scale":1.785746,"seed":7718153,"detail":0},
{"piece":"shield","x":2.341371,"z":12.232215,"turn":1.508588,"scale":2.00177,"seed":7910790,"detail":0},
{"piece":"rush","x":-10.166984,"z":11.509491,"turn":3.315318,"scale":1.318884,"seed":7178175,"detail":0},
{"piece":"shield","x":8.884611,"z":14.215964,"turn":2.056218,"scale":1.132415,"seed":2762370,"detail":0},
{"piece":"fern","x":11.532853,"z":18.689615,"turn":5.950674,"scale":1.343727,"seed":3763325,"detail":0},
{"piece":"grass","x":-9.847144,"z":18.891929,"turn":5.825958,"scale":1.627363,"seed":1330059,"detail":0},
{"piece":"berry","x":1.787489,"z":12.964693,"turn":5.280034,"scale":1.294804,"seed":1896644,"detail":0},
{"piece":"rush","x":10.081664,"z":13.27502,"turn":4.346823,"scale":1.019026,"seed":7275555,"detail":0},
{"piece":"bracken","x":-12.824293,"z":-18.557946,"turn":4.094938,"scale":1.015538,"seed":7536126,"detail":0},
{"piece":"berry","x":-11.582091,"z":-9.239754,"turn":3.363895,"scale":1.789674,"seed":5727982,"detail":0},
{"piece":"fern","x":-8.778442,"z":0.583488,"turn":0.291285,"scale":2.157034,"seed":1845218,"detail":1},
{"piece":"rush","x":-17.908266,"z":-8.485476,"turn":5.08012,"scale":1.946943,"seed":2201149,"detail":0},
{"piece":"rush","x":-1.295748,"z":-5.472578,"turn":5.43996,"scale":1.78568,"seed":6263434,"detail":1},
{"piece":"velvet","x":7.592575,"z":18.706762,"turn":4.67207,"scale":1.325957,"seed":7918785,"detail":0},
{"piece":"berry","x":7.662036,"z":10.90396,"turn":0.369295,"scale":1.702385,"seed":6247065,"detail":0},
{"piece":"shield","x":-12.180058,"z":17.727465,"turn":3.998252,"scale":1.789337,"seed":6111243,"detail":0},
{"piece":"boulder","x":-14.657149,"z":13.873028,"turn":1.695554,"scale":1.641534,"seed":3639549,"detail":0},
{"piece":"fern","x":15.501157,"z":4.973289,"turn":4.362583,"scale":1.41191,"seed":6879100,"detail":0},
{"piece":"sapling","x":10.048922,"z":3.389911,"turn":2.165815,"scale":2.119388,"seed":6688341,"detail":0},
{"piece":"bracken","x":0.554491,"z":-10.539373,"turn":2.041458,"scale":2.151771,"seed":6499425,"detail":0},
{"piece":"bracken","x":18.435432,"z":11.952255,"turn":0.470949,"scale":2.137844,"seed":2482835,"detail":0},
{"piece":"shield","x":-15.314985,"z":16.816932,"turn":1.896671,"scale":1.404046,"seed":3646906,"detail":0},
{"piece":"rush","x":-7.145759,"z":9.076712,"turn":0.71388,"scale":1.282316,"seed":5385055,"detail":0},
{"piece":"fern","x":-11.426632,"z":-2.759612,"turn":2.888344,"scale":1.696159,"seed":4011564,"detail":0},
{"piece":"sapling","x":-13.691583,"z":-7.91988,"turn":1.135261,"scale":1.752811,"seed":2804270,"detail":0},
{"piece":"boulder","x":-8.718465,"z":-15.946319,"turn":3.787059,"scale":2.143323,"seed":1162308,"detail":0},
{"piece":"bracken","x":-8.301122,"z":9.981269,"turn":1.632564,"scale":2.153693,"seed":507223,"detail":0},
{"piece":"velvet","x":-14.632303,"z":3.199593,"turn":2.227057,"scale":1.653922,"seed":2764214,"detail":0},
{"piece":"bracken","x":-8.163267,"z":-10.10729,"turn":5.98429,"scale":1.415886,"seed":3921202,"detail":0},
{"piece":"fern","x":17.895583,"z":15.785683,"turn":3.337121,"scale":1.556907,"seed":5646024,"detail":0},
{"piece":"grass","x":13.835183,"z":0.08665,"turn":2.134583,"scale":1.670684,"seed":3941342,"detail":0},
{"piece":"rush","x":14.414348,"z":-17.533367,"turn":6.172604,"scale":1.170039,"seed":679368,"detail":0},
{"piece":"sapling","x":14.928024,"z":-4.042679,"turn":4.847902,"scale":2.036481,"seed":7176360,"detail":0},
{"piece":"bracken","x":-10.999453,"z":-8.457879,"turn":5.955292,"scale":0.998174,"seed":1605259,"detail":0},
{"piece":"shield","x":-18.097436,"z":-15.737548,"turn":5.186622,"scale":1.88807,"seed":5036148,"detail":0},
{"piece":"velvet","x":-15.544052,"z":8.386451,"turn":5.744709,"scale":2.263423,"seed":5162858,"detail":0},
{"piece":"rush","x":-5.568012,"z":-18.488018,"turn":5.687058,"scale":1.698602,"seed":4223008,"detail":0},
{"piece":"shield","x":18.439128,"z":3.405924,"turn":2.130472,"scale":1.1217,"seed":7329849,"detail":0},
{"piece":"rush","x":-15.373883,"z":-12.975235,"turn":1.332678,"scale":1.937457,"seed":2072090,"detail":0},
{"piece":"bracken","x":-12.101491,"z":17.591711,"turn":2.286235,"scale":1.513761,"seed":1575275,"detail":0},
{"piece":"rush","x":-12.183081,"z":15.870416,"turn":0.720676,"scale":1.423643,"seed":5463126,"detail":0},
{"piece":"bracken","x":-15.208532,"z":10.450877,"turn":4.479974,"scale":1.689958,"seed":3224294,"detail":0},
{"piece":"rush","x":-18.585904,"z":-4.421951,"turn":0.995208,"scale":1.22476,"seed":6104354,"detail":0},
{"piece":"fern","x":18.540625,"z":-17.443983,"turn":0.155568,"scale":1.66461,"seed":5037010,"detail":0},
{"piece":"bracken","x":-9.408977,"z":-5.875332,"turn":4.616126,"scale":1.456541,"seed":3505345,"detail":0},
{"piece":"fern","x":9.287799,"z":14.892757,"turn":4.741757,"scale":1.58724,"seed":7518834,"detail":0},
{"piece":"shield","x":11.682645,"z":15.55735,"turn":0.050041,"scale":1.155613,"seed":6437953,"detail":0},
{"piece":"shield","x":16.702844,"z":-3.850152,"turn":6.136206,"scale":1.789795,"seed":3915686,"detail":0},
{"piece":"grass","x":3.378202,"z":-16.136369,"turn":2.868336,"scale":2.277573,"seed":4584950,"detail":0},
{"piece":"grass","x":15.125941,"z":15.525204,"turn":5.718763,"scale":2.121848,"seed":2730000,"detail":0},
{"piece":"velvet","x":-10.341221,"z":-18.094916,"turn":0.399465,"scale":1.751718,"seed":8801630,"detail":0},
{"piece":"rush","x":3.831464,"z":7.30357,"turn":5.242207,"scale":1.114923,"seed":938558,"detail":1},
{"piece":"berry","x":-9.088854,"z":6.913496,"turn":3.259727,"scale":1.502072,"seed":7728219,"detail":0},
{"piece":"fern","x":-11.900971,"z":-17.302502,"turn":2.072833,"scale":2.190395,"seed":40162,"detail":0},
{"piece":"bracken","x":4.185295,"z":-14.101536,"turn":3.843922,"scale":2.28448,"seed":5273310,"detail":0},
{"piece":"velvet","x":14.898474,"z":-14.3184,"turn":6.006854,"scale":1.971911,"seed":7752239,"detail":0},
{"piece":"shield","x":-3.801207,"z":17.046765,"turn":2.496573,"scale":1.724663,"seed":248025,"detail":0},
{"piece":"velvet","x":15.586992,"z":-8.480018,"turn":0.322315,"scale":1.742056,"seed":1744799,"detail":0},
{"piece":"berry","x":-6.568523,"z":-9.784924,"turn":5.314171,"scale":1.29612,"seed":7791738,"detail":0},
{"piece":"fern","x":17.082287,"z":-6.530045,"turn":0.6556,"scale":2.024254,"seed":2762706,"detail":0},
{"piece":"velvet","x":-10.146625,"z":2.093362,"turn":1.894667,"scale":2.058513,"seed":3984435,"detail":0},
{"piece":"bracken","x":-6.003836,"z":1.509289,"turn":0.24962,"scale":1.168672,"seed":5842635,"detail":1},
{"piece":"grass","x":-6.035602,"z":-15.923608,"turn":4.539703,"scale":1.751337,"seed":8596386,"detail":0},
{"piece":"shield","x":10.405029,"z":-8.333187,"turn":0.146235,"scale":1.120678,"seed":852922,"detail":0},
{"piece":"shield","x":12.735247,"z":-10.392283,"turn":0.585309,"scale":2.252677,"seed":4992351,"detail":0},
{"piece":"rush","x":-14.740365,"z":11.253375,"turn":5.744433,"scale":1.60688,"seed":2376064,"detail":0},
{"piece":"grass","x":-17.316871,"z":9.805252,"turn":1.812363,"scale":1.026043,"seed":906982,"detail":0},
{"piece":"boulder","x":-15.886815,"z":8.499616,"turn":2.200953,"scale":1.037539,"seed":5864610,"detail":0},
{"piece":"velvet","x":-17.428343,"z":13.672953,"turn":4.190312,"scale":1.320012,"seed":2256686,"detail":0},
{"piece":"grass","x":-8.612799,"z":-18.287103,"turn":5.411366,"scale":1.703752,"seed":8671099,"detail":0},
{"piece":"rush","x":-15.162737,"z":-8.872616,"turn":0.031603,"scale":1.337708,"seed":5231560,"detail":0},
{"piece":"bracken","x":7.913182,"z":-6.132786,"turn":0.916411,"scale":2.054103,"seed":5722437,"detail":0},
{"piece":"shield","x":-5.001936,"z":8.208986,"turn":0.291812,"scale":2.01451,"seed":8729233,"detail":1},
{"piece":"sapling","x":9.142973,"z":10.631764,"turn":1.049255,"scale":1.52524,"seed":8071526,"detail":0},
{"piece":"berry","x":12.196054,"z":-17.458102,"turn":2.800421,"scale":0.991059,"seed":5734209,"detail":0},
{"piece":"fern","x":16.387999,"z":-11.420219,"turn":0.44797,"scale":1.696232,"seed":6707247,"detail":0},
{"piece":"grass","x":-18.823428,"z":-3.959905,"turn":3.648134,"scale":1.987845,"seed":6881997,"detail":0},
{"piece":"rush","x":-4.443872,"z":-8.145639,"turn":5.417876,"scale":1.151559,"seed":6950321,"detail":1},
{"piece":"boulder","x":7.412766,"z":-18.472127,"turn":2.676094,"scale":1.072934,"seed":8031873,"detail":0},
{"piece":"bracken","x":-1.691815,"z":-10.605964,"turn":3.716539,"scale":1.835816,"seed":6584029,"detail":0},
{"piece":"rush","x":-8.505789,"z":-15.810376,"turn":2.549646,"scale":1.800762,"seed":2341931,"detail":0},
{"piece":"berry","x":17.873471,"z":-18.120052,"turn":4.783522,"scale":1.701916,"seed":5431717,"detail":0},
{"piece":"fern","x":13.438123,"z":14.70359,"turn":2.766833,"scale":1.034835,"seed":1186725,"detail":0},
{"piece":"shield","x":4.366119,"z":6.715521,"turn":0.700791,"scale":2.182431,"seed":3647466,"detail":1},
{"piece":"shield","x":0.414972,"z":7.526589,"turn":1.417249,"scale":1.439847,"seed":3111998,"detail":1},
{"piece":"grass","x":-14.097114,"z":-16.472043,"turn":2.737626,"scale":1.526487,"seed":2293314,"detail":0},
{"piece":"bracken","x":11.645205,"z":-14.95799,"turn":4.107777,"scale":1.77765,"seed":3302338,"detail":0},
{"piece":"grass","x":-6.897038,"z":0.026197,"turn":3.206907,"scale":0.988129,"seed":1352508,"detail":1},
{"piece":"bracken","x":-16.481147,"z":17.220029,"turn":3.870509,"scale":1.213899,"seed":666985,"detail":0},
{"piece":"bracken","x":17.209826,"z":-1.520658,"turn":2.798565,"scale":2.171567,"seed":4776494,"detail":0},
{"piece":"berry","x":-15.251781,"z":8.555406,"turn":5.870895,"scale":1.627528,"seed":6159890,"detail":0},
{"piece":"fern","x":14.514583,"z":2.02679,"turn":2.193198,"scale":1.029917,"seed":2762943,"detail":0},
{"piece":"bracken","x":16.60862,"z":12.000127,"turn":2.756173,"scale":1.861568,"seed":8942076,"detail":0},
{"piece":"velvet","x":3.002855,"z":15.356867,"turn":6.064215,"scale":1.167646,"seed":6669382,"detail":0},
{"piece":"bracken","x":12.391484,"z":-16.609009,"turn":5.607647,"scale":1.431072,"seed":8512621,"detail":0},
{"piece":"berry","x":-5.527102,"z":0.802436,"turn":1.824949,"scale":2.200226,"seed":8221111,"detail":1},
{"piece":"velvet","x":17.032183,"z":1.09949,"turn":4.203711,"scale":1.927244,"seed":8240653,"detail":0},
{"piece":"rush","x":13.988204,"z":16.905374,"turn":3.581194,"scale":1.074594,"seed":4699147,"detail":0},
{"piece":"boulder","x":-17.179979,"z":-18.014664,"turn":2.469797,"scale":1.565446,"seed":2502251,"detail":0},
{"piece":"boulder","x":10.128527,"z":-10.216396,"turn":1.546185,"scale":1.63763,"seed":1556211,"detail":0},
{"piece":"boulder","x":17.357966,"z":-2.761168,"turn":0.052612,"scale":1.055899,"seed":8348063,"detail":0},
{"piece":"grass","x":-4.979413,"z":8.210329,"turn":2.430179,"scale":2.048876,"seed":6377211,"detail":1},
{"piece":"sapling","x":-14.624055,"z":11.148837,"turn":2.52083,"scale":2.218243,"seed":3917470,"detail":0},
{"piece":"berry","x":4.852113,"z":-14.334065,"turn":5.279822,"scale":1.143313,"seed":8451978,"detail":0},
{"piece":"velvet","x":13.004108,"z":-15.1257,"turn":4.72364,"scale":1.340767,"seed":8215868,"detail":0},
{"piece":"fern","x":-0.070219,"z":-16.524547,"turn":0.349762,"scale":2.244685,"seed":1459891,"detail":0},
{"piece":"rush","x":-10.703274,"z":-13.491964,"turn":0.107677,"scale":1.618959,"seed":1795138,"detail":0},
{"piece":"fern","x":4.463685,"z":7.77126,"turn":2.789104,"scale":1.643717,"seed":1456341,"detail":1},
{"piece":"sapling","x":-4.908625,"z":-13.084863,"turn":5.112966,"scale":1.649135,"seed":3537357,"detail":0},
{"piece":"grass","x":-12.355247,"z":-8.368972,"turn":2.413097,"scale":0.944665,"seed":8602148,"detail":0},
{"piece":"shield","x":-12.905692,"z":14.718879,"turn":2.334521,"scale":1.289876,"seed":6953957,"detail":0},
{"piece":"grass","x":12.06989,"z":-0.483591,"turn":1.781804,"scale":1.473395,"seed":2018604,"detail":0},
{"piece":"fern","x":-9.87213,"z":15.085308,"turn":2.957295,"scale":1.809024,"seed":2906181,"detail":0},
{"piece":"grass","x":12.515967,"z":3.303504,"turn":0.893465,"scale":1.417669,"seed":5526947,"detail":0},
{"piece":"grass","x":-16.333813,"z":-12.616034,"turn":2.906135,"scale":2.091239,"seed":861513,"detail":0},
{"piece":"rush","x":2.928221,"z":-9.34689,"turn":5.084714,"scale":1.910351,"seed":4280359,"detail":1},
{"piece":"rush","x":3.201035,"z":17.571289,"turn":2.478472,"scale":1.547455,"seed":6954862,"detail":0},
{"piece":"velvet","x":12.612979,"z":10.463448,"turn":0.542672,"scale":1.439638,"seed":1515743,"detail":0},
{"piece":"grass","x":-10.493916,"z":-10.636226,"turn":3.838742,"scale":2.101147,"seed":3852770,"detail":0},
{"piece":"shield","x":14.686773,"z":18.427302,"turn":2.990294,"scale":2.164506,"seed":123706,"detail":0},
{"piece":"boulder","x":-14.176113,"z":14.514835,"turn":3.127601,"scale":1.906098,"seed":6163496,"detail":0},
{"piece":"velvet","x":14.907221,"z":-2.720438,"turn":5.416373,"scale":1.079868,"seed":2785231,"detail":0},
{"piece":"shield","x":-12.876287,"z":-12.064076,"turn":0.069017,"scale":2.078089,"seed":3093099,"detail":0},
{"piece":"velvet","x":9.08888,"z":-16.788135,"turn":5.408999,"scale":1.11285,"seed":89574,"detail":0},
{"piece":"berry","x":0.470366,"z":-5.498035,"turn":0.974943,"scale":1.924037,"seed":8788470,"detail":1},
{"piece":"fern","x":3.037923,"z":13.986313,"turn":1.597999,"scale":1.280608,"seed":7286756,"detail":0},
{"piece":"shield","x":7.416095,"z":9.815103,"turn":1.886453,"scale":1.414104,"seed":6290944,"detail":0},
{"piece":"fern","x":4.727715,"z":9.037182,"turn":4.72509,"scale":1.258402,"seed":7994074,"detail":0},
{"piece":"boulder","x":6.771798,"z":1.714091,"turn":3.468758,"scale":1.461747,"seed":2831291,"detail":0},
{"piece":"rush","x":7.004986,"z":-0.627643,"turn":3.102255,"scale":1.529551,"seed":1551330,"detail":1},
{"piece":"rush","x":-18.766961,"z":-1.60572,"turn":2.591387,"scale":1.29826,"seed":4642594,"detail":0},
{"piece":"shield","x":-4.266184,"z":-15.2718,"turn":5.153744,"scale":1.387657,"seed":1107623,"detail":0},
{"piece":"shield","x":0.857214,"z":-11.504398,"turn":4.622326,"scale":1.511046,"seed":7101882,"detail":0},
{"piece":"bracken","x":9.862471,"z":-18.179959,"turn":5.524274,"scale":2.066215,"seed":1282464,"detail":0},
{"piece":"fern","x":-13.497393,"z":-15.858677,"turn":4.67401,"scale":1.205651,"seed":4481276,"detail":0},
{"piece":"rush","x":-15.686235,"z":-12.957485,"turn":1.090199,"scale":2.119656,"seed":4693166,"detail":0},
{"piece":"rush","x":-0.196687,"z":-12.818663,"turn":1.397887,"scale":1.966689,"seed":6551931,"detail":0},
{"piece":"sapling","x":8.445444,"z":5.864747,"turn":0.485262,"scale":2.029383,"seed":3981969,"detail":0},
{"piece":"grass","x":-4.659158,"z":-16.749568,"turn":0.595208,"scale":1.661678,"seed":253915,"detail":0},
{"piece":"velvet","x":-16.457573,"z":-13.439501,"turn":2.545648,"scale":1.872541,"seed":35272,"detail":0},
{"piece":"bracken","x":-3.807181,"z":-6.466858,"turn":2.508844,"scale":2.267322,"seed":1332588,"detail":1},
{"piece":"boulder","x":-15.891838,"z":-10.718672,"turn":0.503794,"scale":1.548355,"seed":1763772,"detail":0},
{"piece":"sapling","x":6.867972,"z":-7.14581,"turn":4.421895,"scale":1.270762,"seed":4032899,"detail":1},
{"piece":"velvet","x":15.431112,"z":-11.8082,"turn":2.765161,"scale":1.992918,"seed":6341253,"detail":0},
{"piece":"shield","x":8.091957,"z":-4.774655,"turn":0.867724,"scale":1.104361,"seed":5206697,"detail":1},
{"piece":"boulder","x":-14.469202,"z":17.782776,"turn":2.089606,"scale":1.057029,"seed":5976676,"detail":0},
{"piece":"rush","x":9.190787,"z":5.195986,"turn":5.317449,"scale":1.892632,"seed":5086900,"detail":0},
{"piece":"sapling","x":1.946713,"z":-8.652763,"turn":4.505711,"scale":1.816907,"seed":7780135,"detail":1},
{"piece":"sapling","x":-16.820868,"z":-5.611587,"turn":4.124279,"scale":1.209417,"seed":5388948,"detail":0},
{"piece":"velvet","x":14.287408,"z":-18.597661,"turn":3.303435,"scale":1.801027,"seed":4048839,"detail":0},
{"piece":"boulder","x":-9.148532,"z":17.096054,"turn":4.881798,"scale":2.177171,"seed":3112508,"detail":0},
{"piece":"bracken","x":-12.042242,"z":-1.052521,"turn":5.708545,"scale":1.889027,"seed":1308979,"detail":0},
{"piece":"boulder","x":7.321734,"z":-6.599006,"turn":2.037629,"scale":1.684451,"seed":864107,"detail":0},
{"piece":"grass","x":12.93848,"z":15.02783,"turn":0.748461,"scale":1.755327,"seed":8825674,"detail":0},
{"piece":"rush","x":17.093146,"z":10.351558,"turn":0.387811,"scale":1.265251,"seed":7758734,"detail":0},
{"piece":"velvet","x":-10.837009,"z":-0.087592,"turn":3.003332,"scale":1.107438,"seed":8783211,"detail":0},
{"piece":"sapling","x":8.515169,"z":7.736548,"turn":5.269683,"scale":2.147396,"seed":8315188,"detail":0},
{"piece":"berry","x":-8.328267,"z":6.491372,"turn":3.566425,"scale":2.235982,"seed":2881073,"detail":0},
{"piece":"berry","x":-1.512529,"z":10.498354,"turn":0.239595,"scale":1.983569,"seed":4546977,"detail":0},
{"piece":"sapling","x":-10.549303,"z":4.066864,"turn":3.751476,"scale":1.603422,"seed":3122123,"detail":0},
{"piece":"bracken","x":11.104915,"z":10.469953,"turn":1.512988,"scale":2.216367,"seed":5414819,"detail":0},
{"piece":"velvet","x":-3.373926,"z":-18.493877,"turn":5.084089,"scale":2.207188,"seed":5753173,"detail":0},
{"piece":"berry","x":-13.967547,"z":17.668013,"turn":2.681582,"scale":1.573803,"seed":3225842,"detail":0},
{"piece":"bracken","x":3.402199,"z":-9.102455,"turn":1.255847,"scale":2.153965,"seed":6262246,"detail":1},
{"piece":"rush","x":15.356125,"z":-11.231863,"turn":5.320476,"scale":1.284337,"seed":8896692,"detail":0},
{"piece":"shield","x":13.627256,"z":16.991903,"turn":0.503016,"scale":1.926091,"seed":4869013,"detail":0},
{"piece":"sapling","x":-2.655989,"z":-18.89481,"turn":1.116619,"scale":1.151909,"seed":7046504,"detail":0},
{"piece":"fern","x":-13.45113,"z":18.279495,"turn":4.082896,"scale":1.028245,"seed":6755893,"detail":0},
{"piece":"fern","x":-11.789436,"z":14.198748,"turn":5.057934,"scale":2.117414,"seed":2864250,"detail":0},
{"piece":"bracken","x":4.877595,"z":6.978679,"turn":1.451697,"scale":1.229025,"seed":7020993,"detail":1},
{"piece":"boulder","x":-5.265575,"z":15.022937,"turn":5.253123,"scale":1.905924,"seed":1539290,"detail":0},
{"piece":"grass","x":18.1589,"z":12.945101,"turn":2.102046,"scale":1.314136,"seed":6974999,"detail":0},
{"piece":"grass","x":-9.109503,"z":-0.752665,"turn":3.500883,"scale":1.126307,"seed":865322,"detail":1},
{"piece":"velvet","x":-18.688807,"z":6.204619,"turn":5.485165,"scale":1.280536,"seed":2815832,"detail":0},
{"piece":"berry","x":-15.648065,"z":-16.769899,"turn":4.442326,"scale":1.700942,"seed":426994,"detail":0},
{"piece":"fern","x":-16.941098,"z":-15.026681,"turn":5.938291,"scale":1.561015,"seed":966608,"detail":0},
{"piece":"rush","x":12.416564,"z":11.030878,"turn":5.154882,"scale":1.766607,"seed":228703,"detail":0},
{"piece":"shield","x":-6.427854,"z":5.824413,"turn":0.76867,"scale":1.199536,"seed":4267944,"detail":1},
{"piece":"sapling","x":12.90345,"z":13.066494,"turn":3.309809,"scale":1.061121,"seed":8504013,"detail":0},
{"piece":"fern","x":7.14761,"z":-13.937802,"turn":6.126106,"scale":1.990821,"seed":7172075,"detail":0},
{"piece":"fern","x":-8.362931,"z":-12.813613,"turn":5.517634,"scale":1.87185,"seed":1677484,"detail":0},
{"piece":"rush","x":-13.498314,"z":10.001418,"turn":2.110799,"scale":1.072086,"seed":6867461,"detail":0},
{"piece":"shield","x":-12.280835,"z":3.303848,"turn":3.555477,"scale":2.215726,"seed":7914454,"detail":0},
{"piece":"sapling","x":-11.396212,"z":-18.31362,"turn":2.400249,"scale":1.195911,"seed":3223391,"detail":0},
{"piece":"rush","x":6.752469,"z":12.134005,"turn":4.199266,"scale":1.790936,"seed":4469849,"detail":0},
{"piece":"shield","x":9.474775,"z":-3.706468,"turn":4.112119,"scale":2.073338,"seed":4419144,"detail":0},
{"piece":"rush","x":13.423718,"z":7.139312,"turn":5.875333,"scale":1.356223,"seed":726369,"detail":0},
{"piece":"velvet","x":6.271909,"z":16.71983,"turn":5.978356,"scale":1.000825,"seed":4259762,"detail":0},
{"piece":"grass","x":-5.474813,"z":14.218886,"turn":2.721861,"scale":1.86838,"seed":7826425,"detail":0},
{"piece":"berry","x":-18.023249,"z":-6.440091,"turn":3.737938,"scale":2.187372,"seed":6538090,"detail":0},
{"piece":"sapling","x":-12.959321,"z":9.922915,"turn":0.257578,"scale":1.013434,"seed":6762825,"detail":0},
{"piece":"sapling","x":16.652716,"z":-10.49194,"turn":0.609719,"scale":1.881698,"seed":7288043,"detail":0},
{"piece":"shield","x":2.666557,"z":-13.001086,"turn":5.071739,"scale":1.821125,"seed":702201,"detail":0},
{"piece":"rush","x":-6.433392,"z":-15.346963,"turn":6.04983,"scale":1.968337,"seed":3446999,"detail":0},
{"piece":"grass","x":-15.744773,"z":-17.281295,"turn":4.827028,"scale":1.149749,"seed":5008495,"detail":0},
{"piece":"berry","x":-1.106436,"z":-8.798049,"turn":5.667161,"scale":1.33505,"seed":4818372,"detail":1},
{"piece":"sapling","x":-1.366451,"z":-13.53227,"turn":1.392736,"scale":1.831384,"seed":7116195,"detail":0},
{"piece":"shield","x":8.843726,"z":4.511719,"turn":5.345386,"scale":1.161202,"seed":6559478,"detail":1},
{"piece":"rush","x":-2.461931,"z":14.076357,"turn":1.582177,"scale":1.71541,"seed":3670016,"detail":0},
{"piece":"fern","x":-7.185612,"z":-16.617661,"turn":3.970459,"scale":1.851092,"seed":5811486,"detail":0},
{"piece":"bracken","x":15.901815,"z":17.088996,"turn":4.215838,"scale":1.968689,"seed":1084515,"detail":0},
{"piece":"grass","x":-17.70471,"z":8.051342,"turn":0.418439,"scale":2.140946,"seed":7776664,"detail":0},
{"piece":"rush","x":-5.187679,"z":4.063969,"turn":1.151307,"scale":1.849751,"seed":8352437,"detail":1},
{"piece":"sapling","x":-9.040137,"z":-0.229796,"turn":2.695582,"scale":1.247734,"seed":2051584,"detail":1},
{"piece":"rush","x":-11.038582,"z":-0.551821,"turn":4.142682,"scale":2.099656,"seed":5384932,"detail":0},
{"piece":"sapling","x":-0.785366,"z":15.317536,"turn":4.757707,"scale":2.049774,"seed":938697,"detail":0},
{"piece":"grass","x":-1.10681,"z":-16.637833,"turn":4.489817,"scale":1.302632,"seed":1889863,"detail":0},
{"piece":"grass","x":16.907053,"z":6.821194,"turn":2.906666,"scale":2.040805,"seed":7260701,"detail":0},
{"piece":"bracken","x":-15.073545,"z":8.635356,"turn":4.853799,"scale":2.037542,"seed":7044181,"detail":0},
{"piece":"grass","x":-2.429811,"z":-16.150748,"turn":4.644382,"scale":2.180958,"seed":897787,"detail":0},
{"piece":"sapling","x":8.632258,"z":7.175995,"turn":1.828506,"scale":1.330141,"seed":6136759,"detail":0},
{"piece":"shield","x":-0.525418,"z":-13.897494,"turn":2.728782,"scale":1.285694,"seed":8523485,"detail":0},
{"piece":"bracken","x":13.479524,"z":-13.329694,"turn":5.81021,"scale":1.291119,"seed":4847999,"detail":0},
{"piece":"velvet","x":14.200623,"z":-12.052744,"turn":4.446362,"scale":2.060464,"seed":7398639,"detail":0},
{"piece":"shield","x":10.848578,"z":14.396946,"turn":2.994461,"scale":1.276082,"seed":6629175,"detail":0},
{"piece":"boulder","x":14.580641,"z":-5.32328,"turn":1.933175,"scale":1.044612,"seed":6087314,"detail":0},
{"piece":"bracken","x":18.374067,"z":8.836695,"turn":3.385254,"scale":1.268827,"seed":2671374,"detail":0},
{"piece":"shield","x":11.476051,"z":0.914063,"turn":0.191666,"scale":1.98711,"seed":5508407,"detail":0},
{"piece":"rush","x":-4.805209,"z":5.535626,"turn":4.769855,"scale":2.034796,"seed":7357168,"detail":1},
{"piece":"velvet","x":15.92814,"z":7.746889,"turn":3.867951,"scale":1.511113,"seed":6771382,"detail":0},
{"piece":"shield","x":12.97763,"z":6.014413,"turn":3.339121,"scale":1.630598,"seed":2573503,"detail":0},
{"piece":"grass","x":7.925796,"z":-13.195818,"turn":2.476137,"scale":1.827325,"seed":5013595,"detail":0},
{"piece":"grass","x":-9.318751,"z":-6.052735,"turn":0.086063,"scale":1.62756,"seed":350606,"detail":0},
{"piece":"grass","x":-8.581653,"z":-12.855536,"turn":2.370532,"scale":2.016508,"seed":3202341,"detail":0},
{"piece":"fern","x":16.602413,"z":-3.154469,"turn":4.004174,"scale":1.011296,"seed":8282675,"detail":0},
{"piece":"rush","x":-7.321026,"z":1.511748,"turn":6.03099,"scale":1.41421,"seed":3561340,"detail":1},
{"piece":"boulder","x":11.854583,"z":13.572692,"turn":0.599781,"scale":1.032057,"seed":7785355,"detail":0},
{"piece":"berry","x":-5.11709,"z":11.214807,"turn":3.401212,"scale":2.120529,"seed":7217539,"detail":0},
{"piece":"bracken","x":-18.31226,"z":-11.905207,"turn":5.069255,"scale":2.196428,"seed":3537901,"detail":0},
{"piece":"grass","x":-1.49598,"z":-6.111281,"turn":5.075526,"scale":1.343454,"seed":4885210,"detail":1},
{"piece":"bracken","x":12.552298,"z":-17.994366,"turn":5.515137,"scale":2.043273,"seed":7654601,"detail":0},
{"piece":"grass","x":-1.672799,"z":-14.497126,"turn":1.328548,"scale":1.333252,"seed":4224529,"detail":0},
{"piece":"fern","x":-4.221601,"z":16.156582,"turn":6.187244,"scale":1.885814,"seed":6908267,"detail":0},
{"piece":"velvet","x":15.577842,"z":4.611061,"turn":3.857329,"scale":1.57762,"seed":2938346,"detail":0},
{"piece":"shield","x":17.817009,"z":13.341487,"turn":0.017026,"scale":1.092483,"seed":2303428,"detail":0},
{"piece":"boulder","x":10.230336,"z":-12.460021,"turn":0.449842,"scale":1.374384,"seed":4321183,"detail":0},
{"piece":"boulder","x":0.75695,"z":-8.76366,"turn":3.192967,"scale":1.210329,"seed":2288888,"detail":0},
{"piece":"boulder","x":11.34463,"z":-0.849339,"turn":2.049091,"scale":2.219942,"seed":6193701,"detail":0},
{"piece":"grass","x":-15.377319,"z":-0.046265,"turn":1.399644,"scale":1.940121,"seed":4438656,"detail":0},
{"piece":"shield","x":-8.606434,"z":18.27352,"turn":2.337402,"scale":2.057264,"seed":8992517,"detail":0},
{"piece":"bracken","x":14.118407,"z":17.927218,"turn":5.105884,"scale":2.164278,"seed":220472,"detail":0},
{"piece":"shield","x":16.543721,"z":0.815511,"turn":0.277906,"scale":1.07466,"seed":3876794,"detail":0},
{"piece":"bracken","x":-17.54224,"z":16.195257,"turn":2.821509,"scale":1.661287,"seed":3253200,"detail":0},
{"piece":"sapling","x":-15.035597,"z":-4.190109,"turn":3.755412,"scale":1.805416,"seed":2189961,"detail":0},
{"piece":"berry","x":-15.401308,"z":14.426492,"turn":2.576346,"scale":1.090766,"seed":1443224,"detail":0},
{"piece":"fern","x":-0.872718,"z":-9.239419,"turn":0.330682,"scale":1.187404,"seed":6068404,"detail":1},
{"piece":"velvet","x":7.4788,"z":8.594034,"turn":3.144773,"scale":1.615062,"seed":74481,"detail":0},
{"piece":"velvet","x":11.807714,"z":-1.841648,"turn":5.934882,"scale":1.166706,"seed":8608379,"detail":0},
{"piece":"sapling","x":14.386257,"z":-7.229094,"turn":1.336202,"scale":1.994061,"seed":8747613,"detail":0},
{"piece":"fern","x":-7.161893,"z":-10.55095,"turn":2.237401,"scale":1.531247,"seed":2103394,"detail":0},
{"piece":"berry","x":-14.779834,"z":10.867664,"turn":3.711464,"scale":2.00963,"seed":2257884,"detail":0},
{"piece":"bracken","x":-12.217047,"z":13.649578,"turn":5.248734,"scale":1.38597,"seed":5195110,"detail":0},
{"piece":"berry","x":-5.178498,"z":-4.382818,"turn":3.662504,"scale":2.235432,"seed":784524,"detail":1},
{"piece":"sapling","x":-12.151451,"z":-18.661595,"turn":3.454933,"scale":1.251678,"seed":5194760,"detail":0},
{"piece":"rush","x":-8.595968,"z":5.969609,"turn":5.104255,"scale":1.320102,"seed":8905239,"detail":0},
{"piece":"sapling","x":18.837193,"z":-8.167453,"turn":1.305567,"scale":2.036477,"seed":2863055,"detail":0},
{"piece":"rush","x":8.571432,"z":-3.874911,"turn":3.763759,"scale":1.354497,"seed":5088538,"detail":1},
{"piece":"sapling","x":-18.006899,"z":-17.68227,"turn":4.501127,"scale":2.096607,"seed":7130210,"detail":0},
{"piece":"sapling","x":13.735261,"z":-5.828757,"turn":0.490597,"scale":1.211128,"seed":6317289,"detail":0},
{"piece":"bracken","x":-17.980434,"z":10.770945,"turn":4.801769,"scale":1.062938,"seed":2649910,"detail":0},
{"piece":"bracken","x":7.092637,"z":-16.31429,"turn":4.795992,"scale":0.950118,"seed":1068696,"detail":0},
{"piece":"velvet","x":10.760827,"z":-11.452065,"turn":3.745061,"scale":1.511803,"seed":4666238,"detail":0},
{"piece":"velvet","x":9.677512,"z":8.098131,"turn":2.209883,"scale":2.001319,"seed":7849809,"detail":0},
{"piece":"rush","x":10.141272,"z":-1.682581,"turn":1.725091,"scale":1.069284,"seed":2768078,"detail":0},
{"piece":"grass","x":-11.950907,"z":-11.496545,"turn":3.910071,"scale":1.190383,"seed":5845101,"detail":0},
{"piece":"rush","x":-5.59496,"z":-6.721787,"turn":6.022693,"scale":1.801515,"seed":6388897,"detail":1},
{"piece":"rush","x":-5.211929,"z":-4.966357,"turn":0.060461,"scale":1.03825,"seed":2108931,"detail":1},
{"piece":"sapling","x":-12.206153,"z":-1.206564,"turn":0.476016,"scale":2.276369,"seed":2928996,"detail":0},
{"piece":"fern","x":0.222175,"z":-11.069255,"turn":5.091201,"scale":1.17383,"seed":368389,"detail":0},
{"piece":"boulder","x":10.518558,"z":-8.069059,"turn":0.191535,"scale":2.04108,"seed":2991413,"detail":0},
{"piece":"shield","x":-18.272216,"z":-3.625008,"turn":3.948495,"scale":1.772529,"seed":2110913,"detail":0},
{"piece":"fern","x":10.28034,"z":-12.406573,"turn":0.586484,"scale":1.88347,"seed":3307110,"detail":0},
{"piece":"bracken","x":5.719626,"z":12.316926,"turn":2.497252,"scale":1.836206,"seed":3640357,"detail":0},
{"piece":"shield","x":5.44324,"z":6.497923,"turn":0.302715,"scale":1.052981,"seed":7659144,"detail":1},
{"piece":"velvet","x":-12.310132,"z":17.238631,"turn":6.123775,"scale":1.819973,"seed":376632,"detail":0},
{"piece":"grass","x":-13.995016,"z":7.041283,"turn":5.866114,"scale":1.88237,"seed":2832631,"detail":0},
{"piece":"velvet","x":15.587791,"z":-15.245238,"turn":5.231626,"scale":2.146507,"seed":7027188,"detail":0},
{"piece":"sapling","x":-6.865927,"z":-18.117471,"turn":3.921983,"scale":2.011661,"seed":6278967,"detail":0},
{"piece":"fern","x":15.776068,"z":6.882751,"turn":6.031034,"scale":0.979007,"seed":4029390,"detail":0},
{"piece":"grass","x":-2.067384,"z":18.081691,"turn":0.657289,"scale":1.756323,"seed":8542517,"detail":0},
{"piece":"boulder","x":0.289142,"z":-10.377667,"turn":5.585943,"scale":1.930354,"seed":2817122,"detail":0},
{"piece":"boulder","x":-10.265126,"z":-16.423877,"turn":0.644617,"scale":1.449495,"seed":5219994,"detail":0},
{"piece":"shield","x":0.380009,"z":-6.541677,"turn":6.27674,"scale":2.100363,"seed":2193489,"detail":1},
{"piece":"fern","x":3.892672,"z":-18.989246,"turn":1.282921,"scale":1.298768,"seed":3642404,"detail":0},
{"piece":"velvet","x":14.826049,"z":-10.246616,"turn":3.861119,"scale":1.853421,"seed":2081735,"detail":0},
{"piece":"berry","x":16.021826,"z":-11.840348,"turn":4.071133,"scale":1.723162,"seed":3304446,"detail":0},
{"piece":"fern","x":-16.453125,"z":14.14066,"turn":4.21523,"scale":1.94848,"seed":2226939,"detail":0},
{"piece":"fern","x":-12.504649,"z":-13.634939,"turn":3.454591,"scale":1.158165,"seed":8575486,"detail":0},
{"piece":"grass","x":-4.536283,"z":10.247349,"turn":4.529075,"scale":1.662366,"seed":2436772,"detail":0},
{"piece":"bracken","x":14.838476,"z":-11.240014,"turn":1.399183,"scale":1.11981,"seed":1860797,"detail":0},
{"piece":"bracken","x":-16.56348,"z":-6.261636,"turn":2.943386,"scale":1.074885,"seed":5494922,"detail":0},
{"piece":"rush","x":-17.039011,"z":4.606874,"turn":3.364591,"scale":2.233879,"seed":8651370,"detail":0},
{"piece":"boulder","x":10.727649,"z":-16.586012,"turn":5.486055,"scale":1.103549,"seed":5478744,"detail":0},
{"piece":"bracken","x":17.820766,"z":-9.837236,"turn":3.769207,"scale":1.23959,"seed":1518211,"detail":0},
{"piece":"grass","x":-15.767843,"z":10.079026,"turn":3.858729,"scale":1.059214,"seed":5643303,"detail":0},
{"piece":"sapling","x":1.604437,"z":15.974534,"turn":6.176137,"scale":1.937935,"seed":6832625,"detail":0},
{"piece":"berry","x":-1.344935,"z":7.783662,"turn":3.603119,"scale":1.647322,"seed":4873650,"detail":1},
{"piece":"sapling","x":3.498415,"z":-10.913948,"turn":0.068509,"scale":1.909331,"seed":1385106,"detail":0},
{"piece":"sapling","x":5.503677,"z":18.422667,"turn":4.069603,"scale":2.257946,"seed":1032594,"detail":0},
{"piece":"shield","x":-4.053042,"z":-12.181483,"turn":5.139552,"scale":0.967874,"seed":7952648,"detail":0},
{"piece":"fern","x":9.656765,"z":8.821955,"turn":4.821138,"scale":2.215598,"seed":1011075,"detail":0},
{"piece":"velvet","x":-13.787725,"z":3.535586,"turn":3.660425,"scale":1.439622,"seed":7623389,"detail":0},
{"piece":"grass","x":6.247271,"z":-12.929577,"turn":2.299274,"scale":1.170961,"seed":4989910,"detail":0},
{"piece":"fern","x":-5.820856,"z":-11.343,"turn":2.630555,"scale":1.119305,"seed":2501331,"detail":0},
{"piece":"rush","x":0.349168,"z":16.16231,"turn":5.655965,"scale":1.880167,"seed":250557,"detail":0},
{"piece":"sapling","x":15.630576,"z":11.963627,"turn":4.346519,"scale":1.461292,"seed":1863206,"detail":0},
{"piece":"rush","x":17.387452,"z":3.984393,"turn":4.731442,"scale":2.022208,"seed":1571727,"detail":0},
{"piece":"velvet","x":-5.530403,"z":15.02221,"turn":4.99865,"scale":1.67141,"seed":5936141,"detail":0},
{"piece":"bracken","x":18.874355,"z":13.390938,"turn":5.511165,"scale":2.018257,"seed":1441266,"detail":0},
{"piece":"boulder","x":-9.270507,"z":2.89869,"turn":1.886374,"scale":2.067255,"seed":7662833,"detail":0},
{"piece":"rush","x":-13.950654,"z":16.892698,"turn":2.488963,"scale":0.962688,"seed":7172620,"detail":0},
{"piece":"rush","x":10.811853,"z":12.749616,"turn":0.069174,"scale":0.999198,"seed":1647712,"detail":0},
{"piece":"fern","x":18.899588,"z":-5.296871,"turn":3.168883,"scale":1.795717,"seed":933131,"detail":0},
{"piece":"velvet","x":-10.647746,"z":7.432936,"turn":0.823825,"scale":1.998556,"seed":5182992,"detail":0},
{"piece":"velvet","x":2.469336,"z":-15.778577,"turn":4.312664,"scale":1.019946,"seed":3066895,"detail":0},
{"piece":"boulder","x":4.62101,"z":10.919785,"turn":2.330777,"scale":1.796678,"seed":8211148,"detail":0},
{"piece":"sapling","x":17.010694,"z":-18.563809,"turn":2.707272,"scale":1.970325,"seed":1346682,"detail":0},
{"piece":"shield","x":12.711393,"z":8.819467,"turn":3.396124,"scale":2.069303,"seed":8523452,"detail":0},
{"piece":"fern","x":0.075937,"z":9.620265,"turn":1.721028,"scale":1.853031,"seed":7641322,"detail":1},
{"piece":"rush","x":7.540529,"z":16.978977,"turn":3.336772,"scale":1.95549,"seed":28087,"detail":0},
{"piece":"bracken","x":-7.244191,"z":15.007094,"turn":2.853578,"scale":2.160366,"seed":7824574,"detail":0},
{"piece":"bracken","x":-3.727097,"z":15.72731,"turn":2.506059,"scale":2.072573,"seed":6071079,"detail":0},
{"piece":"fern","x":-14.540034,"z":8.269289,"turn":3.980513,"scale":1.955795,"seed":7751228,"detail":0},
{"piece":"sapling","x":-13.822567,"z":18.253215,"turn":1.409606,"scale":1.759225,"seed":4066990,"detail":0},
{"piece":"bracken","x":-8.947956,"z":-15.501533,"turn":3.79767,"scale":1.960318,"seed":5365443,"detail":0},
{"piece":"rush","x":11.781356,"z":2.396985,"turn":3.312229,"scale":2.25464,"seed":7486031,"detail":0},
{"piece":"sapling","x":-0.155344,"z":8.403248,"turn":1.176105,"scale":2.153696,"seed":2877026,"detail":1},
{"piece":"sapling","x":-0.43412,"z":-16.76965,"turn":4.735409,"scale":1.908269,"seed":875580,"detail":0},
{"piece":"bracken","x":-8.404475,"z":12.958293,"turn":1.624854,"scale":2.222085,"seed":1854570,"detail":0},
{"piece":"grass","x":4.854073,"z":9.271454,"turn":0.716425,"scale":2.007823,"seed":3662173,"detail":0},
{"piece":"rush","x":15.967695,"z":0.173709,"turn":0.923679,"scale":1.882256,"seed":4249787,"detail":0},
{"piece":"boulder","x":12.103304,"z":-16.841912,"turn":4.248617,"scale":1.843363,"seed":8072257,"detail":0},
{"piece":"sapling","x":10.000411,"z":16.850858,"turn":6.088199,"scale":1.619645,"seed":6070878,"detail":0},
{"piece":"shield","x":14.435426,"z":1.707305,"turn":4.331053,"scale":0.981002,"seed":6526851,"detail":0},
{"piece":"grass","x":-11.09151,"z":-10.784335,"turn":4.532682,"scale":1.653617,"seed":2239470,"detail":0},
{"piece":"fern","x":-9.578927,"z":13.326586,"turn":3.974539,"scale":1.921045,"seed":8326283,"detail":0},
{"piece":"berry","x":8.914265,"z":14.925004,"turn":1.151441,"scale":1.493864,"seed":6621760,"detail":0},
{"piece":"rush","x":-13.153466,"z":11.184042,"turn":1.670217,"scale":1.399384,"seed":581282,"detail":0},
{"piece":"shield","x":-15.163468,"z":14.225298,"turn":4.707801,"scale":1.979481,"seed":4146254,"detail":0},
{"piece":"sapling","x":-9.372055,"z":-11.681577,"turn":4.396343,"scale":2.145495,"seed":5240116,"detail":0},
{"piece":"rush","x":2.586531,"z":12.507609,"turn":3.877146,"scale":2.110401,"seed":6225709,"detail":0},
{"piece":"boulder","x":17.622891,"z":-16.049118,"turn":2.80607,"scale":2.106187,"seed":3260133,"detail":0},
{"piece":"bracken","x":6.753523,"z":5.440247,"turn":4.383913,"scale":2.017647,"seed":2622872,"detail":1},
{"piece":"bracken","x":17.746434,"z":-13.080197,"turn":4.514336,"scale":1.167066,"seed":5179239,"detail":0},
{"piece":"fern","x":-7.85214,"z":-13.210473,"turn":1.044137,"scale":1.819052,"seed":7256930,"detail":0},
{"piece":"sapling","x":-3.18822,"z":13.468397,"turn":3.49229,"scale":1.63382,"seed":4850391,"detail":0},
{"piece":"boulder","x":-18.194036,"z":-16.655545,"turn":4.019018,"scale":1.039035,"seed":1176109,"detail":0},
{"piece":"berry","x":-8.645856,"z":2.80162,"turn":1.701436,"scale":1.595913,"seed":7839186,"detail":1},
{"piece":"fern","x":-16.01015,"z":13.455882,"turn":4.710656,"scale":1.044693,"seed":2778560,"detail":0},
{"piece":"shield","x":-4.462831,"z":-16.890635,"turn":0.708737,"scale":2.248809,"seed":6404320,"detail":0},
{"piece":"grass","x":-13.249085,"z":-2.301204,"turn":4.80842,"scale":1.853297,"seed":6779261,"detail":0},
{"piece":"shield","x":-9.408402,"z":-11.2782,"turn":2.763481,"scale":2.145826,"seed":5295321,"detail":0},
{"piece":"bracken","x":10.490835,"z":-9.840575,"turn":1.134553,"scale":1.976385,"seed":3818351,"detail":0},
{"piece":"rush","x":9.417841,"z":5.698091,"turn":3.987304,"scale":2.045434,"seed":258467,"detail":0},
{"piece":"grass","x":-16.080021,"z":17.365975,"turn":5.979709,"scale":1.020199,"seed":2781225,"detail":0},
{"piece":"grass","x":-15.854823,"z":-11.974515,"turn":5.711931,"scale":1.732263,"seed":6229148,"detail":0},
{"piece":"sapling","x":-8.28662,"z":10.853983,"turn":4.085505,"scale":1.665066,"seed":7004619,"detail":0},
{"piece":"grass","x":7.846031,"z":12.097662,"turn":0.458381,"scale":2.045145,"seed":3413728,"detail":0},
{"piece":"sapling","x":0.077826,"z":-9.156332,"turn":0.5559,"scale":2.014768,"seed":256592,"detail":1},
{"piece":"shield","x":-7.304418,"z":-11.613333,"turn":5.124144,"scale":2.112127,"seed":4859627,"detail":0},
{"piece":"rush","x":6.017465,"z":18.17068,"turn":1.26254,"scale":1.917594,"seed":5206765,"detail":0},
{"piece":"rush","x":1.582151,"z":-8.001353,"turn":3.650923,"scale":1.071186,"seed":1200856,"detail":1},
{"piece":"rush","x":-1.295973,"z":-7.803289,"turn":1.020232,"scale":1.098244,"seed":1012269,"detail":1},
{"piece":"bracken","x":-14.416219,"z":13.632918,"turn":5.039721,"scale":1.488219,"seed":767429,"detail":0},
{"piece":"sapling","x":5.037629,"z":7.43429,"turn":5.047549,"scale":1.152921,"seed":2878828,"detail":1},
{"piece":"berry","x":5.952837,"z":14.300188,"turn":3.836012,"scale":1.592471,"seed":4411214,"detail":0},
{"piece":"boulder","x":-10.400112,"z":-14.380436,"turn":6.165607,"scale":1.698979,"seed":363134,"detail":0},
{"piece":"berry","x":-14.763261,"z":-13.104846,"turn":0.613051,"scale":1.166189,"seed":1034979,"detail":0},
{"piece":"bracken","x":-3.572787,"z":-9.388895,"turn":5.313943,"scale":1.006226,"seed":3566338,"detail":0},
{"piece":"bracken","x":-4.876422,"z":-9.127311,"turn":2.242777,"scale":1.783678,"seed":8685188,"detail":0},
{"piece":"grass","x":-5.986911,"z":-8.474378,"turn":3.121262,"scale":2.154363,"seed":3024099,"detail":0},
{"piece":"shield","x":5.586572,"z":-8.369844,"turn":3.31323,"scale":1.229166,"seed":9804,"detail":0},
{"piece":"fern","x":-1.574249,"z":-7.163812,"turn":2.618386,"scale":1.288235,"seed":408947,"detail":1},
{"piece":"sapling","x":-16.731692,"z":10.326184,"turn":5.555434,"scale":1.87145,"seed":3480384,"detail":0},
{"piece":"bracken","x":-2.650309,"z":-9.41074,"turn":5.191273,"scale":2.077405,"seed":1983029,"detail":1},
{"piece":"fern","x":9.725723,"z":8.870307,"turn":4.973515,"scale":1.540159,"seed":8459028,"detail":0},
{"piece":"berry","x":-18.27203,"z":15.327793,"turn":2.021924,"scale":1.500576,"seed":2866175,"detail":0},
{"piece":"sapling","x":-1.622149,"z":-8.012674,"turn":0.866022,"scale":1.315677,"seed":6883057,"detail":1},
{"piece":"rush","x":15.327246,"z":-14.152627,"turn":0.963316,"scale":1.072303,"seed":4881160,"detail":0},
{"piece":"rush","x":-4.063945,"z":12.437482,"turn":0.871754,"scale":1.727113,"seed":1032461,"detail":0},
{"piece":"fern","x":12.032278,"z":-2.114273,"turn":4.636177,"scale":1.646554,"seed":5728539,"detail":0},
{"piece":"fern","x":8.774759,"z":-6.306897,"turn":1.14177,"scale":1.861659,"seed":7597471,"detail":0},
{"piece":"berry","x":13.896949,"z":-14.596399,"turn":3.369281,"scale":2.275933,"seed":7340037,"detail":0},
{"piece":"rush","x":17.370371,"z":18.788619,"turn":4.996025,"scale":1.802911,"seed":7350825,"detail":0},
{"piece":"velvet","x":8.45577,"z":2.445128,"turn":0.861879,"scale":1.529677,"seed":8386073,"detail":1},
{"piece":"bracken","x":-14.987669,"z":-3.281444,"turn":1.493791,"scale":0.997333,"seed":12605,"detail":0},
{"piece":"shield","x":-6.009149,"z":0.945777,"turn":6.281293,"scale":2.156183,"seed":5225379,"detail":1},
{"piece":"grass","x":6.863199,"z":-14.755796,"turn":3.900965,"scale":1.431531,"seed":4045015,"detail":0},
{"piece":"grass","x":-17.81342,"z":16.545115,"turn":3.046679,"scale":1.999268,"seed":859012,"detail":0},
{"piece":"shield","x":2.703831,"z":11.463123,"turn":5.860949,"scale":2.15917,"seed":5777860,"detail":0},
{"piece":"fern","x":-16.716534,"z":-8.112956,"turn":5.099831,"scale":2.071277,"seed":6286955,"detail":0},
{"piece":"grass","x":9.619423,"z":-12.742009,"turn":3.834687,"scale":2.271909,"seed":88342,"detail":0},
{"piece":"sapling","x":-5.281588,"z":-12.617356,"turn":0.849533,"scale":2.239026,"seed":2998459,"detail":0},
{"piece":"velvet","x":-7.269006,"z":-15.947979,"turn":6.045431,"scale":1.437519,"seed":5535417,"detail":0},
{"piece":"shield","x":10.657945,"z":-3.037193,"turn":0.858205,"scale":1.868568,"seed":761769,"detail":0},
{"piece":"sapling","x":-14.843077,"z":7.459329,"turn":2.719701,"scale":1.208649,"seed":3425914,"detail":0},
{"piece":"bracken","x":-1.455546,"z":6.023059,"turn":2.52387,"scale":1.104294,"seed":2344584,"detail":1},
{"piece":"fern","x":17.509626,"z":-1.711296,"turn":1.26577,"scale":2.034134,"seed":4340867,"detail":0},
{"piece":"sapling","x":-10.419229,"z":13.118568,"turn":3.954226,"scale":1.773001,"seed":8093743,"detail":0},
{"piece":"boulder","x":-8.542038,"z":17.742571,"turn":1.179258,"scale":1.504435,"seed":4724252,"detail":0},
{"piece":"bracken","x":12.425303,"z":-5.541526,"turn":0.293859,"scale":2.152122,"seed":184115,"detail":0},
{"piece":"berry","x":-10.336144,"z":17.79779,"turn":6.001567,"scale":1.633332,"seed":7452395,"detail":0},
{"piece":"velvet","x":8.322927,"z":0.372,"turn":5.556783,"scale":1.006011,"seed":7321081,"detail":1},
{"piece":"shield","x":-9.598909,"z":3.434766,"turn":2.677535,"scale":1.300883,"seed":4144280,"detail":0},
{"piece":"boulder","x":-6.472977,"z":-6.267443,"turn":2.689337,"scale":1.797476,"seed":3127635,"detail":0},
{"piece":"shield","x":4.339147,"z":-7.047692,"turn":3.469047,"scale":1.503727,"seed":3050804,"detail":1},
{"piece":"shield","x":-10.9729,"z":-7.761738,"turn":3.046898,"scale":0.967991,"seed":8386278,"detail":0},
{"piece":"velvet","x":12.589303,"z":4.329301,"turn":4.381039,"scale":1.973077,"seed":6200626,"detail":0},
{"piece":"berry","x":-15.847729,"z":-6.016256,"turn":4.001644,"scale":1.142987,"seed":6280089,"detail":0},
{"piece":"fern","x":-17.420559,"z":-4.616794,"turn":3.829022,"scale":1.323016,"seed":2456992,"detail":0},
{"piece":"berry","x":16.228832,"z":-1.012755,"turn":0.312482,"scale":1.599693,"seed":7806687,"detail":0},
{"piece":"sapling","x":16.973271,"z":0.696118,"turn":1.604033,"scale":0.983557,"seed":6953192,"detail":0},
{"piece":"grass","x":12.999821,"z":-10.556786,"turn":5.321619,"scale":1.361828,"seed":6604561,"detail":0},
{"piece":"boulder","x":-15.228467,"z":-5.536817,"turn":1.677776,"scale":1.174218,"seed":2593810,"detail":0},
{"piece":"shield","x":-12.856132,"z":-12.458736,"turn":3.327515,"scale":2.025823,"seed":7082173,"detail":0},
{"piece":"berry","x":-11.589812,"z":-10.727087,"turn":2.520329,"scale":1.93749,"seed":1821054,"detail":0},
{"piece":"shield","x":-13.769966,"z":-6.337027,"turn":4.641002,"scale":2.217736,"seed":2515197,"detail":0},
{"piece":"rush","x":-17.965038,"z":-3.141889,"turn":5.200128,"scale":1.448266,"seed":7499068,"detail":0},
{"piece":"rush","x":-0.385427,"z":16.595819,"turn":0.009104,"scale":1.682811,"seed":7700037,"detail":0},
{"piece":"velvet","x":-2.488559,"z":-13.724341,"turn":6.044164,"scale":1.094451,"seed":7338496,"detail":0},
{"piece":"grass","x":6.238274,"z":-2.477749,"turn":2.876983,"scale":1.283466,"seed":8794488,"detail":1},
{"piece":"berry","x":5.978239,"z":-3.986781,"turn":5.957301,"scale":1.505565,"seed":3476906,"detail":1},
{"piece":"berry","x":4.620057,"z":7.1906,"turn":6.202389,"scale":1.304895,"seed":4580543,"detail":1},
{"piece":"boulder","x":-8.095999,"z":-14.788227,"turn":5.314664,"scale":2.055528,"seed":4340239,"detail":0},
{"piece":"bracken","x":17.898521,"z":-0.051499,"turn":5.947575,"scale":1.99638,"seed":6717692,"detail":0},
{"piece":"sapling","x":-2.669577,"z":-17.645671,"turn":2.298292,"scale":1.135097,"seed":8405035,"detail":0},
{"piece":"bracken","x":17.775072,"z":10.945076,"turn":2.935855,"scale":1.199598,"seed":5978155,"detail":0},
{"piece":"boulder","x":-10.331656,"z":-0.572552,"turn":5.72989,"scale":2.123832,"seed":5620889,"detail":0},
{"piece":"grass","x":-5.161466,"z":13.991231,"turn":1.81865,"scale":1.067135,"seed":7280527,"detail":0},
{"piece":"berry","x":11.754521,"z":10.13175,"turn":2.17748,"scale":2.24789,"seed":7929139,"detail":0},
{"piece":"grass","x":-6.378773,"z":5.437526,"turn":3.502708,"scale":2.104632,"seed":3360564,"detail":1},
{"piece":"fern","x":-15.838065,"z":-18.337838,"turn":6.092146,"scale":1.885708,"seed":4051005,"detail":0},
{"piece":"fern","x":-10.314508,"z":8.445377,"turn":5.122683,"scale":1.969461,"seed":581753,"detail":0},
{"piece":"boulder","x":-2.869182,"z":16.933166,"turn":2.344376,"scale":0.973278,"seed":5067194,"detail":0},
{"piece":"velvet","x":7.594615,"z":8.570042,"turn":5.704108,"scale":2.274376,"seed":8136243,"detail":0},
{"piece":"velvet","x":-5.648771,"z":-9.564783,"turn":2.964918,"scale":1.096493,"seed":5482272,"detail":0},
{"piece":"fern","x":13.226291,"z":1.033297,"turn":3.78102,"scale":0.94528,"seed":543303,"detail":0},
{"piece":"shield","x":-9.555141,"z":-6.830418,"turn":0.130042,"scale":2.226402,"seed":4652681,"detail":0},
{"piece":"boulder","x":18.445566,"z":7.054408,"turn":3.136282,"scale":2.128577,"seed":1852706,"detail":0},
{"piece":"bracken","x":11.829821,"z":12.006419,"turn":3.197472,"scale":1.080571,"seed":4268456,"detail":0},
{"piece":"boulder","x":13.172863,"z":-5.426307,"turn":3.386193,"scale":1.298951,"seed":4020321,"detail":0},
{"piece":"boulder","x":12.69812,"z":16.296903,"turn":4.194444,"scale":1.56111,"seed":2801807,"detail":0},
{"piece":"rush","x":-12.497924,"z":-6.126389,"turn":5.601039,"scale":1.267694,"seed":1782344,"detail":0},
{"piece":"velvet","x":-15.068886,"z":16.098494,"turn":4.904949,"scale":2.226174,"seed":537121,"detail":0},
{"piece":"velvet","x":12.253062,"z":6.473836,"turn":0.892295,"scale":1.788612,"seed":6643844,"detail":0},
{"piece":"boulder","x":-16.701755,"z":-6.488317,"turn":0.969035,"scale":1.03902,"seed":7598367,"detail":0},
{"piece":"velvet","x":16.794128,"z":10.628139,"turn":2.688608,"scale":1.230052,"seed":4569173,"detail":0},
{"piece":"bracken","x":-13.222485,"z":-11.475822,"turn":1.942103,"scale":1.057814,"seed":8622754,"detail":0},
{"piece":"boulder","x":14.036313,"z":-11.705685,"turn":4.253189,"scale":1.106786,"seed":3458621,"detail":0},
{"piece":"boulder","x":-16.0206,"z":10.196261,"turn":6.07702,"scale":1.263774,"seed":3401232,"detail":0},
{"piece":"fern","x":-4.625188,"z":10.390188,"turn":4.843536,"scale":1.006772,"seed":5522800,"detail":0},
{"piece":"shield","x":5.596179,"z":4.74313,"turn":4.313857,"scale":2.173518,"seed":638165,"detail":1},
{"piece":"shield","x":-6.975113,"z":13.811375,"turn":5.477549,"scale":0.956455,"seed":8971408,"detail":0},
{"piece":"rush","x":9.586236,"z":6.393879,"turn":2.321469,"scale":2.073726,"seed":8848528,"detail":0},
{"piece":"bracken","x":10.910362,"z":5.383372,"turn":1.914323,"scale":1.131471,"seed":3331129,"detail":0},
{"piece":"bracken","x":11.258162,"z":2.67025,"turn":0.416552,"scale":0.954688,"seed":960595,"detail":0},
{"piece":"shield","x":-12.895676,"z":-9.536459,"turn":0.879864,"scale":2.001471,"seed":5792964,"detail":0},
{"piece":"berry","x":-0.072031,"z":15.004391,"turn":0.468634,"scale":2.238195,"seed":1744587,"detail":0},
{"piece":"velvet","x":8.869566,"z":-8.222076,"turn":5.917615,"scale":2.000135,"seed":627494,"detail":0},
{"piece":"velvet","x":14.319614,"z":-0.366666,"turn":2.059401,"scale":1.414573,"seed":5838943,"detail":0},
{"piece":"shield","x":-16.71757,"z":-16.147793,"turn":4.41465,"scale":1.160837,"seed":3071263,"detail":0},
{"piece":"boulder","x":8.382154,"z":-5.919493,"turn":4.973892,"scale":1.382393,"seed":7925431,"detail":0},
{"piece":"bracken","x":-5.209586,"z":-18.563592,"turn":3.27431,"scale":1.487944,"seed":6095353,"detail":0},
{"piece":"bracken","x":-15.030719,"z":1.256557,"turn":2.895618,"scale":1.256608,"seed":2797476,"detail":0},
{"piece":"fern","x":8.239016,"z":3.619442,"turn":2.284877,"scale":1.111976,"seed":6363393,"detail":1},
{"piece":"bracken","x":-11.33891,"z":-11.959499,"turn":4.359261,"scale":1.682325,"seed":7781837,"detail":0},
{"piece":"grass","x":-9.586739,"z":-3.644317,"turn":4.607362,"scale":2.288993,"seed":6450472,"detail":0},
{"piece":"bracken","x":-16.626996,"z":9.443048,"turn":2.71492,"scale":1.210322,"seed":7637783,"detail":0},
{"piece":"rush","x":-7.067121,"z":-3.704827,"turn":5.052231,"scale":2.202112,"seed":39443,"detail":1},
{"piece":"fern","x":3.304127,"z":-7.858348,"turn":4.306041,"scale":1.20475,"seed":8738845,"detail":1},
{"piece":"fern","x":-0.121379,"z":11.690011,"turn":4.010595,"scale":2.175437,"seed":2617409,"detail":0},
{"piece":"rush","x":9.711109,"z":3.961352,"turn":4.910117,"scale":1.301071,"seed":916130,"detail":0},
{"piece":"boulder","x":16.256781,"z":8.807509,"turn":4.239881,"scale":2.098412,"seed":7317049,"detail":0},
{"piece":"grass","x":-9.561676,"z":13.165483,"turn":3.861799,"scale":1.355655,"seed":8183671,"detail":0},
{"piece":"bracken","x":14.197875,"z":-2.767252,"turn":4.62021,"scale":1.519655,"seed":425780,"detail":0},
{"piece":"sapling","x":6.631408,"z":-14.847593,"turn":6.161986,"scale":1.793217,"seed":6845596,"detail":0},
{"piece":"bracken","x":-1.29933,"z":10.840495,"turn":3.645719,"scale":2.145083,"seed":4811325,"detail":0},
{"piece":"bracken","x":-8.177313,"z":3.084629,"turn":1.909421,"scale":1.775772,"seed":3109966,"detail":1},
{"piece":"bracken","x":-7.047817,"z":8.359593,"turn":5.108338,"scale":1.441948,"seed":3152808,"detail":0},
{"piece":"rush","x":-7.569711,"z":17.207736,"turn":0.944515,"scale":2.055786,"seed":8002128,"detail":0},
{"piece":"fern","x":-16.111002,"z":-1.96472,"turn":4.271445,"scale":1.054475,"seed":6087363,"detail":0},
{"piece":"bracken","x":-14.716499,"z":6.080605,"turn":4.988964,"scale":1.991909,"seed":2807896,"detail":0},
{"piece":"shield","x":6.573687,"z":-9.073678,"turn":1.232166,"scale":1.099787,"seed":6843623,"detail":0},
{"piece":"sapling","x":4.835212,"z":-17.108487,"turn":3.427025,"scale":1.008227,"seed":4665273,"detail":0}
];
kit.inventory={"lean":{"per100":1,"counts":[222,1149,5170,24570],"triangles":24506},"pine":{"per100":2,"counts":[222,1149,5170,24570],"triangles":49476},"snag":{"per100":1,"counts":[106,390,3610,12732],"triangles":12732},"stump":{"per100":1,"counts":[72,244,1256,3968],"triangles":3936},"boulder":{"per100":3,"counts":[24,176,888,9440],"triangles":28320},"fern":{"per100":3,"counts":[24,144,896,5864],"triangles":17592},"shield":{"per100":15,"counts":[16,48,224,1632],"triangles":24480},"bracken":{"per100":3,"counts":[35,185,800,4780],"triangles":14340},"sapling":{"per100":10,"counts":[40,326,906,4554],"triangles":45540},"seedling":{"per100":29,"counts":[16,90,330,1578],"triangles":45762},"berry":{"per100":3,"counts":[35,140,901,5436],"triangles":17348},"sorrel":{"per100":16,"counts":[10,68,286,1132],"triangles":18112},"strawberry":{"per100":9,"counts":[9,53,187,1380],"triangles":12420},"wintergreen":{"per100":11,"counts":[17,60,260,1186],"triangles":13046},"violet":{"per100":9,"counts":[10,36,142,1052],"triangles":9468},"grass":{"per100":63,"counts":[23,54,294,1284],"triangles":80892},"rush":{"per100":9,"counts":[22,50,242,1282],"triangles":11538},"club":{"per100":12,"counts":[14,54,246,874],"triangles":10488},"moss":{"per100":27,"counts":[8,36,102,699],"triangles":18873},"liverwort":{"per100":12,"counts":[7,14,112,518],"triangles":6216},"sprout":{"per100":12,"counts":[5,10,60,288],"triangles":3456},"velvet":{"per100":93,"counts":[8,42,144,478],"triangles":44454},"tuft":{"per100":337,"counts":[3,6,42,111],"triangles":37407},"woodlouse":{"per100":7,"counts":[10,24,220,1656],"triangles":11592},"bracket":{"per100":3,"counts":[18,60,240,1950],"triangles":5850},"chanterelle":{"per100":10,"counts":[36,90,330,2028],"triangles":20280},"toadstool":{"per100":8,"counts":[24,84,340,1956],"triangles":15648},"twig":{"per100":23,"counts":[18,40,276,892],"triangles":20516},"barkflake":{"per100":18,"counts":[8,24,176,892],"triangles":16200},"stone":{"per100":23,"counts":[20,49,164,1426],"triangles":32798},"cone":{"per100":24,"counts":[12,30,112,598],"triangles":14352},"acorn":{"per100":11,"counts":[24,48,164,488],"triangles":5368},"needles":{"per100":1319,"counts":[4,12,48,152],"triangles":200488},"lichen":{"per100":15,"counts":[18,60,168,704],"triangles":10560},"dew":{"per100":27,"counts":[12,24,56,388],"triangles":10476},"resin":{"per100":9,"counts":[12,42,112,588],"triangles":5292},"beetle":{"per100":6,"counts":[26,54,140,848],"triangles":5088},"ant":{"per100":62,"counts":[18,30,98,616],"triangles":38192},"cap":{"per100":9,"counts":[21,51,162,540],"triangles":4860},"snail":{"per100":4,"counts":[18,24,244,706],"triangles":2824},"pebbles":{"per100":13,"counts":[12,32,120,512],"triangles":6656},"feather":{"per100":4,"counts":[12,24,88,546],"triangles":2184},"seed":{"per100":10,"counts":[10,32,86,328],"triangles":3280},"rosette":{"per100":17,"counts":[10,76,380,1634],"triangles":27778},"foxglove":{"per100":9,"counts":[43,318,1620,13144],"triangles":118296},"heather":{"per100":19,"counts":[30,255,1155,5625],"triangles":106875},"bramble":{"per100":6,"counts":[48,408,1284,6603],"triangles":39618},"mound":{"per100":1,"counts":[478,2444,13864,74092],"triangles":74092},"fly":{"per100":4,"counts":[20,38,150,980],"triangles":3920},"amber":{"per100":4,"counts":[70,270,1356,5610],"triangles":22440}};
kit.audit={"kinds":50,"byLayer":{"giant":3,"middle":9,"floor":21,"tiny":17},"placements":2346,"full":1375925,"ground":32768,"total":1408693,"layers":{"giant":86714,"middle":359082,"floor":776940,"tiny":153189},"out":106396,"verts":1698943,"fringe":979,"counts":[1980,9167,45421,234910],"roles":10};
kit.anchors={"amber":[1.714164,1.192987,0.287275]};
for(const [key,p] of Object.entries(pieces)){ Object.assign(p,kit.inventory[key]);p.beside=[...new Set(p.beside.map(k=>pieces[k]?k:"stump").filter(k=>k!==key))] }
return kit;
}
