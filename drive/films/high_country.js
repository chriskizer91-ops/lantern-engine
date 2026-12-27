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
shot('rose',t(7),t(10),{look:look('hc_rose',.24,.12,{cloud:.26,fogDen:.0014,skyHor:[.92,.52,.60],skyZen:[.15,.18,.44],sunCol:[7.0,3.6,2.9],key:.31}),dirt:MUD[1],calm:.6,trucks:()=>[go(310,-190,-1.4,1.6)],cam:(K,T,s)=>Object.assign(view([262,-2.75+.02*s,-196+.14*s],.05-.003*s,.012),{fov:.50}),slow:{n:10}});
shot('creek',t(10),t(12),{look:look('hc_rose',.55,.075,{fogDen:.0035}),dirt:MUD[1],calm:.5,trucks:()=>[go(74,85,.6-PI,1.6)],cam:(K,T,s)=>Object.assign(view([33+.25*s,-2.75,111.5-.17*s],.43,.045),{fov:.60}),slow:{n:10}});
portrait('beads',t(12),t(14),330,-150,-2.3,{look:look('hc_rose',1.5,.10,{fogDen:.0014}),dirt:MUD[1],calm:.8});
shot('lip',t(14),t(16),{look:look('hc_morning',-.17,.20,{cloud:.25,sunCol:[8.6,5.2,2.9],skyHor:[1.04,.78,.60],skyZen:[.08,.21,.50],fogDen:.0007,key:.44}),dirt:MUD[1],calm:.8,trucks:()=>[go(291,144,.6,1.6)],each:(K,s)=>K.birds('b',{path:q=>[262+9*q,9+.25*q,112-3*q],n:11,spread:12,size:1.9}),
  cam:(K,T,s)=>Object.assign(view([197+.10*s,-2.9+.03*s,107+.06*s],-.22,.035),{fov:.48}),slow:{n:10}});
shot('black',t(16),t(18),{look:look('hc_rose',.42,.06,{fogDen:.003}),dirt:MUD[2],calm:.9,trucks:()=>[go(94,-231,1.35,1.4)],cam:(K,T,s)=>{const e=[-14+.18*s,1.62+.02*s,-226];return {eye:e,at:[e[0]+100*cos(-.22),e[1]-8.5,e[2]-100*sin(-.22)],fov:.46};},slow:{n:10}});
portrait('peat',t(18),t(20),30,-200,-2.26,{look:look('hc_gold',1.35,.15,{fogDen:.0010,skyHor:[1.10,.62,.36],skyGlow:[.5,.22,.08],sunCol:[9.2,4.6,1.8],key:.26}),dirt:MUD[2],calm:.7});
/* the drums stop at bar 22 and the tune climbs: the lens rises with it */
shot('meadow',t(20),t(23),{look:look('hc_morning',-2.35,.26,{cloud:.36,fogDen:.0008}),dirt:MUD[2],trucks:()=>[go(26,672,-1.02,3.2)],each:(K,s)=>K.birds('b',{path:q=>[70+7*q,34+.4*q,740-5*q],n:9,spread:12,size:2.1}),
  cam:(K,T,s)=>{const u=ss(-1.5,4.6,s)*.8+ss(-4.4,4.4,s)*.2,x=6+.12*s,z=642,g=K.gy(6,642)+.62+5.6*u;return {eye:[x,g,z],at:[x+100*cos(-1.12),g+16-5*u,z-100*sin(-1.12)],fov:.66};},slow:{n:10,lens:.012,on:0}});
/* ---------- the violin opens: noon ---------- */
shot('lift',t(23),t(27),{clear:[[-553.5,-447.5,6.5]],look:look('hc_noon',-2.35,.42,{cloud:.42,sunCol:[8.0,6.5,4.7]}),dirt:MUD[3],calm:.6,each:(K,s)=>K.birds('b',{path:q=>[-505+8*q,14+.5*q,-420+6*q],n:16,spread:15,size:2.1,kind:'crane'}),trucks:()=>[{path:s=>[-500+3.6*s,-398+.54*s],spin:0}],cam:(K,T,s)=>{const u=ss(-7,7,s);return Object.assign(view([-556+3*u,2.96+4.4*u,-452+2*u],-1.02,.115),{fov:.62});},slow:{n:10}});
shot('shore',t(27),t(30),{look:look('hc_noon',-2.2,.60),dirt:MUD[3],calm:.6,trucks:()=>[{path:s=>[43.5+2.2*s,-718.5-.9*s],spin:0}],cam:(K,T,s)=>({eye:[45.8+2.2*s,16.9,-718.2-.9*s],fwd:[0,-1,0],up:[0,0,-1],fov:.95,free:true}),slow:{n:10}});
portrait('mirror',t(30),t(32),-470,-330,-2.48,{look:look('hc_noon',-2.9,.45),dirt:MUD[3],calm:.7,pre:4});
shot('ring',t(32),t(37),{look:look('hc_morning',-2.75,.26),dirt:MUD[4],pre:36,trucks:()=>[{path:s=>{const r=12,C=2*PI*r,d=3.2*(s+16);if(d<0)return [-287+d,636];if(d>C)return [-287+d-C,636];const a=PI/2-d/r;return [-287+r*cos(a),648-r*sin(a)];},spin:0}],
  cam:(K,T,s)=>{const u=ss(-8,8,s);return {eye:[-306+2*u,39.3+4.5*u,648],fwd:[0,-1,0],up:[0,0,-1],fov:.80,free:true};},slow:{n:10}});
/* ---------- first breath: harp, red clay, gold ---------- */
portrait('clay',t(37),t(39),-338,600,-1.96,{look:look('hc_gold',-2.55,.25),dirt:MUD[4],calm:.9,harp:1,clear:[[-343.5,601.9,1.6]]});
shot('alpen',t(39),t(42),{look:look('hc_gold',3.02,.12,{lamps:true,cloud:.36,key:.30,fogDen:.0007,skyHor:[1.08,.64,.40],skyZen:[.07,.17,.44],sunCol:[9.2,4.5,1.7]}),dirt:MUD[4],calm:.6,trucks:()=>[{path:s=>[-448+2.2*s,-318-.5*s],spin:0},park(-317,-220,2.64)],cam:(K,T,s)=>{const u=ss(-7,7,s);return Object.assign(view([-520+1.6*u,2.7,-330+.6*u],-.35+.03*u,.10),{fov:.62});},slow:{n:10}});
shot('sunpath',t(42),t(45),{look:look('hc_copper',3.02,.12),dirt:MUD[4],calm:.6,trucks:()=>[{path:s=>[-520-2.5*s,-301-.6*s],spin:0}],cam:(K,T,s)=>{const u=ss(-7,7,s);return Object.assign(view([-430-1.5*u,2.7,-330],3.17,.11),{fov:.62});},slow:{n:10}});
/* ---------- the Mud Hole at sunset, almost silence ---------- */
portrait('copper',t(45),t(47),-187,557,1.04,{look:look('hc_copper',-1.15,.085,{sunSize:.021,ambUp:[.34,.31,.44],ambDn:[.24,.145,.10]}),dirt:MUD[5],calm:.9,harp:1});
/* ---------- the climb ---------- */
shot('threshold',t(47),t(49),{look:look('hc_rose',-2.65,.12,{fogDen:.0013,fogFall:.010,cloud:.34,sunCol:[8.4,4.3,2.7]}),dirt:MUD[5],trucks:()=>[{path:s=>[268.78-1.271*s-.0032*s*s+.0018*s*s*s,1092+2.6*s],spin:0}],cam:(K,T,s)=>{const u=ss(-5,5,s),g=K.gy(286,1000)+7+4*u;return {eye:[286,g,1000],at:[309.8,g+10,1097.1],fov:.66};},slow:{n:10}});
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
  {text:'NOIZY STUDIO PRODUCTIONS',y:.505,size:.032,track:.50,a:t(63),b:192.2,in:1.2,out:1.6,sweep:.8,k:.8}]};
for(let i=0;i<L.length-1;i++){const f=L[i].fade=L[i].fade??1.1;L[i].b-=f/2;L[i+1].a-=f/2;}   /* half in on the bar */
if(!K.slow)K.slow=10;K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(2),+S.b.toFixed(2)]));
})()
