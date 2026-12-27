// the hush: the fen at the edge of night, silver-blue mist on still water, the ship gliding low without a sound past mossy trees, her crystals doubled in the water
const {moods}=require('../lib/look.js'),d=moods.after,MR=require('../lib/landmirror.js');
module.exports={mood:{...d,az:247,el:3.4,mood:{...d.mood,sunC:[.92,.96,1.12],shadeC:[.17,.225,.40],hazeWarm:[.37,.45,.66],midWarm:[.115,.175,.36],midCool:[.050,.085,.180],zen:[.010,.026,.085],hazeCool:[.10,.155,.29],cloudWarm:[.30,.355,.54],cloudCool:[.10,.14,.26],cloudShade:[.036,.050,.105],glow:[.60,.55,.56],cirrus:[.26,.27,.34],seaShade:[.24,.32,.50],seaSun:[.86,.86,.92],
  hazeB:1/14000,mistB:1/190,mistH:4.5,mistY:2,mistL:.92,clouds:.1,sat:1.12,contrast:1.26}},ship:true,near:.6,film:{treeMul:2},
 code:require('../lib/shipshade.js')({fill:.34,sail:.8,thru:.5,lamp:2.6,halo:.42,haloR:1.7})+require('../lib/landfx.js')({tight:6,veil:1,dim:.79,water:{y:'mirSet.y',even:.42,k:.75,rough:.035,guess:220,min:.45,shadeC:[.17,.225,.40],sunC:[.92,.96,1.12]}})+MR.code,scripts:['lib/landmirror.js'],setup:()=>{MIRROR.on(AETHER.waterY(18900,26000),{amount:.95,ripple:.010,gain:1.1})},page(X,{A}){
 const w=A.waterY(18900,26000),D=Math.PI/180,y0=A.groundY(19060,25980);
 X.seat=s=>({x:18938+1.0*s,z:26053-9.5*s,y:w+8.6+.22*Math.sin(s*1.1),yaw:Math.PI-.10,roll:.018*Math.sin(s*.9+.4),pitch:.008*Math.sin(s*1.1),rudder:.05,wheel:s*.1,furnace:2});
 X.cam=s=>({x:19061-1.1*s,z:25983-1.3*s,y:y0+3.9+.16*s,yaw:(106.6-.5*s)*D,pitch:.030+.002*s,fov:27-.5*s});
 // berry vines and leaf sprays near the lens would be half see-through, as a net of dots: each spray is whole or absent instead, decided once for the middle of the shot, so nothing pops
 const q=A.camera.position.clone().set(...(c=>[c.x,c.y,c.z])(X.cam(1.26)));
 X.before=()=>{for(const m of A.scene.children){const f=m.isInstancedMesh&&m.visible&&m.count&&m.geometry.attributes.tipFade;if(!f||m.userData.whole===f.version)continue;const M=m.instanceMatrix.array,P=m.position,F0=m.material.uniforms.pixelFocus.value;
  const at=i=>{const o=16*i,x=M[o+12]+P.x,y=M[o+13]+P.y,z=M[o+14]+P.z;return [Math.hypot(M[o],M[o+1],M[o+2])*F0,Math.hypot(x-q.x,y-q.y,z-q.z),Math.hypot(M[o+12],M[o+13],M[o+14])]};
  let k=m.userData.coef;if(!k){let e=[0,0];for(let i=0;i<m.count;i++)if(f.array[i]>40&&f.array[i]<215){const a=f.array[i]/255;let t=.5;for(let j=0;j<20;j++)t-=(t*t*(3-2*t)-a)/Math.max(.2,6*t*(1-t));const [s,,d]=at(i);e[0]+=(1.14+1.85*t)*d/s;e[1]++}k=e[1]?[.022,.0165,.0115].sort((a,b)=>Math.abs(a-e[0]/e[1])-Math.abs(b-e[0]/e[1]))[0]:0;if(k)m.userData.coef=k}
  if(k)for(let i=0;i<m.count;i++){const [s,d]=at(i);f.array[i]=s*k/d>2.06?255:0}f.needsUpdate=true;m.userData.whole=f.version}}}};
