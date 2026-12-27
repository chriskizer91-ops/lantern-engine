// Bogmire on its stilts under a huge moon (Coven of the Moon Faire, zone 1): a low glide over the black water toward the gap between the houses,
// the moon and its road of light straight ahead; Kore crosses the middle of the moon at s=2.53
require('../lib/coven-run.js')('n1',{zone:'zone-1',at:[1346.7,2246.7],cast:{kore:process.env.KORE||'kore_dive'},
 async setup(C,X){const p=__land.mapData().places.find(p=>p.name==='Bogmire');X.P=p;X.cx=(p.x0+p.x1)/2;X.cz=(p.z0+p.z1)/2;X.oy=__land.height(X.cx,X.cz);
  // the post under the lantern before the moon ended 3 cm too low: its top ring goes up into the plate
  {const v=new THREE.Vector3(),lx=X.cx-2,lz=X.cz+16.4;__w3d.P.scene.traverse(o=>{if(!o.isMesh||o.name!=='dry')return;o.updateMatrixWorld(true);const p=o.geometry.attributes.position,I=[];let t=-1e9;for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);if(Math.hypot(v.x-lx,v.z-lz)<.16){I.push([i,v.y]);t=Math.max(t,v.y)}}for(const [i,y] of I)if(y>t-.02)p.setY(i,p.getY(i)+.06);if(I.length)p.needsUpdate=true})}
  let wy=null;__w3d.P.scene.traverse(o=>{if(o.name==='water'&&o.isMesh){o.updateMatrixWorld(true);o.geometry.computeBoundingBox();const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);if(b.min.x<X.cx&&b.max.x>X.cx&&b.min.z<X.cz&&b.max.z>X.cz)wy=b.max.y}});X.wy=wy;C.U.uWY.value=wy;
  C.hide(/^(fair|fair-glow|torso|arm|matte|skin|tulle|skirt|boot|hand.*|face|wire|lens|felt)$/)},
 page(X,{C}){const U=C.U,q=C.post.uniforms,W=X.wy,D=Math.PI/180,V=(az,el)=>[Math.sin(az*D)*Math.cos(el*D),Math.sin(el*D),-Math.cos(az*D)*Math.cos(el*D)];
  X.V=V;X.moon=(az,el,r,laz=az+126,lel=31)=>{X.md=V(az,el);U.uMoonP.value.set(...X.md);U.uMoonD.value.set(...V(laz,lel));U.uMoonR.value=r;if(C.focus)C.shadow(...C.focus)};
  C.focus=[X.cx,X.oy+2,X.cz+6,58];
  X.look=(o={})=>{U.uZen.value.set(.003,.006,.020);U.uMid.value.set(.008,.013,.044);U.uHor.value.set(.036,.026,.080);U.uHalo.value.set(.13,.17,.36);U.uSkyC.value.set(.024,.032,.074);U.uGndC.value.set(.012,.012,.024);U.uMoonC.value.set(.34,.44,.74);U.uDeep.value.set(.002,.010,.014);U.uMoonL.value=1.12;U.uCloud.value=.75;
   q.uFogA.value.set(.010,.013,.033);q.uFogM.value.set(.082,.084,.20);q.uAir.value=.034;q.uAirR.value=1.5;q.uFogK.value=.020;q.uFogH.value=1.0;q.uFogB.value=.0018;q.uHazeTop.value=11;q.uExpo.value=1.12;q.uCon.value=1.16;q.uSat.value=1.10;U.uWin.value=3.6};
  X.look();X.moon(0,14.2,.112);
  const e=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
  X.lampEye=s=>[1346,W+1.2,2277];X.cam=s=>{const u=s/5.05,k=u+.10*(Math.sin(Math.PI*2*(u-.25))+1)/(2*Math.PI);return {x:1346.6-1.5*u+.10*Math.sin(s*.9),y:W+.95+.45*e(0,5,s)+.02*Math.sin(s*1.3+1),z:2281.4-8.2*k,look:[1345.0,W+2.9+1.45*u,2250],fov:37,roll:.010*Math.sin(s*.8+.4)}};
  // she comes out from behind the left roof (three times as far and as large, so that the houses hide her), crosses the moon arms first, and is gone to the right; the last level part of her dive, slowed to a drift, leaned so that we see her from below
  const K=X.people.kore;if(K){X.ko={DD:13,far:3.0,v:2.8,yaw:52*D,tilt:-48*D,s0:2.53,up:.22,f:[119,8.6]};const T=THREE,Q=new T.Quaternion(),qy=new T.Quaternion(),ax=new T.Vector3(1,0,0),ay=new T.Vector3(0,1,0),mv=new T.Vector3();
   const step=s=>Math.max(0,Math.min(K.path.length-2,X.ko.f[0]+Math.max(0,s)*X.ko.f[1]));
   X.ready=async s=>{await K.ready(step(s))};
   X.before=s=>{C.hide(/^(p_.*|jester.*)$/);const f=step(s);K.set(f);const o=X.ko,c=X.cam(s),d=X.md,G=o.far,r=[-d[2],0,d[0]],rl=Math.hypot(r[0],r[2]),t=s-o.s0,x=o.v*(t+.06*Math.sin(t*2)),y=o.up*x*.35-.035*x*x*.25+.12*Math.sin(s*2.1)+.02;
    const P=[c.x+(d[0]*o.DD+r[0]/rl*x)*G,c.y+(d[1]*o.DD+y)*G,c.z+(d[2]*o.DD+r[2]/rl*x)*G];Q.setFromAxisAngle(ax,o.tilt).multiply(qy.setFromAxisAngle(ay,o.yaw));mv.set(...K.mid(f)).applyQuaternion(Q).multiplyScalar(G);K.g.scale.setScalar(G);K.g.quaternion.copy(Q);K.g.position.set(P[0]-mv.x,P[1]-mv.y,P[2]-mv.z);K.g.updateMatrixWorld(true)}}}});
