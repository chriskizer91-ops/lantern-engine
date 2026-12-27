/* PAN 2. The same song as "Pan", as a night-time tropical drift: big trucks on a flooded mud flat by a lagoon, palms, stars, spray, road flares,
   shot as a film crew would. And one piece of magic: from one drum on the water glows neon blue wherever it is touched.
   Sunset -> the stars come out -> night, all real -> the flute holds its breath -> 1:11 the tracks light up -> the neon night -> held breath
   again -> 2:21 from the air: everything they have drawn lights up at once -> the first light, single drops.
   The song: 122.27 beats a minute (felt as 61), bars of 1.96276 s; t(k,b) is beat b of bar k. The bass leaves gaps before the big drums. In the
   first film the gaps were flights; here the world slows down in them until the water hangs in the air like glass, and the drum lets it go. */
(()=>{
const PI=Math.PI,{ss,cl,mix,add,s5,keys,gap}=K,sin=Math.sin,cos=Math.cos,exp=Math.exp,abs=Math.abs;
const BAR=1.96276,BT=BAR/4,t=(k,b=0)=>.4004+k*BAR+b*BT;
K.t=t;K.END=172.15;
/* white, petrol, brick red, black, grey */
K.PAINT=[{paint:'#dfe5e6',rim:'#17181a',clad:'#0c0d0f',liv:0},{paint:'#0b4f5c',rim:'#17181a',clad:'#0b0c0e',liv:0},{paint:'#c04a30',rim:'#141416',clad:'#0c0b0b',liv:0},{paint:'#101214',rim:'#1b1b1e',clad:'#0a0a0b',liv:0},{paint:'#8f9ba3',rim:'#17181a',clad:'#0c0d0f',liv:0}];
K.crew(5);
const Z=-17000;                                                    /* the middle of the plain: nothing but mirror to the horizon */
K.open=()=>K.sky.load(['dusk','ember','blue','stars','moon','storm','stormlit','dawn'],{half:['dusk','ember','blue','dawn']});
DEVW.off.far=1;                                                    /* the game's far hills: gone */
const NOTES=()=>K.song?K.song.tune:[];                             /* what the steel drum plays, [time,strength,midi] */

/* ---------- how muddy it is by now: the plain, and the trucks (0 clean .. 1) ---------- */
const MUD=keys([[0,0],[8,.10],[31,.35],[45.6,.45],[51.4,1],[161.0,1],[161.3,.45]]),GRIME=keys([[0,0],[16,.02],[32,.16],[45,.25],[62,.34],[80,.50],[101,.70],[118,.80],[142,.88],[172,.92]]);
/* how far the evening is: 0 the sun stands on the water, 1 it has set, 2 the blue hour. After 0:45 the stars come out in one long shot */
const FALL=keys([[0,0],[14,.12],[16.2,.24],[21.2,.36],[22.4,.80],[24.9,1.15],[28,1.42],[32,1.70],[38,1.88],[45.4,1.96]]);
/* the magic: off, on with the drum of 1:11, off again while the breath is held, on with the biggest, fading with the first light */
const E1=t(36),EB=t(72),BLUE=[.04,.52,1],CYAN=[.08,.78,.95],GLOW=T=>T<E1-.04?0:T<139.5?ss(E1-.04,E1+.07,T):T<EB-.04?1-ss(139.75,140.9,T):ss(EB-.04,EB+.07,T)*(1-.75*ss(t(82),t(86),T));

/* ---------- light. A sky picture, and where its sun or moon stands (yaw: 0 east, + toward north) ---------- */
const sky=(name,az,o={})=>Object.assign({sky:name,sunAz:az,wet:1,lamps:true,pods:.3,film:1},o,{flood:Object.assign({big:1.6,ripple:.6},o.flood||{}),LOOK:Object.assign({hl:.35},o.LOOK||{})});
const at=(name,what)=>(yaw,o)=>{const l=sky(name,0,o);delete l.sunAz;l.skyAt={[what]:yaw};l.body=.5;l.LOOK.hl*=.6;return l;};      /* the night skies: which way the Milky Way, the moon or the storm stands */
const du=(az,o)=>Object.assign(sky('dusk',az,o),{body:1,fall:1}),em=du,bl=(az,o)=>Object.assign(sky('blue',az,o),{body:1}),st=at('stars','milky'),mo=at('moon','moon'),to=at('storm','storm'),da=(az,o)=>sky('dawn',az,Object.assign({film:{streak:0}},o));
/* seen from above, water shows its floor. Not here: the sky stays in it */
const top=(l,m=10)=>Object.assign(l,{flood:Object.assign({},l.flood,{mirror:m,ripple:.3,mist:.45,big:1.25})}),glass=(l)=>Object.assign(l,{flood:Object.assign({},l.flood,{ripple:.10,swell:.3})});

/* ---------- roads. s is the stunt clock, 0 on the drum ---------- */
const go=(u,v,yaw,V,lat=0,back=0)=>s=>{const d=(typeof V==='function'?V(s):V*s)-back,l=typeof lat==='function'?lat(s):lat;return [u+cos(yaw)*d+sin(yaw)*l,v-sin(yaw)*d+cos(yaw)*l];};
const ring=(u,v,R,om,ph)=>s=>[u+R*cos(ph+om*s),v+R*sin(ph+om*s)];   /* + is clockwise from above */
const still=(u,v)=>()=>[u,v];
const launch=(a,top=60)=>s=>s<=0?0:a*s*s/2/(1+a*s/(2*top));
const pump=(hits,k=1)=>s=>{let a=0;for(const h of hits){const d=s-h;if(d>-.2&&d<-.06)a-=9*k;else if(d>=-.06&&d<.07)a+=27*k;}return a;};
const rosette=(u,v,R,A,n,om,ph)=>s=>{const a=ph+om*s,r=R+A*cos(n*a);return [u+r*cos(a),v+r*sin(a)];};
const PACK=[[0,0],[8,5],[8,-5],[16,10],[16,-10]],pack=(u,v,yaw,V,o={})=>PACK.slice(0,o.n||5).map(([b,l],i)=>Object.assign({path:go(u,v,yaw,V,s=>l*(o.w||1)+(o.sw??.5)*sin(s*1.9+i*1.7),b*(o.d||1)),spin:o.spin||8},o.x?o.x(i):{}));
const flower=(u,v,R,om,n=5,sl=.80,ph=0)=>Array.from({length:n},(_,i)=>({path:ring(u,v,R,om,ph+i*2*PI/n),slip:-sl*Math.sign(om),spin:13}));
const D=K.drive,A=K.after;

/* ---------- what stands in the shot ---------- */
let stage=[];const put=f=>{stage.push(f);return f;};
const L=[];
const shot=(id,a,b,o)=>{const S=Object.assign({id,a,b,key:a},o),tr=S.trucks,ea=S.each;S.look.flood=Object.assign({on:1,mud:MUD(a),dirt:a>51?.12:a<31.7?.02:.6*MUD(a),bars:a>51&&a<161?.35:1},S.look.flood||{});
  if(S.look.fall&&FALL(a)>=1)S.look.sky='ember';
  S.trucks=(K,S)=>{K.grounds.length=0;stage=[];S.set&&S.set(K,S);if(S.b>E1&&S.trail!==0)trails(S.trail);return tr(K,S);};
  S.each=(K,s,T)=>{K.props.length=0;K.lamps.length=0;K.glares.length=0;K.tracks=[];K.mudDirt=S.grime??GRIME(S.a);K.glassDirt=.35*K.mudDirt;K.L.flood.glow=GLOW(T)*(S.glow??1);if(S.look.fall){const q=FALL(S.a);q<1?K.sky.mix('dusk','ember',q):K.sky.mix('ember','blue',q-1);}for(const f of stage)f(K,s,T);ea&&ea(K,s,T);};
  L.push(S);return S;};
const flare=(x,z,o={})=>put((K,s,T)=>K.flare&&K.flare(Object.assign({p:[x,z],k:1,T},o)));
/* the blue tracks (from high up, high:seconds, drawn as two thin lines each): behind every truck, from s-life to now. They start at the truck and run back along the way it came when the magic comes on */
const trails=(o={})=>put((K,s,T)=>{const g=GLOW(T)*(K.shot.glow??1);if(g<.01||!K.trail)return;if(o.high){K.F.forEach((F,i)=>[[0,o.high,1.25],...Array.from({length:10},(_,i)=>[o.high+i*.42,o.high+(i+1)*.42,1.25*Math.pow(1-(i+.5)/10,1.6)])].forEach(([a,b,k])=>K.tracks.push({path:F.path,s0:s-b,s1:s-a,w:1,k:1.4,glow:k*g,col:i%2?CYAN:BLUE})));return;}const from=T<EB-.05?E1:EB,run=(T-from)*7+.05;K.F.forEach((F,i)=>{if(o.list&&!o.list.includes(i))return;const life=o.life||3.4;K.trail(Object.assign({id:'tr'+i,path:F.path,w:.17,col:i%2?CYAN:BLUE},o,{life,s0:s-Math.min(life,run),s1:s,k:(o.k||1.25)*g}));});});
const wave=(x,z,T0,o={})=>K.ripple&&K.ripple(x,z,T0,Object.assign({speed:14,col:BLUE,k:1,life:2.6,tail:2.6,y:-.04},o));
const palms=o=>put((K,s,T)=>K.palms&&K.palms(Object.assign({T},o)));
const reeds=o=>put((K,s,T)=>K.reeds&&K.reeds(Object.assign({T},o))),posts=o=>put((K,s,T)=>K.posts&&K.posts(Object.assign({T},o))),bank=o=>put((K,s,T)=>K.bank&&K.bank(Object.assign({T},o))),fog=o=>put((K,s,T)=>K.fogbank&&K.fogbank(Object.assign({T},o)));
const wet=(at,k=1,o={})=>put((K,s,T)=>K.wetLens&&K.wetLens(Object.assign({at,k:k*.75,mud:0,life:2.5,sheet:.55,bead:2,run:.35,seed:2+Math.round(at*10)%89},o,{mud:(o.mud||0)*(at>E1-3?.12:.5)})));
const lens=(focus,blur=5,o={})=>{K.lens=Object.assign({focus,blur},o);};
/* a lamp on a stand, out of the picture: a cold edge on the trucks (the crew's moon) */
const edge=(k=1,o=[-1.5,3.6,-4.8],col=[.75,.88,1],list)=>K.F.forEach((F,i)=>{if(list&&!list.includes(i)||K.lamps.length>7)return;K.lamps.push({p:K.add(K.car(i).p,o),r:11,col:col.map(v=>v*3*k),type:0});});
const sway=(T,k=0)=>K.noise(T*.45,k);
const down=(x,y,z,a=0)=>({eye:[x,y,z+.1],fwd:[0,-1,0],up:[sin(a),0,-cos(a)],free:true});    /* the drone, looking straight down */
/* lightning far off, inside the cloud, on the drums of the list: up in a twentieth of a second, down in a third */
const bolt=list=>put((K,s,T)=>{let f=0;for(const [d,k] of list){const q=T-d;f=Math.max(f,k*(q<0?ss(-.05,0,q):exp(-q*4.5)));}K.sky.mix('storm','stormlit',f>.004?Math.min(.999,f):0);K.flash=.05*f;});
const W0=-.06;

/* ==== 0:00  a steel drum, alone. Every note is a drop that falls from the truck into still water ==== */
const dropsAt=(list,spot)=>put((K,s,T)=>NOTES().forEach(([d,k],i)=>{if(d<list[0]||d>list[1])return;const p=spot(i),sd=K.clock(K.shot,d);if(s>=sd)K.floodHit(p[0],p[1],.006+.010*k,sd);K.drop&&K.drop({p:[p[0],p[1]],at:sd,r:.0045+.002*k});}));
shot('drops',0,t(2),{near:.012,pre:.8,look:glass(du(PI/2+.18)),grime:0,trucks:()=>[{path:still(1.4,Z-4.6),face:PI-.5,dark:true}],set:()=>dropsAt([.2,t(2)],i=>[[-.10,-.62],[.16,-.80],[.02,-1.05],[-.24,-.92],[.28,-.60],[.10,-.70]][i%6].map((v,j)=>v+(j?Z:0))),
  each:(K,s,T)=>{K.expo=ss(0,.45,T);lens([0,W0,Z-.8],7);},cam:(K,T,s)=>({eye:[-.10+.030*s,.115+.006*s,Z],at:[.02+.02*s,-.09,Z-1.05],fov:.60,free:true})});
shot('bumper',t(2),t(3),{near:.02,pre:.8,look:glass(du(PI/2-.12)),grime:0,trucks:()=>[{path:still(1.9,Z-1.6),face:PI-.05,dark:true}],set:()=>dropsAt([t(2)-.3,t(3)],i=>[-.86+.14*(i%3),Z-1.05+.16*((i*2)%3)]),
  each:(K,s,T)=>{lens([-.72,.05,Z-.9],9);},cam:(K,T,s)=>({eye:[-1.75+.05*s,.36,Z+.62-.04*s],at:[.1,.30,Z-1.7],fov:.50,free:true})});
shot('name',t(3),t(4),{look:glass(du(PI/2+.10,{sunDisc:3})),grime:0,set:()=>{palms({box:[-34,-15,Z-74,Z-48],n:7,seed:3});palms({box:[21,40,Z-90,Z-56],n:6,seed:8});},trucks:()=>[{path:still(-7.5,Z-64),face:.0,dark:true}],each:K=>{},cam:(K,T,s)=>({eye:[-.5+.25*s,1.0+.12*s,Z],at:[2.0,6.4,Z-64],fov:.40})});

/* ==== 0:08  the bass comes in, and a wheel starts to turn ==== */
shot('wheel',t(4),t(5),{look:du(PI/2+.5,{flood:{big:.9,fine:1.8}}),near:.05,trucks:()=>[{path:go(0,Z,0,launch(5.2,30)),face:0,spin:s=>s<0?0:2.5*ss(0,.25,s)*exp(-s*1.1)}],each:(K,s,T)=>{K.lampK=.10;lens(()=>K.add(K.car(0).p,[1.3,-.6,.9]),8);},
  cam:(K,T,s)=>({eye:[3.4+.5*s,.24,Z+3.9-.25*s],at:[1.9+launch(5.2,30)(s)*.55,.62,Z+.6],fov:.52})});
shot('alone',t(5),t(6),{look:du(PI/2+.10,{sunDisc:3}),set:()=>{palms({row:[[-24,Z-150],[40,Z-138]],step:7,seed:5});palms({box:[13,18,Z-46,Z-40],n:2,seed:2});},trucks:()=>[{path:go(-13,Z-120,0,15),spin:5}],each:K=>{K.lampK=.12;},cam:(K,T,s)=>({eye:[0,1.5+.10*s,Z],at:[1.5+1.6*s,5.6,Z-120],fov:.27})});
/* the world the wrong way up: what we take for the sky is the water. Then a truck runs through it, and it breaks */
shot('under',t(6),t(7),{flip:true,look:du(PI/2-.12,{flood:{ripple:.35}}),near:.06,trucks:()=>[{path:go(-12,Z-9.5,0,13),spin:7}],each:(K,s)=>{K.lampK=.10;},cam:(K,T,s)=>({eye:[0,1.15,Z],at:[3-1.2*s,-3.8,Z-40],up:[.05-.03*s,1,0],fov:.80})});
shot('run',t(7),t(8),{key:t(8),look:du(PI/2+.55,{flood:{mist:.4},face:5,LOOK:{hl:.6},film:{glare:1.5}}),trucks:()=>[{path:go(0,Z-3.4,-PI/2,s=>s<0?26*s-3.2*s*s:26*s),spin:9}],set:()=>wet(t(8)-.10,1),each:(K,s,T)=>{K.lampK=.12+.08*ss(-1.2,0,s);K.expo=1-.30*ss(-1.5,-.1,s);},
  cam:(K,T,s)=>({eye:[1.75,.62,Z],at:[.3,1.25+.5*ss(-2,0,s),Z-30],fov:mix(.26,.46,ss(-1.5,0,s))})});

/* ==== 0:16  the drop. Four gaps in the bass, and in each the water stands still in the air ==== */
const G1=t(9,1),W1=gap(17.23,G1,.13),one=(K,S,spin)=>[D({at:[0,Z],yaw:0,spin,V:[[-1.7,26],[-.4,18],[1.5,22]],turn:[[-1.75,-.25],[-1.15,1.30],[.55,1.30],[1.5,.25]]})];
shot('drop',t(8),17.20,{key:G1,warp:W1,look:du(PI+.2,{face:6,flood:{big:1.5,mist:.4}}),trucks:(K,S)=>one(K,S,8),each:(K,s,T)=>{K.lampK=.10;K.expo=1+.22*exp(-Math.max(0,T-t(8))*2.5);},cam:K.track((T,s)=>[7.4-1.4*(s+1.4),-.6,-.50],[-.6,.3,.35],.72,{thump:.14,k:6})});
shot('hang',17.20,G1-.06,{key:G1,warp:W1,look:du(PI/2+.05,{flood:{big:1.6,mist:.4,fine:1.6}}),trucks:(K,S)=>one(K,S,8),near:.08,each:K=>{K.lampK=.4;},cam:(K,T,s)=>({eye:[4.4-.35*(T-17.2),.42+.10*(T-17.2),Z+6.6],at:[-.3+.5*(T-17.2),1.35,Z],fov:.72})});
shot('open',G1-.06,t(10),{key:G1,warp:W1,look:top(du(PI/2,{flood:{spray:.7,fine:2}}),12),trucks:one,each:K=>{K.lampK=.1;},cam:(K,T,s)=>{const p=K.F[0].path(s-.12),u=s5((s+.1)/1.7);return {eye:[p[0]-2+3*u,6.5+4.5*u,p[1]+11+5*u],at:[p[0],.2,p[1]-1.5],fov:.72,free:true};}});
shot('tyre',t(10),21.17,{look:du(PI/2+.2,{flood:{mist:.5,big:1.2,spray:.5,fine:2}}),set:()=>palms({row:[[-10,Z-13],[90,Z-13]],step:8,seed:6}),near:.06,shutter:.6,trucks:()=>[{path:go(0,Z,0,27),spin:7}],each:K=>{K.lampK=.05;K.expo=.9;},cam:K.bolt((T,s)=>[-.25+.45*s,-.40+.05*s,2.45-.35*s],[2.1,-.70,.95],.80)});
/* across the sun, in one breath */
const G2=t(11,1),W2=gap(21.17,G2,.15),two=()=>[D({at:[1,Z-86],yaw:.1,V:[[-1.5,25],[0,18],[1.5,22]],turn:[[-1.4,.2],[-.8,-1.2],[.7,-1.2],[1.6,-.1]]})];
shot('sun',21.17,G2-.03,{key:G2,warp:W2,look:du(PI/2+.08,{sunDisc:3,flood:{mist:.4}}),trucks:two,each:K=>{K.lampK=.15;},cam:(K,T,s)=>({eye:[0,.62,Z],at:[-1.2+1.6*(T-21.17),2.8,Z-86],fov:.14})});
shot('out',G2-.03,t(12),{key:G2,warp:W2,look:du(PI/2-.5,{flood:{big:1.0,mist:.05,spray:.6,fine:1.8}}),trucks:two,each:K=>{K.lampK=.08;K.expo=1.12;},cam:K.track((T,s)=>[-6.0+1.8*s,-5.6,-.35],[2,.2,.15],.72,{thump:.14,k:6})});
/* a second truck: petrol */
shot('two',t(12),24.89,{look:du(.42,{face:7}),trucks:()=>[{path:go(0,Z,0,24),spin:9},{path:go(0,Z,0,s=>24*s-3.6+2.2*ss(0,1.0,s),s=>-4.4),spin:9}],each:K=>{K.lampK=.08;},cam:K.track((T,s)=>[9.2-1.1*s,-1.2,-.42],[0,-1.8,.25],.62,{thump:.12})});
/* two circles that touch: tail to tail */
const G3=t(13,1),W3=gap(24.89,G3,.14),kiss=()=>[D({at:[0,Z+3.3],yaw:0,V:16,turn:[[-1.2,-.1],[-.6,-1.5],[9,-1.5]],hang:.95}),D({at:[0,Z-3.3],yaw:PI,V:16,turn:[[-1.3,-.1],[-.7,-1.5],[9,-1.5]],hang:.95})];
shot('kiss',24.89,G3-.03,{key:G3,warp:W3,look:du(PI/2+.04),trucks:kiss,near:.08,each:K=>{K.lampK=.15;},cam:(K,T,s)=>({eye:[1.0-.5*(T-24.89),.60,Z+13.0-.5*(T-24.89)],at:[.2,1.7,Z],fov:.74})});
shot('eight',G3-.03,t(14),{key:G3,warp:W3,look:top(du(PI/2,{flood:{bars:0,spray:.5,fine:2}}),12),trucks:kiss,each:K=>{K.lampK=.08;},cam:(K,T,s)=>{const a=1.25+.20*s,u=s5((s+.1)/1.7);return {eye:[cos(a)*(24+14*u),13+14*u,Z+3+sin(a)*(24+14*u)],at:[0,0,Z+4],fov:.84,free:true};}});
/* mud comes off the back wheel, straight at us */
const G4=t(15,1),W4=gap(29.02,G4,.12),far4=()=>[D({at:[0,Z],yaw:PI/2,V:[[-2.5,26],[-.2,22],[1.4,5]],turn:[[-2.4,0],[-1.2,.35],[-.4,-.45],[.2,0]],slip:[[-1.6,.12],[-.6,-.35],[-.1,-.30],[1.05,-PI]],steer:s=>-.35*ss(-1.2,-.5,s)*(1-ss(.35,.8,s)),spin:s=>14*(1-ss(.1,.5,s))})];
shot('toward',t(14),29.02,{key:G4,warp:W4,look:du(-PI/2+.5,{face:7,flood:{big:1.7,mist:.35}}),trucks:far4,each:(K,s)=>{K.lampK=.08;},cam:K.track((T,s)=>[8.8-2.3*(s+1.3),2.2-1.2*(s+1.3),-.40],[-2,-.2,.4],.62,{thump:.12})});
shot('dig',29.02,G4-.03,{key:G4,warp:W4,near:.05,look:du(PI/2-.18,{flood:{glass:.2,big:1.05,fine:1.6,mist:.4}}),trucks:far4,each:(K,s,T)=>{K.lampK=.1;K.expo=1+.35*ss(29.1,30.2,T);},cam:(K,T,s)=>{const q=K.F[0].path(-.12);return {eye:[q[0]+1.5-.1*(T-29),.38,q[1]+6.4],at:[q[0]+.2,1.25,q[1]],fov:.72};}});
/* and round it goes: a hundred and eighty degrees, and looks at us */
shot('round',G4-.03,t(16),{key:G4,warp:W4,look:du(PI/2+.3,{face:7,film:{glare:1.3},flood:{big:1.1,mist:.35}}),trucks:far4,each:(K,s,T)=>{K.lampK=.08;K.expo=.65+.35*ss(.3,1.4,s);},cam:K.stand([3.6,.55,Z+3.8],(T,s)=>.60-.28*ss(.5,1.4,s),{k:9,up:.1,hand:.05,thump:.2})});

/* ==== 0:32  the pack, in the afterglow ==== */
shot('pack',t(16),t(17),{look:em(PI/2+.4,{face:8,LOOK:{hl:.7},film:{glare:1.5}}),trucks:()=>pack(0,Z-70,-PI/2,27,{w:.9,d:.7}),each:K=>{K.lampK=.06+.06*K.thump(K.T);},cam:(K,T,s)=>({eye:[1.5,1.0,Z],at:[0,3.0-.8*s,Z-60],fov:.22+.12*s})});
const weave=(u,v,yaw,V,A,P,n=3)=>Array.from({length:n},(_,i)=>{const ph=i*2*PI/n,p=go(u,v,yaw,s=>V*s+4.6*cos(2*PI*s/P+ph),s=>A*sin(2*PI*s/P+ph));return {path:p,spin:11,slip:s=>-.30*cos(2*PI*s/P+ph)};});
shot('braid',t(17),t(18),{look:top(em(-PI/2,{flood:{bars:0}}),6),trucks:()=>weave(0,Z,PI/2,26,5.2,2*BAR),each:(K,s,T)=>{K.lampK=.1;},cam:(K,T,s)=>({eye:[3*sin(s*.5),14+1.5*s,Z-26-26*s],at:[0,0,Z+10-26*s],fov:.74})});
shot('sheet',t(18),t(19),{look:em(-PI/2-.8,{flood:{mist:.02,dirt:.02,spray:.85,big:1.75,fine:2,shut:.17,glass:.6}}),near:.08,shutter:.6,trucks:()=>[{path:go(0,Z,PI,31),spin:10},{path:go(0,Z,PI,s=>31*s+11-3*s,-5.6),spin:10}],each:K=>{K.lampK=.12;},cam:K.track((T,s)=>[-3.4+3.6*s,5.0-.5*s,-.70],[1.1,-2.5,.10],.80,{thump:.14,k:7})});
shot('flower',t(19),t(20),{look:top(em(PI/2,{flood:{spray:.6,fine:2,bars:0}}),12),trucks:()=>flower(0,Z,12.5,1.22),each:(K,s,T)=>{K.lampK=.12;},cam:(K,T,s)=>{const u=s5(cl(s/1.9,0,1)),a=1.1+.24*s;return {eye:[cos(a)*(22+3*u),8+11*u,Z+sin(a)*(22+3*u)],at:[0,0,Z],fov:.86,free:true};}});
/* three on one line, one behind the other, swinging from side to side */
const snake=(u,v,yaw,V=20,q={})=>D(Object.assign({at:[u,v],yaw,V,turn:s=>1.15*sin(s*2.1),lead:.3},q));
shot('chain',t(20),t(21),{key:t(20,2),look:em(PI/2-.1,{LOOK:{hl:.6},film:{glare:1.3},flood:{mist:.15,dirt:.05,big:1.8}}),trucks:()=>{const d=snake(-1,Z-46,-PI/2+.15);return [d,A(d,{t:.62}),A(d,{t:1.24})];},each:K=>{K.lampK=.17;},cam:(K,T,s)=>({eye:[2.5-.4*s,1.1,Z],at:[-.5+6.8*s+3.6*s*s,1.7,Z-40],fov:.29+.02*s})});
/* three walls of water, a drum each */
const D3=[42.11,42.66,43.11];
shot('walls',t(21),t(22),{key:D3[0],near:.06,look:em(PI+.05,{film:{glare:1.3},flood:{mist:.16,dirt:.02}}),set:()=>{wet(D3[2]+.03,.5,{run:0,bead:2.2,sheet:.12});},trucks:()=>D3.map((d,i)=>({path:go(1.2-27*(d-D3[0]),Z-[0,.5,-.8][i],0,27),spin:10,paint:K.PAINT[[0,2,1][i]].paint})),each:(K,s,T)=>{K.lampK=.2;K.expo=1+1.1*ss(D3[2]+.02,D3[2]+.34,T);},cam:(K,T,s)=>{const a=mix(-2.93,-.42,ss(D3[2]-.05,D3[2]+.34,T)),e=[1.6-.2*s,.62,Z+3.5];return {eye:e,at:[e[0]+26*cos(a),1.5-.3*s,e[2]+26*sin(a)],fov:.66};}});
shot('gone',t(22),t(23),{look:em(PI/2,{flood:{big:.85,mist:.7,dirt:.1}}),set:()=>{palms({row:[[-13,Z-20],[-13,Z-190]],step:10,seed:4});palms({row:[[17,Z-28],[17,Z-190]],step:11,seed:9});},trucks:()=>pack(0,Z-6,PI/2,29,{w:.75,d:.75}),each:(K,s,T)=>{},cam:(K,T,s)=>({eye:[-2,1.2+5.5*s5(s/2.1),Z+4],at:[14,5.0+1.0*s,Z-120],fov:.50-.05*s})});

/* ==== 0:45  they stand still, and the stars come out ==== */
const PARK=[[-9,-26,.5],[-2.6,-30,.2],[4.6,-27,-.1],[11.5,-31,-.35],[19,-28,-.7]];
shot('lapse',t(23),t(26),{look:glass(Object.assign(em(0),{sunAz:undefined,fall:0,sky:'ember',skyAt:{milky:PI/2-.12}})),set:()=>{palms({box:[-30,-12,Z-48,Z-22],n:6,seed:12});palms({box:[16,44,Z-60,Z-36],n:7,seed:15});},trucks:()=>PARK.map(([x,z,f])=>({path:still(x,Z+z),face:f-PI/2+.2,dark:true})),each:(K,s,T)=>{{const q=FALL(45.5)-1,u=cl(s/(3*BAR-.15)),A=.16;if(u<A)K.sky.mix('ember','blue',mix(q,1,1-Math.pow(1-u/A,1.0)));else K.sky.lapse(['blue','stars'],(u-A)/(1-A),{ease:[.10,.35],out:.10});}},cam:(K,T,s)=>({eye:[-3+.45*s,1.0+.06*s,Z],at:[2.0+.2*s,5.2+.55*s,Z-30],fov:.86})});
/* lamps come on, one drum each, then it wakes */
const LD=[t(26,1),t(26,2.6),54.39,54.88,55.19];
shot('wake',t(26),t(28),{look:glass(st(-PI/2+.9,{face:6,flood:{bars:0}})),set:()=>palms({box:[-26,30,Z-60,Z-22],n:14,seed:21}),pre:1.5,trucks:()=>[{path:still(0,Z),face:-PI/2-.05,lift:pump([54.39-t(26),55.19-t(26)],.22),spin:s=>10*ss(54.9-t(26),55.3-t(26),s)}],each:(K,s,T)=>{let k=.005;LD.forEach((d,i)=>{k+=[.12,.15,.35,.25,.6][i]*(ss(d-.05,d+.03,T)+.6*(T>d?exp(-(T-d)*5):0));});K.lampK=k/5;edge(.5);lens(()=>K.car(0).p,5);},cam:(K,T,s)=>({eye:[-3.4+.55*s,.85+.05*s,Z+7.6-.35*s],at:[.3,1.62-.03*s,Z],fov:.60})});
shot('go',t(28),t(29),{look:st(-PI/2-1.1,{face:3,flood:{bars:0,mist:.3}}),set:()=>palms({box:[-34,34,Z+6,Z+60],n:16,seed:22,clear:[[0,Z,14]]}),trucks:()=>pack(0,Z,PI/2,s=>launch(10,40)(s+.25)-.3,{n:3,w:1.15,d:.8,spin:s=>18*ss(-.45,-.1,s),sw:0,x:()=>({face:PI/2})}),each:(K,s,T)=>{K.lampK=mix(.03,.055,ss(0,.8,s));K.expo=mix(.55,1,ss(.05,1.15,s));},cam:K.track((T,s)=>[10.5-2.2*s,-2.6,-.35],[-2,0,.1],.66,{thump:.16,k:6})});
shot('skim',t(29),t(30),{look:st(PI/2,{flood:{big:1.3,mist:.6,dirt:.05}}),near:.06,shutter:.6,set:()=>{posts({row:[[-6,Z+40],[-6,Z-120]],step:6});palms({row:[[-12,Z+20],[-12,Z-150]],step:9,seed:31});palms({row:[[14,Z],[14,Z-170]],step:12,seed:33});},trucks:()=>[{path:go(0,Z,PI/2,30,s=>1.2*sin(s*2)),spin:9},{path:go(0,Z,PI/2,s=>30*s+5+3.8*s,s=>5.0),spin:9}],each:(K,s,T)=>{K.lampK=.30;K.car(0).lampK=.10;},cam:K.bolt([2.6,-.48,-1.3],[12,-.55,.6],.86,{level:.8})});
/* a flare in the water, and a truck that cannot leave it alone */
const G5=62.28,W5=gap(61.30,G5,.16),RF=9.5,round=()=>[{path:s=>ring(0,Z,RF,1.55,-PI/2+.3)(s),slip:-.86,spin:15}];
shot('flare',t(30),61.30,{key:G5,warp:W5,look:st(PI/2+.6,{flood:{dirt:0}}),set:()=>{flare(0,Z);},trucks:round,each:(K,s,T)=>{K.lampK=.35;},cam:(K,T,s)=>{const a=PI/2+.18*(T-t(30));return {eye:[cos(a)*19,.75,Z+sin(a)*19],at:[0,1.6,Z],fov:.72};}});
shot('red',61.30,G5-.03,{key:G5,warp:W5,near:.06,look:st(PI/2+.2,{flood:{dirt:0,glass:.6,fine:1.6,ropes:.25}}),set:()=>{flare(0,Z);},trucks:round,each:K=>{K.lampK=.35;},cam:(K,T,s)=>{const p=K.F[0].path(-.05);return {eye:[p[0]*1.62+1.4-.4*(T-61.3),.50,Z+(p[1]-Z)*1.62],at:[p[0]*.8,1.5,Z+(p[1]-Z)*.8],fov:.80};}});
shot('circle',G5-.03,t(32),{key:G5,warp:W5,look:top(st(PI/2),6),set:()=>{flare(0,Z);},trucks:round,each:K=>{K.lampK=.22;},cam:(K,T,s)=>Object.assign(down(0,29+5*s,Z,.2*s),{fov:.86})});
shot('beams',t(32),t(33),{look:st(PI/2,{LOOK:{hl:.8},film:{glare:1.4},flood:{grit:.3,dirt:0}}),near:.08,set:()=>wet(t(33)-.32,.35,{run:0,bead:2.2}),trucks:()=>pack(0,Z-52,-PI/2,30,{w:1,d:.6}),each:(K,s,T)=>{K.lampK=.15+.17*K.thump(T);},cam:(K,T,s)=>({eye:[2.5,.55,Z],at:[.6,1.9,Z-40],fov:.62})});
/* sideways through a gate of two flares */
const G6=65.68,gate=()=>[D({at:[0,Z-20],yaw:-PI/2-.95,V:[[-2,25],[0,17],[1.6,21]],turn:[[-1.2,.15],[-.6,1.25],[.7,1.25],[1.5,.2]]})];
shot('gate',t(33),t(34),{key:G6,look:st(PI/2-1.3),set:()=>{flare(-4.4,Z-20);flare(4.6,Z-19);},trucks:gate,each:K=>{K.lampK=.16;},cam:K.stand([1.2,.6,Z-6.5],.80,{k:10,up:.3,hand:.05,thump:.2})});
shot('grass',t(34),68.28,{look:st(PI/2+.4,{flood:{bars:0,mist:.5}}),near:.05,shutter:.55,set:()=>{reeds({box:[-16,16,Z-70,Z+8],n:1400,patch:.35,clear:[go(0,Z,PI/2,29,s=>1.0*sin(s*2.4))],w:2.5});palms({row:[[-10,Z],[-10,Z-120]],step:8,seed:41});palms({row:[[11,Z-6],[11,Z-120]],step:9,seed:43});},trucks:()=>[{path:go(0,Z,PI/2,29,s=>1.0*sin(s*2.4)),spin:9}],each:K=>{K.lampK=.10;edge(.5);},cam:K.bolt([-.2,-.32,-2.0],[14,-.35,-.6],.90,{level:.8})});

/* ==== 1:08  the bass stops. A flute. The world holds its breath ==== */
const W6=[[68.0,1],[68.45,.06],[E1-.20,.06],[E1,1]],breath=()=>[D({at:[0,Z],yaw:0,V:[[-1.6,25],[0,18],[1.6,23]],turn:[[-1.5,0],[-.8,-1.3],[.8,-1.3],[1.8,-.1]],hang:.95}),D({at:[-13,Z-7],yaw:0,V:[[-1.6,24],[0,18],[1.6,23]],turn:[[-1.3,0],[-.6,-1.3],[.8,-1.3],[1.8,-.1]],hang:.95})];
shot('breath',68.28,69.75,{key:E1,warp:W6,near:.05,look:mo(PI/2+.15,{face:2}),trucks:breath,each:(K,s,T)=>{K.lampK=.065;},cam:(K,T,s)=>({eye:[3.6-.5*(T-68.3),.45+.12*(T-68.3),Z+5.6],at:[-.3-.3*(T-68.3),1.55,Z],fov:.74})});
shot('glass',69.75,70.62,{key:E1,warp:W6,near:.05,look:mo(PI+.28,{film:{glare:1.3},flood:{dirt:0,glass:.6,fine:1.6}}),trucks:breath,each:(K,s,T)=>{K.lampK=.13;},cam:(K,T,s)=>({eye:[4.6-.5*(T-69.7),.55+.15*(T-69.7),Z-4.8],at:[-2.5,1.35,Z-.6],fov:.70})});
/* and it falls: on the drum the water lights up, from the wheels back along the way they came */
shot('ignite',70.62,t(37),{key:E1,warp:W6,look:mo(PI/2+.03),trail:{life:3.2,k:2.0,w:.2},trucks:breath,set:()=>{palms({box:[-46,60,Z-96,Z-50],n:26,seed:51});put((K,s,T)=>{wave(0,Z,E1,{speed:38,life:1.3,k:.8,tail:1.0});});},each:(K,s,T)=>{K.lampK=.2;edge(1.2*GLOW(T)*(1-ss(.45,.95,s)),[-2.6,.5,-2.2],[.10,.62,1]);edge(.45,[2.0,3.6,4.5]);},cam:(K,T,s)=>{const u=s5((T-70.62)/2.4);return {eye:[-3+14*u,3.2+14.5*u,Z+17+27*u],at:(a=>[mix(-1,a[0],u),1.2,mix(Z-3,a[1],u)])(mix(K.F[0].path(s),K.F[1].path(s),.5)),fov:.84};}});
shot('gallop',t(37),t(38),{look:mo(.25),set:()=>{palms({row:[[-20,Z-19],[150,Z-19]],step:10,seed:52,bank:0});palms({row:[[-20,Z+20],[150,Z+20]],step:12,seed:53});},trucks:()=>pack(0,Z,0,30,{w:.95,d:.8,spin:11}),each:K=>{K.lampK=.5;},cam:K.track((T,s)=>[-27-2*s,-9,5.4+1.0*s],[10,2,-.5],.74,{thump:.12,k:4})});
shot('claw',t(38),t(39),{look:mo(-PI/2+.7),near:.07,shutter:.6,trucks:()=>[{path:ring(0,Z,11,1.7,PI),slip:-.80,spin:15,paint:'#c04a30'}],each:(K,s,T)=>{K.lampK=.7;const q=ss(.25,.9,s);K.lamps.push({p:[0,3.4,Z],r:18,col:[16*q,18*q,20*q],type:0});},cam:K.track((T,s)=>[-5.6+.5*s,2.6,-.45],[-.4,-.4,-.05],.68,{thump:.16,k:9})});
shot('milky way',t(39),79.90,{look:glass(st(PI/2+.12)),set:()=>palms({box:[-34,36,Z-150,Z-124],n:12,seed:54}),trucks:()=>[0,17,34,51].map((b,i)=>({path:go(-6,Z-112,0,19,s=>1.2*sin(s*.8+i),b),spin:6})),each:K=>{K.lampK=.35;K.expo=1.2;},cam:(K,T,s)=>({eye:[0,1.4,Z],at:[-9+1.5*s,12.5,Z-112],fov:.37})});
/* the pendulum: left round one flare, right round the next */
const G7=81.86,W7=gap(79.93,G7,.16),pend=()=>{const d=D({at:[0,Z-14],yaw:-PI/2-.5,V:[[-2,24],[0,17],[2,20]],turn:[[-2.2,-1.1],[-.9,-1.2],[-.1,1.35],[.9,1.35],[1.6,-.9]],lead:.30,hang:.95});return [d,A(d,{t:.75})];};
shot('pendulum',79.90,G7-.03,{key:G7,warp:W7,near:.06,look:mo(PI/2+.25),set:()=>{flare(5.8,Z-14.5,{smoke:.35});flare(-6.5,Z-34,{smoke:.6});},trucks:pend,each:K=>{K.lampK=.12;},cam:(K,T,s)=>({eye:[-3.6+.5*(T-80),.55+.1*(T-80),Z-4.8],at:[.2+.4*(T-80),1.45,Z-15],fov:.74})});
shot('swing',G7-.03,t(42),{key:G7,warp:W7,look:mo(-1.75,{flood:{mist:.3}}),set:()=>{flare(5.8,Z-14.5,{smoke:.35});flare(-6.5,Z-34,{smoke:.6});},trucks:pend,each:K=>{K.lampK=.15;K.car(1).lampK=.5;},cam:K.track((T,s)=>[-6.4+1.0*s,-2.6,.1],[3,.2,.1],.74,{k:6,thump:.14})});

/* ==== 1:23  the duel ==== */
shot('three',t(42),t(43),{look:st(PI/2,{LOOK:{hl:.7}}),set:()=>wet(t(43)-.22,.4,{run:0,sheet:.1,from:[.97,.08]}),trucks:()=>[0,1,2].map(i=>({path:go(0,Z-66,-PI/2,32,s=>[0,-4.8,4.8][i],[0,2.5,2.5][i]),spin:11})),each:(K,s)=>{K.lampK=.25-.19*ss(.7,1.5,s);},cam:(K,T,s)=>({eye:[2.4,.45,Z+.5],at:[.4,1.6+1.2*ss(1.0,1.96,s),Z-30],fov:.62+.12*ss(.8,1.96,s)})});
const duel=(V=22)=>{const d=D({at:[0,Z],yaw:PI/2,V,turn:s=>1.05*sin(s*1.55+.4)});return d;};
shot('duel1',t(43),t(44),{look:mo(-PI/2+.5,{film:{glare:1.3},flood:{big:1.05,mist:.45}}),trucks:()=>{const d=duel();return [Object.assign({},d,{paint:'#c04a30'}),A(d,{t:.5,lat:-2.4,paint:'#dfe5e6'})];},each:K=>{K.lampK=.25;edge(.35);},cam:K.track((T,s)=>[7.4-.5*s,-2.9,.55],[-5,-.2,.2],.66,{k:6,hand:.09,thump:.16})});
shot('duel2',t(44),t(45),{key:t(43),near:.05,look:mo(PI/2-.6,{flood:{big:1.1,mist:.6,spray:.8,shut:.6,fine:1.5}}),trucks:()=>{const d=duel();return [Object.assign({},d,{paint:'#c04a30'}),A(d,{t:.55,paint:'#dfe5e6'})];},each:K=>{K.lampK=.5;},cam:K.bolt([-.3,1.62,.62],[7,.55,.15],.86,{car:1,level:.5})});
shot('duel3',t(45),t(46),{key:t(45,2),look:mo(PI/2+.1),set:()=>{[-21,-7,8,23].forEach((x,i)=>flare(x,Z-15.5+1.2*(i%2)));},trucks:()=>{const d=D({at:[0,Z-34],yaw:0,V:21,turn:[[-1.4,.2],[-.6,-.55],[.6,-.55],[1.4,.3]],gain:1.3});return [d,A(d,{t:-.30,lat:-4.6,paint:'#c04a30'})];},each:K=>{K.lampK=.2;edge(1.5,[-2.5,3.6,5.0]);},cam:(K,T,s)=>({eye:[-3+1.0*s,.9,Z],at:[1.0+20*s,1.3,Z-34],fov:.36})});
const GROVE=[[-7,-14],[7.2,-34],[-7.2,-52],[7.6,-70],[-7,-88],[7.4,-108]];
shot('grove',t(46),t(47),{look:mo(PI/2-.15,{flood:{big:1.1,mist:.6}}),set:()=>{palms({at:GROVE.map(([x,z])=>[x,Z+z]),gap:1.5,kinds:[1,4,0],seed:60});palms({row:[[-15,Z-10],[-15,Z-150]],step:9,seed:61});palms({row:[[16,Z-10],[16,Z-150]],step:9,seed:62});},
  trucks:()=>[{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.5)),spin:11,slip:s=>-.30*cos(s*1.72+.8)},{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.9),-13),spin:11,slip:s=>-.30*cos(s*1.72+1.2),paint:'#c04a30'}],each:(K,s,T)=>{K.lampK=.3;},cam:K.track((T,s)=>[-9+.8*s,2.2,.7],[10,0,.5],.88,{k:4,thump:.12})});
shot('dirt',t(47),t(48),{key:t(46),look:mo(-PI/2+.1,{flood:{mist:.6,big:1.05,shut:.6}}),near:.06,shutter:.6,set:()=>{palms({row:[[-15,Z-10],[-15,Z-150]],step:9,seed:61});palms({row:[[16,Z-10],[16,Z-150]],step:9,seed:62});},trucks:()=>[{path:go(0,Z+6,PI/2,28,s=>3.4*sin(s*1.72+.5)),spin:15,slip:s=>-.22*cos(s*1.72+.8)}],each:(K,s,T)=>{K.lampK=.2;edge(.35);},cam:K.bolt([3.4,-.28,2.05],[-1.4,-.55,.9],.72,{level:.7})});
shot('long night',t(48),96.62,{look:top(st(PI/2),7),trail:{high:3.4},trucks:()=>weave(0,Z,PI/2,30,7,2*BAR),each:(K,s,T)=>{K.lampK=.12;},cam:(K,T,s)=>({eye:[3*sin(s*.5),14+1.5*s,Z-26-30*s],at:[0,0,Z+10-30*s],fov:.74})});
/* a hole full of water, taken at full speed */
const G8=97.08;
shot('wall',96.62,t(50),{key:G8,near:.06,look:mo(PI/2+.2,{flood:{mist:.1,big:1.3,dirt:0}}),set:()=>{put((K,s)=>{[[-.9,1.6],[.9,1.6],[-.9,-1.3],[.9,-1.3]].forEach(([l,b],i)=>K.floodHit(l,Z+(i>1?2.6:0),1.8,(i>1?.10:0),[0,24]));});},trucks:()=>[{path:go(0,Z-1.5,-PI/2,s=>s<0?27*s:27*s-5*s*s*ss(0,.5,s)*(s<1.2?1:1.2/s)),spin:10}],each:(K,s)=>{K.lampK=.30-.22*ss(-.35,.15,s);},cam:K.stand([-3.4,.55,Z+13.5],.70,{k:12,up:.15,hand:.03,thump:.25})});
shot('close',t(50),100.54,{look:mo(PI-.3,{flood:{big:1.1,spray:.5,fine:1.4}}),near:.06,set:()=>{flare(0,Z,{col:'white'});},trucks:()=>[{path:ring(0,Z,8.6,-1.75,2.2),slip:.88,spin:16}],each:K=>{K.lampK=.2;edge(.4,[4,3.6,4]);},cam:(K,T,s)=>{const a=1.05-.10*s;return {eye:[cos(a)*15.6,.95,Z+sin(a)*15.6],at:[cos(a+.15-.75*ss(.6,1.8,s))*4,1.35,Z+sin(a+.15-.75*ss(.6,1.8,s))*4],fov:.74};}});
const G9=101.00,W9=gap(100.54,G9,.22);
shot('mirror pair',100.54,t(52),{key:G9,warp:W9,look:mo(PI/2),trucks:()=>[D({at:[-4.9,Z],yaw:-PI/2-.55,V:[[-1,24],[.4,15],[1.5,5]],turn:[[-.9,0],[-.2,-1.2],[1.2,-1.0]]}),D({at:[4.9,Z],yaw:-PI/2+.55,V:[[-1,24],[.4,15],[1.5,5]],turn:[[-.9,0],[-.2,1.2],[1.2,1.0]]})],each:(K,s,T)=>{K.lampK=.25*(1-.7*ss(102,t(52),T));edge(.6,[0,3.6,5.0]);},cam:(K,T,s)=>({eye:[0,1.0+.5*s,Z+23+4.5*s],at:[0,2.2,Z],fov:.90})});

/* ==== 1:42  it goes quiet. Nobody drives ==== */
shot('sleep',t(52),t(54),{look:glass(st(PI/2+.42)),pre:1.2,trail:0,set:()=>palms({box:[-40,44,Z-70,Z-26],n:15,seed:71}),trucks:()=>[{path:still(0,Z),face:PI-.45,dark:false}],each:(K,s,T)=>{K.lampK=.04;K.expo=.35+.75*ss(0,1.0,s);edge(.5,[-2.5,3.0,-4]);K.drips&&K.drips({car:0,k:1.6,at:t(52)-.8});lens(()=>K.car(0).p,4);},cam:(K,T,s)=>({eye:[-4.6+.42*s,.62+.05*s,Z+7.8+.35*s],at:[-.4+.2*s,2.3+.25*s,Z],fov:.80})});
/* the drone looks down: a truck in the sky */
shot('space',t(54),109.30,{trail:0,glow:.3,look:(l=>{Object.assign(l.flood,{ripple:.05,foam:.1,wake:.3,bars:0,ruts:0});return l;})(top(st(PI/2+.4,{flood:{swell:.2,spray:.1}}),14)),trucks:()=>[{path:go(-5,Z+1,.25,3.0),spin:0}],each:(K,s,T)=>{K.lampK=.04;K.tracks.push({path:K.F[0].path,s0:s-9,s1:s+.7,w:1,k:0,mid:K.F[0].path(s-9),reach:[0,27.3],grow:.999,front:14,glow:1.1*GLOW(T),col:BLUE});},cam:(K,T,s)=>Object.assign(down(-1+.6*s,17+3.2*s,Z,.25+.10*s),{fov:.86})});
const LT=[109.34,109.66,109.84,110.15];
shot('five lamps',109.30,t(56),{trail:0,set:()=>palms({box:[-60,60,Z-110,Z-78],n:24,seed:72}),look:to(PI/2+.12,{film:{glare:1},flood:{bars:0}}),pre:1,trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.42;return {path:still(cos(a)*22,Z+sin(a)*22-44),face:-PI/2+(i-2)*.25,lift:pump([110.15-109.30],.2)};}),each:(K,s,T)=>{K.lampK=.3;const on=[LT[3],LT[1],LT[0],LT[2],LT[3]];[GAME.car,...K.list].forEach((c,i)=>{c.lampK=.28*ss(on[i]-.04,on[i]+.02,T);});},cam:(K,T,s)=>({eye:[-1.6+.6*s,.9,Z-5-1.2*s],at:[-.6,3.4+.4*s,Z-24],fov:.78})});

/* ==== 1:50  everything at once. A storm far off, five flares, five trucks ==== */
const FIVE=()=>[0,1,2,3,4].forEach(i=>{const a=.63+i*2*PI/5;flare(cos(a)*14,Z+sin(a)*14);});
shot('burst',t(56),t(57),{look:to(PI/2+.22),set:()=>{palms({box:[-60,60,Z-110,Z-78],n:14,seed:72});bolt([[t(56),1],[111.30,.45]]);FIVE();},trucks:()=>[0,1,2,3,4].map(i=>{const a=PI/2+(i-2)*.36;return {path:s=>{const r=20+launch(17,40)(s);return [cos(a)*r,Z+sin(a)*r-30];},face:-a,spin:s=>s<0?12:20*exp(-s)+6};}),each:K=>{K.lampK=.28;},cam:(K,T,s)=>({eye:[-6+2*s,1.0+4.4*s5(s/2.2),Z+4+13*s],at:[-1+s,3.0,Z-22+6*s],fov:.88})});
shot('orbit',t(57),t(58),{look:to(-.85),set:()=>{bolt([[112.78,.8]]);FIVE();},trucks:()=>flower(0,Z,21,1.02,5,.80,.4),each:(K,s,T)=>{K.lampK=.10;},cam:(K,T,s)=>{const b=.4+1.02*s;return {eye:[cos(b+2.4)*5,1.1+.35*s,Z+sin(b+2.4)*5],at:[cos(b+.05)*21,2.0,Z+sin(b+.05)*21],fov:.42};}});
/* three cuts, close */
const sling=(o={})=>D(Object.assign({at:[0,Z],yaw:-PI/2-.8,V:[[-1.5,25],[0,17],[1.5,20]],turn:[[-1.2,.1],[-.5,1.4],[.8,1.4],[1.6,0]],hang:.95},o));
shot('cut1',t(58),114.87,{key:114.40,look:to(PI/2+.2),near:.05,set:()=>{flare(2.9,Z+2.0,{smoke:.2,lamp:.55});},trucks:()=>[sling({paint:'#0b4f5c'})],each:K=>{K.lampK=.18;},cam:(K,T,s)=>({eye:[3.4,.45,Z+4.6],at:[-.4+1.2*s,1.25,Z],fov:.78})});
shot('cut2',114.87,115.72,{key:115.22,near:.05,shutter:.6,look:to(PI/2+.8),trucks:()=>[{path:ring(0,Z,10,-1.8,1),slip:.88,spin:17,paint:'#c04a30'}],each:K=>{K.lampK=.4;},cam:K.track([-2.9,-3.0,-.55],[.3,-.2,-.35],.74,{k:9,thump:.18})});
shot('cut3',115.72,116.68,{key:116.2,near:.05,look:to(PI/2-.3,{face:2,film:{glare:1.4}}),set:()=>{bolt([[116.20,.5]]);},trucks:()=>[sling({at:[0,Z-8],yaw:-PI/2-.5}),sling({at:[-8,Z-15],yaw:-PI/2-.5,paint:'#101214'})],each:K=>{K.lampK=.07;},cam:(K,T,s)=>({eye:[1.4,.5,Z],at:[-1+3*s,1.3,Z-9],fov:.72})});
/* all five through the middle, one after the other */
const G10=116.71,cross5=()=>[0,1,2,3,4].map(i=>{const a=.2+i*2*PI*2/5;return {path:s=>{const u=(s-(i-1.5)*.42)*1.0,q=2*PI*u/5.2,R=26;const x=R*sin(q),y=R*.42*sin(2*q);return [x*cos(a)-y*sin(a),Z+x*sin(a)+y*cos(a)];},spin:12,slip:s=>{const u=(s-(i-1.5)*.42),q=2*PI*u/5.2;return .75*Math.tanh(2.2*sin(q+.35));}};});
shot('knot',116.68,t(60),{key:G10,look:to(-PI/2+.5,{flood:{big:1.1,mist:.5}}),set:()=>{bolt([[G10,1],[117.69,.5]]);FIVE();},trucks:cross5,each:K=>{K.lampK=.2;},cam:(K,T,s)=>{const a=1.2+.22*s;return {eye:[cos(a)*35,17.5+2.5*s,Z+sin(a)*35],at:[0,0,Z],fov:.84};}});

/* ==== 1:58  it lets go. From high up, a first look at what they have been drawing ==== */
const TURN=2*PI*6/5,RS=[78,44,12/5,.33],LAP=2*PI*5/.33;             /* the closed curve: five times round, twelve petals */
const runs=(n=5)=>Array.from({length:n},(_,i)=>({path:rosette(0,Z,...RS,PI/2+i*TURN),spin:9,paint:['#dfe5e6','#c04a30','#0b4f5c','#101214','#8f9ba3'][i]}));
shot('drawing',t(60),t(62),{look:top(st(PI/2,{flood:{bars:.25}}),8),trail:{high:15},set:()=>put((K,s,T)=>K.tracks.push({id:'road',path:rosette(0,Z,78,44,12/5,1,PI/2),s0:0,s1:2*PI*5,w:1,k:1.4,glow:0})),trucks:()=>runs(),each:(K,s,T)=>{K.lampK=.3;},cam:(K,T,s)=>({eye:[60-6*s,26+20*s,Z+34],at:[60-10*s,0,Z-14-8*s],up:[sin(.1*s),.2,-cos(.1*s)],fov:.86,free:true})});
shot('lights out',t(62),t(64),{look:glass(st(PI/2+.10)),trail:{life:5,k:1},set:()=>{palms({box:[-40,-15,Z-80,Z-34],n:9,seed:73});palms({box:[17,44,Z-90,Z-36],n:9,seed:74});},trucks:()=>[-.6,4.6,-5.8,9.8,-11].map(l=>({path:go(0,Z-20,PI/2,s=>5*s-.63*s*s*ss(0,1,s),l),spin:0})),each:(K,s,T)=>{K.lampK=.55;const off=[125.69,125.05,124.07,123.57,122.59];[GAME.car,...K.list].forEach((c,i)=>{c.lampK=1-ss(off[i]-.04,off[i]+.12,T);c.dark=c.lampK<.01;});},cam:(K,T,s)=>({eye:[1.6-.4*s,1.5,Z-5-.8*s],at:[0,6.8+.5*s,Z-40],fov:.78})});
/* ==== 2:06  a last deep note, then only the flute: a truck driving in the stars ==== */
shot('stars',t(64),t(67),{look:glass(st(PI/2-.05,{flood:{spray:.6}})),pre:1,trail:{life:7,k:1.1},set:()=>palms({row:[[-30,Z-92],[60,Z-84]],step:15,seed:75}),trucks:()=>[{path:go(-34,Z-60,0,11),spin:1}],each:(K,s,T)=>{K.lampK=.6;K.expo=.8+.4*ss(0,1.2,s);},cam:(K,T,s)=>({eye:[-14+5.4*s,2.2+.1*s,Z],at:[-22+9.2*s,7.4,Z-60],fov:.66})});
shot('gather',t(67),133.87,{key:133.87,set:()=>{palms({row:[[-40,Z-24],[90,Z-24]],step:9,seed:76});palms({row:[[-40,Z+24],[90,Z+24]],step:11,seed:77});},look:mo(PI-.12,{film:{glare:1.1},flood:{bars:.2,grit:.2}}),trucks:()=>[0,5.6,-5.6,11.2,-11.2].map(l=>({path:go(0,Z,0,s=>(s<0?31*s-3.6*s*s:31*s),l,abs(l)*.7),spin:9})),each:(K,s,T)=>{K.lampK=.05+.15*ss(-1.6,0,s);},cam:K.track((T,s)=>[20-5.5*ss(-2,0,s),0,.4+.8*ss(-2,0,s)],[-3,0,1.0],.66,{thump:.12,k:5})});

/* ==== 2:14  the last rise: five abreast, toward the light ==== */
const line5=(V=31,o={})=>[0,5.2,-5.2,10.4,-10.4].map((l,i)=>Object.assign({path:go(0,Z,PI/2,V,s=>l+.5*sin(s*1.7+i*2),[0,1.5,2.2,3.2,4][i]),spin:10},o));
shot('rise1',t(68),t(69),{look:mo(PI/2+.5,{face:2.5,flood:{bars:.2}}),set:()=>palms({row:[[25,Z+10],[25,Z-160]],step:7,seed:81}),trucks:()=>line5(),each:K=>{K.lampK=.025;},cam:K.track((T,s)=>[6-1.6*s,-15,.1],[-1.5,2,.6],.80,{thump:.14,k:5})});
shot('rise2',t(69),t(70),{look:mo(PI/2-.2,{flood:{big:1.2,mist:.4}}),near:.05,shutter:.6,set:()=>reeds({box:[-22,22,Z-90,Z+6],n:360,clear:line5().map(d=>d.path),w:1.6})||palms({row:[[-17,Z],[-17,Z-150]],step:8,seed:82}),trucks:()=>line5(),each:K=>{K.lampK=.3;},cam:K.bolt([-2.6,.25,2.45],[8,-.35,2.2],.92,{level:.8})});
const G11=t(72),W11=[[139.55,1],[139.95,.07],[G11-.20,.07],[G11-.02,1]],LINE=[0,-6.5,6.5,-13,13];
/* five side by side, all thrown sideways together: a wall that comes at us */
const wall5=()=>LINE.map((l,i)=>D({at:[l,Z-10-l*.28],yaw:-PI/2+.18,V:[[-3,30],[-1,26],[0,18],[1.8,21]],turn:[[-1.2,.15],[-.55,1.35],[.7,1.35],[1.6,.1]],hang:.95}));
shot('rise3',t(70),139.60,{key:G11,warp:W11,look:mo(PI/2,{film:{glare:1.4}}),trucks:wall5,each:K=>{K.lampK=.16;},cam:(K,T,s)=>({eye:[0,1.1,Z+6],at:[mix(16,2,ss(-1.9,-.3,s)),2.2,Z-40],fov:.56+.10*(T-t(70))})});
/* the light goes out of the water. Only the moon, and five trucks sideways in front of us */
shot('hold',139.60,G11-.03,{key:G11,warp:W11,near:.06,look:mo(PI/2+.14),trucks:wall5,each:(K,s,T)=>{K.lampK=.12;},cam:(K,T,s)=>({eye:[4+.4*(T-139.6),.45+.05*(T-139.6),Z+2.5],at:[-1.2,1.75,Z-13],fov:.40})});
/* ==== 2:21  everything they have drawn, all night long, lights up from its middle outward ==== */
/* the drawing: closed curves in each other, each a truck's way round the middle. R and A: middle radius and how far it swings, n lobes, k turns until it closes */
const ART=[[14,6,5/2,2],[34,14,7/3,3],[78,44,12/5,5],[150,40,16/5,5],[222,34,20/3,3]];
const art=(T0,o={})=>put((K,s,T)=>{ART.forEach(([R,A,n,k],i)=>{const d=T0===undefined?1:ss(T0+[.0,.10,.24,.62,1.2][i],T0+[.35,.55,1.0,1.5,2.0][i],T);K.tracks.push({id:'art'+i,path:rosette(0,Z,R,A,n,1,PI/2),s0:0,s1:2*PI*k,w:1,k:o.rut??1.4,glow:(o.k??1.1)*(1+.35*K.thump(T))*GLOW(T),grow:d,mid:[0,Z],reach:[Math.max(0,R-A-1),R+A+1],col:i%2?CYAN:BLUE});});});
shot('ignition',G11-.03,t(74),{key:G11,look:(l=>{Object.assign(l.flood,{ripple:.02,swell:.05});return l;})(top(st(PI/2,{flood:{bars:.25}}),8)),trail:0,trucks:()=>runs(),set:()=>{art(EB);palms({box:[-330,330,Z-440,Z-315],n:60,seed:91});put((K,s,T)=>wave(0,Z,EB,{speed:172,life:1.9,k:1.5,w:.8,tail:5.5}));},each:(K,s,T)=>{K.lampK=.8;},cam:(K,T,s)=>{const u=s5((s+.05)/4.0);return {eye:[0,190+330*u,Z+70+95*u],at:[0,0,Z-6+28*u],fov:.94,free:true};}});

/* ==== 2:26  the neon night at its height ==== */
const gold=(o={})=>D(Object.assign({at:[0,Z],yaw:0,V:[[-1.5,26],[0,18],[1.5,21]],turn:[[-1.1,0],[-.4,1.3],[1.1,1.3],[2,0]]},o));
shot('rush',t(74),t(75),{look:st(PI/2+.2),near:.05,shutter:.6,trail:{life:4,k:1.4},set:()=>{palms({row:[[-9,Z+10],[-9,Z-170]],step:8,seed:92});palms({row:[[12,Z+4],[12,Z-170]],step:8,seed:93});},trucks:()=>pack(0,Z,PI/2,31,{w:.8,d:.8,spin:12,n:3}).map((d,i)=>i?d:Object.assign(d,{path:go(0,Z,PI/2,31,s=>.8*sin(s*2))})),each:K=>{K.lampK=.5;},cam:K.track((T,s)=>[-13+1.5*s,1.0,1.5],[10,0,.6],.80,{k:5,thump:.16})});
shot('along',t(75),t(76),{key:t(74),look:top(st(PI/2,{flood:{bars:.25}}),7),trail:0,set:()=>art(),trucks:()=>runs(),each:K=>{},cam:(K,T,s)=>{const F=K.F[0],p=F.path(s-1.15),q=F.path(s+.55),u=s-BAR;return {eye:[p[0],11+7*u,p[1]],at:[q[0],0,q[1]],fov:.88,free:true};}});
shot('line',t(76),t(77),{key:149.42,look:mo(PI/2+.10,{flood:{big:1.25,mist:.35,spray:.85}}),trucks:()=>{const d=D({at:[0,Z-40],yaw:PI,V:21,turn:[[-1.8,.3],[-.8,-.75],[.5,-.75],[1.4,.5]],gain:1.0});return [d,A(d,{t:.6}),A(d,{t:1.2})];},set:()=>{art(undefined,{k:.8,rut:0});palms({box:[-60,40,Z-110,Z-66],n:22,seed:94});},each:K=>{K.lampK=.22;},cam:K.stand([-14,.9,Z],.40,{car:1,k:7,up:.7,hand:.03})});
const G12=152.03,G13=155.97,G14=159.88;
shot('blue wall',t(77),t(78),{key:G12,near:.06,look:mo(PI/2-.15),set:()=>{put((K,s)=>[[-.9,0],[.9,0]].forEach(([l,b])=>K.floodHit(l,Z-1,1.6,0,[0,24])));},trucks:()=>[{path:go(0,Z-1.5,-PI/2,25),spin:11}],each:K=>{K.lampK=.25;},cam:K.stand([2.9,.5,Z+10],.72,{k:12,up:.2,hand:.03,thump:.25})});
shot('chase',t(78),t(79),{key:154.78,look:mo(PI-.5,{flood:{big:1.15,mist:.6}}),set:()=>art(undefined,{k:.8,rut:0}),trucks:()=>{const d=duel(22);return [A(d,{t:.60}),Object.assign({},d,{paint:'#c04a30'})];},each:K=>{K.lampK=.22;},cam:K.track((T,s)=>[-7.5+.8*s,5.2,.5],[9,-.6,.1],.80,{k:6,thump:.14})});
shot('kiss2',t(79),156.55,{key:G13,look:mo(PI/2-.1),near:.08,set:()=>art(undefined,{k:.8,rut:0}),trucks:()=>kiss(),each:K=>{K.lampK=.2;},cam:(K,T,s)=>({eye:[.6-.5*s,.60,Z+15.5],at:[0,1.8,Z],fov:.84})});
shot('eight2',156.55,t(80),{key:G13,look:top(st(PI/2,{flood:{bars:.15,grit:.2}}),6),trail:{life:7,k:1.4},trucks:()=>kiss(),each:K=>{K.lampK=.07;},cam:(K,T,s)=>Object.assign(down(0,28+9*(s-.6),Z,.3+.28*s),{fov:.86})});
/* and the whole of it, turning under the stars */
shot('whole',t(80),t(82),{key:t(74),look:st(PI/2,{flood:{mirror:3}}),trail:0,set:()=>{art(undefined,{k:1.9});palms({box:[-300,300,Z-460,Z-300],n:60,seed:91,far:2000});},trucks:()=>runs(),each:K=>{},cam:(K,T,s)=>{const q=s-6*BAR,a=PI/2+.10*q,w=s5(q/3.6);return {eye:[cos(a)*(330+150*w),96+74*w,Z+sin(a)*(330+150*w)],at:[0,12+18*w,Z-20+20*w],fov:.80,free:true};}});

/* ==== 2:41  the first light. The last drops ==== */
shot('rest',t(82),t(84),{look:glass(bl(PI/2+.25)),pre:1.2,trail:0,trucks:()=>PARK.map(([x,z,f],i)=>({path:still(x*.8+2,Z+z*.55),face:f-PI/2+.5,dark:i>0})),set:()=>{palms({box:[-30,-12,Z-48,Z-22],n:6,seed:12});palms({box:[16,44,Z-60,Z-36],n:7,seed:15});},each:(K,s,T)=>{K.sky.mix('blue','dawn',.6*s5(s/4.2));K.lampK=.035*(1-ss(1.4,3.2,s));K.drips&&K.drips({car:0,k:1.4,at:t(82)-.6});},cam:(K,T,s)=>({eye:[-6.5+.5*s,.8+.05*s,Z-3],at:[0,1.9,Z-16],fov:.74})});
shot('end',t(84),K.END,{near:.012,pre:.8,trail:0,look:glass(da(PI/2+.18)),trucks:()=>[{path:still(1.4,Z-4.6),face:PI-.5,dark:true}],set:()=>dropsAt([t(84)-.2,K.END-1],i=>[[-.10,-.62],[.16,-.80],[.02,-1.05],[-.24,-.92],[.28,-.60],[.10,-.70]][i%6].map((v,j)=>v+(j?Z:0))),
  each:(K,s,T)=>{lens([0,W0,Z-.8],mix(7,5,ss(0,4,s)));},cam:(K,T,s)=>({eye:[-.10+.022*s,.115+.012*s,Z+.03*s],at:[.02+.02*s,-.09+.02*s,Z-1.05],fov:.60,free:true})});

/* what the last step writes over the pictures, and where the black bars close in */
K.WORDS={name:'PAN 2',end:K.END,title:{text:'PAN 2',a:t(3,.4),b:t(4)-.50,out:t(4)+.03,y:.30},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:168.4,b:171.6,y:.24},fade:[K.END-1.3,K.END-.12],mix:[],silences:[[68.28,E1],[139.6,G11]],bar:.115};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
