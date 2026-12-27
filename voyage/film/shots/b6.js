// between the floating islands: one slides past close to the lens, the ship comes out from behind it, the Sky Garden beyond; cloud lies in the valley under them
const L=require('../lib/look.js').moods;
// the near island is a plain model: its hanging crystals become amethyst with light inside, its rock gets flutes, ledges and grain
const box=`float gX=0.,gW=0.;vec3 gN=vec3(0.,1.,0.);vec2 cBox(vec3 ro,vec3 rd){return vec2(1.,-1.);}`;
const CRAG=`if(!onSea&&far<95.&&Q.y>285.){gN=normalize(cross(dFdx(Q),dFdy(Q)));if(dot(gN,dir)>0.)gN=-gN;
    float hi=max(col.r,max(col.g,col.b)),lo=min(col.r,min(col.g,col.b)),gr=smoothstep(1.02,1.2,col.g/max(max(col.r,col.b),.001));
    gX=smoothstep(.30,.42,hi)*(1.-gr)*smoothstep(-.1,.04,col.b-col.r*.75)*(1.-smoothstep(60.,95.,far));gW=smoothstep(.5,.8,lo/max(hi,.001));
    float lw=max(0.,log2(far*cPix/.02));
    #define NR(q,T) textureLod(cNoi,(q)/T,max(0.,log2(far*cPix*128./T)))
    vec3 e=normalize(sunDir*vec3(1.,1.,1.)+vec3(0.,.8,0.));vec3 W=Q*vec3(1.,.55,1.);
    float g=(NR(W,17.).g-NR(W+e*.42,17.).g)*7.+(NR(W.zxy,5.).g-NR((W+e*.13).zxy,5.).g)*6.+(NR(W.yzx,1.7).b-NR((W+e*.045).yzx,1.7).b)*4.;
    float led=NR(vec3(Q.x*.25,Q.y*2.2,Q.z*.25),11.).r-.5;
    float rk=(1.-gX)*(1.-gr*.75)*(1.-smoothstep(60.,95.,far));col*=mix(1.,clamp(1.+2.2*g+led*1.3,.22,2.6),rk);col=mix(col,col*vec3(1.25,1.02,.86),rk*smoothstep(.45,.7,NR(Q,7.).b));
    col*=mix(1.,clamp(1.+(NR(Q,1.9).g-.5)*5.+(NR(Q.zxy,.62).g-.5)*4.5,.18,2.1),gr*(1.-smoothstep(60.,95.,far)));}`;
const GEM=`if(gX>.01){float a=textureLod(cNoi,Q/2.3,max(0.,log2(far*cPix*56.))).g,b=textureLod(cNoi,Q.zxy*vec3(1.,1.,.25)/1.1,max(0.,log2(far*cPix*116.))).r,c=abs(textureLod(cNoi,Q.yzx/3.7,max(0.,log2(far*cPix*35.))).b-.5);
    float fr=pow(1.-max(dot(gN,-dir),0.),3.);vec3 R=reflect(dir,gN);
    vec3 deep=vec3(.022,.006,.085),fire=vec3(.36,.10,.92);
    vec3 gem=mix(deep,fire,smoothstep(.36,.74,a*.6+b*.4)*(.35+.65*gW))+fire*.8*smoothstep(.03,.0,c)+vec3(.75,.38,1.15)*gW*.16*(.4+1.6*b*b*b*4.);
    gem=gem*(.55+.45*max(0.,gN.y*.5+.5))+hor*.38*fr+vec3(2.4,1.0,.38)*pow(max(0.,dot(R,sunDir)),18.)+vec3(.10,.10,.20)*smoothstep(0.,.8,R.y);
    col=mix(col,gem,gX*.92);}`;
const C=require('../lib/cloud.js')({after:'col*=1.06;',y0:270,k:.075,base:236,cut:260,tile:3600,off:[+((typeof process!=='undefined'&&process.env.OX)||400),+((typeof process!=='undefined'&&process.env.OZ)||2400)],skin:.26,soft:7,min:.9,ext:.16,lx:.10,lsoft:3,hmax:2200,steps:220,melt:9000,box,crag:CRAG,pre:GEM,lit0:-5,lit1:16,sun:[1.45,.48,.16],amb:[.045,.052,.135],low:[.010,.013,.040],metal:.7});
module.exports={mood:{az:232,el:7,mood:{...L.dusk.mood,contrast:1.26,sat:1.0,hazeB:1/15000,zen:[.012,.020,.070],midCool:[.052,.058,.150],midWarm:[.50,.20,.12],hazeCool:[.13,.115,.23],hazeWarm:[.80,.34,.17],cloudCool:[.17,.11,.17],cloudWarm:[1.3,.50,.22],cloudShade:[.036,.036,.080],cirrus:[.20,.085,.09],dusk:.74,top:.20}},ship:true,near:.6,film:{treeMul:1.8},code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){
 const az=84*Math.PI/180,v=25;
 X.seat=s=>({x:4296+Math.sin(az)*v*s,z:27612-Math.cos(az)*v*s,y:326.5+2.6*s,yaw:Math.PI-az,pitch:.07,roll:-.09+.05*s+.02*Math.sin(s*2),rudder:.1,wheel:.5*s,furnace:1});
 X.cam=s=>{const k=SMO([[0,4353.5,308,27714,4334,317],[2.52,4351,311.5,27692,4336,322]],s,.5);return {x:k[0],y:k[1],z:k[2],look:[k[3],k[4],27610],fov:44,roll:.035-.03*s}};
}};
