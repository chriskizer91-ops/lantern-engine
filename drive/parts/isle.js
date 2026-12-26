/* THE ISLAND: coconut palms, black rocks, a sand spit, a man playing a steel pan, birds far off. From the song's cover.
   Everything stands in K.props, so call these from each(), every picture.  p [x,y,z] in the world, y the level of the sea.

   Lengths in metres, angles in radians, T film time in seconds (left out: now). Everything is worked out from T alone.

   K.palm({p,kind:0,yaw:0,s:1,wind:1,T,far})   kind 0 leaning 11.5 m, 1 tall 15.6, 2 low and strongly leaning 8.4, 3 young 7.1, 4 worn by storms 13.2. Leans towards its own +x
   K.rock({p,kind:'stack',yaw:0,pitch:0,roll:0,s:1 or [x,y,z],sea:p[1],wet:0,far})   kinds stack slab wedge ledge cobble reef seat. p is its middle;
                sea the height of the water, which decides where it is wet and weedy; wet 1 wets all of it
   K.isle({p,yaw:0,s:1,T,wind:1,far})   42 x 17 m, big rocks at its -x end, the sand spit towards its +x -> {at([x,y,z]) a place of the island in the world, ground(x,z)}
   K.drummer({p,yaw:0,T,notes:[[time,strength,midi],...],look:0,rock:true,high:1.05,wind:1,pan:true,shirt,trousers,skin})   p is the sea under him, he faces his +x.
                look 0 eyes on the pan .. 1 on the horizon, or look(T). rock:false: p is the place he sits on -> {seat,pan,panM,panR,head,tips:[right,left]}
   K.birds({p,yaw:0,n:7,T,at,v:7,s:1})   frigate birds in a loose line, flying towards yaw; p is where the first one is at film time at (left out: the start of the shot)
   K.wind={a:.35,v:6.5,k:1}   the way the wind blows, metres a second, how hard. K.gust(x,z,T) 0 calm .. 1.3
   far: true the light version, false the full one, left out: chosen by the distance in the first picture of a shot.
   The shapes of rocks and man are baked by drive/isle/rocks.py and man.py into data/isle.        */
(async()=>{
const K=window.K,NOISE=SL3.GLSL.NOISE,TAU=Math.PI*2,{add,sub,dot,cross,len,nrm,mix,cl,ss}=K;
const S=window.__isle||(window.__isle={});for(const k in S.m||{}){const m=S.m[k].m||S.m[k];for(const b in m.bufs)gl.deleteBuffer(m.bufs[b]);gl.deleteVertexArray(m.vao);}S.m={};   /* loaded again: the old shapes go */
/* the same dice every time */
const dice=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
/* smooth noise from -1 to 1 that never comes round again */
const hsh=(i,k)=>{let t=Math.imul(i^0x5bd1e995,0x2c1b3c6d)+Math.imul(k,0x297a2d39)|0;t=Math.imul(t^t>>>15,0x85ebca6b);t=Math.imul(t^t>>>13,0xc2b2ae35);return ((t^t>>>16)>>>0)/2147483648-1;};
const n1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*f*(f*(f*6-15)+10);return hsh(i,k)*(1-u)+hsh(i+1,k)*u;};

/* ---------- THE WIND ----------
   Gusts that travel over the ground (at K.wind.v metres a second, towards yaw K.wind.a) and swell and die on their way. 0 calm .. 1 gust */
K.wind=K.wind||{a:.35,v:6.5,k:1};
const wdir=()=>[Math.cos(K.wind.a),-Math.sin(K.wind.a)];
const gust=(x,z,t)=>{const [a,b]=wdir(),l=x*a+z*b-K.wind.v*t,q=x*b-z*a;return cl(.45+.42*n1(l/31+q/90,1)+.26*n1(l/12.5+q/40,2)+.13*n1(l/5.1+q/17,3),0,1.3);};
K.gust=gust;
/* what something with a weight makes of the wind: it swings with its own period (seconds), damped, and answers late */
const swing=(x,z,t,per,damp=.28)=>{const w=TAU/per,d=w*Math.sqrt(1-damp*damp),N=22,h=3.2/(damp*w)/N;let a=0,b=0;for(let i=0;i<N;i++){const q=(i+.5)*h,e=Math.exp(-damp*w*q)*Math.sin(d*q);a+=e*gust(x,z,t-q);b+=e;}return a/b;};

/* ---------- THE COCONUT PALMS ---------- */
/* one frond into the shape o: a real arched midrib, and leaflets down both sides, each folded along its middle, hanging as its length and age make it.
   uv: x how far along the frond, y how far out on the leaflet.  col: which frond (/63), its age 0 young .. 1 dead, shade inside the crown, its own dice */
const frond=(o,f,rnd,far)=>{const put=(p,n,u,v,sh,r)=>{o.pos.push(p[0],p[1],p[2]);o.nrm.push(n[0],n[1],n[2]);o.uv.push(u,v);o.col.push(f.id/63,f.age,sh,r);return o.pos.length/3-1;};
  const st=26,rib=[];let p=f.at.slice(),th=f.th,wob=rnd()*TAU;
  for(let i=0;i<=st;i++){const u=i/st,az=f.az+f.side*u*u,t=[Math.cos(th)*Math.cos(az),Math.sin(th),Math.cos(th)*Math.sin(az)];let s=nrm([-Math.sin(az),0,Math.cos(az)]),n=cross(s,t);const tw=f.twist*u*u+.1*Math.sin(u*5+wob),c=Math.cos(tw),d=Math.sin(tw),s2=[0,1,2].map(k=>s[k]*c+n[k]*d);n=[0,1,2].map(k=>n[k]*c-s[k]*d);
    rib.push({p:p.slice(),t,s:s2,n});p=add(p,t,f.L/st);th-=f.bend*1.55*Math.pow((i+.5)/st,.62)/st;if(f.snap&&i===Math.round(f.snap*st))th-=1.1;}
  const at=u=>{const x=cl(u)*st,i=Math.min(st-1,Math.floor(x)),k=x-i,a=rib[i],b=rib[i+1],m=q=>mix(a[q],b[q],k);return {p:m('p'),t:nrm(m('t')),s:nrm(m('s')),n:nrm(m('n'))};};
  /* the midrib: broad and hollowed where it clasps the trunk, thin as a pencil at the tip */
  const R=far?8:st,g=far?3:5;let last=null;for(let i=0;i<=R;i++){const u=i/R,a=at(u),w=mix(.055,.004,Math.pow(u,.55))*(1+1.5*Math.exp(-u*26)),h=w*.62,row=[];for(let k=0;k<g;k++){const q=k/g*TAU,c=Math.cos(q),d=Math.sin(q);row.push(put([0,1,2].map(j=>a.p[j]+a.s[j]*c*w+a.n[j]*d*h),nrm([0,1,2].map(j=>a.s[j]*c*h+a.n[j]*d*w)),u,0,mix(.35,1,ss(0,.35,u)),.5));}
    if(last)for(let k=0;k<g;k++){const A=last[k],B=last[(k+1)%g],C=row[k],D=row[(k+1)%g];o.idx.push(A,C,B,B,C,D);}last=row;}
  const n=far?24:f.n,u0=f.pet,vs=far?[0,.4,1]:[0,.2,.48,.78,1],wf=far?2.1:1;
  for(let i=0;i<n;i++)for(const side of [-1,1]){const x=cl((i+.5+(rnd()-.5)*.7)/n),r=rnd(),r2=rnd(),r3=rnd();if(r<f.bare)continue;
    const u=u0+(1-u0)*Math.pow(x,.94),a=at(u),dead=f.age>.93;
    let l=f.leaf*(.42+.58*ss(-.04,.24,x))*(1-.72*Math.pow(ss(.42,1.02,x),1.3))*(.88+.2*r2);if(r3<f.torn)l*=.35+.5*rnd();
    const ph=mix(1.32,.36,Math.pow(x,.85))+(rnd()-.5)*.16,V=mix(.62,.1,cl(f.age*1.3))*(1-.5*x)+(rnd()-.5)*.14,drop=(1.05+1.9*f.age)*l*(.8+.5*rnd())*(1-.35*x);
    let d=[0,1,2].map(k=>a.t[k]*Math.cos(ph)+(a.s[k]*side*Math.cos(V)+a.n[k]*Math.sin(V))*Math.sin(ph)),q=[0,1,2].map(k=>a.p[k]+a.s[k]*side*.012),nn=a.n;
    const W=.0245*wf*(dead?.55:1)*(.8+.35*rnd())*(.55+.45*ss(0,.2,x)*(1-.35*ss(.7,1,x))),tw=(rnd()-.5)*(.5+1.3*f.age),kink=rnd()<f.torn*.8?1+(rnd()*2|0):9;let row=null;
    for(let j=0;j<vs.length;j++){const v=vs[j];if(j){const h=(v-vs[j-1])*l;d=nrm([d[0],d[1]-drop*(v-vs[j-1])*1.25-(j===kink?1.1:0),d[2]]);q=add(q,d,h);}
      let b=cross(d,nn);if(len(b)<.05)b=a.t;b=nrm(b);let m=nrm(cross(b,d));const c=Math.cos(tw*v),e=Math.sin(tw*v),B=[0,1,2].map(k=>b[k]*c+m[k]*e);m=[0,1,2].map(k=>m[k]*c-b[k]*e);nn=m;
      const w=W*(v===0?.5:v<.3?1:v<.6?.96:v<1?.6:0),fold=.62,sh=mix(.42,1,ss(0,.45,u*.8+v*.3)),now=[];
      if(v===1){now.push(put(q,m,u,1,sh,r2));}else{for(const z of [-1,0,1])now.push(put([0,1,2].map(k=>q[k]+B[k]*z*w-m[k]*Math.abs(z)*w*fold),z?nrm([0,1,2].map(k=>m[k]+B[k]*z*fold)):m,u,Math.max(v,.02),sh,r2));}
      if(row){if(now.length===1)o.idx.push(row[0],row[1],now[0],row[1],row[2],now[0]);else for(let z=0;z<2;z++)o.idx.push(row[z],row[z+1],now[z],now[z],row[z+1],now[z+1]);}row=now;}}
  return rib;};
/* H tall, lean how far the crown stands from the foot, S how much the trunk snakes, N fronds, L their length */
const KINDS=[{H:11.5,lean:4.6,q:1.7,S:.35,N:22,L:4.7,seed:3,dead:2},{H:15.6,lean:2.2,q:2.3,S:.7,N:24,L:4.9,seed:11,dead:3},{H:8.4,lean:5.1,q:1.35,S:-.3,N:20,L:4.4,seed:29,dead:1},{H:7.1,lean:1.0,q:2,S:.2,N:26,L:4.6,seed:41,dead:1},{H:13.2,lean:3.4,q:1.9,S:-.55,N:17,L:4.5,seed:57,dead:3,worn:1}];
const buildPalm=(k,far)=>{const c=KINDS[k],rnd=dice(c.seed*7919),o={pos:[],nrm:[],uv:[],col:[],idx:[]};
  /* the trunk's middle line: it sets out sideways and turns up to the light */
  const line=h=>[c.lean*(1-Math.pow(1-h,c.q))*(.55+.45*h)+c.S*Math.sin(h*Math.PI*1.7)*h*(1-h)*1.6,h*c.H,c.S*.7*Math.sin(h*5+1)*h*(1-h*.6)];
  const rings=[];for(let y=0,i=0;y<1;i++){rings.push(y);y+=(.06+.10*rnd()*rnd()+.03*n1(i*.13,c.seed))*(y<.08?.6:1)*(1+.6*y*(1-y))/c.H;}rings.push(1);
  /* each old leaf left a scar round the trunk: a small ledge, never quite level */
  const g=far?7:18;let last=null;const row=(h,r,sh,tilt,ta)=>{const p=line(h),p2=line(Math.min(1,h+.004)),p1=line(Math.max(0,h-.004)),t=nrm(sub(p2,p1)),s=nrm(cross(t,[0,0,1])),q=cross(s,t),R=[];for(let i=0;i<=g;i++){const a=i/g*TAU,C=Math.cos(a),D=Math.sin(a),foot=1+.13*Math.exp(-h*c.H*2.2)*Math.sin(a*5+1.7*c.seed)+.05*Math.sin(a*3+h*9),rr=r*foot,e=tilt*Math.cos(a-ta);
      o.pos.push(p[0]+(s[0]*C+q[0]*D)*rr+t[0]*e,p[1]+(s[1]*C+q[1]*D)*rr+t[1]*e,p[2]+(s[2]*C+q[2]*D)*rr+t[2]*e);const n=nrm([0,1,2].map(j=>s[j]*C+q[j]*D+t[j]*sh));o.nrm.push(...n);o.uv.push(-1,h);o.col.push(0,sh>0?.25:.75,i/g,ss(.9,1,h));R.push(o.pos.length/3-1);}
    if(last)for(let i=0;i<g;i++){const A=last[i],B=last[i+1],C=R[i],D=R[i+1];o.idx.push(A,C,B,B,C,D);}last=R;};
  const rad=h=>(.118+.052*(1-h)+.20*Math.exp(-h*c.H*1.75)+.045*Math.exp(-h*c.H*.45))*(c.H>10?1:.95)+.03*ss(.965,1,h);
  if(far)for(let i=0;i<=22;i++)row(i/22,rad(i/22),0,0,0);
  else{row(-.03,rad(0)*1.12,0,0,0);for(let i=0;i<rings.length-1;i++){const h=rings[i],d=rings[i+1]-h,r=rad(h),ti=(rnd()-.5)*.055,ta=rnd()*TAU,b=(.0025+.0095*rnd())*(.45+.75*ss(.02,.5,h));row(h+d*.03,r-b*.7,-.5,ti,ta);row(h+d*.22,r+b,.75,ti,ta);row(h+d*.8,r-b*.2,.05,ti,ta);}}
  const top=line(1),az0=rnd()*TAU;const F=[];
  /* the crown: leaves set at the golden angle, the youngest standing up in the middle, the oldest hanging */
  for(let i=0;i<c.N+c.dead;i++){const dead=i>=c.N,a=dead?1:i/(c.N-1)*.86,az=az0+i*2.39996+(rnd()-.5)*.25,q=dead?1:a/.86,th=dead?-1.0-.4*rnd():mix(1.42,-.2,Math.pow(q,.85))+(rnd()-.5)*.2,low=q*.42;
    const f={id:i,az,age:a,th,bend:dead?.5:mix(.95,1.95,Math.pow(q,.6))+(rnd()-.5)*.4,side:(rnd()-.5)*.5,twist:(rnd()<.5?-1:1)*(.2+.75*rnd()),L:c.L*1.12*(dead?.6:mix(.72,1,ss(0,.22,q)))*(.92+.14*rnd()),pet:dead?.2:.2,n:60,leaf:1.16*(c.L/4.7)*(dead?.6:mix(.75,1,ss(0,.25,q))),bare:dead?.38:c.worn?.1+.12*q:.015+.05*q,torn:(c.worn?.3:.07)+.16*q,snap:0,
      at:[top[0]+Math.cos(az)*.12,top[1]+.16-low+(dead?-.1:0),top[2]+Math.sin(az)*.12]};
    if(c.worn&&(i===7||i===12))f.snap=.45+.2*rnd();F.push(f);frond(o,f,rnd,far);}
  /* the spear: next month's leaf, still shut */
  {const s=K.tube([0,.3,.6,1].map(u=>[top[0]+.05*u,top[1]+.1+1.5*u,top[2]+.08*u*u]),(i,u)=>.035*(1-u)+.004,5);add4(o,s,-3,1,[0,.1,.8,.5]);}
  /* the mat of brown fibre round the leaf bases, and the nuts on their stalks beneath */
  if(!far){for(let i=0;i<9;i++){const a=i*2.4,q=[top[0]+Math.cos(a)*.09,top[1]-.12+.05*(i%3),top[2]+Math.sin(a)*.09];add4(o,ball(q,[.1,.2,.1],9,7,(x,y,z)=>1+.12*Math.sin(x*19+y*31+z*23)),-3,1,[0,.95,.45,rnd()]);}
    const nb=c.worn?5:10+(rnd()*5|0);for(let i=0;i<nb;i++){const a=az0+1+i*2.1+rnd(),d=.24+.13*rnd(),y=-.3-.26*rnd(),r=.095+.035*rnd(),q=[top[0]+Math.cos(a)*d,top[1]+y,top[2]+Math.sin(a)*d];
      add4(o,ball(q,[r,r*1.22,r],14,10,(x,y,z)=>1+.05*Math.cos(3*Math.atan2(z,x))*(1-y*y)-.06*ss(.8,1,y)),-2,1,[0,rnd(),.6,rnd()]);
      add4(o,K.tube([[top[0]+Math.cos(a)*.08,top[1]-.1,top[2]+Math.sin(a)*.08],[mix(top[0],q[0],.8),top[1]-.12,mix(top[2],q[2],.8)],[q[0],q[1]+r,q[2]]],.011,4),-3,1,[0,.6,.6,.5]);}}
  const m=K.mesh(o);return {m,F,top,H:c.H,L:c.L,tris:o.idx.length/3};};
const add4=(o,s,u,v,c)=>{const b=o.pos.length/3,n=s.nrm||K.normals(s.pos,s.idx),N=s.pos.length/3;for(const x of s.pos)o.pos.push(x);for(const x of n)o.nrm.push(x);for(let i=0;i<N;i++){o.uv.push(u,v);o.col.push(...c);}for(const i of s.idx)o.idx.push(i+b);};
/* a ball pulled about: r three radii, f how far out in direction x,y,z */
const ball=(c,r,a=16,b=10,f=()=>1)=>{const pos=[],idx=[];for(let j=0;j<=b;j++)for(let i=0;i<=a;i++){const t=j/b*Math.PI,q=i/a*TAU,x=Math.sin(t)*Math.cos(q),y=-Math.cos(t),z=Math.sin(t)*Math.sin(q),k=f(x,y,z);pos.push(c[0]+x*r[0]*k,c[1]+y*r[1]*k,c[2]+z*r[2]*k);}
  for(let j=0;j<b;j++)for(let i=0;i<a;i++){const p=j*(a+1)+i,q=p+a+1;idx.push(p,q,p+1,p+1,q,q+1);}return {pos,idx};};

/* moving things tell the renderer where each corner was a picture ago (so leaves and hands blur as in a camera): gD is that step */
const WAS=`mat4 gD=mat4(1.);
#define uPrevM (uPrevM*gD)
void was(vec3 now,vec3 then){gD=mat4(1.);gD[3].xyz=then-now;}
`;
const PALM=()=>K.mat('isle palm',{two:true,vdecl:NOISE+WAS+`uniform vec4 uF[40];uniform vec4 uFp[40];uniform vec4 uCrown;uniform vec4 uSway;uniform vec2 uTT;
/* a corner in the wind: the trunk gives like a rod, each frond turns about its foot, more towards the tip, and its leaflets shiver */
vec3 blow(vec3 p,inout vec3 n,vec4 F,vec2 sw,float t){float u=aUV.x;if(u>-.5&&u<=1.01&&u>=0.){vec3 q=p-uCrown.xyz;float h=max(length(q.xz),1e-3);vec2 a=q.xz/h;vec3 ax=vec3(-a.y,0.,a.x);float k=u*(1.4-.4*u),e=-F.x*k,c=cos(e),s=sin(e);q=q*c+cross(ax,q)*s+ax*dot(ax,q)*(1.-c);n=n*c+cross(ax,n)*s+ax*dot(ax,n)*(1.-c);
    float y=F.y*k,c2=cos(y),s2=sin(y);q.xz=mat2(c2,s2,-s2,c2)*q.xz;n.xz=mat2(c2,s2,-s2,c2)*n.xz;
    float v=aUV.y,r=aCol.a*6.283+u*9.;p=uCrown.xyz+q;p+=n*v*v*F.w*(.07*sin(t*7.3+r)+.05*sin(t*11.9+r*2.3+aCol.a*20.))+vec3(uCrown.w,-.35,0.)*0.;p.y+=v*F.z*.12*sin(t*3.1+u*5.+r*.3);
    p.xz+=sw;}
  else p.xz+=sw*(u<-1.5?1.:pow(max(aUV.y,0.),1.8));return p;}`,
 vert:`void vertex(inout vec3 p,inout vec3 n){int i=int(aCol.r*63.+.5);vec3 q=p,m=n;p=blow(q,n,uF[i],uSway.xy,uTT.x);was(p,blow(q,m,uFp[i],uSway.zw,uTT.y));}`,
 decl:`uniform vec3 uBack;`,
 surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){float a=vC.g,r=vC.a;
  if(vUV.x<-2.5){s.diff=mix(vec3(.10,.13,.04),vec3(.10,.062,.035),step(.5,a))*(.6+.6*vn(vL.xy*60.+vL.z*50.));s.rough=.9;s.ao=vC.b;mirror=.3;return;}
  if(vUV.x<-1.5){s.diff=mix(vec3(.10,.15,.03),vec3(.24,.12,.03),a*a)*(.8+.3*vn(vL.xz*30.));s.rough=.42;s.ao=vC.b;return;}
  if(vUV.x<-.5){/* bark: grey, split up and down between the ring scars, darker in the scars */
    float an=vC.b*6.2832;vec2 q=vec2(vC.b*26.,vL.y*3.);float f=vn(q*vec2(1.,1.)),g=vn(vec2(vC.b*70.,vL.y*9.)),sc=smoothstep(.3,.75,vC.g);
    s.diff=mix(vec3(.20,.165,.135),vec3(.105,.082,.066),sc)*(.62+.45*f+.3*g);float moss=smoothstep(.55,.8,vn(vL.yz*1.7+4.))*smoothstep(4.,0.,vL.y);s.diff=mix(s.diff,vec3(.045,.05,.022),moss*.6);
    vec3 e=normalize(cross(vec3(0.,1.,0.),s.N));s.N=normalize(s.N+e*(g-.5)*.55+vec3(0.,1.,0.)*(vn(vec2(vC.b*9.,vL.y*31.))-.5)*.3);s.rough=.86;s.ao=mix(.55,1.,sc)*mix(1.,.4,vC.a);mirror=.5;return;}
  vec3 young=vec3(.105,.138,.056),old=vec3(.058,.080,.042),yel=vec3(.25,.18,.075),dead=vec3(.20,.125,.065);
  vec3 c=mix(young,old,smoothstep(0.,.3,a));c=mix(c,yel,smoothstep(.62,.86,a)*(.35+.6*r));c=mix(c,dead,step(.93,a));
  float tip=smoothstep(.72,1.,vUV.y+.25*r-.1);c=mix(c,dead*1.1,tip*.75*smoothstep(.05,.5,a));c*=.78+.44*r;
  if(vUV.y<.01){c=mix(vec3(.20,.21,.06),vec3(.23,.15,.07),smoothstep(.6,.95,a));s.rough=.5;s.trans=0.;}else{s.rough=mix(.41,.75,step(.93,a));s.trans=mix(.85,.35,step(.93,a));}
  s.diff=c;s.ao=vC.b;mirror=.75;
  /* the bright sky seen through a leaf */
  em+=c*c*4.5*uBack*s.trans*vC.b*(.3+.7*abs(dot(s.N,s.V)));}`});
/* a shape that is drawn coarse when it is far away or only throws a shadow. Near or far is settled by how far off it stands in the first picture
   of a shot and kept for the whole shot, so nothing ever changes while one looks. far:true / false in the call decides it by hand */
const LOD=new WeakMap(),two=(q,hi,lo,key,far,d0)=>{let pass=0;const m=q.mat,near=()=>{if(pass===1)return false;if(far!==undefined)return !far;const S0=K.shot||HOLD;let L=LOD.get(S0);if(!L)LOD.set(S0,L={});if(L[key]===undefined){const c=window.__cam,e=c?c.eye:q.M.slice(12,15);L[key]=Math.hypot(q.M[12]-e[0],q.M[13]-e[1],q.M[14]-e[2])<d0;}return L[key];};
  q.mat=Object.create(m,{P:{get(){pass=0;return m.P;}},Pd:{get(){pass=1;return m.Pd;}},Pp:{get(){pass=1;return m.Pp;}}});q.mesh={get vao(){return (near()?hi:lo).vao;},get n(){return (near()?hi:lo).n;},rad:hi.rad};K.props.push(q);return q;},HOLD={};
const palmOf=(k,far)=>S.m['p'+k+(far?'f':'')+S.v]||(S.m['p'+k+(far?'f':'')+S.v]=buildPalm(k,far));
S.v=(S.v||0)+1;
/* how each frond of one palm stands in the wind at film time T */
const lean=(P,o,T)=>{const F=new Float32Array(160),[wx,wz]=wdir(),c=Math.cos(o.yaw),s=Math.sin(o.yaw),k=(o.wind??1)*K.wind.k,X=o.p[0],Z=o.p[2],lx=wx*c-wz*s,lz=wx*s+wz*c;   /* the wind in the palm's own frame */
  for(const f of P.F){const hx=Math.cos(f.az),hz=Math.sin(f.az),gx=X+(hx*c+hz*s)*3,gz=Z+(-hx*s+hz*c)*3,per=1.7+.9*f.age+.35*Math.sin(f.id*4.7),w=swing(gx,gz,T,per,f.age>.93?.14:.24),q=hx*lx+hz*lz,cr=hx*lz-hz*lx,t=n1(T*.55+f.id*3.3,20+f.id)*.6+n1(T*1.25+f.id,60+f.id)*.4,i=f.id*4;
    F[i]=k*(w*(.13+.12*Math.abs(q)-.10*Math.max(0,q))*(1.1-.5*f.age)+.05*t*(.4+w));F[i+1]=k*(cr*w*.62+.05*t);F[i+2]=k*w*t;F[i+3]=k*(.12+.8*w*w);}
  return F;};
const sway=(P,o,T)=>{const [wx,wz]=wdir(),c=Math.cos(o.yaw),s=Math.sin(o.yaw),k=(o.wind??1)*K.wind.k*P.H*P.H*.0021,a=swing(o.p[0],o.p[2],T,1.4+P.H*.16,.16),b=n1(T*.31+o.p[0],7)*.25;const x=(wx*a-wz*b)*k,z=(wz*a+wx*b)*k;return [x*c-z*s,x*s+z*c];};
K.palm=o=>{o=Object.assign({kind:0,yaw:0,s:1},o);const T=o.T??K.T,P=palmOf(o.kind,false),A=lean(P,o,T),B=lean(P,o,T-1/30),a=sway(P,o,T),b=sway(P,o,T-1/30),q={mat:PALM(),M:K.M4(o.p,o.yaw,0,0,o.s),id:o.id,mirror:!!o.mirror,shadow:o.shadow,u:{uF:A,uFp:B,uCrown:[...P.top,P.L],uSway:[...a,...b],uTT:[T,T-1/30],uBack:back()}};return two(q,P.m,palmOf(o.kind,true).m,'p'+o.kind+o.p[0].toFixed(1)+o.p[2].toFixed(1),o.far,95*(o.s||1));};
/* the light of the sky low down behind things: what thin leaves let through */
const back=()=>{const h=SKY.skyHor||[.1,.1,.1],z=SKY.skyZen||h;return [0,1,2].map(i=>h[i]*.6+z[i]*.4);};

/* ---------- things made in clay beforehand (drive/isle/*.py), read from data/isle/ ---------- */
const unpack=async f=>{const z=await K.file('data/isle/'+f),b=await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),n=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),o=4+n;
  for(const k in h.shapes){const q=h.shapes[k],N=q.n,P=new Uint16Array(b,o+q.pos,N*3),D=new Int8Array(b,o+q.nrm,N*3),I=new Int32Array(b,o+q.idx,q.t*3),pos=new Float32Array(N*3),nrm=new Float32Array(N*3),idx=new Uint32Array(q.t*3);
    for(let c=0;c<3;c++)for(let i=0;i<N;i++){pos[i*3+c]=q.lo[c]+P[c*N+i]/65535*(q.hi[c]-q.lo[c]);nrm[i*3+c]=D[c*N+i]/127;}for(let i=0,a=0;i<idx.length;i++)idx[i]=a+=I[i];
    const more={};for(const m in q.more){const [w,at]=q.more[m],s=new Uint8Array(b,o+at,N*w),v=new Uint8Array(N*w);for(let c=0;c<w;c++)for(let i=0;i<N;i++)v[i*w+c]=s[c*N+i];more[m]=v;}
    Object.assign(q,{pos,nrm,idx,more});}
  return h;};

/* ---------- ROCKS ---------- black lava, broken along its joints, worn by the sea: stack slab wedge ledge cobble reef seat */
const rocks=await unpack('rocks.bin');for(const k in rocks.shapes){const q=rocks.shapes[k],col=new Float32Array(q.n*4);for(let i=0;i<q.n;i++){col[i*4]=q.more.ao[i]/255;col[i*4+1]=col[i*4+2]=0;col[i*4+3]=1;}S.m['rock '+k]=K.mesh({pos:q.pos,nrm:q.nrm,idx:q.idx,col});rocks.shapes[k]=0;}
/* a surface from close by: three flat noises, one from each side, bend the light. g: how fine, k: how deep */
const GRIT=`vec3 grit(vec3 p,vec3 n,float k,out float v){vec3 w=pow(abs(n),vec3(3.));w/=w.x+w.y+w.z;vec3 a=vnd(p.yz),b=vnd(p.zx+7.3),c=vnd(p.xy+3.1);v=a.x*w.x+b.x*w.y+c.x*w.z;vec3 g=vec3(b.z*w.y+c.y*w.z,a.y*w.x+c.z*w.z,a.z*w.x+b.y*w.y);return (g-n*dot(g,n))*k;}
`;
/* what broken lava looks like from close by, as one picture that repeats: a height with grain, chips, cracks and frozen bubbles.
   r,g how it slopes, b how high, a 0 in a crack .. 1 */
const stone=(()=>{const n=512,H=new Float32Array(n*n),C=new Float32Array(n*n),gr=(i,j,k)=>{const a=hsh(i*157+j*7919,k)*Math.PI;return [Math.cos(a),Math.sin(a)];};
  const perlin=(f,k)=>{const g=[];for(let i=0;i<f*f;i++)g.push(gr(i%f,i/f|0,k));return (x,y)=>{x*=f;y*=f;const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,e=(a,b)=>{const q=g[((j+b)%f+f)%f*f+((i+a)%f+f)%f];return q[0]*(u-a)+q[1]*(v-b);},U=u*u*u*(u*(u*6-15)+10),V=v*v*v*(v*(v*6-15)+10);return ((e(0,0)*(1-U)+e(1,0)*U)*(1-V)+(e(0,1)*(1-U)+e(1,1)*U)*V)*1.5;};};
  const cells=(f,k)=>{const p=[];for(let i=0;i<f*f;i++)p.push([.5+.46*hsh(i,k),.5+.46*hsh(i,k+1),hsh(i,k+2)]);return (x,y)=>{x*=f;y*=f;const i=Math.floor(x),j=Math.floor(y);let d1=9,d2=9,id=0;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const q=p[((j+b)%f+f)%f*f+((i+a)%f+f)%f],e=i+a+q[0]-x,h=j+b+q[1]-y,d=Math.sqrt(e*e+h*h);if(d<d1){d2=d1;d1=d;id=q[2];}else if(d<d2)d2=d;}return [d1,d2-d1,id];};};
  const P=[3,6,12,24,48,96].map((f,i)=>perlin(f,300+i)),W=perlin(4,330),W2=perlin(4,331),A=cells(5,340),B=cells(13,350),V=cells(44,360);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/n,v=y/n,wx=u+.05*W(u,v)+.012*P[3](u,v),wy=v+.05*W2(u,v)+.012*P[2](v,u),a=A(wx,wy),b=B(wx,wy),c=V(u,v),r=1-Math.abs(P[1](u,v))*1.9,r2=1-Math.abs(P[2](u,v))*1.9,cr=mix(1,ss(0,.05,a[1]+.05*P[3](u,v)),.15+.85*ss(-.12,.30,P[1](u+.3,v+.1)+.5*P[0](v,u))),cb=Math.min(ss(0,.10,b[1]),1),m=ss(-.1,.35,P[0](u,v)),pit=(c[2]>.25?1:0)*(1-ss(.10,.30,c[0]))*ss(.0,.4,P[1](v,u)+.15);
      H[y*n+x]=.16*a[2]+.10*b[2]*m+.20*r*r+.11*r2*r2+.10*P[3](u,v)+.07*P[4](u,v)+.05*P[5](u,v)-.26*(1-cr)-.10*(1-cb)*m-.16*pit;C[y*n+x]=cl(cr*(1-.55*(1-cb)*m)*(1-.7*pit));}
  const o=new Uint8Array(n*n*4),q=(x,y)=>H[((y+n)%n)*n+(x+n)%n];for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=y*n+x,k=13;o[i*4]=cl(.5+(q(x+1,y)-q(x-1,y))*k*.5,0,1)*255;o[i*4+1]=cl(.5+(q(x,y+1)-q(x,y-1))*k*.5,0,1)*255;o[i*4+2]=cl(.35+H[i]*.9)*255;o[i*4+3]=C[i]*255;}
  const t=S.stone||(S.stone=gl.createTexture());gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,n,n,0,gl.RGBA,gl.UNSIGNED_BYTE,o);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);return t;})();
const ROCK=()=>K.mat('isle rock',{vdecl:`out float vH;uniform float uBase;`,vert:`void vertex(inout vec3 p,inout vec3 n){vH=uBase+dot(vec3(uM[0].y,uM[1].y,uM[2].y),p);}`,
 decl:`in float vH;uniform vec3 uTune;uniform sampler2D uStone;/* uTune: size, how wet it is above the band (0..1), its own dice */
/* the stone picture laid on from three sides. -> how it tilts the light; h.x height, h.y 0 in a crack */
vec3 stone(vec3 p,vec3 w,float lod,out vec2 h){vec4 a=texture(uStone,p.zy,lod),b=texture(uStone,p.xz+.37,lod),c=texture(uStone,p.xy+.71,lod);h=a.ba*w.x+b.ba*w.y+c.ba*w.z;a=a*2.-1.;b=b*2.-1.;c=c*2.-1.;return vec3(b.x*w.y+c.x*w.z,a.y*w.x+c.y*w.z,a.x*w.x+b.y*w.y);}`,
 surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){vec3 p=vL*uTune.x+uTune.z*1.7,n0=s.N,w=pow(abs(n0),vec3(4.));w/=w.x+w.y+w.z;float vd=length(uCam-vP),near=1.-smoothstep(6.,26.,vd);vec2 h1,h2=vec2(.5,1.);
  vec3 g=stone(p*.47,w,-.4,h1)*.74;if(near>.01)g+=stone((p+p.yzx*.13)*1.9,w,.2,h2)*.42*near;g-=n0*dot(g,n0);float a=vn(p.xz*1.3+p.y*.9),b=mix(h1.x,h2.x,.4);
  float ao=vC.r,h=vH+(a-.5)*.42+(b-.5)*.30,wet=max(1.-smoothstep(.30,.62,h),uTune.y*(.35+.65*smoothstep(.35,.7,a))),weed=(1.-smoothstep(.06,.26,h))*smoothstep(.35,.7,b*.7+a*.4),up=smoothstep(.35,.9,n0.y),cav=h1.y*mix(1.,h2.y,.7*near);
  vec3 dry=mix(vec3(.046,.043,.043),vec3(.110,.102,.095),smoothstep(.30,.75,b)*(.45+.55*up));dry=mix(dry,vec3(.105,.062,.040),smoothstep(.55,.8,a)*(.25+.45*(1.-b)));dry=mix(dry,vec3(.27,.26,.24),up*smoothstep(.62,.82,b*.8+a*.3)*smoothstep(.9,1.7,h)*.6);
  vec3 col=mix(dry,dry*vec3(.30,.29,.31),wet);col=mix(col,vec3(.012,.020,.007)*(.5+b),weed*.85);col*=mix(.28,1.,cav);
  s.diff=col;s.N=normalize(n0-g*mix(1.,.72,wet));s.rough=mix(.86,.30+.34*(1.-b),wet);s.ao=ao*ao*(.5+.5*ao)*mix(.45,1.,cav);s.F0=vec3(mix(.034,.045,wet));s.clear=wet*.42*cav;s.clearR=.30;s.Nc=normalize(n0-g*.8);mirror=ao*cav*mix(.35,1.,wet);}`});
K.rock=o=>{o=Object.assign({kind:'stack',yaw:0,pitch:0,roll:0,s:1,sink:.25,wet:0},o);const k=Array.isArray(o.s)?o.s[1]:o.s,p=[o.p[0],o.p[1],o.p[2]],sea=o.sea??o.p[1],q={mat:ROCK(),M:K.M4(p,o.yaw,o.pitch,o.roll,o.s),id:o.id,shadow:o.shadow,mirror:!!o.mirror,tex:{uStone:stone},u:{uBase:p[1]-sea,uTune:[k,o.wet,o.die??((Math.abs(p[0]*7.1+p[2]*3.3))%7)]}};return two(q,S.m['rock '+o.kind],S.m['rock '+o.kind+' far'],'r'+o.kind+p[0].toFixed(1)+p[2].toFixed(1),o.far,(o.kind==='cobble'?22:45)*k);};

/* ---------- THE MAN AT THE STEEL PAN ----------
   His own frame: x ahead, y up, z to his right, nought is where he sits. Made in clay and cloth by drive/isle/man.py; here he moves.
   Time comes in as T, so any picture can be drawn on its own; nothing is remembered from one to the next. */
const man=await unpack('man.bin'),J=man.J,BAR=1.96276,BAR0=.4004,BEAT=BAR/2;
{const q=man.shapes.man,N=q.n,uv=new Float32Array(N*2),col=new Float32Array(N*4),m=q.more;for(let i=0;i<N;i++){uv[i*2]=m.bones[i*3]+16*m.bones[i*3+1]+256*m.bones[i*3+2];uv[i*2+1]=m.w[i*2]+m.w[i*2+1]/256;col[i*4]=m.mat[i];col[i*4+1]=m.ao[i]/255;col[i*4+2]=m.hang[i]/255;col[i*4+3]=m.tone[i]/255;}S.m.man=K.mesh({pos:q.pos,nrm:q.nrm,idx:q.idx,uv,col});S.m.man.rad=1.4;man.shapes=0;}
/* turning about a point, as [9 numbers of the turn (columns), 3 of the place] kept in one list of 16 */
const mI=()=>[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],rotAt=(o,q)=>{const m=K.M4([0,0,0]);const [x,y,z,w]=q;m[0]=1-2*(y*y+z*z);m[1]=2*(x*y+w*z);m[2]=2*(x*z-w*y);m[4]=2*(x*y-w*z);m[5]=1-2*(x*x+z*z);m[6]=2*(y*z+w*x);m[8]=2*(x*z+w*y);m[9]=2*(y*z-w*x);m[10]=1-2*(x*x+y*y);const r=[0,1,2].map(i=>m[i]*o[0]+m[4+i]*o[1]+m[8+i]*o[2]);for(let i=0;i<3;i++)m[12+i]=o[i]-r[i];return m;},
  at4=(m,p)=>[0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]),dir4=(m,p)=>[0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]);
/* a limb's frame: x along it, y towards up; and what carries a limb from where it was made to where it is now */
const fr=(o,x,up)=>{const X=nrm(x),Z=nrm(cross(X,up)),Y=cross(Z,X);return [...X,0,...Y,0,...Z,0,...o,1];},
  inv=m=>{const o=mI();for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[j*4+i]=m[i*4+j];for(let i=0;i<3;i++)o[12+i]=-(m[i*4]*m[12]+m[i*4+1]*m[13]+m[i*4+2]*m[14]);return o;},go=(now,then)=>K.mul4(now,inv(then));
/* a limb of two bones from s towards w, its joint bending towards pole: where the joint is */
const reach=(s,w,a,b,pole)=>{const d=sub(w,s),l=cl(len(d),Math.abs(a-b)+.01,(a+b)*.999),u=nrm(d),c=(a*a+l*l-b*b)/(2*l),h=Math.sqrt(Math.max(0,a*a-c*c));let q=sub(pole,s);q=nrm(add(q,u,-dot(q,u)));return add(add(s,u,c),q,h);};
/* the steel pan in front of him: its middle, its tilt towards him, and where each note lies (fifths round the rim, octaves inside, as on a real one) */
const PC=[.665,.285,0],PT=.12,PR=.272,panY=r=>-.012-.092*(1-Math.pow(r/PR,2)),pan3=(x,y,z)=>[PC[0]+x*Math.cos(PT)-y*Math.sin(PT),PC[1]+x*Math.sin(PT)+y*Math.cos(PT),PC[2]+z];
const spot=m=>{const a=((m%12+12)%12*7%12)/12*TAU+.4,r=m>=80?.055:m>=72?.115:.185,x=Math.cos(a)*r,z=Math.sin(a)*r;return {x:x*.8-.01,z,y:panY(Math.hypot(x*.8,z))};};
/* who plays what: each note goes to the hand that is free and near. -> for each hand its blows [{t,k,x,z}] */
const PLAY=new Map(),share=notes=>{const key=notes.length+':'+(notes[0]||'')+':'+(notes[notes.length-1]||'');let H=PLAY.get(key);if(H)return H;H=[[],[]];const L=notes.filter(n=>n[1]>.12).slice().sort((a,b)=>a[0]-b[0]);let last=[-9,-9],hand=0;
  for(const [t,k,m] of L){const q=spot(m),c=[0,1].map(h=>{const l=H[h][H[h].length-1],g=t-last[h],side=h?-1:1,far=l?Math.hypot(q.x-l.x,q.z-l.z):0;return (g<.13?90:g<.26?3.2*(.26-g)/.13:0)+far/Math.max(g,.1)*1.1+Math.max(0,-side*q.z-.05)*9+(h===hand&&g<.6?.35:0);});
    hand=c[0]<=c[1]?0:1;if(c[hand]>50)continue;const cross_=(hand?1:-1)*q.z>.09?.4:1;last[hand]=t;H[hand].push({t,k:cl(k,.25,1),x:q.x,z:q.z*cross_+(hand?-.012:.012),y:0});}
  for(const h of H)for(const b of h)b.y=panY(Math.hypot(b.x,b.z));PLAY.set(key,H);return H;};
/* the tip of one stick at T, over the pan: [x,z, height above the steel, how far the wrist has drawn back 0..1].
   It bounces off a blow, travels, draws back and comes down on the next; when nothing is near it hovers, breathing */
const stick=(H,h,T)=>{const L=H[h],sd=h?-1:1;let i=0,j=L.length;while(i<j){const m=(i+j)>>1;if(L[m].t<=T)i=m+1;else j=m;}const a=L[i-1],b=L[i],rx=-.075+.018*n1(T*.35,3+h),rz=sd*(.095+.02*n1(T*.3,5+h)),rh=.105+.012*Math.sin(T*1.6+h*2);
  const far=1.05,D=a&&b?b.t-a.t:99;
  if(D<far){const u=(T-a.t)/D,e=K.s5((u-.06)/.84),A=cl(.030+.17*D,.045,.17)*(.62+.5*b.k),v=4*u*(1-u)*(1+.55*(u-.5));return [mix(a.x,b.x,e),mix(a.z,b.z,e),A*v,cl(v*(.30+A*5.2))];}
  /* away from the last blow, and later towards the next */
  const A=a?T-a.t:9,B=b?b.t-T:9,o=K.s5(A/.75),q=K.s5(B/.62);let x=rx,z=rz,y=rh,w=.32;
  if(o<1&&a){x=mix(a.x,x,o);z=mix(a.z,z,o);y=rh*o+.075*a.k*4*(A/.75)*Math.pow(1-Math.min(1,A/.75),2);w=.32*o+.35*Math.max(0,4*(A/.6)*(1-A/.6))*(A<.6?1:0)*.5;}
  if(q<1&&b){const p=B/.62,up=.085*(.5+b.k)*Math.sin(Math.PI*Math.min(1,p))*(1-.3*p);x=mix(b.x,x,q);z=mix(b.z,z,q);y=y*q+up;w=mix(cl(up*8),w,q);}
  return [x,z,y,w];};
const L0={};for(const n of 'RL'){const S0=J['sh'+n],E=J['el'+n],W=J['wr'+n];L0[n]={a:len(sub(E,S0)),b:len(sub(W,E)),v:sub(man.tip[n],W),d:man.stick[n]};}
const legA=len(sub(J.knR,J.hipR||J.hR)),legB=len(sub(J.anR,J.knR));
/* the whole of him at T: 13 bones */
const pose=(T,H,o)=>{const ph=(T-BAR0)/BEAT,beat=ph-Math.floor(ph),bar=(T-BAR0)/BAR,down=Math.pow(.5+.5*Math.cos(TAU*beat),1.6),lift=o.look||0,B=[];
  const now=[stick(H,0,T),stick(H,1,T)];let ax=0,az=0,w0=0;for(let i=-4;i<=4;i++){const w=1-Math.abs(i)/5,p=stick(H,0,T+i*.13),q=stick(H,1,T+i*.13);ax+=w*(p[0]+q[0])/2;az+=w*(p[1]+q[1])/2;w0+=w;}ax/=w0;az/=w0;
  /* the trunk: it rocks from side to side over a bar, gives a little on every beat, leans after the hands, and breathes */
  const rock=.046*Math.sin(Math.PI*(ph+.12))+.014*n1(T*.23,9),give=.020*down+.012*n1(T*.31,11)-.05*lift+.16*Math.max(0,ax),turn=-.32*az+.05*Math.sin(Math.PI*(ph+.45)),br=Math.sin(TAU*T/3.93);
  const W=J.waist,qc=K.qm(K.qm(K.qa([0,1,0],turn),K.qa([1,0,0],rock)),K.qa([0,0,1],-give)),C=rotAt(W,qc);{const s=1+.012*br,c=at4(C,J.chest),m=mI();m[0]=s;m[10]=1+.007*br;for(let i=0;i<3;i+=2)m[12+i]=c[i]*(1-m[i*5]);m[13]=.0025*br;B[1]=K.mul4(m,C);}
  B[0]=mI();
  /* neck and head: a nod that falls on the beat, the ear leaning into the drum; look 1: he lifts his eyes to the horizon */
  const nod=.085*down*(1-.5*lift)-.02+.03*n1(T*.27,13)-.46*lift,yaw=turn*.4-1.0*az*(1-lift)+.05*n1(T*.19,15),ear=-rock*1.25+.05*Math.sin(Math.PI*(ph-.2))+.02*n1(T*.37,17);
  const hq=f=>K.qm(K.qm(K.qa([0,1,0],yaw*f),K.qa([1,0,0],ear*f)),K.qa([0,0,1],-nod*f));B[2]=K.mul4(B[1],rotAt(J.neck,hq(.4)));B[3]=K.mul4(B[2],rotAt(J.skull,hq(.6)));
  /* the arms: the stick says where the hand must be, the hand where the elbow goes */
  ['R','L'].forEach((n,h)=>{const sd=h?-1:1,s=now[h],l=L0[n],tip=pan3(s[0],panY(Math.hypot(s[0],s[1]))+s[2]+.006,s[1]);
    const pitch=-.76+.85*(1-Math.exp(-Math.max(0,s[2])*4.3)),side=cl(.55*(s[1]*sd-.10),-.12,.2)*1.0-.21,d=nrm([Math.cos(pitch)*Math.cos(side),Math.sin(pitch),Math.cos(pitch)*Math.sin(side)*sd]),up=[-.8*s[2],1,.30*sd];
    const F1=fr([0,0,0],d,up),F0=fr([0,0,0],l.d,[0,1,.30*sd]),R=go(F1,F0),wr=sub(tip,dir4(R,l.v));
    let S0=at4(B[1],J['sh'+n]);S0=[S0[0],S0[1]+.004*br+.05*Math.max(0,s[2]-.05),S0[2]];const far=len(sub(wr,S0))-(l.a+l.b)*.90;if(far>0)S0=add(S0,nrm(sub(wr,S0)),Math.min(.07,far*.6));
    const pole=add(at4(B[1],J['el'+n]),[-.02,-.10,(.05+.5*s[2])*sd]),E=reach(S0,wr,l.a,l.b,pole),p0=add(J['el'+n],[-.02,-.10,.05*sd]),k=h?7:4;
    const u1=sub(pole,S0),u0=sub(p0,J['sh'+n]);B[k]=go(fr(S0,sub(E,S0),u1),fr(J['sh'+n],sub(J['el'+n],J['sh'+n]),u0));B[k+1]=go(fr(E,sub(wr,E),mix([...up],[0,1,.3*sd],.5)),fr(J['el'+n],sub(J['wr'+n],J['el'+n]),[0,1,.30*sd]));
    const m=R.slice();for(let i=0;i<3;i++)m[12+i]=wr[i]-(R[i]*J['wr'+n][0]+R[4+i]*J['wr'+n][1]+R[8+i]*J['wr'+n][2]);B[k+2]=m;});
  /* his right heel keeps time */
  {const up=.034*(1-Math.pow(.5+.5*Math.cos(TAU*(beat-.02)),.8))*(1-.3*lift),toe=[J.anR[0]+.12,man.sole+.01,J.anR[2]],a=Math.asin(up/.15),F=rotAt(toe,K.qa([0,0,1],-a)),an=at4(F,J.anR),hp=J.hR,kp=add(J.knR,[.1,.3,.03]),kn=reach(hp,an,legA,legB,kp),up0=[.3,1,.1];B[10]=go(fr(hp,sub(kn,hp),up0),fr(hp,sub(J.knR,hp),up0));const f=[1,.1,.1];B[11]=go(fr(kn,sub(an,kn),f),fr(J.knR,sub(J.anR,J.knR),f));B[12]=F;}
  const M=new Float32Array(13*16);B.forEach((b,i)=>M.set(b,i*16));return {M,B,now};};
const MAN=()=>K.mat('isle man',{two:true,vdecl:NOISE+WAS+`uniform mat4 uB[13];uniform mat4 uBp[13];uniform vec4 uLag;uniform vec4 uLagp;uniform vec4 uAir;uniform vec2 uTT;out vec3 vRest;
vec3 carry(vec3 p,inout vec3 n,mat4 A,vec3 lag,float t){vec3 q=(A*vec4(p,1.)).xyz;n=normalize(mat3(A)*n);float h=aCol.b;
  if(aCol.r>1.5&&aCol.r<2.5)q+=lag*pow(h,1.6)+vec3(uAir.x,0.,uAir.y)*h*h*.012*(1.+.6*sin(t*4.1+p.z*31.+p.y*17.));
  else if(h>0.){/* the loose edges lift in the wind, a wave running down the cloth */float g=uAir.z*h,s=sin(t*5.3-p.y*16.+p.z*9.)+.6*sin(t*8.7-p.y*27.+p.x*21.+1.3)+.8*(vn(vec2(t*1.1,p.z*5.))-.5);q+=n*g*.011*s+vec3(uAir.x,.25*(s+.5),uAir.y)*g*.020*(1.+.5*s);}
  return q;}`,
 vert:`void vertex(inout vec3 p,inout vec3 n){int k=int(aUV.x+.5),a=k&15,b=(k>>4)&15,c=k>>8;float u=floor(aUV.y)/255.,v=fract(aUV.y)*256./255.,w=1.-u-v;vRest=p;vec3 q=p,m=n;p=carry(q,n,uB[a]*w+uB[b]*u+uB[c]*v,uLag.xyz,uTT.x);was(p,carry(q,m,uBp[a]*w+uBp[b]*u+uBp[c]*v,uLagp.xyz,uTT.y));}`,
 decl:`in vec3 vRest;uniform vec3 uBack;uniform vec3 uShirt;uniform vec3 uCloth;uniform vec3 uSkin;`+GRIT,
 surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){float m=vC.r;vec3 p=vRest;s.ao=vC.g;mirror=.5+.5*vC.g;float near=1.-smoothstep(3.,9.,length(uCam-vP));
  if(m<.5){s.diff=uSkin*(.88+.24*vn(p.xy*14.+p.z*11.));s.rough=.46;s.F0=vec3(.032);{float b=smoothstep(.2,.7,vC.a+(vn(p.xy*420.+p.z*300.)-.5)*.35);s.diff=mix(s.diff,vec3(.012,.009,.008),b*.9);s.rough=mix(s.rough,.85,b);}
    /* skin lets a little light round its edges */
    float e=1.-abs(dot(s.N,s.V));em+=uSkin*vec3(1.4,.55,.35)*uBack*e*e*e*.30*vC.g;if(near>.01){float v;s.N=normalize(s.N-grit(vec3(p.x*.8+p.y*.6,p.y*.8-p.x*.6,p.z)*230.+vn(p.xy*30.)*3.,s.N,.03*near,v));}return;}
  if(m<2.5){s.diff=vec3(.014,.011,.010)*(.7+.6*vn(vec2(p.y*160.,p.z*40.)));s.rough=.62;s.F0=vec3(.045);if(near>.01){float v;s.N=normalize(s.N-grit(p*vec3(210.,90.,210.),s.N,.5*near,v));}return;}
  if(m<4.5){bool sh=m<3.5;vec3 c=sh?uShirt:uCloth;if(vC.a>.5)c=vec3(.17,.050,.030);float v;vec3 g=grit(p*vec3(34.,13.,34.),s.N,.10,v);c*=.86+.28*v;if(near>.01){vec2 w=sin(vec2(p.y*2600.,(p.x+p.z)*2600.));c*=1.+.10*near*(w.x*w.y);}
    s.diff=c*mix(.55,1.,vC.g);s.N=normalize(s.N-g);s.rough=.88;s.F0=vec3(.03);s.trans=sh?.62:.30;mirror=.4*vC.g;float e=1.-abs(dot(s.N,s.V));em+=c*uBack*vC.g*((sh?.38:.16)+.25*e*e);return;}
  if(m<5.5){s.diff=vec3(.24,.13,.06);s.rough=.42;return;}
  s.diff=vec3(.30,.030,.022);s.rough=.7;}`});
/* his pan: a bowl of beaten steel, sunk like a dish, a band round it, on three legs */
{const P=[],put=(x,y)=>P.push([x,y]);for(let i=0;i<=26;i++){const r=PR*i/26;put(Math.max(r,.0005),panY(r));}put(PR+.002,-.006);put(PR+.006,.004);put(PR+.011,.006);put(PR+.016,.001);put(PR+.015,-.007);put(PR+.009,-.011);put(PR+.008,-.09);put(PR+.007,-.125);put(PR+.004,-.128);put(PR+.002,-.124);put(PR+.003,-.02);
  /* each note is a shallow dish pressed into the bowl, with a groove hammered round it */
  const D=[];for(let m=60;m<88;m++){const q=spot(m);if(!D.some(d=>Math.hypot(d.x-q.x,d.z-q.z)<.03))D.push({x:q.x,z:q.z,r:m>=80?.028:m>=72?.036:.047});}
  const dent=(x,z)=>{let y=0;for(const d of D){const e=Math.hypot((x-d.x),(z-d.z))/d.r;y+=.0045*Math.exp(-Math.pow(e/.62,4))-.0030*Math.exp(-Math.pow((e-1)/.16,2));}return y;};
  const g=K.lathe(P,120,(a,i,[r,y])=>i<=26?[r,y+dent(Math.cos(a)*r,Math.sin(a)*r)]:[r,y]);const idx=[];for(let i=0;i<g.idx.length;i+=3)idx.push(g.idx[i],g.idx[i+1],g.idx[i+2]);
  const parts=[{pos:g.pos,uv:g.uv,idx,col:[1,0,0,1]}],so=man.sole-PC[1],t3=(p,r,n=8)=>parts.push(Object.assign(K.tube(p,r,n),{col:[0,1,0,1]}));
  /* the stand: a ring under the band and three splayed legs, a brace between them */
  const ring=[];for(let i=0;i<40;i++){const a=i/40*TAU;ring.push([Math.cos(a)*(PR+.012),-.134,Math.sin(a)*(PR+.012)]);}parts.push(Object.assign(K.tube(ring,.008,7,true),{col:[0,1,0,1]}));
  S.legs=[];for(const a of [.35,2.45,4.55]){const c=Math.cos(a),d=Math.sin(a),top=[c*(PR+.012),-.13,d*(PR+.012)],mid=[c*.17,so*.55,d*.17],ft=[c*.36,so+.005,d*.36];t3([top,[c*.25,-.24,d*.25],[c*.085,so*.62,d*.085],ft],(i,u)=>.0095);parts.push(Object.assign(K.tube([[c*.352,so+.03,d*.352],[c*.366,so-.012,d*.366]],.015,8),{col:[0,.4,0,1]}));}
  const br=[];for(let i=0;i<24;i++){const a=i/24*TAU;br.push([Math.cos(a)*.088,so*.62,Math.sin(a)*.088]);}parts.push(Object.assign(K.tube(br,.006,6,true),{col:[0,1,0,1]}));
  S.m.pan=K.mesh(K.join(parts));}
const PANM=()=>K.mat('isle pan',{two:true,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){float a=vC.g;if(a>.7){s.diff=vec3(.02);s.F0=vec3(.34,.34,.36);s.rough=.36;return;}if(a>.2){s.diff=vec3(.012);s.rough=.85;return;}
  vec2 q=vL.xz;float v=vn(q*90.),r=length(q);s.diff=vec3(.018,.017,.016);s.F0=mix(vec3(.62,.61,.60),vec3(.50,.42,.33),smoothstep(.45,.75,vn(q*13.+vL.y*9.))*.5);s.rough=.20+.10*v;s.ao=mix(.55,1.,smoothstep(-.14,-.02,vL.y));if(vL.y<-.02&&r>.2740){s.F0*=.8;s.rough+=.08;}}`});
/* K.drummer: p is the level of the sea under him; he sits 1.05 m above it on his own black rock (rock:false: p is the place he sits on) */
K.drummer=o=>{o=Object.assign({yaw:0,s:1,rock:true,notes:[],look:0,wind:1},o);const T=o.T??K.T,H=share(o.notes),h=o.high??1.05,p=o.rock?[o.p[0],o.p[1]+h*o.s,o.p[2]]:o.p,g=(f,t)=>typeof f==='function'?f(t):f,A=pose(T,H,{look:g(o.look,T)}),B=pose(T-1/30,H,{look:g(o.look,T-1/30)}),M=K.M4(p,o.yaw,0,0,o.s),c=Math.cos(o.yaw),s=Math.sin(o.yaw);
  /* the locks come after the head: how far the head has moved since a moment ago, given back slowly */
  const lag=(t,now)=>{const q=[J.skull[0]-.02,J.skull[1]-.02,0];let d=[0,0,0],w=0;for(let i=1;i<=5;i++){const e=at4(pose2(t-i*.05,H,g(o.look,t-i*.05)),q),k=Math.sin(i*.62)*Math.exp(-i*.25);d=add(d,sub(e,at4(now.B[3],q)),k);w+=k;}d=[d[0]/w*1.5,d[1]/w*.6,d[2]/w*1.5];const l=len(d),m=.05;return [d[0]*m/(m+l),d[1]*m/(m+l),d[2]*m/(m+l),0];};
  const [wx,wz]=wdir(),G=gust(p[0],p[2],T)*o.wind*K.wind.k,air=[(wx*c-wz*s)*G,(wx*s+wz*c)*G,.35+G*1.1,0],q={mesh:S.m.man,mat:MAN(),M,id:(o.id||'drummer')+' man',mirror:!!o.mirror,shadow:o.shadow,u:{uB:A.M,uBp:B.M,uLag:lag(T,A),uLagp:lag(T-1/30,B),uAir:air,uTT:[T,T-1/30],uBack:back(),uShirt:o.shirt||[.50,.47,.42],uCloth:o.trousers||[.20,.17,.14],uSkin:o.skin||[.115,.058,.034]}};
  K.props.push(q);const PM=K.mul4(M,K.M4(PC,0,PT,0));if(o.pan!==false)K.props.push({mesh:S.m.pan,mat:PANM(),M:PM,id:(o.id||'drummer')+' pan',mirror:!!o.mirror,shadow:o.shadow});
  if(o.rock)K.rock({kind:'seat',p,sea:o.p[1],yaw:o.yaw,s:o.s,wet:.12,id:(o.id||'drummer')+' rock',die:1.7});
  const w=v=>at4(M,v);return {seat:p,pan:w(PC),panM:PM,panR:PR*o.s,head:w(at4(A.B[3],man.head)),tips:['R','L'].map((n,i)=>w(pan3(A.now[i][0],panY(Math.hypot(A.now[i][0],A.now[i][1]))+A.now[i][2]+.006,A.now[i][1]))),blows:H};};
/* the head alone, for its hair */
const pose2=(t,H,look)=>pose(t,H,{look}).B[3];

/* ---------- THE ISLAND ---------- about 42 m long (x -21..21), 17 m wide: a bank of dark sand, black rocks at both ends and in the water, eight palms, sea scrub, grass, what the sea left.
   its own frame: x along it, the open sand spit towards +x; the crystal's side is -z */
const edge=(x,z)=>{const u=x/20.5,w=6.6*Math.pow(Math.max(0,1-Math.pow(Math.abs(u+.12)/1.02,2.6)),.62)*(1-.42*ss(.15,.9,u))+.9*n1(x*.21,31)+.45*n1(x*.6,32),c=1.6*Math.sin(x*.11+.4)-2.6*ss(.35,1.05,u)*u;return w-Math.abs(z-c);};   /* metres inside the shore */
const hill=(x,z)=>{const e=edge(x,z),h=e<0?.30*e*.55:1.28*(1-Math.exp(-e*.26))*(1-.45*ss(4,19,x));return h-.10+(e>.8?ss(.8,3,e):0)*(.11*n1(x*.55+z*.2,33)*1.3+.10*n1(z*.7-x*.15,34)+.05*n1(x*1.7+z*1.1,35))-.0;};
K.isleY=hill;
{const nx=190,nz=88,X=i=>-23.5+47*i/nx,Z=j=>-11+22*j/nz,pos=[],col=[],ix=new Int32Array((nx+1)*(nz+1)).fill(-1),idx=[];for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++){const x=X(i)+.06*hsh(i*89+j,3),z=Z(j)+.06*hsh(i*57+j,4),y=hill(x,z);if(y<-.62)continue;ix[i*(nz+1)+j]=pos.length/3;pos.push(x,y,z);col.push(1,0,0,1);}
  for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){const a=ix[i*(nz+1)+j],b=ix[i*(nz+1)+j+1],c=ix[(i+1)*(nz+1)+j],d=ix[(i+1)*(nz+1)+j+1];if(a>=0&&b>=0&&c>=0)idx.push(a,b,c);if(b>=0&&d>=0&&c>=0)idx.push(b,d,c);}S.m.sand=K.mesh({pos,col,idx});}
const SAND=()=>K.mat('isle sand',{vdecl:`out float vH;out vec3 vIn;uniform float uBase;`,vert:`void vertex(inout vec3 p,inout vec3 n){vH=uBase+dot(vec3(uM[0].y,uM[1].y,uM[2].y),p);vec2 k=-n.xz/max(length(n.xz),1e-4);vIn=uM[0].xyz*k.x+uM[2].xyz*k.y;}`,decl:`in float vH;in vec3 vIn;`,
 surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){vec2 q=vL.xz;vec3 a=vnd(q*1.3),b=vnd(q*7.),c=vnd(q*vec2(46.,46.));float vd=length(uCam-vP),near=1.-smoothstep(6.,28.,vd),h=vH+(a.x-.5)*.10+(b.x-.5)*.02;
  float wet=1.-smoothstep(.07,.24,h),damp=1.-smoothstep(.2,.42,h);vec2 rp=vec2(sin((q.x*.55+q.y+a.x*.8)*17.),0.);
  vec3 col=mix(vec3(.225,.180,.130),vec3(.29,.235,.17),a.x)*(.80+.25*b.x+.22*(c.x-.5)*near);col=mix(col,col*vec3(.42,.40,.40),damp);col=mix(col,col*.55,wet);
  /* the line of weed and broken shell the last tide left */
  float w=exp(-pow((h-.36)/.05,2.))*smoothstep(.42,.6,b.x+.3*a.x);col=mix(col,vec3(.022,.018,.011),w*.85);vec2 cl=floor(q*23.),cf=fract(q*23.)-.5;float cr=h12(cl),sh=smoothstep(.965,.975,cr)*smoothstep(1.,.7,length((cf-vec2(h12(cl+7.)-.5,h12(cl+13.)-.5)*.5)*vec2(1.,1.+h12(cl+3.)))/(.10+.22*h12(cl+21.)))*smoothstep(.55,.2,h)*(1.-smoothstep(5.,15.,vd))*step(.45,b.x);col=mix(col,vec3(.5,.46,.42),sh*.6);
  s.diff=col;vec2 g=a.yz*.10+b.yz*.05*(1.-wet)+(c.yz*.16+vec2(.55,1.)*rp.x*.05*(1.-damp))*near*(1.-.8*wet);s.N=normalize(s.N-vec3(g.x,0.,g.y));s.rough=mix(.92,.22,wet);s.clear=wet*.9;s.clearR=.07;s.Nc=normalize(vec3(-a.y*.02,1.,-a.z*.02));s.F0=vec3(.035);mirror=mix(.25,1.,wet);s.ao=.55+.45*vC.r;
  /* looking inland, the wet edge mirrors the dark bank and the bushes, not the sky behind them */
  vec3 R=reflect(-s.V,s.Nc);float bank=smoothstep(-.45,.05,dot(R,vIn))*(1.-smoothstep(.10,.42,R.y));s.clear*=1.-.92*bank;mirror*=1.-.85*bank;}`});
/* green things near the ground: bushes of thick shining leaves in rosettes, and dune grass. col.a: how much the wind moves it, col.g its age */
const leafy=(o,p,d,up,l,w,age,r,sh,curl)=>{const s=nrm(cross(d,up)),n=cross(s,d),b=o.pos.length/3;for(const [v,k] of [[0,.22],[.45,.85],[.8,1],[1,.35]]){const c=[0,1,2].map(i=>p[i]+d[i]*l*v+n[i]*(l*.10*Math.sin(v*2.6)-curl*l*v*v));for(const z of [-1,0,1]){o.pos.push(...[0,1,2].map(i=>c[i]+s[i]*z*w*k+n[i]*Math.abs(z)*w*k*.45));o.nrm.push(...nrm([0,1,2].map(i=>n[i]-s[i]*z*.4)));o.uv.push(z*.5+.5,v);o.col.push(r,age,sh,.35+.65*v);}}
  for(let j=0;j<3;j++)for(let z=0;z<2;z++){const a=b+j*3+z;o.idx.push(a,a+3,a+1,a+1,a+3,a+4);}};
const bush=(o,x,z,R,H,rnd)=>{const y0=hill(x,z)-.05,N=Math.round(24*R*R+12);for(let i=0;i<N;i++){const a=rnd()*TAU,q=Math.sqrt(rnd()),e=[x+Math.cos(a)*q*R,0,z+Math.sin(a)*q*R];e[1]=y0+H*(1-q*q*.8)*(.62+.45*rnd());const b=[x+Math.cos(a)*q*R*.25,y0,z+Math.sin(a)*q*R*.25],m=[mix(b[0],e[0],.6),y0+(e[1]-y0)*.45,mix(b[2],e[2],.6)];
    if(i%2===0){const t=K.tube([b,m,e],(k,u)=>.012-.006*u,4);const c0=o.pos.length/3;o.pos.push(...t.pos);o.nrm.push(...K.normals(t.pos,t.idx));for(let k=0;k<t.pos.length/3;k++){o.uv.push(.5,-1);o.col.push(.5,.9,.4,.3);}for(const k of t.idx)o.idx.push(k+c0);}
    const ax=nrm(add(sub(e,m),[Math.cos(a)*.1,.18,Math.sin(a)*.1])),n=9+(rnd()*4|0),sh=cl(.35+.65*(e[1]-y0)/H);let s=nrm(cross(ax,[.3,.1,.9])),t=cross(ax,s);for(let k=0;k<n;k++){const f=k*2.4,op=mix(.35,1.35,k/n),c=[0,1,2].map(j=>s[j]*Math.cos(f)+t[j]*Math.sin(f)),d=nrm([0,1,2].map(j=>ax[j]*Math.cos(op)+c[j]*Math.sin(op)));leafy(o,add(e,ax,-.05*k/n),d,ax,.115+.05*rnd(),.024+.008*rnd(),rnd()*.6+.4*(k/n)*rnd(),rnd(),sh*(1-.35*k/n),.25);}}};
const grass=(o,x,z,n,H,rnd)=>{const y0=hill(x,z)-.03;for(let i=0;i<n;i++){const a=rnd()*TAU,q=.12*Math.sqrt(rnd()),l=H*(.5+.6*rnd()),th=mix(1.45,.85,rnd()),b=[x+Math.cos(a)*q,y0,z+Math.sin(a)*q],f=a+(rnd()-.5)*1.2,w=.0042+.002*rnd(),ag=rnd(),r=rnd(),c0=o.pos.length/3;let p=b,e=th;const s=[-Math.sin(f),0,Math.cos(f)];
    for(let j=0;j<=5;j++){const v=j/5,d=[Math.cos(f)*Math.cos(e),Math.sin(e),Math.sin(f)*Math.cos(e)],k=w*(j<5?1-.55*v:.05),nn=nrm(cross(s,d));for(const z1 of [-1,1]){o.pos.push(p[0]+s[0]*k*z1,p[1],p[2]+s[2]*k*z1);o.nrm.push(...nn);o.uv.push(z1*.5+.5,v);o.col.push(r,.35+.6*ag,.35+.65*v,v*1.0);}p=add(p,d,l/5);e-=.34*(.6+rnd()*.5)*(1+v);}
    for(let j=0;j<5;j++){const a1=c0+j*2;o.idx.push(a1,a1+2,a1+1,a1+1,a1+2,a1+3);}}};
const GREEN=()=>K.mat('isle green',{two:true,vdecl:NOISE+WAS+`uniform vec4 uAir;uniform vec2 uTT;vec3 bend(vec3 p,float t){vec3 q=p;float a=aCol.a;float g=.35+.65*vn(vec2(dot(p.xz,uAir.xy)*.16-t*1.05,p.z*.1))*uAir.z,s=sin(t*3.7+p.x*2.3+p.z*3.1+aCol.r*3.)+.6*sin(t*6.1+p.x*5.+aCol.r*6.28);q.xz+=uAir.xy*(a*a*(.085*g+.018*s*g));q.y+=a*a*.012*s*g;return q;}`,
 vert:`void vertex(inout vec3 p,inout vec3 n){vec3 q=p;p=bend(q,uTT.x);was(p,bend(q,uTT.y));}`,decl:`uniform vec3 uBack;`,
 surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){float a=vC.g,r=vC.r;if(vUV.y<-.5){s.diff=vec3(.09,.06,.04);s.rough=.9;s.ao=vC.b;mirror=.3;return;}vec3 c=mix(vec3(.050,.085,.026),vec3(.085,.115,.035),r);c=mix(c,vec3(.24,.18,.06),smoothstep(.62,1.,a)*.8);float rib=1.-smoothstep(.0,.10,abs(vUV.x-.5));s.diff=c*(.85+.35*rib);s.rough=.42;s.trans=.38;s.ao=vC.b*vC.b;mirror=.6*vC.b;em+=c*c*3.*uBack*s.trans*s.ao;}`});
/* where everything stands: [kind, x, z, yaw, size] and for rocks [kind, x, z, height above the ground, yaw, pitch, roll, size] */
const TREES=[[0,-8.6,-1.2,.35,1.02],[2,-10.4,1.9,2.75,1.05],[1,-6.2,1.5,1.2,.94],[3,-2.4,-1.7,4.1,.98],[4,-.6,1.9,-.5,1],[0,3.3,-.5,-.35,.9],[2,6.1,-.9,-.25,.98],[1,-12.9,.4,3.5,.80]];
const STONES=[['ledge',-17.4,-.4,.55,.5,.03,-.05,1.9],['stack',-19.9,1.4,.35,1.9,.1,.05,1.75],['wedge',-15.6,-3.5,.25,2.6,0,.08,1.45],['slab',-14.4,3.9,.05,.2,.05,-.04,1.3],['cobble',-17.0,3.4,.1,1.1,.2,.1,1.1],['reef',-22.3,-1.9,-.15,.35,0,0,1.5],['cobble',-13.0,-4.9,.05,.4,.1,.3,.7],['stack',-24.4,3.6,-.30,.7,.1,-.12,.95],['wedge',-18.6,-3.9,-.05,.6,.1,-.1,1.1],['cobble',-21.4,-3.9,-.1,2.2,.1,.2,.7],
 ['slab',13.4,-4.3,.10,-.5,-.05,.05,1.25],['wedge',16.6,-3.6,.20,3.9,.05,.03,1.5],['ledge',18.9,-5.4,.05,.6,0,.03,1.15],['stack',17.6,-1.6,.15,.9,.2,.1,1.0],['cobble',15.0,-1.7,.10,.9,.3,.1,.7],['stack',22.3,-4.2,-.30,2.4,-.1,.1,.95],['reef',20.6,-2.0,-.12,2.9,0,.05,1.0],['cobble',24.9,-5.6,-.15,1.1,.2,0,.62],
 ['ledge',-5.0,-6.9,-.10,2.9,.04,.06,.95],['cobble',-7.3,-6.2,-.05,.3,.2,.2,.62],['wedge',-2.7,-6.9,-.12,1.2,0,.1,.62],['cobble',1.9,-6.3,-.02,2.3,.1,.0,.5],['slab',7.6,4.4,-.05,1.2,0,.05,.8],['cobble',4.9,3.9,.02,1.9,.2,.1,.45],['cobble',9.9,-4.3,.0,.2,0,.2,.42],['slab',7.2,-5.4,-.18,2.0,0,-.05,.6]];
{const rnd=dice(4242),o={pos:[],nrm:[],uv:[],col:[],idx:[]};for(const [x,z,R,H] of [[-12.2,-1.9,1.6,1.35],[-10.6,-.3,1.3,1.2],[-9.3,3.0,1.2,1.0],[-7.4,-2.7,1.1,.85],[-5.2,.6,1.7,1.45],[-3.6,2.4,1.3,1.0],[-6.8,2.2,1.2,1.1],[.8,-2.4,.9,.65],[1.4,.8,1.5,1.2],[2.8,1.9,1.0,.75],[-14.4,1.0,1.6,1.3],[5.1,1.0,1.0,.7],[-1.6,-3.3,.7,.5],[-13.6,-3.6,.9,.65]])bush(o,x,z,R,H,rnd);
  for(let i=0;i<170;i++){const x=-14+25*rnd(),z=-5+10*rnd(),e=edge(x,z);if(e<1.7+rnd()*1.6||n1(x*.35+z*.3,51)<-.1+.5*rnd()*0)continue;grass(o,x,z,16+(rnd()*22|0),.42+.3*rnd(),rnd);}
  S.m.green=K.mesh(o);S.greenT=o.idx.length/3;
  /* what lies on the sand: fallen fronds, nuts, a trunk the sea brought */
  const l={pos:[],nrm:[],uv:[],col:[],idx:[]};for(const [x,z,az] of [[-5.0,-3.3,.6],[2.6,1.9,2.2],[5.3,-1.9,4.0]]){const b=l.pos.length/3;frond(l,{id:0,az,age:1,th:.16,bend:.16,side:.4,twist:.2,L:3.6,pet:.2,n:44,leaf:.72,bare:.2,torn:.3,snap:0,at:[x,hill(x,z)+.03,z]},rnd,false);
      for(let i=b;i<l.pos.length/3;i++){const X=l.pos[i*3],Z=l.pos[i*3+2],g=hill(X,Z)+.02+.03*(l.uv[i*2+1]);l.pos[i*3+1]=Math.max(g,Math.min(l.pos[i*3+1],g+.07));}}
  for(let i=0;i<13;i++){const x=-9+15*rnd(),z=-3+5.4*rnd(),r=.10+.025*rnd();add4(l,ball([x,hill(x,z)+r*.6,z],[r*1.15,r,r],12,8),-2,1,[0,.75+.25*rnd(),.7,rnd()]);}
  {const x0=8.6,z0=-3.2,pt=[];for(let i=0;i<=12;i++){const u=i/12,x=x0+3.4*u,z=z0+.5*u+.12*Math.sin(u*5);pt.push([x,hill(x,z)+.10+.10*u,z]);}const t=K.tube(pt,(i,u)=>.13-.05*u+.012*Math.sin(i*2.7),10);add4(l,t,-3,1,[0,.9,.8,.4]);}
  S.m.litter=K.mesh(l);}
K.isle=o=>{o=Object.assign({yaw:0,s:1},o);const T=o.T??K.T,M=K.M4(o.p,o.yaw,0,0,o.s),at=v=>[0,1,2].map(i=>M[i]*v[0]+M[4+i]*v[1]+M[8+i]*v[2]+M[12+i]),id=o.id||'isle',u={uBase:0},c=Math.cos(o.yaw),s=Math.sin(o.yaw),[wx,wz]=wdir(),k=(o.wind??1)*K.wind.k;
  K.props.push({mesh:S.m.sand,mat:SAND(),M,id:id+' sand',u,mirror:!!o.mirror});
  const n0=K.props.length;TREES.forEach(([kind,x,z,yaw,q],i)=>K.palm({p:at([x,hill(x,z)-.12,z]),kind,yaw:o.yaw+yaw,s:o.s*q,T,far:o.far,wind:o.wind,id:id+' palm'+i,mirror:o.mirror}));
  STONES.forEach(([kind,x,z,h,yaw,pitch,roll,q],i)=>K.rock({kind,p:at([x,Math.max(hill(x,z),-.25)+h+.0,z]),sea:o.p[1],yaw:o.yaw+yaw,pitch,roll,s:q*o.s,far:o.far,die:i*.37,id:id+' rock'+i,mirror:o.mirror}));
  K.props.push({mesh:S.m.green,mat:GREEN(),M,id:id+' green',shadow:false,mirror:false,u:{uAir:[(wx*c-wz*s),(wx*s+wz*c),k,0],uTT:[T,T-1/30],uBack:back()}});
  K.props.push({mesh:S.m.litter,mat:PALM(),M,id:id+' litter',shadow:false,mirror:false,u:{uF:new Float32Array(160),uFp:new Float32Array(160),uCrown:[0,0,0,1],uSway:[0,0,0,0],uTT:[0,0],uBack:back()}});
  return {at,ground:(x,z)=>at([x,hill(x,z),z])};};

/* ---------- BIRDS ---------- frigate birds: long bent wings, forked tail; a few slow beats, then a glide */
{const o={pos:[],nrm:[],uv:[],col:[],idx:[]};add4(o,ball([.02,0,0],[.40,.075,.085],10,8,(x,y,z)=>1-.25*x*x*(x<0?1:0)),0,0,[0,0,0,1]);add4(o,ball([.40,.03,0],[.085,.05,.045],8,6),0,0,[0,0,0,1]);add4(o,K.tube([[.46,.03,0],[.56,.022,0],[.615,.0,0]],(i,u)=>.017*(1-.8*u),5),0,0,[0,0,0,1]);
  for(const sd of [-1,1]){const b=o.pos.length/3,N=12;for(let i=0;i<=N;i++){const u=i/N,z=sd*(.05+1.08*u),lead=.16+.20*ss(0,.42,u)-.62*Math.pow(Math.max(0,u-.42)/.58,1.35),ch=mix(.27,.20,ss(0,.45,u))*(1-Math.pow(u,3.2)*.93);for(let k=0;k<=3;k++){const c=k/3;o.pos.push(lead-ch*c,.03*Math.sin(c*2.6)*(1-u*.7),z);o.nrm.push(0,1,0);o.uv.push(0,0);o.col.push(u*sd,c,0,1);}}
    for(let i=0;i<N;i++)for(let k=0;k<3;k++){const a=b+i*4+k;o.idx.push(a,a+4,a+1,a+1,a+4,a+5);}
    add4(o,K.tube([[-.26,0,sd*.015],[-.46,.005,sd*.05],[-.74,.012,sd*.13]],(i,u)=>.042*(1-.8*u),5),0,0,[0,.5,0,1]);}
  S.m.bird=K.mesh(o);}
const BIRD=()=>K.mat('isle bird',{two:true,vdecl:WAS+`uniform vec4 uW;uniform vec4 uWp;
/* the wing turns at the shoulder, and again at the wrist a moment later; the hand twists as it is pushed down */
vec3 wing(vec3 p,inout vec3 n,vec4 w){float u=abs(aCol.r),d=sign(aCol.r);if(u<.001){p.y+=w.w;return p;}float a=u*1.08,j=.46,i=min(a,j),o=max(a-j,0.);float y=sin(w.x)*i+sin(w.x+w.y)*o,z=cos(w.x)*i+cos(w.x+w.y)*o;p.y+=y+w.w-(aCol.g-.3)*w.z*u*.16;p.z=d*(.05+z);n=normalize(vec3(0.,1.,-d*(w.x+(u>.42?w.y:0.))));return p;}`,
 vert:`void vertex(inout vec3 p,inout vec3 n){vec3 q=p,m=n;p=wing(q,n,uW);was(p,wing(q,m,uWp));}`,surf:`void surface(inout Surf s,inout vec3 em,inout float mirror){s.diff=vec3(.018,.016,.018);s.rough=.6;s.trans=.25;mirror=.3;}`});
K.birds=o=>{o=Object.assign({yaw:0,n:7,v:7,s:1,at:K.shot?K.shot.a:0},o);const T=o.T??K.T,c=Math.cos(o.yaw),s=Math.sin(o.yaw);for(let i=0;i<o.n;i++){const where=t=>{const x=-i*3.1*o.s+(t-o.at)*o.v+1.3*n1(t*.16,100+i),z=((i%2?1:-.55)*(.8+i*.75)+1.2*n1(t*.13,130+i))*o.s,y=(.35*i*Math.sin(i*2.1)+.9*n1(t*.19,160+i))*o.s;return [o.p[0]+c*x+s*z,o.p[1]+y,o.p[2]-s*x+c*z];},
    beat=t=>{const k=ss(.05,.45,n1(t*.21+i*.4,190+i)+.12),f=t*TAU*(1.75+.12*hsh(i,5))+i*1.7,A=.52*k;return [.25+A*Math.sin(f),-.40-.10*k+A*.62*Math.sin(f-1.05),A*1.4*Math.cos(f),-.05*k*Math.sin(f)];},p=where(T),q=where(T+.1),d=sub(q,p),e=where(T+.6),d2=sub(e,q),yw=Math.atan2(-d[2],d[0]),turn=K.wrap(Math.atan2(-d2[2],d2[0])-yw);
    K.props.push({mesh:S.m.bird,mat:BIRD(),M:K.M4(p,yw,cl(d[1]/len(d),-.3,.3),cl(-turn*3,-.6,.6),o.s),id:(o.id||'bird')+i,mirror:false,shadow:false,u:{uW:beat(T),uWp:beat(T-1/30)}});}};
return 'the island is here';
})()
