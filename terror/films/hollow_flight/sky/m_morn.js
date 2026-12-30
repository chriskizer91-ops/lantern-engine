// soft early morning over Aethermoor: sun from the east, real heaped cloud, sea without the map's edge, blossom tint in the leafy woods
const E=process.env,AZ=+(E.AZ||102),EL=+(E.EL||25);
const L=require('./lib/look.js').moods;
const FARSEA=`if(!isSky&&K.a>0.){vec2 b=max(-Q.xz,Q.xz-vec2(46080.,30720.));float hs=filmHt(Q.xz),o=onSea?max(smoothstep(-700.,500.,max(b.x,b.y)),.80*(1.-smoothstep(-70.,-14.,hs))):0.,f=1.-exp(-max(0.,far-60000.)/120000.);
   float gl=pow(max(0.,dot(normalize(vec3(dir.x,-dir.y,dir.z)),sunDir)),14.),nz=textureLod(cNoi,vec3(Q.x*.6,0.,Q.z)/9000.,max(0.,log2(far*cPix/70.))).g-.5,nw=textureLod(cNoi,vec3(Q.x,0.,Q.z*.5)/2600.+.3,max(0.,log2(far*cPix/20.))).r-.5;
   nz*=exp(-far/110000.);nw*=exp(-far/60000.);
   vec3 sea=mix(vec3(.030,.085,.150),hor*.72,pow(1.-min(1.,abs(dir.y)),5.))*(1.+nz*.7)+vec3(1.15,.86,.60)*gl*.55*max(0.,1.+nz*2.4+nw*1.6);
   sea*=mix(.80,1.,shadow);
   vec3 nc=mix(col,sea,o);float hz=(1.-smoothstep(0.,.06,-dir.y))*smoothstep(50000.,90000.,far);nc=mix(nc,hor,max(f,hz));col=nc;}`;
const GRAIN=`if(far>${E.GN||60}.){float lp=log2(far*cPix),hs=filmHt(Q.xz),gk=smoothstep(700.,2600.,far);vec3 e=sunDir*vec3(1.,.5,1.);
    #define GR(q,T) textureLod(cNoi,(q)/T,max(0.,lp-log2(T/128.)))
    float hi=max(max(col.r,col.b),.001),g=(GR(Q,2600.).g-GR(Q+e*70.,2600.).g)*.7+(GR(Q.zxy,900.).g-GR((Q+e*26.).zxy,900.).g)*1.3+(GR(Q.yzx,310.).b-GR((Q+e*11.).yzx,310.).b)*1.6;
    float pat=GR(Q.xzy,1400.).r-.5;
    if(!onSea){
     vec2 ku=Q.xz/vec2(46080.,30720.)*vec2(1152.,768.)-.5+(vec2(GR(Q,500.).r,GR(Q.zxy,500.).g)-.5)*2.2,kf=fract(ku);vec2 kb=(floor(ku)+.5)/vec2(1152.,768.),kp=1./vec2(1152.,768.);
     #define KI(o) step(abs(texture2D(filmK,kb+o*kp).r*255.-4.),.5)
     #define KP(o) step(abs(texture2D(filmK,kb+o*kp).r*255.-3.),.5)
     float leaf=mix(mix(KI(vec2(0.,0.)),KI(vec2(1.,0.)),kf.x),mix(KI(vec2(0.,1.)),KI(vec2(1.,1.)),kf.x),kf.y);
     float pine=mix(mix(KP(vec2(0.,0.)),KP(vec2(1.,0.)),kf.x),mix(KP(vec2(0.,1.)),KP(vec2(1.,1.)),kf.x),kf.y);
     float near=exp(-dot(Q.xz-vec2(16200.,10700.),Q.xz-vec2(16200.,10700.))/(4200.*4200.));
     float cw=GR(Q,620.).g-.5,c1=GR(Q.zxy,150.).g*.6+GR(Q.yzx,64.).r*.4-.5,cl=mix(.42+1.3*cw,smoothstep(.0,.06,c1+cw*.35),smoothstep(4.6,2.2,lp)),bl=leaf*gk*${E.BL||'1.'};
     col*=mix(1.,clamp(1.+2.0*g*(.30+.70*min(1.,leaf+pine)),.35,1.9),shadow*gk*.8);
     col=mix(col,col*mix(vec3(1.14,1.0,.76),vec3(.72,.86,.82),smoothstep(-.12,.12,pat)),gk*smoothstep(.95,1.25,col.g/hi)*.8);
     col=mix(col,vec3(dot(col,vec3(.26,.65,.09)))*vec3(.62,.86,.60),bl*.55);              // the wood itself: deeper green than the meadows
     vec3 pk=mix(vec3(.33,.17,.46),vec3(.74,.34,.42),smoothstep(.42,.58,GR(Q.yzx,210.).b));pk*=1.+.22*near;col=mix(col,pk,min(.9,bl*cl*mix(.30,1.15,near)));
     col=mix(col,col*mix(vec3(1.),vec3(1.16,1.0,.74),pine),.8);float fy=smoothstep(.55,.35,col.g/max(col.r,.001)*.5)*step(col.b*2.2,col.r)*step(.3,col.r)*(1.-smoothstep(500.,900.,Q.y))*step(Q.x,26000.);col=mix(col,vec3(dot(col,vec3(.26,.65,.09)))*vec3(1.20,1.02,.62),fy*.6);  // ripe fields: straw, not orange
    float dz=smoothstep(1.35,1.9,col.r/max(col.g,.001))*smoothstep(1.6,2.6,col.r/max(col.b,.001));col=mix(col,vec3(dot(col,vec3(.26,.65,.09)))*vec3(1.75,.93,.62),dz*.55*gk);   // red desert, less candy
    }else{float lf=0.,sf=0.,ro=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+cSub*.61803399);for(int i=0;i<14;i++){float a=float(i)*2.39996+ro,r=sqrt((float(i)+.5)/14.)*620.;float h=filmHt(Q.xz+vec2(cos(a),sin(a))*r);lf+=smoothstep(-1.,.6,h);sf+=smoothstep(-30.,-4.,h);}lf/=14.;sf/=14.;
      float wv=GR(Q.zxy,900.).g-.5;vec3 sb=mix(vec3(.024,.074,.132),vec3(.034,.135,.185),smoothstep(.15,1.,sf+wv*.5));sb=mix(sb,vec3(.10,.33,.35),smoothstep(.02,.62,lf+wv*.18)*.9);col=mix(col,sb,gk);}}`;
// the one big cloud beside the great honeysuckle wood, built into the cloud map itself (so its light and shadow are right):
// a few big towers [x, z, radius, top in metres], then smaller and smaller domes growing out of them, like cauliflower
const HEAP=`{const TW=[[16680,9930,1380,3640],[17750,10250,900,2700],[16100,9200,820,2750],[17300,8950,900,2850]],M=N/26000,CX=16900,CZ=9700;let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
   const X0=(CX-3000)*M|0,Z0=(CZ-3000)*M|0,n=6000*M|0,S=new Float32Array(n*n);
   const dome=(x,z,r,base,h)=>{const k=r*M+1|0,cx=x*M-X0,cz=z*M-Z0;for(let j=Math.max(0,cz-k|0);j<Math.min(n,cz+k+1);j++)for(let i=Math.max(0,cx-k|0);i<Math.min(n,cx+k+1);i++){const d=((i-cx)**2+(j-cz)**2)/(r*M)**2;if(d<1){const v=base+h*Math.sqrt(1-d);if(v>S[j*n+i])S[j*n+i]=v}}};
   for(const [x,z,r,t] of TW)dome(x,z,r,700,t-700-r*.12);
   for(const [r0,c,up,sink] of [[430,260,.80,.30],[215,1100,.85,.35],[105,4200,.9,.38],[55,9000,.9,.4]]){const S0=S.slice();for(let i=0;i<c;i++){const x=CX+(rnd()-.5)*5000,z=CZ+(rnd()-.5)*5000,v=S0[(z*M-Z0|0)*n+(x*M-X0|0)];if(v<900)continue;const r=r0*(.55+.75*rnd());dome(x,z,r,v-r*sink-r0*.12,r*up)}}
   for(let j=0;j<N;j++)for(let i=0;i<N;i++){const X=i/M,Z=j/M,d=Math.hypot(X-16300,Z-10600)/5800;if(d<1)H[j*N+i]*=1-.88*(1-d*d*d*d)}
   const at=(a,b)=>S[Math.min(n-1,Math.max(0,b|0))*n+Math.min(n-1,Math.max(0,a|0))];
   for(let j=2;j<n-2;j++)for(let i=2;i<n-2;i++){const X=i/M,Z=j/M,a=Math.sin(X/330+Z/700)*4+Math.sin(Z/170)*2.2+Math.sin((X+Z)/71)*.9,b=Math.sin(Z/300-X/610)*4+Math.sin(X/150)*2.2+Math.sin((X-Z)/67)*.9,v=at(i+a,j+b);if(v>0){const o=(j+Z0)*N+i+X0;H[o]=Math.max(H[o],(v-1500+430)/.95+420)}}}`;
const C=require('./lib/cloud.js')({pre:FARSEA,crag:GRAIN,y0:+(E.Y0||1500),k:+(E.CK||.95),base:1480,tile:+(E.TILE||26000),cut:+(E.CUT||420),kmax:3,lift:`float cLift(vec3 q){vec2 w=q.xz;float nb=smoothstep(2600.,-600.,w.y)*smoothstep(-16000.,-2000.,w.y);float c=exp(-dot(w-vec2(14900.,13200.),w-vec2(14900.,13200.))/(6200.*6200.));vec2 e=(w-vec2(23000.,15600.))/vec2(23500.,15500.);float in_=1.-smoothstep(.55,1.15,length(e));float bn=textureLod(cNoi,vec3(w.x,w.y*1.6,0.)/${(E.BN||150000)}.+vec3(${E.BO||'.13,.37,.2'}),0.).r;return -${(E.CL||620)}.*max(max(c,in_*.45),1.7*smoothstep(.40,.58,bn))*(1.-nb)+900.*nb*(-.25+1.15*textureLod(cNoi,vec3(w/21000.,.4),1.).g);}`,liftMax:1700,hmax:3400,heap:HEAP,steps:+(E.ST||220),fine:+(E.FINE||.0045),off:[+(E.OX||0),+(E.OZ||0)],melt:260000,min:6,skin:+(E.SKIN||.55),lx:.017,lit0:-150,lit1:40,lsoft:45,crease:.9,soft:34,...(E.LOOK==='dusk'?{sun:[1.75,.72,.34],amb:[.10,.11,.23],low:[.035,.04,.10]}:E.LOOK==='low'?{sun:[1.66,1.11,.75],amb:[.30,.37,.56],low:[.14,.18,.30]}:{sun:[1.62,1.28,.98],amb:[.34,.41,.57],low:[.17,.21,.32]}),glow:.35,silver:.7});
C.code+=`{const u1=F.uniforms;F.uniforms=(T,A)=>Object.assign(u1(T,A),{filmK:{value:A.textures.kinds}});F.head='uniform sampler2D filmK;'+F.head;}`;
const LOOKS={low:{sunC:[2.05,1.34,.82],shadeC:[.27,.36,.60],contrast:1.16,hazeWarm:[1.10,.78,.56],hazeCool:[.42,.52,.72],gain:1.0},dusk:{...L.dusk.mood,hazeB:1/60000,mistB:0}};
module.exports={W:+(E.W||1920),H:+(E.H||816),film:{treeMul:+(E.TM||1.6),treeRoom:+(E.TR||12)},mood:{az:AZ,el:EL,mood:{sunC:[1.62,1.30,.96],shadeC:[.34,.44,.66],gain:1.0,contrast:1.10,sat:.94,calm:.75,calm2:.70,
  zen:[.10,.22,.46],midCool:[.36,.50,.70],midWarm:[.86,.74,.62],hazeCool:[.50,.60,.76],hazeWarm:[1.04,.84,.66],hazeB:1/32000,hazeH:1700,mistB:1/(+(E.MB||2600)),mistH:55,mistY:170,mistL:1.0,glow:[1.2,.85,.55],cloudCool:[.80,.74,.78],cloudWarm:[1.6,1.2,.9],cloudShade:[.34,.38,.50],cirrus:[.7,.58,.54],clouds:.62,dusk:1.0,top:.45,seaShade:[.62,.70,.86],seaSun:[1.06,1.0,.92],...(LOOKS[E.LOOK]||{})}},code:C.code,setup:C.setup,init:'X.cloud=U=>{U.cP.value[0].w=1000;U.cP.value[1].w=window.PLUG||0}'};
