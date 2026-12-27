/* shore.js: what grows and stands on the flooded plain, fire, and mist. Lengths are metres, angles radians, clocks seconds.
   Call everything from a shot's each(), for every picture; what is not called is not there and costs nothing. Same numbers, same plants: nothing is drawn by lot at
   run time, nothing is remembered from the picture before but where the lens was (for the length of the sparks). All of it lives on the stunt clock K.s, so slow motion is slow.
   All of it stands in the water's mirror, except the mist.

   shared:  seed 1 · T film time (only fires read it, for T0 and T1; left out: now) · wind 1 (how much it feels of flood.wind) · y (the height it stands at; leave it out: the water)
            clear: what the plants keep away from: [path, [path,radius], [x,z,radius] ...]. The shot's own trucks are always kept clear of (gap metres each side), unless clear:false

   K.palms({...})     row:[[x,z],[x,z]] one line of them · avenue:26 (with row) two lines, that far apart, leaning in over the road · box:[x0,x1,z0,z1] or p:[x,z],r:30 a grove
                      at:[[x,z],...] exactly there · n (how many; row: by step) · step 9 in a row, 5.5 in a grove · wander 1.5 out of line · kinds [0..6] (0 bent, 11 m; 1 tall, 16 m; 2 young,
                      leaning far out, 8 m; 3 short and stout, 7 m; 4 old, thin crown, 13 m; 5 very tall and straight, 18 m; 6 an S, 13 m) · s 1 size · lean 1 · over .6 how many lean
                      to the road · bank 1 the mud mound at the foot (0 none) · gap 3.4 · far 900 · shadow 1        gives back the list [{x,z,y,s,k}]
   K.reeds({...})     box, row + w 2 wide, p + r 6, or path + off:[3,9] (both sides of a truck's own way, that far out; side:1 or -1 for one) · n, or per 9 (clumps on 100 m2)
                      h 1 (1 is .4 to 1.4 m) · kind 'mix' or any of 'grass','reed','sedge','cattail','torn','mangrove','broad' · patch .7 how bunched (0 even), patchSize 7
                      mud .17 a rim of mud round some feet · gap 2.3 · draught 1 (how far a passing truck bends them) · far 170
   K.posts({...})     row:[[x,z],[x,z]] · step 2.4 · wide 0 (a number: two rows, a jetty that lost its deck) · h 1 (1 is 1.25 to 2 m) · r 1 thickness · lean 1 · gone .09 missing
                      rope .30 how often a rope hangs to the next one · gap 2.6
   K.bank({...})      p:[x,z] · l 8 long · w .42 l wide · h .22 high (.1 to .4) · yaw 0 · grass 1 (0 bare) · kind as for reeds       gives back {at(x,z)}: how high it stands there
   K.flare({...})     p:[x,z] · k 1 brightness, may change from picture to picture · T0,T1 film times it is lit and dies (none: it burns all through) · col 'red','white',[r,g,b]
                      stand 'wire' (tip .35 above the water) or 'stake' (tip .78), by lot if left out · lean .12 · yaw · smoke 1 · sparks 1 · lamp 1 light on the world · star 1
                      h 0 lifts it (to stand on a bank: h:bank.at(x,z))                      gives back {tip,k}
   K.torch({...})     p:[x,z] · k 1 · T0,T1 · h 1.8 · lean .09 · col warm · smoke, sparks, lamp, star 1 · yaw
   K.fireLamps 7      how many of the fires, the nearest, are true lamps (the game has 16 for everything, trucks' included). The others throw a painted pool of light
   K.fogbank({...})   h .9 thick · k 1 how dense (0 to 2) · fill .5 how much of the plain it covers · drift .45 m/s · torn 1 how much trucks sweep it away · seed
                      box:[x0,x1,z0,z1], or p:[x,z],r:120; with neither it lies all round the lens · reach 420 how far it is worked out. At most three in a picture */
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
const Q=W.Q=W.Q||{};const empty=()=>{Q.old=false;for(const k of ['palms','reeds','posts','banks','fog','fire','stiff'])Q[k]=[];Q.stamp=null;};empty();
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
  else if(o.row){const [[a,b],[c,d]]=o.row,l=hyp(c-a,d-b)||1,w=o.wide??o.w??2;area=l*w;at=(u,v)=>[a+(c-a)*u-(d-b)/l*w*(v-.5),b+(d-b)*u+(c-a)/l*w*(v-.5),1];}
  else{const [a,b]=o.p||[0,0],r=o.r??6;area=PI*r*r;at=(u,v)=>{const q=r*Math.sqrt(u),f=v*TA;return [a+cos(f)*q,b+sin(f)*q,1-.45*u*u];};}
  const n=Math.min(o.max??4000,Math.round(o.n??area/100*(o.per??D.per)));
  /* evenly but not in rows: each new one stands in the widest gap there is (a golden-ratio walk) */
  const g=1.32471795724,a1=1/g,a2=1/g/g,u0=rnd(),v0=rnd(),road=roadOf(o,true),cell=new Map(),CS=4,key=(x,z)=>Math.floor(x/CS)+','+Math.floor(z/CS);for(const q of road){const m=Math.ceil(q[2]/CS)+1;if(q[2]>12){(cell.big=cell.big||[]).push(q);continue;}for(let i=-m;i<=m;i++)for(let j=-m;j<=m;j++){const k=key(q[0]+i*CS,q[1]+j*CS);let l=cell.get(k);if(!l)cell.set(k,l=[]);l.push(q);}}
  const free=(x,z,e)=>!(cell.big||[]).some(q=>hyp(x-q[0],z-q[1])<q[2]+e)&&!(cell.get(key(x,z))||[]).some(q=>hyp(x-q[0],z-q[1])<q[2]+e),patch=o.patch??D.patch??0,ps=o.patchSize??7;
  for(let i=0;i<n;i++){const u=(u0+(i+1)*a1)%1,v=(v0+(i+1)*a2)%1,q=at(u,v),r=[hsh(i,seed+50),hsh(i,seed+51),hsh(i,seed+52),hsh(i,seed+53),hsh(i,seed+54)];let k=q[2];if(patch>0){const m=n2(q[0]/ps,q[1]/ps,seed+9)*.62+n2(q[0]/ps*2.7,q[1]/ps*2.7,seed+10)*.38,e=ss(.36+.22*patch-.13,.36+.22*patch+.10,m);if(r[4]>mix(1,e,Math.min(1,patch*1.4)))continue;k*=mix(1,.55+.55*e,patch);}
    if(!free(q[0],q[1],D.rad??.3))continue;out.push({x:q[0],z:q[1],k,r,i});}
  return out;};
const LIVE={T:1,clock:1,k:1,wind:1,draught:1,far:1,shadow:1};   /* may change from picture to picture: these move nothing */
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
  if(ty<1.5){on=1.-smoothstep(det*.86,det,ty);float w=length(b)*iP.w;wide=max(1./pow(min(det,1.),.62),w>1e-5?uPx*vd*.30*(1.-.6*a0.w)/w:1.)*on;}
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
    for(const sd of o.avenue?[-1,1]:[0])for(let i=0;i<n;i++){const e=st*i+(rnd()-.5)*Math.min(st*.62,7),q=sd*(o.avenue||0)/2+(rnd()-.5)*2*w*(sd?1:1)+(sd?sd*Math.max(0,rnd()-.6)*5:0);P.push([a+tx*e-tz*q,b+tz*e+tx*q,sd?Math.atan2(-(-tx*sd),-tz*-sd)*1:0,sd]);if(sd){const y=P[P.length-1],ix=tz*sd,iz=-tx*sd;y[2]=Math.atan2(-iz,ix);}}}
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
  for(const {f,o} of Q.palms){const s=o.clock??K.s,k=o.wind??1;for(const q of f.L){const c=tree(q.k),x=q.x-RO[0],z=q.z-RO[2],y=q.y-RO[1],H=c.H*q.s,r=H*.5+c.R*q.s*1.05,my=2*(lev(q.x,q.z)-RO[1])-y,up=see.sees(x,y+H*.62,z,r),dn=see.sees(x,my-H*.62,z,r),D=see.far(x,y+H*.45,z),near=hyp(x-R.U.uCam[0],z-R.U.uCam[2]);if(D>(o.far??900))continue;const sh=(o.shadow??1)&&near<70;if(!up&&!dn&&!sh)continue;
      const det=cl(Math.pow(29/Math.max(D,.1),.80),.07,1.02),A=windOf(q,s,k,c),B=CAM.cut?A:windOf(q,s-step,k,c),row=[x,y,z,q.s,cos(q.yaw),sin(q.yaw),q.d,det,...A.s,...B.s,...A.g,...B.g];
      const lv=D<17?'a':det>.62?'b':det>.34?'c':det>.17?'d':'e',put=(w)=>{const key=q.k+'/'+w+'/'+lv;(by[key]=by[key]||[]).push(row);};if(up)put('m');if(dn)put('w');if(sh)put('s');n++;}}
  const kinds={};for(const k in by)(kinds[k.split('/')[0]]=kinds[k.split('/')[0]]||[]).push(k);
  for(const kd in kinds){const m=tree(+kd),tot=kinds[kd].reduce((a,k)=>a+by[k].length,0),A=new Float32Array(tot*20);let at=0;for(const k of kinds[kd]){const l=by[k],a=at,[,w,lv]=k.split('/');let top=0;for(const r of l){A.set(r,at*20);at++;top=Math.max(top,r[7]);}W.pmRuns.push({m,a,n:l.length,w,lv,top});}m.put(A,at);}
  W.pmN=n;W.pmS=[K.s,K.s-step];};
const palmsDraw=(U,texs,how,VP)=>{if(!W.pmRuns||!W.pmRuns.length)return;const dep=how==='depth',P=dep?prog('palms depth',PMV(),`void main(){}`,{DEPTH:1}):prog('palms'+(how==='probe'?' probe':''),PMV(),PMF(),how==='probe'?{NOTOWN:1,PROBE:1}:{NOTOWN:1});G.use(P);G.set(P,dep?R.U:U);if(VP)G.uni(P,'uVP',VP);if(!dep){G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});}
  const [a,b]=windDir(),h=SKY.skyHor||[.1,.1,.1],z=SKY.skyZen||h;G.uni(P,'uWd',[a,b,W.pmS[0]%3600,W.pmS[1]%3600]);G.uni(P,'uPx',dep?0:2/(abs(U.uProj[5])*U.uRes[1]));G.uni(P,'uWetM',MUD().wet);G.uni(P,'uBack',[0,1,2].map(i=>h[i]*.6+z[i]*.4));gl.disable(gl.CULL_FACE);
  const want=dep||how==='probe'?'s':how==='mirror'?'w':'m';for(const r of W.pmRuns){if(r.w!==want)continue;const low=dep||how==='probe',[o,n]=r.lv==='a'&&!low?r.m.near(Math.min(1,r.top)):r.m.far(Math.min(low?.5:1,r.top));G.uni(P,'uCrown',[...r.m.top,r.m.H]);r.m.from(r.a);gl.drawElementsInstanced(gl.TRIANGLES,n,gl.UNSIGNED_INT,o*4,r.n);}gl.bindVertexArray(null);};

/* ---------- MUD BANKS ----------
   A soft hump of wet mud just out of the water. Its height is a sum of a few waves, so that grass and trunks know it as well as the painter does */
const BRI=20,BSG=72;
const mound=(p,l,w,h,yaw=0,d=.5,wet=0)=>({x:p[0],z:p[1],a:l/2,b:w/2,h,c:cos(yaw),s:sin(yaw),d,y:null,wet});
const rimOf=(t,d)=>1+.15*sin(2*t+d*17)+.10*sin(3*t+d*41)+.06*sin(5*t+d*73)+.035*sin(9*t+d*29);
const lumpsOf=(X,Z,d)=>.5+.24*sin(X*1.31+d*11+.7*sin(Z*.9))+.18*sin(Z*1.93+d*23+.8*sin(X*1.1))+.10*sin(X*3.7+Z*2.9+d*51);
/* how high the mud stands over the water at a place (0: it does not) */
const bankAt=(B,x,z)=>{const dx=x-B.x,dz=z-B.z,X=B.c*dx-B.s*dz,Z=B.s*dx+B.c*dz,t=Math.atan2(Z/B.b,X/B.a),r=hyp(X/B.a,Z/B.b)/rimOf(t,B.d);if(r>=1)return 0;return Math.max(0,B.h*shapeOf(r)*(.55+.9*lumpsOf(X,Z,B.d))-.06*r*r);};
const shapeOf=r=>{const u=1-r*r;return u*u*(1.6-.6*u);};
/* the same height, for the painter: worked out again in every dot, so that the water line is a line and not a row of straight pieces */
const HIGH=(ab,h,d)=>`float high(vec2 q){float t=atan(q.y/@b,q.x/@a),d=@d,r=length(q/@ab)/(1.+.15*sin(2.*t+d*17.)+.10*sin(3.*t+d*41.)+.06*sin(5.*t+d*73.)+.035*sin(9.*t+d*29.));r=min(r,1.);float u=1.-r*r,m=.5+.24*sin(q.x*1.31+d*11.+.7*sin(q.y*.9))+.18*sin(q.y*1.93+d*23.+.8*sin(q.x*1.1))+.10*sin(q.x*3.7+q.y*2.9+d*51.);return @h*u*u*(1.6-.6*u)*(.55+.9*m)-.06*r*r;}`.replace(/@ab/g,ab+'.xy').replace(/@a/g,ab+'.x').replace(/@b/g,ab+'.y').replace(/@h/g,h).replace(/@d/g,d);
const BKV=()=>L.FRAME+`layout(location=0) in vec2 a0;layout(location=1) in vec4 iP;layout(location=2) in vec4 iQ;layout(location=3) in vec4 iR;
out vec3 vP;out vec3 vN;out vec3 vL;out vec2 vR;out vec4 vCur;out vec4 vPrev;flat out vec4 vB;
`+HIGH('iQ','iP.w','iR.x')+`
void main(){vB=vec4(iQ.xy,iP.w,iR.x);float t=a0.y,d=iR.x,rm=1.+.15*sin(2.*t+d*17.)+.10*sin(3.*t+d*41.)+.06*sin(5.*t+d*73.)+.035*sin(9.*t+d*29.);vec2 q=vec2(cos(t)*iQ.x,sin(t)*iQ.y)*rm*a0.x;float h=high(q),e=.06;vec3 n=normalize(vec3(high(q-vec2(e,0.))-high(q+vec2(e,0.)),2.*e,high(q-vec2(0.,e))-high(q+vec2(0.,e))));
  vL=vec3(q.x,h,q.y);vR=vec2(a0.x,d);vP=iP.xyz+vec3(iQ.z*q.x+iQ.w*q.y,h,-iQ.w*q.x+iQ.z*q.y);vN=vec3(iQ.z*n.x+iQ.w*n.z,n.y,-iQ.w*n.x+iQ.z*n.z);vCur=uVPnj*vec4(vP,1.);vPrev=uPrevVP*vec4(vP,1.);gl_Position=uVP*vec4(vP,1.);}`;
const BKF=()=>K.GL_LIT()+HAZE+`in vec3 vP;in vec3 vN;in vec3 vL;in vec2 vR;in vec4 vCur;in vec4 vPrev;uniform vec3 uWetM;uniform vec3 uDryM;flat in vec4 vB;
`+HIGH('vB','vB.z','vB.w')+OUT3+`void main(){vec2 q=vL.xz+vR.y*37.;float y=high(vL.xz),vd=length(uCam-vP);Surf s;s.P=vP;s.V=(uCam-vP)/max(vd,1e-3);vec2 dx=dFdx(q),dy=dFdy(q);float fp=max(length(dx),length(dy));
  /* where it meets the water: an uneven line, with a few crumbs of land in front of it */
  float edge=.014+.034*(vn(q*1.3)-.5)+.016*(vn(q*4.1)-.5)*(1.-smoothstep(.05,.2,fp))+.006*(vn(q*17.)-.5)*(1.-smoothstep(.012,.04,fp));if(y<max(edge,.001))discard;
  /* the skin of the mud: slumps, the lines the falling tide has drawn round it, pock marks, crumbs */
  vec3 a=vnd(q*2.3),b=vnd(q*7.1+a.x*1.3),c=fp<.05?vnd(q*23.+b.x):vec3(.5,0.,0.),d=fp<.018?vnd(q*71.):vec3(.5,0.,0.);float k1=1.-smoothstep(.06,.25,fp),k2=1.-smoothstep(.012,.05,fp),k3=1.-smoothstep(.004,.018,fp);
  float tide=y*95.+2.6*a.x+1.2*b.x,tk=(1.-smoothstep(.05,.22,y))*(1.-smoothstep(.10,.6,fwidth(tide)))*.022;vec2 g=a.yz*2.3*.020+b.yz*7.1*.0068*k1+c.yz*23.*.0021*k2+d.yz*71.*.00055*k3;
  float hole=0.;if(fp<.02){vec2 o=q*3.1,i=floor(o),f=fract(o)-.5,w=h22(i)-.5;float r=length(f-w*.6),z=.022+.035*h12(i+7.);if(h12(i+3.)>.72){hole=1.-smoothstep(z*.6,z,r);g+=normalize(f-w*.6+1e-4)*(smoothstep(z,z*1.25,r)*(1.-smoothstep(z*1.3,z*2.4,r)))*.16*(1.-smoothstep(.006,.02,fp));}}
  vec3 N=normalize(vN);vec2 gw=g;N=normalize(N+vec3(-gw.x,0.,-gw.y)*1.0+vec3(normalize(vN.xz+1e-4)*cos(tide)*tk,0.).xzy);
  /* water stands in the hollows */
  float low=smoothstep(.54,.74,1.-a.x+.45*(.5-b.x)+.20*(.5-c.x)*k2),pud=.85*low*smoothstep(.90,.995,normalize(vN).y)*(1.-smoothstep(.10,.5,fp));N=normalize(mix(N,vec3(0.,1.,0.),pud*.93));s.N=dot(N,s.V)<.02?normalize(N+s.V*(.03-dot(N,s.V))):N;
  float foot=1.-smoothstep(.0,.045,y-edge),dry=smoothstep(.13,.42,y+.10*(a.x-.5)+.05*(b.x-.5))*(1.-pud);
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
const disc=()=>{const v=[],id=[],rough=[];for(let j=0;j<=BRI;j++)for(let i=0;i<=BSG;i++)v.push(1-Math.pow(1-j/BRI,1.35),i/BSG*TA);const q=(j0,j1,i,di,o)=>{const a=j0*(BSG+1)+i,b=j1*(BSG+1)+i;o.push(a,b,a+di,a+di,b,b+di);};for(let j=0;j<BRI;j++)for(let i=0;i<BSG;i++)q(j,j+1,i,1,id);for(let j=0;j<BRI;j+=5)for(let i=0;i<BSG;i+=3)q(j,j+5,i,3,rough);const c=copies([[2,v]],id.concat(rough),[4,4,4]);c.fine=id.length;c.rough=rough.length;return c;};
/* o: see the list at the top */
K.bank=(o={})=>{fresh();if(off())return null;const i=Q.banks.length,f=field('bank',(o.p||[0,0]).join('_'),o,()=>{const d=hsh(Math.round((o.p[0]*7.3+o.p[1]*3.1)*10),(o.seed??1)+5),l=o.l??8,w=o.w??l*.42,B=mound(o.p,l,w,o.h??.22,o.yaw??0,d);if(o.y!==undefined)B.y=o.y;return {B,grass:o.grass??1};});
  const B=f.B;Q.banks.push(B);if(f.grass>0)K.reeds({p:o.p,r:Math.max(B.a,B.b)*.95,n:Math.min(160,Math.round(B.a*B.b*PI*2.2*f.grass)),seed:Math.round(B.d*997),clear:false,on:B,kind:o.kind,h:.8,wind:o.wind});return {at:(x,z)=>bankAt(B,x,z),B};};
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

/* ---------- POSTS, STAKES, TORCH POLES ----------
   Stiff things, one shape drawn many times. A corner knows what it is made of: 0 old wood, 1 plain, 2 wire, 3 bamboo, 4 rope, 5 waxed paper, 6 charred */
const kindOf=(s,rgb,k)=>Object.assign(s,{col:[...rgb,k]});
const post=(v,close)=>{const rnd=dice(v*977+31),R=.085+.05*rnd(),H=1.25+.75*rnd(),seg=close?16:6,rings=close?14:3,cut=(rnd()-.5)*.5,cx=rnd()*TA,bow=(rnd()-.5)*.08,prof=[];for(let i=0;i<=rings;i++)prof.push([R*(1-.16*i/rings),-.35+(H+.35)*i/rings]);prof.push([.002,H]);
  /* splits run down from the top, the head is sawn or rotted askew, the foot is eaten thin where the water stands */
  const sp=[0,1,2,3].map(()=>[rnd()*TA,.10+.22*rnd(),.012+.02*rnd()]);const s=K.lathe(prof,seg,(a,i,[r,y])=>{let q=r*(1+.05*sin(a*3+v)+.03*sin(a*7+y*3));if(close){for(const [b,l,d] of sp){const e=abs(K.wrap(a-b));q-=d*Math.exp(-e*e*60)*ss(H-l*3,H,y);}q*=1-.22*Math.exp(-Math.pow((y-.10)/.10,2))*(1+.4*sin(a*2+v));}const top=ss(H-.2,H,y);return [q,y+cut*r*cos(a-cx)*top+(close?.012*sin(a*9+v)*top:0)];});
  for(let i=0;i<s.pos.length;i+=3)s.pos[i]+=bow*Math.pow(cl(s.pos[i+1]/H),2);return kindOf(s,[1,1,1],0);};
const BAM=(h,r,close)=>{const p=[],n=Math.round(h/.27);for(let i=0;i<=n;i++){const y=-.3+(h+.3)*i/n;if(close)p.push([r*.97,y-.012],[r*1.13,y],[r*.95,y+.012],[r*.93,y+.10]);else p.push([r,y]);}return K.lathe(p,close?12:5);};
const torchPole=close=>{const h=1.62,o=[kindOf(BAM(h,.024,close),[.36,.27,.12],3)];
  /* the bowl: split ends of the cane spread round a tin, bound with cord, a wick on top */
  const bowl=K.lathe([[.026,h-.10],[.034,h],[.052,h+.09],[.060,h+.15],[.054,h+.16],[.030,h+.155]],close?16:6,(a,i,[r,y])=>[r*(i>0&&i<4?1+.05*sin(a*8):1),y]);o.push(kindOf(bowl,[.26,.18,.085],3));if(close){for(const y of [h-.05,h+.035])o.push(kindOf(K.tube(Array.from({length:14},(_,i)=>{const a=i/14*TA,r=y<h?.033:.043;return [cos(a)*r,y,sin(a)*r];}),.006,5,true),[.17,.13,.08],4));}
  o.push(kindOf(K.lathe([[.022,h+.15],[.022,h+.185],[.012,h+.19]],close?10:5),[.03,.025,.02],6));return K.join(o);};
/* a road flare 30 cm long along its own axis, its burnt end up */
const flareStick=(M,close)=>K.moved(K.join([kindOf(K.lathe([[.001,0],[.0115,0],[.0118,.235]],close?12:5),[.42,.035,.028],5),kindOf(K.lathe([[.0118,.235],[.0125,.262],[.009,.285],[.002,.292]],close?12:5),[.05,.04,.035],6)]),M);
/* where the burning end is, in each stand's own place, and which way it points */
const FL={};for(const [k,a,b] of [['wire',.62,[-.035,.115,0]],['stake',.30,[.030,.50,0]]]){const d=[sin(a),cos(a),0];FL[k]={b,dir:d,tip:K.add(b,d,.29)};}
const flareStand=(v,close)=>{if(v===0){/* a bent wire: two legs in the mud, a loop that holds the stick at a slant */
    const {b,dir:d}=FL.wire,w=(p)=>kindOf(K.tube(p,.0028,close?5:3),[.10,.095,.09],2);const M=K.M4b(b,K.nrm([d[1],-d[0],0]),d,[0,0,1]);
    const loop=(t,r)=>{const c=K.add(b,d,t),x=[d[1],-d[0],0];return Array.from({length:12},(_,i)=>{const e=i/10*TA;return [c[0]+x[0]*cos(e)*r+d[0]*i*.0006,c[1]+x[1]*cos(e)*r+d[1]*i*.0006,sin(e)*r];});};
    return K.join([flareStick(M,close),w([[-.10,-.12,.07],[-.075,.03,.055],[-.045,.10,.022],...loop(.02,.0145)]),w([[.02,-.12,-.085],[.03,.06,-.06],[.045,.16,-.028],...loop(.10,.0145),[.075,.20,.02],[.13,.04,.05],[.15,-.12,.055]])]);}
  /* or a split stake, the stick bound to its head with wire */
  const st=K.lathe([[.020,-.25],[.022,.1],[.021,.62],[.017,.66],[.001,.665]],close?9:4,(a,i,[r,y])=>[r*(1+.22*cos(a*2)+.08*sin(a*5+y*9)),y]),{b,dir:d}=FL.stake,o=[kindOf(st,[.62,.52,.40],0),flareStick(K.M4b(b,K.nrm([d[1],-d[0],0]),d,[0,0,1]),close)];
  if(close)for(const y of [.545,.60])o.push(kindOf(K.tube(Array.from({length:14},(_,i)=>{const e=i/14*TA;return [.018+cos(e)*.044,y+.006*sin(e),sin(e)*.027];}),.0022,4,true),[.12,.11,.10],2));return K.join(o);};
const SHAPE={post0:c=>post(1,c),post1:c=>post(2,c),post2:c=>post(3,c),post3:c=>post(4,c),torch:torchPole,wire:c=>flareStand(0,c),stake:c=>flareStand(1,c)};
/* near and far shape in one: the far one behind the near one */
const shape=(k,own)=>{const key='tb'+k;if(W.m[key])return W.m[key];const A=own||SHAPE[k](true),B=own?null:SHAPE[k](false),J=B?K.join([A,B]):A,n=J.pos.length/3,a0=[],a1=[],a2=[];const nr=J.nrm||K.normals(J.pos,J.idx),N=A.idx.length;for(let i=0;i<n;i++){a0.push(J.pos[i*3],J.pos[i*3+1],J.pos[i*3+2],J.uv[i*2]);a1.push(nr[i*3],nr[i*3+1],nr[i*3+2],J.uv[i*2+1]);a2.push(J.col[i*4],J.col[i*4+1],J.col[i*4+2],J.col[i*4+3]);}
  const m=copies([[4,a0],[4,a1],[4,a2]],J.idx,[4,4,4]);m.parts=B?[[0,N],[N,J.idx.length-N]]:[[0,N],[0,N]];return W.m[key]=m;};
const TBV=()=>L.FRAME+`layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 iP;layout(location=4) in vec4 iQ;layout(location=5) in vec4 iR;
uniform float uPx;out vec3 vP;out vec3 vN;out vec4 vL;out vec4 vM;out vec4 vC;out vec4 vCur;out vec4 vPrev;vec3 rot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){vec3 p=a0.xyz*vec3(iR.y,iP.w,iR.y);if(a2.w>1.5&&a2.w<2.5)p+=a1.xyz*max(0.,uPx*length(iP.xyz-uCam)*.32-.0028);vP=iP.xyz+rot(iQ,p);vN=rot(iQ,normalize(a1.xyz/vec3(iR.y,iP.w,iR.y)));vL=vec4(a0.xyz,vP.y-iR.w);vM=vec4(a0.w,a1.w,iR.x,iR.z);vC=a2;gl_Position=uVP*vec4(vP,1.);
#ifndef DEPTH
  vCur=uVPnj*vec4(vP,1.);vPrev=uPrevVP*vec4(vP,1.);
#endif
}`;
const TBF=()=>K.GL_LIT()+HAZE+`in vec3 vP;in vec3 vN;in vec4 vL;in vec4 vM;in vec4 vC;in vec4 vCur;in vec4 vPrev;uniform vec3 uWetM;
`+OUT3+`void main(){float k=vC.w,y=vL.w,d=vM.z,vd=length(uCam-vP);Surf s;s.P=vP;s.V=(uCam-vP)/max(vd,1e-3);s.N=normalize(vN);if(dot(s.N,s.V)<0.)s.N=-s.N;s.F0=vec3(.04);s.rough=.8;s.ao=1.;s.clear=0.;s.clearR=.05;s.Nc=s.N;s.spec=1.;s.trans=0.;vec3 c=vC.rgb;
  float fp=length(fwidth(vL.xyz)),near=1.-smoothstep(.004,.03,fp),a=vM.x*6.2832;vec3 up=vec3(0.,1.,0.),t=normalize(cross(up,s.N)+1e-4);
  if(k<.5){/* wood that has stood in salt water for forty years: grey, split along the grain, black and slimy at the foot, a pale ring of dried salt and shells above it */
    vec2 g=vec2(vM.x*34.,vL.y*2.6+d*19.);g.x+=.9*vn(vec2(vM.x*5.,vL.y*3.+d*7.));vec3 e=vnd(g),f=vnd(g*vec2(2.7,2.1)+5.);float big=vn(vec2(vM.x*4.,vL.y*1.3+d*31.)),crack=smoothstep(.70,.86,e.x*.65+f.x*.35)*near;
    c*=mix(vec3(.135,.115,.095),vec3(.235,.212,.186),e.x*.55+f.x*.45)*(.62+.6*big);c=mix(c,vec3(.020,.016,.013),crack*.85);s.N=normalize(s.N+t*(e.y*.36+f.y*.30)*near);
    float l=.42+.16*big+.06*e.x,wet=1.-smoothstep(l*.7,l,y),shell=smoothstep(.55,.72,vn(vec2(vM.x*22.,vL.y*26.+d*11.)))*smoothstep(l*.55,l*.8,y)*(1.-smoothstep(l*.9,l*1.25,y));
    c=mix(c,vec3(.030,.030,.020)*(.7+.8*e.x),wet*.92);c=mix(c,vec3(.34,.32,.29),shell*.55*near);float mud=1.-smoothstep(.06,.20+.1*big,y);c=mix(c,uWetM*.8,mud*.7);s.rough=mix(.84,.46,wet);s.ao=(1.-.6*crack)*mix(.6,1.,smoothstep(0.,.2,y));}
  else if(k<1.5){}
  else if(k<2.5){s.rough=.35;s.F0=vec3(.42,.38,.35);}
  else if(k<3.5){float g=vn(vec2(vM.x*30.,vL.y*3.+d*9.));c*=.62+.5*g+.25*vn(vL.xy*9.+d*7.);s.rough=.42;float wet=1.-smoothstep(.05,.22,y);c=mix(c,uWetM*.7,wet*.8);}
  else if(k<4.5){float w=sin(vM.x*12.566+(vL.x+vL.z)*230.+vL.y*150.);c*=.75+.35*w*near;s.rough=.9;}
  else if(k<5.5){s.rough=.45;c*=.8+.3*vn(vec2(vM.x*9.,vL.y*70.));}
  else{s.rough=.95;}
  s.diff=c;s.ao*=carOcc(vP);vec3 col=directAll(s,gl_FragCoord.xy,vd)+ambient(s);
#ifndef PROBE
  float NoV=max(dot(s.N,s.V),1e-3),so=saturate(pow(NoV+s.ao,exp2(-16.*s.rough-1.))-1.+s.ao);col+=envAt(reflect(-s.V,s.N),s.rough)*envMix(s.F0,NoV,s.rough)*so;
#endif
  col=farHaze(col,vP,vd);if(any(isnan(col))||any(isinf(col)))col=vec3(0.);oCol=vec4(min(col,vec3(6e4)),1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),.9,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
/* a stiff thing for this picture: which shape, foot, how it stands (a turn), sizes */
const stand=(k,p,q,sy=1,sx=1,d=0,near=30,lv)=>Q.stiff.push({k,p,q,sy,sx,d,near,lv:lv??lev(p[0],p[2])});
/* o: see the list at the top */
K.posts=(o={})=>{fresh();if(off())return [];const f=field('posts',Q.posts.length,o,()=>{const seed=o.seed??1,[[a,b],[c,d]]=o.row,l=hyp(c-a,d-b)||1,st=o.step??2.4,n=Math.floor(l/st)+1,tx=(c-a)/l,tz=(d-b)/l,L4=[],road=roadOf(Object.assign({gap:2.6},o),true),w=o.wide??0;
    for(const sd of w?[-1,1]:[0])for(let i=0;i<n;i++){const r=[0,1,2,3,4,5,6].map(k=>hsh(i*2+(sd>0?1:0),seed*17+k)),x=a+tx*(i*st+(r[0]-.5)*.18*st)-tz*(sd*w/2+(r[1]-.5)*.16),z=b+tz*(i*st+(r[0]-.5)*.18*st)+tx*(sd*w/2+(r[1]-.5)*.16);if(r[2]<(o.gone??.09)||road.some(q=>hyp(x-q[0],z-q[1])<q[2]))continue;
      /* most stand nearly straight, some lean, a few are broken off short */
      const bad=r[3]<.16,le=(bad?.10+.25*r[4]:.055*r[4])*(o.lean??1),short=r[5]<.13?.35+.3*r[6]:1,q=K.qm(K.qa([cos(r[4]*40),0,sin(r[4]*40)],le),K.qa([0,1,0],r[6]*TA)),sy=(o.h??1)*short*mix(.86,1.14,r[1]);L4.push({x,z,y:o.y??lev(x,z),q,sy,sx:(o.r??1)*mix(.82,1.2,r[0]),d:r[1],k:'post'+Math.floor(r[2]*97%4),i,sd,le});}
    /* here and there a rope still hangs from one to the next */
    const P={L:L4,ropes:[]};L4.forEach((q,j)=>{const e=L4[j+1];if(!e||e.sd!==q.sd||e.i!==q.i+1||q.sy<.6||e.sy<.6||hsh(q.i,seed*29+q.sd)>(o.rope??.30))return;const top=(m,h)=>{const u=K.sub(K.qm(K.qm(m.q,[0,h,0,0]),[-m.q[0],-m.q[1],-m.q[2],m.q[3]]).slice(0,3),[0,0,0]);return [m.x+u[0],m.y+u[1],m.z+u[2]];};
      const h0=1.0*q.sy,h1=1.05*e.sy,A=top(q,h0),B=top(e,h1),dl=hyp(B[0]-A[0],B[1]-A[1],B[2]-A[2]),broke=hsh(q.i,seed*31)<.3,sag=dl*(.10+.16*hsh(q.i,seed*37)),pts=[];for(let k=0;k<=14;k++){const u=k/14;if(broke){/* torn: it hangs down into the water */const v=u*1.05;pts.push([A[0]+(B[0]-A[0])*.16*Math.sqrt(v),A[1]-v*(A[1]-q.y+.04),A[2]+(B[2]-A[2])*.16*Math.sqrt(v)]);}else pts.push([mix(A[0],B[0],u),mix(A[1],B[1],u)-sag*4*u*(1-u),mix(A[2],B[2],u)]);}
      P.ropes.push(pts);for(const [m,h] of broke?[[q,h0]]:[[q,h0],[e,h1]]){const c=top(m,h),r=.10*m.sx;P.ropes.push(Array.from({length:23},(_,k)=>{const a=k/11*TA;return [c[0]+cos(a)*r,c[1]+(k/22-.5)*.05,c[2]+sin(a)*r];}));}});
    if(P.ropes.length){const O=[P.L[0].x,P.L[0].y,P.L[0].z];P.o=O;P.name='rope'+seed+'_'+Math.round(a)+'_'+Math.round(b)+'_'+n+'_'+(o.rope??0)+w;if(!W.m['tb'+P.name])shape(P.name,K.join(P.ropes.map(p=>kindOf(K.tube(p.map(v=>K.sub(v,O)),.013,5),[.21,.175,.12],4))));}return P;});
  Q.posts.push(f);for(const q of f.L)stand(q.k,[q.x,q.y,q.z],q.q,q.sy,q.sx,q.d,22,q.y);if(f.o)stand(f.name,f.o,[0,0,0,1],1,1,.5,30,f.o[1]);return f.L;};
const timberReady=(R,S,see)=>{W.tbRuns=[];const by={};for(const q of Q.stiff){const x=q.p[0]-RO[0],y=q.p[1]-RO[1],z=q.p[2]-RO[2],rope=q.k.startsWith('rope');if(!rope&&!see.sees(x,y+1,z,1.6)&&!see.sees(x,y-1,z,1.6))continue;const D=see.far(x,y+.5,z);if(D>700&&!rope)continue;const k=q.k+(D<q.near||rope?'/0':'/1');(by[k]=by[k]||[]).push([x,y,z,q.sy,...q.q,q.d,q.sx,0,q.lv-RO[1]]);}
  const g={};for(const k in by){const s=k.split('/')[0];(g[s]=g[s]||[]).push(k);}for(const s in g){const m=shape(s),A=Float32Array.from(g[s].flatMap(k=>by[k]).flat());m.put(A,A.length/12);let a=0;for(const k of g[s]){W.tbRuns.push({m,a,n:by[k].length,lv:+k.split('/')[1]});a+=by[k].length;}}};
const timberDraw=(U,texs,how,VP)=>{if(!W.tbRuns||!W.tbRuns.length)return;const dep=how==='depth',P=dep?prog('timber depth',TBV(),`void main(){}`,{DEPTH:1}):prog('timber'+(how==='probe'?' probe':''),TBV(),TBF(),how==='probe'?{NOTOWN:1,PROBE:1}:{NOTOWN:1});G.use(P);G.set(P,dep?R.U:U);if(VP)G.uni(P,'uVP',VP);if(!dep){G.tex(P,texs);G.tex(P,{uSkyTex:K.skyTex});}G.uni(P,'uWetM',MUD().wet);G.uni(P,'uPx',dep?0:2/(abs(U.uProj[5])*U.uRes[1]));gl.disable(gl.CULL_FACE);
  for(const r of W.tbRuns){if(dep&&r.lv)continue;const [o,n]=r.m.parts[r.lv];r.m.from(r.a);gl.drawElementsInstanced(gl.TRIANGLES,n,gl.UNSIGNED_INT,o*4,r.n);}gl.bindVertexArray(null);};

/* ---------- FIRE ----------
   Everything that burns is worked out from the stunt clock alone: a puff of smoke knows when it left the flame, and where the wind, the heat and a
   passing truck have carried it since. The flame is drawn with the solid things (so it blurs and steadies like them), sparks and smoke over the finished picture */
const noiseTex=()=>{if(W.nz)return W.nz;/* soft lumps of four sizes that repeat: broad, middling, billows, fine */
  const n=256,d=new Uint8Array(n*n*4),per=(f,k)=>{const g=new Float32Array(f*f);for(let i=0;i<f*f;i++)g[i]=hsh(i,k);return (x,y)=>{x*=f;y*=f;const i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j,u=a*a*(3-2*a),v=b*b*(3-2*b),h=(p,q)=>g[((j+q)%f)*f+(i+p)%f];return (h(0,0)*(1-u)+h(1,0)*u)*(1-v)+(h(0,1)*(1-u)+h(1,1)*u)*v;};},
    A=[4,8,16,32,64].map((f,i)=>per(f,900+i)),B=[6,12,24,48,96].map((f,i)=>per(f,920+i));for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/n,v=y/n,a=A.map(f=>f(u,v)),b=B.map(f=>f(u,v)),o=(y*n+x)*4;let bl=0,w=.5;for(let i=0;i<4;i++){bl+=w*abs(2*(i&1?a:b)[i]-1);w*=.55;}
      d[o]=255*(a[0]*.45+a[1]*.28+a[2]*.16+a[3]*.08+a[4]*.03);d[o+1]=255*(b[1]*.45+b[2]*.3+b[3]*.17+b[4]*.08);d[o+2]=255*cl(1-bl);d[o+3]=255*(b[3]*.5+a[4]*.3+b[4]*.2);}
  const T=G.texture(n,n,'rgba8',{mips:true,wrap:'repeat'});gl.bindTexture(gl.TEXTURE_2D,T.t);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,n,n,gl.RGBA,gl.UNSIGNED_BYTE,d);gl.generateMipmap(gl.TEXTURE_2D);return W.nz=T;};
/* the colour of a burning thing: red as strontium burns, or white, or what the film says */
const RED=[1,.060,.045],WHT=[1,.86,.70],WARM=[1,.42,.115];
/* it flutters, never quite evenly, by a few hundredths: slow heaves, quick licks */
const flutter=(s,k)=>1+.16*(n1(s*3.1,k)-.5)+.20*(n1(s*7.3,k+1)-.5)+.12*(n1(s*15.7,k+2)-.5);
/* how strongly something lit at film time T0 and out at T1 burns now */
const burning=(o,T)=>{let a=1;if(o.T0!==undefined)a*=ss(0,.22,T-o.T0)*(1+.35*Math.exp(-Math.max(0,T-o.T0)*3.2));if(o.T1!==undefined)a*=1-ss(-.7,0,T-o.T1);return a;};
/* o: see the list at the top */
K.flare=(o={})=>{fresh();if(off())return null;const T=o.T??K.T,x=o.p[0],z=o.p[1],d=Math.floor(hsh(Math.round(x*7+z*13),(o.seed??1)+3)*1e4),r=i=>hsh(d,200+i),kind=o.stand||(r(0)<.5?'wire':'stake'),y=o.y??lev(x,z),yaw=o.yaw??r(1)*TA,ti=(o.lean??.12)*(o.lean===undefined?r(2):1),ta=yaw,q=K.qm(K.qa([sin(ta),0,cos(ta)],-ti),K.qa([0,1,0],yaw)),
    M=v=>{const u=K.qm(K.qm(q,[...v,0]),[-q[0],-q[1],-q[2],q[3]]);return [u[0],u[1],u[2]];},up=(o.h??0),b=[x,y+up,z],tip=K.add(b,M(FL[kind].tip)),dir=M(FL[kind].dir),k=(o.k??1)*burning(o,T),col=o.col==='white'?WHT:Array.isArray(o.col)?o.col:RED;
  stand(kind,b,q,1,1,r(3),24,y);const f={tip,dir,k,col,s:K.s,d,s0:o.T0!==undefined?clockAt(o.T0):-1e9,s1:o.T1!==undefined?clockAt(o.T1):1e9,smoke:o.smoke??1,sparks:o.sparks??1,wind:o.wind??1,lamp:o.lamp??1,star:o.star??1,lev:y,type:0};Q.fire.push(f);return f;};
K.torch=(o={})=>{fresh();if(off())return null;const T=o.T??K.T,x=o.p[0],z=o.p[1],d=Math.floor(hsh(Math.round(x*7+z*13),(o.seed??1)+4)*1e4),r=i=>hsh(d,220+i),y=o.y??lev(x,z),yaw=r(1)*TA,ti=o.lean??.09*r(2),h=(o.h??1.8)/1.8,q=K.qm(K.qa([sin(yaw),0,cos(yaw)],-ti),K.qa([0,1,0],yaw)),u=K.qm(K.qm(q,[0,1.80*h,0,0]),[-q[0],-q[1],-q[2],q[3]]),tip=[x+u[0],y+u[1],z+u[2]],k=(o.k??1)*burning(o,T);
  stand('torch',[x,y,z],q,h,1,r(3),26,y);const f={tip,dir:[0,1,0],k,col:o.col||WARM,s:K.s,d,s0:o.T0!==undefined?clockAt(o.T0):-1e9,s1:o.T1!==undefined?clockAt(o.T1):1e9,smoke:(o.smoke??1)*.10,sparks:(o.sparks??1)*.25,wind:o.wind??1,lamp:o.lamp??1,star:(o.star??1)*.25,lev:y,type:1};Q.fire.push(f);return f;};
/* the lamps: the nearest ones really shine; the place where that ends is as far as the next one in line, so none goes on or off, each only fades. The rest throw a painted pool */
K.fireLamps=K.fireLamps??7;
const shareLamps=()=>{const L4=Q.fire.filter(f=>f.k>.003&&f.lamp>0),c=window.__cam&&window.__cam.eye||[0,0,0];for(const f of L4)f.D=hyp(f.tip[0]-c[0],f.tip[2]-c[2]);L4.sort((a,b)=>a.D-b.D);const n=Math.max(0,K.fireLamps|0),far=L4.length>n?Math.min(110,L4[n].D):110;W.fl=[];
  for(const f of L4){f.w=1-ss(far*.66,far*.985,f.D);f.fl=flutter(f.s*1,f.d);if(f.w<=.002){f.w=0;continue;}const e=f.k*f.fl*f.lamp*f.w,[a,b]=windDir();
    /* the light wanders a finger's breadth with the flame */
    const j=f.type?.05:.012,p=[f.tip[0]+f.dir[0]*.05+j*(n1(f.s*6.1,f.d+8)-.5),f.tip[1]+f.dir[1]*.05+(f.type?.16:.0)+j*(n1(f.s*7.7,f.d+9)-.5),f.tip[2]+f.dir[2]*.05];W.fl.push({p,r:f.type?12:14,col:f.col.map(v=>v*e*(f.type?7.5:15)),type:0});}};
{const c0=carLights.__shore||carLights,g=function(t,L){if(W.inside)return c0(t,L);const keep=K.lamps;W.inside=true;if(Q.fire&&Q.fire.length&&Q.stamp===K.T+'/'+K.s){shareLamps();K.lamps=[...W.fl,...(keep||[])];}else W.fl=[];try{return c0(t,L);}finally{K.lamps=keep;W.inside=false;}};g.__shore=c0;carLights=g;}
/* lamps that are not fire: what else lights the smoke */
const otherLamps=U=>{const D=U.uDyn,o=new Float32Array(48);let n=0;for(let i=0;i<U.uNDyn;i++){const a=i*12;if(W.fl&&W.fl.some(f=>abs(f.p[0]-RO[0]-D[a])<.01&&abs(f.p[2]-RO[2]-D[a+2])<.01&&abs(f.p[1]-RO[1]-D[a+1])<.01))continue;o.set(D.subarray(a,a+12),n*12);n++;if(n>=4)break;}return [o,n];};
/* for things without substance: every other lamp, and the moon, by how much goes on the way it was going */
const AIRL=`uniform vec4 uXL[12];uniform int uNX;
vec3 airLight(vec3 X,vec3 V,float iso,float fwd){float sd=saturate(dot(-V,uSunDir));vec3 c=uSunCol*(iso+fwd*pow(sd,6.));for(int i=0;i<uNX;i++){vec4 A=uXL[i*3],B=uXL[i*3+1],C=uXL[i*3+2];vec3 Lv=A.xyz-X;float d2=dot(Lv,Lv);if(d2>A.w*A.w)continue;vec3 D=Lv*inversesqrt(d2);float a=falloff(d2+1.,A.w);if(int(B.w+.5)==1)a*=smoothstep(C.w,C.w+.12,dot(-D,C.xyz));c+=B.rgb*a*(iso+fwd*pow(saturate(dot(-V,D)),5.));}
  if(uHL[0].w>0.){vec3 Lv=(uHL[0].xyz+uHL[1].xyz)*.5-X;float d2=dot(Lv,Lv);if(d2<uHL[4].w*uHL[4].w){vec3 D=Lv*inversesqrt(d2);float b=beam(-D,uHL[2].xyz,uHL[3].xyz,cross(uHL[3].xyz,uHL[2].xyz),uHL[1].w);c+=uHL[4].rgb*2.*b*falloff(d2+2.,uHL[4].w)*(iso+fwd*pow(saturate(dot(-V,D)),5.))*uHL[0].w;}}return c;}
vec3 airSky(){return mix(uAmbDn,mix(uAmbUp,uSkyHor*.36+uSkyZen*.64,.5),.75);}
`;
const LITV=()=>L.FRAME+L.NOISE+L.LIGHTING;   /* (falloff, beam) */
/* ---- the flames ---- a small upright picture for each: kind 0 a flare's jet, 1 a torch's tongue */
const FMV=()=>L.FRAME+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;layout(location=2) in vec4 iC;layout(location=3) in vec4 iD;out vec2 vQ;out vec4 vC;out vec4 vD;out vec4 vCur;out vec4 vPrev;uniform float uPx;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 V=normalize(uCam-iA.xyz);float d=length(uCam-iA.xyz);vec3 p,ax=iB.xyz;
  if(iD.x<.5){/* a jet seen from any side: as long as it looks */vec3 r=normalize(cross(vec3(0.,1.,0.),V)),u=cross(V,r);float R=max(iA.w,uPx*d*3.);p=iA.xyz+(r*q.x+u*q.y)*R;vQ=q*R;}
  else{vec3 r=normalize(cross(vec3(0.,1.,0.),V));float R=iA.w;p=iA.xyz+r*q.x*R*.62+vec3(0.,1.,0.)*(q.y*.62+.40)*R+vec3(iB.x,0.,iB.z)*pow(max(q.y*.62+.40,0.),1.6)*R;vQ=vec2(q.x*.62,q.y*.62+.40);}
  vec4 w=vec4(p,1.);vC=iC;vD=vec4(iD.xyz,uPx*d);vCur=uVPnj*w;vPrev=uPrevVP*w;gl_Position=uVP*w;if(iD.x<.5)vD.yzw=vec3(dot(ax,normalize(cross(vec3(0.,1.,0.),V))),dot(ax,cross(V,normalize(cross(vec3(0.,1.,0.),V)))),uPx*d);}`;
const FMF=()=>L.FRAME+`in vec2 vQ;in vec4 vC;in vec4 vD;in vec4 vCur;in vec4 vPrev;layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;uniform sampler2D uNz;uniform float uS;
void main(){vec3 c;float w;
  if(vD.x<.5){/* a blinding point, a finger of flame in front of it, a breath of light round both */float px=vD.w;vec2 a=vD.yz;float L=max(length(a),.05);vec2 e=a/L;float al=dot(vQ,e),ac=dot(vQ,vec2(-e.y,e.x)),n=textureLod(uNz,vec2(ac*3.+vC.w,al*2.6-uS*2.9),1.).r-.5,n2=textureLod(uNz,vec2(ac*7.+vC.w*3.,al*6.-uS*5.7),1.).g-.5;
    float len=.105*L+.012,t=clamp(al/len,0.,1.),wd=mix(.012,.021,smoothstep(0.,.35,t))*(1.-.75*t*t)+px*.6;float d=length(vec2(ac+(n*.020+n2*.010)*t,al-t*len));
    float jet=exp(-d*d/(wd*wd))*(1.-.80*t),core=exp(-dot(vQ,vQ)/pow(.0085+px*.75,2.))*pow(.0085/(.0085+px*.75),1.),r=length(vQ),halo=.0016/(r*r+.0030)*pow(max(1.-r/.42,0.),1.5);
    vec3 pale=mix(vC.rgb,vec3(1.),.42);c=vC.rgb*(jet*26.+halo*.40)+pale*(core*150.+jet*jet*7.);w=clamp(jet+core*2.,0.,1.);}
  else{/* a tongue of flame: fuel runs up, tears off, burns out. Heat is read from noise that streams upward */float x=vQ.x,y=vQ.y,S=uS+vC.w*13.;vec2 q=vec2(x,y);float a=textureLod(uNz,vec2(x*.55+vC.w,y*.42-S*.62),0.).r-.5,b=textureLod(uNz,vec2(x*1.3+vC.w*2.,y*.95-S*1.25),0.).g-.5,f=textureLod(uNz,vec2(x*2.9,y*1.9-S*2.1),0.).a-.5;
    x+=(a*.62+b*.30)*smoothstep(-.02,.75,y)*.9;float hy=clamp((y+.02)/(.80+a*.55),0.,1.3),prof=.185*pow(max(hy,0.),.42)*pow(max(1.-hy,0.),.72)*1.75+.0;float d=abs(x)/max(prof,.004),body=(1.-smoothstep(.35,1.,d+f*.55+b*.5))*smoothstep(-.02,.05,y)*(1.-smoothstep(.72,1.05,hy+b*.5));
    float heat=body*(1.05-.62*hy)*(1.-.35*d)+f*.12*body;vec3 hot=mix(vec3(1.,.13,.012),vec3(1.,.36,.055),smoothstep(.15,.45,heat));hot=mix(hot,vec3(1.,.66,.20),smoothstep(.45,.85,heat));hot*=mix(vec3(1.),vC.rgb/vec3(1.,.42,.115),.6);
    c=hot*(pow(max(heat,0.),1.35)*3.6);float bl=smoothstep(.10,.0,y)*(1.-smoothstep(.02,.10,abs(vQ.x)))*smoothstep(-.03,.0,y);c=mix(c,vec3(.05,.16,.9)*.8,bl*.45);float r=length(vec2(vQ.x,y-.22));c+=vC.rgb*.0075/(r*r+.04)*pow(max(1.-r/.44,0.),2.);w=clamp(body*1.4,0.,1.);}
  c*=vD.x<.5?1.:1.;if(max(c.r,c.g)<.0004)discard;oCol=vec4(c*uFl.x,0.);oNrm=vec4(0.);oVel=vec4((vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5*w,0.,w);}`.replace('uniform float uS;','uniform float uS;uniform vec4 uFl;');
/* ---- a pool of light on the water round a fire too far off to be a real lamp ---- */
const PLV=()=>L.FRAME+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;out vec2 vQ;out vec4 vC;out vec3 vP;void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vP=iA.xyz+vec3(q.x,0.,q.y)*7.;vQ=q*7.;vC=vec4(iB.rgb,iA.w);gl_Position=uVP*vec4(vP,1.);gl_Position.z-=.0004*gl_Position.w;}`;
const PLF=()=>L.FRAME+`in vec2 vQ;in vec4 vC;in vec3 vP;layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec4 oVel;uniform vec3 uWetM;void main(){float r2=dot(vQ,vQ),h=vC.w,w=1.-smoothstep(3.,7.,sqrt(r2));vec3 V=normalize(uCam-vP);float F=1.-pow(1.-saturate(V.y),4.);vec3 c=vC.rgb*uWetM*h/pow(r2+h*h+.05,1.5)*w*.32*F;if(max(c.r,c.g)<2e-5)discard;oCol=vec4(c,0.);oNrm=vec4(0.);oVel=vec4(0.);}`;
/* ---- smoke ---- soft round puffs, each lit from the fire it came from: bright where it is close, its lumps shaded away from the light */
const SMV=()=>LITV()+K.GL_SKY+AIRL+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;layout(location=2) in vec4 iC;layout(location=3) in vec4 iD;uniform vec3 uRt;uniform vec3 uUp;out vec2 vQ;out vec3 vR;out vec3 vL;out vec4 vC;out vec3 vA;out vec3 vS;out float vZ;out float vY;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 p=iA.xyz,w=p+(uRt*q.x+uUp*q.y)*iA.w,V=normalize(uCam-p),d=iC.xyz-p;vL=vec3(dot(d,uRt),dot(d,uUp),dot(d,V));vR=vec3(q*iA.w,iA.w);vQ=q;vC=iD;vA=airLight(p,V,.055,.30)+airSky()*.35;vS=iB.xyz;vec4 c=uVP*vec4(w,1.);vZ=c.w;vC.a=iB.w*smoothstep(iA.w*.35,iA.w*1.3+.15,length(uCam-p));vY=w.y-iC.w;gl_Position=c;if(dot(uCam-p,uCam-p)<.01)gl_Position=vec4(2.,2.,2.,1.);}`;
const SOFTZ=`uniform highp sampler2D uDepth;uniform vec2 uOut;uniform float uIn;float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}float softz(float vz,float r){return uIn>.5?1.:saturate((linz(texture(uDepth,gl_FragCoord.xy/uOut).r)-vz)/r);}
`;
const SMF=()=>L.FRAME+SOFTZ+`in vec2 vQ;in vec3 vR;in vec3 vL;in vec4 vC;in vec3 vA;in vec3 vS;in float vZ;in float vY;out vec4 o;uniform sampler2D uNz;
void main(){float r=length(vQ);if(r>1.)discard;float cs=cos(vS.x*6.28),sn=sin(vS.x*6.28),sz=vR.z;mat2 M=mat2(cs,sn,-sn,cs);float fr=mix(.42,.20,smoothstep(.1,1.,sz));vec2 b=M*(vR.xy)*fr/ .35*.35/max(sz,.12)*mix(.45,1.,smoothstep(.05,.8,sz))+vS.yz*vec2(7.3,3.1);
  vec4 a=texture(uNz,b),e=texture(uNz,b*2.3+.37);float n=a.r*.50+a.b*.22+e.b*.16+e.g*.12;
  /* the side of a lump that faces the fire is the bright one */
  vec2 l=M*normalize(vL.xy+1e-4)*.045;float m=texture(uNz,b+l).r*.6+texture(uNz,(b+l*.6)*2.3+.37).b*.3+.05,sh=clamp(1.+(n-m)*6.5,.16,2.3);
  float body=1.-r*r,den=smoothstep(.30,.86,n+.62*body-.22)*body;float al=vC.a*den*softz(vZ,sz*.55+.03)*smoothstep(-.02,.10,vY);if(al<.0025)discard;
  float bulge=sqrt(max(1.-r*r,0.))*sz*.7;vec3 d=vec3(vL.xy-vR.xy,vL.z-bulge);float d2=dot(d,d),D=sqrt(d2);vec3 fire=vC.rgb*(exp(-D*.60)/(d2+.045)+.11/(1.+d2*.30))*mix(1.,sh,smoothstep(.03,.25,D))*(.55+.45*smoothstep(-.6,.5,vL.z/max(length(vL),.02)));
  /* deep inside it is all light, and far from the fire only the sky's */
  vec3 c=fire*.026+vA*(.55+.45*sh);float mx=max(c.r,max(c.g,c.b));c*=1./(1.+mx/3.5);o=vec4(c*al,al);}`;
/* ---- sparks ---- drops of burning slag, drawn as long as they fly while the shutter is open */
const SPV2=()=>L.FRAME+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;layout(location=2) in vec4 iC;uniform vec3 uVcam;uniform float uDt;uniform vec2 uPix;out vec2 vQ;out vec3 vC;out float vZ;
void main(){int v=gl_VertexID;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 p=iA.xyz,rel=(iB.xyz-uVcam)*uDt*.5;vec4 a=uVP*vec4(p-rel,1.),b=uVP*vec4(p+rel,1.),c=uVP*vec4(p,1.);if(a.w<.12||b.w<.12){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec2 A=a.xy/a.w*uPix*.5,B=b.xy/b.w*uPix*.5,d=B-A;float l=length(d);vec2 t=l>.01?d/l:vec2(0.,1.),n=vec2(-t.y,t.x);float w=iA.w*abs(uProj[1][1])*uPix.y*.5/c.w,R=max(w,.75);l=min(l,uPix.x*.08);
  vC=iC.rgb*min(1.,w*w/(R*R))*min(1.,pow(2.*R/(2.*R+l),.8))*smoothstep(.15,.5,c.w);vZ=c.w;vec2 C=c.xy/c.w*uPix*.5+n*q.x*(R+.7)+t*q.y*(l*.5+R+.7);vQ=q;gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);}`;
const SPF2=()=>L.FRAME+SOFTZ+`in vec2 vQ;in vec3 vC;in float vZ;out vec4 o;void main(){float x=1.-vQ.x*vQ.x,y=1.-vQ.y*vQ.y;float a=x*x*y*softz(vZ,.05);if(a<.004)discard;o=vec4(vC*a,0.);}`;
const LAY=`in vec2 vT;out vec4 o;uniform sampler2D uSrc;uniform vec2 uPx2;void main(){vec2 p=uPx2*.5;o=(textureLod(uSrc,vT+p,0.)+textureLod(uSrc,vT-p,0.)+textureLod(uSrc,vT+vec2(p.x,-p.y),0.)+textureLod(uSrc,vT+vec2(-p.x,p.y),0.))*.25;if(o.a<.0012&&max(o.r,max(o.g,o.b))<.0002)discard;}`;
const FSQ=`out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}`;
/* what the draught of the trucks does to something light that has hung at (x,y,z) for the last a seconds */
const draught=(WK,x,y,z,a,k)=>{let X=0,Y=0,Z=0;for(const w of WK){if(w.t>a+.02)continue;const dx=x-w.x,dz=z-w.z,d2=dx*dx+dz*dz;if(d2>30)continue;const I=Math.exp(-d2/5.5-y*y*.10)*w.dt*k*2.3,m=(1-Math.exp(-1.9*w.t))/1.9,d=Math.sqrt(d2)+.25,v=Math.min(w.v,34);
    X+=(w.vx*.55+dx/d*v*.30)*I*m;Z+=(w.vz*.55+dz/d*v*.30)*I*m;Y+=v*.17*I*m;}const l=hyp(X,Y,Z),e=l>1e-4?7*Math.tanh(l/7)/l:0;return [X*e,Y*e,Z*e];};
const fireReady=(R,S,see)=>{W.fmN=W.plN=W.smN=W.spN=0;if(!Q.fire.length)return;const s=K.s,WK=wakes(s,4.2,48),[wx,wz]=windDir(),fm=[],pl=[],sm=[],sp=[],X0=RO[0],Y0=RO[1],Z0=RO[2],eye=[R.U.uCam[0]+X0,R.U.uCam[1]+Y0,R.U.uCam[2]+Z0];
  for(const f of Q.fire){const {tip:t,dir:d,k,col}=f,D=see.far(t[0]-X0,t[1]-Y0,t[2]-Z0),fl=f.fl??flutter(s,f.d),e=k*fl;if(D>1500)continue;const seen=see.sees(t[0]-X0,t[1]-Y0,t[2]-Z0,1.2)||see.sees(t[0]-X0,2*f.lev-t[1]-Y0,t[2]-Z0,1.2);
    if(k>.002&&seen){if(f.type===0)fm.push([t[0]+d[0]*.004-X0,t[1]+d[1]*.004-Y0,t[2]+d[2]*.004-Z0,.42, d[0],d[1],d[2],0, ...col.map(v=>v*e),hsh(f.d,5), 0,0,0,0]);
      else{const g=gustAt(t[0],t[2],s)*f.wind,b=.12+.75*g;for(let i=0;i<2;i++)fm.push([t[0]-X0+(i-.5)*.02,t[1]-.02-Y0,t[2]-Z0+(i-.5)*.02,.46*(i?.82:1)*(.8+.2*k), wx*b,0,wz*b,0, ...col.map(v=>v*e*(i?.75:.8)),hsh(f.d,5+i), 1,0,0,0]);}
      if((f.w??0)<.995&&f.lamp>0)pl.push([t[0]-X0,f.lev+.012-Y0,t[2]-Z0,Math.max(.15,t[1]-f.lev), ...col.map(v=>v*e*(f.type?7.5:15)*(1-(f.w??0))*f.lamp),0]);
      if(f.star>0){const m=e*f.star;K.glares.push({p:[t[0]+d[0]*.03,t[1]+d[1]*.03+(f.type?.18:0),t[2]+d[2]*.03],L:col.map(v=>v*m*(f.type?16:110)),r:f.type?.09:.035});}}
    /* smoke. Numbered puffs, all of one size of family: far off only every other, every fourth ... is there, and stands for its neighbours */
    if(f.smoke>.01&&D<420){const RATE=f.type?18:15,LF=f.type?2.6:4.6,det=cl(Math.pow(16/Math.max(D,.1),.8),.10,1),n0=Math.ceil((Math.max(s-LF,f.s0))*RATE),nB=Math.floor(Math.min(s,f.s1)*RATE);
      for(let n=n0;n<=nB;n++){const nm=((n%4096)+4096)%4096,when=evenly(nm+1),on=1-ss(det*.8,det,when*.98);if(on<=.01)continue;const a=s-n/RATE;if(a<=0||a>=LF)continue;const r=i=>hsh(nm*13+f.d,300+i),u=a/LF,G1=gustAt(t[0],t[2],s-a*.5)*f.wind,G0=gustAt(t[0],t[2],s-a)*f.wind,V=.35+2.1*(.55*G1+.45*G0),go=a-(1-Math.exp(-1.7*a))/1.7*.75;
          const rise=(f.type?.85:.62)*(1-Math.exp(-1.5*a))/1.5+.16*a*(1-.45*G1),jet=(1-Math.exp(-5*a))/5*(f.type?.3:1.25),cu=ss(0,1.1,a)*(.10+.17*a),ph=s*.9;
          let x=t[0]+d[0]*(.05+jet)+wx*V*go+cu*(n1(n*.21+7,f.d+1)*2-1)+cu*.5*(n1(n*.63+a*.8,f.d+2)*2-1)-wz*.10*a*(r(1)*2-1),z=t[2]+d[2]*(.05+jet)+wz*V*go+cu*(n1(n*.21+7,f.d+3)*2-1)+cu*.5*(n1(n*.63+a*.8,f.d+4)*2-1)+wx*.10*a*(r(1)*2-1),y=t[1]+d[1]*(.05+jet)+rise+cu*.55*(n1(n*.27+a*.5,f.d+5)*2-1)+(f.type?.30:0);
          const g=WK.length?draught(WK,x,y-f.lev,z,a,1):[0,0,0];x+=g[0];y+=g[1];z+=g[2];const torn=hyp(...g),sz=((f.type?.06:.045)+(f.type?.18:.215)*Math.pow(a,.82)*(.8+.45*r(2))+.10*torn)*Math.pow(1/Math.max(det,.12),.32);if(!see.sees(x-X0,y-Y0,z-Z0,sz)&&!see.sees(x-X0,2*f.lev-y-Y0,z-Z0,sz))continue;
          const al=.86*f.smoke*cl(a*9)*Math.pow(1-u,1.35)/(1+Math.pow(sz/.44,1.4))*on*(.72+.5*n1(n*.33,f.d+6))/(1+.35*torn);if(al<.004)continue;
          const kk=cl(k)*fl;sm.push([x-X0,Math.max(y,f.lev+.05)-Y0,z-Z0,sz, r(3)+(r(4)-.5)*.22*a,r(5),r(6)+a*.02,Math.min(al,.85), t[0]+d[0]*.05-X0,t[1]+d[1]*.05+(f.type?.18:0)-Y0,t[2]+d[2]*.05-Z0,f.lev-Y0, ...col.map(v=>v*kk*(f.type?7.5:15)),0]);}}
    /* sparks */
    if(f.sparks>.01&&k>.01&&D<130&&seen){const RATE=(f.type?40:420)*f.sparks,det=D<16?1:D<45?.5:.25,st=Math.round(1/det),n0=Math.ceil(Math.max(s-1.25,f.s0)*RATE),nB=Math.floor(Math.min(s,f.s1)*RATE);
      for(let n=n0+((st-n0%st)%st);n<=nB;n+=st){const nm=((n%65536)+65536)%65536,r=i=>hsh(nm*7+f.d,400+i);if(n1(n*.017,f.d+11)<.22+.45*r(9)&&r(8)>.15)continue;const a=s-n/RATE,drip=r(0)<.45&&!f.type,life=drip?1.2:.22+.55*r(1);if(a<=0||a>life)continue;const an=r(2)*TA,up=r(3),v0=drip?.10+.35*up:.6+3.1*up*up,sq=drip?.9:.75,c0=Math.sqrt(1-up*up*.6),vx=(d[0]*.8+cos(an)*sq)*v0+wx*.3,vy=(drip?.25:f.type?1.5+1.2*up:d[1]*.9+.5*(r(4)-.4))*v0+(drip?.05:0),vz=(d[2]*.8+sin(an)*sq)*v0+wz*.3,kd=drip?.5:f.type?1.4:2.2,gg=f.type?-1.2:9.81,E=Math.exp(-kd*a),F=(1-E)/kd;
          const x=t[0]+d[0]*.01+vx*F,y=t[1]+d[1]*.01+(vy+gg/kd)*F-gg/kd*a,z=t[2]+d[2]*.01+vz*F;if(y<f.lev)continue;const u=a/life,h=drip?Math.exp(-a*1.7):Math.pow(1-u,1.2),b=(drip?60:80)*h*ss(0,.035,y-f.lev)*(f.type?.5:1)*e,cc=drip?mix(col,[1,.42,.12],.45):mix(col,[1,.62,.30],.55*(1-u));
          sp.push([x-X0,y-Y0,z-Z0,(drip?.0021+.0022*r(5):.0009+.0012*r(5))*Math.sqrt(st), vx*E,(vy+gg/kd)*E-gg/kd,vz*E,0, cc[0]*b,cc[1]*b*(.35+.65*h),cc[2]*b*(.2+.8*h),0]);}}}
  /* the farthest first */
  const [ex,ey,ez]=R.U.uCam;for(const q of sm)q[19]=0;sm.sort((a,b)=>(hyp(b[0]-ex,b[1]-ey,b[2]-ez)-hyp(a[0]-ex,a[1]-ey,a[2]-ez)));
  const put=(k,per,L4)=>{const m=W.m[k]||(W.m[k]=copies([],null,per));if(L4.length)m.put(Float32Array.from(L4.flat()),L4.length);return L4.length;};W.fmN=put('flames',[4,4,4,4],fm);W.plN=put('pools',[4,4],pl);W.smN=put('smoke',[4,4,4,4],sm.map(q=>q.slice(0,16)));W.spN=put('sparks',[4,4,4],sp);W.smL=sm;
  const h=K.shot?K.speedAt(K.shot,K.T)/30:1/30;W.dt=h*(K.shutter??.5);W.vc=W.pe&&!S.cut&&K.T>W.pT&&K.T-W.pT<.05&&h>1e-6?[0,1,2].map(i=>(eye[i]-W.pe[i])/h):[0,0,0];if(W.pT!==K.T){W.pe=eye;W.pT=K.T;}};
const sprites=(k,n)=>{const m=W.m[k];m.from(0);gl.drawArraysInstanced(gl.TRIANGLES,0,6,n);gl.bindVertexArray(null);};
/* with the solid things: flames and painted pools (all three layers of the picture are written) */
const flameDraw=(U,how)=>{if(!(W.fmN+W.plN))return;gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);const px=2/(abs(U.uProj[5])*U.uRes[1]);
  if(W.plN&&how==='main'){const P=prog('pool',PLV(),PLF());G.use(P);G.set(P,U);G.uni(P,'uWetM',MUD().wet);sprites('pools',W.plN);}
  if(W.fmN){const P=prog('flame',FMV(),FMF());G.use(P);G.set(P,U);G.uni(P,'uPx',px*(how==='mirror'?1.6:1));G.uni(P,'uS',K.s%600);G.uni(P,'uFl',[1,0,0,0]);G.tex(P,{uNz:noiseTex()});sprites('flames',W.fmN);}};
/* over the finished picture (or in the mirror's): smoke at half the size, sparks at full */
const smokeDraw=(U,fb,mir)=>{if(!(W.smN+W.spN))return;const VP=mir?U.uVP:U.uVPnj,w=fb.w,h=fb.h,B=R.camBasis,st=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.CULL_FACE);gl.depthMask(false);if(mir)gl.enable(gl.DEPTH_TEST);else gl.disable(gl.DEPTH_TEST);};
  if(W.smN){const [xl,nx]=otherLamps(R.U),go=(ww,hh)=>{st();const P=prog('smoke',SMV(),SMF());G.use(P);G.set(P,U);G.uni(P,'uVP',VP);G.uni(P,'uIn',mir?1:0);G.uni(P,'uOut',[ww,hh]);G.uni(P,'uRt',B.r);G.uni(P,'uUp',mir?[B.up[0],B.up[1],B.up[2]]:B.up);G.uni(P,'uXL',xl);G.uni(P,'uNX',nx);G.tex(P,mir?{uNz:noiseTex(),uSkyTex:K.skyTex}:{uNz:noiseTex(),uDepth:R.dT,uSkyTex:K.skyTex});sprites('smoke',W.smN);};
    if(mir)go(w,h);else half(U,fb,W.smL,VP,go);}
  if(W.spN){st();gl.blendFunc(gl.ONE,gl.ONE);const P=prog('sparks',SPV2(),SPF2());G.use(P);G.set(P,U);G.uni(P,'uVP',VP);G.uni(P,'uIn',mir?1:0);G.uni(P,'uOut',[w,h]);G.uni(P,'uPix',[w,h]);G.uni(P,'uDt',W.dt);G.uni(P,'uVcam',mir?[W.vc[0],-W.vc[1],W.vc[2]]:W.vc);if(!mir)G.tex(P,{uDepth:R.dT});sprites('sparks',W.spN);}
  gl.depthMask(true);};
/* a soft thing is painted at half the size, only where it is, and laid over */
const half=(U,fb,L4,VP,go)=>{const w=fb.w,h=fb.h,hw=w>>1,hh=h>>1;if(!W.hT||W.hT.w!==hw||W.hT.h!==hh){if(W.hT){G.del(W.hT);G.delTarget(W.hF);}W.hT=G.texture(hw,hh,'rgba16f');W.hF=G.target([W.hT]);}
  let x0=1,x1=-1,y0=1,y1=-1;for(const q of L4){const c=[0,1,2,3].map(r=>VP[r]*q[0]+VP[4+r]*q[1]+VP[8+r]*q[2]+VP[12+r]),z=q[3];if(c[3]<z){if(c[3]>-z){x0=y0=-1;x1=y1=1;}continue;}const e=z*1.25*abs(U.uProj[5])/c[3],f=e*h/w;x0=Math.min(x0,c[0]/c[3]-f);x1=Math.max(x1,c[0]/c[3]+f);y0=Math.min(y0,c[1]/c[3]-e);y1=Math.max(y1,c[1]/c[3]+e);}
  const c=(v,n)=>cl(Math.round((v*.5+.5)*n),0,n),a=[c(x0,hw),c(y0,hh),c(x1,hw),c(y1,hh)];if(!(a[2]>a[0]&&a[3]>a[1]))return;G.bind(W.hF);gl.disable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.SCISSOR_TEST);gl.scissor(a[0],a[1],a[2]-a[0],a[3]-a[1]);go(hw,hh);
  G.bind(fb);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.DEPTH_TEST);gl.enable(gl.SCISSOR_TEST);gl.scissor(a[0]*2,a[1]*2,(a[2]-a[0])*2,(a[3]-a[1])*2);const P=prog('lay',FSQ,LAY);G.use(P);G.tex(P,{uSrc:W.hT});G.uni(P,'uPx2',[1/hw,1/hh]);G.fullscreen();gl.disable(gl.SCISSOR_TEST);};

/* ---------- MIST OVER THE WATER ----------
   Five level sheets, one over the other, each a picture of drawn-out wisps that lies still over the ground and creeps with the wind. A line of sight that
   grazes them goes a long way through each, one that looks down hardly any: so it lies like real ground mist, thick towards the horizon, thin at one's feet */
const FGF=()=>LITV()+K.GL_SKY+AIRL.replace(/uXL\[12\]/,'uXL[33]')+SOFTZ+`in vec2 vT;out vec4 o;uniform sampler2D uNz;uniform vec4 uFA;float lum3(vec3 c){return dot(c,vec3(.21,.72,.07));}uniform vec4 uFB;uniform vec4 uBx;uniform vec4 uOw;uniform vec4 uWd;uniform vec4 uWk[14];uniform int uNW;uniform vec2 uPxA;
void main(){vec4 a=uInvVP*vec4(vT*2.-1.,1.,1.);vec3 D=normalize(a.xyz/a.w-uCam);float zf=dot(D,-vec3(uView[0][2],uView[1][2],uView[2][2])),dz=textureLod(uDepth,vT,0.).r,sc=dz>=1.?1e5:linz(dz)/max(zf,.05);vec3 C=vec3(0.),HZ=uSkyOn>.5?mix(airSky(),skyDome(normalize(vec3(D.x,.10,D.z)),5.),.75):airSky();float T=1.;const int N=5;
  /* from the nearest sheet to the farthest */
  for(int i=0;i<N;i++){int j=D.y<0.?N-1-i:i;float f=(float(j)+.5)/float(N),y=uFA.x+uFA.y*f*(.75+.5*f),t=(y-uCam.y)/(abs(D.y)<1e-5?1e-5:D.y);if(t<=0.||t>uFA.w)continue;vec3 X=uCam+D*t;float s=smoothstep(.4,3.,t)*saturate((sc-t)/(.5+.02*t));if(s<=0.)continue;
    vec2 e=X.xz-uBx.xy,g=X.xz+uOw.xy;float in1=uBx.w<0.?1.-smoothstep(.55,1.,length(e)/uBx.z):(1.-smoothstep(.62,1.,abs(e.x)/uBx.z))*(1.-smoothstep(.62,1.,abs(e.y)/uBx.w));if(in1<=0.)continue;
    vec2 w=vec2(dot(g,uWd.xy),dot(g,vec2(-uWd.y,uWd.x)));w.x-=uFB.x*(.7+.6*f);float fp=t*uPxA.x/max(sqrt(abs(D.y)),.05),l1=log2(max(fp*256./72.,1.)),l2=log2(max(fp*256./21.,1.));
    vec2 p=w/vec2(72.,30.)+vec2(f*.37+uFB.z,f*.71);float n=textureLod(uNz,p,l1).r,m=textureLod(uNz,w/vec2(21.,8.)+vec2(n*.35+f*1.3,f*.9+uFB.x*.004),l2).g;
    float th=uFB.y-.10+.26*f,d=smoothstep(th-.15,th+.22,n*.62+m*.38)*(1.45-1.2*f)*in1*smoothstep(.02,.30,abs(y-uCam.y));
    for(int k=0;k<uNW;k++){vec2 q=X.xz-uWk[k].xy;d*=1.-uWk[k].w*exp(-dot(q,q)*uWk[k].z);}
    if(d<.004)continue;float A=(1.-exp(-uFA.z*d*uFA.y/float(N)/max(abs(D.y),.012)))*s*(1.-smoothstep(uFA.w*.6,uFA.w,t));vec3 c=airLight(X,-D,.020,.10)*(.7+.6*m)+HZ*.62;float mx=max(c.r,max(c.g,c.b));c/=1.+mx/(.35+12.*lum3(uSkyHor));C+=T*A*c;T*=1.-A;if(T<.03)break;}
  float al=1.-T;if(al<.002)discard;o=vec4(C,al);}`;
/* o: see the list at the top */
K.fogbank=(o={})=>{fresh();if(off())return;Q.fog.push(o);};
const fogDraw=(U,fb)=>{for(const o of Q.fog.slice(0,3)){const s=o.clock??K.s,h=o.h??.9,k=o.k??1;if(k<=.002)continue;let bx;if(o.box){const [a,b,c,d]=o.box;bx=[(a+b)/2-RO[0],(c+d)/2-RO[2],abs(b-a)/2,abs(d-c)/2];}else{const p=o.p||[U.uCam[0]+RO[0],U.uCam[2]+RO[2]];bx=[p[0]-RO[0],p[1]-RO[2],o.r??120,-1];}
    const y0=(o.y??lev(bx[0]+RO[0],bx[1]+RO[2]))-RO[1]+.03,cam=U.uCam,[a,b]=windDir(),w=fb.w,ht=fb.h,hw=w>>1,hh=ht>>1;
    /* above the horizon there is none of it, if the lens is over it */
    let y1=1;if(cam[1]>y0+h*1.3){y1=-1;for(const x of [-1,1]){const at=v=>{const M=U.uInvVP,q=[0,1,2,3].map(r=>M[r]*x+M[4+r]*v+M[8+r]+M[12+r]);return q[1]/q[3]-cam[1];},e=at(-1),f=at(1);if(e<0)y1=Math.max(y1,f<0?1:e/(e-f)*2-1);}if(y1<=-1)continue;y1=Math.min(1,y1+.01);}
    if(!W.hT||W.hT.w!==hw||W.hT.h!==hh){if(W.hT){G.del(W.hT);G.delTarget(W.hF);}W.hT=G.texture(hw,hh,'rgba16f');W.hF=G.target([W.hT]);}
    const top=cl(Math.ceil((y1*.5+.5)*hh),1,hh);G.bind(W.hF);gl.disable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,hw,top);gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.depthMask(false);
    /* every lamp there is, fires too, but only the fourteen that a uniform holds of what the trucks have swept clear */
    const D=U.uDyn,n=Math.min(11,U.uNDyn),xl=new Float32Array(132);xl.set(D.subarray(0,n*12));const WK=o.torn===0?[]:wakes(K.s,2.6,9).slice(0,14),wk=new Float32Array(56);WK.forEach((q,i)=>{const r=1.5+1.5*q.t;wk.set([q.x-RO[0],q.z-RO[2],1/(r*r),.85*(o.torn??1)*Math.exp(-q.t*.75)*Math.min(1,q.v/9)],i*4);});
    const P=prog('fog',FSQ,FGF());G.use(P);G.set(P,U);G.uni(P,'uInvVP',U.uInvVP);G.uni(P,'uIn',0);G.uni(P,'uOut',[hw,hh]);G.uni(P,'uFA',[y0,h,.085*k,o.reach??420]);G.uni(P,'uFB',[s*(o.drift??.45),.46-.13*(o.fill??.5),hsh(o.seed??1,811),0]);G.uni(P,'uBx',bx);G.uni(P,'uOw',[((RO[0]%4096)+4096)%4096,((RO[2]%4096)+4096)%4096,0,0]);G.uni(P,'uWd',[a,b,0,0]);G.uni(P,'uWk',wk);G.uni(P,'uNW',WK.length);G.uni(P,'uPxA',[2/(abs(U.uProj[5])*hh),0]);G.uni(P,'uXL',xl);G.uni(P,'uNX',n);G.tex(P,{uNz:noiseTex(),uDepth:R.dT,uSkyTex:K.skyTex});G.fullscreen();
    G.bind(fb);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,w,top*2);const L2=prog('lay',FSQ,LAY);G.use(L2);G.tex(L2,{uSrc:W.hT});G.uni(L2,'uPx2',[1/hw,1/hh]);G.fullscreen();gl.disable(gl.SCISSOR_TEST);}
  gl.depthMask(true);};

/* ---------- the painter's calendar ---------- */
const HOOK={isShore:true,
  prepare(R,S){const k=K.T+'/'+K.s;if(Q.stamp!==k||W.done!==K.done)empty();const see=seer(R.U);palmsReady(R,S,see);reedsReady(R,S,see);banksReady(R,S,see);timberReady(R,S,see);fireReady(R,S,see);},
  shadow(R,Pd,VP){palmsDraw(null,null,'depth',VP);reedsDraw(null,null,'depth',VP);timberDraw(null,null,'depth',VP);G.use(Pd);},
  opaque(R,U,texs){const how=U===R.U?'main':'mirror';palmsDraw(U,texs,how);reedsDraw(U,texs,how);timberDraw(U,texs,how);banksDraw(U,texs,how);},
  glass(R,U){const how=U===R.U?'main':'mirror';flameDraw(U,how);if(how==='mirror'&&K.SALT&&W.smN+W.spN){const T=K.SALT.W;if(!T.mS)T.mS=G.target([T.mT],T.mD);const sc=gl.getParameter(gl.SCISSOR_BOX);G.bind(T.mS);gl.enable(gl.SCISSOR_TEST);gl.scissor(...sc);smokeDraw(U,T.mS,true);G.bind(T.mF);gl.enable(gl.SCISSOR_TEST);gl.scissor(...sc);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.DEPTH_TEST);}},
  particles(R,U){if(!(W.smN+W.spN+Q.fog.length))return;if(Q.fog.length)fogDraw(U,R.mbFB);smokeDraw(U,R.mbFB,false);gl.disable(gl.SCISSOR_TEST);gl.enable(gl.BLEND);gl.disable(gl.DEPTH_TEST);},
  probe(R,U,texs){palmsDraw(U,texs,'probe');timberDraw(U,texs,'probe');gl.enable(gl.CULL_FACE);}};
/* before the water, which then need not be worked out behind what stands in it */
R.extra=R.extra.filter(h=>!h.isShore);{const i=R.extra.findIndex(h=>h.isSalt);R.extra.splice(i<0?R.extra.length:i,0,HOOK);}
return 'the shore is planted';
})()
