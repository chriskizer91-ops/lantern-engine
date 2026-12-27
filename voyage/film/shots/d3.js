// The great fall, tight: turquoise glass and silver spray. Kore sweeps along the falling water, leaning into it, and draws her hand through; a wing of drops stands behind her as she goes past the lens
const EV=require('../lib/evening.js');
module.exports={mood:EV.silver(246,7.0,{mistY:84,mistH:5,mistB:1/420,mistL:1.1}),film:{treeMul:1.6},near:.2,shutter:1/160,cast:{kore:'kore_glide'},scripts:['lib/shade.js','lib/flypath.js','lib/flecks.js'],
code:EV.sunbox({c:[10596,97,22684],h:[30,19,24],k:.42,soft:3,tint:[.40,.90,1.0],hard:1.7,piv:1.15,shafts:[.16,1.25],foam:1,her:.9})+EV.leaves({k:.12,p:3,c:[1.35,1.65,1.45],from:4})+require('../lib/airfx.js')({rays:{c:[.24,.32,.29],k:7,far:200,wide:.3,base:.2,full:26}}),
setup:function(){SHADE.on('kore',{drop:false,fill:[1.3,1.05,1.25],rim:1.1,rimP:3.8,rimC:[1.5,1.15,.80],thru:.9,thruC:[1.6,.34,.26]})},
page(X,{A}){const w=A.waterY(10615,22692);
 // the front of the falling water at (x, height), from the game's own description of this fall
 const c=(A.use?.('water')?.drops||[]).find(d=>Math.abs(d.x-10600)<1&&Math.abs(d.z-22677)<2),B=A.landBend;
 const inv=(U,V)=>{let x=U,z=V;for(let j=0;j<6;j++){const a=U-B[0](x,z);z=V-B[1](x,z);x=a}return [x,z]},brow=v=>-1.41+1.93*Math.sin(.078*v+c.phase)+.51*Math.sin(.31*v+.7*c.phase)+.183*Math.sin(.75*v);
 const tab=[];if(c&&B)for(let v=-c.width;v<=c.width;v+=.5){const t=Math.sqrt((c.top-(w+4.8))/c.H),a=inv(c.x-v,c.z+brow(v)),b=inv(c.x-v,c.z+brow(v)+c.jet*(.91+.127*Math.sin(v*.96+c.phase)+.053*Math.cos(v*3.2)));tab.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t])}
 tab.sort((a,b)=>a[0]-b[0]);const front=x=>{if(!tab.length)return 22681.2;let i=tab.findIndex(q=>q[0]>x);if(i<1)i=1;const p=tab[i-1],q=tab[i];return p[1]+(q[1]-p[1])*Math.max(0,Math.min(1,(x-p[0])/(q[0]-p[0])))};
 // the outermost line of the water, smoothed: she flies just outside it, the loose strands reach her hand
 const skin=x=>{let m=-1e9;for(let i=-4;i<=4;i++)m=Math.max(m,front(x+i*.5));return m},soft=x=>{let q=0;for(let i=-6;i<=6;i++)q+=skin(x+i*.8);return q/13};
 const V=13.5,X0=10590,Z=s=>soft(X0+V*(s-.8))+1.0+.75*EASE(.55,1.0,s)+2.2*EASE(1.75,3.2,s)**1.5;
 const P=FLYPATH({x:X0,z:Z(.8),at:.8,az:s=>90+Math.atan2(Z(s+.03)-Z(s-.03),.06*V)*180/Math.PI,v:V,y:s=>w+4.5+1.5*(1-EASE(-.3,1.1,s))+1.6*EASE(1.6,3.1,s)});X.P=P;X.front=front;
 X.cast=s=>({kore:P.cast(s,(1.62+.76*s)*30)});
 // how deep her left fingertips are in the water, and the drops they throw
 const wet=s=>{const q=P.at(s,[-.84,-.2,.3]);return Math.max(0,Math.min(1,(front(q[0])+2.3-q[2])/1.6))};
 FLECKS.add('hand',{n:7000,shape:'dot',color:[1.5,1.75,1.75],glow:[.30,.38,.38],vary:.45,place:(i,s,R,o)=>{const e=-.25+3.0*(i+R(i))/7000,t=s-e,big=R(i,1)<.22,life=big?.9+.6*R(i,2):.30+.55*R(i,2);if(t<=0||t>life)return;const a=wet(e);if(R(i,3)>.15+.95*a)return;
   const p=P(e),k=(1-Math.exp(-t*2.2))/2.2,out=big?1.2+3.6*R(i,4):.5+3.4*R(i,4)*R(i,5),up=big?.6+3.4*R(i,6):-.4+2.6*R(i,6),f=big?2.5+5*R(i,7):4+9*R(i,7)*R(i,8),q=P.at(e,[-.84+.25*R(i,9)+out*k,-.2+.25*(R(i,10)-.5)+up*t-4.9*t*t,.3+f*k-.2*R(i,11)],p);if(q[1]<w)return;
   o.x=q[0];o.y=q[1];o.z=q[2];o.size=(big?.005+.011*R(i,12)*R(i,14):.0025+.005*R(i,12))*Math.min(1,t*25)*Math.min(1,(life-t)*6);const d=Math.exp(-t*2.2);o.vel=[p.r[0]*out*d+p.f[0]*f*d,up-9.8*t,p.r[2]*out*d+p.f[2]*f*d]}});
 const dust=A.scene.getObjectByName('Falls · spindrift');X.before=s=>{FLECKS.at(s);if(dust)dust.visible=false};          // the game's cloud of spindrift hangs before the lens and turns her grey
 // the camera slides along the pool, slower than she is: she comes at us, goes by at arm's length and pulls ahead
 const K=[[-.4,10593.0],[.4,10595.1],[1.1,10597.6],[1.8,10602.2],[2.9,10613.6]];
 X.cam=s=>{const x=SMO(K,s,.5)[0],z=soft(x)*.5+soft(x-4)*.25+soft(x+4)*.25+5.6-.5*EASE(.6,2.0,s),y=w+3.35+.5*EASE(.8,2.4,s),l=P.at(s,[.1,.25+.35*(1-EASE(0,1,s)),.55*EASE(.2,1.6,s)+.4]);return {x,y,z,look:l,fov:32+4*EASE(.7,1.9,s)-3*EASE(2.0,2.9,s),roll:-.06+.12*EASE(.8,2.2,s)}};
 FLECKS.eye=X.cam;FLECKS.shut=1/160/2.2;
}};
