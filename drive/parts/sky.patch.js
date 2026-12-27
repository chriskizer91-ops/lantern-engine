/* What parts/sky.js needs inside the game's shaders: a sky that is a picture all round (made by drive/sky/make.py) in place of the painted one.
   Only when uSkyOn is 1; at 0 every line below steps aside and the game draws its own sky as before.
     the sky pass   the picture, sharp; the sun's disc and the stars behind its clouds by arithmetic; no painted mountains
     mirrors        the same, for anything that looks up, softer the rougher it is; what stands round the truck (from the small mirror box) over it
     far land       melts into the picture's own horizon
     the sun        may be a broad soft lamp (uSunSoft), for the light after sunset; or a moon, with its seas (uMoon)
     uStarry        1: the stars of the tropical nights, more of them, finer and in their own colours; 0: those of the first five skies. uStarMin: fainter ones are not out yet */
const DECL=`uniform sampler2D uSkyTex;uniform float uSkyOn;uniform float uSkyGain;uniform float uSkyTurn;uniform sampler2D uSkyTwo;uniform float uSkyMix;
vec4 skyDome4(vec3 d,float lod){float e=asin(clamp(d.y,-1.,1.))*.63661977;vec2 q=vec2(atan(d.z,d.x)*.1591549431+uSkyTurn,sqrt(max(e,0.)));vec4 a=textureLod(uSkyTex,q,lod);return uSkyMix>0.?mix(a,textureLod(uSkyTwo,q,lod),uSkyMix):a;}
/* a flash lights the clouds, and the clear air between them less */
uniform vec3 uSkyFlash;vec3 skyLit(vec4 q){return q.rgb*uSkyGain+uSkyFlash*(1.-.7*q.a);}
vec3 skyDome(vec3 d,float lod){return skyLit(skyDome4(d,lod));}
`;
/* stars: three sizes of net laid over a cube round the eye, one star at most in a mesh, anywhere in it. Few bright ones, very many faint ones;
   hot ones blue, cool ones amber; the net turns with the picture, and where the picture is brighter (the Milky Way) more of them show */
const FAR=`
vec3 starNet(vec3 d,float n,float some,float px,float seed,float faint,float top){
  vec3 a=abs(d);float f;vec2 q;if(a.y>=a.x&&a.y>=a.z){f=d.y>0.?0.:1.;q=d.xz/a.y;}else if(a.x>=a.z){f=d.x>0.?2.:3.;q=d.zy/a.x;}else{f=d.z>0.?4.:5.;q=d.xy/a.z;}
  vec2 g=(atan(q)*1.27323954*.5+.5)*n,id=floor(g);vec2 h=h22(id+vec2(f*57.+seed,f*131.-seed)),k=h22(id*1.7+vec2(seed*3.1+f*17.,seed-f*7.));if(k.x>some)return vec3(0.);
  vec2 p=tan(((id+.10+.80*h)/n*2.-1.)*.78539816);vec3 s;if(f<1.5)s=vec3(p.x,f<.5?1.:-1.,p.y);else if(f<3.5)s=vec3(f<2.5?1.:-1.,p.y,p.x);else s=vec3(p.x,p.y,f<4.5?1.:-1.);s=normalize(s);
  float m=min(faint*pow(max(k.x/some,1e-4),-.85),top),w=px*(.56+.085*log2(1.+m/faint));vec3 e=d-s;float r=dot(e,e)/(w*w);if(r>30.)return vec3(0.);
  float t=k.y;vec3 c=mix(mix(vec3(.58,.74,1.),vec3(.95,.97,1.),smoothstep(0.,.55,t)),vec3(1.,.70,.42),smoothstep(.62,1.,t));
  return c*m*(exp(-r)+.016*exp(-r*.10)*smoothstep(faint*6.,faint*30.,m));}
vec3 skyStars(vec3 d,float px,float air){if(d.y<.004)return vec3(0.);float a=uSkyTurn*6.2831853,c=cos(a),s=sin(a);vec3 q=vec3(d.x*c-d.z*s,d.y,d.x*s+d.z*c);q=vec3(q.x,q.y*.866-q.z*.5,q.y*.5+q.z*.866);
  vec3 o=starNet(q,9.,.55,px,3.,.075,1.2)+starNet(q.zxy,37.,.50,px,11.,.0135,.10)+starNet(q.yzx,130.,.75,px,29.,.0033,.03)*(.30+min(air*90.,2.6));
  return o*uStars*exp(-.13/(d.y+.02));}
/* the stars of the new nights. Four nets: the few great ones, those with names, those without, and the dust, which is thick where the picture is bright (the Milky Way).
   px is how wide a dot of the picture is, measured there and then, so that they stay fine points in the smaller mirror pictures too. A star is wide enough to
   give the same light wherever it falls between the dots: then it neither crawls nor twinkles when the lens moves */
uniform float uStarry;uniform float uStarMin;uniform float uMoon;
vec3 starDot(vec3 d,float n,float some,float px,float seed,float faint,float top,float edge){
  vec3 a=abs(d);float f;vec2 q;if(a.y>=a.x&&a.y>=a.z){f=d.y>0.?0.:1.;q=d.xz/a.y;}else if(a.x>=a.z){f=d.x>0.?2.:3.;q=d.zy/a.x;}else{f=d.z>0.?4.:5.;q=d.xy/a.z;}
  vec2 g=(atan(q)*1.27323954*.5+.5)*n,id=floor(g);vec2 k=h22(id*1.7+vec2(seed*3.1+f*17.,seed-f*7.));if(k.x>some)return vec3(0.);
  float m=min(faint*pow(max(k.x/some,1e-4),-.95),top);m*=uStarMin>0.?smoothstep(uStarMin,uStarMin*2.2,m*uStars):1.;if(m<=0.)return vec3(0.);
  vec2 h=h22(id+vec2(f*57.+seed,f*131.-seed)),p=tan(((id+edge+(1.-2.*edge)*h)/n*2.-1.)*.78539816);vec3 s;if(f<1.5)s=vec3(p.x,f<.5?1.:-1.,p.y);else if(f<3.5)s=vec3(f<2.5?1.:-1.,p.y,p.x);else s=vec3(p.x,p.y,f<4.5?1.:-1.);s=normalize(s);
  float b=log2(1.+m/.02),w=px*(.66+.08*b);vec3 e=d-s;float r=dot(e,e)/(w*w);if(r>60.)return vec3(0.);
  float t=k.y;vec3 c=t<.34?mix(vec3(.34,.54,1.),vec3(.70,.84,1.),t/.34):t<.62?mix(vec3(.70,.84,1.),vec3(1.,.95,.86),(t-.34)/.28):t<.86?mix(vec3(1.,.95,.86),vec3(1.,.68,.34),(t-.62)/.24):mix(vec3(1.,.68,.34),vec3(1.,.38,.18),(t-.86)/.14);
  /* the great ones burn out white in the middle and keep their colour round it */
  return m*(mix(c,vec3(1.),smoothstep(.15,1.2,m)*.5)*exp(-r)+c*.045*exp(-r*.13)*smoothstep(.10,.6,m));}
vec3 starsNew(vec3 d,float px,float air){if(d.y<.004)return vec3(0.);float a=uSkyTurn*6.2831853,c=cos(a),s=sin(a);vec3 q=vec3(d.x*c-d.z*s,d.y,d.x*s+d.z*c);q=vec3(q.x,q.y*.866-q.z*.5,q.y*.5+q.z*.866);
  float mw=smoothstep(.012,.06,air),k=clamp(pow(.0011/px,.8),.8,2.2);vec3 o=starDot(q,7.,.62,px,3.,.13,2.4,.1)+starDot(q.zxy,25.,.60,px,11.,.040,.36,.1)+starDot(q.yzx,72.,.62+.3*mw,px,29.,.0125,.10,.1);
  if(px<.004)o+=starDot(q.zyx,170.,.50+.5*mw,px,41.,.0058,.035,.2)*(.75+.9*mw);if(px<.0009)o+=starDot(q.xzy,410.,.5+.5*mw,px,53.,.0030,.018,.12)*(1.-smoothstep(.00055,.0009,px));   /* a long lens shows fainter ones, and all of them brighter */
  return o*uStars*1.2*k*exp(-vec3(.050,.058,.080)/(d.y+.025));}
/* the full moon's own face: its seas where they are, a bright young crater with rays, and its left side a little up, as it stands over the tropics */
float moonSea(vec2 p,vec2 c,vec2 r){vec2 q=(p-c)/r;return exp(-pow(dot(q,q),1.5)*1.1);}
vec3 moonFace(vec2 p){p=vec2(p.x*.80-p.y*.60,p.x*.60+p.y*.80);vec2 w=p+.045*vec2(sin(p.y*17.+1.)+.6*sin(p.x*31.),sin(p.x*15.+2.)+.6*sin(p.y*29.+p.x*9.));
  float s=moonSea(w,vec2(-.26,.50),vec2(.34,.28))+moonSea(w,vec2(.26,.44),vec2(.20,.18))+.95*moonSea(w,vec2(.42,.14),vec2(.27,.20))+moonSea(w,vec2(.78,.30),vec2(.09,.12))+.8*moonSea(w,vec2(.66,-.08),vec2(.12,.20))+.7*moonSea(w,vec2(.48,-.24),vec2(.11,.11))
    +.85*moonSea(w,vec2(-.18,-.34),vec2(.27,.17))+.85*moonSea(w,vec2(-.55,-.40),vec2(.13,.13))+.9*moonSea(w,vec2(-.62,.16),vec2(.26,.42))+.55*moonSea(w,vec2(.0,.80),vec2(.48,.06));
  float ty=length(p-vec2(-.12,-.70)),ray=.16*exp(-ty*2.4)*(.5+.5*pow(abs(cos(atan(p.y+.70,p.x+.12)*5.+1.3)),6.))+.20*exp(-ty*ty*160.);
  return mix(vec3(1.),vec3(.46,.47,.52),clamp(s,0.,1.)*.92)*(1.+ray)*(1.-.22*pow(dot(p,p),2.));}
/* the sun: a disc, a little darker and redder at its edge, a little flattened by the air when it is low */
vec3 skySun(vec3 d,float soft){if(uSunSize<=0.)return vec3(0.);vec3 e=d-uDiscDir;e.y*=1.+.13*exp(-max(uDiscDir.y,0.)*22.);float r=length(e),R=uSunSize,k=R*R/(R*R+soft*soft*1.5);
  if(uMoon>.5&&r<R*1.5){float m=1.-smoothstep(R-max(soft,.0004),R+max(soft,.0004)*(1.+soft/R),r);vec3 x=normalize(cross(vec3(0.,1.,0.),uDiscDir)),e0=d-uDiscDir;vec2 q=vec2(-dot(e0,x),dot(e0,cross(uDiscDir,x)))/R;return uSunDisc*m*k*(soft<R*.5?moonFace(q):vec3(.8));}float m=1.-smoothstep(R-max(soft,.0004),R+max(soft,.0004)*(1.+soft/R),r);if(m<=0.)return vec3(0.);
  float l=sqrt(max(1.-r*r/(R*R*1.02),0.));return uSunDisc*m*k*mix(vec3(.62,.42,.30),vec3(1.),l);}
`;
module.exports=r=>{
  r('uniform vec3 uFogAmb;uniform float uStudio;','uniform vec3 uFogAmb;uniform float uStudio;'+DECL);
  r('vec3 skyBase(vec3 d){','vec3 skyBase(vec3 d){\n  if(uSkyOn>.5)return mix(skyDome(d,4.),uAmbDn*.88,1.-smoothstep(-.14,-.01,d.y));');
  r('vec3 hazeCol(vec3 d){if(uStudio>.5)return uFogCol;','vec3 hazeCol(vec3 d){if(uStudio>.5)return uFogCol;if(uSkyOn>.5)return skyDome(normalize(vec3(d.x,.0035,d.z)),4.);');
  /* the sky pass */
  r('vec3 alpineSky(vec3 d){','uniform vec3 uSunDisc;uniform vec3 uDiscDir;'+FAR+`vec3 skyPicture(vec3 d){
#ifdef PROBE
  vec4 q=skyDome4(d,3.);vec3 c=skyLit(q);
#else
  float px=2./(uProj[1][1]*uRes.y);vec4 q=skyDome4(d,max(0.,log2(px*float(textureSize(uSkyTex,0).x)*.1591549431)));vec3 c=skyLit(q);float a=q.a*smoothstep(-.0004,.0008,d.y),p2=max(length(dFdx(d)),length(dFdy(d)));
  if(uStars>0.&&a>.01){float l=dot(c,vec3(.33));if(uStarry<1.)c+=skyStars(d,px,l)*a*a*(1.-uStarry);if(uStarry>0.)c+=starsNew(d,p2>0.&&p2<.02?p2:px,l)*a*a*uStarry;}c+=skySun(d,px*.6)*a*a;
#endif
  return d.y<0.?mix(uAmbDn*.88,skyDome(normalize(vec3(d.x,.0035,d.z)),4.),smoothstep(-.14,-.01,d.y)):c;}
vec3 alpineSky(vec3 d){
  if(uSkyOn>.5)return skyPicture(d);`);
  /* in the small mirror box the sky is marked see-through, so that a mirror can put the sharp picture there and keep the things that stand before it */
  r('vec3 c=alpineSky(d);\n  oCol=vec4(c,1.0);','vec3 c=alpineSky(d);\n#ifdef PROBE\n  oCol=vec4(c,uSkyOn>.5?0.:1.);\n#else\n  oCol=vec4(c,1.0);\n#endif');
  /* mirrors */
  r('vec3 hcSky(vec3 d){','uniform vec3 uSunDisc;uniform vec3 uDiscDir;'+DECL+FAR+`vec3 skyMirror(vec3 d,float rough,vec4 box,bool ground){float a=rough*rough,px=4./(uProj[1][1]*uRes.y),w=a*.55;vec4 q=skyDome4(d,max(log2((px*.7+w)*float(textureSize(uSkyTex,0).x)*.1591549431),0.));vec3 c=skyLit(q);float k=q.a*q.a*smoothstep(-.002,.002,d.y);
  if(uStars>0.&&k>.01&&rough<.3){float s=px*px/(px*px+w*w*3.);vec3 st=uStarry<1.?skyStars(d,sqrt(px*px*.5+w*w),dot(c,vec3(.33)))*(1.-uStarry):vec3(0.);if(uStarry>0.)st+=starsNew(d,sqrt(px*px*.5+w*w),dot(c,vec3(.33)))*uStarry;c+=st*k*s;}c+=skySun(d,px*.5+w)*k;
  return mix(box.rgb,c,smoothstep(-.012,.004,d.y)*(ground?1.:1.-smoothstep(.02,.5,box.a)));}
vec3 hcSky(vec3 d){`);
  r('vec3 env=textureLod(uProbe,R,rough*uProbeLod).rgb;','vec4 box=textureLod(uProbe,R,rough*uProbeLod);vec3 env=box.rgb;');
  r('if(flat_&&R.y>.0)','if(uSkyOn>.5)env=skyMirror(R,rough,box,N.y>.93);else if(flat_&&R.y>.0)');
  r('{uCumulus: this.seenRanges.uCumulus}','this.seenRanges');
  r('R.seenRanges={uRidge:',"R.seenRanges={uSkyTex:G.texture(1,1,'rgba16f'),uSkyTwo:G.texture(1,1,'rgba16f'),uRidge:");
  r('uHLSh: this.hlSh, uProbe: this.probe','uHLSh: this.hlSh, uSkyTex: this.seenRanges.uSkyTex, uSkyTwo: this.seenRanges.uSkyTwo, uProbe: this.probe');
  /* how broad the sun's own shine is */
  r('float gSunSh=1.;','uniform float uSunSoft;float gSunSh=1.;');
  r('uSunCol*sh,.003)','uSunCol*sh,uSunSoft)');
};
