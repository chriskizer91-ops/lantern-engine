/* PAN. The trucks play the steel drum.
   It opens on a small real steel pan, each note lighting as it sounds. Then trucks on a flooded salt plain, an endless mirror,
   and every landing lights a ring in the water. Night; a halo; a tower of melted ice. Late, over the rim, we see what the
   shining ground was all along: a steel pan the size of a valley, and the trucks have been playing it. At the end it is small again.
   The song: 122.27 beats a minute (felt as 61), bars of 1.96276 s; t(k,b) is beat b of bar k. Its pattern is two bars long:
   a long bass note, a gap, and a roll of African drums that starts on the second bar's beat 1. The gaps are flights,
   the roll's first drum is the landing.   Dusk -> blue hour -> night -> dawn. */
(()=>{
const PI=Math.PI,{ss,cl,mix,add,s5}=K,sin=Math.sin,cos=Math.cos,exp=Math.exp,abs=Math.abs;
const BAR=1.96276,BT=BAR/4,t=(k,b=0)=>.4004+k*BAR+b*BT;
K.t=t;K.END=172.15;
const TQ=[.10,.89,.83],CO=[1,.42,.30],MILK=[.75,.95,1];
K.PAINT=[{paint:'#dfe5e6',rim:'#17181a',clad:'#0c0d0f',liv:0},{paint:'#0b4f5c',rim:'#17181a',clad:'#0b0c0e',liv:0},{paint:'#c04a30',rim:'#141416',clad:'#0c0b0b',liv:0},{paint:'#101214',rim:'#1b1b1e',clad:'#0a0a0b',liv:0},{paint:'#8f9ba3',rim:'#17181a',clad:'#0c0d0f',liv:0}];
K.crew(5);
const Z=-5200;                                                     /* the middle of the salt: nothing but mirror for four kilometres */
const NOTES=()=>K.song?K.song.tune:[];                             /* what the steel drum plays, [time,strength,midi] */
const DRUMS=(a,b,min=.6)=>K.hits.filter(h=>h[0]>=a-.02&&h[0]<b&&h[1]>=min);

/* ---------- light. A sky picture, and where its sun stands (yaw: 0 east, + toward north) ---------- */
const sky=(name,az,o={})=>Object.assign({sky:name,sunAz:az,wet:1,flood:1,lamps:true,pods:.3,film:1},K.sky?{}:{like:{dusk:'sea',ember:'sea',dawn:'sea'}[name]||'deep',sunDir:[az,name==='night'?.5:.035]},o,{LOOK:Object.assign({hl:.35},o.LOOK||{})});
const du=(az,o)=>sky('dusk',az,o),em=(az,o)=>sky('ember',az,o),bl=(az,o)=>sky('blue',az,o),ni=(az,o)=>sky('night',az,o),da=(az,o)=>sky('dawn',az,o);

/* ---------- roads. s is the stunt clock, 0 on the drum ---------- */
const go=(u,v,yaw,V,lat=0,back=0)=>s=>{const d=(typeof V==='function'?V(s):V*s)-back,l=typeof lat==='function'?lat(s):lat;return [u+cos(yaw)*d+sin(yaw)*l,v-sin(yaw)*d+cos(yaw)*l];};
const ring=(u,v,R,om,ph)=>s=>[u+R*cos(ph+om*s),v+R*sin(ph+om*s)];   /* + is clockwise from above */
const still=(u,v)=>()=>[u,v];
const slow=(V0,V1,tau)=>s=>s<0?V0*s:V1*s+(V0-V1)*tau*(1-exp(-s/tau));
const launch=(a,top=60)=>s=>s<=0?0:a*s*s/2/(1+a*s/(2*top));
const pump=(hits,k=1)=>s=>{let a=0;for(const h of hits){const d=s-h;if(d>-.2&&d<-.06)a-=9*k;else if(d>=-.06&&d<.07)a+=27*k;}return a;};
/* the spirograph: a closed flower of n lobes round (u,v), radius R in and out by A; V metres a second, more or less even */
const rosette=(u,v,R,A,n,om,ph)=>s=>{const a=ph+om*s,r=R+A*cos(n*a);return [u+r*cos(a),v+r*sin(a)];};

/* ---------- things that stand in the shot. set() puts them there; what is moving is pushed again for every picture ---------- */
let stage=[];const put=f=>{stage.push(f);return f;};
const L=[];
const shot=(id,a,b,o)=>{const S=Object.assign({id,a,b,key:a},o),tr=S.trucks,ea=S.each;
  S.trucks=(K,S)=>{K.grounds.length=0;stage=[];K._rn=0;S.set&&S.set(K,S);return tr(K,S);};
  S.each=(K,s,T)=>{K.props.length=0;K.lamps.length=0;for(const f of stage)f(K,s,T);ea&&ea(K,s,T);};
  L.push(S);return S;};
/* the parts, each with a simple stand-in until it is there */
const neon=()=>K.mat('stand-in light',{glow:'uniform vec3 uCol;vec3 glow(){return uCol;}'}),torus=(R,w)=>{const k='t'+R+w;return neon[k]||(neon[k]=K.mesh(K.tube(Array.from({length:96},(_,i)=>[R*cos(i/96*2*PI),0,R*sin(i/96*2*PI)]),w,8,true)));};
const halo=(p,r,k,o={})=>{if(K.halo)return K.halo(Object.assign({p,r,k,dir:[0,1,0],col:TQ},o));const d=K.nrm(o.dir||[0,1,0]),x=K.nrm(K.cross(abs(d[1])>.9?[0,0,1]:[0,1,0],d)),z=K.cross(x,d);K.props.push({mesh:torus(r,.06),mat:neon(),M:K.M4b(p,x,d,z),id:'h'+r,u:{uCol:(o.col||TQ).map(v=>v*k*4)}});K.lamps.push({p,r:60,col:(o.col||TQ).map(v=>v*k*60),type:3,dir:d,cosO:r});};
const wave=(x,z,T0,o={})=>K.ripple&&K.ripple(x,z,T0,Object.assign({speed:14,col:TQ,k:1,life:2.6},o));
const mark=o=>K.mark&&K.mark(Object.assign({col:TQ,k:1,w:.25},o));
const trail=o=>K.trail&&K.trail(Object.assign({col:TQ,k:1,w:.22,life:3.5},o));
/* light behind every truck of the shot, from s0 to now; cols: a colour each */
const trails=(cols=[TQ,CO,TQ,CO,TQ],o={})=>(K,s)=>K.F.forEach((F,i)=>{const c=cols[i%cols.length];if(c)trail(Object.assign({id:'tr'+i,path:F.path,s0:s-(o.life||3.5),s1:s,col:c},o));});
/* a landing: the crown of water, the ring of light, and the drum in the camera */
const hit=(T0,x,z,o={})=>{const k=o.k??1;put((K,s,T)=>{if(T>=T0-.02)wave(x,z,T0,Object.assign({k:1.3*k,life:3.2},o.ring||{}));});return T0;};
const crown=(K,i,s,at=0,o={})=>K.once('crown'+i+at,at+.005,s,()=>{const c=K.car(i);if(K.floodHit)K.floodHit(c.p[0],c.p[2],o.k??1,K.T);else K.land(c,{n:(o.n||260),speed:7,up:7*(o.k??1),size:.11,kind:5,col:[.7,.8,.85]});});
const pan=(o)=>K.PAN&&K.PAN.small&&K.PAN.small(o);
const isle=o=>K.isle&&K.isle(o),drummer=o=>K.drummer&&K.drummer(Object.assign({notes:NOTES()},o));
const crystal=o=>K.crystal&&K.crystal(o);
const lens=(focus,blur=5,o={})=>{K.lens=Object.assign({focus,blur},o);};
const sway=(T,k=0)=>K.noise(T*.45,k);

/* ==== 0:00  a steel drum, alone. Real size, close enough to touch ==== */
const PP=[0,1.02,Z];                                               /* the small pan: the middle of its bowl's rim */
const far1=()=>[{path:still(-60,Z-46),face:.3,dark:false}];
const small=(look,T0,o={})=>Object.assign({look,pre:.6,trucks:far1,set:()=>put((K,s,T)=>{pan({p:PP,yaw:o.yaw??.35,T,notes:NOTES(),glow:1});if(K.PAN&&K.PAN.sticks&&o.sticks!==false)K.PAN.sticks(T,NOTES(),{p:PP,yaw:o.yaw??.35});})},o);
shot('skin',0,t(1),small(du(PI/2+.25),0,{each:(K,s,T)=>{K.expo=ss(0,.35,T);lens([PP[0]+.02,PP[1]-.10,PP[2]-.02],9);},near:.02,
  cam:(K,T)=>({eye:[PP[0]-.30+.045*T,PP[1]+.055+.004*T,PP[2]+.26-.022*T],at:[PP[0]+.10,PP[1]-.115,PP[2]-.12],fov:.52,free:true})}));
shot('sticks',t(1),t(2),small(du(PI/2+.25),0,{near:.02,each:(K,s,T)=>{lens([PP[0],PP[1]-.1,PP[2]],7);},
  cam:(K,T,s)=>({eye:[PP[0]+.52-.05*s,PP[1]+.20+.012*s,PP[2]+.44],at:[PP[0]-.02,PP[1]-.085,PP[2]-.03],fov:.46,free:true})}));
shot('rim',t(2),t(3),small(du(PI/2+.05),0,{near:.02,trucks:()=>[{path:go(-34,Z-70,.5,3.2),dark:false}],each:(K,s,T)=>{lens([PP[0],PP[1],PP[2]+.2],11);},
  cam:(K,T,s)=>({eye:[PP[0]-.20+.05*s,PP[1]+.105,PP[2]+.78-.03*s],at:[PP[0]+.0,PP[1]+.035,PP[2]-.2],fov:.60,free:true})}));
shot('name',t(3),t(4),small(du(PI/2),0,{near:.02,each:(K,s,T)=>{lens([PP[0],PP[1]-.12,PP[2]],4);},
  cam:(K,T,s)=>{const h=.95+1.15*s5(s/1.9);return {eye:[PP[0],PP[1]+h,PP[2]+.02],fwd:[0,-1,0],up:[sin(.10*s),0,-cos(.10*s)],fov:.72,free:true};}}));

/* ==== 0:08  the bass comes in, and a wheel comes into the water ==== */
shot('wheel',t(4),t(5),{look:du(PI/2+.5),near:.05,trucks:()=>[{path:go(0,Z,0,launch(5.2,30)),face:0,spin:s=>s<0?0:3*exp(-s*2)}],each:(K,s,T)=>{K.lampK=.5;lens(()=>K.add(K.car(0).p,[1.3,-.6,.9]),8);},
  cam:(K,T,s)=>({eye:[3.4+.5*s,.24,Z+3.9-.25*s],at:[1.9+launch(5.2,30)(s)*.55,.62,Z+.6],fov:.52})});
shot('alone',t(5),t(6),{look:du(PI/2+.10),trucks:()=>[{path:go(-13,Z-120,0,13.5),spin:2}],each:K=>{K.lampK=.7;},cam:(K,T,s)=>({eye:[0,1.5+.10*s,Z],at:[1.5+1.2*s,5.6,Z-120],fov:.27})});
/* the world the wrong way up: what we take for the sky is the water. Then a truck runs through it, and it breaks */
shot('under',t(6),t(7),{look:du(PI/2-.12),near:.06,set:()=>{put((K,s,T)=>halo([14,19,Z-64],10,.9*ss(.1,1.0,s),{dir:K.nrm([.25,1,.35])}));},trucks:()=>[{path:go(-26,Z-9.5,0,21),spin:3}],each:(K,s)=>{K.lampK=.6;},
  cam:(K,T,s)=>({eye:[0,1.15,Z],at:[3-1.2*s,-3.8,Z-40],up:[.05-.03*s,-1,0],fov:.80})});
shot('run',t(7),t(8),{look:du(PI/2+.03,{LOOK:{hl:.6}}),key:t(8),trucks:()=>[{path:go(0,Z-9,-PI/2,s=>s<0?26*s-3.2*s*s:26*s),spin:9}],each:(K,s,T)=>{K.lampK=.7+.5*ss(-1.2,0,s);},
  cam:(K,T,s)=>({eye:[1.55,.62,Z],at:[.3,1.25+.5*ss(-2,0,s),Z-30],fov:mix(.26,.46,ss(-1.5,0,s))})});

/* ==== 0:16  the drop. Four gaps in the bass, four flights ==== */
const F1=17.23,G1=t(9,1),F2=21.19,G2=t(11,1),F3=24.91,G3=t(13,1),F4=29.02,G4=t(15,1);
const one=(G,F,u,v,yaw,V,o={})=>(K,S)=>{const S1={key:G,warp:o.warp},j=K.jump(Object.assign({u,v,yaw,V,S:S1,from:F,H:1.9,L:11.5},o));if(j.ramp)put((K,s,T)=>j.ramp.push(o.glow?o.glow(s,T):1));return j;};
/* past the lens in a sheet of water, along beside it, and up the steel */
shot('drop',t(8),17.62,{key:G1,look:du(-PI/2-.35),trucks:(K,S)=>[one(G1,F1,0,Z,0,27)(K,S)],each:(K,s,T)=>{K.lampK=.8;},cam:K.track((T,s)=>[2.8-1.5*(s+2.4),-7.6-1.4*(s+2.4),-.55],[1.2,0,.35],.74,{thump:.14,k:7})});
shot('fly1',17.62,t(9,2.1),{key:G1,look:du(PI-.06),trucks:(K,S)=>[one(G1,F1,0,Z,0,27)(K,S)],set:()=>hit(G1,0,Z),each:(K,s)=>{crown(K,0,s,0,{k:1.2});K.lampK=.8;},cam:K.stand([15.5,.42,Z+3.1],.78,{k:15,up:.0,hand:.03,thump:.25})});
shot('ring1',t(9,2.1),t(10),{key:G1,look:du(PI/2),set:()=>hit(G1,0,Z,{ring:{speed:15,k:1.6}}),trucks:(K,S)=>[one(G1,F1,0,Z,0,27)(K,S)],cam:(K,T,s)=>({eye:[-6+3*s,15+4.5*s,Z+19],at:[10+6*s,0,Z-3],fov:.86})});
shot('tyre',t(10),F2,{look:du(PI/2+.2),near:.06,shutter:.6,trucks:()=>[{path:go(0,Z,0,27),spin:7}],each:K=>{K.lampK=.4;K.expo=.9;},cam:K.bolt([-.55,-.42,2.25],[2.1,-.70,.95],.80)});
/* across the sun, in one breath */
shot('sun',F2,t(11,2),{key:G2,look:du(PI/2+.02),set:()=>hit(G2,4,Z-150),trucks:(K,S)=>[one(G2,F2,4,Z-150,0,25,{H:2.3,L:12.5,air:{nose:.12,lean:.05}})(K,S)],each:(K,s)=>{crown(K,0,s,0,{k:1.4});},cam:(K,T,s)=>({eye:[0,1.05,Z],at:[-8+9*(s+1.31),5.4,Z-150],fov:.235})});
shot('out',t(11,2),t(12),{key:G2,look:du(PI/2-.5),set:()=>hit(G2,4,Z-150),trucks:(K,S)=>[one(G2,F2,4,Z-150,0,25,{H:2.3,L:12.5})(K,S)],cam:K.track((T,s)=>[-6.4+1.1*s,3.2,-.35],[2,-.4,.15],.70,{thump:.14,k:6})});
/* a second truck: teal. They cross, one over the other */
shot('two',t(12),F3,{key:G3,look:du(PI+.1),trucks:()=>[{path:go(0,Z,0,24),spin:7},{path:go(0,Z,0,24,s=>-4.3+.3*sin(s*3),s=>0),spin:7}].map((d,i)=>{if(i)d.path=go(0,Z,0,s=>24*s+ -3.6+2.2*ss(-2.5,-1.4,s),s=>-4.4);return d;}),cam:K.track((T,s)=>[9.2-1.1*(s+2.4),-1.2,-.42],[0,-1.8,.25],.62,{thump:.12})});
const crossing=(G,F,V1=22,V2=22)=>(K,S)=>{const a=one(G,F,7,Z-1.5,0,V1,{H:2.0,air:{g:15,lean:-.12}})(K,S),b=one(G,F,-7,Z+1.7,PI,V2,{H:1.5,air:{g:7.2,lean:.10}})(K,S);return [a,b];};
shot('cross',F3,t(13,2),{key:G3,look:du(PI/2+.04),set:()=>{hit(G3,7,Z-1.5);hit(G3,-7,Z+1.7,{ring:{col:CO}});},trucks:crossing(G3,F3),each:(K,s)=>{crown(K,0,s);crown(K,1,s);},cam:(K,T,s)=>({eye:[1.6*sway(T),.75,Z+25-1.6*(s+1.5)],at:[0,3.1,Z],fov:.80})});
shot('meet',t(13,2),t(14),{key:G3,look:du(PI/2),set:()=>{hit(G3,7,Z-1.5,{ring:{speed:13,k:1.6}});hit(G3,-7,Z+1.7,{ring:{speed:13,k:1.6,col:CO}});},trucks:crossing(G3,F3),cam:(K,T,s)=>({eye:[0,30+7*(s-.5),Z+.1],fwd:[0,-1,0],up:[sin(.3+.22*s),0,-cos(.3+.22*s)],fov:.86,free:true})});
shot('toward',t(14),F4,{key:G4,look:du(.06),set:()=>put((K,s,T)=>halo([-6,9.5,Z],7.5,ss(-2.6,-1.6,s),{dir:[1,.0,0]})),trucks:(K,S)=>[one(G4,F4,0,Z,0,27,{H:2.1})(K,S)],each:(K,s)=>{K.lampK=.8;},cam:K.track((T,s)=>[-8.6+.7*(s+2.4),1.9,.75],[6,-.2,.9],.72,{thump:.12})});
/* from straight above: it lands in the middle of its own note, and older notes are still glowing round it */
shot('from above',F4,t(16),{key:G4,look:du(PI/2),set:()=>{hit(G4,0,Z,{ring:{speed:12,k:1.8,life:4}});put((K,s,T)=>{const k=ss(G4+.1,G4+1.2,T);[[34,20,17,11,.5],[-30,26,15,10,2.4],[2,-36,18,12,0]].forEach(([x,z,a,b,r],i)=>mark({x,z:Z+z,a,b,rot:r,w:.35,glow:1.6,col:i===1?CO:TQ,k:.55*k,id:'old'+i}));});},trucks:(K,S)=>[one(G4,F4,0,Z,0,27,{H:2.1})(K,S)],each:(K,s)=>crown(K,0,s,0,{k:1.2}),
  cam:(K,T,s)=>({eye:[-16+18*ss(-1.4,.6,s),19+44*s5((s+.2)/1.75),Z+.1],fwd:[0,-1,0],up:[sin(.16*s),0,-cos(.16*s)],fov:.80,free:true})});

/* ==== 0:32  the pack ==== */
const PACK=[[0,0],[8,5],[8,-5],[16,10],[16,-10]],pack=(u,v,yaw,V,o={})=>PACK.slice(0,o.n||5).map(([b,l],i)=>Object.assign({path:go(u,v,yaw,V,s=>l*(o.w||1)+.5*sin(s*1.9+i*1.7),b*(o.d||1)),spin:o.spin||8},o.x?o.x(i):{}));
shot('pack',t(16),t(17),{look:du(PI/2+.02,{LOOK:{hl:.7}}),trucks:()=>pack(0,Z-120,-PI/2,27,{w:.9,d:.7}),each:K=>{K.lampK=.5+.4*K.thump(K.T);},cam:(K,T,s)=>({eye:[1.5,1.0,Z],at:[0,3.0+.3*s,Z-90],fov:.22+.03*s})});
const weave=(u,v,yaw,V,A,P,n=3)=>Array.from({length:n},(_,i)=>{const ph=i*2*PI/n,p=go(u,v,yaw,s=>V*s+4.6*cos(2*PI*s/P+ph),s=>A*sin(2*PI*s/P+ph));return {path:p,spin:9,slip:s=>-.24*cos(2*PI*s/P+ph)};});
shot('weave',t(17),t(18),{look:du(PI/2),trucks:()=>weave(0,Z,PI/2,26,5.2,2*BAR),each:trails([TQ,MILK,CO],{life:3.2,k:1.2}),cam:(K,T,s)=>({eye:[3*sin(s*.5),15.5+1.5*s,Z+19-26*s],at:[0,0,Z-11-26*s],fov:.74})});
shot('sheet',t(18),t(19),{look:du(PI/2-.25),near:.08,shutter:.6,trucks:()=>[{path:go(0,Z,PI,31),spin:8},{path:go(0,Z,PI,31,s=>5.2-.5*s,s=>0),spin:8}].map((d,i)=>{if(i)d.path=go(0,Z,PI,s=>31*s+3.4-3.2*s,-5.6);return d;}),each:K=>{K.lampK=.6;},cam:K.track((T,s)=>[-2.0+2.4*s,5.4,-.70],[1.1,-2.5,.10],.80,{thump:.14,k:7})});
const flower=(u,v,R,om,n=5,sl=.80,ph=0)=>Array.from({length:n},(_,i)=>({path:ring(u,v,R,om,ph+i*2*PI/n),slip:-sl*Math.sign(om),spin:13}));
shot('flower',t(19),t(20),{look:du(PI/2),set:()=>hit(38.20,0,Z,{ring:{speed:16,k:1.6}}),trucks:()=>flower(0,Z,12.5,1.12),each:trails([TQ,TQ,CO,TQ,CO],{life:4,k:1.1}),cam:(K,T,s)=>({eye:[0,34+7*s,Z],fwd:[0,-1,0],up:[cos(.4+s*.40),0,sin(.4+s*.40)],fov:.80,free:true})});
/* somebody is playing on the rocks */
const ISL=[0,Z-52];
shot('isle',t(20),t(21),{look:du(PI/2+.03),set:()=>put((K,s,T)=>{isle({p:[ISL[0]+9,0,ISL[1]],yaw:.2});drummer({p:[ISL[0]-11,0,ISL[1]+2],yaw:PI,T});}),trucks:()=>pack(-46,Z-86,0,24,{n:3,w:.8}),each:K=>{K.lampK=.8;},cam:(K,T,s)=>({eye:[-5+1.6*s,1.3,Z],at:[-3+1.2*s,6.0,Z-52],fov:.50})});
/* three in a row, a drum each */
const D3=[42.11,42.66,43.11];
shot('trio',t(21),t(22),{key:D3[0],look:du(PI+.05),set:()=>D3.forEach((d,i)=>hit(d,0,Z+[0,-5.5,5.5][i],{ring:{col:i===1?CO:TQ}})),trucks:(K,S)=>[0,1,2].map(i=>one(D3[0],D3[0]-1.12,0,Z+[0,-5.5,5.5][i],0,27,{late:D3[i]-D3[0],H:1.7,W:4.2,air:{lean:[0,.08,-.08][i]}})(K,S)),each:(K,s)=>[0,1,2].forEach(i=>crown(K,i,s,D3[i]-D3[0])),cam:(K,T,s)=>({eye:[22-1.6*s,.7,Z+1.6],at:[0,2.5,Z],fov:.66})});
shot('gone',t(22),t(23),{look:em(PI/2),set:()=>{put((K,s,T)=>crystal({p:[60,0,Z-1500],h:34,yaw:.3,k:.9*ss(-.2,1.4,s)}));},trucks:()=>pack(0,Z-6,PI/2,29,{w:.75,d:.75}),each:(K,s,T)=>{trails([TQ,CO,TQ,CO,TQ],{life:2.4,k:.9})(K,s,T);},cam:(K,T,s)=>({eye:[-2,1.2+5.5*s5(s/2.1),Z+4],at:[14,5.0+1.0*s,Z-120],fov:.50-.05*s})});

/* ==== 0:45  the blue hour. Everything grows quiet ==== */
shot('settle',t(23),t(24),{look:em(PI/2-.3),set:()=>{put((K,s,T)=>{halo([3,15,Z-46],9,.8*ss(-.1,1.1,s),{dir:K.nrm([.12,1,.28])});});},trucks:()=>[{path:still(40,Z+60),face:0,dark:true}],each:(K,s,T)=>{NOTES().filter(n=>n[0]>=t(23)-.1&&n[0]<=T).forEach((n,i)=>{wave(-4+(n[2]-66)*.55,Z-9-((n[2]*7)%5)*1.4,n[0],{speed:2.2,life:1.8,k:.45*n[1],w:.05});});},cam:(K,T,s)=>({eye:[-1+.5*s,1.25,Z],at:[1,-1.6+.5*s,Z-22],fov:.80})});
shot('player',t(24),t(26),{look:bl(PI/2+.1),set:()=>put((K,s,T)=>{isle({p:[ISL[0]+14,0,ISL[1]],yaw:.2});drummer({p:[ISL[0]-3,0,ISL[1]+8],yaw:PI,T});halo([ISL[0]-3,9.5,ISL[1]+2],8,.55*ss(.2,2,s),{dir:K.nrm([.1,1,.25])});}),trucks:()=>[{path:still(60,Z+60),face:0,dark:true}],each:(K,s,T)=>{lens([ISL[0]-3,2,ISL[1]+8],4);},cam:(K,T,s)=>({eye:[-10+2.0*s,1.7,Z-32],at:[-3.4+.3*s,2.4,ISL[1]+8],fov:.44})});
/* lamps come on, one drum each, then it wakes */
const LD=[t(26,1),t(26,2.6),54.39,54.88,55.19];
shot('wake',t(26),t(28),{look:bl(PI/2+.35),pre:1.5,trucks:()=>[{path:still(0,Z),face:-PI/2+.55,lift:pump([54.39-t(26),55.19-t(26)],.6),spin:s=>10*ss(54.9-t(26),55.3-t(26),s)}],each:(K,s,T)=>{let k=.03;LD.forEach((d,i)=>{k+=[.12,.15,.35,.25,.6][i]*(ss(d-.05,d+.03,T)+.6*(T>d?exp(-(T-d)*5):0));});K.lampK=k;lens(()=>K.car(0).p,5);},cam:(K,T,s)=>({eye:[-3.4+.55*s,.85+.05*s,Z+7.6-.35*s],at:[.3,1.05,Z],fov:.56})});
shot('go',t(28),t(29),{look:bl(-PI/2+.2),trucks:()=>pack(0,Z,PI/2,s=>launch(16,40)(s+.25)-.45,{n:3,w:.85,d:.8,spin:14}),each:(K,s,T)=>{trails([TQ,CO,TQ],{life:3,k:1.1})(K,s,T);K.lampK=1;},cam:K.track((T,s)=>[10.5-2.2*s,-2.6,-.35],[-2,0,.1],.66,{thump:.16,k:6})});
shot('skim',t(29),t(30),{look:bl(PI/2),near:.06,shutter:.6,trucks:()=>[{path:go(0,Z,PI/2,30,s=>1.2*sin(s*2)),spin:6},{path:go(0,Z,PI/2,30,s=>4.6-1.2*sin(s*2),s=>0),spin:6}].map((d,i)=>{if(i)d.path=go(0,Z,PI/2,s=>30*s+9-2*s,s=>4.4);return d;}),each:(K,s,T)=>{trails([null,TQ],{life:2.2,k:1.3})(K,s,T);},cam:K.bolt([2.6,-.48,-1.3],[12,-.55,.6],.86,{level:.8})});
/* one truck draws a circle, and closes it */
const RD=10.5,OM=2*PI/(t(31)-t(30));
shot('compass',t(30),t(31),{look:bl(PI/2+.6),trucks:()=>[{path:ring(0,Z,RD,OM,-PI/2),slip:-.62,spin:14}],each:(K,s,T)=>{const a=-PI/2;trail({id:'c',path:ring(0,Z,RD,OM,a),s0:Math.max(0,s-9),s1:s,life:9,k:1.5});},cam:(K,T,s)=>{const a=PI/2+.30*s;return {eye:[cos(a)*(23-2*s),1.0+9.5*s5(s/2.2),Z+sin(a)*(23-2*s)],at:[0,.8,Z],fov:.72};}});
shot('closed',t(31),t(32),{key:62.28,look:bl(PI/2),set:()=>{hit(62.28,0,Z,{ring:{speed:20,k:1.8}});put((K,s,T)=>mark({x:0,z:Z,r:RD,w:.32,glow:1.5,k:1.3-.5*ss(t(31),62.2,T)+1.2*(T>62.28?exp(-(T-62.28)*3):0),id:'ring'}));},trucks:()=>[{path:go(0,Z,PI/4,24,1.8),spin:6},{path:go(0,Z,PI/4+PI,24,1.8),spin:6}],each:trails([MILK,CO],{life:1.8}),cam:(K,T,s)=>({eye:[0,27+3*s,Z+.1],fwd:[0,-1,0],up:[sin(.2*s),0,-cos(.2*s)],fov:.82,free:true})});
shot('beams',t(32),t(33),{look:bl(PI/2,{LOOK:{hl:.8}}),trucks:()=>pack(0,Z-95,-PI/2,30,{w:1,d:.6}),each:(K,s,T)=>{K.lampK=.8+.5*K.thump(T);trails([TQ,CO,TQ,CO,TQ],{life:2.5})(K,s,T);},cam:(K,T,s)=>({eye:[-3.2,1.1,Z],at:[0,2.4,Z-70],fov:.36+.05*s})});
const G5=65.68;
shot('hop',t(33),t(34),{key:G5,look:bl(PI/2-.1),set:()=>{hit(G5,0,Z-24);},trucks:(K,S)=>[one(G5,G5-.95,0,Z-24,PI,24,{H:1.5,L:10,air:{lean:.1}})(K,S)],each:(K,s)=>crown(K,0,s,0,{k:1.1}),cam:(K,T,s)=>({eye:[-7,.6,Z-8+.8*s],at:[2-9*ss(-.5,1.4,s),2.2-.8*ss(-.6,.4,s),Z-24],fov:.80})});

/* ==== 1:08  the bass stops. A flute, a ring of light standing on the water, and one long breath through it ==== */
const Q1=68.30,E1=t(36),W1=[[Q1-.2,1],[Q1+.45,.46],[E1-.7,.46],[E1-.08,1]],HP=[0,Z];
const thru=(K,S)=>{const j=K.jump({u:15,v:Z,yaw:0,V:25,S:{key:E1,warp:W1},from:Q1,H:2.6,L:14,W:5,air:{nose:.10,g:12.5}});put((K,s,T)=>j.ramp.push(1));return [j];};
const bigRing=(k=1)=>put((K,s,T)=>halo([4.0,3.4,Z],6.4,k*(1+.25*K.thump(T)),{dir:[1,0,0]}));
shot('gate',t(34),Q1,{key:E1,warp:W1,look:bl(PI),set:()=>bigRing(1),trucks:thru,each:(K,s)=>{K.lampK=.8;},cam:K.track((T,s)=>[-8.8+.8*(s+3),2.2,1.0],[14,0,.6],.70,{thump:.12,k:7})});
shot('through',Q1,69.95,{key:E1,warp:W1,look:bl(PI+.2),set:()=>bigRing(1.1),trucks:thru,cam:(K,T,s)=>({eye:[20.5,.75,Z+4.2-.5*(T-Q1)],at:[1.5,3.6,Z],fov:.80})});
shot('hang',69.95,E1,{key:E1,warp:W1,look:bl(PI/2+.15),set:()=>bigRing(1.1),trucks:thru,cam:(K,T,s)=>({eye:[11.5+1.0*(T-70),1.5,Z+17],at:[9.5+4*ss(69.95,E1,T),3.2-.9*ss(70.2,E1,T),Z],fov:.72})});

/* ==== 1:11  night ==== */
shot('sea fire',E1,t(37),{key:E1,look:ni(PI/2),set:()=>{hit(E1,15,Z,{k:1.5,ring:{speed:34,life:5,k:2.4}});bigRing(1);},trucks:(K,S)=>[Object.assign(thru(K,{}) [0])],each:(K,s)=>crown(K,0,s,0,{k:1.6}),cam:(K,T,s)=>({eye:[15-20*s5(s/2.6),1.1+15*s5(s/2.3),Z+19+16*s5(s/2.6)],at:[16+7*s,1.5,Z-6*s],fov:.80})});
shot('gallop',t(37),t(38),{look:ni(PI),set:()=>[73.53,74.72].forEach((d,i)=>hit(d,30*(d-t(37))-10,Z+(i?9:-8),{ring:{speed:22,k:1.5,col:i?CO:TQ}})),trucks:()=>pack(0,Z,0,30,{w:.95,d:.8}),each:trails([TQ,CO,TQ,CO,TQ],{life:3.4,k:1.3}),cam:K.track((T,s)=>[-20-2*s,-9,4.6+1.0*s],[10,2,-.5],.74,{thump:.12,k:4})});
shot('claw',t(38),t(39),{look:ni(-PI/2+.4),near:.07,shutter:.6,trucks:()=>[{path:ring(0,Z,11,1.7,PI),slip:-.80,spin:15,paint:'#c04a30'}],each:(K,s,T)=>{trails([CO],{life:2.6,k:1.5})(K,s,T);halo([0,7.5,Z],7,.8,{dir:[0,1,0]});K.lampK=.7;},cam:K.track((T,s)=>[-5.6+.5*s,2.6,-.45],[-.4,-.4,-.05],.68,{thump:.16,k:9})});
shot('milky way',t(39),t(40),{look:ni(-PI/2),trucks:()=>[0,17,34,51,68].map((b,i)=>({path:go(-14,Z-150,0,17,s=>1.2*sin(s*.8+i),b),spin:3})),each:K=>{K.lampK=.35;},cam:(K,T,s)=>({eye:[0,1.4,Z],at:[-9+1.5*s,29,Z-150],fov:.62})});
/* the bass slides down, and so do they: a shining slope we have not seen before, and no end to it */
const VZ=-3400,bowl=(a,r)=>[r*cos(a),VZ-r*sin(a)],VR=()=>(K.PAN&&K.PAN.R)||170,valley=(glow,o={})=>put((K,s,T)=>K.PAN&&K.PAN.valley&&K.PAN.valley(Object.assign({T,glow:typeof glow==='function'?glow(T,s):glow},o)));
const into=(a,V,back,l=0)=>s=>{const r=VR()-14+back-V(s),p=bowl(a,r);return [p[0]+sin(a)*l,p[1]+cos(a)*l];};
const slide=s=>s<0?9*s:9*s+4.6*s*s;
shot('fall',t(40),80.92,{look:ni(PI/2+2.2,{flood:0,wet:0}),set:()=>valley(T=>Array.from({length:29},(_,i)=>i<12?.35*ss(t(40)+.1*(i%5),t(40)+1.4,T):0),{dim:1}),trucks:()=>[{path:into(2.2,slide,0),spin:1},{path:into(2.2,s=>slide(s-.35),5,4.6),spin:1}],each:K=>{K.lampK=.7;},cam:K.track((T,s)=>[-9.5+1.0*s,-2.6,2.3-.3*s],[9,.6,-1.2],(T,s)=>.70+.22*ss(0,1.9,s),{k:5})});
shot('deeper',80.92,t(42),{key:t(40),look:ni(PI/2+2.2,{flood:0,wet:0}),set:()=>valley(T=>{const g=Array(29).fill(0);[81.86,82.19,82.35].forEach((d,i)=>{g[[3,16,25][i]]=T<d-.03?0:ss(d-.03,d,T)*(.5+.9*exp(-(T-d)*2));});return g;},{dim:1}),trucks:()=>[{path:into(2.2,slide,0),spin:1},{path:into(2.2,s=>slide(s-.35),5,4.6),spin:1}],each:K=>{K.lampK=.6;},cam:K.track((T,s)=>[7.5-1.6*(s-2),3.4,-.35],[-.5,-1.5,.1],.70,{k:6,thump:.12})});

/* ==== 1:23  they write in the water ==== */
shot('three',t(42),t(43),{look:ni(PI/2,{LOOK:{hl:.7}}),set:()=>hit(t(42),0,Z-70,{k:1.2,ring:{speed:30,k:1.8}}),trucks:()=>[0,1,2].map(i=>({path:go(0,Z-66,-PI/2,30,s=>[0,-4.8,4.8][i],[0,2.5,2.5][i]),spin:9})),each:trails([MILK,TQ,CO],{life:2.6,k:1.4}),cam:(K,T,s)=>({eye:[2.4,.45,Z+1.5],at:[.4,1.6+1.2*ss(1.0,1.96,s),Z-30],fov:.62+.12*ss(.8,1.96,s)})});
const RS=[70,30,12/5,.40],ros=n=>Array.from({length:n},(_,i)=>({path:rosette(0,Z,...RS,i*2*PI/5),spin:9,slip:0}));
const rosLit=(k=1.3,life=9)=>(K,s,T)=>K.F.forEach((F,i)=>trail({id:'ro'+i,path:F.path,s0:s-life,s1:s,life,k,w:.5,col:i%2?CO:TQ}));
shot('writing',t(43),t(45),{look:ni(PI/2),pre:1,set:()=>[85.31,86.79].forEach((d,i)=>hit(d,0,Z,{ring:{speed:44,life:4,k:1.6,col:i?CO:TQ,w:.8}})),trucks:()=>ros(5),each:rosLit(1.5,12),cam:(K,T,s)=>({eye:[0,96+30*s5(s/4.2),Z+.1],fwd:[0,-1,0],up:[sin(.09*s),0,-cos(.09*s)],fov:.98,free:true})});
shot('inside',t(45),t(46),{key:t(43),look:ni(PI/2-.6),trucks:()=>ros(5),each:rosLit(1.5,9),set:()=>[89.23,90.20].forEach((d,i)=>hit(d,0,Z,{ring:{speed:30,life:3,k:1.4,col:i?CO:TQ}})),cam:(K,T,s)=>{const p=K.F[0].path(s+.55),q=K.F[0].path(s-.1);return {eye:[(p[0]*.86),1.1,(p[1]-Z)*.86+Z],at:[q[0],1.0,q[1]],fov:.86};}});
shot('rocks',t(46),t(48),{look:ni(PI/2),set:()=>put((K,s,T)=>{if(K.rock)[[-8,-26,1,.4,1.4],[9,-52,2,2,1.8],[-10,-84,0,1,1.6],[11,-112,3,4,2],[-7,-140,1,3,1.5]].forEach(([x,z,kind,yaw,k])=>K.rock({p:[x,0,Z+z],kind,yaw,s:k}));}),trucks:()=>[{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.5)),spin:9,slip:s=>-.20*cos(s*1.72+.5)},{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.1),9),spin:9,slip:s=>-.20*cos(s*1.72+.1)}],each:trails([TQ,CO],{life:3,k:1.4}),cam:K.track((T,s)=>[-19+1.0*s,.4*sin(s),3.1-.35*s],[14,0,-.2],.70,{k:3.2,thump:.12,car:1})});
shot('long night',t(48),96.64,{look:ni(-PI/2+.05,{LOOK:{hl:.9}}),trucks:()=>pack(0,Z-150,-PI/2,33,{w:.8,d:1.2}),each:(K,s,T)=>{K.lampK=.6+.7*K.thump(T);},cam:(K,T,s)=>({eye:[-1.6,.8,Z],at:[0,2.6,Z-110],fov:.17+.03*s})});
const G6=97.08,G7=101.00;
shot('crash',96.64,t(50),{key:G6,look:ni(PI/2+.2),set:()=>hit(G6,0,Z,{k:1.4,ring:{speed:26,k:2.2}}),trucks:(K,S)=>[one(G6,G6-.95,0,Z,-PI/2,27,{H:1.8,L:11,air:{nose:.12}})(K,S)],each:(K,s)=>crown(K,0,s,0,{k:1.6}),cam:(K,T,s)=>({eye:[-3.6-.3*s,.55,Z+13.5],at:[0,1.8-.4*ss(-.4,.2,s),Z],fov:.74})});
shot('night player',t(50),100.56,{look:ni(PI/2+.4),set:()=>put((K,s,T)=>{isle({p:[ISL[0]+16,0,ISL[1]-4],yaw:.2});drummer({p:[ISL[0]-3,0,ISL[1]+8],yaw:PI,T});halo([ISL[0]-3,3.4,ISL[1]-6],5.2,1.0,{dir:[0,0,1]});}),trucks:()=>[{path:still(60,Z+60),face:0,dark:true}],each:(K,s,T)=>{lens([ISL[0]-3,2,ISL[1]+8],4);},cam:(K,T,s)=>({eye:[-7.5+.9*s,1.5,Z-33],at:[-3.1,2.7,ISL[1]+8],fov:.48})});
shot('mirror pair',100.56,t(52),{key:G7,look:ni(PI/2),set:()=>{hit(G7,-9,Z,{ring:{speed:20,k:1.8}});hit(G7,9,Z,{ring:{speed:20,k:1.8,col:CO}});},trucks:(K,S)=>[one(G7,G7-.95,-9,Z,PI,24,{H:1.6,L:10})(K,S),one(G7,G7-.95,9,Z,0,24,{H:1.6,L:10})(K,S)],each:(K,s,T)=>{crown(K,0,s);crown(K,1,s);K.lampK=1-.8*ss(102,t(52),T);},cam:(K,T,s)=>({eye:[0,1.0+.5*s,Z+27+2.5*s],at:[0,2.6,Z],fov:.78})});

/* ==== 1:42  the ice, and its halo ==== */
const XT=[0,0,Z],XH=30,HR=15.5,HY=21,xk=(T)=>.75+.18*sin(2*PI*(T-t(52))/(2*BAR))+.5*K.thump(T);
const ice=(k=1,hk=1)=>put((K,s,T)=>{crystal({p:XT,h:XH,yaw:.4,k:k*xk(T)});halo([XT[0],HY,XT[2]],HR,hk*(1+.3*K.thump(T)),{dir:K.nrm([.22,1,.30])});});
shot('ice',t(52),t(54),{look:ni(-PI/2+.1),set:()=>ice(1,.9),trucks:()=>[{path:go(-13,Z+52,0,s=>3.4*s),spin:0}],each:(K,s,T)=>{K.lampK=.10;K.expo=.15+.85*ss(0,1.3,s);},cam:(K,T,s)=>({eye:[-7+1.1*s,1.35+.12*s,Z+88-4.2*s],at:[-1+.2*s,15.2,Z],fov:.62})});
shot('inside the ice',t(54),109.30,{look:ni(-PI/2-.5),set:()=>ice(1.15,1),near:.06,trucks:()=>[{path:go(-16,Z-15,0,s=>4.2*s),spin:0}],each:(K,s,T)=>{K.lampK=.5;lens([0,3,Z+1],3);},cam:(K,T,s)=>{const a=1.25-.13*s;return {eye:[cos(a)*15,1.0+.75*s,Z+sin(a)*15],at:[0,4.6+1.1*s,Z],fov:.78};}});
const LT=[109.34,109.66,109.84,110.15];
shot('five lamps',109.30,t(56),{look:ni(-PI/2+.3),set:()=>ice(1.2,1),pre:1,trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.42;return {path:still(cos(a)*22,Z+sin(a)*22),face:-a+PI*0,dark:false,lift:pump([110.15-109.30],.6)};}),each:(K,s,T)=>{K.lampK=0;[GAME.car,...K.list].forEach((c,i)=>{c.lampK=1;});K.lampK=.15+LT.reduce((k,d)=>k+.28*ss(d-.04,d+.02,T),0);},cam:(K,T,s)=>({eye:[-3+2*s,1.0+.7*s,Z+38-1.5*s],at:[0,6.5+1.5*s,Z],fov:.86})});

/* ==== 1:50  everything at once ==== */
shot('burst',t(56),t(57),{look:ni(-PI/2+.3),set:()=>{ice(1.6,1.6);hit(t(56),0,Z,{k:2,ring:{speed:46,life:5,k:3}});},trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.42;return {path:s=>{const r=22+launch(17,44)(s);return [cos(a)*r,Z+sin(a)*r];},face:-a,spin:s=>s<0?10:18*exp(-s)+4};}),each:(K,s,T)=>trails([TQ,CO,MILK,CO,TQ],{life:2.4,k:1.6})(K,s,T),cam:(K,T,s)=>({eye:[-3+4*s,2.4+10*s5(s/2.2),Z+40+13*s],at:[0,7-2.5*s,Z+4*s],fov:.90})});
shot('orbit',t(57),t(58),{look:ni(0),set:()=>{ice(1.3,1.2);[112.78,113.30,113.96].forEach((d,i)=>hit(d,0,Z,{ring:{speed:30,k:1.5,col:i%2?CO:TQ}}));},trucks:()=>flower(0,Z,21,1.02,5,.72,.4),each:trails([TQ,CO,MILK,CO,TQ],{life:4,k:1.4}),cam:(K,T,s)=>{const a=-1.02*s-.2;const b=.4+1.02*s+.62;return {eye:[cos(b)*27,1.3,Z+sin(b)*27],at:[cos(b-.75)*17,3.0,Z+sin(b-.75)*17],fov:.92};}});
/* between the ice and its ring */
const G8=116.71,F8=114.85,W8=[[F8-.1,1],[F8+.4,.62],[G8-.5,.62],[G8-.05,1]];
const tween=(K,S)=>[1,-1].map((q,i)=>{const j=K.jump({u:q*17,v:Z+q*9.6,yaw:i?PI:0,V:27,S:{key:G8,warp:W8},from:F8,H:2.7,L:14,col:i?CO:TQ,air:{g:17,lean:q*.0+.10}});put((K,s,T)=>j.ramp.push(1));return j;});
shot('between',t(58),G8,{key:G8,warp:W8,look:ni(-PI/2+.2),set:()=>ice(1.2,1.4),trucks:tween,cam:(K,T,s)=>({eye:[3-2*(T-t(58))*.5,1.1,Z+44-3*(T-t(58))],at:[0,8.4,Z],fov:.84})});
shot('back down',G8,t(60),{key:G8,look:ni(PI-.4),set:()=>{ice(1.2,1.3);hit(G8,17,Z+9.6,{k:1.5,ring:{speed:26,k:2.4}});hit(G8,-17,Z-9.6,{k:1.5,ring:{speed:26,k:2.4,col:CO}});},trucks:(K,S)=>tween(K,{}),each:(K,s)=>{crown(K,0,s,0,{k:1.5});crown(K,1,s,0,{k:1.5});},cam:K.track((T,s)=>[11.5-2.0*s,3.4,-.3],[-2,-1.5,.5],.78,{k:6,thump:.3})});

/* ==== 1:58  it lets go. From very high: rings inside rings ==== */
const AWAY=()=>[0,1,2,3,4].map(i=>{const a0=.4+i*2*PI/5;return {path:s=>{const r=24+7.5*s,a=a0+.42*s/(1+.10*s);return [r*cos(a),Z+r*sin(a)];},spin:4};});
shot('rings',t(60),t(62),{look:ni(PI/2),set:()=>{ice(1,1);hit(121.13,0,Z,{k:2,ring:{speed:95,life:5.5,k:2.6,w:1.4}});put((K,s,T)=>[46,78,122,180].forEach((r,i)=>mark({x:0,z:Z,r:r+2.2*s,w:.5+.25*i,glow:2.5,k:.8*ss(i*.45,i*.45+1.6,s)*(1-.15*i),col:i%2?CO:TQ,id:'rr'+i})));},trucks:AWAY,each:(K,s,T)=>{trails([TQ,TQ,CO,TQ,CO],{life:8,k:1.3,w:.5})(K,s,T);K.lampK=.8;},cam:(K,T,s)=>({eye:[0,150+34*s,Z+.1],fwd:[0,-1,0],up:[sin(.07*s),0,-cos(.07*s)],fov:.96,free:true})});
shot('lights out',t(62),t(64),{look:ni(-PI/2-.1),set:()=>ice(1,1),trucks:()=>[0,6.5,-6.5,13,-13].map((l,i)=>({path:go(-30+abs(l)*-.8,Z+58+l*.9,.12,s=>9*s-1.12*s*s*ss(0,1,s)),spin:0})),each:(K,s,T)=>{K.lampK=.5;[GAME.car,...K.list].forEach((c,i)=>{c.lampK=1;});K.lampK=.55*(1-ss(2.2,3.9,s));},cam:(K,T,s)=>({eye:[-16+1.6*s,1.4,Z+92-1.2*s],at:[-9+.5*s,10.5,Z],fov:.62})});
/* ==== 2:06  a last deep note, then only the flute: a truck driving in the stars ==== */
shot('stars',t(64),t(67),{look:ni(-PI/2),pre:1,set:()=>put((K,s,T)=>{if(T>126.0)wave(-8,Z-60,126.02,{speed:9,life:4,k:.7});}),trucks:()=>[{path:go(-34,Z-60,0,11),spin:1}],each:(K,s,T)=>{K.lampK=.22;K.expo=.55+.45*ss(0,1.2,s);trail({id:'st',path:K.F[0].path,s0:s-6,s1:s,life:6,k:.55});},cam:(K,T,s)=>({eye:[-14+5.4*s,1.6+.06*s,Z],at:[-22+9.2*s,6.2+.5*s,Z-60],fov:.66})});
shot('gather',t(67),133.89,{key:133.89,look:sky('blue',.0),set:()=>{},trucks:()=>[0,5.6,-5.6,11.2,-11.2].map((l,i)=>({path:go(0,Z,0,s=>(s<0?31*s-3.6*s*s:31*s),l,abs(l)*.7),spin:s=>9})),each:(K,s,T)=>{K.lampK=.6+.6*ss(-1.6,0,s);trails([MILK,TQ,CO,CO,TQ],{life:2})(K,s,T);},cam:K.track((T,s)=>[17-4.5*ss(-2,0,s),-3,.2+.4*ss(-2,0,s)],[-3,0,.4],.66,{thump:.12,k:5})});

/* ==== 2:14  first light. The ground has turned to steel ==== */
const onPan=o=>Object.assign({flood:0,wet:0},o);
const chord=(a,r0,V,l=0,back=0)=>go(...bowl(a,r0),a+PI,V,l,back);                         /* straight across the bowl, coming in from angle a at radius r0 */
shot('steel',133.89,t(69),{look:da(PI+.35,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),near:.08,trucks:()=>[{path:chord(.35,60,24),spin:5}],each:K=>{K.lampK=.5;},cam:K.track((T,s)=>[3.2-1.0*s,4.6,-.55],[.4,0,-.05],.70,{thump:.14,k:7})});
shot('domes',t(69),t(70),{look:da(PI/2+.2,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),trucks:()=>[{path:chord(2.0,75,24),spin:7},{path:chord(2.0,75,24,5.2,6),spin:7},{path:chord(2.0,75,24,-5.2,12),spin:7}],each:K=>{K.lampK=.5;},cam:K.track((T,s)=>[11.5-1.2*s,-4.6,-.1],[-3,0,.1],.66,{thump:.14,k:5})});
/* up the wall */
shot('wall',t(70),139.80,{key:139.80,look:da(-.4,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),trucks:()=>[0,5.4,-5.4].map((l,i)=>({path:s=>{const r=VR()-20+23*(s)-i*4,p=bowl(1.1,r);return [p[0]+sin(1.1)*l,p[1]+cos(1.1)*l];},spin:10})),cam:K.track((T,s)=>[-8.5,2.4,.4],[7,0,1.4],.78,{thump:.12,k:5})});
/* over the rim. Now we see it */
const G9=t(72),W9=[[139.8,.75],[140.3,.70],[141.2,.72],[141.66,1]];
const reveal=(K,S)=>{const a=1.1+PI,V=30,q=bowl(a,VR()-70),w=-K.clock({key:G9,warp:W9},139.92);return [{path:s=>{const p=go(...q,a+PI,s=>s<0?V*s:slow(V,20,.7)(s))(s);return p;},spin:4,air:[{a:-w,b:0,g:9.81,nose:-.05,nose1:-.02,lean:.05}]}];};
shot('reveal',139.80,G9,{key:G9,warp:W9,look:da(1.1,onPan()),set:()=>valley(T=>{const g=K.PAN.play(T,NOTES());return g;}),trucks:reveal,cam:(K,T,s,dt)=>K.track((T,s)=>[-13-7*ss(-1.5,0,s),3.5,4.0+6*ss(-1.6,0,s)],[16,0,-7],(T,s)=>.80+.18*ss(-1.6,-.2,s),{k:6})(K,T,s,dt)});
const notesOf=T=>K.PAN.play(T,NOTES());
const struck=(list,o={})=>T=>{const g=notesOf(T).map(v=>v*(o.tune??.5));for(const [i,d,k] of list){const a=T<d-.03?0:ss(d-.03,d,T)*(k||1)*exp(-Math.max(0,T-d)*(o.fade||1.1));g[i]=Math.max(g[i]||0,a);}return g;};
shot('lit',G9,144.60,{key:G9,look:da(1.1,onPan()),set:()=>valley(T=>{const g=struck([[K.PAN.near(...bowl(1.1+PI,VR()-70)),G9,1.8]],{fade:.5})(T);for(let i=0;i<29;i++)g[i]=Math.max(g[i],.55*ss(142.3+i*.055,142.7+i*.055,T));return g;}),trucks:(K)=>reveal(K),each:(K,s)=>crown(K,0,s,0,{k:.7}),cam:(K,T,s)=>{const c=bowl(1.1+PI,VR()-70),u=s5(s/3.1);return {eye:[c[0]-10-70*u,K.gy(...c)+4+165*u,c[1]+18+120*u],at:[c[0]*(1-u)+14*(1-u),K.gy(...c)*(1-u),mix(c[1],VZ,u)],fov:.86};}});
const ST=[144.67,144.87,145.00,145.16,145.32];
shot('ready',144.60,t(74),{key:t(74),look:da(1.1,onPan()),set:()=>valley(struck([[12,ST[0],1.2],[15,ST[1],1.2],[18,ST[2],1.2],[21,ST[3],1.2]])),pre:1,trucks:()=>[0,1,2,3,4].map(i=>{const p=bowl(PI/2+(i-2)*.16,96);return {path:still(...p),face:-PI/2-(i-2)*.05,lift:pump([ST[i]-t(74)],.7),spin:s=>12*ss(-.35,0,s)};}),each:(K,s,T)=>{K.lampK=.3+.8*ss(-1,0,s);},cam:(K,T,s)=>{const p=bowl(PI/2+.02,82);return {eye:[p[0]-6+1.5*s,K.gy(...p)+1.2,p[1]],at:[p[0]+4,K.gy(...bowl(PI/2,96))+1.6,p[1]-14],fov:.86};}});

/* ==== 2:26  the trucks play the pan ==== */
const FIN=[[148.11,0],[148.63,14],[149.10,7],[149.42,24],[152.03,4],[152.56,19],[153.03,9],[153.51,26],[155.97,2],[156.13,17],[156.95,11],[157.27,28],[159.88,6],[160.45,21]];
const lit=(fade=1.0)=>struck(FIN.map(([d,i])=>[i,d,1.7]).concat([[24,t(74),2]]),{fade,tune:.9});
const runs=()=>[0,1,2,3,4].map(i=>{const a=PI/2+i*2*PI/5;return {path:rosette(0,VZ,78,44,12/5,.33,a),spin:9};});
const runLit=(life=7,w=.6)=>(K,s,T)=>K.F.forEach((F,i)=>trail({id:'rl'+i,path:F.path,s0:s-life,s1:s,life,k:1.2,w,col:i%2?CO:TQ}));
shot('whole',t(74),t(76),{look:da(PI/2,onPan()),pre:1,set:()=>valley(lit()),trucks:runs,each:runLit(8),cam:(K,T,s)=>{const u=s5(s/4.4);return {eye:[20*sin(.2*s),300+60*u,VZ+130-40*u],at:[0,0,VZ+8],fov:.86,free:true};}});
shot('grooves',t(76),t(77),{key:t(74),look:da(.2,onPan()),set:()=>valley(lit()),trucks:runs,each:runLit(4,.3),cam:K.track((T,s)=>[-9.0,2.6,1.6],[8,-.6,.0],.78,{k:4,thump:.14})});
const J1=152.03,J2=155.97,J3=159.88;
const leapTo=(G,i,yaw,V,from=1.25,o={})=>(K,S)=>{const p=K.PAN.valleyAt(i),j=K.jump(Object.assign({u:p[0],v:p[2]??p[1],yaw,V,S:{key:G},from:G-from,H:2.2,L:12},o));put((K,s,T)=>j.ramp.push(1));return j;};
shot('play',t(77),t(78),{key:J1,look:da(PI-.3,onPan()),set:()=>valley(lit()),trucks:(K,S)=>[leapTo(J1,4,.4,26)(K,S)],each:(K,s)=>crown(K,0,s,0,{k:.6}),cam:(K,T,s)=>{const p=K.PAN.valleyAt(4),y=K.gy(p[0],p[2]??p[1]);return {eye:[p[0]+15,y+1.0,(p[2]??p[1])+2],at:[p[0],y+2.0,p[2]??p[1]],fov:.80};}});
shot('bank',t(78),t(79),{look:da(PI/2+.9,onPan()),set:()=>valley(lit()),trucks:()=>[0,1,2].map(i=>({path:ring(0,VZ,VR()-26-i*4.5,-.19,.6+i*.06),spin:8})),each:runLit(3,.3),cam:K.track((T,s)=>[-10,-5.5,1.6],[7,1.5,-.2],.78,{k:4,thump:.12})});
shot('cross2',t(79),t(80),{key:J2,look:da(PI/2,onPan()),set:()=>valley(lit()),trucks:(K,S)=>{const p=K.PAN.valleyAt(24),z=p[2]??p[1];return [[0,1],[PI,-1]].map(([yaw,q],i)=>{const j=K.jump({u:p[0]+q*8,v:z+q*-1.7,yaw,V:25,S:{key:J2},from:J2-1.25,H:2.0,L:11,col:i?CO:TQ,air:{g:i?7.6:15,lean:.1}});put((K,s,T)=>j.ramp.push(1));return j;});},each:(K,s)=>{crown(K,0,s,0,{k:.6});crown(K,1,s,0,{k:.6});},cam:(K,T,s)=>{const p=K.PAN.valleyAt(24),z=p[2]??p[1];return {eye:[p[0]+1.5*s,K.gy(p[0],z+24)+1.2,z+25],at:[p[0],3.6,z],fov:.86};}});
/* and it is not the only one */
shot('orchestra',t(80),t(81),{look:da(PI/2+.25),set:()=>{valley(lit());put((K,s,T)=>K.PAN&&K.PAN.field&&K.PAN.field({T}));},trucks:()=>pack(-40,VZ+330,0,30,{n:5,w:.8}),each:trails([TQ,CO,TQ,CO,TQ],{life:3}),cam:(K,T,s)=>({eye:[-60+9*s,3.5+5*s,VZ+430],at:[10+4*s,38,VZ],fov:.88})});
shot('all of it',t(81),t(82),{key:J3,look:da(PI/2),set:()=>{valley(lit(.8));put((K,s,T)=>K.PAN&&K.PAN.field&&K.PAN.field({T}));},trucks:runs,each:runLit(8),cam:(K,T,s)=>({eye:[-60+10*s,210+26*s,VZ+430+18*s],at:[0,30+10*s,VZ-260],fov:.92,free:true})});

/* ==== 2:41  morning. The drum gets small again ==== */
shot('centre',t(82),t(84),{look:da(PI/2,onPan()),pre:1,set:()=>valley(T=>notesOf(T).map(v=>v*.9)),trucks:()=>[{path:still(0,VZ),face:PI/2}],each:(K,s,T)=>{K.lampK=.5*(1-ss(1.5,3.4,s));},cam:(K,T,s)=>({eye:[0,9+250*Math.pow(s5(s/4.05),1.5),VZ+.1],fwd:[0,-1,0],up:[sin(.05*s),0,-cos(.05*s)],fov:.86,free:true})});
shot('end',t(84),K.END,small(da(PI/2+.2),0,{yaw:0,each:(K,s,T)=>{K.expo=1-ss(4.6,6.6,s);lens(s=>[PP[0],PP[1]-.1,PP[2]],5);},cam:(K,T,s)=>{const u=s5(s/5.2);return {eye:[PP[0]-.55*u,PP[1]+.92-.42*u,PP[2]+.02+1.25*u],at:[PP[0]+.05*u,PP[1]-.13+.20*u,PP[2]-.25*u],up:[0,u,-1+u*.999],fov:.72,free:true};}}));

/* what the last step writes over the pictures, and where the black bars close in */
K.WORDS={name:'PAN',end:K.END,title:{text:'PAN',a:t(3,.4),b:t(4)-.42,out:t(4)+.9,y:.50},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:168.7,b:171.7,y:.5},silences:[[Q1,E1],[139.8,G9]],bar:.115};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
