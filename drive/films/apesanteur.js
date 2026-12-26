/* APESANTEUR (weightless). Every silence in the song is a flight; every time the drums come back, wheels touch down.
   The song: 95 beats a minute exactly, bars of 2.526 s; the "one" of bar k is at t(k). Its bounce is 3-3-2, so inside a
   bar the cuts fall on beats 0, 1.5 and 3.   Blood dusk -> full moon -> storm -> red dawn. */
(()=>{
const PI=Math.PI,{ss,cl,mix,add}=K,sin=Math.sin,cos=Math.cos,exp=Math.exp;
const BAR=2.526342,BT=BAR/4,t=(k,b=0)=>k*BAR+b*BT-.0083;
/* where the silences begin, and the drops that end them */
const Q1=48.07,D1=t(20),Q2=88.30,D2=t(36),Q3=99.893,D3=t(40),Q4=108.70,D4=t(44),Q5=128.737,D5=t(52),OUT=t(62)+.17;
K.t=t;K.END=156.8;
const BLACK={paint:'#0b0b0d',rim:'#1b1b1e',clad:'#0a0a0b',liv:0},RED={paint:'#6d0f0a',rim:'#141416',clad:'#0c0b0b',liv:0};
K.PAINT=[BLACK,RED,BLACK,BLACK,BLACK];
if(!K.A.length){K.A=[null];for(let i=1;i<5;i++)K.A.push(K.make('crawler',K.PAINT[i]));}

/* ---------- light ---------- */
Object.assign(K.LOOKS,{
 blood:{base:'golden',sunDir:[-1.2,.05],sunCol:[9,1.75,.34],sunSize:.026,skyZen:[.012,.012,.034],skyHor:[.62,.085,.030],ambUp:[.060,.050,.095],ambDn:[.040,.018,.016],fogCol:[.20,.040,.024],fogAmb:[.034,.012,.014],fogDen:.0013,cloud:.55,stars:.5,night:.34,key:.095,grade:[1.0,1.03],bloom:.085,lightsOn:.6,lamps:true,pods:.35,LOOK:{hl:.45}},
 moon:{base:'night',sunDir:[2.2,.42],sunCol:[.62,.86,1.45],sunSize:.03,skyZen:[.0025,.006,.018],skyHor:[.022,.042,.075],cloud:.3,key:.095,lamps:true,pods:.3,LOOK:{hl:.35,con:1.02,sat:.9}},
 storm:{base:'night',sunDir:[2.2,.6],sunCol:[.36,.48,.70],skyZen:[.0062,.0105,.017],skyHor:[.040,.060,.078],ambUp:[.058,.078,.125],cloud:.85,stars:0,fogDen:.0016,fogAmb:[.014,.022,.030],key:.105,wx:0,wet:.8,rain:.7,lamps:true,pods:.35,LOOK:{hl:.4,con:1.03,sat:.84}},
 dawn:{base:'golden',sunDir:[-1.35,.10],sunCol:[10,3.6,1.0],sunSize:.022,skyZen:[.035,.05,.14],skyHor:[.85,.27,.10],ambUp:[.13,.12,.18],ambDn:[.09,.045,.03],fogCol:[.38,.15,.075],fogAmb:[.075,.036,.03],fogDen:.0013,cloud:.45,stars:0,night:.2,key:.135,grade:[1.02,1.02],bloom:.085,lamps:true,pods:.3,LOOK:{hl:.4}}});
const lk=(like,az,el,o={})=>Object.assign({like,sunDir:[az,el]},o),bl=(az,el=.05,o)=>lk('blood',az,el,o),mo=(az,el=.3,o)=>lk('moon',az,el,o),st=(az=2.2,o)=>lk('storm',az,.6,o),da=(az,el=.08,o)=>lk('dawn',az,el,o);

/* ---------- roads. s is the stunt clock, 0 on the beat ---------- */
/* straight on: at (u,v) when s=0, heading yaw, V metres a second or a distance(s); lat: metres to the right */
const go=(u,v,yaw,V,lat=0,back=0)=>s=>{const d=(typeof V==='function'?V(s):V*s)-back,l=typeof lat==='function'?lat(s):lat;return [u+cos(yaw)*d+sin(yaw)*l,v-sin(yaw)*d+cos(yaw)*l];};
/* round and round: + is clockwise from above */
const ring=(u,v,R,om,ph)=>s=>[u+R*cos(ph+om*s),v+R*sin(ph+om*s)];
const still=(u,v)=>()=>[u,v];
const slow=(V0,V1,tau)=>s=>s<0?V0*s:V1*s+(V0-V1)*tau*(1-exp(-s/tau));          /* V0 until the beat, then settling to V1 */
const launch=(a,top=60)=>s=>s<=0?0:a*s*s/2/(1+a*s/(2*top));                      /* from standing */
const pump=(hits,k=1)=>(s)=>{let a=0;for(const h of hits){const d=s-h;if(d>-.2&&d<-.06)a-=9*k;else if(d>=-.06&&d<.07)a+=27*k;}return a;};  /* crouch, then up on the hit */

/* ---------- the shots ---------- */
const L=[];const shot=(id,a,b,o)=>{const S=Object.assign({id,a,b,key:a},o);L.push(S);return S;};
const flight=(S,from,o={})=>Object.assign({a:K.clock(S,from),b:0},o);
const landAll=(K,s,o)=>K.once('land',0.01,s,()=>{for(let i=0;i<=K.list.length;i++)K.land(K.car(i),o);});
const strobe=(T,a,k=1,again=.55)=>T<a?0:.62*k*(exp(-(T-a)*17)+again*(T>a+.12?exp(-(T-a-.12)*10):0));   /* lightning: two strokes, then gone. No more than three in any second */
const W=[0,-1800];   /* the salt */

/* ==== 0:00 the wait ==== */
shot('horizon',0,t(1),{look:bl(PI,.018,{sunSize:.045,lamps:true}),pre:1.5,trucks:()=>[{path:go(-190,W[1]+34,PI/2,20)}],
  each:(K,s,T)=>{K.expo=ss(.1,1.9,T);},cam:(K,T)=>({eye:[0,K.gy(0,W[1])+.42,W[1]],at:[-190,1.5+T*.4,W[1]+2],fov:.34})});
shot('lights',t(1),t(2.5),{look:bl(PI,.03,{sunSize:.04,ambUp:[.03,.025,.05]}),trucks:()=>[{path:still(0,W[1]),face:0,lift:pump([0],.5)}],
  each:(K,s,T)=>{K.lampK=s<0?0:.75+2.2*exp(-s*3.2);if(Math.random()<.5)K.dust(-3+Math.random()*3,0,W[1]+(Math.random()-.5)*7,1,{col:[.5,.3,.22],size:.8,life:3.4});},
  cam:(K,T,s)=>({eye:[9.2-1.0*s,.62+noise2(T)*.02,W[1]-.9+.28*s],at:[0,1.15,W[1]],fov:.50})});
shot('tyre',t(2.5),t(3.5),{look:bl(2.0,.05),trucks:()=>[{path:still(0,W[1]),face:0,spin:s=>7*ss(1.35,2.5,s),lift:pump([0],.6)}],
  each:(K,s)=>{K.lampK=.12;K.expo=.8;K.once('f',0,s,()=>K.flame(K.car(0),1.4));K.once('f2',.63,s,()=>K.flame(K.car(0),.9));},
  cam:(K,T,s)=>({eye:[-3.5+.12*s,.52,W[1]+2.15-.10*s],at:[-1.35,.62,W[1]+.75],fov:.56}),near:.08});
shot('name',t(3.5),t(4),{look:bl(-2.62,.05,{key:.07}),trucks:()=>[{path:still(0,W[1]),face:0}],each:(K,s,T)=>{const f=1-ss(.45,.85,s);K.lampK=.8*f;K.expo=.9-.72*ss(.35,.95,s);},
  cam:(K,T,s)=>({eye:[4.1-.18*s,.85,W[1]-1.5],at:[1.9,1.05,W[1]-.1],fov:.62}),near:.08});

/* ==== 0:10 first verse: blood dusk ==== */
shot('launch',t(4),t(5),{look:bl(PI,.045),trucks:()=>[{path:go(100,900,PI,launch(15,42)),face:PI,spin:s=>s<-.1?0:24*exp(-s*1.1)+5}],
  each:(K,s,T)=>{if(s>0&&s<.5)for(const i of [2,3]){const c=K.car(0).wheels[i].cp;K.burst(c[0],c[1],c[2],{n:26,v:[34,0,0],speed:3,up:5,size:.12,life:1.2});}K.once('f',0,s,()=>K.flame(K.car(0),1.4));},
  cam:K.stand([106.8,.55,898.0],T=>.72-.2*ss(0,2.2,T-t(4)),{k:7,up:.25,hand:.05,thump:.12})});
shot('grass',t(5),t(6),{look:bl(PI,.055),trucks:()=>[{path:go(-300,110,PI/2,27),spin:4}],cam:K.track((T,s)=>[2.4-1.3*s,6.0,-.18],[.5,0,.05],.62,{thump:.10})});
shot('front',t(6),t(6,1.5),{look:bl(-.25,.05),trucks:()=>[{path:go(-190,-54,3.0,26),spin:4}],cam:K.track([8.4,-2.1,.35],[0,0,.2],.58,{thump:.10})});
shot('above',t(6,1.5),t(6,3),{look:bl(.4,.15),clear:Array.from({length:18},(_,i)=>{const q=-.2+i*.08;return [-60-5*sin(2*PI*q/2.2),980+27*q,2.6];}),trucks:()=>[{path:go(-60,980,-PI/2,27,s=>5*sin(2*PI*s/2.2)),spin:9,slip:s=>-.28*cos(2*PI*s/2.2)}],cam:down(19,.62)});
shot('oasis',t(6,3),t(8),{key:t(7),look:bl(PI,.05),trucks:()=>[{path:go(548,330,0,slow(24,12,.5)),air:[{a:-1.55,b:0,nose:.16,nose1:.03}],spin:5}],
  each:(K,s)=>K.once('sp',0,s,()=>{K.splash(K.car(0),1.15);}),cam:K.stand([595,.75,335],s0(.40,.36),{up:.1,hand:.05,thump:.1})});
shot('drift',t(8),t(9),{look:bl(PI-.15,.055),trucks:()=>[{path:ring(622,410,12.5,1.2,PI-1.2*1.3),slip:-.72,spin:11}],each:K=>{K.expo=.8;},cam:K.stand([624.5,.75,411],.74,{k:14,up:.05,thump:.12})});
shot('over',t(9),t(10),{key:t(10),look:bl(.05,.06),trucks:()=>[{path:go(400,170,PI,21),air:[{a:-2.12,b:0,g:10.5,nose:.12,lean:.10}],spin:6}],cam:K.stand([409,.6,166.6],.80,{k:16,up:.1,hand:.04})});
shot('down',t(10),t(10,1.5),{look:bl(-.75,.05),trucks:()=>[{path:go(400,170,PI,slow(21,17,.4)),air:[{a:-2.12,b:0,g:10.5,nose:.12}],spin:9}],each:(K,s)=>landAll(K,s,{n:300,speed:6,up:6}),cam:K.stand([389.5,.5,162.5],.62,{k:11,up:.1,thump:.2})});
shot('ruts',t(10,1.5),t(11),{look:bl(.25,.05),near:.06,trucks:()=>[{path:go(130,400,0,15),spin:7}],cam:K.bolt([-.9,-.28,1.85],[1.5,-.52,1.05],.86)});
shot('gumbo',t(11),t(12),{look:bl(PI,.05),dirt:[[.7,.8,.8,0],.8,.8],trucks:()=>[{path:go(-286,640,PI,13,s=>1.6*sin(s*2.4)),spin:s=>8+10*Math.pow(.5+.5*cos(2*PI*s/(1.5*BT)),2),slip:s=>-.22*cos(s*2.4)}],cam:K.track([-6.0,1.7,-.25],[1,0,.15],.62,{thump:.14})});

/* ==== 0:30 the climb: 10,000 feet of sand ==== */
const CY=-1.447,cl0=(d,V,lat,back)=>go(2350+cos(CY)*d,1640-sin(CY)*d,CY,V,lat,back);
shot('wall',t(12),t(14),{look:bl(-.75,.07,{fogDen:.0008}),trucks:()=>[{path:cl0(60,33),spin:7},{path:cl0(60,33,s=>46-37*ss(-.5,4.6,s),7),spin:7}],
  cam:K.track((T,s)=>[-15-24*ss(0,5,s),-5+3*s,2.2+24*ss(.2,5.2,s)],(T,s)=>[15,2,.5+7.5*ss(0,5,s)],(T,s)=>.80+.18*ss(0,5,s),{k:3})});
shot('slope',t(14),t(15),{look:bl(PI,.05),trucks:()=>[{path:cl0(1800,29),spin:12}],cam:K.track((T,s)=>[3-1.6*s,-7.4,-.2],[.3,0,.1],.66,{thump:.1})});
/* clawing up in front of the sun; then the red one comes past */
shot('two',t(15),t(16),{look:bl(PI,.055),near:.1,trucks:()=>[{path:cl0(1800,29),spin:20},{path:cl0(1800,s=>29*s-6+4.6*s,4.4),spin:20}],
  each:(K,s,T)=>{K.lampK=.5+.5*K.thump(T);},cam:K.track((T,s)=>[3.6-.5*s,-2.9,-.5],[.7,1,-.1],.78,{thump:.10,k:6})});
shot('below',t(16),t(17),{look:bl(CY+PI,.045,{fogDen:.0007}),trucks:()=>[{path:cl0(2160,30),spin:11},{path:cl0(2160,30,s=>-4.6+.8*sin(s*2),2.5),spin:11}],cam:K.track((T,s)=>[12.5-1.4*s,-3.4,2.4],[-2,-1.6,.1],.72,{thump:.1})});
shot('hold',t(17),t(18),{look:bl(CY+PI+.15,.045,{fogDen:.0007}),near:.06,trucks:()=>[{path:cl0(2300,30,s=>1.2*sin(s*2.4)),spin:15},{path:cl0(2300,30,s=>-3.6+.5*sin(s*2),6),spin:11}],cam:K.bolt([1.0,.35,-1.75],[-5,-.35,-1.55],.92)});
const BX=4620,BZ=3499;
shot('brow',t(18),Q1,{key:Q1,look:bl(-1.25,.08),trucks:()=>[{path:go(BX,BZ,-PI/2,36),spin:s=>14+6*exp(-Math.max(0,s+2.5)*2)}],each:(K,s)=>{K.shutter=.6;},cam:K.track((T,s)=>[-6.6+.9*(s+2.6),2.0-.5*(s+2.6),-2.0+.35*(s+2.6)],[3,0,2.5],(T,s)=>.84+.12*ss(-2.4,0,s),{thump:.12})});
/* silence one */
const W1=[[Q1,1],[Q1+.45,.52],[D1-.75,.52],[D1-.12,1]],up1=(S,V=36)=>{const w=-K.clock(S,Q1);return {path:go(BX,BZ+V*w,-PI/2,s=>s<0?V*s:slow(V,V*.72,.6)(s)),spin:4,air:[flight(S,Q1,{g:12.5,nose:.13,lean:.12,nose1:.04})]};};
shot('burst',Q1,t(19,1.95),{key:D1,warp:W1,look:bl(PI/2,.04,{sunSize:.036}),trucks:(K,S)=>[up1(S)],cam:K.stand([BX+3.4,.55,BZ+30],.66,{k:16,up:0,hand:.02})});
shot('hang',t(19,1.95),D1,{key:D1,warp:W1,look:bl(PI,.075,{sunSize:.05}),trucks:(K,S)=>[up1(S)],cam:K.track((T,s)=>[1.5+2.2*(s+1),-15,-1.7],[.2,0,.15],.46,{hand:.02,k:9})});

/* ==== 0:50 the first drop: two trucks ==== */
shot('drop1',D1,t(20,1.5),{warp:null,look:bl(1.1,.05),trucks:(K,S)=>{const S1={key:D1,warp:W1},d=up1(S1);S.LZ=d.path(0)[1];return [d];},each:(K,s)=>landAll(K,s,{n:430,speed:8,up:8,size:.15}),
  cam:(K,T,s,dt)=>K.stand([BX-5.2,.5,K.shot.LZ+12.5],.66,{k:12,up:-.1,thump:.35})(K,T,s,dt)});
shot('fire',t(20,1.5),t(20,3),{look:bl(PI/2+.2,.05),near:.08,trucks:()=>[{path:go(300,-1600,PI/2,34),spin:9}],each:(K,s)=>{K.once('a',0,s,()=>K.flame(K.car(0),1.4));K.once('b',.47,s,()=>K.flame(K.car(0),1.4));K.expo=.6;K.lampK=.25;},cam:K.track([-4.9,2.3,-.15],[-1.4,.4,-.05],.64,{thump:.15,k:9})});
const braid=(u,v,yaw,V,A,P)=>[1,-1].map(k=>({path:go(u,v,yaw,V,s=>k*A*sin(2*PI*s/P),s=>0),spin:10,slip:s=>-k*.30*cos(2*PI*s/P)})).map((d,i)=>{const k=i?-1:1;d.path=s=>{const l=k*A*sin(2*PI*s/P),b=3.4*k*cos(2*PI*s/P),d_=V*s+b;return [u+cos(yaw)*d_+sin(yaw)*l,v-sin(yaw)*d_+cos(yaw)*l];};return d;});
shot('braid',t(20,3),t(22),{look:bl(-1.2,.11),trucks:()=>braid(-60,960,-PI/2,27,4.4,BAR),cam:(K,T,s,dt)=>{const p=[-60+noise2(T)*.2,0,960+27*s];p[1]=smoothY(K,p[0],p[2],dt);return {eye:[p[0]+2,p[1]+12.5,p[2]-17],at:[p[0],p[1]+.2,p[2]+3.5],fov:.62};}});
const duo=(u,v,R,om,ph,sl)=>[0,PI].map(a=>({path:ring(u,v,R,om,ph+a),slip:-sl*Math.sign(om),spin:12}));
shot('yin',t(22),t(23),{look:bl(.6,.16),trucks:()=>duo(300,-1700,7.6,1.85,.3,.78),cam:(K,T,s)=>({eye:[300,23-1.2*s,-1700],fwd:[0,-1,0],up:[cos(.4-s*.35),0,sin(.4-s*.35)],fov:.86,free:true})});
const skipOn=[[0,1.5],[1.5,3],[3,4],[4,5.5]].map(([a,b])=>({a:a*BT+.10,b:b*BT,g:18,nose:.10}));
shot('hops',t(23),t(24),{look:bl(PI/2,.05),trucks:()=>[{path:go(431,410,0,34),spin:8,air:[{a:-1.5*BT+.1,b:0,g:15,nose:.1},...skipOn]}],each:(K,s)=>{[0,1.5,3].forEach((b,i)=>K.once('h'+i,b*BT,s,()=>K.land(K.car(0),{n:200,speed:5,up:5})));},cam:K.track((T,s)=>[1.2-.6*s,12.5,.1],[.2,0,.1],.60,{k:3.2,thump:.1})});
const LK=(d,V,lat,back)=>go(140+cos(.42)*d,-102-sin(.42)*d,.42,V,lat,back);
shot('lake',t(24),t(25),{look:bl(.42+PI-.2,.045),trucks:()=>[{path:LK(150,34),spin:9},{path:LK(150,34,s=>5.4-.8*s,4.5),spin:9}],each:(K,s)=>{K.once('a',0,s,()=>K.splash(K.car(0),1));K.once('b',.95,s,()=>K.splash(K.car(1),1));},cam:K.track((T,s)=>[13.5-1.3*s,-1.6,.05],[-2,2.7,.2],.66,{thump:.12})});
const W2=[[t(25,.4),1],[t(25,1),.72],[t(25,3.2),.72],[t(26)-.1,1]],DN=(S,V,from,o={})=>{const w=-K.clock(S,from);return {path:go(708-V*w,1320,PI,s=>s<0?V*s:slow(V,V*.6,.5)(s),o.lat||0),spin:6,air:[flight(S,from,Object.assign({g:13},o))]};};
shot('roll',t(25),t(26),{key:t(26),warp:W2,look:bl(PI/2,.075,{sunSize:.04}),trucks:(K,S)=>[DN(S,27,t(25,.4),{roll:1,hold:.05,done:.06,nose:.08})],clear:[[684,1334,8]],cam:K.stand([684,1.2,1337.5],.74,{k:9,up:.2,hand:.03})});
shot('slide',t(26),t(27),{look:bl(0,.13),trucks:()=>[Object.assign({},DN({key:t(26),warp:W2},27,t(25,.4),{roll:1,hold:.05,done:.06}),{slip:s=>s<.25?0:1.15*ss(.25,1.1,s),spin:s=>s<0?4:16*exp(-s*.5)})],each:(K,s)=>landAll(K,s,{n:380,speed:7,up:7}),cam:K.track((T,s)=>[13.5-2.8*s,2.6,.05],[0,0,.0],.60,{thump:.2,k:4})});
shot('away',t(27),t(28),{look:bl(PI,.02,{sunSize:.062,fogDen:.0017}),trucks:()=>[{path:go(-14,W[1]-1.5,PI,36,s=>-1.5*sin(s*1.3)),spin:8},{path:go(-20,W[1]+3,PI,36,s=>1.6*sin(s*1.3)),spin:8}],each:(K,s)=>{K.expo=1-.86*ss(1.75,2.5,s);K.lampK=1-ss(1.85,2.0,s);},cam:(K,T,s)=>({eye:[6,K.gy(6,W[1])+.7,W[1]+.6],at:[-120,2.6,W[1]],fov:.40-.10*ss(0,2.5,s)})});

/* ==== 1:10 the mirror: still water, two trucks looking at each other ==== */
shot('mirror',t(28),t(30),{look:mo(PI/2,.155,{sunSize:.050,cloud:.2,key:.10}),pre:3,trucks:()=>[{path:still(-458,-332),face:0,spin:s=>14*ss(4.45,5,s),lift:pump([4.42],.7)},{path:still(-432,-332),face:PI,spin:s=>14*ss(4.45,5,s),lift:pump([4.74],.7)}],
  each:(K,s,T)=>{K.expo=.25+.75*ss(0,1.0,s);K.lampK=ss(.25,.6,s)*(1+.5*K.thump(T));K.once('a',4.42,s,()=>K.flame(K.car(0),1.4));K.once('b',4.74,s,()=>K.flame(K.car(1),1.4));},
  cam:(K,T,s)=>{const u=ss(-.5,5.6,s);return {eye:[-452+7*u,1.36+.55+.5*u,-332+23.5-3.5*u],at:[-445.5+.5*u,3.6-.5*u,-332],fov:.70-.02*u};}});

/* ==== 1:15 second verse: full moon ==== */
shot('charge',t(30),t(30,1.5),{look:mo(.2,.25),trucks:()=>[{path:go(-560,-332,0,launch(17,42)),face:0,spin:s=>s<-.2?0:26*exp(-s)+6}],each:(K,s)=>{K.once('s',.02,s,()=>K.splash(K.car(0),.9));K.once('f',0,s,()=>K.flame(K.car(0),1.4));},cam:K.stand([-565.8,.75,-329.6],.70,{k:8,up:.1,thump:.25})});
shot('meet',t(30,1.5),t(31,1.5),{key:t(31),look:mo(PI/2,.22,{sunSize:.045}),trucks:()=>[{path:go(-445,-334.2,0,25),spin:10},{path:go(-445,-329.8,PI,25),spin:10}],each:(K,s)=>K.once('s',-.02,s,()=>{K.splash(K.car(0),1);K.splash(K.car(1),1);}),cam:(K,T,s)=>({eye:[-445+noise2(T)*.1,1.36+.8,-332+20-1.2*s],at:[-445,3.0,-332],fov:.66})});
shot('bog',t(31,1.5),t(32),{look:mo(.2+PI,.3),dirt:[[.8,.9,-.6,0],.9,.9],trucks:()=>[{path:go(-6,-218,.2,12,s=>.8*sin(s*3)),spin:s=>13+6*sin(s*9)}],each:(K,s)=>K.once('s',.02,s,()=>K.splash(K.car(0),.8)),cam:K.track((T,s)=>[8.4-.8*s,-3.4,-.15],[0,0,.0],.64,{thump:.12})});
shot('fast',t(32),t(32,3),{look:mo(1.2,.24),shutter:.7,each:K=>{K.expo=.85;},trucks:()=>[{path:go(400,-1500,PI,82),spin:6}],cam:K.track((T,s)=>[2.6-1.6*s,-4.7,-.42],(T,s)=>[.9-.5*s,0,-.12],.80,{thump:.1,hand:.09,k:9})});
shot('lamps',t(32,3),t(33),{look:mo(PI+.25,.2),shutter:.7,trucks:()=>[{path:go(200,-1500,0,60),spin:6}],cam:K.track((T,s)=>[13-13.5*s/.63,1.9,-.5],[0,0,-.05],.66,{hand:.08,k:9})});
shot('circle',t(33),t(34),{look:mo(PI/2+.25,.24),trucks:()=>[{path:ring(0,-1500,8.6,1.6,PI*.95),slip:-.74,spin:13},{path:still(0,-1500),face:s=>.6-s*.25,lift:pump([0,1.5*BT,3*BT],.7)}],cam:(K,T,s)=>{const a=1.75-.24*s;return {eye:[cos(a)*18.5,.85,-1500+sin(a)*18.5],at:[0,1.2,-1500],fov:.70};}});
/* five noses roll into line on the crest, the nearest last */
shot('ridge',t(34),Q2,{look:mo(PI/2+.13,.15,{sunSize:.055,cloud:.25}),pre:1.2,clear:[[706,1344,9],[703,1328,10]],trucks:()=>[0,1,2,3,4].map(i=>{const b=[0,.75,1.5,2.25,3][i],z=1303+i*7.6;return {path:s=>[700.5-11*(1-ss(b*BT-1.1,b*BT+.10,s)),z],face:0,spin:2};}),
  each:(K,s,T)=>{K.lampK=1.2+.8*K.thump(T);},cam:(K,T,s)=>({eye:[707.5-.5*s,K.gy(705,1345)+1.5,1345],at:[701.2,K.gy(700.5,1316)+1.9,1316],fov:.47})});
/* silence two: across the moon */
const W3=[[Q2,.85],[Q2+.4,.62],[D2-.5,.62],[D2-.1,1]];
shot('moon',Q2,D2,{key:D2,warp:W3,look:null,trucks:(K,S)=>{const V=18,w=-K.clock(S,Q2);S.w=w;S.V=V;return [{path:go(560-V*w,1100,PI,s=>s<0?V*s:slow(V,V*.7,.5)(s)),spin:3,air:[flight(S,Q2,{g:21,roll:1,hold:.12,done:.10,nose:.10})]}];},
  cam:(K,T,s)=>{const S=K.shot,x=560-S.V*S.w/2,e=[x+1.5,K.gy(x,1146)+1.2,1146];return {eye:e,at:[x+(s+S.w/2)*-2.5,e[1]+46*Math.tan(.165),1100],fov:.44};}});
L[L.length-1].look=mo(PI/2,.165,{sunSize:.098,cloud:.22,key:.085});

/* ==== 1:30 the pack, and the storm coming ==== */
shot('soup',D2,t(36,3),{look:st(PI/2,{rain:.35,wx:.15}),dirt:[[.5,.7,.3,0],.7,.7],trucks:()=>[{path:go(-534,618,-PI/2,slow(28,15,.5)),air:[{a:-1.9,b:0,g:13}],spin:9}],each:(K,s)=>{K.once('sp',0,s,()=>K.splash(K.car(0),1.25));K.flash=strobe(K.T,D2,.55);},cam:K.stand([-530.5,.75,642],.52,{k:9,up:-.1,thump:.3})});
const PACK=[[0,0],[8,5],[8,-5],[16,10],[16,-10]],pack=(u,v,yaw,V,o={})=>PACK.map(([b,l],i)=>Object.assign({path:go(u,v,yaw,V,s=>l*(o.w||1)+.5*sin(s*1.9+i*1.7),b*(o.d||1)),spin:o.spin||8},o.x?o.x(i):{}));
shot('pack',t(36,3),t(38),{look:st(-.2),trucks:()=>pack(-190,-54,3.0,24),each:(K,s,T)=>{K.flash=strobe(T,t(37),.8);},cam:K.track((T,s)=>[14.5-1.0*s,1.6,.7+.5*s],[-7,0,.1],.66,{thump:.12})});
/* off the cliff: 10 m down, one after the other, each on a drum of that bar (sixteenths 0, 3, 8, 11, 16) */
const DR=[0,3,8,11,16].map(n=>n*BT/4);
shot('cliff',t(38),t(39),{look:st(PI-.5,{rain:.5}),clear:[[2140,1568,14]],trucks:()=>[0,1,2,3,4].map(i=>{const b=DR[i],lat=[0,-3,2.4,-2.2,1.5][i];return {path:s=>go(2131.5,1560+lat,0,s=>s<0?30*s:slow(30,24,.4)(s))(s-b),spin:8,air:[{a:b-.98,b,g:12.5,nose:.07,nose1:.02,lean:(i%2?.06:-.06)}]};}),
  each:(K,s,T)=>{for(let i=0;i<5;i++)K.once('l'+i,DR[i],s,()=>K.land(K.car(i),{n:240,speed:6,up:6}));K.flash=strobe(T,t(38),.6)+strobe(T,t(38,1.5),.5,0);},cam:(K,T,s)=>({eye:[2147+noise2(T)*.05,K.gy(2147,1571.5)+.8,1571.5],at:[2119+2*s,6.2-.5*s+.35*K.thump(T),1559.5],fov:.76})});
shot('ramp',t(39),Q3,{key:Q3,look:st(PI-.2),trucks:()=>[{path:go(708,1320,PI,27),spin:11},{path:go(708,1327,PI,27,s=>0,3),spin:11},{path:go(708,1313,PI,27,s=>0,3),spin:11}],each:(K,s,T)=>{K.flash=strobe(T,t(39),.5);},cam:K.track([-7.6,1.4,.35],[4,0,.4],.80,{thump:.12})});
/* silence three: five at once, climbing the cliff side of the dune */
const five=(S)=>[0,7.5,-7.5,15,-15].map((l,i)=>{const V=25,w=-K.clock(S,Q3)-.10*Math.abs(l/7.5);return {path:go(708-V*w*1,1320+l,PI,s=>s<0?V*s:slow(V,V*.75,.6)(s)),spin:7,air:[{a:-w,b:0,g:36-3.5*Math.abs(l/7.5),nose:.12+.03*i,lean:(i%2?1:-1)*.06*i,nose1:.05}]};});
shot('five',Q3,D3,{clear:[[678,1321,11]],key:D3,warp:.86,look:st(0),trucks:(K,S)=>five(S),each:(K,s,T)=>{K.flash=strobe(T,Q3+.42,.95);},cam:(K,T,s)=>({eye:[674.5,K.gy(674.5,1321)+.5,1321],at:[695-3*(s+1),13.6,1320],fov:.95})});
shot('land5',D3,t(40,1.5),{look:st(PI/2+.3),trucks:()=>five({key:D3,warp:.86}),each:(K,s)=>landAll(K,s,{n:200,speed:7,up:6}),cam:(K,T,s,dt)=>K.track([9.5,-3,.3],[-1,1.5,-.2],.72,{thump:.4,k:6})(K,T,s,dt)});
shot('long',t(40,1.5),t(41),{look:st(PI/2,{fogDen:.0009}),trucks:()=>pack(0,-1500,-PI/2,30,{d:.8,w:.75}),each:(K,s,T)=>{K.lampK=.4;K.flash=strobe(T,t(40,3),.7);},cam:(K,T,s)=>({eye:[1.6,1.0,-1500+95],at:[0,1.6,-1500+30*s],fov:.17+.03*s})});
shot('mud',t(41),t(41,1.5),{look:st(.3),near:.06,dirt:[[.9,1,.7,0],1,1],trucks:()=>[{path:go(-280,640,PI,13),spin:15}],cam:K.bolt([-3.2,-.15,-2.0],[-1.1,-.5,-.95],.84)});
shot('pass',t(41,1.5),t(41,3),{key:t(41,2.4),look:st(PI),trucks:()=>[{path:go(-100,-1501.9,0,38),spin:8},{path:go(-112,-1498.0,0,38),spin:8}],cam:(K,T,s)=>({eye:[-100,.75,-1500],at:[-130+20*ss(0,.5,s),1.35,-1500.1],fov:.80})});
shot('fire2',t(41,3),t(42),{look:st(PI),near:.08,trucks:()=>[{path:go(300,-1600,PI,36),spin:9}],each:(K,s)=>{K.once('a',0,s,()=>K.flame(K.car(0),1.4));K.once('b',.32,s,()=>K.flame(K.car(0),1.4));K.expo=.5;},cam:K.track([-4.6,-2.0,-.1],[-1.2,-.2,.0],.62,{thump:.15,k:9})});
shot('black',t(42),t(42,2),{key:Q4,look:st(PI,{fogDen:.0003}),trucks:()=>[{path:go(-470,-332,0,24),spin:10}],each:(K,s,T)=>{K.flash=strobe(T,t(42),.7);},cam:K.track((T,s)=>[17-3.5*(s+2.5),-1.2,-.25],[0,0,.25],.38,{thump:.12})});
shot('red',t(42,2),Q4,{key:Q4,look:st(0,{fogDen:.0003}),each:(K,s)=>{const q=K.car(0).p;K.lamps=[{p:[q[0]-9,q[1]+3.2,q[2]-5],r:34,col:[520,470,490],type:0},{p:[q[0]-4,q[1]+1.2,q[2]+6],r:22,col:[70,60,70],type:0}];},trucks:()=>[{path:go(-420,-332,PI,24),spin:10,paint:RED.paint,rim:RED.rim,clad:RED.clad}],cam:K.track((T,s)=>[13-3.5*(s+1.3),1.2,-.25],[0,0,.25],.38,{thump:.12})});
/* silence four: one over the other */
const W4=[[Q4,1],[Q4+.4,.66],[D4-.6,.66],[D4-.1,1]],cross=(S)=>{const w=-K.clock(S,Q4),V=16.5,x=-445;return [{path:go(x+V*w/2,-332.6,0,s=>s<0?V*s:slow(V,V*.6,.5)(s)),spin:4,air:[flight(S,Q4,{g:21,roll:-1,hold:.10,done:.10,nose:.06})]},{path:go(x-V*w/2,-331.4,PI,s=>s<0?V*s:slow(V,V*.6,.5)(s)),spin:4,air:[flight(S,Q4,{g:7,nose:.16,lean:.18})]}];};
shot('rise',Q4,t(43,1),{key:D4,warp:W4,look:st(PI-.3),trucks:(K,S)=>cross(S),each:(K,s,T)=>{},cam:K.track((T,s)=>[8.4,-3.6,-2.0],[0,0,.1],.66,{k:12,hand:.02})});
shot('cross',t(43,1),D4,{key:D4,warp:W4,look:st(PI/2),trucks:(K,S)=>cross(S),each:(K,s,T)=>{K.flash=strobe(T,(Q4+D4)/2+.03,.95);},cam:(K,T,s)=>({eye:[-445+.8*s,1.36+.75,-332+25],at:[-445,5.0+.4*s,-332],fov:.64})});

/* ==== 1:51 the second drop: everything, in the rain ==== */
shot('drop2',D4,t(44,1.5),{look:st(PI-.4,{fogDen:.0004}),trucks:()=>cross({key:D4,warp:W4}),each:(K,s,T)=>{K.once('sp',0,s,()=>{K.splash(K.car(0),1.3);K.splash(K.car(1),1.3);});K.flash=strobe(T,D4,.8);K.lampK=.6;},cam:(K,T,s,dt)=>K.track([10.5,-3.8,-.25],[0,0,-.05],.62,{k:7,thump:.4})(K,T,s,dt)});
shot('fan',t(44,1.5),t(45),{look:st(PI/2),trucks:()=>[{path:ring(-480,-332,7.2,1.75,.2),slip:-.95,spin:16}],cam:(K,T,s)=>({eye:[-480+3*s,1.36+.7,-332+16.5],at:[-480,2.4,-332],fov:.70})});
const flower=(u,v,R,om,n=5,sl=.80,ph=0)=>Array.from({length:n},(_,i)=>({path:ring(u,v,R,om,ph+i*2*PI/n),slip:-sl*Math.sign(om),spin:13}));
shot('flower',t(45),t(46,2),{look:st(2.0,{rain:.4,fogDen:.0014,key:.13,pods:1.1,LOOK:{hl:.8}}),trucks:()=>flower(300,-1700,12.5,1.12),each:(K,s,T)=>{K.lampK=1+.6*K.thump(T);},cam:(K,T,s)=>({eye:[300,47-2.2*s,-1700],fwd:[0,-1,0],up:[cos(s*.45),0,sin(s*.45)],fov:.72,free:true})});
const EQ=[[0,3],[1.5,4],[1.5,4],[3,5.5],[3,5.5]];
shot('drums',t(46,2),t(48),{key:t(47),look:st(PI/2),trucks:()=>[0,5.4,-5.4,10.8,-10.8].map((l,i)=>({path:go(300+l,-1720,-PI/2,21),spin:8,air:[-4,-2,0,2,4].map((b,j)=>{const e=(b+(i>2?(j===2?.75:1):i?.5:0))*BT;return {a:e-.40,b:e,g:34,nose:.10};})})),each:(K,s,T)=>{K.flash=strobe(T,t(47),.7);K.lampK=1+.5*K.thump(T);},cam:(K,T,s)=>({eye:[300+1.5*sin(s*.7),.95,-1720+21*s+17.5],at:[300,1.7,-1720+21*s],fov:.62})});
shot('wake',t(48),t(49),{look:st(.42+PI+.3,{rain:.5}),trucks:()=>pack(140+cos(.42)*165,-102-sin(.42)*165,.42,32,{w:.85}),each:(K,s,T)=>{K.once('a',.01,s,()=>K.splash(K.car(0),1.2));K.once('b',.33,s,()=>{K.splash(K.car(1),1);K.splash(K.car(2),1);});K.once('c',.63,s,()=>{K.splash(K.car(3),1);K.splash(K.car(4),1);});K.flash=strobe(T,t(48),.9);},cam:K.track((T,s)=>[16-1.2*s,-2.2,.9+.5*s],[-6,0,-.1],.70,{thump:.12})});
const trick=(b0,b1,V,o,W=[708,1320])=>({key:b1,path0:0,tr:(K,S)=>[Object.assign({path:go(W[0]-V*(b1-b0+.16),W[1],PI,s=>s<0?V*s:slow(V,V*.6,.4)(s)),spin:6,air:[Object.assign({a:-(b1-b0+.16),b:0},o)]})]});
{const a=trick(t(49),t(49,1.5),24,{flip:-1,g:30,done:.05}),b=trick(t(49,1.5),t(49,3),24,{roll:-1,g:26,done:.05}),c=trick(t(49,3),t(50),24,{spin:1,g:30,done:.05});
 shot('flip',t(49),t(49,1.5),{key:a.key,look:st(PI/2),trucks:a.tr,each:(K,s,T)=>{K.flash=strobe(T,t(49),.6);},clear:[[694,1332,7]],cam:K.stand([694,.8,1332.5],.80,{k:10,up:.1})});
 shot('twist',t(49,1.5),t(49,3),{key:b.key,look:st(0),trucks:b.tr,clear:[[678,1323,8]],cam:K.stand([676,.5,1323.5],.78,{k:10,up:.1})});
 shot('turn',t(49,3),t(50),{key:c.key,look:st(-PI/2),trucks:c.tr,each:(K,s,T)=>{K.flash=strobe(T,t(49,3),.5);},clear:[[692,1308,7]],cam:K.stand([692,.7,1307.5],.80,{k:10,up:.1})});}
const SM=[3200,8500],SY=2.62;
shot('summit',t(50),Q5,{key:Q5,look:lk('dawn',SY+.35,.03,{like:'dawn',key:.10,stars:.4,rain:.12,skyHor:[.55,.13,.06],ambUp:[.07,.07,.12]}),trucks:()=>[{path:go(SM[0]+cos(SY)*16,SM[1]-sin(SY)*16,SY,27),spin:13},{path:go(SM[0]+cos(SY)*16,SM[1]-sin(SY)*16,SY,27,6,7),spin:12},{path:go(SM[0]+cos(SY)*16,SM[1]-sin(SY)*16,SY,27,-6,7),spin:12}],cam:K.track((T,s)=>[-9.5+1.2*(s+2.5),1.6,.2],[4,0,.5],.72,{thump:.1})});
/* silence five: off the top of the world */
const W5=[[Q5,1],[Q5+.5,.64],[D5-.7,.64],[D5-.1,1]],off=(S,V=30)=>{const w=-K.clock(S,Q5),d=16+V*w;return {path:go(SM[0]+cos(SY)*d,SM[1]-sin(SY)*d,SY,s=>s<0?V*s:slow(V,V*.9,.6)(s)),spin:4,air:[flight(S,Q5,{g:22,flip:1,hold:.08,done:.08})]};};
shot('leap',Q5,t(51,2),{key:D5,warp:W5,look:da(SY+PI,.10,{sunSize:.04}),trucks:(K,S)=>[off(S)],cam:(K,T,s,dt)=>{const d=47,x=SM[0]+cos(SY)*d+sin(SY)*5,z=SM[1]-sin(SY)*d+cos(SY)*5;return K.stand([x,.9,z],.70,{k:14,up:.1,hand:.02})(K,T,s,dt);}});
shot('world',t(51,2),D5,{key:D5,warp:W5,look:da(SY+PI/2,.055,{sunSize:.05}),trucks:(K,S)=>[off(S)],cam:K.track((T,s)=>[2+1.5*s,19,.6],[.5,0,-.6],.52,{hand:.02,k:9})});

/* ==== 2:11 the last drop: morning ==== */
shot('drop3',D5,t(52,3),{look:da(SY+PI-.5,.11),trucks:()=>[off({key:D5,warp:W5})],each:(K,s)=>landAll(K,s,{n:520,speed:9,up:9,size:.16}),cam:(K,T,s,dt)=>K.track([13.5,-4.5,-.9],[0,0,-.1],.62,{k:7,thump:.4})(K,T,s,dt)});
/* five comets down a mountain of sand: the sun just over its shoulder sets their dust on fire */
shot('fall',t(52,3),t(54),{look:da(SY+PI/2+.5,.10,{fogDen:.0005}),pre:3.5,trucks:()=>pack(SM[0]+cos(SY)*330,SM[1]-sin(SY)*330,SY,33,{w:1.6,d:1.6,spin:12}),cam:K.track((T,s)=>[30-3*s,13,1.2],[-6,-2,1],.62,{k:4,thump:.12})});
shot('gold',t(54),t(55),{look:da(.42+PI/2,.055),trucks:()=>[{path:LK(150,36),spin:9},{path:LK(150,36,-5.2,5),spin:9}],each:(K,s)=>{K.once('a',0,s,()=>K.splash(K.car(0),1.2));K.once('b',.95,s,()=>K.splash(K.car(1),1.1));},cam:K.track((T,s)=>[4-2.4*s,9.5,.1],[-.8,-1,.1],.66,{thump:.12})});
shot('inside',t(55),t(56),{look:da(PI,.07),trucks:()=>flower(300,-1700,11.5,1.25,5,.78,.4),cam:(K,T,s)=>{const a=PI+.55-s*.42;return {eye:[300+noise2(T)*.05,.9,-1700],at:[300+cos(a)*10,1.35,-1700-sin(a)*10],fov:.88};}});
const W6=[[t(56,.3),1],[t(56,1),.7],[t(56,3.1),.7],[t(57)-.1,1]];
shot('twins',t(56),t(57),{key:t(57),warp:W6,look:da(0,.24,{sunSize:.03}),trucks:(K,S)=>[1,-1].map(k=>{const V=26,w=-K.clock(S,t(56,.3));return {path:go(708-V*w,1320+k*4.6,PI,s=>s<0?V*s:slow(V,V*.7,.5)(s)),spin:5,air:[flight(S,t(56,.3),{g:15,roll:k,hold:.05,done:.07,nose:.08})]};}),cam:(K,T,s)=>({eye:[654,K.gy(654,1320)+.7,1320],at:[690,11.6+1.4*s,1320],fov:.72})});
shot('land2',t(57),t(57,1.5),{look:da(PI/2+.4,.07),trucks:()=>[1,-1].map(k=>{const V=26,S={key:t(57),warp:W6},w=-K.clock(S,t(56,.3));return {path:go(708-V*w,1320+k*4.6,PI,s=>s<0?V*s:slow(V,V*.7,.5)(s)),spin:9,air:[flight(S,t(56,.3),{g:15,roll:k,hold:.05,done:.07})]};}),each:(K,s)=>landAll(K,s,{n:330,speed:7,up:7}),cam:(K,T,s,dt)=>K.track([10,-3.5,.2],[-1,4,-.1],.74,{k:6,thump:.3})(K,T,s,dt)});
shot('salt',t(57,1.5),t(58),{look:da(PI,.06),shutter:.7,trucks:()=>pack(0,-1700,0,72,{w:.8,d:.75,spin:8}),cam:K.track((T,s)=>[13-1.5*s,-2.4,-.35],[-6,0,.1],.60,{hand:.08,k:9,thump:.1})});
shot('line',t(58),t(59),{look:da(PI,.05,{sunSize:.035}),trucks:()=>[0,6.4,-6.4,12.8,-12.8].map((l,i)=>{const T1=1.55+.16*Math.abs(l/6.4),X=24;return {path:s=>{const u=cl((s+2.2)/(T1+2.2)),V=30,d=-X*0+(-(1-u)*(1-u))*V*(T1+2.2)/2;return [300+d,-1700+l];},face:s=>(i%2?-1:1)*1.35*ss(.1,T1-.1,s)*(i?1:1),spin:s=>12*(1-ss(.6,T1,s))};}),cam:(K,T,s)=>({eye:[317-1.2*s,.8,-1700+1.2],at:[298,1.5,-1700],fov:.74})});
shot('stand',t(59),t(60),{look:da(0,.062,{sunSize:.042}),trucks:()=>[0,6.4,-6.4,12.8,-12.8].map((l,i)=>({path:still(300,-1700+l),face:0,lift:pump([0,.95].map(x=>x+.0),.8)})),each:(K,s,T)=>{K.lampK=1;if(Math.random()<.8)K.dust(296+Math.random()*8,0,-1700+(Math.random()-.5)*30,1,{col:[.6,.42,.3],size:.8,life:3});},cam:(K,T,s)=>({eye:[286-1.4*s,1.6+.5*s,-1700+3.0],at:[302,1.7,-1700],fov:.66})});
shot('end',t(60),K.END,{look:da(0,.088,{sunSize:.055}),trucks:()=>[0,6.4,-6.4,12.8,-12.8].map((l,i)=>({path:still(300,-1700+l),face:0})),each:(K,s,T)=>{K.lampK=1-ss(1.55,1.75,s);K.expo=1-ss(2.6,4.9,s);if(Math.random()<.5)K.dust(296+Math.random()*8,0,-1700+(Math.random()-.5)*30,1,{col:[.6,.42,.3],size:.8,life:3});},cam:(K,T,s)=>({eye:[282-3.4*s,3.0+2.3*s,-1700+3.0],at:[304,2.0+.75*s,-1700],fov:.66})});

/* small things the shots above use */
function noise2(T){return K.noise(T*.7,9);}
function s0(a,b){return (T,s)=>mix(a,b,ss(0,2,s));}
function down(h,fov){return (K,T,s,dt)=>{const q=K.ride(0,dt,4);return {eye:[q.p[0]+q.f[0]*2.5,q.p[1]+h,q.p[2]+q.f[2]*2.5],fwd:[0,-1,0],up:q.f,fov,free:true};};}
function smoothY(K,x,z,dt){const y=K.gy(x,z);K.cs.sy=K.cs.sy===undefined?y:K.cs.sy+(y-K.cs.sy)*(1-exp(-(dt||.03)*4));return K.cs.sy;}
/* what the last step writes over the pictures, and where the black bars close in */
K.WORDS={name:'APESANTEUR',end:K.END,title:{text:'APESANTEUR',a:t(3.5),b:t(4),out:t(4)+1.25,y:.80},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:153.35,b:156.5,y:.5},silences:[[Q1,D1],[Q2,D2],[Q3,D3],[Q4,D4],[Q5,D5]],bar:.115};
/* for films that start from this one */
K.OF={BAR,BT,t,Q2,D2,go,ring,still,slow,launch,pump,lk,bl,mo,st,da,flight,landAll,strobe,noise2};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
