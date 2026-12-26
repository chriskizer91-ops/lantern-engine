/* on apesanteur
   APESANTEUR, THE SLOW CAMERA: the moon chapter once more (1:10 to 1:33), staged for what only the slow camera can do.
   Silence: a wide lens pulls focus from one truck to the other. Drums: water like silk, light that stays where the
   lamps have been, focus that jumps from truck to truck on the beat. */
(()=>{
const {ss,cl,mix,add}=K,{BT,t,Q2,D2,go,ring,still,slow,pump,mo,st,flight,strobe}=K.OF,sin=Math.sin,cos=Math.cos,exp=Math.exp,PI=Math.PI;
const ALL=K.SHOTS,was=id=>ALL.find(s=>s.id===id),L=[],shot=(id,a,b,o)=>L.push(Object.assign({id,a,b,key:a},o)),again=(id,o)=>L.push(Object.assign({},was(id),o));
const RED=[1,.045,.018],WARM=[1,.62,.30],COLD=[.55,.75,1];
/* tail lamps of truck i leave a line of light */
const tails=(i,o={})=>{const p=K.lamps3(K.car(i));K.ribbon('l'+i,p.tailL,Object.assign({col:RED},o));K.ribbon('r'+i,p.tailR,Object.assign({col:RED},o));};
const END=t(37);

/* 1:10 silence. Over the shoulder of one truck: the other is two moons of light. Then the focus goes across the water */
shot('shoulder',t(28),t(29),{look:mo(PI/2,.155,{sunSize:.050,cloud:.2,key:.10,fogDen:.0004}),pre:3,trucks:()=>[{path:still(-458,-332),face:0,spin:0},{path:still(-432,-332),face:PI,spin:0}],
  each:(K,s,T)=>{K.expo=.15+.85*ss(0,1.0,s);K.lampK=ss(.2,.7,s)*(1+.4*K.thump(T));},
  slow:{n:32,lens:.055,on:(T,s)=>{const u=ss(1.05,1.95,s),x=1/mix(1/4.3,1/27,u);return K.lensPoint(x);}},
  cam:(K,T,s)=>({eye:[-461.1+.3*s,1.36+2.0-.04*s,-332-2.05],at:[-432,1.36+1.15,-331.2],fov:.42})});
again('mirror',{a:t(29),slow:{lens:.03,on:0,near:0}});
again('charge',{slow:{n:28,shutter:.7,lens:.012}});
again('meet',{slow:{n:28,shutter:.7,lens:.02}});
again('bog',{slow:{shutter:.7,lens:.03,on:0,near:1.6}});
again('fast',{shutter:undefined,slow:{shutter:.7,lens:.008,on:0,near:1},each:(K,s,T)=>{K.expo=.58;tails(0,{w:.045,k:8,life:.35});K.lamps=[...K.glow('l0',4,{k:2.2}),...K.glow('r0',4,{k:2.2})];}});
/* it shoots past the lens and leaves its lamps hanging in the air */
again('lamps',{look:mo(.10,.13,{sunSize:.045}),shutter:undefined,trucks:()=>[{path:go(212,-1500,0,78),spin:6}],slow:{n:40,shutter:.8},each:(K,s,T)=>{tails(0,{w:.05,k:8,life:.9});const p=K.lamps3(K.car(0));K.ribbon('h0',p.roofR,{col:WARM,w:.05,k:6,life:.9});K.ribbon('h1',p.roofL,{col:WARM,w:.05,k:6,life:.9});K.lamps=[...K.glow('l0',4,{k:2}),...K.glow('r0',4,{k:2})];},
  cam:(K,T,s)=>({eye:[212+78*.12+.6*s,.62+.1*s,-1500+2.35],at:[212+78*.12+30,2.6,-1500+.4],fov:.86})});
/* once round, and the ring of light closes on the last drum while the camera climbs over it */
again('circle',{look:mo(PI/2+.25,.16),trucks:()=>[{path:ring(0,-1500,8.6,2.5,PI*.95),slip:-.74,spin:15},{path:still(0,-1500),face:s=>.6-s*.25,lift:pump([0,1.5*BT,3*BT],.7)}],
  each:(K,s,T)=>{K.once('new',0,s,()=>K.rib.clear());tails(0,{w:.075,k:11});const p=K.lamps3(K.car(0));K.ribbon('h0',p.roofR,{col:WARM,w:.05,k:5});K.lamps=[...K.glow('l0',4,{k:2.6}),...K.glow('r0',4,{k:2.6})];},slow:{lens:.03,on:1,near:0},
  cam:(K,T,s)=>{const a=1.75-.24*s,h=mix(1.2,4.6,ss(-.3,2.5,s));return {eye:[cos(a)*18.5,h,-1500+sin(a)*18.5],at:[0,1.2,-1500],fov:.70};}});
/* the focus jumps from nose to nose as they roll in */
again('ridge',{slow:{lens:.10,near:2.2,on:(T,s)=>{const b=[0,.75,1.5,2.25,3];let z=0;for(let i=1;i<5;i++)z+=ss(b[i]*BT-.18,b[i]*BT+.08,s);return [703,K.gy(701,1303)+1.5,1303+z*7.6];}}});
again('moon',{clear:[[547.6,1136,6],[549.5,1128,6]],each:(K,s,T)=>{tails(0,{w:.07,k:7,life:1.6,soft:14});const p=K.lamps3(K.car(0));K.ribbon('h0',p.roofL,{col:WARM,w:.06,k:6,life:1.6,soft:14});K.ribbon('h1',p.roofR,{col:WARM,w:.06,k:6,life:1.6,soft:14});},slow:{n:32,lens:.03}});
again('soup',{b:END,slow:{n:28,shutter:.7,lens:.015},each:(K,s,T)=>{was('soup').each(K,s,T);K.expo=1-ss(END-.45,END-.03,T);}});
K.WORDS={name:'APESANTEUR - the slow camera',start:t(28),end:END,credit:{text:'NOIZY STUDIO PRODUCTIONS',a:71.1,b:73.2,y:.24,dim:0},silences:[[70.8,t(30)],[Q2,D2]],bar:.115};
if(!K.slow)K.slow=24;K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,+S.a.toFixed(3),+S.b.toFixed(3)]));
})()
