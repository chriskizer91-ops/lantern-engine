// The observatory altar in the Frostcrown peaks: through a dark arch into the broken dome, the ice altar alight, up to the ribs, the stars and a huge moon
const W=require('../lib/woodlight.js'),B=require('../lib/bigmoon.js');
const mood={sunC:[.62,.82,1.25],shadeC:[.030,.043,.095],gain:.86,zen:[.004,.005,.022],midCool:[.013,.014,.050],midWarm:[.022,.023,.072],hazeCool:[.018,.030,.076],hazeWarm:[.040,.058,.125],hazeB:1/26000,mistB:0,
 glow:[.03,.04,.07],cloudCool:[.014,.016,.046],cloudWarm:[.100,.104,.205],cloudShade:[.003,.006,.018],cirrus:[.014,.020,.042],clouds:.3,sat:1.0,contrast:1.34,stars:1};
module.exports={mood:{az:283,el:35,mood},near:.12,shutter:1/96,film:{age:'altars'},
 code:W({near:{c:[.13,.16,.26],a:3.0,b:7.5},focus:{p:[34420.5,2361,7380],c:[.36,.40,.50],r:7.5},lamps:[{p:[34422.4,2359.75,7381.2],c:[.95,.33,.075],r:3.8,air:.012},{p:[34419.6,2361.6,7377.2],c:[.030,.30,.38],r:3.4,air:.007},{p:[34419.6,2361.6,7382.8],c:[.030,.30,.38],r:3.4,air:.007},{p:[34419.0,2363.8,7380],c:[.05,.12,.30],r:3.0,air:.006}],
  mist:{k:.016,h:1.3,y:2358,c:[.045,.062,.135],size:60}})+B({r:.098,L:2.3,halo:[.12,.16,.32]}),
 page(X,{A,F}){const T=THREE,e=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
  // drifting ice glitter
  {const N=1500,c=document.createElement('canvas');c.width=c.height=32;const g=c.getContext('2d'),h=g.createRadialGradient(16,16,0,16,16,16);h.addColorStop(0,'rgba(255,255,255,1)');h.addColorStop(.35,'rgba(255,255,255,.75)');h.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=h;g.fillRect(0,0,32,32);
   const R=i=>{const v=Math.sin(i*127.1+11.7)*43758.5453;return v-Math.floor(v)},G=new T.BufferGeometry(),P=new Float32Array(N*3),S=[];for(let i=0;i<N;i++)S.push([R(i)*18,R(i+.31)*9,R(i+.57)*18,R(i+.83)]);G.setAttribute('position',new T.BufferAttribute(P,3));
   const m=new T.PointsMaterial({size:.034,map:new T.CanvasTexture(c),transparent:true,blending:T.AdditiveBlending,depthWrite:false,color:0x9fb8e8,opacity:.5,fog:false}),p=new T.Points(G,m);p.frustumCulled=false;p.position.set(34414,2358.2,7374);A.scene.add(p);
   X.before=s=>{for(let i=0;i<N;i++){const q=S[i],w=.6+.8*q[3];P[i*3]=((q[0]+s*.55*w+.25*Math.sin(s*1.1+q[3]*40))%18+18)%18;P[i*3+1]=((q[1]-s*.42*w)%9+9)%9;P[i*3+2]=((q[2]+s*.25*w+.2*Math.cos(s*.9+q[3]*70))%18+18)%18}G.attributes.position.needsUpdate=true}}
  X.cam=s=>{const u=s/2.53,k=u*.86+.14*e(0,1,u),v=e(.18,1,u);return {x:34433.35-4.95*k,y:2360.32-.62*k,z:7387.16-2.76*k,look:[34420,2362.2+2.6*v,7380+.35*v],fov:56,roll:-.012*(1-u)}}}};
