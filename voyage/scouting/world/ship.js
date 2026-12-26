// stand-in airship, 30 m hull + sails, MeshStandardMaterial. evaluated inside the page after start
module.exports=`(()=>{
 const F=window.FILM,A=window.AETHER,T=window.THREE,g=new T.Group();
 const wood=new T.MeshStandardMaterial({color:0x7a4a26,roughness:.75}),dark=new T.MeshStandardMaterial({color:0x3a2415,roughness:.8}),cloth=new T.MeshStandardMaterial({color:0xe9dcc0,roughness:.95,side:T.DoubleSide}),gold=new T.MeshStandardMaterial({color:0xd9a441,roughness:.35,metalness:.7});
 const add=(geo,m,x,y,z,rx=0,ry=0,rz=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);g.add(o);return o};
 const hull=new T.BoxGeometry(8,5,30,8,4,24),P=hull.attributes.position;
 for(let i=0;i<P.count;i++){let x=P.getX(i),y=P.getY(i),z=P.getZ(i);const u=z/15,w=Math.sqrt(Math.max(0,1-Math.pow(Math.abs(u),2.6)*(u<0?1:.55)));const k=.45+.55*Math.sqrt((y+2.5)/5);P.setXYZ(i,x*w*k,y+1.6*u*u+(u>.6?1.2:0)*(y>0?1:0),z)}
 hull.computeVertexNormals();add(hull,wood,0,0,0);add(new T.BoxGeometry(6.6,.3,24),dark,0,2.7,0);
 add(new T.CylinderGeometry(.12,.25,10,8),wood,0,3.6,-18.5,-1.2);
 for(const [z,h] of [[-8,20],[0,24],[8,17]]){add(new T.CylinderGeometry(.22,.4,h,10),dark,0,2+h/2,z);
  for(let j=0;j<3;j++){const w=(13-j*2.6)*h/24,H=h*.25,s=new T.PlaneGeometry(w,H,10,6),Q=s.attributes.position;for(let i=0;i<Q.count;i++){const a=Q.getX(i)/w*2,b=Q.getY(i)/H*2;Q.setZ(i,-1.5*(1-a*a)*(1-b*b*.7))}s.computeVertexNormals();add(s,cloth,0,5+H*.55+j*h*.27,z-.5);add(new T.CylinderGeometry(.12,.12,w+.8,6),dark,0,5+H*1.08+j*h*.27,z-.4,0,0,Math.PI/2)}}
 for(const s of [-1,1])for(const z of [-9,-3,3,9])add(new T.SphereGeometry(.45,12,8),gold,s*3.9,3.4,z);
 g.traverse(o=>{if(o.isMesh)o.layers.enable(5)});g.name='airship';A.scene.add(g);
 const cam=new T.OrthographicCamera(-32,32,32,-32,1,400),rt=new T.WebGLRenderTarget(1024,1024,{depthTexture:new T.DepthTexture(1024,1024,T.UnsignedIntType)});cam.layers.set(5);
 F.ship={g,place(x,y,z,yaw,pitch=0,roll=0){g.position.set(x,y,z);g.rotation.set(pitch,yaw,roll,'YXZ');g.updateMatrixWorld(true)}};
 F.before=(A,m,t)=>{F.ship.move?.(t);const p=g.position;cam.position.copy(p).addScaledVector(A.sunDir,200);cam.lookAt(p);cam.updateMatrixWorld();cam.updateProjectionMatrix();
  const R=A.renderer,k=R.autoClear;R.autoClear=true;R.setRenderTarget(rt);R.render(A.scene,cam);R.setRenderTarget(null);R.autoClear=k;
  if(F.U.shipMap){F.U.shipMap.value=rt.depthTexture;F.U.shipMat.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse);F.U.shipOn.value=1}};
 return 'ship ok'
})()`;
