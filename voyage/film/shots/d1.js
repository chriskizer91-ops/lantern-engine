// Kore low over the wood in the last gold: the camera chases her just above the crowns, the wood falls away, she banks into the burning horizon
const EV=require('../lib/evening.js'),VL=require('../lib/veil.js');
// the light through the leaves ends at 600 to 1800 m: farther land is bare shore, not wood, and glowed lime yellow
module.exports={mood:EV.gold(248,5.0,{hazeB:1/34000,mistB:1/9500,seaShade:[.10,.27,.40],seaSun:[.95,.80,.46],mistH:120,mistY:380}),film:{treeMul:1.8},near:.25,shutter:1/90,cast:{kore:'kore_glide'},scripts:['lib/shade.js','lib/flypath.js','lib/treetop.js','lib/veil.js'],code:EV.green(.85,7)+EV.leaves({k:.9,p:2.5,c:[2.3,1.45,.30],from:5}).replace('*smoothstep(5.0,10.0,far)','*smoothstep(5.0,10.0,far)*(1.-smoothstep(600.,1800.,far))')+VL.air({base:.07,full:60},require('../lib/airfx.js')({rays:{c:[.50,.30,.09],k:12,far:900,base:.07,full:60}}))+VL.code({lit:true,air:true}),
setup:function(){SHADE.on('kore',{fill:[.95,1.0,1.35],rim:1.25,rimP:3.4,rimC:[1.4,.86,.36],thru:.6,thruC:[1.5,.34,.24]});VEIL.on('kore')},
page(X,{A}){
 const az=s=>264-24*EASE(-.3,1.5,s)+9*EASE(1.6,3.4,s);let Y=()=>0;const P=FLYPATH({x:10672,z:24413,az,v:26,y:(s,x,z)=>Y(s)});
 const g=[];for(let i=0;i<=90;i++){const p=P(-1+i*.05);let q=0;for(let a=-2;a<=2;a++)for(let b=-1;b<=1;b++)q+=A.groundY(p.x+p.f[0]*a*7+p.r[0]*b*6,p.z+p.f[2]*a*7+p.r[2]*b*6)/15;g.push(q)}
 const G=s=>{const f=Math.max(0,Math.min(89.99,(s+1)/.05)),i=Math.floor(f);return g[i]+(g[i+1]-g[i])*(f-i)},UP=window.D1UP??26.8;Y=s=>Math.max(G(s)+UP-1.6*EASE(-.4,.9,s),G(1.5)+UP-1.6-2.2*EASE(1.2,3.2,s));X.P=P;
 X.cast=s=>({kore:P.cast(s,(s+1.4)*30)});
 const K=[[0,1.45,.30,-3.2,.1,.08,1.5,50],[1,1.15,.45,-3.1,.05,.10,1.7,50],[2.6,-2.1,.42,-2.35,-.1,.10,1.2,46]];
 X.cam=s=>{const k=SMO(K,s,.6);return P.cam(s,[k[0],k[1],k[2]],[k[3],k[4],k[5]],k[6],.15*(EASE(-.3,.8,s)-1.6*EASE(1.4,2.7,s)))};
}};
