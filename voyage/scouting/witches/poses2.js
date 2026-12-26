await p.evaluate(()=>{const S=STAGE,T=S.T,P=S.P,TH=S.THREE;
 const grip=[0.55,0.72,0.78,0.80,0.80,0];
 // a hand round an upright rope: fingers forward, palm in, thumb up
 for(const k of ['onRail','stepUp']){P[k].fL=grip;P[k].aL={f:[-0.35,0.05,0.93],n:[-0.93,0.0,-0.35]};}
 P.onRail.hL=[0.36,1.52,0.10];P.stepUp.hL=[0.34,1.66,0.46];
 S.sun=(x,y,z,k=3.2)=>{S.skyU.sun.value.set(x,y,z).normalize();S.key.intensity=k;};
 S.film=(on=true)=>{for(const n in T)for(const g of [T[n].root,T[n].fx])if(g)g.traverse(o=>{for(const m of [].concat(o.material||[])){if(!m.color||!m.emissive)continue;const u=m.userData;if(u.e0==null){u.e0=m.emissiveIntensity;u.c0=m.color.clone();}const soft=u.e0>0.05&&u.e0<0.5;m.emissiveIntensity=on&&soft?u.e0*0.3:u.e0;m.color.copy(u.c0);if(on&&soft)m.color.multiplyScalar(1.30);if(m.alphaTest>0&&!m.alphaToCoverage){m.alphaToCoverage=true;m.needsUpdate=true;}}});};
 // the rope is hung through her left hand
 const rope=S.ship.children.find(c=>c.geometry.type==='CylinderGeometry'&&c.geometry.parameters.height===4);S.rope=(k)=>{const D=T[k].D,h=D.SK.handL,p=h.getWorldPosition(new TH.Vector3()),q=D.root.getWorldQuaternion(new TH.Quaternion()),a=D.P.aL,f=new TH.Vector3(...a.f).normalize().applyQuaternion(q),n=new TH.Vector3(...a.n).normalize().applyQuaternion(q);p.addScaledVector(f,0.078).addScaledVector(n,0.030);rope.rotation.set(0,0,0);rope.position.set(p.x,p.y+0.6,p.z);};
 // the game's own flying pose, on the fixed clock
 S.fly=(k,n=60,air={glide:true,vy:-1,speed:9,dash:false,dive:false})=>{const w=T[k];w.D.on=false;if(k==='io'){w.model.direct.hang=null;w.model.direct.floor=null;}else w.coven.FLOORK.y=-99;let t=0;for(let i=0;i<n;i++){t+=1/30;S.animateWitch(w,1/30,0,true,t,air);}};
 S.unfly=(k)=>{const w=T[k];w.tilt.rotation.set(0,0,0);w.tilt.position.y=1;w.air=false;w.fly=0;w.pitch=0;if(k==='kore')w.coven.wind.set(0,0,0);};
});return 'ok';
