await p.evaluate(()=>{const S=STAGE,T=S.T,P=S.P,TH=S.THREE;
 const op=[0.04,0.03,0.02,0.05,0.09,0.95],soft=[0.14,0.12,0.17,0.22,0.28,0.55],relax=[0.32,0.30,0.36,0.42,0.48,0.12],grip=[0.6,0.8,0.86,0.88,0.88,0];
 // standing on the rail, one hand on the rope
 P.onRail={hip:[0.01,-0.02,0.0],hipR:[0.12,0.02,0.03],sp:[-0.08,-0.05,-0.03],hd:[0.30,0.02,0.05],hL:[0.40,1.50,0.02],eL:[0.6,-0.8,-0.5],fL:grip,aL:{f:[0.25,0.55,0.8],n:[0.9,0.1,-0.4]},hR:[-0.36,1.00,-0.10],eR:[-0.4,-0.2,-1],fR:soft,ftR:[-0.01,0,0.03,-0.18,0.0],ftL:[0.02,0.0,-0.05,0.30,0.0],knR:[-0.15,0,1],knL:[0.25,0,1]};
 // stepping up: right foot on the rail, left foot leaving the deck
 P.stepUp={hip:[0.02,0.26,0.20],hipR:[0.10,0.22,0.0],sp:[-0.12,0.22,0.0],hd:[0.10,-0.30,0.0],hL:[0.42,1.62,0.42],eL:[0.7,-0.8,-0.4],fL:grip,aL:{f:[0.2,0.6,0.7],n:[0.9,0.1,-0.4]},hR:[-0.24,1.22,0.44],eR:[-0.8,-0.3,-0.5],fR:relax,aR:{f:[0.2,-0.5,0.8],n:[0,-0.8,-0.5]},ftR:[-0.03,0.98,0.40,-0.15,0.0],ftL:[0.02,0.17,-0.16,0.10,0.75],knR:[-0.45,0.4,1],knL:[0.1,0,1]};
 // falling backwards off the ship, arms wide, looking at the sky (the whole body is tipped by the root)
 P.leapBack={hip:[0,0,0],hipR:[0,-0.10,0],sp:[0.06,-0.34,0.05],hd:[0.10,-0.42,0.06],sh:[0.10,0.12],hR:[-0.56,1.36,-0.10],hL:[0.55,1.44,-0.06],eR:[-0.2,-0.7,-0.6],eL:[0.2,-0.7,-0.6],fR:op,fL:op,aR:{f:[-0.9,0.25,-0.15],n:[0.0,0.35,0.95]},aL:{f:[0.9,0.35,-0.1],n:[0.0,0.35,0.95]},ftR:[-0.02,0.30,0.22,-0.10,0.55,0,0.9],ftL:[0.02,0.06,-0.10,0.12,0.75,0,0.9],knR:[-0.25,0.2,1],knL:[0.12,0,1],eyes:0.0};
 // head first, arms swept back along her body
 P.dive={hipR:[0,-0.04,0],sp:[0,-0.14,0],hd:[0,-0.62,0],sh:[0.02,0.02],hR:[-0.30,0.90,-0.20],hL:[0.30,0.92,-0.22],eR:[-0.6,-0.1,-0.8],eL:[0.6,-0.1,-0.8],fR:[0.1,0.06,0.06,0.08,0.1,0.2],fL:[0.1,0.06,0.06,0.08,0.1,0.2],aR:{f:[-0.18,-0.95,-0.25],n:[0.75,0.0,0.65]},aL:{f:[0.18,-0.95,-0.25],n:[-0.75,0.0,0.65]},ftR:[0.03,0.05,-0.08,-0.05,0.95,0,0.95],ftL:[-0.02,-0.01,-0.03,0.05,0.95,0,0.95],knR:[-0.05,0,1],knL:[0.05,0,1]};
 // arms open, levelling out, a bank to her left
 P.level={hipR:[0,-0.10,0],sp:[0.05,-0.30,0.10],hd:[0.25,-0.66,0.10],sh:[0.16,0.10],hR:[-0.58,1.42,0.05],hL:[0.57,1.24,0.03],eR:[-0.2,-0.5,-0.9],eL:[0.2,-0.6,-0.9],fR:op,fL:op,aR:{f:[-0.92,0.28,-0.1],n:[0.1,-0.2,0.97]},aL:{f:[0.95,-0.05,-0.1],n:[0.0,-0.15,0.98]},ftR:[-0.03,0.22,-0.30,-0.10,0.5,0,1],ftL:[0.02,0.05,-0.12,0.12,0.5,0,1],knR:[-0.15,-0.1,1],knL:[0.12,-0.1,1]};
 // one toe finding the ground, cloth still in the air
 P.land={hip:[0,-0.02,0.02],hipR:[-0.10,0.06,0],sp:[0.10,0.10,0],hd:[-0.05,0.18,0],hR:[-0.50,1.12,0.10],hL:[0.50,1.18,0.06],eR:[-0.4,-0.4,-0.9],eL:[0.4,-0.4,-0.9],fR:op,fL:op,aR:{f:[-0.8,-0.2,0.35],n:[0,-1,0.1]},aL:{f:[0.8,-0.15,0.35],n:[0,-1,0.1]},ftR:[0,0.0,0.10,-0.08,0.72],ftL:[0.02,0.24,-0.18,0.10,0.9],knR:[-0.12,0,1],knL:[0.2,0,1]};
 // down on one knee, a hand to a flower, looking at something small
 P.crouch={hip:[0,-0.42,-0.02],hipR:[0.05,0.20,0],sp:[0.10,0.40,-0.04],hd:[0.18,0.14,0.10],hL:[0.13,0.58,0.33],eL:[1,-0.2,-0.4],fL:relax,aL:{f:[-0.5,-0.35,0.75],n:[0,-1,-0.2]},hR:[-0.13,0.36,0.40],eR:[-0.9,-0.1,-0.5],fR:[0.45,0.10,0.35,0.55,0.62,0.25],aR:{f:[0.02,-0.25,1],n:[0.75,-0.45,0]},ftR:[-0.03,0.05,-0.40,-0.10,1.15],ftL:[0.03,0,0.30,0.14,0],knR:[-0.18,0,1],knL:[0.25,0,1]};
 // place one witch: position, turn (yaw), tip (pitch, + forward), roll; the tip is about her waist
 S.put=(w,x,y,z,yaw=0,pitch=0,roll=0,piv=1.0)=>{const r=w.root,q=new TH.Quaternion().setFromEuler(new TH.Euler(pitch,yaw,roll,'YXZ')),c=new TH.Vector3(0,piv,0).applyQuaternion(q);r.quaternion.copy(q);r.position.set(x-c.x,y+piv-c.y,z-c.z);};
 S.only=(k)=>{for(const n in T){const on=!k||k===n;T[n].root.visible=on;if(T[n].fx)T[n].fx.visible=on;}};
 // run a pose until the cloth has settled in a steady wind (metres a second squared, world), the fixed 1/30 s clock
 S.hold=(k,pose,wind=[0,0,0],n=50,o={})=>{const D=T[k].D;D.wind=new TH.Vector3(...wind);D.floorY=o.floorY==null?-99:o.floorY;D.floor=o.floor==null?null:o.floor;D.lift=o.lift==null?null:o.lift;D.set(Object.assign({},pose,o.over||{}));if(o.reset!==false&&k==='kore')T.kore.coven.reset(),D.set(D.P);const t=performance.now();D.settle(n);return performance.now()-t;};
});return 'ok';
