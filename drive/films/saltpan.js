/* SALT PAN. Thirty seconds for the day the game comes out: one whole day on the pan. Night, and the mud glows where it is cut; purple and rose before the sun; sunrise;
   the island in the morning; water from a finger to a wheel deep; high noon in the held breath, and on the drum everything at once; gold; the sun goes down; night again,
   and the trucks write the name of the game in light.
   The song: "Pan", bars 64 to 71 and 76 to 83, joined where the bass is silent (drive/films/saltpan.py cuts it). t(k,b) is beat b of bar k of what is left:
   0 a flute, 4 the bass comes in, 7 the held breath, 8 the drum, 14 it lets go: the name. */
(()=>{
const PI=Math.PI,{ss,cl,mix,add,s5,keys,gap}=K,sin=Math.sin,cos=Math.cos,exp=Math.exp,abs=Math.abs;
const BAR=1.96276,BT=BAR/4,t=(k,b=0)=>k*BAR+b*BT;
K.t=t;K.END=30.6;
K.PAINT=[{paint:'#dfe5e6',rim:'#17181a',clad:'#0c0d0f',liv:0},{paint:'#0b4f5c',rim:'#17181a',clad:'#0b0c0e',liv:0},{paint:'#c04a30',rim:'#141416',clad:'#0c0b0b',liv:0},{paint:'#101214',rim:'#1b1b1e',clad:'#0a0a0b',liv:0},{paint:'#8f9ba3',rim:'#17181a',clad:'#0c0d0f',liv:0}];
K.crew(5);
const Z=-17000,NORTH=PI/2;
/* the day: one place at nine heights of the sun (drive/sky/make.py, DAY) */
const EL=[-10,-7,-4.5,-2,.7,4,12,35,78],DAY=e=>'day'+e;
K.open=()=>K.sky.load(['stars','moon','storm','stormlit',...EL.map(DAY),'dusk','ember','game/moon'],{half:['dusk','ember']});
DEVW.off.far=1;
/* the clock: the sun stands e degrees high. Between two of the nine pictures the light goes over as an eye counts it; the sun itself, its light and every shadow stand exactly at e */
const hour=e=>{const n=EL.length;let i=0;while(i<n-2&&e>EL[i+1])i++;const a=EL[i],b=EL[i+1],u=cl((e-a)/(b-a)),A=K.sky.info[DAY(a)].level,B=K.sky.info[DAY(b)].level,l=Math.exp(mix(Math.log(A),Math.log(B),u));K.sky.mix(DAY(a),DAY(b),abs(A-B)<1e-6?u:(A-l)/(A-B));
  const az=K.shot.look.sunAz;R.U.uDiscDir=K.sunAt(az,e*PI/180);if(e>.9)SKY.sun=K.sunAt(az,e*PI/180);};
/* from the stars into the first violet: q 0..1 */
const violet=q=>{const A=K.sky.info.stars.level,B=K.sky.info['day-10'].level,l=Math.exp(mix(Math.log(A),Math.log(B),q));K.sky.mix('stars','day-10',abs(A-B)<1e-6?q:(A-l)/(A-B));};
/* the blue in the mud: at night only, and gone before the sun is up */
const BLUE=[.04,.52,1],CYAN=[.08,.78,.95],GLOW=T=>T<8?1-ss(4.4,6.6,T):T<t(12)-.04?0:1;

/* ---------- light ---------- */
const sky=(name,az,o={})=>Object.assign({sky:name,sunAz:az,wet:1,lamps:true,pods:.3,film:1},o,{flood:Object.assign({big:1.6,ripple:.6},o.flood||{}),LOOK:Object.assign({hl:.35},o.LOOK||{})});
const dayl=(az,o)=>Object.assign(sky('day4',az,o),{body:1}),du=(az,o)=>Object.assign(sky('dusk',az,o),{body:1});
const st=(az,o)=>{const l=sky('stars',az,o);l.body=.5;l.LOOK.hl*=.6;return l;},at=(name,what)=>(yaw,o)=>{const l=st(0,o);l.sky=name;delete l.sunAz;l.skyAt={[what]:yaw};return l;},mo=at('moon','moon'),to=at('storm','storm'),gm=at('game/moon','moon');
/* time runs: the whole sky turns by d (radians, + to the left when one looks north) and the moon stands e high */
const wheel=(d,e)=>{const U=R.U,az=K.sky.yaw('moon')+d;K.L.turn0??=U.uSkyTurn;U.uSkyTurn=(K.L.turn0+d/(2*PI)+1)%1;SKY.sun=U.uDiscDir=K.sunAt(az,e);R.probeFilled=0;};
const top=(l,m=10)=>Object.assign(l,{flood:Object.assign({},l.flood,{mirror:m,ripple:.3,mist:.45,big:1.25})}),glass=l=>Object.assign(l,{flood:Object.assign({},l.flood,{ripple:.10,swell:.3})});
/* waters: over white sand, bright by day. reef: a film over the ground painted as if it were a lagoon with banks; pool: up to the hubs */
const PLUM=[1.02,.80,1.55],SAND=[.90,.87,.79],reef=(o={})=>Object.assign({mud:0,depth:.024,vary:.034,rims:.5,tint:[27,4.6,1.0],salt:SAND,scat:[.01,.17,.22],caus:14,clear:1,bars:0,dirt:0},o),pool=(o={})=>Object.assign({mud:0,depth:.30,vary:.16,rims:.3,scat:[.02,.28,.33],caus:1.6,tint:[2.3,.42,.12],salt:SAND,clear:1,bars:0,dirt:0,big:1.7,mist:.5},o);

/* ---------- roads ---------- */
const go=(u,v,yaw,V,lat=0,back=0)=>s=>{const d=(typeof V==='function'?V(s):V*s)-back,l=typeof lat==='function'?lat(s):lat;return [u+cos(yaw)*d+sin(yaw)*l,v-sin(yaw)*d+cos(yaw)*l];};
const ring=(u,v,R,om,ph)=>s=>[u+R*cos(ph+om*s),v+R*sin(ph+om*s)];
const PACK=[[0,0],[8,5],[8,-5],[16,10],[16,-10]],pack=(u,v,yaw,V,o={})=>PACK.slice(0,o.n||5).map(([b,l],i)=>Object.assign({path:go(u,v,yaw,V,s=>l*(o.w||1)+(o.sw??.5)*sin(s*1.9+i*1.7),b*(o.d||1)),spin:o.spin||8},o.x?o.x(i):{}));
const D=K.drive,A=K.after;

/* ---------- what stands in the shot ---------- */
let stage=[];const put=f=>{stage.push(f);return f;};
const L=[];
const shot=(id,a,b,o)=>{const S=Object.assign({id,a,b,key:a},o),tr=S.trucks,ea=S.each;S.look.flood=Object.assign({on:1,mud:1,dirt:.12,bars:.35},S.look.flood||{});
  S.trucks=(K,S)=>{K.grounds.length=0;stage=[];S.set&&S.set(K,S);if((S.a<6||S.b>t(12))&&S.trail!==0)trails(S.trail);return tr(K,S);};
  S.each=(K,s,T)=>{K.props.length=0;K.lamps.length=0;K.glares.length=0;K.tracks=[];K.mudDirt=S.grime??.12;K.glassDirt=.35*K.mudDirt;K.expo=1;K.L.flood.glow=GLOW(T)*(S.glow??1);for(const f of stage)f(K,s,T);ea&&ea(K,s,T);K.expo*=S.ev??1;};
  L.push(S);return S;};
/* the blue ruts behind every truck: bright at the wheel, dying along the way it came. life seconds, in pieces, so that they fade and do not end */
const trails=(o={})=>put((K,s,T)=>{const g=GLOW(T)*(K.shot.glow??1);if(g<.01||!K.trail)return;K.F.forEach((F,i)=>{if(o.list&&!o.list.includes(i))return;K.trail({path:F.path,s0:s-(o.life||5)*1.6,s1:s-(o.lag||0),col:i%2?CYAN:BLUE,k:(o.k??1.3)*g,w:o.w||.22,life:o.life||5});});});
const palms=o=>put((K,s,T)=>K.palms&&K.palms(Object.assign({T},o)));
const wet=(at,k=1,o={})=>put((K,s,T)=>K.wetLens&&K.wetLens(Object.assign({at,k:k*.75,mud:0,life:2.5,sheet:.35,bead:2,run:.35,seed:2+Math.round(at*10)%89},o)));
const lens=(focus,blur=5,o={})=>{K.lens=Object.assign({focus,blur},o);};
const edge=(k=1,o=[-1.5,3.6,-4.8],col=[.75,.88,1],list)=>K.F.forEach((F,i)=>{if(list&&!list.includes(i)||K.lamps.length>7)return;K.lamps.push({p:K.add(K.car(i).p,o),r:11,col:col.map(v=>v*3*k),type:0});});
const wave=(x,z,T0,o={})=>K.ripple&&K.ripple(x,z,T0,Object.assign({speed:14,col:BLUE,k:1,life:2.6,tail:2.6,y:-.04},o));

/* ==== the night. The lens lies in the mud, and a truck goes right over it ==== */
shot('over',0,t(1,2),{key:.95,near:.03,shutter:.5,trail:{life:1.9,k:1.6},look:st(NORTH-.0,{flood:{mist:.2,dirt:0,big:.8,spray:.6,ropes:0}}),trucks:()=>[{path:go(0,Z,NORTH-.30,15,.16),spin:5}],
  each:(K,s,T)=>{K.lampK=.10*ss(.9,1.1,T);K.expo=ss(0,.35,T);},cam:(K,T,s)=>({eye:[0,.17+.05*ss(.4,2,s),Z],at:[sin(.30)*30,2.2+2.6*ss(.2,1.8,s),Z-cos(.30)*30],fov:.80})});
/* ==== before the sun: violet, purple, rose, and there it is ==== */
shot('dawn',t(1,2),t(4),{trail:{life:4,k:1.2},look:glass(st(NORTH-.034,{flood:{mist:.2,dirt:0,bars:0}})),set:()=>{palms({box:[-52,-15,Z-150,Z-60],n:9,seed:3});palms({box:[20,64,Z-160,Z-70],n:9,seed:8});},trucks:()=>[{path:go(0,Z-14,NORTH,13,s=>1.6*sin(s*.7)),spin:4}],
  each:(K,s,T)=>{const e=keys([[t(1,2),-18],[t(2,1),-10],[t(2,2.6),-7],[t(3),-4.8],[t(3,2),-2.4],[t(4),.85]])(T);if(e<-10)violet(cl((e+18)/8));else hour(e);K.L.flood.big=mix(1.6,.7,ss(3.6,5,T));K.lampK=.10;K.expo=(1-.40*ss(3.0,3.55,T)*(1-ss(4.0,4.7,T)))*(1+1.25*ss(5.7,7.7,T));{const w=ss(5.4,6.8,T);K.L.film={shade:PLUM.map(v=>mix(1,v,w))};}},cam:(K,T,s)=>{const q=1-ss(0,2.4,s);return {eye:[2.2-.3*s+6*q,2.4-.25*s,Z-12.2*s-8*q],at:[1.2,4.4-2.6*q,Z-12.2*s-40+24*q],fov:.72};}});
/* ==== the bass, and the sun. Out of it they come ==== */
shot('sunrise',t(4),t(5),{key:t(5),ev:2.1,look:dayl(NORTH-.034,{sunDisc:5,fogDen:.00010,face:5,film:{shade:PLUM},LOOK:{sat:1.15},flood:{mud:.6,bars:0,mist:.25,big:1.2,dirt:0}}),trucks:()=>pack(0,Z+3,-NORTH,26,{w:1.1,d:.8,n:3}),each:(K,s,T)=>{hour(mix(1.1,3.4,(T-t(4))/BAR));K.lampK=.03;},cam:(K,T,s)=>({eye:[.8,.9,Z+18],at:[0,3.2-.5*(s+2),Z-60],fov:.30+.05*(s+2)})});
/* ==== the island ==== */
const GROVE=[[-7,-14],[7.2,-34],[-7.2,-52],[7.6,-70],[-7,-88],[7.4,-108]];
shot('grove',t(5),t(6),{ev:1.45,shutter:.25,look:dayl(NORTH+1.0,{flood:reef({depth:.018,vary:.015,rims:.12,mist:.2,big:1.2,shut:.6,fine:.8})}),set:()=>{palms({at:GROVE.map(([x,z])=>[x,Z+z]),gap:1.5,kinds:[1,4,0],seed:60,bank:0,y:-.35});palms({row:[[-15,Z-10],[-15,Z-150]],step:7,seed:61,bank:0,y:-.35});palms({row:[[16,Z-10],[16,Z-150]],step:7,seed:62,bank:0,y:-.35});},
  trucks:()=>[{path:go(0,Z+6,NORTH,28,s=>3.4*sin(s*1.72+.5)),spin:11,slip:s=>-.30*cos(s*1.72+.8)},{path:go(0,Z+6,NORTH,28,s=>3.4*sin(s*1.72+.9),-13),spin:11,slip:s=>-.30*cos(s*1.72+1.2),paint:'#c04a30'}],each:(K,s,T)=>{hour(mix(9,24,(T-t(5))/BAR));K.lampK=.02;},cam:K.track((T,s)=>[-9+.8*s,2.6,.7],[10,0,.5],.88,{k:4,thump:.12})});
/* ==== from a finger deep to a wheel deep ==== */
shot('deeper',t(6),t(7),{ev:1.2,near:.05,shutter:.6,look:dayl(-NORTH+.6,{flood:pool({tint:[4.6,.84,.24]})}),trucks:()=>[{path:go(0,Z,0,24,s=>.6*sin(s*1.5)),spin:7}],each:(K,s,T)=>{hour(mix(26,44,(T-t(6))/BAR));const u=ss(.25,1.5,s);Object.assign(K.L.flood,{depth:mix(.03,.07,u),vary:mix(.02,.03,u),big:mix(1.2,1.9,u),tint:[4.6,.84,.24].map(v=>v*mix(1,2.3,u))});K.lampK=.02;},cam:K.bolt((T,s)=>[3.7-.25*s,-.42-.06*ss(.3,1.5,s),2.7+.2*s],[-.15,-.05,.3],.84,{level:.8})});
/* ==== the held breath: high noon. From above every shadow draws in under what throws it ==== */
shot('noon',t(7),t(8),{ev:1.35,look:Object.assign(dayl(NORTH+.6,{flood:reef({ripple:.35,mist:.3,mirror:.12})}),{}),set:()=>{palms({box:[-34,-8,Z-20,Z+14],n:11,seed:12,bank:0});palms({box:[17,40,Z-16,Z+18],n:9,seed:15,bank:0});},trucks:()=>[{path:go(2,Z+9,NORTH-.25,8.5),spin:1}],each:(K,s,T)=>{hour(mix(40,78,s5((T-t(7))/BAR)));K.lampK=.02;},cam:(K,T,s)=>({eye:[2+.8*s,34+3.5*s,Z+.1],fwd:[0,-1,0],up:[sin(.10*s),0,-cos(.10*s)],free:true,fov:.80})});
/* ==== the drum ==== */
shot('burst',t(8),t(8,2),{ev:1.75,key:t(8),near:.05,shutter:.25,look:Object.assign(dayl(-NORTH+.5,{flood:pool({big:2.2,fine:2,mist:.08,shut:.34,glass:.6,ropes:0,scat:[.012,.165,.215]})}),{body:0}),set:()=>{palms({box:[-70,70,Z-170,Z-120],n:24,seed:21,bank:0});},trucks:()=>pack(0,Z-13.5,-NORTH,27,{w:.9,d:1.9,spin:12}),each:(K,s,T)=>{hour(74);K.lampK=.04;},cam:(K,T,s)=>({eye:[2.5,.95,Z],at:[.4,1.7+.9*s,Z-40],fov:.66})});
/* and from the air: they fan out, white lines on turquoise */
shot('fan',t(8,2),t(9),{ev:1.55,key:t(8,2),look:top(dayl(NORTH+.6,{flood:reef({vary:.024})}),2),set:()=>{palms({box:[-60,-26,Z-34,Z+14],n:10,seed:31,bank:0});palms({box:[30,62,Z-40,Z+10],n:9,seed:35,bank:0});},trucks:()=>[0,1,2,3,4].map(i=>{const y=NORTH+(i-2)*-.27,q=(i-2)*-.16;return {path:s=>{const d=17+27*s,a=y+q*d*.012;return [cos(a)*d,Z+30-sin(a)*d];},spin:12,slip:s=>(i-2)*-.12};}),each:(K,s,T)=>{Object.assign(K.L.flood,{big:1.7,spray:1.8,fine:1.6,mist:.2,wake:1.6});hour(66);K.lampK=.02;K.expo=1+.15*s;},cam:(K,T,s)=>({eye:[-2+3*s,24+22*s,Z+40+5*s],at:[0,0,Z+17-10*s],fov:.86})});
shot('lagoon',t(9),t(9,2),{ev:1.35,key:t(9),near:.05,shutter:.25,look:dayl(NORTH+1.9,{flood:pool({big:2.3,mist:.22,fine:1.5})}),set:()=>palms({row:[[-60,Z-60],[140,Z-64]],step:9,seed:23,bank:0}),trucks:()=>[{path:go(0,Z,0,27),spin:9,paint:'#c04a30'},{path:go(0,Z,0,s=>27*s+5.2-1.0*s,-6.5),spin:9,paint:'#dfe5e6'}],each:K=>{hour(62);K.lampK=.02;},cam:K.track((T,s)=>[7.6-1.0*s,6.0,.05],[2.5,-1.2,.85],.74,{thump:0,k:6})});
const sling=(o={})=>D(Object.assign({at:[0,Z],yaw:-PI/2+.8,V:[[-1.5,25],[0,17],[1.5,20]],turn:[[-1.2,.1],[-.5,1.4],[.8,1.4],[1.6,0]],hang:.95},o));
shot('crystal',t(9,2),t(10),{ev:1.45,key:t(9,3),warp:.38,near:.05,shutter:.2,look:dayl(NORTH+.2,{flood:reef({big:2,fine:2,glass:.6,shut:.18,spray:1,sheet:.2,ropes:0,mist:.12,vary:.012,depth:.03})}),set:()=>palms({row:[[-60,Z-60],[140,Z-64]],step:9,seed:23,bank:0}),trucks:()=>[sling()],each:K=>{hour(48);K.lampK=.03;},cam:(K,T,s)=>({eye:[-4.6+.8*s,.60,Z+7],at:[.3+2.4*s,1.50,Z],fov:.78})});
/* ==== gold ==== */
const duel=(V=22)=>D({at:[0,Z],yaw:PI/2,V,turn:s=>1.05*sin(s*1.55+.4)});
shot('gold',t(10),t(11),{ev:1.75,look:dayl(NORTH+.9,{sunDisc:2,film:{shade:[1.04,.90,1.18]},LOOK:{sat:1.15},flood:{mud:.7,bars:0,dirt:0,mist:.25,big:1.4,spray:.16,fine:3,glass:.3}}),trucks:()=>{const d=duel();return [Object.assign({},d,{paint:'#c04a30'}),A(d,{t:-.5,lat:4.5,paint:'#dfe5e6'})];},each:(K,s,T)=>{hour(mix(4.6,3.4,(T-t(10))/BAR));K.lampK=.06;},cam:K.track((T,s)=>[-7.4+.5*s,3.2,.35],[5,-.2,.2],.66,{k:6,hand:.09,thump:.16})});
/* ==== it goes down ==== */
shot('sunset',t(11),t(12),{glow:0,ev:1.4,look:glass(du(NORTH+.02,{fogDen:.00006,film:{shade:PLUM},sunDisc:9,flood:{mud:.5,bars:0,mist:.03,spray:.75,wake:0,ruts:0}})),set:()=>{palms({box:[-34,-17,Z-96,Z-66],n:6,seed:3});palms({box:[21,40,Z-104,Z-72],n:6,seed:8});},trucks:()=>[0,1,2].map(i=>({path:go(-13,Z-88,0,17,0,i*9.5),spin:6})),each:(K,s,T)=>{K.sky.mix('dusk','ember',.98*ss(-.2,1.9,s));K.lampK=.10;},cam:(K,T,s)=>({eye:[0,1.2,Z],at:[1.0*s,4.6,Z-88],fov:.33})});
/* ==== night. A wheel cuts the mud, and the cut lights up ==== */
shot('cut',t(12),t(12,2),{near:.03,shutter:.5,trail:{life:3,k:1.6,w:.2},look:mo(NORTH+.2,{flood:{bars:.5,mist:.2,dirt:0,ropes:0,big:.8,spray:.7}}),trucks:()=>[{path:go(0,Z,0,15,s=>.5*sin(s*2)),spin:9}],each:(K,s,T)=>{K.lampK=.12;edge(.5);},cam:K.bolt([-2.2,-.40,2.3],[.2,-.70,.85],.72,{level:.8})});
/* the moon goes over, and the whole sky with it: an hour in a second */
shot('moon',t(12,2),t(13),{key:t(12,3),near:.05,trail:{life:4,k:1.4},look:glass(gm(NORTH,{sunSize:.019,face:6,flood:{bars:0,mist:.2,dirt:0,big:1.3}})),set:()=>{palms({box:[-44,-15,Z-64,Z-34],n:6,seed:44,bank:0});palms({box:[17,46,Z-66,Z-36],n:6,seed:47,bank:0});},trucks:()=>[{path:go(-1,Z-2,0,17,s=>.4*sin(s*2)),spin:8},{path:go(-12,Z-4,0,17.5,s=>.4*sin(s*2+1)),spin:8,paint:'#101214'}],each:(K,s,T)=>{wheel(.34*(s+.1),.17+.07*(s+.5));K.lampK=.02;edge(.35);},cam:(K,T,s)=>({eye:[.4*s,.85,Z+12.5],at:[.8*s,3.3,Z-12],fov:.62})});

/* ==== the name, written by five trucks and seen from the air. A letter is a line on the ground: x to the right, y up, 1 high ==== */
const arc=(cx,cy,rx,ry,a,b,n=22)=>Array.from({length:n+1},(_,i)=>{const q=mix(a,b,i/n);return [cx+rx*cos(q),cy+ry*sin(q)];});
const bend=(pts,r)=>{const o=[pts[0]];for(let i=1;i<pts.length-1;i++){const [a,b,c]=[pts[i-1],pts[i],pts[i+1]],l=Math.hypot(a[0]-b[0],a[1]-b[1]),m=Math.hypot(c[0]-b[0],c[1]-b[1]),q=Math.min(r,l*.5,m*.5),p=[b[0]+(a[0]-b[0])*q/l,b[1]+(a[1]-b[1])*q/l],e=[b[0]+(c[0]-b[0])*q/m,b[1]+(c[1]-b[1])*q/m];for(let k=0;k<=10;k++){const u=k/10;o.push([0,1].map(j=>(1-u)*(1-u)*p[j]+2*u*(1-u)*b[j]+u*u*e[j]));}}o.push(pts[pts.length-1]);return o;};
const ABC={S:{w:.60,l:[[...arc(.30,.74,.30,.26,.35,PI*1.5),...arc(.30,.24,.30,.24,PI/2,-PI+.35).slice(1)]]},A:{w:.64,l:[[[0,0],[0,.68],...arc(.32,.68,.32,.32,PI,0).slice(1),[.64,0]],[[.02,.36],[.62,.36]]]},L:{w:.52,l:[bend([[.52,0],[0,0],[0,1]],.20)]},T:{w:.64,l:[[[0,1],[.64,1]],[[.32,.97],[.32,0]]]},
  P:{w:.58,l:[[...bend([[0,0],[0,1],[.28,1]],.12),...arc(.30,.72,.28,.28,PI/2,-PI/2).slice(1),[.03,.44]]]},N:{w:.64,l:[[[0,0],...arc(.13,.90,.13,.10,PI,.112),...arc(.51,.10,.13,.10,PI+.112,PI*2),[.64,1]]]}};
/* a line as a road: metres along it -> [x,z]; past its end it goes straight on */
const road=pts=>{const l=[0];for(let i=1;i<pts.length;i++)l.push(l[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));const n=pts.length,len=l[n-1],f=d=>{let i=1;if(d>=len)i=n-1;else if(d>0){let a=0,b=n-1;while(b-a>1){const m=(a+b)>>1;l[m]<=d?a=m:b=m;}i=b;}const u=(d-l[i-1])/(l[i]-l[i-1]);return [mix(pts[i-1][0],pts[i][0],u),mix(pts[i-1][1],pts[i][1],u)];};f.len=len;return f;};
const HX=30,HY=46,GAPX=.24,NAME='SALT PAN',LINES=[];{let x=0;const cells=[...NAME].map(c=>{if(c===' '){x+=.44;return null;}if(c==='T')x-=.21;if(c==='N')x+=.14;const g=ABC[c],q={g,x};x+=g.w+GAPX;return q;}).filter(Boolean),W=x-GAPX;cells.forEach((c,i)=>c.g.l.forEach((p,j)=>LINES.push(Object.assign({f:road(p.map(([a,b])=>[(a+c.x-W/2)*HX,Z-(b-.5)*HY])),i,j}))));}
const HIT=t(14),WRITE=[[0,0],[1,0],[2,0],[5,0],[6,0]];                  /* which lines the trucks drive: S, A, L, P, A. The others are light alone */
const writes=()=>WRITE.map(([i,j],k)=>{const l=LINES.find(q=>q.i===i&&q.j===j),V=l.f.len/3.3;return {l,path:s=>l.f(Math.max(l.f.len+(s-.05)*V,-60)),spin:6,paint:['#dfe5e6','#c04a30','#0b4f5c','#101214','#8f9ba3'][k]};});
shot('name',t(13),K.END,{key:HIT,trail:0,glow:.0001,near:.1,look:(l=>{Object.assign(l.flood,{ripple:.02,swell:.05,bars:0,mirror:8,spray:.8,wake:.3,ruts:0,mist:.12});return l;})(st(NORTH,{stars:1.05,flood:{}})),set:()=>{palms({box:[-230,230,Z-420,Z-290],n:44,seed:91,far:2000,bank:0});put((K,s,T)=>{const q=T-HIT;if(q<=0||q>1.6)return;K.mark({x:0,z:Z,y:-.04,r:114*(q+.95),w:.35,glow:2.2,col:BLUE,k:.5*ss(0,.1,q)*(1-ss(.2,1.6,q))});});},
  trucks:()=>writes(),each:(K,s,T)=>{K.lampK=.3;const W=writes();LINES.forEach((l,n)=>{const w=W.find(q=>q.l===l),d=w?l.f.len*(1+(s-.05)/3.3):l.f.len*ss(-1.1+.09*n%.5,-.05,s);if(d<=.5)return;K.tracks.push({id:'n'+n,path:l.f,s0:0,s1:Math.min(d,l.f.len),w:1.5,k:.0,glow:1.5*(1+ss(0,.05,s)*(.4+.7*exp(-Math.max(0,s)*2.2))),col:BLUE});});},
  cam:(K,T,s)=>{const u=s5((s+BAR)/(BAR+.35)),q=Math.max(0,s);return {eye:[mix(-62,0,u),mix(7,118,u)+2.2*q,Z+mix(34,150,u)+4*q],at:[mix(-78,0,u),1,Z-mix(6,-4,u)],fov:.62,free:true};}});

K.WORDS={name:'SALT PAN',end:K.END,credit:{text:'NOIZY STUDIO PRODUCTIONS',a:HIT+1.2,b:K.END+1,y:.92,dim:0},lines:[{text:'THE GAME IS OUT NOW',a:HIT+.95,b:K.END+1,y:.815,size:.048,track:.34,weight:'Bold'}],fade:[K.END-.45,K.END-.03],mix:[],silences:[[t(7),t(8)]],bar:.115};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
