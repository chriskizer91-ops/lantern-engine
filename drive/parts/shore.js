(()=>{
const K=window.K,G=R.G,L=SL3.GLSL,W=window.__shore||(window.__shore={P:{},m:{}}),{cl,ss,mix,s5}=K,TA=Math.PI*2;
for(const k in W.m){W.m[k].drop&&W.m[k].drop();}W.m={};   /* loaded again: the old shapes go */
const PI=Math.PI,abs=Math.abs,sin=Math.sin,cos=Math.cos,hyp=Math.hypot;
/* dice that fall the same way every time */
const hsh=(n,k)=>{let h=Math.imul(n^Math.imul(k+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);h^=h>>>16;return (h>>>0)/4294967296;};
const dice=a=>()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const n1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*f*(f*(f*6-15)+10);return hsh(i,k)*(1-u)+hsh(i+1,k)*u;};
const n2=(x,y,k)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g),h=(a,b)=>hsh(Math.imul(a,73856093)^Math.imul(b,19349663),k);return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v;};
const MUD=()=>Object.assign({wet:[.105,.070,.045],dry:[.36,.28,.20]},K.MUD||{});
/* the water (or, where there is none, the ground): its height at a place, and the way the wind blows there */
const flood=()=>K.SALT?K.SALT.par():null,lev=(x,z)=>{const p=flood();return p&&K.flooded(x,z)?p.lev:K.gy(x,z);},windDir=()=>{const p=flood(),w=(p&&p.wind)||(K.FLOOD&&K.FLOOD.wind)||[-.55,.83],l=hyp(w[0],w[1])||1;return [w[0]/l,w[1]/l];};
/* gusts that travel over the plain and swell and die on their way, 0 calm .. 1.2, on the stunt's own clock */
const gustAt=(x,z,s)=>{const [a,b]=windDir(),l=x*a+z*b-6.5*s,q=x*b-z*a;return cl(.36+.62*(n2(l/29+q/80,q/70,1)-.5)+.44*(n2(l/11,q/19,2)-.5)+.22*(n2(l/4.3,q/7,3)-.5)+.12,0,1.2);};
/* a program, made once for each text */
const prog=(name,vs,fs,defs={NOTOWN:1})=>{const key=vs+fs+JSON.stringify(defs),h=W.P[name];if(h&&h.key===key)return h.p;const p=G.program('shore '+name,vs,fs,defs);G.finish(p);if(h&&h.p)gl.deleteProgram(h.p.p);W.P[name]={key,p};return p;};
/* where the trucks have been lately: what bends the grass and tears the smoke. A list of places with their speed, thinning into the past */
const wakes=(s,span=2.4,n=30)=>{const o=[];(K.F||[]).slice(0,6).forEach((F,i)=>{const y=F._y;for(let j=0;j<n;j++){const u=(j+.5)/n,t=span*u*u,dt=2*span*u/n,c=F.at(s-t);if(c.v>1)o.push({x:c.x,z:c.z,vx:c.vx,vz:c.vz,v:c.v,t,dt,i});}F._y=y;});return o;};
/* everything asked for in this picture. It empties itself: what is not asked for again is gone */
const Q=W.Q=W.Q||{};const empty=()=>{Q.old=false;for(const k of ['palms','reeds','posts','banks','fog','flares','torches'])Q[k]=[];Q.stamp=null;};empty();
const fresh=()=>{const k=K.T+'/'+K.s;if(Q.old||Q.stamp!==k){empty();Q.stamp=k;}if(W.done!==K.done){W.done=K.done;W.fields=new Map();W.clocks=new Map();}};W.fields=W.fields||new Map();W.clocks=W.clocks||new Map();
/* the stunt clock at a film time, remembered for the shot */
const clockAt=T=>{let v=W.clocks.get(T);if(v===undefined)W.clocks.set(T,v=K.shot?K.clock(K.shot,T):T);return v;};
const off=()=>window.X2&&X2.off;
/* light that arrives at a place, from every lamp there is, for thin things: iso is what they send every way, fwd what goes on the way it was going */
const LAMPS=`
vec3 lampSum(vec3 X,vec3 V,float iso,float fwd){float sd=saturate(dot(-V,uSunDir));vec3 c=uSunCol*(iso+fwd*pow(sd,6.));
  for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 Lv=A.xyz-X;float d2=dot(Lv,Lv);if(d2>A.w*A.w)continue;vec3 D=Lv*inversesqrt(d2);float a=falloff(d2,A.w);if(int(B.w+.5)==1)a*=smoothstep(C.w,C.w+.12,dot(-D,C.xyz));c+=B.rgb*a*(iso+fwd*pow(saturate(dot(-V,D)),5.));}
  if(uHL[0].w>0.){vec3 Lv=(uHL[0].xyz+uHL[1].xyz)*.5-X;float d2=dot(Lv,Lv);if(d2<uHL[4].w*uHL[4].w){vec3 D=Lv*inversesqrt(d2);float b=beam(-D,uHL[2].xyz,uHL[3].xyz,cross(uHL[3].xyz,uHL[2].xyz),uHL[1].w);c+=uHL[4].rgb*2.*b*falloff(max(d2,1.),uHL[4].w)*(iso+fwd*pow(saturate(dot(-V,D)),5.))*uHL[0].w;}}
  return c;}
`;
/* the far haze over a finished colour, as the rest of the shop does it */
const HAZE=`vec3 farHaze(vec3 col,vec3 P,float vd){float far=max(vd-160.,0.),a=1.-exp(-uFogDen*exp(-max(P.y,0.)*uFogFall)*far);if(a<=.002)return col;vec3 h=normalize(vec3(P.x-uCam.x,.02*vd,P.z-uCam.z));return mix(col,mix(uFogCol,uSkyOn>.5?skyDome(h,4.):uSkyHor,smoothstep(160.,700.,vd)),a);}
`;
const OUT3=`layout(location=0) out vec4 oCol;
#ifndef PROBE
layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#endif
`;
/* a shape with many copies: at[] its own corners (each [numbers, list]), n copies with k numbers each */
const copies=(at,idx,per)=>{const vao=gl.createVertexArray();gl.bindVertexArray(vao);const own=[];at.forEach(([n,a],i)=>{const b=gl.createBuffer();own.push(b);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,Float32Array.from(a),gl.STATIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,0,0);});
  const ib=idx&&gl.createBuffer();if(idx){gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,Uint32Array.from(idx),gl.STATIC_DRAW);}
  if(ib)own.push(ib);const b=gl.createBuffer(),k=per.reduce((a,c)=>a+c,0);own.push(b);let cap=0;const o={vao,k,n:0,drop(){gl.deleteVertexArray(vao);own.forEach(x=>gl.deleteBuffer(x));},put(A,n){gl.bindBuffer(gl.ARRAY_BUFFER,b);if(n>cap){cap=Math.max(64,n*2);gl.bufferData(gl.ARRAY_BUFFER,cap*k*4,gl.DYNAMIC_DRAW);}if(n)gl.bufferSubData(gl.ARRAY_BUFFER,0,A.subarray(0,n*k));o.n=n;},
    /* the copies from a on: a buffer holds several sorts one behind the other */
    from(a){gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);let off=0;per.forEach((c,i)=>{const l=at.length+i;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,c,gl.FLOAT,false,k*4,(a*k+off)*4);gl.vertexAttribDivisor(l,1);off+=c;});}};gl.bindVertexArray(null);return o;};

/* ---------- where things stand: worked out once for a shot, the same for the same seed ----------
   box [x0,x1,z0,z1] · p,r a round patch · row [[x,z],[x,z]], wide a strip · path,s0,s1,off [a,b],side a band along a truck's way. per: how many to 100 square metres (or n: how many) */
const roadOf=(o,own)=>{const out=[],S=K.shot;if(!S)return out;const s0=clockAt(S.a)-1.2,s1=clockAt(S.b)+.3,add=(f,r)=>{let l=null;for(let s=s0;s<s1;s+=.03){const p=f(s);if(!l||hyp(p[0]-l[0],p[1]-l[1])>.8){out.push([p[0],p[1],r]);l=p;}}};
  if(o.clear!==false&&own)for(const F of K.F||[])add(s=>F.path(s),o.gap??2.3);
  for(const c of o.clear||[]){if(typeof c==='function')add(c,o.gap??2.3);else if(typeof c[0]==='function')add(c[0],c[1]);else out.push(c);}return out;};
const spread=(o,D)=>{const seed=o.seed??1,rnd=dice(seed*7717+13),out=[];let area,at;
  if(o.box){const [a,c,b,d]=o.box;area=abs((c-a)*(d-b));at=(u,v)=>[a+(c-a)*u,b+(d-b)*v,1];}
  else if(o.path){const s0=o.s0??clockAt(K.shot.a)-1,s1=o.s1??clockAt(K.shot.b)+4,N=400,P=[],M=[0];for(let i=0;i<=N;i++){const s=s0+(s1-s0)*i/N,p=o.path(s);P.push(p);if(i)M.push(M[i-1]+hyp(p[0]-P[i-1][0],p[1]-P[i-1][1]));}const len=M[N],[a,b]=o.off||[3,9],two=!o.side;area=len*(b-a)*(two?2:1);
    at=(u,v)=>{const d=u*len;let i=0,j=N;while(j-i>1){const m=i+j>>1;if(M[m]<=d)i=m;else j=m;}const f=(d-M[i])/Math.max(M[j]-M[i],1e-6),tx=P[j][0]-P[i][0],tz=P[j][1]-P[i][1],l=hyp(tx,tz)||1;let sd=o.side||1,w=v;if(two){sd=v<.5?-1:1;w=(v*2)%1;}const e=sd*(a+(b-a)*w);return [mix(P[i][0],P[j][0],f)-tz/l*e,mix(P[i][1],P[j][1],f)+tx/l*e,1];};}
  else if(o.row){const [[a,b],[c,d]]=o.row,l=hyp(c-a,d-b)||1,w=o.wide??2;area=l*w;at=(u,v)=>[a+(c-a)*u-(d-b)/l*w*(v-.5),b+(d-b)*u+(c-a)/l*w*(v-.5),1];}
  else{const [a,b]=o.p||[0,0],r=o.r??6;area=PI*r*r;at=(u,v)=>{const q=r*Math.sqrt(u),f=v*TA;return [a+cos(f)*q,b+sin(f)*q,1-.45*u*u];};}
  const n=Math.min(o.max??4000,Math.round(o.n??area/100*(o.per??D.per)));
  /* evenly but not in rows: each new one stands in the widest gap there is (a golden-ratio walk) */
  const g=1.32471795724,a1=1/g,a2=1/g/g,u0=rnd(),v0=rnd(),road=roadOf(o,true),cell=new Map(),CS=4,key=(x,z)=>Math.floor(x/CS)+','+Math.floor(z/CS);for(const q of road){const m=Math.ceil(q[2]/CS)+1;if(q[2]>12){(cell.big=cell.big||[]).push(q);continue;}for(let i=-m;i<=m;i++)for(let j=-m;j<=m;j++){const k=key(q[0]+i*CS,q[1]+j*CS);let l=cell.get(k);if(!l)cell.set(k,l=[]);l.push(q);}}
  const free=(x,z,e)=>!(cell.big||[]).some(q=>hyp(x-q[0],z-q[1])<q[2]+e)&&!(cell.get(key(x,z))||[]).some(q=>hyp(x-q[0],z-q[1])<q[2]+e),patch=o.patch??D.patch??0,ps=o.patchSize??7;
  for(let i=0;i<n;i++){const u=(u0+(i+1)*a1)%1,v=(v0+(i+1)*a2)%1,q=at(u,v),r=[hsh(i,seed+50),hsh(i,seed+51),hsh(i,seed+52),hsh(i,seed+53),hsh(i,seed+54)];let k=q[2];if(patch>0){const m=n2(q[0]/ps,q[1]/ps,seed+9)*.62+n2(q[0]/ps*2.7,q[1]/ps*2.7,seed+10)*.38,e=ss(.36+.22*patch-.13,.36+.22*patch+.10,m);if(r[4]>mix(1,e,Math.min(1,patch*1.4)))continue;k*=mix(1,.55+.55*e,patch);}
    if(!free(q[0],q[1],D.rad??.3))continue;out.push({x:q[0],z:q[1],k,r,i});}
  return out;};
const LIVE={T:1,k:1,wind:1,draught:1,far:1,shadow:1};   /* may change from picture to picture: these move nothing */
const keyOf=(o,t,i)=>t+i+JSON.stringify(o,(k,v)=>LIVE[k]?undefined:typeof v==='function'?String(v):v);
const field=(t,i,o,make)=>{const k=keyOf(o,t,i);let f=W.fields.get(k);if(!f){f=make();W.fields.set(k,f);}return f;};
/* what the lens sees: is a ball of radius r at (x,y,z) in the picture; and how far away it looks, a long lens bringing things nearer */
const seer=U=>{const M=U.uVP,P=[];for(const [i,s] of [[0,1],[0,-1],[1,1],[1,-1]]){const a=[0,1,2,3].map(c=>M[c*4+3]+s*M[c*4+i]),l=hyp(a[0],a[1],a[2]);P.push(a.map(v=>v/l));}const z=[0,1,2,3].map(c=>M[c*4+3]),zl=hyp(z[0],z[1],z[2]);P.push(z.map(v=>v/zl));const c=U.uCam,tl=1/Math.max(abs(U.uProj[5]),.01)/.4228;
  return {sees:(x,y,z,r)=>{for(const p of P)if(p[0]*x+p[1]*y+p[2]*z+p[3]<-r)return false;return true;},far:(x,y,z)=>hyp(x-c[0],y-c[1],z-c[2])*tl,tl};};

/* ---------- PALMS ----------
   Seven trees, each grown once from its own dice: trunk, midribs, some three thousand leaflets. Every leaflet carries a number that says when it
   may be left out: far off only the first few are drawn, a little broader, and more thicken in between them as the lens comes near. So a palm never
   changes its shape from one picture to the next, and a hundred of them cost what two did */
/* H tall, lean how far the crown stands from the foot, S how much the trunk snakes, N leaves, L how long they are, dead how many hang dry */
const TREES=[{H:11.5,lean:4.2,q:1.7,S:.35,N:22,L:4.7,seed:3,dead:2},{H:15.6,lean:2.0,q:2.3,S:.7,N:23,L:4.9,seed:11,dead:3},{H:8.4,lean:4.9,q:1.35,S:-.3,N:20,L:4.4,seed:29,dead:1},{H:6.6,lean:.9,q:2,S:.2,N:23,L:4.4,seed:41,dead:1},
  {H:13.4,lean:3.3,q:1.9,S:-.55,N:16,L:4.5,seed:57,dead:3,worn:1},{H:18.2,lean:1.2,q:2.6,S:.95,N:21,L:4.6,seed:83,dead:2},{H:12.6,lean:-1.6,q:2.8,S:1.1,N:22,L:4.8,seed:101,dead:3}];
const v3={add:(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],nrm:K.nrm,cross:K.cross};
/* 0 1/2 1/4 3/4 1/8 ...: whichever part of the list is kept, it is spread evenly */
const evenly=i=>{let r=0,f=.5;for(let n=i;n;n>>=1){r+=f*(n&1);f/=2;}return r;};
const grow=k=>{const c=TREES[k],rnd=dice(c.seed*7919),a0=[],a1=[],a2=[],a3=[],L=[];let nv=0;
  /* a corner: the middle line it hangs on, how far it stands off that line, which way it faces; v along the leaflet, u along the leaf; what: 0..1 a leaflet and when it goes, 2 rib, 3 trunk, 4 nut, 5 fibre */
  const put=(p,b,n,u,v,what,D)=>{a0.push(p[0],p[1],p[2],v);a1.push(b[0],b[1],b[2],what);a2.push(n[0],n[1],n[2],u);a3.push(D[0],D[1],D[2],D[3]);return nv++;};
  const tA=[],tB=[],rA=[],rB=[],nuts=[],leaf=[];
  const line=h=>[c.lean*(1-Math.pow(1-h,c.q))*(.55+.45*h)+c.S*sin(h*PI*1.7)*h*(1-h)*1.6,h*c.H,c.S*.7*sin(h*5+1)*h*(1-h*.6)];
  const rad=h=>(.112+.050*(1-h)+.21*Math.exp(-h*c.H*1.75)+.045*Math.exp(-h*c.H*.45))*(c.H>10?1:.95)+.03*ss(.965,1,h);
  /* the trunk, close by with every old leaf's scar as a small ledge, never quite level, and a skirt of roots; far off a plain rod */
  const wood=(I,H,g,close)=>{let last=null;H.forEach(([h,r,sh,ti,ta])=>{const p=line(h),t=K.nrm(K.sub(line(Math.min(1,h+.004)),line(Math.max(0,h-.004)))),s=K.nrm(K.cross(t,[0,0,1])),q=K.cross(s,t),R=[];for(let i=0;i<=g;i++){const a=i/g*TA,C=cos(a),D=sin(a),f=1+.15*Math.exp(-h*c.H*2.2)*sin(a*5+1.7*c.seed)+.05*sin(a*3+h*9),e=ti*cos(a-ta),b=[0,1,2].map(j=>(s[j]*C+q[j]*D)*r*f+t[j]*e);R.push(put(p,b,K.nrm([0,1,2].map(j=>s[j]*C+q[j]*D+t[j]*sh)),i/g,h,3,[0,0,1,.5]));}
      if(last)for(let i=0;i<g;i++)I.push(last[i],R[i],last[i+1],last[i+1],R[i],R[i+1]);last=R;});};
  {const H=[[-.04,rad(0)*1.15,0,0,0]];for(let y=0;y<.99;){const d=Math.min(1-y,(.06+.11*rnd()*rnd())*(y<.08?.6:1)*(1+.6*y*(1-y))*1.15/c.H*1),r=rad(y),ti=(rnd()-.5)*.055,ta=rnd()*TA,b=(.0025+.0095*rnd())*(.45+.75*ss(.02,.5,y));H.push([y+d*.04,r-b*.7,-.5,ti,ta],[y+d*.24,r+b,.75,ti,ta]);y+=d;}H.push([1,rad(1),0,0,0]);wood(tA,H,14);
    wood(tB,Array.from({length:19},(_,i)=>[i?Math.pow(i/18,1.25):-.04,rad(Math.pow(i/18,1.25)),0,0,0]),6);}
  const top=line(1),az0=rnd()*TA;
  for(let i=0;i<c.N+c.dead;i++){const dead=i>=c.N,q=dead?1:i/(c.N-1),age=dead?1:q*.86,az=az0+i*2.39996+(rnd()-.5)*.3,low=q*.42,far=(i*7%5)*.02;
    const f={az,age,th:dead?-1.0-.4*rnd():mix(1.42,-.25,Math.pow(q,.85))+(rnd()-.5)*.25,bend:dead?.5:mix(.95,2.0,Math.pow(q,.6))+(rnd()-.5)*.45,side:(rnd()-.5)*.55,twist:(rnd()<.5?-1:1)*(.2+.8*rnd()),L:c.L*1.12*(dead?.6:mix(.72,1,ss(0,.22,q)))*(.90+.18*rnd()),pet:.2,
      leaf:1.16*(c.L/4.7)*(dead?.6:mix(.75,1,ss(0,.25,q))),bare:dead?.38:c.worn?.1+.12*q:.015+.06*q,torn:(c.worn?.3:.07)+.18*q,snap:c.worn&&(i===7||i===12)?.45+.2*rnd():!dead&&rnd()<.05?.55+.2*rnd():0},at=[top[0]+cos(az)*.12,top[1]+.16-low+(dead?-.1:0),top[2]+sin(az)*.12];
    /* the midrib's own curve */
    const st=22,rib=[];let p=at,th=f.th;const wob=rnd()*TA;for(let j=0;j<=st;j++){const u=j/st,a=az+f.side*u*u,t=[cos(th)*cos(a),sin(th),cos(th)*sin(a)],s=K.nrm([-sin(a),0,cos(a)]),n=K.cross(s,t),tw=f.twist*u*u+.1*sin(u*5+wob),C=cos(tw),D=sin(tw);rib.push({p,t,s:[0,1,2].map(e=>s[e]*C+n[e]*D),n:[0,1,2].map(e=>n[e]*C-s[e]*D)});p=v3.add(p,t,f.L/st);th-=f.bend*1.55*Math.pow((j+.5)/st,.62)/st;if(f.snap&&j===Math.round(f.snap*st))th-=1.1;}
    const on=u=>{const x=cl(u)*st,j=Math.min(st-1,Math.floor(x)),e=x-j,A=rib[j],B=rib[j+1],m=w=>mix(A[w],B[w],e);return {p:m('p'),t:K.nrm(m('t')),s:K.nrm(m('s')),n:K.nrm(m('n'))};};
    const stick=(I,R,g)=>{let last=null;for(let j=0;j<=R;j++){const u=j/R,a=on(u),w=mix(.055,.004,Math.pow(u,.55))*(1+1.5*Math.exp(-u*26)),row=[];for(let e=0;e<g;e++){const x=e/g*TA,C=cos(x),D=sin(x);row.push(put(a.p,[0,1,2].map(b=>a.s[b]*C*w+a.n[b]*D*w*.62),K.nrm([0,1,2].map(b=>a.s[b]*C*.62+a.n[b]*D)),u,0,2,[az,age,mix(.35,1,ss(0,.35,u)),.5]));}
        if(last)for(let e=0;e<g;e++)I.push(last[e],row[e],last[(e+1)%g],last[(e+1)%g],row[e],row[(e+1)%g]);last=row;}};stick(rA,st,5);stick(rB,7,3);
    const n=dead?44:62,vs=[0,.2,.48,.78,1];
    for(let j=0;j<n;j++)for(const sd of [-1,1]){const x=cl((j+.5+(rnd()-.5)*.7)/n),r2=rnd(),r3=rnd();if(rnd()<f.bare)continue;const u=f.pet+(1-f.pet)*Math.pow(x,.94),a=on(u);
      let l=f.leaf*(.42+.58*ss(-.04,.24,x))*(1-.72*Math.pow(ss(.42,1.02,x),1.3))*(.88+.2*r2);if(r3<f.torn)l*=.35+.5*rnd();
      const ph=mix(1.32,.36,Math.pow(x,.85))+(rnd()-.5)*.16,V=mix(.62,.1,cl(age*1.3))*(1-.5*x)+(rnd()-.5)*.14,drop=(1.05+1.9*age)*l*(.8+.5*rnd())*(1-.35*x);let d=[0,1,2].map(e=>a.t[e]*cos(ph)+(a.s[e]*sd*cos(V)+a.n[e]*sin(V))*sin(ph)),q=[0,1,2].map(e=>a.p[e]+a.s[e]*sd*.012),nn=a.n;
      const w0=.0245*(dead?.55:1)*(.8+.35*rnd())*(.55+.45*ss(0,.2,x)*(1-.35*ss(.7,1,x))),tw=(rnd()-.5)*(.5+1.3*age),kink=rnd()<f.torn*.8?1+(rnd()*2|0):9,when=cl(evenly(j+1)*.96+(sd>0?.02:0)+far*.2,.004,.996),D=[az,age,0,r2],rows=[];
      for(let e=0;e<5;e++){const v=vs[e];if(e){const h=(v-vs[e-1])*l;d=K.nrm([d[0],d[1]-drop*(v-vs[e-1])*1.25-(e===kink?1.1:0),d[2]]);q=v3.add(q,d,h);}
        let b=K.cross(d,nn);if(K.len(b)<.05)b=a.t;b=K.nrm(b);let m=K.nrm(K.cross(b,d));const C=cos(tw*v),E=sin(tw*v),B=[0,1,2].map(i=>b[i]*C+m[i]*E);m=[0,1,2].map(i=>m[i]*C-b[i]*E);nn=m;
        const w=w0*(v===0?.5:v<.3?1:v<.6?.96:v<1?.6:0),sh=mix(.42,1,ss(0,.45,u*.8+v*.3)),Dq=[az,age,sh,r2];
        rows.push(v===1?[put(q,[0,0,0],m,u,1,when,Dq)]:[-1,0,1].map(z=>put(q,[0,1,2].map(i=>B[i]*z*w-m[i]*abs(z)*w*.62),z?K.nrm([0,1,2].map(i=>m[i]+B[i]*z*.62)):m,u,v,when,Dq)));}
      const A=[],F=[];for(let e=0;e<4;e++){const r=rows[e],s=rows[e+1];if(s.length===1)A.push(r[0],r[1],s[0],r[1],r[2],s[0]);else for(let z=0;z<2;z++)A.push(r[z],r[z+1],s[z],s[z],r[z+1],s[z+1]);}
      F.push(rows[0][0],rows[0][2],rows[2][0],rows[2][0],rows[0][2],rows[2][2],rows[2][0],rows[2][2],rows[4][0]);leaf.push({when,A,F});}}
  /* next month's leaf, still shut; the brown mat round the leaf bases; the nuts on their stalks */
  const lump=(q,r,what,D)=>{const m=7,n=5,o=nv;for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const t=j/n*PI,a=i/m*TA,x=[sin(t)*cos(a),-cos(t),sin(t)*sin(a)];put(q,[x[0]*r[0],x[1]*r[1],x[2]*r[2]],K.nrm([x[0]/r[0],x[1]/r[1],x[2]/r[2]]),-1,0,what,D);}for(let j=0;j<n;j++)for(let i=0;i<m;i++){const a=o+j*(m+1)+i,b=a+m+1;nuts.push(a,b,a+1,a+1,b,b+1);}};
  for(let i=0;i<9;i++){const a=i*2.4;lump([top[0]+cos(a)*.09,top[1]-.12+.05*(i%3),top[2]+sin(a)*.09],[.1,.2,.1],5,[0,.95,.45,rnd()]);}lump([top[0]+.03,top[1]+.8,top[2]+.03],[.03,.85,.03],2,[0,.1,.8,.5]);
  for(let i=0,n=c.worn?5:10+(rnd()*5|0);i<n;i++){const a=az0+1+i*2.1+rnd(),d=.24+.13*rnd(),r=.095+.035*rnd();lump([top[0]+cos(a)*d,top[1]-.3-.26*rnd(),top[2]+sin(a)*d],[r,r*1.22,r],4,[0,rnd(),.6,rnd()]);}
  leaf.sort((a,b)=>a.when-b.when);const head=[...tA,...rA,...nuts],back=[...tB,...rB];const m=copies([[4,a0],[4,a1],[4,a2],[4,a3]],[...head,...leaf.flatMap(l=>l.A),...back,...leaf.flatMap(l=>l.F)],[4,4,4,4,4]);
  /* near: everything; far: the plain rod, thin ribs, flat leaflets, and only as many as are wanted */
  const at0=head.length+leaf.length*42,n0=back.length;m.near=d=>[0,head.length+Math.min(leaf.length,Math.ceil(leaf.length*d*1.01))*42];m.far=d=>[at0,n0+Math.min(leaf.length,Math.ceil(leaf.length*d*1.01))*9];Object.assign(m,{top,H:c.H,R:c.L*1.15,leaves:leaf.length,nv});return m;};
const tree=k=>W.m['palm'+k]||(W.m['palm'+k]=grow(k));
const PMV=()=>L.FRAME+`layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;
layout(location=4) in vec4 iP;layout(location=5) in vec4 iQ;layout(location=6) in vec4 iS;layout(location=7) in vec4 iG;layout(location=8) in vec4 iH;
uniform vec4 uCrown;uniform vec4 uWd;uniform float uPx;uniform float uH;out vec3 vP;out vec3 vN;out vec4 vA;out vec4 vD;out vec4 vCur;out vec4 vPrev;
float ph1(float x){return .6*sin(x)+.4*sin(x*2.17+1.3);}
/* a corner in the wind: the trunk gives like a rod; every leaf turns about its foot, more towards the tip, a little later than its neighbour, and its leaflets shiver */
vec3 blow(vec3 q,inout vec3 n,vec2 sw,vec4 g,float t){float ty=a1.w,u=a2.w;float hh=clamp(a0.y/uCrown.w,0.,1.);
  if(ty<2.5&&u>=0.){float az=a3.x,ag=a3.y,di=fract(az*3.7+iQ.z*5.);vec2 a=vec2(cos(az),sin(az));vec2 wl=vec2(uWd.x*iQ.x-uWd.y*iQ.y,uWd.x*iQ.y+uWd.y*iQ.x);   /* the wind as this tree stands to it */
    float dl=di*3.,w=mix(mix(g.x,g.y,sat(dl)),mix(g.z,g.w,sat(dl-2.)),smoothstep(1.,2.,dl)),f=ph1(t*(1.05+.5*di)+az*3.3+iQ.z*40.),qw=dot(a,wl),cr=a.x*wl.y-a.y*wl.x;
    float X=w*(.13+.13*abs(qw)-.10*max(0.,qw))*(1.15-.5*ag)+.05*f*(.35+w),Yw=cr*w*.62+.05*f,k=u*(1.4-.4*u);
    vec3 r=q-uCrown.xyz,ax=vec3(-a.y,0.,a.x);float e=-X*k,c=cos(e),s=sin(e);r=r*c+cross(ax,r)*s+ax*dot(ax,r)*(1.-c);n=n*c+cross(ax,n)*s+ax*dot(ax,n)*(1.-c);
    e=Yw*k;c=cos(e);s=sin(e);r.xz=mat2(c,s,-s,c)*r.xz;n.xz=mat2(c,s,-s,c)*n.xz;
    if(ty<1.5){float v=a0.w,z=a3.w*6.283+u*9.;r+=n*v*v*(.10+.8*w*w)*(.06*sin(t*6.3+z)+.04*sin(t*9.7+z*2.3+a3.w*20.));r.y+=v*w*f*.12*sin(t*2.6+u*5.+z*.3);}
    q=uCrown.xyz+r;hh=1.;}
  q*=iP.w;q=vec3(iQ.x*q.x+iQ.y*q.z,q.y,-iQ.y*q.x+iQ.x*q.z);n=vec3(iQ.x*n.x+iQ.y*n.z,n.y,-iQ.y*n.x+iQ.x*n.z);
  q.xz+=sw*pow(hh,1.8);return q+iP.xyz;}
void main(){float ty=a1.w,det=iQ.w,wide=1.,on=1.;vec3 c=a0.xyz,b=a1.xyz,n=a2.xyz;float vd=length(iP.xyz+vec3(0.,uCrown.y*.6,0.)-uCam);
  if(ty<1.5){on=1.-smoothstep(det*.86,det,ty);float w=length(b)*iP.w;wide=max(1./pow(min(det,1.),.72),w>1e-5?uPx*vd*.36*(1.-.6*a0.w)/w:1.)*on;}
  else if(ty<3.5){float w=length(b)*iP.w;if(w>1e-5)wide=max(1.,uPx*vd*(ty>2.5?.55:.42)/w);}
  vec3 q=c+b*wide,n1=n,n2=n;vec3 p=blow(q,n1,iS.xy,iG,uWd.z);if(on<=0.)p=vec3(0.,-1e5,0.);
  vP=p;vN=n1;vA=vec4(a0.w,a2.w,ty,a3.w);vD=vec4(a3.y,a3.z,(c.y+b.y)*iP.w,iQ.z);
#ifdef DEPTH
  gl_Position=uVP*vec4(p,1.);
#else
  vec3 o=on<=0.?p:blow(q,n2,iS.zw,iH,uWd.w);vCur=uVPnj*vec4(p,1.);vPrev=uPrevVP*vec4(o,1.);gl_Position=uVP*vec4(p,1.);
#endif
}`.replace('float ph1','float sat(float x){return clamp(x,0.,1.);}\nfloat ph1');
const PMF=()=>K.GL_LIT()+HAZE+`in vec3 vP;in vec3 vN;in vec4 vA;in vec4 vD;in vec4 vCur;in vec4 vPrev;uniform vec3 uBack;uniform vec3 uWetM;uniform float uH;
`+OUT3+`void main(){float ty=vA.z,v=vA.x,u=vA.y,r=vA.w,age=vD.x,vd=length(uCam-vP);Surf s;s.P=vP;s.V=(uCam-vP)/max(vd,1e-3);s.N=normalize(vN);if(dot(s.N,s.V)<0.)s.N=-s.N;s.F0=vec3(.04);s.ao=vD.y;s.clear=0.;s.clearR=.05;s.spec=1.;s.trans=0.;float sheen=.5;vec3 em=vec3(0.);
  if(ty<2.5){vec3 young=vec3(.105,.138,.056),old=vec3(.058,.080,.042),yel=vec3(.25,.18,.075),dead=vec3(.20,.125,.065),c=mix(young,old,smoothstep(0.,.3,age));float a1=age+.12*(vD.w-.5);
    c=mix(c,yel,smoothstep(.62,.86,a1)*(.35+.6*r));c=mix(c,dead,step(.93,age));float tip=smoothstep(.72,1.,v+.25*r-.1);c=mix(c,dead*1.1,tip*.75*smoothstep(.05,.5,age));c*=(.78+.44*r)*(.85+.3*vD.w);
    if(ty>1.5){c=mix(vec3(.17,.18,.06),vec3(.23,.15,.07),smoothstep(.6,.95,age));s.rough=.5;}else{s.rough=mix(.41,.75,step(.93,age));s.trans=mix(.85,.35,step(.93,age));}s.diff=c;sheen=.75;
    em=c*c*4.5*uBack*s.trans*vD.y*(.3+.7*abs(dot(s.N,s.V)));}
  else if(ty<3.5){/* bark: grey, split up and down between the scars of old leaves; wet and muddy where the water stands and has splashed */
    float y=vD.z,fp=fwidth(y)+1e-4,close=1.-smoothstep(.004,.03,fp);vec2 q=vec2(u*26.,y*2.4);float f=vn(q),g=close>0.?vn(vec2(u*70.,y*8.)):.5,w=y*8.5+.8*vn(vec2(u*3.,y*1.3))+.25*sin(u*6.283),e=fract(w),sc=mix(.5,smoothstep(.0,.16,e)*(1.-smoothstep(.75,1.,e)),1.-smoothstep(.02,.07,fp));
    s.diff=mix(vec3(.085,.068,.056),vec3(.20,.165,.135),sc)*(.62+.45*f+.3*g);float moss=smoothstep(.55,.8,vn(vec2(u*3.+vD.w*17.,y*1.7)))*smoothstep(4.,0.,y);s.diff=mix(s.diff,vec3(.045,.05,.022),moss*.6);
    vec3 t=normalize(cross(vec3(0.,1.,0.),s.N));s.N=normalize(s.N+t*(g-.5)*.55*close+vec3(0.,1.,0.)*(e-.5)*.25*(1.-smoothstep(.02,.07,fp)));s.rough=.86;s.ao=mix(.6,1.,sc)*mix(1.,.4,smoothstep(.94,1.,v));
    float line=.30+.22*vn(vec2(u*5.,vD.w*31.)),mud=1.-smoothstep(line*.5,line*1.5,y+.10*(g-.5)),wet=1.-smoothstep(.10,.34,y);s.diff=mix(s.diff,uWetM*(.7+.5*f),mud*.85)*mix(1.,.6,wet);s.rough=mix(s.rough,.34,max(wet,mud*.5));sheen=mix(.4,1.,wet);}
  else if(ty<4.5){s.diff=mix(vec3(.10,.15,.03),vec3(.24,.12,.03),age*age);s.rough=.42;}
  else{s.diff=mix(vec3(.10,.062,.035),vec3(.07,.045,.028),r);s.rough=.9;sheen=.3;}
  vec3 col=em+directAll(s,gl_FragCoord.xy,vd)+ambient(s);
#ifndef PROBE
  float NoV=max(dot(s.N,s.V),1e-3),so=saturate(pow(NoV+s.ao,exp2(-16.*s.rough-1.))-1.+s.ao);col+=envAt(reflect(-s.V,s.N),s.rough)*envMix(s.F0,NoV,s.rough)*so*sheen;
#endif
  col=farHaze(col,vP,vd);if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),.9,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
/* where a row or a grove stands */
const plant=o=>{const seed=o.seed??1,rnd=dice(seed*4517+7),out=[],road=roadOf(Object.assign({gap:3.4},o),true),ok=(x,z,r)=>!road.some(q=>hyp(x-q[0],z-q[1])<q[2]);let P=[];
  if(o.at)P=o.at.map(p=>[p[0],p[1],0]);
  else if(o.row){const [[a,b],[c,d]]=o.row,l=hyp(c-a,d-b)||1,tx=(c-a)/l,tz=(d-b)/l,n=o.n?Math.max(1,o.avenue?Math.round(o.n/2):o.n):Math.floor(l/(o.step??9))+1,st=n>1?l/(n-1):0,w=o.wander??1.5;
    for(const sd of o.avenue?[-1,1]:[0])for(let i=0;i<n;i++){const e=st*i+(rnd()-.5)*Math.min(st*.62,7),q=sd*o.avenue/2+(rnd()-.5)*2*w*(sd?1:1)+(sd?sd*Math.max(0,rnd()-.6)*5:0);P.push([a+tx*e-tz*q,b+tz*e+tx*q,sd?Math.atan2(-(-tx*sd),-tz*-sd)*1:0,sd]);if(sd){const y=P[P.length-1],ix=tz*sd,iz=-tx*sd;y[2]=Math.atan2(-iz,ix);}}}
  else{/* a grove: they stand in families, with clearings, and none closer than step to the next */
    const st=o.step??5.5,n=o.n??40;for(let i=0,m=0;m<n&&i<n*40;i++){let x,z;if(o.box){const [a,c,b,d]=o.box;x=a+(c-a)*rnd();z=b+(d-b)*rnd();}else{const [a,b]=o.p||[0,0],r=(o.r??30)*Math.sqrt(rnd()),f=rnd()*TA;x=a+cos(f)*r;z=b+sin(f)*r;}
      if(rnd()>.12+ss(.38,.62,n2(x/19,z/19,seed+5))&&i<n*20)continue;if(P.some(p=>hyp(p[0]-x,p[1]-z)<st*(.55+.8*hsh(p[3],seed))))continue;P.push([x,z,0,m]);m++;}}
  P.forEach(([x,z,face,sd],i)=>{if(!ok(x,z))return;const r=[0,1,2,3,4,5].map(k=>hsh(i,seed*13+60+k)),kinds=o.kinds||(o.row?[0,1,4,5,6,0,1,3]:[0,1,2,3,4,5,6,0]),k=kinds[Math.floor(r[0]*kinds.length)%kinds.length],s=(o.s??1)*mix(.80,1.16,r[1]);
    /* most lean out over open water: towards the road where there is one */
    const over=o.over??.6,yaw=(o.row||o.at&&o.yaw!==undefined)?(o.yaw??face)+(r[2]-.5)*2*mix(PI,1.1,over):r[2]*TA,tilt=(r[3]-.5)*.17*TREES[k].H*(o.lean??1)*s,ta=r[4]*TA,mound=(o.bank??1)*mix(.10,.34,r[5]);
    out.push({x,z,k,s,yaw,d:r[1]*.9+.05,tx:cos(ta)*tilt,tz:sin(ta)*tilt,m:mound,mr:mix(1.5,3.4,hsh(i,seed*13+70))*(.6+1.4*mound),i});});return out;};
/* o: see the list at the top */
K.palms=(o={})=>{fresh();if(off())return [];const f=field('palms',Q.palms.length,o,()=>{const L4=plant(o);for(const q of L4){q.y=(o.y??lev(q.x,q.z))+q.m*.8-.06;if(q.m>.02)q.bank=mound([q.x,q.z],q.mr*2.3,q.mr*1.7,q.m,q.yaw+1.1*q.d,q.d,.0);}return {L:L4};});Q.palms.push({f,o});for(const q of f.L)if(q.bank)Q.banks.push(q.bank);return f.L;};
/* what something heavy makes of the wind: it swings with its own period (seconds), damped, and answers late */
const swing=(x,z,s,per,damp)=>{const w=TA/per,d=w*Math.sqrt(1-damp*damp),N=16,h=2.7/(damp*w)/N;let a=0,b=0;for(let i=0;i<N;i++){const q=(i+.5)*h,e=Math.exp(-damp*w*q)*sin(d*q);a+=e*gustAt(x,z,s-q);b+=e;}return a/b;};
const windOf=(q,t,k,c)=>{const [a,b]=windDir(),H=c.H*q.s,w=swing(q.x,q.z,t,1.4+H*.16,.17),e=(n1(t*.31+q.x,7)-.5)*.5,m=k*H*H*.0024;const g=[0,.45,.9,1.4].map(l=>k*swing(q.x+3,q.z,t-l,2.1,.26));return {s:[(a*w-b*e)*m+q.tx,(b*w+a*e)*m+q.tz],g};};
const palmsReady=(R,S,see)=>{W.pmRuns=[];if(!Q.palms.length)return;const by={},step=Math.max(1e-4,(K.shot?K.speedAt(K.shot,K.T):1)/30);let n=0;
  for(const {f,o} of Q.palms){const s=o.T??K.s,k=o.wind??1;for(const q of f.L){const c=tree(q.k),x=q.x-RO[0],z=q.z-RO[2],y=q.y-RO[1],H=c.H*q.s,r=H*.5+c.R*q.s*1.05,my=2*(lev(q.x,q.z)-RO[1])-y,up=see.sees(x,y+H*.62,z,r),dn=see.sees(x,my-H*.62,z,r),D=see.far(x,y+H*.45,z),near=hyp(x-R.U.uCam[0],z-R.U.uCam[2]);if(D>(o.far??900))continue;const sh=(o.shadow??1)&&near<70;if(!up&&!dn&&!sh)continue;
      const det=cl(Math.pow(24/Math.max(D,.1),.82),.055,1.02),A=windOf(q,s,k,c),B=CAM.cut?A:windOf(q,s-step,k,c),row=[x,y,z,q.s,cos(q.yaw),sin(q.yaw),q.d,det,...A.s,...B.s,...A.g,...B.g];
      const lv=D<17?'a':det>.62?'b':det>.34?'c':det>.17?'d':'e',put=(w)=>{const key=q.k+'/'+w+'/'+lv;(by[key]=by[key]||[]).push(row);};if(up)put('m');if(dn)put('w');if(sh)put('s');n++;}}
  const kinds={};for(const k in by)(kinds[k.split('/')[0]]=kinds[k.split('/')[0]]||[]).push(k);
  for(const kd in kinds){const m=tree(+kd),tot=kinds[kd].reduce((a,k)=>a+by[k].length,0),A=new Float32Array(tot*20);let at=0;for(const k of kinds[kd]){const l=by[k],a=at,[,w,lv]=k.split('/');let top=0;for(const r of l){A.set(r,at*20);at++;top=Math.max(top,r[7]);}W.pmRuns.push({m,a,n:l.length,w,lv,top});}m.put(A,at);}
  W.pmN=n;W.pmS=[K.s,K.s-step];};
const palmsDraw=(U,texs,how,VP)=>{if(!W.pmRuns||!W.pmRuns.length)return;const dep=how==='depth',P=dep?prog('palms depth',PMV(),`void main(){}`,{DEPTH:1}):prog('palms'+(how==='probe'?' probe':''),PMV(),PMF(),how==='probe'?{NOTOWN:1,PROBE:1}:{NOTOWN:1});G.use(P);G.set(P,dep?R.U:U);if(VP)G.uni(P,'uVP',VP);if(!dep){G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});}
  const [a,b]=windDir(),h=SKY.skyHor||[.1,.1,.1],z=SKY.skyZen||h;G.uni(P,'uWd',[a,b,W.pmS[0]%3600,W.pmS[1]%3600]);G.uni(P,'uPx',dep?0:2/(abs(U.uProj[5])*U.uRes[1]));G.uni(P,'uWetM',MUD().wet);G.uni(P,'uBack',[0,1,2].map(i=>h[i]*.6+z[i]*.4));gl.disable(gl.CULL_FACE);
  const want=dep||how==='probe'?'s':how==='mirror'?'w':'m';for(const r of W.pmRuns){if(r.w!==want)continue;const low=dep||how==='probe',[o,n]=r.lv==='a'&&!low?r.m.near(Math.min(1,r.top)):r.m.far(Math.min(low?.5:1,r.top));G.uni(P,'uCrown',[...r.m.top,r.m.H]);r.m.from(r.a);gl.drawElementsInstanced(gl.TRIANGLES,n,gl.UNSIGNED_INT,o*4,r.n);}gl.bindVertexArray(null);};

/* ---------- MUD BANKS ----------
   A soft hump of wet mud just out of the water. Its height is a sum of a few waves, so that grass and trunks know it as well as the painter does */
const BRI=16,BSG=44;
const mound=(p,l,w,h,yaw=0,d=.5,wet=0)=>({x:p[0],z:p[1],a:l/2,b:w/2,h,c:cos(yaw),s:sin(yaw),d,y:null,wet});
const rimOf=(t,d)=>1+.15*sin(2*t+d*17)+.10*sin(3*t+d*41)+.06*sin(5*t+d*73)+.035*sin(9*t+d*29);
const lumpsOf=(X,Z,d)=>.5+.24*sin(X*1.31+d*11+.7*sin(Z*.9))+.18*sin(Z*1.93+d*23+.8*sin(X*1.1))+.10*sin(X*3.7+Z*2.9+d*51);
/* how high the mud stands over the water at a place (0: it does not) */
const bankAt=(B,x,z)=>{const dx=x-B.x,dz=z-B.z,X=B.c*dx-B.s*dz,Z=B.s*dx+B.c*dz,t=Math.atan2(Z/B.b,X/B.a),r=hyp(X/B.a,Z/B.b)/rimOf(t,B.d);if(r>=1)return 0;return Math.max(0,B.h*shapeOf(r)*(.55+.9*lumpsOf(X,Z,B.d))-.06*r*r);};
const shapeOf=r=>{const u=1-r*r;return u*u*(1.6-.6*u);};
const BKV=()=>L.FRAME+`layout(location=0) in vec2 a0;layout(location=1) in vec4 iP;layout(location=2) in vec4 iQ;layout(location=3) in vec4 iR;
out vec3 vP;out vec3 vN;out vec3 vL;out vec2 vR;out vec4 vCur;out vec4 vPrev;
float high(vec2 q){float t=atan(q.y/iQ.y,q.x/iQ.x),d=iR.x,r=length(q/iQ.xy)/(1.+.15*sin(2.*t+d*17.)+.10*sin(3.*t+d*41.)+.06*sin(5.*t+d*73.)+.035*sin(9.*t+d*29.));r=min(r,1.);float u=1.-r*r,m=.5+.24*sin(q.x*1.31+d*11.+.7*sin(q.y*.9))+.18*sin(q.y*1.93+d*23.+.8*sin(q.x*1.1))+.10*sin(q.x*3.7+q.y*2.9+d*51.);return iP.w*u*u*(1.6-.6*u)*(.55+.9*m)-.06*r*r;}
void main(){float t=a0.y,d=iR.x,rm=1.+.15*sin(2.*t+d*17.)+.10*sin(3.*t+d*41.)+.06*sin(5.*t+d*73.)+.035*sin(9.*t+d*29.);vec2 q=vec2(cos(t)*iQ.x,sin(t)*iQ.y)*rm*a0.x;float h=high(q),e=.06;vec3 n=normalize(vec3(high(q-vec2(e,0.))-high(q+vec2(e,0.)),2.*e,high(q-vec2(0.,e))-high(q+vec2(0.,e))));
  vL=vec3(q.x,h,q.y);vR=vec2(a0.x,d);vP=iP.xyz+vec3(iQ.z*q.x+iQ.w*q.y,h,-iQ.w*q.x+iQ.z*q.y);vN=vec3(iQ.z*n.x+iQ.w*n.z,n.y,-iQ.w*n.x+iQ.z*n.z);vCur=uVPnj*vec4(vP,1.);vPrev=uPrevVP*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);}`;
const BKF=()=>K.GL_LIT()+HAZE+`in vec3 vP;in vec3 vN;in vec3 vL;in vec2 vR;in vec4 vCur;in vec4 vPrev;uniform vec3 uWetM;uniform vec3 uDryM;
`+OUT3+`void main(){vec2 q=vL.xz+vR.y*37.;float y=vL.y,vd=length(uCam-vP);if(y<-.045)discard;Surf s;s.P=vP;s.V=(uCam-vP)/max(vd,1e-3);vec2 dx=dFdx(q),dy=dFdy(q);float fp=max(length(dx),length(dy));
  /* the skin of the mud: slumps, the lines the falling tide has drawn round it, pock marks, crumbs */
  vec3 a=vnd(q*2.3),b=vnd(q*7.1+a.x*1.3),c=fp<.05?vnd(q*23.+b.x):vec3(.5,0.,0.),d=fp<.018?vnd(q*71.):vec3(.5,0.,0.);float k1=1.-smoothstep(.06,.25,fp),k2=1.-smoothstep(.012,.05,fp),k3=1.-smoothstep(.004,.018,fp);
  float tide=y*95.+2.6*a.x+1.2*b.x,tk=(1.-smoothstep(.05,.22,y))*(1.-smoothstep(.10,.6,fwidth(tide)))*.022;vec2 g=a.yz*2.3*.020+b.yz*7.1*.0068*k1+c.yz*23.*.0021*k2+d.yz*71.*.00055*k3;
  float hole=0.;if(fp<.02){vec2 o=q*3.1,i=floor(o),f=fract(o)-.5,w=h22(i)-.5;float r=length(f-w*.6),z=.03+.05*h12(i+7.);if(h12(i+3.)>.62){hole=1.-smoothstep(z*.6,z,r);g+=normalize(f-w*.6+1e-4)*(smoothstep(z,z*1.25,r)*(1.-smoothstep(z*1.3,z*2.4,r)))*.55*(1.-smoothstep(.006,.02,fp));}}
  vec3 N=normalize(vN);vec2 gw=g;N=normalize(N+vec3(-gw.x,0.,-gw.y)*1.0+vec3(normalize(vN.xz+1e-4)*cos(tide)*tk,0.).xzy);
  /* water stands in the hollows */
  float low=smoothstep(.56,.70,1.-a.x+.25*(.5-b.x)),pud=low*smoothstep(.93,.985,normalize(vN).y)*(1.-smoothstep(.10,.5,fp));N=normalize(mix(N,vec3(0.,1.,0.),pud*.93));s.N=dot(N,s.V)<.02?normalize(N+s.V*(.03-dot(N,s.V))):N;
  float foot=1.-smoothstep(.0,.05,y+.02*(b.x-.5)),dry=smoothstep(.13,.42,y+.10*(a.x-.5)+.05*(b.x-.5))*(1.-pud);
  s.diff=mix(uWetM,uDryM*.62,dry*.65)*(.62+.45*a.x+.30*b.x)*mix(1.,.55,foot)*(1.-.35*pud)*(1.-.7*hole);s.F0=vec3(.035);s.rough=mix(mix(.36,.68,dry),.14,max(pud,foot*.8))+.06*(c.x-.5);s.ao=mix(.72,1.,smoothstep(.25,.6,b.x))*(1.-.6*hole);s.clear=0.;s.clearR=.05;s.Nc=s.N;s.spec=1.;s.trans=0.;
  /* tiny highlights are widened where the surface turns within one dot */
  {vec3 e=dFdx(s.N),f=dFdy(s.N);float a2=s.rough*s.rough;s.rough=sqrt(sqrt(saturate(a2*a2+min(.5*(dot(e,e)+dot(f,f)),.2))));}
  s.ao*=carOcc(vP);vec3 col=directAll(s,gl_FragCoord.xy,vd)+ambient(s);
#ifndef PROBE
  float NoV=max(dot(s.N,s.V),1e-3),so=saturate(pow(NoV+s.ao,exp2(-16.*s.rough-1.))-1.+s.ao);vec3 R=reflect(-s.V,s.N);R.y=max(R.y,.01);col+=envAt(normalize(R),s.rough)*envMix(s.F0,NoV,s.rough)*so;
#endif
  col=farHaze(col,vP,vd);if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),.9,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
const disc=()=>{const v=[],id=[],rough=[];for(let j=0;j<=BRI;j++)for(let i=0;i<=BSG;i++)v.push(1-Math.pow(1-j/BRI,1.35),i/BSG*TA);const q=(j0,j1,i,di,o)=>{const a=j0*(BSG+1)+i,b=j1*(BSG+1)+i;o.push(a,b,a+di,a+di,b,b+di);};for(let j=0;j<BRI;j++)for(let i=0;i<BSG;i++)q(j,j+1,i,1,id);for(let j=0;j<BRI;j+=4)for(let i=0;i<BSG;i+=2)q(j,j+4,i,2,rough);const c=copies([[2,v]],id.concat(rough),[4,4,4]);c.fine=id.length;c.rough=rough.length;return c;};
/* o: see the list at the top */
K.bank=(o={})=>{fresh();if(off())return null;const i=Q.banks.length,f=field('bank',(o.p||[0,0]).join('_'),o,()=>{const d=hsh(Math.round((o.p[0]*7.3+o.p[1]*3.1)*10),(o.seed??1)+5),l=o.l??8,w=o.w??l*.42,B=mound(o.p,l,w,o.h??.22,o.yaw??0,d);if(o.y!==undefined)B.y=o.y;return {B,grass:o.grass??1};});
  const B=f.B;Q.banks.push(B);if(f.grass>0)K.reeds({p:o.p,r:Math.max(B.a,B.b)*.95,n:Math.min(160,Math.round(B.a*B.b*PI*2.2*f.grass)),seed:Math.round(B.d*997),clear:false,on:B,kind:o.kind,h:.8,T:o.T,wind:o.wind});return {at:(x,z)=>bankAt(B,x,z),B};};
const banksReady=(R,S,see)=>{W.bkN=[0,0];if(!Q.banks.length)return;const hi=[],lo=[];for(const B of Q.banks){const y=(B.y??lev(B.x,B.z)+.004)-RO[1],x=B.x-RO[0],z=B.z-RO[2],r=Math.max(B.a,B.b)*1.25;if(!see.sees(x,y,z,r))continue;const D=Math.max(0,see.far(x,y,z)-r);(D<34&&r>1.4||D<10?hi:lo).push(x,y,z,B.h,B.a,B.b,B.c,B.s,B.d,0,0,0);}
  const m=W.m.disc||(W.m.disc=disc()),A=Float32Array.from(hi.concat(lo));m.put(A,A.length/12);W.bkN=[hi.length/12,lo.length/12];};
const banksDraw=(U,texs,how)=>{if(!W.bkN||!(W.bkN[0]+W.bkN[1]))return;const M=MUD(),P=prog('banks'+(how==='probe'?' probe':''),BKV(),BKF(),how==='probe'?{NOTOWN:1,PROBE:1}:{NOTOWN:1});G.use(P);G.set(P,U);G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});G.uni(P,'uWetM',M.wet);G.uni(P,'uDryM',M.dry);gl.disable(gl.CULL_FACE);const m=W.m.disc;
  if(W.bkN[0]){m.from(0);gl.drawElementsInstanced(gl.TRIANGLES,m.fine,gl.UNSIGNED_INT,0,W.bkN[0]);}if(W.bkN[1]){m.from(W.bkN[0]);gl.drawElementsInstanced(gl.TRIANGLES,m.rough,gl.UNSIGNED_INT,m.fine*4,W.bkN[1]);}gl.bindVertexArray(null);};

/* ---------- REEDS AND MARSH GRASS ----------
   A clump is a few dozen blades, every one a thin ribbon that turns its face to the lens and bends as an arc: its own arch, the wind and the
   draught of a truck simply add up. The blades are numbered by how much they matter: far off only the first few are drawn, a little wider, and
   more of them thicken in as the lens comes near, so no clump ever changes its shape from one picture to the next */
const ROWS=7,SORTS=['grass','reed','sedge','cattail','torn','mangrove','broad'];
const clump=sort=>{const rnd=dice(4001+SORTS.indexOf(sort.split(':')[0])*97+(+sort.split(':')[1]||0)*1013),kind=sort.split(':')[0],G4=[];const P=(a,b)=>a+(b-a)*rnd();
  /* a leaf, or a stem with what it carries */
  const leaf=(r,h0,h1,lean,arch,w,kink=0)=>{const a=rnd()*TA,q=r*Math.sqrt(rnd()),b=a+(rnd()-.5)*1.7,c=b+(rnd()-.5)*1.3,l=lean*(.35+rnd())*(.4+q/r),A=arch*(.35+rnd()*1.1);G4.push([{x:cos(a)*q,z:sin(a)*q,h:P(h0,h1)*(1-.25*q/r),t:[cos(b)*l,sin(b)*l],c:[cos(c)*A,sin(c)*A],w:w*P(.7,1.25),k:rnd()<kink?P(.35,.8):2,kd:0}]);};
  const stem=(r,h0,h1,head,kink=0)=>{const a=rnd()*TA,q=r*Math.sqrt(rnd()),b=rnd()*TA,c=rnd()*TA,l=.05+.17*rnd(),A=.10+.30*rnd(),h=P(h0,h1),k=rnd()<kink?P(.4,.75):2,base={x:cos(a)*q,z:sin(a)*q,h,t:[cos(b)*l,sin(b)*l],c:[cos(c)*A,sin(c)*A],w:P(.0024,.0040),k,kd:1},g=[base];
    if(head&&k>1){const side=c+(rnd()-.5);if(kind==='cattail')g.push(Object.assign({},base,{kd:3,sub:[.80,.13+.06*rnd(),0,0],w:P(.0095,.0125)}));
      else for(let i=0,n=9;i<n;i++)g.push(Object.assign({},base,{kd:2,sub:[.86+.135*i/n,P(.07,.15)*(1.1-.5*i/n),side+(rnd()-.5)*1.5,P(.7,1.7)],w:P(.0030,.0055)}));}
    /* two or three dry leaves hang on the stem */
    for(let i=0;i<(kind==='reed'?2:1);i++)if(rnd()<.8)g.push(Object.assign({},base,{kd:2,sub:[P(.35,.75),P(.12,.30),rnd()*TA,P(.9,2.3)],w:P(.0035,.006),leaf:1}));G4.push(g);};
  if(kind==='grass'){for(let i=0;i<46;i++)leaf(.17,.42,.82,.34,1.15,.0042,.10);for(let i=0;i<4;i++)stem(.12,.7,.95,true);}
  if(kind==='reed'){for(let i=0;i<13;i++)stem(.22,.85,1.28,rnd()<.75,.18);for(let i=0;i<20;i++)leaf(.22,.25,.6,.4,1.0,.0055,.15);}
  if(kind==='sedge')for(let i=0;i<42;i++)leaf(.10,.26,.52,.42,.75,.0034,.05);
  if(kind==='cattail'){for(let i=0;i<5;i++)stem(.12,.95,1.3,true);for(let i=0;i<24;i++)leaf(.13,.6,1.15,.22,.55,.0068,.22);}
  /* a mangrove shoot: a thin crooked stem on arching stilt roots, leathery oval leaves in whorls */
  if(kind==='mangrove'){const cx=(rnd()-.5)*.05,cz=(rnd()-.5)*.05,up=P(.75,1.25),kn=P(.24,.38),st=(x,z,h,t,c,w,kd=1,sub)=>Object.assign({x,z,h,t,c,w,k:2,kd},sub?{sub}:{});
    for(let i=0,n=7;i<n;i++){const a=i/n*TA+rnd()*.6,d=P(.16,.34),h=kn*P(.75,1.15),bow=P(.5,1.0),t=-d/h-.5*bow;G4.push([st(cx+cos(a)*d,cz+sin(a)*d,h*1.08,[cos(a)*t,sin(a)*t],[cos(a)*bow,sin(a)*bow],P(.0045,.0075),6)]);}
    for(let j=0;j<3;j++){const b=rnd()*TA,l=j?P(.25,.55):.08,h=up*(j?P(.55,.85):1),t=[cos(b)*l,sin(b)*l],e=rnd()*TA,c=[cos(e)*.25,sin(e)*.25],g=[st(cx,cz,h,t,c,j?.0045:.0075,6)];for(let i=0,n=j?9:15;i<n;i++)g.push(st(cx,cz,h,t,c,P(.013,.022),5,[mix(.42,1,(i+.5)/n),P(.075,.125),i*2.4+rnd()*.7,P(.5,1.3)]));G4.push(g);}}
  /* broad leaves: a rosette of long arching blades, some folded over by their own weight */
  if(kind==='broad'){for(let i=0;i<13;i++){const a=i*2.4+rnd()*.5,l=P(.10,.42),h=P(.55,1.05),A=P(.5,1.5);G4.push([{x:cos(a)*.03,z:sin(a)*.03,h,t:[cos(a)*l,sin(a)*l],c:[cos(a)*A,sin(a)*A],w:P(.026,.046),k:rnd()<.3?P(.5,.8):2,kd:4}]);}}
  if(kind==='torn'){for(let i=0;i<11;i++)stem(.26,.35,.95,rnd()<.25,.55);for(let i=0;i<16;i++)leaf(.24,.15,.45,.7,1.3,.0048,.35);}
  /* the order they come in: mixed, but the tall ones first */
  G4.sort((a,b)=>(b[0].h*(.75+.5*hsh(Math.floor(b[0].x*1e5),3)))-(a[0].h*(.75+.5*hsh(Math.floor(a[0].x*1e5),3))));const B=G4.flat(),N=B.length,a0=[],a1=[],a2=[],a3=[],fine=[],rough=[];
  B.forEach((b,n)=>{const s=b.sub||[0,0,0,0],d=hsh(n,77)*.98;for(let j=0;j<ROWS;j++)for(const e of [-1,1]){a0.push(b.x,b.z,b.h,j/(ROWS-1));a1.push(...b.t,...b.c);a2.push(b.w*e,b.k,(n+.5)/N,(b.leaf?0:b.kd)+d);a3.push(...s);}
    const o=n*ROWS*2,q=(i,j)=>[o+i*2,o+i*2+1,o+j*2,o+i*2+1,o+j*2+1,o+j*2];for(let j=0;j<ROWS-1;j++)fine.push(...q(j,j+1));rough.push(...q(0,3),...q(3,6));});
  const c=copies([[4,a0],[4,a1],[4,a2],[4,a3]],fine.concat(rough),[4,4,4]);c.N=N;c.fine=fine.length;return c;};
const RDV=()=>L.FRAME+`layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;
layout(location=4) in vec4 iP;layout(location=5) in vec4 iQ;layout(location=6) in vec4 iW;
uniform vec2 uSS;uniform vec2 uFlut;uniform float uPx;out vec3 vP;out vec3 vN;out vec4 vB;out vec4 vD;out vec4 vCur;out vec4 vPrev;
/* a place on an arc that starts upright and has turned by th at its end */
void arc(vec2 th,float h,float v,out vec3 p,out vec3 t){float A=max(length(th),1e-3),q=A*v;vec2 d=th/A;p=vec3(d.x*(1.-cos(q)),sin(q),d.y*(1.-cos(q)))*h/A;t=vec3(d.x*sin(q),cos(q),d.y*sin(q));}
void blade(vec2 bend,float ss,out vec3 p,out vec3 t){float kd=floor(a2.w),di=fract(a2.w),v=a0.w,sub=step(.001,a3.x);
  vec2 cs=iQ.xy,til=vec2(a1.x*cs.x+a1.y*cs.y,a1.y*cs.x-a1.x*cs.y),cur=vec2(a1.z*cs.x+a1.w*cs.y,a1.w*cs.x-a1.z*cs.y),r=vec2(a0.x*cs.x+a0.y*cs.y,a0.y*cs.x-a0.x*cs.y);
  float soft=(kd>5.5||kd>4.5?.22:kd>3.5?.55:kd>.5&&kd<1.5||sub>.5?.62:1.)*(.75+.5*di),f=ss*(5.+4.*di)+di*40.;vec2 fl=vec2(sin(f),cos(f*.83+1.7))*uFlut.x*(.5+.5*sin(ss*1.3+di*19.))*.9;
  vec2 th=cur+(bend+fl)*soft;float h=a0.z,vv=sub>.5?a3.x:v,k=a2.y;
  if(vv>k){vec3 a,b;arc(th,h,k,a,b);vec2 d=normalize(til+th+vec2(.01,.02));float an=length(th)*k+1.5+1.1*di;vec3 u=vec3(d.x*sin(an),cos(an),d.y*sin(an));p=a+u*h*(vv-k);t=u;}
  else arc(th,h,vv,p,t);
  p.xz+=til*h*vv;t=normalize(t+vec3(til.x,0.,til.y));
  if(sub>.5){float w=iQ.z*6.28+a3.z;if(kd>2.5&&kd<3.5){p+=t*a3.y*v;}else{vec2 d=normalize(vec2(cos(w),sin(w))*.8+normalize(bend+vec2(.02))*min(length(bend)*2.,1.2));float an=.25+a3.w*(.35+v)+.4*length(bend);p+=(t*mix(.75,-.05,v)+vec3(d.x,0.,d.y)*sin(min(an,1.5))*.8-vec3(0.,1.,0.)*(1.-cos(an))*.55)*a3.y*v;t=normalize(vec3(d.x*sin(an),cos(an),d.y*sin(an)));}}
  p.xz+=r;p*=iP.w;p+=iP.xyz;}
void main(){vec3 p,t,q,t2;blade(iW.xy,uSS.x,p,t);blade(iW.zw,uSS.y,q,t2);float kd=floor(a2.w),di=fract(a2.w),v=a0.w,e=sign(a2.x),det=iQ.w;
  /* those that do not matter at this distance are not there yet */
  float on=1.-smoothstep(det*.8,det,a2.z*.999);vec3 V=uCam-p;float vd=length(V);V/=max(vd,.001);vec3 s=cross(t,V);float sl=length(s);s=sl>1e-3?s/sl:vec3(1.,0.,0.);
  float ya=iQ.z*6.283+di*6.283;vec3 own=normalize(cross(t,vec3(cos(ya),.15,sin(ya))));float face=abs(dot(own,s));
  float tap=kd>5.5?mix(1.,.55,v):kd>4.5?pow(sin(3.14159*min(v*.9+.1,1.)),.7):kd>3.5?pow(max(1.-v*v,0.),.75)*(.30+.70*smoothstep(0.,.35,v)):kd<.5?pow(max(1.-v*v,0.),.6)*(.45+.55*smoothstep(0.,.12,v)):kd<1.5?mix(1.,.45,v):kd<2.5?sin(3.14159*min(v*.92+.08,1.)):smoothstep(0.,.06,v)*smoothstep(1.,.92,v)+.08;
  float w=abs(a2.x)*iP.w*tap*(kd>.5&&kd<1.5||kd>2.5&&kd<3.5||kd>5.5?1.:.30+.70*face)/sqrt(max(det,.08));w=max(w,uPx*vd*.42*min(tap*2.,1.));w*=on;
  p+=s*e*w;q+=s*e*w;if(on<=0.||vd<.05){p=q=vec3(0.,-1e5,0.);}
  vP=p;vec3 n=normalize(cross(s,t));if(dot(n,V)<0.)n=-n;vN=normalize(mix(n,own*sign(dot(own,V)+1e-4),kd<.5?.55:.1)+s*e*.75);vB=vec4(v,kd,di,p.y-iP.y);vD=vec4(iQ.z,a2.z,fract(iQ.z*7.3),0.);
  vCur=uVPnj*vec4(p,1.);vPrev=uPrevVP*vec4(q,1.);gl_Position=uVP*vec4(p,1.);}`;
const RDF=()=>K.GL_LIT()+HAZE+`in vec3 vP;in vec3 vN;in vec4 vB;in vec4 vD;in vec4 vCur;in vec4 vPrev;uniform vec3 uWetM;uniform vec3 uDryM;uniform vec4 uTone;
`+OUT3+`void main(){float v=vB.x,kd=floor(vB.y+.01),di=vB.z,y=vB.w;Surf s;s.P=vP;s.V=normalize(uCam-vP);s.N=normalize(vN);if(dot(s.N,s.V)<0.)s.N=-s.N;
  /* marsh grass of a warm coast: green, olive and yellow side by side, a dry one here and there, dark and slimy at the foot, mud on the lower half */
  float a=fract(di*7.13+vD.x*3.),b=fract(di*13.7+vD.z);vec3 c=mix(vec3(.105,.150,.045),vec3(.150,.165,.060),a);c=mix(c,vec3(.27,.215,.085),smoothstep(.70,.95,b)*.85);c=mix(c,c*.6+vec3(.10,.06,.02),smoothstep(.72,1.,v)*a);
  if(kd>.5&&kd<1.5)c=mix(vec3(.13,.145,.055),vec3(.24,.19,.095),b);if(kd>1.5&&kd<2.5)c=mix(vec3(.30,.225,.150),vec3(.19,.135,.085),a);if(kd>2.5&&kd<3.5)c=mix(vec3(.105,.045,.018),vec3(.19,.13,.08),smoothstep(.75,1.,a)*.6);
  if(kd>3.5&&kd<4.5)c=mix(vec3(.060,.110,.032),vec3(.110,.150,.045),a);if(kd>4.5&&kd<5.5)c=mix(vec3(.050,.082,.026),vec3(.135,.130,.040),a*a);if(kd>5.5)c=vec3(.125,.090,.068)*(.8+.5*a);
  c*=mix(.75,1.15,v)*(.8+.4*vD.z);
  float hm=uTone.x*(.45+.55*di),mud=1.-smoothstep(hm*.55,hm,y+.05*sin(di*50.+y*90.)),wet=1.-smoothstep(.02,.10+.05*di,y);c=mix(c,mix(uDryM*.62,uWetM,wet),mud*.92);c*=mix(1.,.55,wet);
  s.diff=c;s.F0=vec3(.04);s.rough=mix(kd>3.5&&kd<5.5?.36:.60,.30,wet);s.ao=mix(.30,1.,smoothstep(0.,.42,y))*mix(.65,1.,vD.y);s.clear=0.;s.clearR=.05;s.Nc=s.N;s.spec=.6;s.trans=(kd>5.5?0.:kd>4.5?.3:.6)*(1.-mud);float vd=length(uCam-vP);
  vec3 col=directAll(s,gl_FragCoord.xy,vd)+ambient(s)*1.1;
#ifndef PROBE
  float rim=pow(1.-max(dot(s.N,s.V),0.),3.);col+=envAt(reflect(-s.V,s.N),.7)*(.02+.10*rim)*s.ao;
#endif
  col=farHaze(col,vP,vd);if(any(isnan(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),.9,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
const RDD=`void main(){}`;
/* o: see the list at the top */
K.reeds=(o={})=>{fresh();if(off())return null;const i=Q.reeds.length,f=field('reeds',i,o,()=>{const L4=spread(o,{per:9,patch:.7,rad:.25}),mixd=o.kind&&o.kind!=='mix'?[].concat(o.kind):null,h=o.h??1;
    for(const q of L4){const w=n2(q.x/6.5,q.z/6.5,(o.seed??1)+31)*.75+q.r[0]*.25;q.sort=(mixd?mixd[Math.floor(q.r[1]*mixd.length)]:w<.36?'sedge':q.r[1]<.10?'broad':q.r[1]<.22?'mangrove':w<.62?'grass':q.r[1]<.34?'cattail':q.r[1]<.44?'torn':'reed')+(q.r[2]<.5?':0':':1');
      q.s=h*q.k*mix(.75,1.22,q.r[3]);q.a=q.r[2]*TA*7;q.d=q.r[0];q.y=o.y!==undefined?(typeof o.y==='function'?o.y(q.x,q.z):o.y):null;if(q.y===null)q.y=lev(q.x,q.z)-.02;if(o.on){const h=bankAt(o.on,q.x,q.z);q.s*=ss(.02,.09,h);q.y+=h-.01;}}return {L:o.on?L4.filter(q=>q.s>.15):L4,o};});
  Q.reeds.push({f,o});return f.L;};
/* how far the clump at x,z is bent over just now: the wind it feels (it answers a little late, and swings back past upright), and trucks that went by */
const bendAt=(x,z,s,wind,WK,k)=>{const [a,b]=windDir();let g=0,wz=0;for(let i=0;i<4;i++){const t=.10+i*.23,e=[.42,.40,.20,-.02][i];g+=e*gustAt(x,z,s-t);}g*=.78*wind;let bx=a*g,bz=b*g;
  for(const w of WK){const dx=x-w.x,dz=z-w.z,d2=dx*dx+dz*dz;if(d2>49)continue;const d=Math.sqrt(d2)+.3,t=w.t,I=Math.exp(-d2/7.5),v=Math.min(w.v,34)/27;
    /* first pushed aside by the bow, then dragged along behind, then swinging out */
    const sw=Math.exp(-2.6*t)*sin(6.6*t+.35)*w.dt*I*v*k*9.5,out=Math.exp(-5.5*t)*sin(9*t+.3)*w.dt*I*v*k*8;bx+=w.vx/w.v*sw+dx/d*out;bz+=w.vz/w.v*sw+dz/d*out;}
  const l=hyp(bx,bz),m=1.35;if(l>1e-4){const q=m*Math.tanh(l/m)/l;bx*=q;bz*=q;}return [bx,bz];};
const reedsReady=(R,S,see)=>{W.rdRuns=[];if(!Q.reeds.length)return;const s=K.s,s0=s-Math.max(1e-4,(K.shot?K.speedAt(K.shot,K.T):1)/30),WA=wakes(s),WB=wakes(s0),by={};let n=0;
  for(const {f,o} of Q.reeds){const far=(o.far??170),wind=o.wind??1,dr=o.draught??1;for(const q of f.L){const x=q.x-RO[0],y=q.y-RO[1],z=q.z-RO[2],D=see.far(x,y+.5,z);if(D>far||!see.sees(x,y+.5,z,1.1*q.s+.2)&&!see.sees(x,y-.6,z,1.1*q.s+.2)&&D>2)continue;const e=1-ss(far*.72,far,D);if(e<=.01)continue;
      const sort=q.sort,det=cl(Math.pow(9.5/Math.max(D,.1),.85),.13,1.26),lod=det>.62?0:1;const near=D<60;const A=bendAt(q.x,q.z,s,wind,near?WA:[],dr),B=CAM.cut?A:bendAt(q.x,q.z,s0,wind,near?WB:[],dr);
      const k=sort+'/'+(det>.62?'a':det>.32?'b':det>.18?'c':'d');(by[k]=by[k]||[]).push([x,y,z,q.s*e,cos(q.a),sin(q.a),q.d,det,A[0],A[1],B[0],B[1]]);n++;}}
  const sorts={};for(const k in by){const [so]=k.split('/');(sorts[so]=sorts[so]||[]).push(k);}
  for(const so in sorts){const m=W.m['cl '+so]||(W.m['cl '+so]=clump(so)),tot=sorts[so].reduce((a,k)=>a+by[k].length,0),A=new Float32Array(tot*12);let at=0;for(const k of sorts[so]){const l=by[k],a=at;let top=0,dm=1e9;for(const r of l){A.set(r,at*12);at++;top=Math.max(top,r[7]);dm=Math.min(dm,r[7]);}
      W.rdRuns.push({m,a,n:l.length,fine:k.endsWith('a'),bl:Math.min(m.N,Math.ceil(m.N*Math.min(1,top*1.02))),top});}m.put(A,at);}
  W.rdN=n;W.rdS=[s,s0];};
const reedsDraw=(U,texs,how,VP)=>{if(!W.rdRuns||!W.rdRuns.length)return;const M=MUD(),P=how==='depth'?prog('reeds depth',RDV(),RDD):prog('reeds'+(how==='probe'?' probe':''),RDV(),RDF(),how==='probe'?{NOTOWN:1,PROBE:1}:{NOTOWN:1});G.use(P);G.set(P,how==='depth'?Object.assign({},R.U,U):U);if(VP)G.uni(P,'uVP',VP);if(how!=='depth'){G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});}
  G.uni(P,'uSS',[W.rdS[0]%3600,W.rdS[1]%3600]);G.uni(P,'uFlut',[.10,0]);G.uni(P,'uPx',how==='depth'?0:2/(abs(U.uProj[5])*U.uRes[1]));G.uni(P,'uWetM',M.wet);G.uni(P,'uDryM',M.dry);G.uni(P,'uTone',[Q.reeds[0].o.mud??.17,0,0,0]);gl.disable(gl.CULL_FACE);
  for(const r of W.rdRuns){if(how==='depth'&&r.top<.3)continue;r.m.from(r.a);gl.drawElementsInstanced(gl.TRIANGLES,r.bl*(r.fine?(ROWS-1)*6:12),gl.UNSIGNED_INT,(r.fine?0:r.m.fine)*4,r.n);}gl.bindVertexArray(null);};

/* ---------- the painter's calendar ---------- */
const HOOK={isShore:true,
  prepare(R,S){const k=K.T+'/'+K.s;if(Q.stamp!==k||W.done!==K.done)empty();const see=seer(R.U);palmsReady(R,S,see);reedsReady(R,S,see);banksReady(R,S,see);},
  shadow(R,Pd,VP){palmsDraw(null,null,'depth',VP);reedsDraw(null,null,'depth',VP);G.use(Pd);},
  opaque(R,U,texs){const how=U===R.U?'main':'mirror';palmsDraw(U,texs,how);reedsDraw(U,texs,how);if(how==='main')banksDraw(U,texs,how);else banksDraw(U,texs,how);},
  probe(R,U,texs){palmsDraw(U,texs,'probe');gl.enable(gl.CULL_FACE);}};
/* before the water, which then need not be worked out behind what stands in it */
R.extra=R.extra.filter(h=>!h.isShore);{const i=R.extra.findIndex(h=>h.isSalt);R.extra.splice(i<0?R.extra.length:i,0,HOOK);}
return 'the shore is planted';
})()
