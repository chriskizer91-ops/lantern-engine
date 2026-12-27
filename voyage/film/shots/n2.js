// Wickhollow's square by night (Coven of the Moon Faire, zone 1): low between two lantern posts toward the glowing moonwell, the chapel behind it, the moon on its spire
require('../lib/coven-run.js')('n2',{zone:'zone-1',at:[0,0],
 async setup(C,X){
  // the smithy's open door was one flat orange board with a pale stick in it, the forge fire outside a flat yellow box. The door now looks into a room (worked out for every point of it from the
  // line of sight: thick wall, beam, back wall of stone with a shelf, floor, an anvil against the glow of a low hearth), the forge fire is a heap of coals. Nothing in either of them moves.
  __w3d.P.scene.traverse(o=>{if(!o.isMesh||o.name!=='glass')return;o.updateMatrixWorld(true);const p=o.geometry.attributes.position,v=new THREE.Vector3(),B=[[14.25,16.95,.05,2.55,-7.8,-7.5],[9.40,9.96,.68,.97,-10.82,-10.38]];let n=0;
   for(let i=0;i+2<p.count;i+=3)for(const b of B){let all=true;for(let k=0;k<3;k++){v.fromBufferAttribute(p,i+k).applyMatrix4(o.matrixWorld);all&&=v.x>b[0]&&v.x<b[1]&&v.y>b[2]&&v.y<b[3]&&v.z>b[4]&&v.z<b[5]}
    if(all){n++;for(let k=1;k<3;k++)p.setXYZ(i+k,p.getX(i),p.getY(i),p.getZ(i))}}
   if(n){p.needsUpdate=true;X.fire=(X.fire||0)+n}});
  if(X.fire!==22)throw 'n2: the smithy has changed: '+X.fire;
  const add=(g,vs,fs)=>{const m=new THREE.Mesh(g,new THREE.ShaderMaterial({vertexShader:vs,fragmentShader:NOISE+fs}));m.name='smithy';m.userData.noShadow=1;m.frustumCulled=false;__w3d.P.scene.add(m);return m},
   NOISE='float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float n1(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1.,0.)),f.x),mix(h1(i+vec2(0.,1.)),h1(i+vec2(1.,1.)),f.x),f.y);}\n';
  const door=new THREE.PlaneGeometry(2.6,2.4);door.translate(15.6,1.3,-7.588);
  add(door,'varying vec3 vW;void main(){vW=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',`varying vec3 vW;
   const vec3 A=vec3(14.3,.1,-7.588),B=vec3(16.9,2.5,-8.02);const float ZB=-10.2;const vec3 L=vec3(17.02,.50,-9.78);   // the opening, the wall's inner side; the back wall; the fire
   float slab(vec3 p,vec3 d,vec3 a,vec3 b,out vec3 n){vec3 u=(a-p)/d,v=(b-p)/d,lo=min(u,v),hi=max(u,v);float s=max(lo.x,max(lo.y,lo.z)),e=min(hi.x,min(hi.y,hi.z));n=s==lo.x?vec3(-sign(d.x),0.,0.):s==lo.y?vec3(0.,-sign(d.y),0.):vec3(0.,0.,-sign(d.z));return s<e&&s>0.?s:1e9;}
   vec3 lit(vec3 P,vec3 N){vec3 l=L-P;float r=length(l);l/=r;return vec3(1.,.27,.040)*(1.25*(max(dot(N,l),0.)*.8+.2)/(.50+r*r)+.022);}
   float blocks(vec2 p,vec2 s){p.x+=.5*s.x*mod(floor(p.y/s.y),2.);vec2 c=floor(p/s),f=abs(fract(p/s)-.5)*s;float m=smoothstep(.028,.004,min(.5*s.x-f.x,.5*s.y-f.y));return (.80+.32*h1(c+3.))*(.80+.4*n1(p*17.))*mix(1.,.66,m);}
   void main(){vec3 p=vW,d=normalize(vW-cameraPosition),c;float t=(B.z-p.z)/d.z;vec3 q=p+d*t;
    if(q.x>B.x){vec3 P=p+d*(B.x-p.x)/d.x;c=.16*lit(P,vec3(-1.,0.,0.))*blocks(P.zy,vec2(.43,.34));}
    else if(q.y>B.y){vec3 P=p+d*(B.y-p.y)/d.y;c=.12*lit(P,vec3(0.,-1.,0.))*(.7+.5*n1(P.xz*vec2(3.,26.)));}
    else if(q.y<A.y){vec3 P=p+d*(A.y-p.y)/d.y;c=.20*lit(P,vec3(0.,1.,0.))*(.6+.6*n1(P.xz*9.));}
    else{vec3 N,n;t=(ZB-p.z)/d.z;N=vec3(0.,0.,1.);float k=0.;float a=((d.y>0.?2.72:.1)-p.y)/d.y;if(a<t){t=a;N=vec3(0.,-sign(d.y),0.);k=1.;}a=(18.6-p.x)/d.x;if(a<t){t=a;N=vec3(-1.,0.,0.);k=0.;}
     a=slab(p,d,vec3(12.5,2.20,-9.06),vec3(18.6,2.44,-8.84),n);if(a<t){t=a;N=n;k=2.;}
     a=slab(p,d,vec3(16.25,1.52,ZB),vec3(18.05,1.575,ZB+.27),n);if(a<t){t=a;N=n;k=2.;}
     vec3 P=p+d*t;float tone=k<.5?blocks(N.z>.5?P.xy:P.zy,vec2(.40,.25)):k<1.5?.6+.6*n1(P.xz*vec2(7.,5.)):.35+.3*n1(P.xy*vec2(5.,40.));
     c=.62*lit(P,N)*tone*mix(1.,.55,smoothstep(1.2,2.6,P.y));
     if(N.z>.5&&k<.5){                                                               // the hearth in the back wall, and what stands on the shelf
      vec2 e=P.xy-vec2(17.02,.1);float w=.46-.10*smoothstep(.45,.78,e.y),in1=smoothstep(.02,-.02,max(abs(e.x)-w,e.y-.78)),rim=smoothstep(.13,.09,max(abs(e.x)-w,e.y-.78));c=mix(c,c*.75,rim);
      vec3 em=vec3(1.25,.34,.045)*exp(-e.x*e.x*9.)*smoothstep(-.02,.05,e.y)*exp(-max(e.y-.13,0.)*6.5)*(.55+.75*n1(e*vec2(26.,19.)));c=mix(c,vec3(.050,.013,.003)+em,in1);
      vec2 g=P.xy-vec2(0.,1.575);float jar=min(min(length((g-vec2(16.62,.095))*vec2(1.,.9))-.095,max(abs(g.x-16.90)-.042,abs(g.y-.11)-.12)),min(length(g-vec2(17.32,.115))-.115,length((g-vec2(17.66,.08))*vec2(.8,1.))-.08));c=mix(c,c*.30,smoothstep(.012,-.012,jar)*step(0.,g.y));}
     // the anvil on its block, dark against the light
     vec3 K=p+d*((-9.12-p.z)/d.z);vec2 e=K.xy-vec2(16.62,.1);float an=min(max(abs(e.x)-.17,abs(e.y-.21)-.21),min(max(abs(e.x)-.12,abs(e.y-.46)-.05),min(max(abs(e.x)-.065,abs(e.y-.55)-.07),max(abs(e.x-.03)-.20,abs(e.y-.655)-.06))));an=min(an,max(max(-.40-e.x,e.x+.16),abs(e.y-.675)-.04*smoothstep(-.42,-.17,e.x)));
     if(K.z>P.z)c=mix(c,vec3(.020,.0055,.0012)+.05*lit(K,vec3(.75,.3,-.6))*smoothstep(-.03,0.,an),smoothstep(.009,-.009,an));}
    vec3 w=L-p;float rd=length(cross(w,d));c+=vec3(1.,.27,.040)*.07/(1.+rd*rd*3.);                // smoke in the light of the fire
    vec2 b=min(vW.xy-A.xy,B.xy-vW.xy);c*=mix(.40,1.,smoothstep(0.,.11,min(b.x,b.y)));gl_FragColor=vec4(c,1.);}`);
  {let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647,P=[],N=[],H=[],put=(x,y,z,r,hot)=>{const g=new THREE.IcosahedronGeometry(r,1),a=g.attributes.position,e=new THREE.Euler(R()*6,R()*6,R()*6),f=new THREE.Vector3(1,.6+.35*R(),.75+.25*R()),v=new THREE.Vector3(),T=[];
    for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i).multiply(f).applyEuler(e);T.push(v.clone());P.push(9.68+x+v.x,.70+y+v.y,-10.6+z+v.z);H.push(hot)}
    for(let i=0;i<T.length;i+=3){const n=T[i+1].clone().sub(T[i]).cross(T[i+2].clone().sub(T[i])).normalize();for(let k=0;k<3;k++)N.push(n.x,n.y,n.z)}};
   for(let i=0;i<150;i++){const r=Math.sqrt((i+.5)/150),a=i*2.399963,x=.37*r*Math.cos(a),z=.27*r*Math.sin(a),h=.15*(1-r*r);put(x+.02*(R()-.5),h*(.75+.4*R())+.005,z+.02*(R()-.5),.030+.022*R(),Math.exp(-r*r*2.2)*(.65+.6*R()))}
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('hot',new THREE.Float32BufferAttribute(H,1));
   add(g,'attribute float hot;varying float vH;varying vec3 vW,vN;void main(){vW=position;vN=normal;vH=hot;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    'varying float vH;varying vec3 vW,vN;void main(){float k=vH*(1.15-.55*vN.y)*(.55+.9*n1(vW.xy*45.+vW.z*35.));gl_FragColor=vec4(vec3(1.9,.56,.075)*k*k*2.6+vec3(.55,.105,.010)*k+vec3(.012,.008,.008),1.);}')}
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
