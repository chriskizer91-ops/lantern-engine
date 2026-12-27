// long lens: the snow range standing out of the cloud like a wall, burning; the ship crossing small in front of it
const L=require('../lib/look.js').moods;
// far rock and snow get their crags here: a noise of flutes and ledges leans every bit of the wall to or from the sun
const CRAG=`if(!onSea&&Q.y>300.&&far>1500.){float pw=far*cPix,l0=log2(max(pw,.01));vec3 e=sunDir*vec3(1.,.4,1.);
    #define CR(q,T) (textureLod(cNoi,(q)*vec3(1.,.27,1.)/T,max(0.,l0-log2(T/128.))))
    vec4 a0=CR(Q,2100.),a1=CR(Q+e*42.,2100.),b0=CR(Q.zxy,560.),b1=CR((Q+e*13.).zxy,560.),c0=CR(Q,150.),c1=CR(Q+e*4.,150.);
    float g=((abs(a0.r-.5)-abs(a1.r-.5))*3.2+(a0.g-a1.g)*2.2)*3.+((b0.g-b1.g)*2.+(abs(b0.r-.5)-abs(b1.r-.5))*2.6)*2.6+(c0.g-c1.g)*3.+(c0.b-c1.b)*2.;
    float st=1.-clamp((filmHt(Q.xz+vec2(60.,0.))-filmHt(Q.xz-vec2(60.,0.)))*(filmHt(Q.xz+vec2(60.,0.))-filmHt(Q.xz-vec2(60.,0.)))/14400.+(filmHt(Q.xz+vec2(0.,60.))-filmHt(Q.xz-vec2(0.,60.)))*(filmHt(Q.xz+vec2(0.,60.))-filmHt(Q.xz-vec2(0.,60.)))/14400.,0.,2.)*.5;
    float rock=smoothstep(.42,.64,(1.-st)*.80+abs(a0.r-.5)*.30+(b0.b-.5)*.42+(c0.g-.5)*.62-(Q.y-1500.)/9000.);
    float lum=dot(col,vec3(.26,.65,.09));col=mix(vec3(.80,.84,.92)*(.55+.6*lum),vec3(.20,.165,.16)*(.6+.9*lum),rock);
    col*=mix(1.+.45*g,clamp(1.+1.6*g,.16,1.9)*mix(.55,1.35,smoothstep(.30,.70,c0.r*.45+b0.g*.30+CR(Q.yzx,47.).g*.25)),shadow)*mix(vec3(.86,.95,1.12),vec3(1.10,.72,.52),shadow);}`;
// one bank of cloud is heaped higher, in front of a flat slab of the terrain model
const lift=`float cLift(vec3 q){vec2 d=q.xz-cP[0].xy;return cP[0].w*exp(-dot(d,d)/(cP[0].z*cP[0].z));}`;
const C=require('../lib/cloud.js')({after:'col*=1.05;',lift,liftMax:330,lit0:-26,lit1:100,lsoft:14,y0:1180,k:.36,base:700,skin:.8,crease:.7,crag:CRAG,off:[+(process.env.OX||3000),+(process.env.OZ||12000)],steps:460,fine:.0024,sun:[2.1,.74,.25],amb:[.095,.105,.235],low:[.018,.024,.07],melt:34000});
module.exports={mood:{az:285,el:7,mood:{...L.dusk.mood,contrast:1.32,sat:1.0,hazeB:1/33000,zen:[.012,.020,.070],midCool:[.050,.056,.145],cloudCool:[.15,.11,.18],cloudWarm:[1.2,.48,.24],cloudShade:[.034,.036,.082],dusk:.75,top:.2}},ship:true,near:12,film:{treeMul:.1},code:C.code,setup:C.setup,glsl:C.glsl,O:C.O,page(X,{A}){
 const V=[[[25000,1800,17500],[30500,1850,6500],15],[[19500,1850,10500],[28500,2010,5600],11],[[15500,1700,4000],[28000,1900,5000],14],[[30500,1750,18500],[31500,1900,6500],13],[[21000,1900,14500],[29500,1950,5600],13],[[23500,1700,14500],[28600,1950,5200],16]];
 const pick=(typeof process!=="undefined"&&process.env.V)?s=>V[Math.round(s*10)%6]:s=>V[1];
 const geo=s=>{const [p,q,fov]=pick(s),dx=q[0]-p[0],dz=q[2]-p[2],n=Math.hypot(dx,dz);return {p,q,fov,f:[dx/n,dz/n],r:[-dz/n,dx/n],n}};
 X.seat=s=>{const g=geo(s),D=490,a=12+32*s,dy=(g.q[1]-g.p[1])/g.n*D;return {x:g.p[0]+g.f[0]*D+g.r[0]*a,z:g.p[2]+g.f[1]*D+g.r[1]*a,y:g.p[1]+dy+6+6.4*s,yaw:Math.atan2(g.r[0],g.r[1])-.12,pitch:.03,roll:.04*Math.sin(s),furnace:1}};
 X.cam=s=>{const g=geo(s),m=12*s;return {x:g.p[0]+g.r[0]*m,y:g.p[1]+5*s,z:g.p[2]+g.r[1]*m,look:[g.q[0]+g.r[0]*(m+34*s),g.q[1]+6*s,g.q[2]+g.r[1]*(m+34*s)],fov:11.3-.42*s}};
 const g0=geo(0);X.cloud=U=>{U.cP.value[0].set(g0.p[0]+g0.f[0]*5000+g0.r[0]*930,g0.p[2]+g0.f[1]*5000+g0.r[1]*930,520,250)};
}};
