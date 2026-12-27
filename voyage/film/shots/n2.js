// Wickhollow's square by night (Coven of the Moon Faire, zone 1): low between two lantern posts toward the glowing moonwell, the chapel behind it, the moon on its spire
require('../lib/coven-run.js')('n2',{zone:'zone-1',at:[0,0],
 async setup(C,X){
  // the smithy's fire was one flat orange board: now embers below, dark above
  __w3d.P.scene.traverse(o=>{if(!o.isMesh||o.name!=='glass'||!o.geometry.attributes.color)return;o.updateMatrixWorld(true);const g=o.geometry,p=g.attributes.position,c=g.attributes.color,v=[0,1,2].map(()=>new THREE.Vector3()),at=new THREE.Vector3(14.84,1.41,-7.6),I=[];let lo=1e9,hi=-1e9;for(let i=0;i+2<p.count;i+=3){v.forEach((q,k)=>q.fromBufferAttribute(p,i+k).applyMatrix4(o.matrixWorld));const a=v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])).length()/2;if(a>.3&&v[0].distanceTo(at)<3)v.forEach((q,k)=>{I.push([i+k,q.y]);lo=Math.min(lo,q.y);hi=Math.max(hi,q.y)})}
   for(const [i,y] of I){const h=(y-lo)/(hi-lo);c.setXYZ(i,.27*(1-h)+.006*h,.068*(1-h)+.001*h,.010*(1-h)+.0005*h)}if(I.length){c.needsUpdate=true;X.fire=[I.length,lo,hi]}});
  // the flower beds' walls are drawn from both sides: the right one had no end
  __w3d.P.scene.traverse(o=>{if(o.isMesh&&o.name==='dry'){o.material.side=THREE.DoubleSide;o.material.needsUpdate=true}});
  C.hide(/^(p_.*|jester.*|fair|fair-glow|torso|arm|matte|skin|tulle|skirt|boot|hand.*|face|wire|lens|felt|oakLeaves)$/)},
 page(X,{C}){const U=C.U,q=C.post.uniforms,D=Math.PI/180,V=(az,el)=>[Math.sin(az*D)*Math.cos(el*D),Math.sin(el*D),-Math.cos(az*D)*Math.cos(el*D)];
  X.moon=(az,el,r,laz=az+58,lel=40)=>{U.uMoonP.value.set(...V(az,el));U.uMoonD.value.set(...V(laz,lel));U.uMoonR.value=r;if(C.focus)C.shadow(...C.focus)};
  C.focus=[0,2,-2,52];U.uWY.value=-1e4;
  X.look=()=>{U.uZen.value.set(.003,.006,.020);U.uMid.value.set(.010,.014,.048);U.uHor.value.set(.030,.034,.092);U.uHalo.value.set(.13,.16,.36);U.uSkyC.value.set(.034,.046,.100);U.uGndC.value.set(.016,.013,.022);U.uMoonC.value.set(.40,.52,.86);U.uMoonL.value=1.18;U.uCloud.value=.75;U.uWet.value=4;U.uWin.value=3.4;
   q.uFogA.value.set(.010,.014,.034);q.uFogM.value.set(.07,.09,.19);q.uAir.value=.022;q.uAirR.value=1.1;q.uFogK.value=.022;q.uFogH.value=.8;q.uFogB.value=.0030;q.uHazeTop.value=9;q.uExpo.value=1.12;q.uCon.value=1.15;q.uSat.value=1.08};
  X.look();X.moon(7.5,27,.095,140,42);C.extraLamps=[[.9,.80],[1.3,.62],[1.7,.46],[2.15,.32],[2.7,.20]].map(([y,k])=>({p:[.36,y,-2.7],c:[.34,.70,1].map(v=>v*Math.sqrt(k)),s:3,r2:150}));
  // in between the two lantern posts and straight on to the moonwell; the moon hangs on the chapel's spire
  X.before=()=>C.hide(/^(p_.*|jester.*)$/);X.lampEye=s=>[.4,1,6.6];X.cam=s=>{const u=s/2.53,k=.80*u+.20*u*u*(3-2*u);return {x:.44-.12*k,y:.54+.52*k*k*(1.5-.5*k)+.012*Math.sin(s*2.6),z:10.3-5.7*k,look:[.30,4.55+.5*k,-14],fov:50,roll:.012*(1-u)-.004}}}});
