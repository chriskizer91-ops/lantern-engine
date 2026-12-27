// cloud that clings to the ship and pours off her (GLSL for cloud.js 'local', 'box' and 'lift').
// cP[0] the bulge where she breaks out: x, z, radius, height     cP[1] the ring that runs away from it: radius, width, height, -
// cP[4] xy where the lens stands (the swell dies before it reaches the glass)
// cP[2] x how much pours off her, y how much still wraps her, z how fast it runs     cP[3] xyz where it runs to, in her own measure, w how long the streams are
exports.lift=`float cLift(vec3 q){vec2 d=q.xz-cP[0].xy;float r=length(d);if(r>400.)return 0.;float n=textureLod(cNoi,vec3(d/90.,cTime*.10),1.).g-.5;
  float a=cP[0].w*exp(-r*r/(cP[0].z*cP[0].z))*(1.+n*1.2);float e=(r-cP[1].x*(1.+n*.5))/cP[1].y;return (a+cP[1].z*exp(-e*e)*(1.+n*2.2))*smoothstep(26.,50.,length(q.xz-cP[4].xy));}`;
exports.box=`vec2 cBox(vec3 ro,vec3 rd){vec3 c=(inverse(cShip)*vec4(cP[3].xyz*cP[3].w*.42,1.)).xyz-ro;float R=19.+cP[3].w*.55,b=dot(c,rd),h=R*R-(dot(c,c)-b*b);if(h<0.)return vec2(1.,-1.);h=sqrt(h);return vec2(b-h,b+h);}`;
exports.local=`float cLocal(vec3 q,float t){vec3 p=(cShip*vec4(q,1.)).xyz,u=cP[3].xyz;float L=cP[3].w,a=-u.y,b=-u.z;
  float w=dot(p,u),hv=p.y*b-p.z*a;                       // how far down the stream, and where across it
  float ext=12.0*a+2.3*b,ws=max(0.,w-2.);
  vec2 f=vec2(p.x/(3.0+.15*ws+.4*sqrt(ws)),(hv+1.6*b)/(ext+.10*ws));float e=length(f);
  float far=(e-1.6)*3.;if(far>1.5||w>L*1.15||w<-15.)return -min(max(far,1.),6.);
  float run=cTime*cP[2].z;
  vec4 n0=textureLod(cNoi,vec3(p.x,hv,w*.16-run*.16)/44.+.17,0.),n1=textureLod(cNoi,vec3(p.x,hv,w*.17-run*.17)/21.,0.),n2=textureLod(cNoi,vec3(hv,w*.26-run*.26,p.x)/7.5+.3,0.);
  float shell=exp(-pow((e-1.02)/(.17+.012*ws),2.)),core=.42*smoothstep(1.1,.3,e)*smoothstep(8.,22.,w);
  float under=smoothstep(.2,-2.6,p.y+.05*abs(p.z)-ws*.12);   // never over the deck or the sails
  float go=smoothstep(-10.,1.,w)*(1.-smoothstep(L*.35,L,w));
  float d=max(shell,core)*go*under*cP[2].x;
  float s=min(d,1.15)*1.35-1.12+min(1.,d*2.5)*((n0.g-.5)*2.3+(n1.g-.5)*2.7+(n2.g-.5)*1.2-(n2.a-.5)*.6);   // ribbons, with clear air between them
  vec3 sl=(cShip*vec4(sunDir,0.)).xyz;float fc=(sl.x*f.x+(sl.y*b-sl.z*a)*f.y)/max(e,.2);         // the side to the sun burns, the far side stays dark
  cLit=mix(.10,1.25,smoothstep(-.35,.75,fc+(n1.g-.5)*1.3+(n0.g-.5)))*mix(1.,.55,smoothstep(6.,30.,w));
  // what still wraps her as she comes out
  float wr=cP[2].y;if(wr>.01){float r=length(p*vec3(.13,.10,.062)-vec3(0.,.12,0.));float k=1.-smoothstep(.45,1.1,r);s=max(s,wr*1.2*k-1.0+min(1.,k*3.)*((n1.g-.5)*2.6+(n2.g-.5)*1.2+(n0.g-.5)));}
  return clamp(s*2.6,0.,1.);}`;
