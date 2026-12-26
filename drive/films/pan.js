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
const Z=-17000,VZ=-13000;                                          /* the middle of the salt: nothing but mirror to the horizon; and where the steel valley lies */
K.open=()=>K.sky.load(['dusk','ember','blue','night','dawn']);
DEVW.off.far=1;                                                    /* the game's far hills: gone */
K.PAN.move(0,VZ);
const NOTES=()=>K.song?K.song.tune:[];                             /* what the steel drum plays, [time,strength,midi] */
const DRUMS=(a,b,min=.6)=>K.hits.filter(h=>h[0]>=a-.02&&h[0]<b&&h[1]>=min);

/* ---------- light. A sky picture, and where its sun stands (yaw: 0 east, + toward north) ---------- */
const sky=(name,az,o={})=>Object.assign({sky:name,sunAz:az,wet:1,flood:1,lamps:true,pods:.3,film:1},o,{LOOK:Object.assign({hl:.35},o.LOOK||{})});
const du=(az,o)=>sky('dusk',az,o),em=(az,o)=>sky('ember',az,o),bl=(az,o)=>sky('blue',az,o),ni=(az,o)=>sky('night',az,o),da=(az,o)=>sky('dawn',az,Object.assign({film:{streak:0}},o));

/* seen from above, water shows its floor. Not here: the sky stays in it, and the trucks drive in the sky */
const TOP=(m=14)=>({flood:{mirror:m,ripple:.5}}),top=(l,m)=>Object.assign(l,TOP(m));

/* ---------- roads. s is the stunt clock, 0 on the drum ---------- */
const go=(u,v,yaw,V,lat=0,back=0)=>s=>{const d=(typeof V==='function'?V(s):V*s)-back,l=typeof lat==='function'?lat(s):lat;return [u+cos(yaw)*d+sin(yaw)*l,v-sin(yaw)*d+cos(yaw)*l];};
const ring=(u,v,R,om,ph)=>s=>[u+R*cos(ph+om*s),v+R*sin(ph+om*s)];   /* + is clockwise from above */
const still=(u,v)=>()=>[u,v];
const calm=(m=14,r=.12)=>({flood:{mirror:m,ripple:r}});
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
/* the parts, with what this film always wants from them */
const halo=(p,r,k,o={})=>K.halo(Object.assign({p,r,k,w:.045+.0022*r,dir:[0,1,0],col:TQ},o));
const wave=(x,z,T0,o={})=>K.ripple(x,z,T0,Object.assign({speed:14,col:TQ,k:1,life:2.6,tail:2.6,y:-.04},o));
const mark=o=>K.mark(Object.assign({col:TQ,k:1,w:.25},o));
const trail=o=>K.trail(Object.assign({col:TQ,k:1,w:.22,life:3.5},o));
/* light behind every truck of the shot, from s0 to now; cols: a colour each */
const trails=(cols=[TQ,CO,TQ,CO,TQ],o={})=>(K,s)=>K.F.forEach((F,i)=>{const c=cols[i%cols.length];if(c)trail(Object.assign({id:'tr'+i,path:F.path,s0:s-(o.life||3.5),s1:s,col:c},o));});
/* a landing: the ring of light (the crown of water comes by itself, from the flood) */
const hit=(T0,x,z,o={})=>{const k=o.k??1;put((K,s,T)=>{if(T>=T0-.02)wave(x,z,T0,Object.assign({k:1.3*k,life:3.2},o.ring||{}));});return T0;};
const W0=-.06;                                                     /* the water */
const isle=o=>K.isle(Object.assign({T:K.T},o,{p:[o.p[0],W0,o.p[2]]})),drummer=o=>K.drummer(Object.assign({T:K.T,notes:NOTES()},o,{p:[o.p[0],W0,o.p[2]]}));
const crystal=o=>K.crystal(Object.assign({},o,{p:[o.p[0],undefined,o.p[2]]}));
const lens=(focus,blur=5,o={})=>{K.lens=Object.assign({focus,blur},o);};
/* a lamp behind and above a truck, so that at night its edge stands out against the sky */
const edge=(k=1,o=[-1.5,3.6,-4.8],list)=>K.F.forEach((F,i)=>{if(list&&!list.includes(i)||K.lamps.length>7)return;K.lamps.push({p:K.add(K.car(i).p,o),r:11,col:TQ.map(v=>v*3*k),type:0});});
const sway=(T,k=0)=>K.noise(T*.45,k);

/* ==== 0:00  a steel drum, alone. Real size, close enough to touch ==== */
const PP=[0,1.02,Z];                                               /* the small pan: the middle of its bowl's rim */
const far1=()=>[{path:still(-60,Z-46),face:.3,dark:false}];
/* nobody holds a mallet: it plays by itself, and we only learn later what is playing it */
const small=(look,T0,o={})=>Object.assign({look,pre:.6,trucks:far1,set:()=>put((K,s,T)=>{const O={at:PP,yaw:o.yaw??.35,tilt:o.tilt??.10,glow:K.PAN.play(T,NOTES()),gain:o.gain??1.7};K.PAN.small(O);})},o);
shot('skin',0,t(1),small(du(PI/2+.25),0,{each:(K,s,T)=>{K.expo=ss(0,.35,T);lens([PP[0]+.02,PP[1]-.10,PP[2]-.02],9);},near:.012,
  cam:(K,T)=>({eye:[PP[0]-.30+.045*T,PP[1]+.055+.004*T,PP[2]+.26-.022*T],at:[PP[0]+.10,PP[1]-.115,PP[2]-.12],fov:.52,free:true})}));
shot('sticks',t(1),t(2),small(du(PI/2+.25),0,{near:.012,each:(K,s,T)=>{lens([PP[0],PP[1]-.1,PP[2]],7);},
  cam:(K,T,s)=>({eye:[PP[0]+.52-.05*s,PP[1]+.20+.012*s,PP[2]+.44],at:[PP[0]-.02,PP[1]-.085,PP[2]-.03],fov:.46,free:true})}));
shot('rim',t(2),t(3),small(du(PI/2+.05),0,{near:.012,trucks:()=>[{path:go(-26,Z-70,0,5),dark:false}],each:(K,s,T)=>{lens([PP[0],PP[1],PP[2]+.2],7);},
  cam:(K,T,s)=>({eye:[PP[0]-.20+.05*s,PP[1]+.105,PP[2]+.78-.03*s],at:[PP[0]+.0,PP[1]+.035,PP[2]-.2],fov:.60,free:true})}));
shot('name',t(3),t(4),small(top(du(PI/2)),0,{near:.012,each:(K,s,T)=>{lens([PP[0],PP[1]-.12,PP[2]],4);},
  cam:(K,T,s)=>{const h=.95+1.15*s5(s/1.9);return {eye:[PP[0],PP[1]+h,PP[2]+.02],fwd:[0,-1,0],up:[sin(.10*s),0,-cos(.10*s)],fov:.72,free:true};}}));

/* ==== 0:08  the bass comes in, and a wheel comes into the water ==== */
shot('wheel',t(4),t(5),{look:du(PI/2+.5),near:.05,trucks:()=>[{path:go(0,Z,0,launch(5.2,30)),face:0,spin:s=>s<0?0:3*exp(-s*2)}],each:(K,s,T)=>{K.lampK=.5;lens(()=>K.add(K.car(0).p,[1.3,-.6,.9]),8);},
  cam:(K,T,s)=>({eye:[3.4+.5*s,.24,Z+3.9-.25*s],at:[1.9+launch(5.2,30)(s)*.55,.62,Z+.6],fov:.52})});
shot('alone',t(5),t(6),{look:du(PI/2+.10),trucks:()=>[{path:go(-13,Z-120,0,13.5),spin:2}],each:K=>{K.lampK=.7;},cam:(K,T,s)=>({eye:[0,1.5+.10*s,Z],at:[1.5+1.2*s,5.6,Z-120],fov:.27})});
/* the world the wrong way up: what we take for the sky is the water. Then a truck runs through it, and it breaks */
shot('under',t(6),t(7),{flip:true,look:du(PI/2-.12,{flood:{ripple:.35,rims:.6}}),near:.06,set:()=>{put((K,s,T)=>halo([9,9,Z-58],6,.9*ss(.1,1.0,s),{dir:K.nrm([.15,.25,1])}));},trucks:()=>[{path:go(-15,Z-9.5,0,16),spin:3}],each:(K,s)=>{K.lampK=.6;},
  cam:(K,T,s)=>({eye:[0,1.15,Z],at:[3-1.2*s,-3.8,Z-40],up:[.05-.03*s,1,0],fov:.80})});
shot('run',t(7),t(8),{look:du(PI/2+.55,{flood:{mist:.2},LOOK:{hl:.6},film:{glare:3}}),key:t(8),trucks:()=>[{path:go(0,Z-3.9,-PI/2,s=>s<0?26*s-3.2*s*s:26*s),spin:9}],each:(K,s,T)=>{K.lampK=.25+.2*ss(-1.2,0,s);K.expo=1-.30*ss(-1.5,-.1,s);},
  cam:(K,T,s)=>({eye:[1.55,.62,Z],at:[.3,1.25+.5*ss(-2,0,s),Z-30],fov:mix(.26,.46,ss(-1.5,0,s))})});

/* ==== 0:16  the drop. Four gaps in the bass, four flights ==== */
const F1=17.23,G1=t(9,1),F2=21.19,G2=t(11,1),F3=24.91,G3=t(13,1),F4=29.02,G4=t(15,1);
const one=(G,F,u,v,yaw,V,o={})=>(K,S)=>{const S1={key:G,warp:o.warp},j=K.jump(Object.assign({u,v,yaw,V,S:S1,from:F,H:1.9,L:11.5},o));if(j.ramp)put((K,s,T)=>j.ramp.push(o.glow?o.glow(s,T):1));return j;};
/* past the lens in a sheet of water, along beside it, and up the steel */
shot('drop',t(8),17.62,{key:G1,look:du(-PI/2-.35,{flood:{spray:.4,mist:.3}}),set:()=>hit(16.10,-27*(G1-16.10),Z,{ring:{speed:34,k:2,life:3}}),trucks:(K,S)=>[one(G1,F1,0,Z,0,27)(K,S)],each:(K,s,T)=>{K.lampK=.6;K.expo=1+.22*exp(-Math.max(0,T-t(8))*2.5);},cam:K.track((T,s)=>[2.8-1.5*(s+2.4),-7.6-1.4*(s+2.4),-.55],[1.2,0,.35],.74,{thump:.14,k:7})});
shot('fly1',17.62,t(9,2.1),{key:G1,look:du(PI-.06),trucks:(K,S)=>[one(G1,F1,0,Z,0,27,{ramp:false})(K,S)],set:()=>hit(G1,0,Z,{ring:{speed:9,k:1.6}}),each:(K,s)=>{K.L.flood={mist:ss(-.15,.1,s)};K.lampK=.35;K.floodHit(0,Z,2.5,0);},cam:K.stand([15.5,1.0,Z+3.1],(T,s)=>.34+.44*ss(-.8,.3,s),{k:15,up:.0,hand:.03,thump:.25})});
shot('ring1',t(9,2.1),t(10),{key:G1,look:du(PI/2,{flood:{mirror:8,ripple:.5,mist:0,spray:.5}}),set:()=>hit(G1,0,Z,{ring:{speed:9,k:1.6}}),trucks:(K,S)=>[one(G1,F1,0,Z,0,27)(K,S)],cam:(K,T,s)=>({eye:[3*s,20+8*s,Z+26],at:[7+5*s,0,Z+3],fov:.86})});
shot('tyre',t(10),F2,{look:du(PI/2+.2,{flood:{spray:.6,mist:1.5}}),near:.06,shutter:.6,trucks:()=>[{path:go(0,Z,0,27),spin:7}],each:K=>{K.lampK=.4;K.expo=.9;},cam:K.bolt((T,s)=>[-.55+.55*s,-.42+.05*s,2.25-.40*s],[2.1,-.70,.95],.80)});
/* across the sun, in one breath */
shot('sun',F2,t(11,2),{key:G2,look:du(PI/2+.122),set:()=>hit(G2,4,Z-112),trucks:(K,S)=>[one(G2,F2,4,Z-112,0,25,{H:2.3,L:12.5,air:{nose:.12,lean:.05}})(K,S)],each:K=>{K.lampK=.5;},cam:(K,T,s)=>({eye:[0,.50,Z],at:[-11+7*(s+1.31),3.9,Z-112],fov:.235})});
shot('out',t(11,2),t(12),{key:G2,look:du(PI/2-.5,{flood:{spray:.5,mist:.3}}),set:()=>hit(G2,4,Z-150),trucks:(K,S)=>[one(G2,F2,4,Z-150,0,25,{H:2.3,L:12.5})(K,S)],cam:K.track((T,s)=>[-6.4+1.1*s,3.2,-.35],[2,-.4,.15],.70,{thump:.14,k:6})});
/* a second truck: teal. They cross, one over the other */
shot('two',t(12),F3,{key:G3,look:du(.42),trucks:()=>[{path:go(0,Z,0,24),spin:7},{path:go(0,Z,0,24,s=>-4.3+.3*sin(s*3),s=>0),spin:7}].map((d,i)=>{if(i)d.path=go(0,Z,0,s=>24*s+ -3.6+2.2*ss(-2.5,-1.4,s),s=>-4.4);return d;}),each:K=>{K.lampK=.3;},cam:K.track((T,s)=>[9.2-1.1*(s+2.4),-1.2,-.42],[0,-1.8,.25],.62,{thump:.12})});
const crossing=(G,F,V1=22,V2=22,q={})=>(K,S)=>[one(G,F,10,Z-2.6,0,V1,Object.assign({H:2.0,air:{g:18,lean:-.12}},q))(K,S),one(G,F,-10,Z+2.6,PI,V2,Object.assign({H:1.5,air:{g:6,lean:.10}},q))(K,S)];
shot('cross',F3,t(13,2),{key:G3,look:du(PI/2+.04),set:()=>{hit(G3,10,Z-2.6);hit(G3,-10,Z+2.6,{ring:{col:CO}});},trucks:crossing(G3,F3),each:K=>{K.floodHit(10,Z-2.6,2,0);K.floodHit(-10,Z+2.6,2,0);},cam:(K,T,s)=>({eye:[1.6*sway(T),.75,Z+27-1.6*(s+1.5)],at:[0,3.1,Z],fov:.80})});
shot('meet',t(13,2),t(14),{key:G3,look:top(du(PI/2)),set:()=>{hit(G3,10,Z-2.6,{ring:{speed:13,k:1.6}});hit(G3,-10,Z+2.6,{ring:{speed:13,k:1.6,col:CO}});},trucks:crossing(G3,F3,22,22,{ramp:false}),each:K=>{K.lampK=.25;},cam:(K,T,s)=>({eye:[0,30+7*(s-.5),Z+.1],fwd:[0,-1,0],up:[sin(.3+.22*s),0,-cos(.3+.22*s)],fov:.86,free:true})});
shot('toward',t(14),F4,{key:G4,look:du(PI-.5,{flood:{spray:.35,mist:.2}}),set:()=>put((K,s,T)=>halo([150,40,Z],36,ss(-2.6,-1.6,s),{dir:[1,0,0],w:.30,lamp:0})),trucks:(K,S)=>[one(G4,F4,0,Z,0,27,{H:2.1})(K,S)],each:(K,s)=>{K.lampK=.6;},cam:K.track((T,s)=>[-8.6+.7*(s+2.4),1.0,1.7],[6,-.2,.9],.72,{thump:.12})});
/* from straight above: it lands in the middle of its own note, and older notes are still glowing round it */
shot('from above',F4,t(16),{key:G4,look:top(du(PI/2)),set:()=>{hit(G4,0,Z,{ring:{speed:12,k:1.8,life:4}});put((K,s,T)=>{const k=ss(G4+.1,G4+1.2,T);[[34,20,17,11,.5],[-30,26,15,10,2.4],[2,-36,18,12,0]].forEach(([x,z,a,b,r],i)=>mark({x,z:Z+z,a,b,rot:r,w:.35,glow:1.6,col:i===1?CO:TQ,k:.55*k,id:'old'+i}));});},trucks:(K,S)=>[one(G4,F4,0,Z,0,27,{H:2.1})(K,S)],
  each:K=>{K.lampK=.25;},cam:(K,T,s)=>({eye:[-29+31*ss(-1.31,.5,s),19+44*s5((s+.2)/1.75),Z+.1],fwd:[0,-1,0],up:[sin(.16*s),0,-cos(.16*s)],fov:.80,free:true})});

/* ==== 0:32  the pack ==== */
const PACK=[[0,0],[8,5],[8,-5],[16,10],[16,-10]],pack=(u,v,yaw,V,o={})=>PACK.slice(0,o.n||5).map(([b,l],i)=>Object.assign({path:go(u,v,yaw,V,s=>l*(o.w||1)+(o.sw??.5)*sin(s*1.9+i*1.7),b*(o.d||1)),spin:o.spin||8},o.x?o.x(i):{}));
shot('pack',t(16),t(17),{look:du(PI/2+.62,{LOOK:{hl:.7},film:{glare:3}}),trucks:()=>pack(0,Z-70,-PI/2,27,{w:.9,d:.7}),each:K=>{K.lampK=.3+.2*K.thump(K.T);},cam:(K,T,s)=>({eye:[1.5,1.0,Z],at:[0,3.0-.8*s,Z-60],fov:.22+.12*s})});
const weave=(u,v,yaw,V,A,P,n=3)=>Array.from({length:n},(_,i)=>{const ph=i*2*PI/n,p=go(u,v,yaw,s=>V*s+4.6*cos(2*PI*s/P+ph),s=>A*sin(2*PI*s/P+ph));return {path:p,spin:9,slip:s=>-.24*cos(2*PI*s/P+ph)};});
shot('weave',t(17),t(18),{look:top(du(-PI/2),8),trucks:()=>weave(0,Z,PI/2,26,5.2,2*BAR),each:(K,s,T)=>{K.lampK=.3;trails([TQ,MILK,CO],{life:3.2,k:1.2})(K,s,T);},cam:(K,T,s)=>({eye:[3*sin(s*.5),16+1.5*s,Z-28-26*s],at:[0,0,Z+12-26*s],fov:.74})});
shot('sheet',t(18),t(19),{look:du(PI/2-.25,{flood:{spray:.5,mist:1.5}}),near:.08,shutter:.6,trucks:()=>[{path:go(0,Z,PI,31),spin:8},{path:go(0,Z,PI,31,s=>5.2-.5*s,s=>0),spin:8}].map((d,i)=>{if(i)d.path=go(0,Z,PI,s=>31*s+11-3*s,-5.6);return d;}),each:K=>{K.lampK=.6;},cam:K.track((T,s)=>[-2.0+2.4*s,5.4,-.70],[1.1,-2.5,.10],.80,{thump:.14,k:7})});
const flower=(u,v,R,om,n=5,sl=.80,ph=0)=>Array.from({length:n},(_,i)=>({path:ring(u,v,R,om,ph+i*2*PI/n),slip:-sl*Math.sign(om),spin:13}));
shot('flower',t(19),t(20),{look:top(em(PI/2)),set:()=>[0,.22,.44].forEach((d,i)=>hit(38.20+d,0,Z,{ring:{speed:16,k:[1.6,.8,.4][i],tail:.9}})),trucks:()=>flower(0,Z,12.5,1.12),each:(K,s,T)=>{K.lampK=.35;trails([TQ,TQ,CO,TQ,CO],{life:1.1,k:1.2})(K,s,T);},cam:(K,T,s)=>{const u=s5(cl(s/1.8,0,1));return {eye:[8-8*u,17+22*u,Z],fwd:[0,-1,0],up:[cos(.4+s*.40),0,sin(.4+s*.40)],fov:.80,free:true};}});
/* somebody is playing on the rocks */
const ISL=[0,Z-52];
shot('isle',t(20),t(21),{look:em(PI/2+.03),set:()=>put((K,s,T)=>{isle({p:[ISL[0]+10,0,ISL[1]],yaw:.2});drummer({p:[-11,0,Z-24],yaw:0,T});}),trucks:()=>pack(-6,Z-38,0,19,{n:3,w:.45}),each:K=>{K.lampK=.8;},cam:(K,T,s)=>({eye:[-5+1.6*s,1.3,Z],at:[-3+1.2*s,6.0,Z-52],fov:.50})});
/* three in a row, a drum each */
const D3=[42.11,42.66,43.11];
shot('trio',t(21),t(22),{key:D3[0],look:em(PI+.05),set:()=>D3.forEach((d,i)=>hit(d,0,Z+[5.5,0,-5.5][i],{ring:{col:i===1?CO:TQ}})),trucks:(K,S)=>[0,1,2].map(i=>one(D3[0],D3[0]-1.12,0,Z+[5.5,0,-5.5][i],0,27,{late:D3[i]-D3[0],H:1.7,W:4.2,air:{lean:[-.08,0,.08][i]}})(K,S)),cam:(K,T,s)=>({eye:[22-1.6*s,.7,Z-9],at:[0,2.3,Z-1],fov:.66})});
shot('gone',t(22),t(23),{look:em(PI/2),set:()=>{put((K,s,T)=>crystal({p:[95,0,Z-800],h:34,yaw:.3,k:2.4*ss(-.2,1.4,s)}));},trucks:()=>pack(0,Z-6,PI/2,29,{w:.75,d:.75}),each:(K,s,T)=>{trails([TQ,CO,TQ,CO,TQ],{life:2.4,k:.9})(K,s,T);},cam:(K,T,s)=>({eye:[-2,1.2+5.5*s5(s/2.1),Z+4],at:[14,5.0+1.0*s,Z-120],fov:.50-.05*s})});

/* ==== 0:45  the blue hour. Everything grows quiet ==== */
shot('settle',t(23),t(24),{look:em(PI/2-.3,{flood:{ripple:.25}}),set:()=>{put((K,s,T)=>{halo([1.5,9,Z-62],8,1.1*ss(-.1,1.1,s),{dir:K.nrm([.15,.8,.6])});});},trucks:()=>[{path:still(40,Z+60),face:0,dark:true}],each:(K,s,T)=>{[[45.22,-2.6,8],[45.38,.8,10],[45.54,2.6,7],[46.52,-.6,8.5]].filter(n=>n[0]<=T).forEach(n=>wave(n[1],Z-n[2],n[0],{speed:2.2,life:2.6,k:1.6,w:.10}));},cam:(K,T,s)=>({eye:[-1+.5*s,1.25,Z],at:[1,-1.2+.2*s,Z-22],fov:.80})});
shot('player',t(24),t(26),{look:bl(PI/2+.1),set:()=>put((K,s,T)=>{isle({p:[50,0,Z-120],yaw:.2});drummer({p:[-3,0,Z-44],yaw:PI,T,look:.25});halo([2,8,Z-78],9,.8*ss(.2,2,s),{dir:K.nrm([.1,1,.35])});}),trucks:()=>[{path:still(60,Z+60),face:0,dark:true}],each:(K,s,T)=>{lens([-3,2,Z-44],5);},cam:(K,T,s)=>({eye:[-8+1.0*s,1.7,Z-32],at:[-3.6+.3*s,2.25,Z-44],fov:.44})});
/* lamps come on, one drum each, then it wakes */
const LD=[t(26,1),t(26,2.6),54.39,54.88,55.19];
shot('wake',t(26),t(28),{look:bl(PI/2+.35),pre:1.5,trucks:()=>[{path:still(0,Z),face:-PI/2-.05,lift:pump([54.39-t(26),55.19-t(26)],.22),spin:s=>10*ss(54.9-t(26),55.3-t(26),s)}],each:(K,s,T)=>{let k=.005;LD.forEach((d,i)=>{k+=[.12,.15,.35,.25,.6][i]*(ss(d-.05,d+.03,T)+.6*(T>d?exp(-(T-d)*5):0));});K.lampK=k;lens(()=>K.car(0).p,5);},cam:(K,T,s)=>({eye:[-3.4+.55*s,.85+.05*s,Z+7.6-.35*s],at:[.3,1.05,Z],fov:.56})});
shot('go',t(28),t(29),{look:bl(-PI/2+.2),trucks:()=>pack(0,Z,PI/2,s=>launch(10,40)(s+.25)-.3,{n:3,w:1.15,d:.8,spin:14,sw:0,x:()=>({face:PI/2})}),each:(K,s,T)=>{trails([TQ,CO,TQ],{life:3,k:1.1})(K,s,T);K.lampK=mix(.3,.75,ss(0,.8,s));K.expo=mix(.40,1,ss(.05,1.15,s));},cam:K.track((T,s)=>[10.5-2.2*s,-2.6,-.35],[-2,0,.1],.66,{thump:.16,k:6})});
shot('skim',t(29),t(30),{look:bl(PI/2),near:.06,shutter:.6,trucks:()=>[{path:go(0,Z,PI/2,30,s=>1.2*sin(s*2)),spin:6},{path:go(0,Z,PI/2,30,s=>4.6-1.2*sin(s*2),s=>0),spin:6}].map((d,i)=>{if(i)d.path=go(0,Z,PI/2,s=>30*s+5+3.8*s,s=>4.4);return d;}),each:(K,s,T)=>{trails([null,TQ],{life:2.2,k:1.3})(K,s,T);},cam:K.bolt([2.6,-.48,-1.3],[12,-.55,.6],.86,{level:.8})});
/* one truck draws a circle, and closes it */
const RD=10.5,OM=2*PI/(t(31)-t(30));
shot('compass',t(30),t(31),{look:bl(PI/2+.6),trucks:()=>[{path:ring(0,Z,RD,OM,-PI/2),slip:-.62,spin:14}],each:(K,s,T)=>{K.lampK=mix(.35,1,ss(.75,1.2,s));const a=-PI/2;trail({id:'c',path:ring(0,Z,RD,OM,a),s0:Math.max(0,s-9),s1:s,life:9,k:1.5});},cam:(K,T,s)=>{const a=PI/2+.30*s;return {eye:[cos(a)*(23-2*s),1.0+9.5*s5(s/2.2),Z+sin(a)*(23-2*s)],at:[0,.8-2.4*ss(.9,1.8,s),Z],fov:.72};}});
shot('closed',t(31),t(32),{key:62.28,look:top(bl(PI/2)),set:()=>{[0,.22,.44].forEach((d,i)=>hit(62.28+d,0,Z,{ring:{speed:20,k:[1.8,.9,.45][i],tail:.9}}));put((K,s,T)=>mark({x:0,z:Z,r:RD,w:.32,glow:1.5,k:1.3-.5*ss(t(31),62.2,T)+1.2*(T>62.28?exp(-(T-62.28)*3):0),id:'ring'}));},trucks:()=>[{path:go(0,Z,PI/4,24,1.8),spin:6},{path:go(0,Z,PI/4+PI,24,1.8),spin:6}],each:(K,s,T)=>{K.lampK=.4;trails([MILK,CO],{life:1.8})(K,s,T);},cam:(K,T,s)=>({eye:[0,27+3*s,Z+.1],fwd:[0,-1,0],up:[sin(.2*s),0,-cos(.2*s)],fov:.82,free:true})});
shot('beams',t(32),t(33),{look:bl(PI/2,{LOOK:{hl:.8},film:{glare:3},fogDen:.0004}),near:.08,trucks:()=>pack(0,Z-52,-PI/2,30,{w:1,d:.6}),each:(K,s,T)=>{K.lampK=.35+.25*K.thump(T);trails([TQ,CO,TQ,CO,TQ],{life:2.5})(K,s,T);},cam:(K,T,s)=>({eye:[2.5,.55,Z],at:[.6,1.9,Z-40],fov:.62})});
const G5=65.68;
shot('hop',t(33),t(34),{key:G5,look:bl(PI/2-.1),set:()=>{hit(G5,0,Z-24);},trucks:(K,S)=>[one(G5,G5-.95,0,Z-24,PI,24,{H:1.5,L:10,air:{lean:.1}})(K,S)],cam:(K,T,s)=>({eye:[-7,.6,Z-8+.8*s],at:[2-16*ss(-.5,1.4,s),2.2-.8*ss(-.6,.4,s),Z-24],fov:.80})});

/* ==== 1:08  the bass stops. A flute, a ring of light standing on the water, and one long breath through it ==== */
const Q1=68.30,E1=t(36),W1=[[Q1-.2,1],[Q1+.45,.46],[E1-.7,.46],[E1-.08,1]],HP=[0,Z];
const thru=(K,S)=>{const j=K.jump({u:15,v:Z,yaw:0,V:25,S:{key:E1,warp:W1},from:Q1,H:2.6,L:14,W:5,air:{nose:.10,g:12.5}});put((K,s,T)=>j.ramp.push(1));return [j];};
const bigRing=(k=1)=>put((K,s,T)=>halo([4.0,3.4,Z],6.4,k*(1+.25*K.thump(T)),{dir:[1,0,0]}));
shot('gate',t(34),Q1,{key:E1,warp:W1,look:bl(.35),set:()=>bigRing(1),trucks:thru,each:(K,s)=>{K.lampK=.8;},cam:K.track((T,s)=>[-9.2+.8*(s+3),0,2.6],[14,0,1.2],.70,{thump:.12,k:7})});
shot('through',Q1,69.95,{key:E1,warp:W1,look:bl(PI-.45),set:()=>bigRing(1.1),trucks:thru,each:K=>{K.lamps.push({p:K.add(K.car(0).p,[6,-1.5,4]),r:12,col:TQ.map(v=>v*5),type:0});},cam:(K,T,s)=>({eye:[20,1.2,Z+13-.5*(T-Q1)],at:[1.5,3.8,Z],fov:.66})});
shot('hang',69.95,E1,{key:E1,warp:W1,look:bl(PI/2+.15),set:()=>bigRing(1.1),trucks:thru,cam:(K,T,s)=>({eye:[11.5+1.0*(T-70),1.5,Z+17],at:[9.5+4*ss(69.95,E1,T),3.7-1.3*ss(70.3,E1,T),Z],fov:.80})});

/* ==== 1:11  night ==== */
shot('sea fire',E1,t(37),{key:E1,look:ni(PI/2),set:()=>{hit(E1,15,Z,{k:1.5,ring:{speed:34,life:5,k:2.4}});bigRing(1);},trucks:(K,S)=>[Object.assign(thru(K,{}) [0])],cam:(K,T,s)=>({eye:[15-20*s5(s/2.6),1.1+15*s5(s/2.3),Z+19+16*s5(s/2.6)],at:[16+7*s,1.5,Z-6*s],fov:.80})});
shot('gallop',t(37),t(38),{look:ni(PI),set:()=>[73.53,74.72].forEach((d,i)=>hit(d,30*(d-t(37))+4,Z+(i?9:-8),{ring:{speed:22,k:1.5,col:i?CO:TQ}})),trucks:()=>pack(0,Z,0,30,{w:.95,d:.8}),each:trails([TQ,CO,TQ,CO,TQ],{life:3.4,k:1.3}),cam:K.track((T,s)=>[-27-2*s,-9,5.4+1.0*s],[10,2,-.5],.74,{thump:.12,k:4})});
shot('claw',t(38),t(39),{look:ni(-PI/2+.4),near:.07,shutter:.6,trucks:()=>[{path:ring(0,Z,11,1.7,PI),slip:-.80,spin:15,paint:'#c04a30'}],each:(K,s,T)=>{trails([CO],{life:2.6,k:1.5})(K,s,T);halo([0,7.5,Z],7,.8,{dir:[0,1,0]});K.lampK=.7;},cam:K.track((T,s)=>[-5.6+.5*s,2.6,-.45],[-.4,-.4,-.05],.68,{thump:.16,k:9})});
shot('milky way',t(39),t(40),{look:ni(-PI/2),trucks:()=>[0,17,34,51].map((b,i)=>({path:go(-6,Z-112,0,17,s=>1.2*sin(s*.8+i),b),spin:3})),each:K=>{K.lampK=.35;K.expo=1.4;},cam:(K,T,s)=>({eye:[0,1.4,Z],at:[-9+1.5*s,8.5,Z-112],fov:.30})});
/* the bass slides down, and so do they: a shining slope we have not seen before, and no end to it */
const VR=()=>K.PAN.BIG.R,bowl=(a,r)=>[r*cos(a),VZ-r*sin(a)];
const valley=(glow,o={})=>{K.PAN.ground();put((K,s,T)=>{const g=typeof glow==='function'?glow(T,s):glow;if(!g.rip)g.rip=g;K.PAN.valley(Object.assign({glow:g,gain:2},typeof o==='function'?o(T,s):o));});};
const nearest=(x,z)=>K.PAN.notes.map((n,i)=>{const p=K.PAN.valleyAt(i);return [Math.hypot(p.x-x,p.z-z),i];}).sort((a,b)=>a[0]-b[0])[0][1];
const into=(a,V,back,l=0)=>s=>{const r=VR()-14+back-V(s),p=bowl(a,r);return [p[0]+sin(a)*l,p[1]+cos(a)*l];};
const slide=s=>s<0?9*s:9*s+4.6*s*s;
shot('fall',t(40),80.92,{look:ni(PI/2+2.2,{wet:0}),set:()=>valley(T=>Array.from({length:29},(_,i)=>i<12?.35*ss(t(40)+.1*(i%5),t(40)+1.4,T):0),{gain:.12}),trucks:()=>[{path:into(2.2,slide,0),spin:1},{path:into(2.2,s=>slide(s-.35),5,7),spin:1}],each:K=>{K.lampK=1.6;},cam:K.track((T,s)=>[-9.5+1.0*s,-2.6,2.3-.3*s],[9,.6,-1.2],(T,s)=>.70+.22*ss(0,1.9,s),{k:5})});
shot('deeper',80.92,t(42),{key:t(40),look:ni(PI/2+2.2,{wet:0}),set:()=>{const N3=[2.2,2.72,1.68].map(q=>nearest(...bowl(q,130)));valley(T=>{const g=Array.from({length:29},(_,i)=>i<12?.28:0);[81.86,82.19,82.35].forEach((d,i)=>{const a=T<d-.03?0:ss(d-.03,d,T)*(.35+1.1*exp(-(T-d)*2));g[N3[i]]=Math.max(g[N3[i]],a);});return g;},{gain:.12});},trucks:()=>[{path:into(2.37,slide,0),spin:1},{path:into(2.37,s=>slide(s-.35),5,4.6),spin:1,dark:true}],each:K=>{K.lampK=.10;},cam:K.track((T,s)=>[7.5-1.6*(s-2),3.4,-.35],[-.5,-1.5,.1],.70,{k:6,thump:.12})});

/* ==== 1:23  they write in the water ==== */
shot('three',t(42),t(43),{look:ni(PI/2,{LOOK:{hl:.7}}),set:()=>hit(t(42),0,Z-70,{k:1.2,ring:{speed:30,k:1.8}}),trucks:()=>[0,1,2].map(i=>({path:go(0,Z-66,-PI/2,30,s=>[0,-4.8,4.8][i],[0,2.5,2.5][i]),spin:9})),each:trails([MILK,TQ,CO],{life:2.6,k:1.4}),cam:(K,T,s)=>({eye:[2.4,.45,Z+1.5],at:[.4,1.6+1.2*ss(1.0,1.96,s),Z-30],fov:.62+.12*ss(.8,1.96,s)})});
const TURN=2*PI*6/5;                                              /* five on one closed curve: a turn and a fifth apart, so that together they draw all of it */
const RS=[70,30,12/5,.44],ros=n=>Array.from({length:n},(_,i)=>({path:rosette(0,Z,...RS,i*TURN),spin:9,slip:0}));
const rosLit=(k=1.3,life=9)=>(K,s,T)=>K.F.forEach((F,i)=>trail({id:'ro'+i,path:F.path,s0:s-life,s1:s,life,k,w:.5,col:i%2?CO:TQ}));
shot('writing',t(43),t(45),{look:top(ni(PI/2)),pre:1,set:()=>put((K,s,T)=>[85.31,86.79].forEach((d,i)=>{const q=T-d;if(q>0)mark({x:0,z:Z,r:3+44*q,w:.9,glow:6,k:1.3*ss(0,.06,q)*(1-ss(1.2,3.0,q)),col:i?CO:TQ,id:'wr'+i});})),trucks:()=>ros(5),each:(K,s,T)=>K.F.forEach((F,i)=>trail({id:'ro'+i,path:F.path,s0:Math.max(-10.35,s-17),s1:s,life:17,k:1.5,w:.5,col:i%2?CO:TQ})),cam:(K,T,s)=>({eye:[0,176+34*s5(s/4.2),Z+.1],fwd:[0,-1,0],up:[sin(.09*s),0,-cos(.09*s)],fov:.98,free:true})});
shot('inside',t(45),t(46),{key:t(43),look:ni(PI/2-.6),trucks:()=>ros(5),each:rosLit(1.5,9),set:()=>[89.23,90.20].forEach((d,i)=>hit(d,0,Z,{ring:{speed:30,life:3,k:1.4,col:i?CO:TQ}})),cam:(K,T,s)=>{const p=K.F[0].path(s+.55),q=K.F[0].path(s-.1);return {eye:[(p[0]*.86),1.1,(p[1]-Z)*.86+Z],at:[q[0],1.0,q[1]],fov:.86};}});
const slalom=()=>[{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.5)),spin:9,slip:s=>-.20*cos(s*1.72+.5)},{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.9),-13),spin:9,slip:s=>-.20*cos(s*1.72+.9)}];
shot('rocks',t(46),t(47),{look:ni(PI/2),set:()=>put((K,s,T)=>{[[-7,-18,'slab',.4,1.5],[7.2,-34,'wedge',2,1.9],[-7.2,-52,'stack',1,1.8],[7.6,-70,'ledge',4,2.0],[-7,-88,'reef',3,1.6]].forEach(([x,z,kind,yaw,k])=>K.rock({p:[x,.2,Z+z],sea:W0,kind,yaw,s:k}));}),trucks:slalom,each:(K,s,T)=>{K.expo=1.25;K.lampK=.5;trails([TQ,CO],{life:3,k:1.4})(K,s,T);},cam:K.track((T,s)=>[-9+.8*s,2.2,.7],[10,0,.5],.88,{k:4,thump:.12})});
/* a wheel, spinning light */
shot('spark',t(47),t(48),{key:t(46),look:ni(PI/2+.5,{flood:{spray:.45,mist:1}}),near:.06,shutter:.6,trucks:slalom,each:(K,s,T)=>{K.lampK=.3;K.expo=1.2;trails([TQ,CO],{life:2.2,k:1.5})(K,s,T);K.lamps.push({p:K.add(K.car(0).p,[-2.5,1.2,3.5]),r:7,col:TQ.map(v=>v*4),type:0});},cam:K.bolt([-3.3,-.38,1.95],[1.6,-.62,.75],.72,{level:.7})});
shot('long night',t(48),96.64,{look:ni(-PI/2-.15,{LOOK:{hl:.9},film:{glare:3}}),trucks:()=>pack(0,Z-150,-PI/2,33,{w:.8,d:1.2}),each:(K,s,T)=>{K.lampK=.4+.5*K.thump(T);K.expo=1.35;edge(1);},cam:(K,T,s)=>({eye:[-1.6,.8,Z],at:[0,2.6,Z-110],fov:.17+.03*s})});
const G6=97.08,G7=101.00;
shot('crash',96.64,t(50),{key:G6,look:ni(PI/2+.2),set:()=>hit(G6,0,Z,{k:1.4,ring:{speed:26,k:2.2}}),trucks:(K,S)=>[one(G6,G6-.95,0,Z,-PI/2,27,{H:1.8,L:11,air:{nose:.12}})(K,S)],each:K=>{K.expo=1.3;},cam:K.stand([-3.6,.55,Z+13.5],.74,{k:12,up:0,hand:.03,thump:.25})});
shot('night player',t(50),100.56,{look:ni(PI/2+.4),set:()=>put((K,s,T)=>{isle({p:[30,0,Z-92],yaw:.2});drummer({p:[-3,0,Z-44],yaw:PI,T,look:.2});halo([-1.0,3.3,Z-51],4.6,1.0,{dir:[0,0,1]});}),trucks:()=>[{path:still(60,Z+60),face:0,dark:true}],each:(K,s,T)=>{lens([-3,2,Z-44],5);},cam:(K,T,s)=>({eye:[-7.5+.9*s,1.5,Z-33],at:[-2.6,2.7,Z-44],fov:.48})});
shot('mirror pair',100.56,t(52),{key:G7,look:ni(PI/2),set:()=>{hit(G7,-4,Z-2,{ring:{speed:20,k:1.8}});hit(G7,4,Z+2,{ring:{speed:20,k:1.8,col:CO}});},trucks:(K,S)=>[one(G7,G7-.95,-4,Z-2,PI,24,{H:1.9,L:10,air:{g:12}})(K,S),one(G7,G7-.95,4,Z+2,0,24,{H:1.6,L:10,air:{g:8}})(K,S)],each:(K,s,T)=>{K.lampK=1-.8*ss(102,t(52),T);K.expo=1.3;},cam:(K,T,s)=>({eye:[0,1.0+.5*s,Z+30+2.5*s],at:[0,2.6,Z],fov:.78})});

/* ==== 1:42  the ice, and its halo ==== */
const XT=[0,0,Z],XH=30,HR=15.5,HY=21,xk=(T)=>.75+.18*sin(2*PI*(T-t(52))/(2*BAR))+.5*K.thump(T);
const ice=(k=1,hk=1)=>put((K,s,T)=>{crystal({p:XT,h:XH,yaw:.4,k:k*xk(T)});halo([XT[0],HY,XT[2]],HR,hk*(1+.3*K.thump(T)),{dir:K.nrm([.20,1,-.36])});});
shot('ice',t(52),t(54),{look:ni(-PI/2+.1),set:()=>ice(1,.9),trucks:()=>[{path:go(-13,Z+52,0,s=>1.5*s),spin:0}],each:(K,s,T)=>{K.lampK=.10;K.expo=.35+1.0*ss(0,1.0,s);edge(.8);},cam:(K,T,s)=>({eye:[-7+1.1*s,1.35+.12*s,Z+88-4.2*s],at:[-1+.2*s,15.2,Z],fov:.62})});
shot('inside the ice',t(54),109.30,{look:ni(-PI/2-.5),set:()=>ice(.75,1),near:.06,trucks:()=>[{path:still(-9,Z+3),face:.35,spin:0}],each:(K,s,T)=>{K.lampK=.5;lens([0,3,Z+1],3);},cam:(K,T,s)=>{const a=1.25-.13*s;return {eye:[cos(a)*15,.9+.35*s,Z+sin(a)*15],at:[0,5.2+2.6*s,Z],fov:.92};}});
const LT=[109.34,109.66,109.84,110.15];
shot('five lamps',109.30,t(56),{look:ni(-PI/2+.3,{film:{glare:3}}),set:()=>ice(1.2,1),pre:1,trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.42;return {path:still(cos(a)*22,Z+sin(a)*22),face:-PI/2+(i-2)*.25,dark:false,lift:pump([110.15-109.30],.6)};}),each:(K,s,T)=>{K.lampK=.7;const on=[LT[3],LT[1],LT[0],LT[2],LT[3]];[GAME.car,...K.list].forEach((c,i)=>{c.lampK=ss(on[i]-.04,on[i]+.02,T);});},cam:(K,T,s)=>({eye:[-1.6+.6*s,.9,Z+39-1.2*s],at:[-.6,4.4+.4*s,Z+20],fov:.78})});

/* ==== 1:50  everything at once ==== */
shot('burst',t(56),t(57),{look:ni(-PI/2+.3),set:()=>{ice(1.6,1.6);hit(t(56),0,Z,{k:2,ring:{speed:46,life:5,k:3}});},trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.42;return {path:s=>{const r=22+launch(17,44)(s);return [cos(a)*r,Z+sin(a)*r];},face:-a,spin:s=>s<0?10:18*exp(-s)+4};}),each:(K,s,T)=>K.F.forEach((F,i)=>{const a=PI/2+(i-2)*.42;trail({id:'tr'+i,path:q=>{if(q>=0)return F.path(q);const r=22+17*q;return [cos(a)*r,Z+sin(a)*r];},s0:Math.max(-1.05,s-2.4),s1:s,col:[TQ,CO,MILK,CO,TQ][i],life:2.4,k:1.6});}),cam:(K,T,s)=>({eye:[-22+5*s,13+7*s5(s/2.2),Z+50+13*s],at:[-2+s,8.5-1.5*s,Z+4*s],fov:.80})});
shot('orbit',t(57),t(58),{look:ni(0),set:()=>{ice(1.3,1.2);[112.78,113.30,113.96].forEach((d,i)=>hit(d,0,Z,{ring:{speed:30,k:1.5,col:i%2?CO:TQ}}));},trucks:()=>flower(0,Z,21,1.02,5,.72,.4),each:(K,s,T)=>{K.lampK=.4;trails([TQ,CO,MILK,CO,TQ],{life:4,k:.8})(K,s,T);},cam:(K,T,s)=>{const a=-1.02*s-.2;const b=.4+1.02*s+.62;return {eye:[cos(b)*33,1.5+1.2*s,Z+sin(b)*33],at:[cos(b-.60)*11,6.5,Z+sin(b-.60)*11],fov:.95};}});
/* between the ice and its ring */
const G8=116.71,F8=114.85,W8=[[F8-.1,1],[F8+.4,.62],[G8-.5,.62],[G8-.05,1]];
const tween=(K,S)=>[1,-1].map((q,i)=>{const j=K.jump({u:q*17,v:Z+q*9.6,yaw:i?PI:0,V:27,S:{key:G8,warp:W8},from:F8,H:2.7,L:14,col:i?CO:TQ,air:{g:17,lean:q*.0+.10}});put((K,s,T)=>j.ramp.push(i&&K.shot.id==='between'?0:1));return j;});
shot('between',t(58),G8,{key:G8,warp:W8,look:ni(-PI/2+.2,{LOOK:{hl:0}}),set:()=>ice(1.3,1.4),trucks:tween,each:K=>{K.lamps.push({p:[2,1.5,Z+24],r:36,col:[60,90,95],type:0});},cam:(K,T,s)=>({eye:[3-(T-t(58)),1.0,Z+30-1.5*(T-t(58))],at:[2,10.2,Z],fov:.98})});
shot('back down',G8,t(60),{key:G8,look:ni(PI-.4),set:()=>{ice(1.2,1.3);hit(G8,17,Z+9.6,{k:1.5,ring:{speed:26,k:2.4}});hit(G8,-17,Z-9.6,{k:1.5,ring:{speed:26,k:2.4,col:CO}});},each:K=>{K.lampK=.35;K.floodHit(17,Z+9.6,1.6,0);},trucks:(K,S)=>tween(K,{}),cam:K.track((T,s)=>[11.5-2.0*s,1.2-2.2*s,.45],[-2,-1.5,.5],.78,{k:6,thump:.12})});

/* ==== 1:58  it lets go. From very high: rings inside rings ==== */
const AWAY=()=>[0,1,2,3,4].map(i=>{const a0=.4+i*2*PI/5;return {path:s=>{const r=24+7.5*s,a=a0+.42*s/(1+.10*s);return [r*cos(a),Z+r*sin(a)];},spin:4};});
shot('rings',t(60),t(62),{look:Object.assign(ni(PI/2),calm()),set:()=>{ice(1,1);put((K,s,T)=>{mark({x:0,z:Z,r:46+2.2*s,w:.5,glow:2.5,k:.8*ss(0,1.6,s),id:'rr'});const q=T-121.13;if(q>0)mark({x:0,z:Z,r:14+95*q,w:1.5,glow:9,k:2.4*ss(0,.05,q)*(1-ss(.7,1.6,q)),col:MILK,id:'shock'});
  /* and for a moment, faint in the water: twelve shapes we shall meet again */
  K.PAN.notes.filter(n=>n.ring===0).forEach((n,i)=>mark({x:n.x*140,z:Z+n.z*140,a:n.a*140,b:n.b*140,rot:-n.turn,w:.7,glow:3,k:.45*ss(2.0+i*.06,3.0+i*.06,s),col:n.warm?CO:TQ,id:'rn'+i}));});},trucks:AWAY,each:(K,s,T)=>{K.F.forEach((F,i)=>trail({id:'tr'+i,path:F.path,s0:Math.max(-2.4,s-8),s1:s,col:[TQ,TQ,CO,TQ,CO][i],life:8,k:1.3,w:.5}));K.lampK=.8;},cam:(K,T,s)=>({eye:[0,150+34*s,Z+.1],fwd:[0,-1,0],up:[sin(.07*s),0,-cos(.07*s)],fov:.96,free:true})});
shot('lights out',t(62),t(64),{look:ni(PI-.4),set:()=>put((K,s,T)=>{const q=1-ss(2.0,3.8,s);crystal({p:XT,h:XH,yaw:.4,k:Math.max(.001,q)*xk(T)});halo([XT[0],HY,XT[2]],HR,q,{dir:K.nrm([.20,1,-.36])});}),trucks:()=>[-.6,4.6,-5.8,9.8,15].map(l=>({path:go(0,Z+46,PI/2,s=>5*s-.63*s*s*ss(0,1,s),l),spin:0})),each:(K,s,T)=>{K.lampK=.55;K.expo=1.2;const off=[125.69,125.05,124.07,123.57,122.59];[GAME.car,...K.list].forEach((c,i)=>{c.lampK=1-ss(off[i]-.05,off[i]+.35,T);});},cam:(K,T,s)=>({eye:[4.6-.4*s,1.7,Z+60-.8*s],at:[3,11.8,Z],fov:.68})});
/* ==== 2:06  a last deep note, then only the flute: a truck driving in the stars ==== */
shot('stars',t(64),t(67),{look:ni(-PI/2,{flood:{ripple:.12,swell:.3}}),pre:1,set:()=>put((K,s,T)=>{if(T>126.0)wave(-8,Z-60,126.02,{speed:9,life:4,k:1.4});}),trucks:()=>[{path:go(-34,Z-60,0,11),spin:1}],each:(K,s,T)=>{K.lampK=.6;K.expo=.8+.7*ss(0,1.2,s);trail({id:'st',path:K.F[0].path,s0:s-6,s1:s,life:6,k:1});},cam:(K,T,s)=>({eye:[-14+5.4*s,5.2+.1*s,Z],at:[-22+9.2*s,3.4,Z-60],fov:.66})});
shot('gather',t(67),133.89,{key:133.89,look:bl(PI-.05),set:()=>{},trucks:()=>[0,5.6,-5.6,11.2,-11.2].map((l,i)=>({path:go(0,Z,0,s=>(s<0?31*s-3.6*s*s:31*s),l,abs(l)*.7),spin:s=>9})),each:(K,s,T)=>{K.lampK=.6+.6*ss(-1.6,0,s);trails([MILK,TQ,CO,CO,TQ],{life:2})(K,s,T);},cam:K.track((T,s)=>[20-5.5*ss(-2,0,s),0,.4+.8*ss(-2,0,s)],[-3,0,1.0],.66,{thump:.12,k:5})});

/* ==== 2:14  first light. The ground has turned to steel ==== */
const onPan=o=>Object.assign({wet:0},o);
const chord=(a,r0,V,l=0,back=0)=>go(...bowl(a,r0),a+PI,V,l,back);                         /* straight across the bowl, coming in from angle a at radius r0 */
shot('steel',133.89,t(69),{look:da(PI+.35,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),near:.08,trucks:()=>[{path:chord(.35,50,24),spin:5}],each:(K,s,T)=>{K.lampK=.5;K.expo=.55+.45*ss(0,1.5,s);},cam:K.track((T,s)=>[2.6-1.6*s,7.8,-.62],[.4,0,.15],.70,{thump:.14,k:7})});
shot('domes',t(69),t(70),{look:da(PI/2+.2,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),trucks:()=>[{path:chord(2.0,75,13),spin:6},{path:chord(2.0,75,13,4.9,6.6),spin:6},{path:chord(2.0,75,13,-4.4,8.2),spin:6}],each:K=>{K.lampK=.5;},cam:K.track((T,s)=>[5-1.2*s,-10,12],[-1.5,1.6,-.6],.80,{thump:.14,k:5})});
/* up the wall */
shot('wall',t(70),139.80,{key:139.80,look:da(1.309,onPan()),set:()=>valley(T=>K.PAN.play(T,NOTES())),trucks:()=>[0,4,-4].map((l,i)=>({path:s=>{const r=VR()-9+23*s-i*.8,p=bowl(1.309,r);return [p[0]+sin(1.309)*l,p[1]+cos(1.309)*l];},spin:10})),cam:K.track((T,s)=>[-10,1.0,.8],[7,0,.7],.84,{thump:.12,k:5})});
/* over the rim. Now we see it */
const G9=t(72),W9=[[139.8,.75],[140.3,.70],[141.2,.72],[141.66,1]];
const RIM=()=>bowl(1.1+PI,VR()-40),reveal=(K,S)=>{const a=1.1+PI,V=22,q=RIM(),w=-K.clock({key:G9,warp:W9},139.6);return [{path:s=>{const p=go(...q,a+PI,s=>s<0?V*s:slow(V,18,.7)(s))(s);return p;},spin:4,air:[{a:-w,b:0,g:9.81,nose:-.05,nose1:-.02,lean:.05}]}];};
shot('reveal',139.80,G9-.2,{key:G9,warp:W9,look:da(1.1,onPan()),set:()=>valley(T=>{const g=K.PAN.play(T,NOTES());return g;}),trucks:reveal,cam:(K,T,s,dt)=>K.track((T,s)=>[-13-7*ss(-1.5,0,s),3.5,4.0+6*ss(-1.6,0,s)],[16,0,-2],(T,s)=>.80+.18*ss(-1.6,-.2,s),{k:6})(K,T,s,dt)});
const notesOf=T=>K.PAN.play(T,NOTES());
const struck=(list,o={})=>T=>{const g=notesOf(T).map(v=>v*(o.tune??.5));for(const [i,d,k] of list){const a=T<d-.03?0:ss(d-.03,d,T)*(k||1)*exp(-Math.max(0,T-d)*(o.fade||1.1));g[i]=Math.max(g[i]||0,a);}return g;};
shot('lit',G9-.2,t(74),{key:G9,warp:W9,look:da(1.1,onPan()),set:()=>valley(T=>{const g=struck([[nearest(...RIM()),G9,1.8],...[[0,144.67],[3,144.87],[6,145.00],[9,145.16]].map(q=>[...q,1.9])],{fade:.7})(T);for(let i=0;i<29;i++)g[i]=Math.max(g[i],.55*ss(142.3+i*.055,142.7+i*.055,T));return g;}),trucks:(K)=>reveal(K),cam:(K,T,s)=>{const c=RIM(),u=s5(Math.max(0,s)/2.5),e=Math.max(0,s-1.5);return {eye:[c[0]-6-79*u,K.gy(...c)+4.2+106.8*u+4*e,c[1]+10.5+136.5*u+5*e],at:[c[0]*(1-u)+14*(1-u),K.gy(...c)*(1-u)+38*u,mix(c[1],VZ,u)],fov:.86};}});

/* ==== 2:26  the trucks play the pan ==== */
const FIN=[[148.11,0],[148.63,14],[149.10,7],[149.42,24],[152.03,4],[152.56,19],[153.03,9],[153.51,26],[155.97,24],[156.13,17],[156.95,11],[157.27,28],[159.88,6],[160.45,21]];
const lit=(fade=1.0)=>struck(FIN.map(([d,i])=>[i,d,1.7]).concat([[24,t(74),2]]),{fade,tune:.9});
const runs=()=>[0,1,2,3,4].map(i=>{const a=PI/2+i*TURN;return {path:rosette(0,VZ,78,44,12/5,.33,a),spin:9,paint:['#dfe5e6','#c04a30','#c04a30','#dfe5e6','#8f9ba3'][i]};});
const runLit=(life=7,w=.6,k=1.2)=>(K,s,T)=>K.F.forEach((F,i)=>trail({id:'rl'+i,path:F.path,s0:s-life,s1:s,life,k,w,col:i%2?CO:TQ}));
/* in the lane between the notes, three abreast into the sun */
shot('grooves',t(74),t(75),{look:da(.2,onPan()),set:()=>valley(lit()),trucks:()=>[0,1,2].map(i=>({path:ring(0,VZ,97.4,.30,-2.05-i*.11),spin:9,dark:true,paint:['#dfe5e6','#c04a30','#8f9ba3'][i]})),each:(K,s,T)=>{K.lampK=.04;runLit(4,.16,.6)(K,s,T);},cam:K.track((T,s)=>[12-1.2*s,-3.6,-.1],[-4,0,.5],.66,{k:4,thump:.14})});
shot('whole',t(75),t(77),{key:t(74),look:top(da(PI/2,onPan()),10),set:()=>{const R5=runs();valley(struck(FIN.slice(0,4).map(([d],j)=>[nearest(...R5[j].path(d-t(74))),d,1.8]).concat([[24,t(74),2]]),{tune:.5}));},trucks:runs,each:(K,s,T)=>K.F.forEach((F,i)=>trail({id:'rl'+i,path:F.path,s0:Math.max(1.2,s-22),s1:s,life:22,k:.8,w:.5,col:i%2?CO:TQ})),cam:(K,T,s)=>{const u=s5((s-BAR)/4.4);return {eye:[20*sin(.2*s),400-120*u,VZ+120-25*u],at:[0,0,VZ+8],fov:.86,free:true};}});
const J1=152.03,J2=155.97,J3=159.88;
const leapTo=(G,i,yaw,V,from=1.25,o={})=>(K,S)=>{const p=K.PAN.valleyAt(i),j=K.jump(Object.assign({u:p.x,v:p.z,yaw,V,S:{key:G},from:G-from,H:2.2,L:12},o));o.bare||put((K,s,T)=>j.ramp.push(1));return j;};
shot('play',t(77),t(78),{key:J1,look:da(.45,onPan()),set:()=>valley(lit(),{gain:1}),trucks:(K,S)=>[leapTo(J1,4,.4,26,1.25,{bare:1})(K,S)],cam:(K,T,s)=>{const p=K.PAN.valleyAt(4),y=K.gy(p.x,p.z),q=K.F[0].path(s),u=ss(-.1,.8,s)*.95;return {eye:[p.x+15,y+1.1+.3*s,p.z+3.5],at:[mix(p.x,q[0],u),mix(y+2.0,K.gy(q[0],q[1])+.9,u),mix(p.z,q[1],u)],fov:.80};}});
shot('bank',t(78),t(79),{look:da(PI/2+.9,onPan()),set:()=>valley(lit()),trucks:()=>[0,1,2].map(i=>({path:ring(0,VZ,VR()-26-i*4.5,-.19,.6-i*.06),spin:8})),each:runLit(3,.16,.6),cam:K.track((T,s)=>[-10.5,-1.6,2.0],[7,-2.5,-.3],.78,{k:4,thump:.12})});
const crossing2=(K,S)=>{const p=K.PAN.valleyAt(24),z=p.z;return [[0,1],[PI,-1]].map(([yaw,q],i)=>{const j=K.jump({u:p.x+q*8,v:z+q*-1.9,yaw,V:25,S:{key:J2},from:J2-1.25,H:2.0,L:11,col:i?CO:TQ,air:{g:i?7.6:15,lean:.1}});return Object.assign(j,{paint:i?'#c04a30':'#dfe5e6'});});};
const ANS=struck([[24,J2,2],[17,156.13,1.7],[11,156.95,1.7],[28,157.27,1.7]],{tune:.3});
shot('cross2',t(79),156.55,{key:J2,look:da(-PI/2+.5,onPan()),set:()=>valley(ANS),trucks:crossing2,each:K=>{K.lampK=.6;},cam:(K,T,s)=>{const p=K.PAN.valleyAt(24),z=p.z;return {eye:[p.x+1.5*s,K.gy(p.x,z+19)+1.0,z+19],at:[p.x+30*ss(.05,1.3,s),3.2-1.2*ss(0,.5,s),z],fov:.82};}});
/* the picture of 0:27 again, two rings meeting, seen from above. But now we know what the ground is */
shot('meet2',156.55,t(80),{key:J2,look:top(da(PI/2,onPan()),10),set:()=>valley(ANS),trucks:crossing2,each:(K,s,T)=>{K.lampK=.4;trails([TQ,CO],{life:1.6,k:1.2})(K,s,T);},cam:(K,T,s)=>{const p=K.PAN.valleyAt(24);return {eye:[p.x,p.y+40+9*(s-.6),p.z+.1],fwd:[0,-1,0],up:[sin(.3+.22*s),0,-cos(.3+.22*s)],fov:.86,free:true};}});
/* somebody sits on its rim, and plays: man, drum and trucks in one picture */
shot('rim player',t(80),t(81),{key:t(74),look:da(PI/2+.12,onPan()),set:()=>{valley(lit());put((K,s,T)=>{K.drummer({p:[0,29.46,VZ+171.2],rock:false,yaw:PI/2-.75,T,notes:NOTES(),look:.15});K.PAN.field({T,list:NOTES(),gain:3});});},trucks:runs,each:(K,s,T)=>{runLit(22,.35,.75)(K,s,T);lens([0,30,VZ+171],2.5);},cam:(K,T,s)=>{const q=s-6*BAR;return {eye:[2.9-.7*q,31.7+.35*q,VZ+176.4+.4*q],at:[.9-.3*q,26.7,VZ+150],fov:.64,free:true};}});
/* and it is not the only one */
shot('all of it',t(81),t(82),{key:J3,look:da(PI/2),set:()=>{valley(lit(.8));put((K,s,T)=>K.PAN.field({T,list:NOTES(),gain:8}));},trucks:runs,each:runLit(22,.35,.75),cam:(K,T,s)=>({eye:[-60+10*s,170+55*s,VZ+430+18*s],at:[0,30+10*s,VZ-260],fov:.92,free:true})});

/* ==== 2:41  morning. The drum gets small again ==== */
/* the last picture of the valley and the first of the hand-sized drum are the same picture: as big, turned the same way, in the same light */
const DAY=()=>top(da(PI/2),10),FAR=26.6+170/(.86*Math.tan(.40)),NEAR=.285/(.86*Math.tan(.40));
shot('centre',t(82),t(84),{look:DAY(),pre:1,set:()=>valley(T=>notesOf(T).map(v=>v*.9),(T,s)=>{const u=s5((s+.25)/4.15);return {soft:.09*ss(.55,.72,u)*(1-ss(.95,.995,u))};}),trucks:()=>[{path:still(0,VZ),face:PI/2}],each:(K,s,T)=>{K.lampK=.5*(1-ss(1.5,3.4,s));},cam:(K,T,s)=>({eye:[0,9*Math.pow(FAR/9,s5((s+.25)/4.15)),VZ+.1],fwd:[0,-1,0],up:[sin(.05*(s-2*BAR)),0,-cos(.05*(s-2*BAR))],fov:.80,free:true})});
shot('end',t(84),K.END,small(DAY(),0,{yaw:0,tilt:0,each:(K,s,T)=>{K.expo=1-.8*ss(4.6,6.6,s);drummer({p:[-3.5,0,Z-18],yaw:0,T});lens([PP[0],PP[1]-.1,PP[2]],5-3*ss(3,4.4,s));},cam:(K,T,s)=>{const u=s5(s/5.2);return {eye:[PP[0]-.55*u,PP[1]+NEAR-(NEAR-.50)*u,PP[2]+.001+1.27*u],at:[PP[0]+.05*u,PP[1]-.13+.20*u,PP[2]-.25*u],up:[0,u,-1+u*.999],fov:mix(.80,.72,u),free:true};}}));

/* what the last step writes over the pictures, and where the black bars close in */
K.WORDS={name:'PAN',end:K.END,title:{text:'PAN',a:t(3,1.2),b:t(4)-.60,out:t(4)+.03,y:.84},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:168.7,b:171.7,y:.34},fade:[K.END-1.1,K.END-.12],mix:[[t(84),.3]],silences:[[Q1,E1],[139.8,G9]],bar:.115};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
