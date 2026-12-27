// the cloud tears open: all of Aethermoor below in dusk light, the bow in front
const L=require('../lib/look.js').moods;
const box=`vec2 cBox(vec3 ro,vec3 rd){return cTime>1.9?vec2(1.,-1.):vec2(1.5,260.);}`;
// cP[4] where the lens looks, cP[5] where the lens is: the rent opens from the middle and runs out over the edges
const local=`float cLocal(vec3 q,float t){vec3 d=(q-cP[5].xyz)/max(t,.01);float an=length(d-cP[4].xyz);vec3 u=q+cP[4].xyz*cTime*95.;
  vec4 A=textureLod(cNoi,u/170.,0.),B=textureLod(cNoi,u.zxy/46.+.3,0.);
  cLit=mix(.03,.55,smoothstep(.36,.66,A.r*.55+B.r*.25+A.b*.2))*mix(1.,.55,smoothstep(.1,.9,an));
  float th=mix(-1.9,3.2,smoothstep(0.,1.,cTime*1.35-an*.95+.10));
  return clamp(((A.g-.5)*4.4+(B.g-.5)*1.8-(B.a-.5)*.6-th)*1.1,0.,1.)*smoothstep(1.5,9.,t);}`;
const FARSEA=`if(!isSky&&K.a>0.){vec2 b=max(-Q.xz,Q.xz-vec2(46080.,30720.));float hs=filmHt(Q.xz),o=onSea?max(max(.74*(1.-smoothstep(-5.,.5,hs)),smoothstep(-900.,700.,max(b.x,b.y))),.92*(1.-smoothstep(-45.,-8.,hs))):0.,f=1.-exp(-max(0.,far-52000.)/90000.);
   float gl=pow(max(0.,dot(normalize(vec3(dir.x,-dir.y,dir.z)),normalize(vec3(sunDir.x,max(sunDir.y,.02),sunDir.z)))),7.),nz=textureLod(cNoi,vec3(Q.x*.6,0.,Q.z)/9000.,max(0.,log2(far*cPix/70.))).g-.5,nw=textureLod(cNoi,vec3(Q.x,0.,Q.z*.5)/2600.+.3,max(0.,log2(far*cPix/20.))).r-.5;
   nz*=exp(-far/110000.);nw*=exp(-far/60000.);
   vec3 sea=mix(vec3(.012,.015,.050),hor*.40,pow(1.-min(1.,abs(dir.y)),9.))*(1.+nz*.8)+vec3(1.25,.44,.13)*gl*.75*max(0.,1.+nz*2.4+nw*1.6);
   vec3 nc=mix(col,sea,o);float hz=(1.-smoothstep(0.,.055,-dir.y))*smoothstep(50000.,80000.,far),sr=length(dir-sunDir);vec3 brim=hor+vec3(1.5,.70,.28)*(.5*exp(-6.5*sr)+.85*exp(-12.*sr));   // the sea dissolves into the sky that stands right above it: no ruled line
   nc=mix(nc,mix(hor*.80,brim,hz*hz),max(f,hz));col=nc;}`;
// from ten kilometres up the woods, fields and rock still have grain: the raking sun finds it
const GRAIN=`if(onSea||far>9000.){float lp=log2(far*cPix),hs=filmHt(Q.xz);vec3 e=sunDir*vec3(1.,.5,1.);
    #define GR(q,T) textureLod(cNoi,(q)/T,max(0.,lp-log2(T/128.)))
    float hi=max(max(col.r,col.b),.001),g=(GR(Q,2600.).g-GR(Q+e*70.,2600.).g)*3.4+(GR(Q.zxy,900.).g-GR((Q+e*26.).zxy,900.).g)*3.+(GR(Q.yzx,310.).b-GR((Q+e*11.).yzx,310.).b)*2.;
    float pat=GR(Q.xzy,1400.).r-.5,gn=smoothstep(.95,1.25,col.g/hi),wide=pat*.8+.6*(GR(Q.zxy,5200.).g-.5);
    vec3 fen=mix(vec3(.26,.27,.33),vec3(1.05,.84,.46),smoothstep(-.12,.16,wide));   // the great marsh: dark moss, dry gold on its rises
    float tl=smoothstep(.0,.05,max(col.b*1.04,col.g*.97)-col.r)*(onSea?1.:0.);vec3 metal=vec3(dot(col,vec3(.26,.65,.09)))*vec3(.26,.32,.50)+vec3(.030,.013,.010);
    if(onSea)col=hs>.5?mix(col*fen*clamp(1.+1.4*g,.4,1.8),metal*vec3(1.5,1.05,.95),tl):mix(col,metal,.92*max(tl,(1.-smoothstep(-2.,.5,hs))));
    else{col*=mix(1.+.5*g,clamp(1.+2.2*g,.15,2.3),shadow);col=mix(col,col*mix(vec3(1.22,.98,.62),vec3(.55,.74,.72),smoothstep(-.12,.12,pat)),gn);
     col*=mix(vec3(1.),fen,(1.-smoothstep(12.,70.,Q.y))*step(0.,Q.x)*smoothstep(.85,1.05,col.g/hi));}}`;
const C=require('../lib/cloud.js')({pre:FARSEA,crag:GRAIN,y0:1500,k:.70,base:1420,tile:34000,cut:1010,off:[(+process.env.OX||0),(+process.env.OZ||0)],local,box,melt:60000,steps:200,lst:4,lext:.45,min:12,sun:[1.95,.64,.22],amb:[.036,.042,.120],low:[.008,.010,.034],lsil:.5});
module.exports={mood:{az:285,el:7,mood:{...L.dusk.mood,hazeB:1/120000,zen:[.012,.020,.070],midCool:[.055,.060,.150],midWarm:[.55,.21,.12],hazeCool:[.12,.105,.22],hazeWarm:[.80,.32,.15],cloudCool:[.17,.11,.17],cloudWarm:[1.35,.50,.20],cloudShade:[.036,.036,.080],cirrus:[.20,.085,.09],dusk:.72,top:.20}},ship:true,near:.6,film:{treeMul:.6},code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){
 const az=325*Math.PI/180,hx=Math.sin(az),hz=-Math.cos(az),v=150;
 X.seat=s=>({x:33500+hx*v*s,y:9300-26*s,z:37500+hz*v*s,yaw:Math.PI-az,pitch:-.05+.01*Math.sin(s*.8),roll:.05*Math.sin(s*.75+.4),rudder:.05,wheel:.2*s,furnace:1});
 X.cam=s=>{const k=SMO([[0,12.4,5.3,-8.6,.4,-12.2],[5.72,8.0,1.5,2.2,1.9,-13.9]],s,1);return X.ship(s,[k[0],k[1],k[2]],[k[3],k[4],46],45)};
 X.cloud=(U,s,m,bw)=>{const c=U.cP.value,q=X.cam(s),l=[q.look[0]-q.x,q.look[1]-q.y,q.look[2]-q.z],n=Math.hypot(...l);c[4].set(l[0]/n,l[1]/n,l[2]/n,0);c[5].set(q.x,q.y,q.z,0);
  const w=([x,y,z])=>[bw[0]*x+bw[4]*y+bw[8]*z+bw[12],bw[1]*x+bw[5]*y+bw[9]*z+bw[13],bw[2]*x+bw[6]*y+bw[10]*z+bw[14]];U.cLamp.value[0].set(...w([0,3.7,3.31]),4)};
}};
