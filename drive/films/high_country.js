/* on apesanteur
   HIGH COUNTRY, the film that goes with the game Hollow Creek. Music: "Harp and Flute", 192.8 s, 82 beats a minute.
   A clean truck sees a chip of white in the dark, and a small warm light beside it. It drives all day to get there. The
   film keeps coming back to the same picture: the whole truck, always the same size and place, a little muddier.
   Every harp string in the quiet parts drops one ring on still water. No jumps, no hits: light, water, slow lenses. */
(()=>{
const {ss,cl,mix,s5,PLUCKS}=K,sin=Math.sin,cos=Math.cos,PI=Math.PI,L=[],BAR=60/82*4,t=(k,b=0)=>2.934+(k+b/4)*BAR;
const SAND={paint:'#bca081',rim:'#7a5a34',clad:'#3a3630',liv:0},RUST={paint:'#7a2a12',rim:'#141416',clad:'#141312',liv:0};K.PAINT=[SAND,RUST,SAND,SAND,SAND];
/* s is seconds from the middle of the shot */
const shot=(id,a,b,o)=>L.push(Object.assign({id,a,b,key:(a+b)/2,h:(b-a)/2},o,o.harp?{rings:K=>K.harp(K.PLUCKS,typeof o.harp==='function'?o.harp(K):o.harp,Object.assign({from:a-5,to:b},o.harpOpt))}:{}));
const go=(x,z,yaw,v,b=0)=>({path:s=>[x+cos(yaw)*v*s+b*s*s,z-sin(yaw)*v*s],spin:0}),park=(x,z,yaw,o)=>Object.assign({path:()=>[x,z],face:yaw,spin:0},o);
const view=(e,yaw,pitch)=>({eye:e,at:[e[0]+100*cos(yaw),e[1]+100*Math.tan(pitch),e[2]-100*sin(yaw)]});
/* mud: [how much, how wet, red clay + or black peat -, pale sand], tyres, water on the tyres */
const MUD=[[[0,0,0,0],0,0],[[.26,.45,-.15,.2],.35,.5],[[.55,.9,-1,0],.9,.9],[[.74,.45,-.5,.05],.97,.45],[[.80,.75,.85,0],1,.7],[[.93,.9,.35,0],1,.95],[[1,.08,.6,.15],1,.05]];
/* THE PORTRAIT. 24 m away, a long lens, a little from the front, on its right-hand side; it slides 4 cm a second */
const portrait=(id,a,b,x,z,yaw,o)=>shot(id,a,b,Object.assign({trucks:()=>[park(x,z,yaw)],cam:(K,T,s)=>{const w=yaw-1.0821,g=K.gy(x,z)+(o.lift||0),m=.04*s;return {eye:[x+24*cos(w)+m*cos(yaw),g+1.5,z-24*sin(w)-m*sin(yaw)],at:[x+m*cos(yaw),g+.92,z-m*sin(yaw)],fov:.24,free:true};},slow:{n:12,lens:.02,on:0},near:.5},o,o.harp?{harp:K=>{const w=yaw-1.0821,g=K.gy(x,z);return {eye:[x+24*cos(w),g+1.5,z-24*sin(w)],at:[x,g+.92,z],fov:.24,far:21,not:[[x,z,3.4]]};}}:{}));
/* a tiny warm lamp far away: the friend. Too small for a real lamp to show, so it is painted: a point and its halo, m metres wide */
const friend=(p,k,m=12)=>{const C=K.C;if(!C)return;const d=[p[0]-C.eye[0],0,p[2]-C.eye[2]],l=Math.hypot(d[0],d[2]),x=-d[2]/l,z=d[0]/l,E=[1,.60,.25];K.rib.clear();if(k<=0)return;
  for(const [n,w,q] of [['f1',m,1],['f2',m*2.2,.16],['f3',m*5,.022]])for(let i=-4;i<=4;i++){const e=i/8*w*.98;K.ribbon(n,[p[0]+x*e,p[1],p[2]+z*e],{col:E,w,k:k*q,gap:.1,life:1e9,core:n==='f1'?.5:-1,fade:c=>Math.pow(Math.max(0,1-Math.pow(Math.hypot(c[0]-p[0],c[2]-p[2])/(w/2),2)),1.6)});}};
const SEA={fogDen:.0095,fogFall:.012},look=(like,yaw,h,o)=>Object.assign({like,sunDir:[yaw,h]},o);

/* ---------- blue: before dawn. Harp alone ---------- */
shot('hush',0,t(3),{look:look('hc_blue',2.6,.35,{fogDen:.006,LOOK:{hl:.12,con:1.02}}),dirt:MUD[0],calm:.9,harp:{eye:[204,-2.7,96],at:[224,-2.7,168],fov:.84,far:26},harpOpt:{k:1.25},
  trucks:()=>[go(231,168.5,.2,1.6)],cam:(K,T,s)=>Object.assign(view([204+.12*s,-2.7,96],-1.30-.004*s,.02),{fov:.84}),slow:{n:10}});
shot('answer',t(3),t(5),{look:look('hc_night',-2.35,.36,{fogDen:.0026,fogFall:.010}),dirt:MUD[0],trucks:()=>[park(264.4,1092,-.85)],
  each:(K,s)=>friend([2766,K.gy(2766,5000)+30,5000],20*ss(-2.4,-.6,s)*(.85+.15*sin(s*1.3))),
  cam:(K,T,s)=>{const u=ss(-5,5,s),g=K.gy(286,1000)+7+3*u;return {eye:[286,g,1000],at:[309.8,g+10,1097.1],fov:.66};},slow:{n:10},fade:2.9});
/* ---------- rose: first light ---------- */
portrait('clean',t(5),t(7),6.3,624.6,.387,{look:look('hc_rose',-.6,.09),dirt:MUD[0]});
shot('rose',t(7),t(10),{look:look('hc_rose',.24,.12,{cloud:.26,fogDen:.0014,skyHor:[.92,.52,.60],skyZen:[.15,.18,.44],sunCol:[7.0,3.6,2.9],key:.31}),dirt:MUD[1],calm:.8,trucks:()=>[go(326,-190,-1.4,1.6)],cam:(K,T,s)=>Object.assign(view([300,-2.75+.02*s,-196+.14*s],.05-.003*s,.012),{fov:.50}),slow:{n:10}});
/* a truer mirror, only for shots that say mirror:1. The game's water knows only what the picture shows: a ray that slips up into a wheel arch came
   out as sky (now it is dark in there), and far mountains and flying spray were missing (now they are read from the picture itself) */
{const G=R.G,use=K.use0=K.use0||G.use,own=new Map(),swap=(s,a,b)=>{if(s.split(a).length!==2)throw Error('the mirror has changed: '+a);return s.replace(a,()=>b);};
const truer=P=>{let Q=own.get(P);if(Q===undefined){Q=null;try{let s=P.srcF;s=swap(s,'float t=.12+.25*ign(','float shut=0.;float t=.12+.25*ign(');
  s=swap(s,'if(any(lessThan(s,vec2(0)))||any(greaterThan(s,vec2(1))))break;','if(s.y<0.||s.y>1.||s.x<-.06||s.x>1.06)break;s.x=clamp(s.x,.001,.999);');
  s=swap(s,'vec2 e=smoothstep(vec2(0.),vec2(.002,.08),puv)*smoothstep(vec2(1.),vec2(.998,.92),puv);','vec2 e=vec2(smoothstep(-.06,-.01,puv.x)*smoothstep(1.06,1.01,puv.x),smoothstep(0.,.08,puv.y)*smoothstep(1.,.92,puv.y));puv.x=clamp(puv.x,.001,.999);');
  s=swap(s,'dt=max(.2,t*(','if(rz>sz+th&&rz-sz<2.6&&sz<16.&&X.y-P.y>.05){shut=1.;break;}dt=max(.2,t*(');
  s=swap(s,'vec3 col=env;',`if(shut>0.)env=uAmbUp*.045+uAmbDn*.03;
  else if(huv.x<0.&&uHasPrev>0.&&R.y>0.){vec4 q=uVP*vec4(P+R*3000.,1.),z=uPrevVP*vec4(P+R*3000.,1.);if(q.w>0.){vec2 w=z.xy/z.w*.5+.5;float e=smoothstep(0.,.03,w.y)*smoothstep(1.,.86,w.y)*smoothstep(-.06,-.01,w.x)*smoothstep(1.06,1.01,w.x);w.x=clamp(w.x,.001,.999);
    float k=e*smoothstep(25.,45.,linz(texture(uDepth,q.xy/q.w*.5+.5).r))*(1.-smoothstep(.25,.45,rough))*.75;
    if(k>0.)env=mix(env,textureLod(uPrev,w,clamp(log2(max(a*uProj[1][1]*uRes.y*.4/uResScale,1.)),0.,uPrevLod)).rgb,k);}}
  vec3 col=env;`);
  Q=G.program(P.name+'_true',P.srcV,s,P.defs);Q.own=true;G.finish(Q);}catch(e){console.error(String(e).slice(0,300));}own.set(P,Q);}return Q;};
G.use=P=>{const r=use(P);if(!K.shot||!K.shot.mirror||!P.name.startsWith('ssr'))return r;const Q=truer(P);return Q?(K.fast0?K.fast0.use:use)(Q):r;};
/* and the flying spray, upside down: every drop a second time, where its mirror image lies on the water; not where the truck itself stands in between */
const draw=K.hcsDraw0=K.hcsDraw0||hcsDraw;hcsDraw=()=>{let m=draw();if(!m||!K.shot||!K.shot.mirror||!K.C)return m;const B=HCS.B,E=K.C.eye,t=K.car(0),v=t.v,U=Math.hypot(v[0],v[2])||1,fx=v[0]/U,fz=v[2]/U,wl=K.water(t.p[0],t.p[2]),near=(E[2]-t.p[2])*fx-(E[0]-t.p[0])*fz<0?-1:1,n=m;
  for(let i=0;i<n&&m<HCS.N;i++){const q=i*12,x=B[q]+RO[0],h=B[q+1]+RO[1]-wl,z=B[q+2]+RO[2],a=(x-t.p[0])*fx+(z-t.p[2])*fz,b=((z-t.p[2])*fx-(x-t.p[0])*fz)*near;if(h<.02||E[1]<wl+.05||b<.8&&a>-2.3&&a<2.6)continue;
    const k=(E[1]-wl)/(E[1]-wl+h)*.95,o=m++*12;for(let j=3;j<12;j++)B[o+j]=B[q+j];B[o]=E[0]+(x-E[0])*k-RO[0];B[o+1]=E[1]+(wl-h-E[1])*k-RO[1];B[o+2]=E[2]+(z-E[2])*k-RO[2];B[o+3]=PI-B[q+3];B[o+4]*=k;B[o+11]*=.5;}
  HCS.nd=m;return m;};}
/* crests: where the wave a truck pushes stands high, it breaks into foam (k: how much) and is worn down to about top metres, so the bow is
   water folding over and not a smooth dark mound; nose: how high the water is pushed up along the bumper, in metres; foam: how white it is there */
const crest=(K,k,top,nose=0,foam=.5)=>{const M=MLRP,n=M.n,d=K.s-(M.film??K.s);M.film=K.s;if(!M.on||d<=0||d>.3)return;const w=1-Math.exp(-9*d),t=K.car(0),U=Math.hypot(t.v[0],t.v[2])||1,fx=t.v[0]/U,fz=t.v[2]/U;
  if(nose>0){const cx=(t.p[0]+fx*2.4-M.ox)/M.dx,cz=(t.p[2]+fz*2.4-M.oz)/M.dx,r=Math.ceil(1.5/M.dx);for(let j=Math.round(cz)-r;j<=cz+r;j++)for(let i=Math.round(cx)-r;i<=cx+r;i++){const q=j*n+i;if(i<2||j<2||i>n-3||j>n-3||!(M.c[q]>0))continue;
    const x=(i-cx)*M.dx,z=(j-cz)*M.dx,a=x*fx+z*fz,b=z*fx-x*fz,e=(a+.42*b*b-.12)/.24,h=nose*Math.exp(-e*e)*(1-ss(.8,1.3,Math.abs(b)));if(h>M.h[q]){M.h[q]+=(h-M.h[q])*(1-Math.exp(-40*d));M.f[q]=Math.max(M.f[q],foam*h/nose);}}mlRpRows(Math.round(cz)-r-2,Math.round(cz)+r+2);}
  for(let j=Math.max(1,M.j0);j<=Math.min(n-2,M.j1);j++)for(let q=j*n+1,e=q+n-2;q<e;q++){const h=M.h[q];if(h<.02)continue;const g=Math.hypot(M.col[q*4],M.col[q*4+1]);M.f[q]=Math.min(.85,M.f[q]+k*d*ss(.02,top,h)*(.35+ss(.05,.4,g)));if(h>top)M.h[q]=h-(h-top)*w;}};
/* close: it wades towards the low lens, and the lens gives way slowly until it stands beside the front wheel; the sun comes out from behind the truck, over the water. drops: the wheels throw clear water, not mud */
const drops=()=>{const P=HCS.P;for(let o=0;o<HCS.n*18;o+=18)if(P[o+11]===6){P[o+11]=5;P[o+12]=3.7;P[o+13]=3.2;P[o+14]=3;P[o+10]=.5;P[o+9]*=1.3;}for(const p of FX)if(p.kind==='mud'||p.kind==='water')p.life=0;};
/* a small warm lamp inside a front wheel arch (side 1 right, -1 left), so the tyre and its red spring can be seen at work */
const inside=(K,k,side=1)=>{const t=K.car(0),v=t.v,U=Math.hypot(v[0],v[2])||1,fx=v[0]/U,fz=v[2]/U,b=1.04*side;K.lamps=[{p:[t.p[0]+fx*1.5-fz*b,t.p[1]+.27,t.p[2]+fz*1.5+fx*b],r:1.5,col:[k,k*.74,k*.62],type:0}];};
const slide=(a,b,h,k)=>(T,s)=>{const u=k*ss(-1.35*h,1.35*h,s)+(1-k)*(s/h+1)/2;return a.map((v,i)=>v+(b[i]-v)*u);};
shot('creek',t(10),t(12),{mirror:1,look:look('hc_rose',.37,.072,{fogDen:.0030,lamps:true,sunCol:[7.4,3.75,2.65],skyHor:[.84,.55,.58],ambUp:[.42,.385,.49],ambDn:[.30,.22,.20],LOOK:{hl:.24,dust:1.6}}),dirt:MUD[1],calm:.3,warp:.6,
  each:(K,s)=>{K.lampK=1-.72*ss(-.4,2.6,s);crest(K,5,.11,.10,.42);drops(K);inside(K,4.2);},trucks:()=>[{path:s=>[58-2.535*s,96.1+1.605*s],spin:.8}],
  cam:K.track(slide([6.6,2.6,-.62],[3.8,3.4,-.6],2.09,.5),slide([.5,-.3,-.12],[.5,0,-.18],2.09,.5),.66,{hand:0,thump:0}),slow:{n:18,shutter:.6,lens:.012,on:0}});
portrait('beads',t(12),t(14),330,-150,-2.3,{look:look('hc_rose',1.5,.10,{fogDen:.0014}),dirt:MUD[1],calm:.8});
shot('lip',t(14),t(16),{look:look('hc_morning',-.17,.20,{cloud:.25,sunCol:[8.6,5.2,2.9],skyHor:[1.04,.78,.60],skyZen:[.08,.21,.50],fogDen:.0007,key:.44}),dirt:MUD[1],calm:.8,trucks:()=>[go(291,144,.6,1.6)],each:(K,s)=>K.birds('b',{path:q=>[262+9*q,9+.25*q,112-3*q],n:11,spread:12,size:1.9}),
  cam:(K,T,s)=>Object.assign(view([197+.10*s,-2.9+.03*s,107+.06*s],-.22,.035),{fov:.48}),slow:{n:10}});
shot('black',t(16),t(18),{look:look('hc_rose',-.98,.10,{fogDen:.0014,cloud:.32,skyHor:[.97,.56,.54],skyZen:[.15,.185,.43],sunCol:[4.6,2.6,1.95],ambUp:[.36,.32,.43],bloom:.04}),dirt:MUD[2],calm:.6,warp:.42,pre:4,clear:[[88,-236,5]],
  /* beside the back wheel as it climbs out of the black pool; the lens goes with it, a hand's width slower. lift is a soft hand: no rocking, and the wheels ride the lumps under water without trembling */
  trucks:()=>[Object.assign(go(86.55,-239.95,-.12,1.25),{spin:1,lift:(s,t)=>{const M=t.M,f=[M[0],M[3],M[6]],w=t.w,a=(150*Math.asin(M[5])-15.9*(w[0]*f[0]+w[1]*f[1]+w[2]*f[2]))/240;for(let i=0;i<3;i++)w[i]+=f[i]*a;for(const h of t.wheels)h.xd*=.15;return -14*(t.v[1]-.1);}})],cam:(K,T,s)=>{const c=cos(-.12),n=sin(-.12),p=(a,r,y)=>[86.55+c*(a+1.19*s)+n*r,y,-239.95-n*(a+1.19*s)+c*r];return {eye:p(-3.2,2.5,1.37),at:p(.4,1.17,1.2),fov:.62};},
  /* water runs off the arch and the sill: threads of small drops [ahead, up, right, how much] that thin out and come again */
  each:(()=>{const D=[[-1.72,0,1.04,.8],[-1.36,.06,1.04,.8],[-1.12,0,1.04,.9],[-.62,-.39,1,1],[-.42,-.39,1,1],[-.2,-.39,1,1],[.05,-.39,1,1],[.35,-.39,1,1],[.7,-.39,1,1]],A=[1.2,.84,.69];
    return (K,s)=>{const q=K.cs,t=K.car(0),M=t.M,a=Math.floor((q.dr??s)*115),b=Math.floor(s*115),W=MLRP,m=W.n,h=W.h,c=W.c,e=W.e,o=s-(q.dr??s),w=Math.min(.03,2*o);q.dr=s;
      /* the game's water is a sheet of points 17 cm apart: take out the ripples only two or three points long, which tremble beside a tyre, and leave the long ones */
      if(W.on&&o>0&&o<.3){for(let k=2*m;k<m*m-2*m;k++){e[k]=0;if(c[k])for(const j of [k-1,k+1,k-m,k+m])if(c[j])e[k]+=h[j]-h[k];}for(let k=2*m;k<m*m-2*m;k++)if(c[k])for(const j of [k-1,k+1,k-m,k+m])if(c[j])h[k]-=w*(e[j]-e[k]);
        /* and the turning wheel sends out one broad, slow ripple after another */
        const X=(t.p[0]-M[0]*1.4+M[6]*.95-W.ox)/W.dx,Z=(t.p[2]-M[2]*1.4+M[8]*.95-W.oz)/W.dx,i=Math.round(X),j=Math.round(Z),g=.038*o*2*PI*1.35*cos(2*PI*1.35*s);for(let v=j-4;v<=j+4;v++)for(let u=i-4;u<=i+4;u++)if(c[v*m+u])h[v*m+u]+=g*Math.exp(-((u-X)**2+(v-Z)**2)/5);mlRpRows(j-6,j+6);}
      for(let n=a+1;n<=b;n++)D.forEach((d,i)=>{const g=x=>{const f=sin((n+x)*12.9898+i*78.233)*43758.5453;return f-Math.floor(f);};if(g(0)>d[3]*(.5+.5*sin(n/115*(3+.17*i)+i*2.4)))return;
      const h=s-n/115,P=[0,1,2].map(j=>t.p[j]+M[j*3]*d[0]+M[j*3+1]*d[1]+M[j*3+2]*d[2]);hcsAdd(P[0],P[1]-.15*h-4.7*h*h,P[2],t.v[0]+(g(.5)-.5)*.05,-.15-9.4*h,t.v[2]+(g(.3)-.5)*.05,.9,.007+.0055*g(.7),0,14,6,A,.03,K.water(P[0],P[2])-.03);});};})(),
  slow:{n:20,shutter:.4,lens:.012,on:(T,s)=>{const d=1.25*s-1.4;return [86.55+cos(-.12)*d+sin(-.12)*.95,1.1,-239.95-sin(-.12)*d+cos(-.12)*.95];}}});
portrait('peat',t(18),t(20),30,-200,-2.26,{look:look('hc_gold',1.35,.15,{fogDen:.0010,skyHor:[1.10,.62,.36],skyGlow:[.5,.22,.08],sunCol:[9.2,4.6,1.8],key:.26}),dirt:MUD[2],calm:.7});
/* the drums stop at bar 22 and the tune climbs: the lens rises with it */
shot('meadow',t(20),t(23),{look:look('hc_morning',-2.35,.26,{cloud:.36,fogDen:.0008}),dirt:MUD[2],trucks:()=>[go(26,672,-1.02,3.2)],each:(K,s)=>K.birds('b',{path:q=>[70+7*q,34+.4*q,740-5*q],n:9,spread:12,size:2.1}),
  cam:(K,T,s)=>{const u=ss(-1.5,4.6,s)*.8+ss(-4.4,4.4,s)*.2,x=6+.12*s,z=642,g=K.gy(6,642)+.62+5.6*u;return {eye:[x,g,z],at:[x+100*cos(-1.12),g+16-5*u,z-100*sin(-1.12)],fov:.66};},slow:{n:10,lens:.012,on:0}});
/* ---------- the violin opens: noon ---------- */
shot('lift',t(23),t(26),{clear:[[-553.5,-447.5,6.5]],look:look('hc_noon',-2.35,.42,{cloud:.42,sunCol:[8.0,6.5,4.7]}),dirt:MUD[3],calm:.6,each:(K,s)=>K.birds('b',{path:q=>[-505+8*q,14+.5*q,-420+6*q],n:16,spread:15,size:2.1,kind:'crane'}),trucks:()=>[{path:s=>[-500+3.6*s,-398+.54*s],spin:0}],cam:(K,T,s)=>{const u=ss(-5.4,5.4,s);return Object.assign(view([-556+3*u,2.96+4.4*u,-452+2*u],-1.02,.115),{fov:.62});},slow:{n:10}});
/* noon in the turquoise Brine Pool, hub deep. The lens starts low at the front corner, falls back a little and rises a little while the snow peaks slide out
   from behind the nose, and the lake shows it all upside down. fans: clear salt water (no silt, no lumps) and a thin fan off each front tyre */
const fans=K=>{HCplume.f.fill(0);HCplume.dirty=true;for(const p of FX)if(p.kind==='mud'||p.kind==='water')p.life=0;const P=HCS.P,R=Math.random;for(let o=12;o<HCS.n*18;o+=18)P[o]=P[o+1]=P[o+2]=1.5;
  if(K.moment&&K.moment.i>0)return;const c=K.car(0),v=c.v,U=Math.hypot(v[0],v[2])||1,fx=v[0]/U,fz=v[2]/U;
  for(const w of c.wheels){if(!w.front)continue;const p=w.cp,d=(p[0]-c.p[0])*-fz+(p[2]-c.p[2])*fx<0?-1:1,y=K.water(p[0],p[2]);
    for(let i=0;i<9;i++){const a=R(),o=1.1+2.3*a,k=.62+.14*R(),q=.25*(R()-.2);hcsAdd(p[0]-fz*d*.2+fx*q,y+.05,p[2]+fx*d*.2+fz*q,v[0]*k-fz*d*o,2.6+1.5*Math.sqrt(1-a*a)+.3*R(),v[2]*k+fx*d*o,.75+.35*R(),.05+.05*R(),.45,.6,5,[1.5,1.5,1.5],.4,y-.05);}}};
shot('wade',t(26),t(28),{mirror:1,look:look('hc_noon',-2.64,.50,{cloud:.28,key:.37,LOOK:{dust:3.4}}),dirt:MUD[3],calm:.1,warp:.38,each:K=>{crest(K,3,.15,.15,.7);fans(K);inside(K,2.4,-1);},
  trucks:()=>[{path:s=>[-58+2.95*s,-638-5.79*s],spin:1.2}],cam:K.track(slide([4.8,-5.2,-.28],[3.4,-5.6,.10],1.35,.4),slide([.8,0,.27],[.5,0,.27],1.35,.4),.68,{hand:0,thump:0}),slow:{n:20,shutter:.5,lens:.010,on:0}});
shot('shore',t(28),t(30),{look:look('hc_noon',-2.2,.60),dirt:MUD[3],calm:.6,trucks:()=>[{path:s=>[43.5+2.2*s,-718.5-.9*s],spin:0}],cam:(K,T,s)=>({eye:[45.8+2.2*s,16.9,-718.2-.9*s],fwd:[0,-1,0],up:[0,0,-1],fov:.95,free:true}),slow:{n:10}});
portrait('mirror',t(30),t(32),-470,-330,-2.48,{look:look('hc_noon',-2.9,.45),dirt:MUD[3],calm:.7,pre:4});
shot('ring',t(32),t(35),{look:look('hc_morning',-2.75,.26),dirt:MUD[4],pre:36,trucks:()=>[{path:s=>{const r=12,C=2*PI*r,d=4.2*(s+13.4);if(d<0)return [-287+d,636];if(d>C)return [-287+d-C,636];const a=PI/2-d/r;return [-287+r*cos(a),648-r*sin(a)];},spin:0}],
  cam:(K,T,s)=>{const u=ss(-6,6,s);return {eye:[-306+2*u,39.3+4.5*u,648],fwd:[0,-1,0],up:[0,0,-1],fov:.80,free:true};},slow:{n:10}});
shot('grip',t(35),t(37),{look:look('hc_morning',-2.67,.15,{key:.27,sunCol:[7.6,4.6,2.5],skyHor:[.78,.52,.42],skyZen:[.08,.17,.44],skyGlow:[.10,.05,.02],ambUp:[.44,.47,.60],cloud:.36,fogDen:.0006,bloom:.035,LOOK:{con:1.02}}),dirt:MUD[4],calm:.3,warp:.45,pre:4,clear:[[-291,665,6.5]],
  /* the bed of the red pool, shaped before the truck comes: 11 cm deeper all round, so that it is smooth water, and an old rut 17 cm deep and 1.7 m wide across the way of the left front wheel only */
  init:()=>{const C=MLS.C,c=cos(.25),n=-sin(.25),i0=Math.floor((-296-MLS.x0)/C),j0=Math.floor((661-MLS.z0)/C),D=new Set();for(let j=j0;j<j0+12/C;j++)for(let i=i0;i<i0+12/C;i++){const X=MLS.x0+(i+.5)*C,Z=MLS.z0+(j+.5)*C,p=X+290.4,r=Z-666,a=p*c+r*n,u=Math.abs((r*c-p*n)*(1+.1*sin(a*2.1+.7)))/.85,e=u<1.6?1-ss(1.1,2,Math.abs(a)):0,h=-.11*(1-ss(.55,1,Math.hypot((X+290)/5.5,(Z-667)/6)))+e*((u<1?-.17*Math.pow(cos(u*PI/2),2):0)+.04*Math.exp(-Math.pow((u-1.12)/.24,2)));if(Math.abs(h)<1e-4)continue;
    const T=mlTile(i>>6,j>>6,true),k=((j&63)<<6)|(i&63);T.r[k]+=h;T.cp[k]=250;T.ch[k]=Math.max(T.ch[k],Math.round(150*e*Math.exp(-u*u)));D.add(T);}for(const T of D)mlDirtyT(T);},
  /* the wheel goes down into it and comes up again; a soft hand (lift) keeps the body level and at its height meanwhile */
  trucks:()=>[Object.assign(go(-289.5,667.5,1.62,1.5),{spin:1.8,lift:(s,t)=>{const M=t.M,f=[M[0],M[3],M[6]],r=[M[2],M[5],M[8]],w=t.w,a=(300*Math.asin(M[5])-22.5*(w[0]*f[0]+w[1]*f[1]+w[2]*f[2]))/240,b=-(300*Math.asin(M[3])+22.5*(w[0]*r[0]+w[1]*r[1]+w[2]*r[2]))/240;for(let i=0;i<3;i++)w[i]+=f[i]*a+r[i]*b;for(const h of t.wheels)h.xd*=.7;return 200*(1.94-t.p[1])-18.4*t.v[1];}})],
  cam:(K,T,s)=>{const c=cos(1.62),n=sin(1.62),p=(a,l,y)=>[-289.5+c*(a+1.3*s)-n*l,y,667.5-n*(a+1.3*s)-c*l];return {eye:p(3.6,2.75,1.90),at:p(1.72,.55,1.60),fov:.62};},
  /* red water runs off the arch and the sill: threads of small drops [ahead, up, right, how much] that thin out and come again */
  each:(()=>{const D=[[1.1,-.01,-1.04,.8],[1.36,.06,-1.04,.8],[1.62,.05,-1.04,.8],[1.88,-.09,-1.04,.8],[.70,-.39,-1,1],[.45,-.39,-1,1],[.12,-.39,-1,1],[-.2,-.39,-1,1],[-.62,-.39,-1,1]],A=[1.35,.78,.48];
    return (K,s)=>{const q=K.cs,t=K.car(0),M=t.M,a=Math.floor((q.dr??s)*115),b=Math.floor(s*115),W=MLRP,m=W.n,h=W.h,c=W.c,e=W.e,o=s-(q.dr??s),w=Math.min(.03,2*o);q.dr=s;
      /* the game's water is a sheet of points 17 cm apart: take out the ripples only two or three points long, which tremble beside a tyre, and leave the long ones */
      if(W.on&&o>0&&o<.3){for(let k=2*m;k<m*m-2*m;k++){e[k]=0;if(c[k])for(const j of [k-1,k+1,k-m,k+m])if(c[j])e[k]+=h[j]-h[k];}for(let k=2*m;k<m*m-2*m;k++)if(c[k])for(const j of [k-1,k+1,k-m,k+m])if(c[j])h[k]-=w*(e[j]-e[k]);}
      for(let n=a+1;n<=b;n++)D.forEach((d,i)=>{const g=x=>{const f=sin((n+x)*12.9898+i*78.233)*43758.5453;return f-Math.floor(f);};if(g(0)>d[3]*(.5+.5*sin(n/115*(3+.17*i)+i*2.4)))return;
      const h=s-n/115,P=[0,1,2].map(j=>t.p[j]+M[j*3]*d[0]+M[j*3+1]*d[1]+M[j*3+2]*d[2]);hcsAdd(P[0],P[1]-.15*h-4.7*h*h,P[2],t.v[0]+(g(.5)-.5)*.05,-.15-9.4*h,t.v[2]+(g(.3)-.5)*.05,.9,.0065+.0055*g(.7),0,4,6,A,.03,K.water(P[0],P[2])-.03);});};})(),
  slow:{n:20,shutter:.4,lens:.012,on:(T,s)=>{const d=1.5*s+1.45;return [-289.5+cos(1.62)*d-sin(1.62)*.9,1.6,667.5-sin(1.62)*d-cos(1.62)*.9];}}});
/* ---------- first breath: harp, red clay, gold ---------- */
portrait('clay',t(37),t(39),-338,600,-1.96,{look:look('hc_gold',-2.55,.25),dirt:MUD[4],calm:.9,harp:1,clear:[[-343.5,601.9,1.6]]});
shot('alpen',t(39),t(41),{look:look('hc_gold',3.02,.12,{lamps:true,cloud:.36,key:.30,fogDen:.0007,skyHor:[1.08,.64,.40],skyZen:[.07,.17,.44],sunCol:[9.2,4.5,1.7]}),dirt:MUD[4],calm:.6,trucks:()=>[{path:s=>[-448+2.2*s,-318-.5*s],spin:0},park(-317,-220,2.64)],cam:(K,T,s)=>{const u=ss(-5,5,s);return Object.assign(view([-520+1.6*u,2.7,-330+.6*u],-.35+.03*u,.10),{fov:.62});},slow:{n:10}});
shot('rise',t(41),t(43),{look:look('hc_gold',2.88,.13,{lamps:true,pods:.3,cloud:.36,key:.295,fogDen:.0007,skyHor:[1.02,.60,.36],skyZen:[.07,.17,.44],sunCol:[9.2,4.5,1.7],ambUp:[.32,.36,.46],ambDn:[.25,.18,.125],LOOK:{hl:.08}}),dirt:MUD[4],calm:.55,warp:.55,pre:3,
  clear:[[563,291,3.2],[566.5,293.5,4.6],[569.5,289,4.2],[564,286.5,3],[564,298.6,1.5],[565.3,299,1.6],[562.5,295.5,3],[563.5,299.5,2.4],[562,288,3]],
  /* no moss on this bank and no wet shine above the water: the ground's own map of damp and growth, rewritten for 51 m */
  init:K=>{const M=MLS.NM,n=20,a=531,b=425,D=new Uint16Array(n*n*4),u=gl.getParameter(gl.ACTIVE_TEXTURE);for(let i=0;i<n*n;i++){const k=(b+Math.floor(i/n))*M+a+i%n;D[i*4]=mlHalf(MLS.cB[k]);D[i*4+1]=mlHalf(MLS.cW[k]);D[i*4+2]=mlHalf(Math.min(MLS.cMo[k]/255,mix(1,.74,ss(-1.44,-1.38,MLS.h0+MLS.cB[k]))));}
    gl.activeTexture(gl.TEXTURE0+ML_U0+2);gl.bindTexture(gl.TEXTURE_2D,MLS.s0);gl.texSubImage2D(gl.TEXTURE_2D,0,a,b,n,n,gl.RGBA,gl.HALF_FLOAT,D);gl.activeTexture(u);},
  /* out of the pool in the dunes, up its north bank, the Great Dune behind; the lens backs away in front of it more slowly than it comes */
  trucks:()=>[{path:s=>[566+.381*(2.6*s-4.8),297-.9246*(2.6*s-4.8)],spin:.8}],
  /* water runs off it: nine unequal runs, [ahead, up, right], strength, half width, and single drops here and there; it thins out as the truck climbs. -1.45 is the water */
  each:(K,s)=>{const q=K.done.w||(K.done.w={s}),dt=s-q.s;if(dt<=0)return;q.s=s;if(dt>.1)return;const t=K.car(0),M=t.M,R=Math.random,P=(a,u,r)=>[0,1,2].map(i=>t.p[i]+M[i*3]*a+M[i*3+1]*u+M[i*3+2]*r),some=n=>Math.floor(n)+(R()<n%1?1:0),thin=mix(1,.36,ss(-1.9,.1,s))*mix(1,.2,ss(-.1,1.6,s)),
      drop=(p,j)=>hcsAdd(p[0]+(R()-.5)*j,p[1]-.05*R(),p[2]+(R()-.5)*j,t.v[0]*.95+(R()-.5)*.03,-.2-.5*R(),t.v[2]*.95+(R()-.5)*.03,.42+.2*R(),.004+.008*R()*R(),.003,1.2,5,[11,9.6,7.6],.12,Math.max(K.gy(p[0],p[2]),K.water(p[0],p[2]))-.02);
    for(const [a,u,r,w,b] of [[2.30,-.34,-.78,2600,.022],[2.30,-.34,-.70,700,.03],[2.33,-.30,-.06,1700,.03],[2.30,-.34,.40,800,.016],[2.30,-.34,.79,2300,.024],[1.02,-.40,-.97,2100,.02],[.30,-.40,-.97,700,.014],[-.52,-.40,-.97,1500,.022],[-2.5,-.34,-.7,1200,.02]]){const h=P(a,u,r)[1]+1.45;for(let i=some(w*thin*ss(.03,.10,h)*(.75+.25*sin(s*7+r*31))*dt);i>0;i--)drop(P(a+(R()-.5)*.03,u,r+(R()+R()-1)*b),.012);}
    for(let i=some(260*mix(1,.4,ss(-1,2,s))*dt);i>0;i--){const p=R()<.6?P(2.30,-.34,(R()*2-1)*.8):P(1-2*R(),-.40,R()<.65?-.97:.97);if(p[1]>-1.38)for(let j=0;j<7;j++)drop(p,.006);}},
  cam:(K,T,s)=>{const u=ss(-3.2,3.2,s),d=2.6*s-4.8,c=[566+.381*d,297-.9246*d],a=mix(7.7,5.4,u),l=mix(4.2,3.4,u);return {eye:[c[0]+.381*a-.9246*l,-1.45+mix(.30,.68,ss(-1.6,3.4,s)),c[1]-.9246*a-.381*l],at:[c[0]+.1,-1.45+mix(.86,1.17,u),c[1]-.2],fov:.60};},
  slow:{n:16,shutter:.8,lens:.012,on:0}});
shot('sunpath',t(43),t(45),{look:look('hc_copper',3.02,.12),dirt:MUD[4],calm:.6,trucks:()=>[{path:s=>[-520-2.5*s,-301-.6*s],spin:0}],cam:(K,T,s)=>{const u=ss(-5,5,s);return Object.assign(view([-430-1.5*u,2.7,-330],3.17,.11),{fov:.62});},slow:{n:10}});
/* ---------- the Mud Hole at sunset, almost silence ---------- */
portrait('copper',t(45),t(47),-187,557,1.04,{look:look('hc_copper',-1.15,.085,{sunSize:.021,ambUp:[.34,.31,.44],ambDn:[.24,.145,.10]}),dirt:MUD[5],calm:.9,harp:1});
/* ---------- the climb ---------- */
shot('bite',t(47),t(49),(()=>{
  /* up the long back of the last white dune in the valley, towards the summit; the ground keeps tracks only up to here. d = metres along, l = metres to the right */
  const hx=.2675,hz=.9636,P=(d,l)=>[784+hx*d-hz*l,776+hz*d+hx*l],G=d=>.8587+.1538*d+.00013*d*d-.0003026*d*d*d,at=s=>2.5+2.6*s,clear=[];for(let d=-10;d<=16;d+=2)for(let l=-7;l<=5;l+=2)clear.push([...P(d,l),1.6]);
  return {look:look('hc_rose',.38,.20,{lamps:false,fogDen:.0006,fogFall:.010,cloud:.34,sunCol:[8.8,4.5,2.5],ambUp:[.35,.33,.42],LOOK:{hl:.10,dust:0}}),dirt:MUD[5],warp:.5,pre:3,firm:.12,clear,trucks:()=>[{path:s=>P(at(s),0),spin:1}],
  /* no moss on this dune: the ground's own map of what grows, wiped clean for 46 m */
  init:K=>{const M=MLS.NM,n=18,a=617,b=614,D=new Uint16Array(n*n*4),u=gl.getParameter(gl.ACTIVE_TEXTURE);for(let i=0;i<n*n;i++){const k=(b+Math.floor(i/n))*M+a+i%n;D[i*4]=mlHalf(MLS.cB[k]);D[i*4+1]=mlHalf(MLS.cW[k]);D[i*4+2]=mlHalf(MLS.cMo[k]/255);}
    gl.activeTexture(gl.TEXTURE0+ML_U0+2);gl.bindTexture(gl.TEXTURE_2D,MLS.s0);gl.texSubImage2D(gl.TEXTURE_2D,0,a,b,n,n,gl.RGBA,gl.HALF_FLOAT,D);gl.activeTexture(u);},
  /* sand: runs out of the lugs again behind the tyre and over its outer edge, folds out to both sides, slides down the walls of the track. Fine grains and solid crumbs */
  each:(K,s)=>{const q=K.done.w||(K.done.w={s}),dt=s-q.s;if(dt<=0)return;q.s=s;if(dt>.1)return;const t=K.car(0),R=Math.random,col=[.96,.78,.54],some=n=>Math.floor(n)+(R()<n%1?1:0),v=Math.hypot(t.v[0],t.v[2]),L=TAU/21;
    const crumb=(p,u,z,life)=>{if(FX.length<1100){const b=.80+.3*R();FX.push({kind:'mud',x:p[0],y:p[1],z:p[2],vx:u[0],vy:u[1],vz:u[2],s:z,s0:z,life,max:life,r:.58*b,g:.48*b,b:.35*b,yaw:R()*TAU});}};
    for(const w of t.wheels){if(!w.contact)continue;const n=w.n,r=w.R,c=[0,1,2].map(i=>w.cp[i]+(n[i]-(i===1?1:0))*r),l=Math.hypot(w.f[0],w.f[2])||1,fx=w.f[0]/l,fz=w.f[2]/l,W=w.w*r,E=w.left?-1:1,near=w.left?(w.front?.8:1.5):.45,
        al=(w.left&&!w.front?3:1.6)/Math.max(.2,K.C?ss(1,4.5,Math.hypot(...K.sub(c,K.C.eye))):1);
      const lug=(m,fn)=>{for(let i=some(m*near*dt);i>0;i--){const a0=.15+2*Math.pow(R(),.8),j=Math.round((a0-w.ang)/L),a=j*L+w.ang+(R()-.5)*.14,h=.5+.5*sin(j*12.9898+(w.front?1:4)+(w.left?2:0));if(R()>h*h+.08)continue;
        const e=R()<.7,b=e?E*(.17+.03*R()):(R()*2-1)*.15,o=e?E*(.15+.55*R()):0,k=.55+.4*R();fn([c[0]-fx*sin(a)*r-fz*b,c[1]+r-cos(a)*r,c[2]-fz*sin(a)*r+fx*b],[fx*(v-W*cos(a)*k)-fz*o+(R()-.5)*.08,W*sin(a)*k*.45,fz*(v-W*cos(a)*k)+fx*o+(R()-.5)*.08]);}};
      const fold=(m,fn)=>{for(let i=some(m*near*dt);i>0;i--){const e=R()<.65?E:-E,a=(R()-.35)*.55,o=.2+.7*R();fn([c[0]+fx*a-fz*e*.19,c[1]+.10+.05*R(),c[2]+fz*a+fx*e*.19],[fx*v*.25-fz*e*o,.25+.8*R(),fz*v*.25+fx*e*o]);}};
      lug(6000,(p,u)=>hcsAdd(...p,...u,.35+.4*R(),.005+.008*R(),.006,al,4,col,.25,c[1]-.02));lug(500,(p,u)=>crumb(p,u,.004+.010*R()*R(),.9));
      fold(3200,(p,u)=>hcsAdd(...p,...u,.22+.3*R(),.005+.010*R(),.008,al,4,col,.5,c[1]+.02));fold(300,(p,u)=>crumb(p,u,.004+.012*R()*R(),.7));
      for(let i=some(240*near*dt);i>0;i--){const e=R()<.5?-1:1,a=.2+1.3*R(),b=e*(.24+.05*R()),o=e*(.2+.4*R());crumb([c[0]-fx*a-fz*b,c[1]+.14+.03*R(),c[2]-fz*a+fx*b],[fz*o,-.05,-fx*o],.004+.009*R()*R(),.6);}
      for(let i=some((w.front?8:16)*dt);i>0;i--)hcsAdd(c[0]-fx*.3+(R()-.5)*.3,c[1]+.1,c[2]-fz*.3+(R()-.5)*.3,fx*v*.3+(R()-.5)*.5-.4,.3+.5*R(),fz*v*.3+(R()-.5)*.5+.2,1+.8*R(),.08+.06*R(),.6,.18,4,col,1.4,c[1]-.05);}},
  /* it begins beside the rear wheel and lets the truck climb away: the wheel, the truck, its tracks, the mountain */
  cam:(K,T,s)=>{const u=ss(-3,3,s),d=at(s),a=mix(-3,-6.4,u),e=P(d+a,-mix(2.8,1.95,u)),b=P(d+mix(-.75,.4,u),-mix(.62,-.1,u));return {eye:[e[0],G(d+a)+mix(.36,.85,u),e[1]],at:[b[0],G(d)+mix(.44,1.12,u),b[1]],fov:mix(.54,.60,u)};},
  slow:{n:16,shutter:.8,lens:.012,on:0}};})());
shot('wall',t(49),t(51),{look:look('hc_rose',-2.65,.12,Object.assign({sunSize:.02,cloud:.3},SEA)),dirt:MUD[5],trucks:()=>[{path:s=>[6604+1.54*s,4562+.92*s],spin:0}],
  cam:(K,T,s)=>{const u=ss(-5,5,s),g=K.gy(6480,4600)+5+3*u;return {eye:[6480,g,4600],at:[6580,g+4.5,4602],fov:.52};},slow:{n:10}});
shot('ripples',t(51),t(53),{look:look('hc_copper',-2.38,.085,SEA),dirt:MUD[6],trucks:()=>[{path:s=>[968+2.04*s,8980+.82*s],spin:0}],cam:(K,T,s)=>{const u=ss(-5,5,s)-.5,g=K.gy(1000,8850)+2+1.2*u,z=8850-3*u;return {eye:[1000,g,z],at:[963,g+5,z+92.9],fov:.6};},slow:{n:10}});
/* ---------- second breath: it arrives as the sun goes ---------- */
shot('arrive',t(53),t(55),{look:look('hc_copper',-2.09,.055,SEA),dirt:MUD[6],trucks:()=>[{path:s=>{const d=2.0*mix(-3,1.2,1-Math.pow(1-cl((s+4)/7),2));return [3185.1-.496*d,8526+.868*d];},spin:0}],cam:(K,T,s)=>{const u=ss(-6,6,s),g=K.gy(3222,8475.7)+2+5*u,p=.11-.04*u;return {eye:[3222,g,8475.7],at:[3172.4,g+100*p,8562.5],fov:.5};},slow:{n:10}});
portrait('snow',t(55),t(57),3215,8500,4.1737,{look:look('hc_dusk',-2.75,.065,Object.assign({sunCol:[6.4,3.1,1.9],stars:0,cloud:.2},SEA)),dirt:MUD[6]});
shot('two',t(57),t(59),{look:look('hc_dusk',-2.65,.02,SEA),dirt:MUD[6],trucks:()=>[park(3229.8,8505.3,-.08),park(3230.3,8499.5,-.08,{dirt:[[.5,.1,.2,.5],.6,.05]})],cam:(K,T,s)=>{const u=ss(-6,6,s),g=K.gy(3150.7,8504)+2.5+3*u,p=.08-.02*u;return {eye:[3150.7,g,8504],at:[3249.9,g+100*p,8516.9],fov:.38};},slow:{n:10},fade:2.8});
/* ---------- harp and flute alone: the blue of the beginning ---------- */
shot('last',t(59),192.8,{look:look('hc_night',.75,.34,SEA),dirt:MUD[6],trucks:()=>[park(3182.4,8524.4,-2.1),park(3187.4,8527.4,-2.1,{dirt:[[.5,.1,.2,.5],.6,.05]})],cam:(K,T,s)=>{const u=ss(-10,10,s),g=K.gy(3228,8470)+2.2+7.8*u,p=.235-.035*u;return {eye:[3228,g,8470],at:[3177.5,g+100*p,8556.3],fov:.86};},slow:{n:10}});
K.WORDS={name:'HIGH COUNTRY',start:0,end:192.8,open:2.6,close:2.6,silences:[],lines:[
  {text:'HIGH COUNTRY',y:.335,size:.105,track:.42,a:t(62,1),b:192.2,in:1.8,out:1.6,sweep:1.6},
  {text:'NOIZY STUDIO PRODUCTIONS',y:.505,size:.032,track:.50,a:t(63),b:192.2,in:1.2,out:1.6,sweep:.8,k:.8,calm:1}]};
/* the truer mirror wherever still water fills the picture (not in 'rise': silver water stands better against the golden dune) */
for(const S of L)if('hush rose beads lip black peat lift shore mirror grip clay alpen sunpath copper'.split(' ').includes(S.id))S.mirror=1;
for(let i=0;i<L.length-1;i++){const f=L[i].fade=L[i].fade??1.1;L[i].b-=f/2;L[i+1].a-=f/2;}   /* half in on the bar */
if(!K.slow)K.slow=10;K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(2),+S.b.toFixed(2)]));
})()
