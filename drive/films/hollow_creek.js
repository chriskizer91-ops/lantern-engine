/* on apesanteur
   HOLLOW CREEK, the film that goes with the game: first pictures. One truck, one day, from the sign at the Trailhead to
   the snow on top of the Great Dune. Not a film yet: every shot here is one idea, to be drawn as a still.
   Places come from drive/places.md. */
(()=>{
const {ss,cl,mix,add}=K,{go,ring,still,slow,lk}=K.OF,sin=Math.sin,cos=Math.cos,PI=Math.PI,L=[];let at=0;
const SAND={paint:'#bca081',rim:'#7a5a34',clad:'#3a3630',liv:0},RUST={paint:'#7a2a12',rim:'#141416',clad:'#141312',liv:0};
K.PAINT=[SAND,RUST,SAND,SAND,SAND];
Object.assign(K.LOOKS,{
 morning:{base:'day',sunDir:[-2.82,.40],cloud:.34,fogDen:.0007,lamps:false,pods:0,LOOK:{con:1.04}},
 gold:{base:'golden',sunDir:[-2.7,.16],sunCol:[8.2,4.3,1.75],sunSize:.018,cloud:.42,fogDen:.0009,key:.16,bloom:.06,lamps:true,pods:0,LOOK:{hl:.5}},
 mist:{base:'night',sunDir:[1.2,.30],sunCol:[.62,.84,1.35],cloud:.5,stars:.4,fogDen:.012,fogCol:[.06,.085,.12],key:.10,lamps:true,pods:0,LOOK:{hl:.9,con:1.02,sat:.9}}});
const gold=(az,el=.14,o)=>lk('gold',az,el,o),day=(az=-2.82,el=.40,o)=>lk('morning',az,el,o),dir=y=>[cos(y),-sin(y)];
/* s=0 in the middle of each shot */
const shot=(id,len,o)=>{const a=at;at+=len;L.push(Object.assign({id,a,b:at,key:a+len/2},o));};
/* brown pools throw brown water */
if(!K.water0){K.water0=hcsWater;hcsWater=function(x,z){const c=K.shot&&K.shot.spray;return c||K.water0(x,z);};}

shot('sign',2,{look:gold(-1.0,.10,{lamps:true}),trucks:()=>[{path:go(3,626,1.75,7),spin:0},{path:still(9,612),face:2.0}],cam:(K,T,s)=>({eye:[-10.5,K.gy(-10.5,631)+1.15,631.5],at:[-3.5,K.gy(-5,622)+1.75,622],fov:.72}),slow:{lens:.012,on:[-5.4,3.4,622.8]}});
shot('ford',2,{look:gold(-2.45,.17),dirt:[[.35,.4,.1,.2],.5,.8],trucks:()=>[{path:go(-26.8,143.8,2.1,15),spin:4}],each:(K,s)=>{K.once('a',-.05,s,()=>K.splash(K.car(0),1));},
  cam:(K,T,s)=>{const f=dir(2.1),e=[-26.8+f[0]*15+3.1,143.8+f[1]*15+1.4];return {eye:[e[0],-3.55+1.0,e[1]],at:[-26.8+f[0]*2,-3.55+3.4,143.8+f[1]*2],fov:.80};},slow:{n:28,shutter:.6,lens:.012,near:1.8}});
shot('hole',2,{spray:[.52,.34,.21],look:gold(PI-.10,.13),dirt:[[.6,.7,.3,.2],.9,.9],trucks:()=>[{path:go(-172,556,0,slow(15,8,.4)),air:[{a:-.55,b:0,g:12}],spin:14}],each:(K,s)=>{K.once('a',.01,s,()=>K.splash(K.car(0),1.35));},
  cam:(K,T,s)=>({eye:[-153.5,.78+.42,558.6],at:[-172,.78+2.3,556],fov:.74}),slow:{n:28,shutter:.7,lens:.02,near:1.8}});
shot('gumbo',2,{look:day(-2.6,.30),dirt:[[.7,.8,.8,0],.8,.8],pre:9,trucks:()=>[{path:s=>{const u=s+10,r=4+1.3*u,a=.75*u+.012*u*u;return [-345+r*cos(a),636+r*sin(a)*.8];},spin:10}],
  cam:(K,T,s)=>({eye:[-345,44,638],fwd:[0,-1,0],up:[.35,0,-.94],fov:.80,free:true}),slow:{lens:0}});
shot('mirror',2,{look:day(-2.2,.36,{cloud:.5}),trucks:()=>[{path:go(-500,-372,-.35,22),spin:3}],cam:(K,T,s)=>({eye:[-560,1.36+1.5,-455],at:[-560+100*cos(-1.17),1.36+15,-455-100*sin(-1.17)],fov:.80}),slow:{lens:.02,on:0}});
shot('snow',2,{look:gold(-2.3,.20,{sunCol:[8.6,5.2,2.6],cloud:.2}),dirt:[[.6,.7,.4,0],.8,.2],trucks:()=>[{path:s=>[2996+cos(-.4)*17*s,6760-sin(-.4)*17*s+1.2*sin(s*1.6)],slip:.30,spin:12}],cam:K.track((T,s)=>[9.5-1.5*s,-5.2,.35],[0,0,.25],.70,{}),slow:{shutter:.6,lens:.015}});
shot('mist',2,{look:lk('mist',1.2,.3),dirt:[[.5,.6,.2,.1],.8,.8],trucks:()=>[{path:go(101,62,-.18,3.2),spin:4}],cam:(K,T,s)=>({eye:[131.5,K.gy(131,61)+1.3,60.5],at:[112,K.gy(112,62)+1.9,61.5],fov:.62}),slow:{lens:.03,on:0,near:2}});
K.WORDS={name:'HOLLOW CREEK - first pictures',start:0,end:at,silences:[]};
K.SHOTS=L;return JSON.stringify(L.map(S=>[S.id,S.a,S.b]));
})()
