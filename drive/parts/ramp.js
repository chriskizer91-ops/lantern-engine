/* CHROME PETALS: the ramps the trucks fly from. Each is a slice cut out of a steel pan: a dished sheet of hammered chrome
   with a rolled rim, standing on two ribs in the water, a line of light under its lip.
   K.ramp({p:[x,z],yaw,L,H,W,k,col})  sets one down: ground for the wheels, and a thing to push every picture: returns {push(k),...}
       p the place where it begins (the low end), yaw the way up it, L long, H high, W wide, k light 0..1, col its light
   K.jump({u,v,yaw,V,S,from,...})     a whole flight for a shot: the ramp stands where it must, so that a truck at V metres a second
       leaves it at film time `from` and touches down at (u,v) when the stunt clock is 0.  Gives the truck's {path,air,...}; the ramp is in .ramp */
(()=>{
const K=window.K,{cl,ss}=K;
const POW=1.75;                                                   /* flat where the wheels meet it, steepest at the lip */
const shape=(L,H,W)=>{const nu=40,nw=16,pos=[],uv=[],idx=[],w0=.5*W,at=(u,q)=>{const e=1-.10*u*u,z=q*w0*e;return [u*L,H*Math.pow(u,POW)+.02+.06*q*q*u,z];};
  for(let s=0;s<2;s++)for(let i=0;i<=nu;i++)for(let j=0;j<=nw;j++){const p=at(i/nu,j/nw*2-1);pos.push(p[0],p[1]-s*.035,p[2]);uv.push(i/nu*L,p[2]);}
  const m=nw+1,N=(nu+1)*m;for(let i=0;i<nu;i++)for(let j=0;j<nw;j++){const a=i*m+j,b=a+m;idx.push(a,a+1,b, b,a+1,b+1);idx.push(N+a,N+b,N+a+1, N+b,N+b+1,N+a+1);}
  const sheet={pos,uv,idx},P=(u,q)=>at(u,q),rim=[],n=26;
  for(let i=0;i<=n;i++)rim.push(P(i/n,-1));for(let j=1;j<=12;j++)rim.push(P(1,-1+j/6));for(let i=1;i<=n;i++)rim.push(P(1-i/n,1));
  const tube=K.tube(rim,.045,10),rib=[-.62,.62].map(q=>{const a=[];for(let i=0;i<=14;i++){const f=i/14,u=.985-.10*Math.sin(f*Math.PI*.5);const t=P(u,q);a.push([t[0]+.05-f*f*.5,(t[1]-.05)*(1-f)-.25*f,t[2]*(1+.12*f)]);}return K.tube(a,.05,8);});
  const brace=[-.62,.62].map(q=>{const a=P(.985,q),b=P(.45,q);return K.tube([[a[0]-.42,.05,a[2]*1.1],[(a[0]+b[0])/2,.34*a[1],a[2]],[b[0],b[1]-.05,b[2]]],.032,8);});
  /* the light: a thin line set under the lip and down both edges */
  const line=[];for(let i=0;i<=n;i++)line.push(P(.25+.75*i/n,-.985));for(let j=1;j<=16;j++)line.push(P(1.002,-.985+j/16*1.97));for(let i=1;i<=n;i++)line.push(P(1-.75*i/n,.985));
  return {steel:K.mesh(K.join(sheet,tube,...rib,...brace)),line:K.mesh(K.tube(line.map(p=>[p[0]+.03,p[1]-.075,p[2]]),.018,8))};};
const steel=()=>K.mat('petal steel',{two:true,surf:`
  float hm(vec2 p){vec2 i=floor(p),f=fract(p);float d=9.;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){vec2 g=vec2(a,b);vec2 h=fract(sin(vec2(dot(i+g,vec2(127.1,311.7)),dot(i+g,vec2(269.5,183.3))))*43758.5453);vec2 r=g+h-f;d=min(d,dot(r,r));}return d;}
  void surface(inout Surf s,inout vec3 em,inout float mirror){float vd=length(vP-uCam);vec2 q=vUV*7.;float e=.05;
    /* hammer marks: shallow dishes a hand wide, gone with distance; long fine scratches where wheels run */
    float k=.045*exp(-vd*.03),h=hm(q);vec3 t=normalize(dFdx(vP)),b=normalize(cross(s.N,t));vec3 g=dFdx(h)*cross(dFdy(vP),s.N)+dFdy(h)*cross(s.N,dFdx(vP));float dt=dot(dFdx(vP),cross(dFdy(vP),s.N));
    s.N=normalize(s.N-k*.12*g/max(abs(dt),1e-7)*sign(dt));
    float run=smoothstep(.55,.35,abs(abs(vL.z)-.86));s.diff=vec3(.012);s.F0=vec3(.72,.74,.75);s.rough=.10+.10*run+.05*h;}`});
const glow=()=>K.mat('petal light',{glow:`uniform vec3 uCol;vec3 glow(){vec3 V=normalize(uCam-vP);float n=max(dot(normalize(vN),V),0.);return uCol*(.35+1.4*n*n)+uCol.g*vec3(.35)*pow(n,8.);}`});
const made=window.__petals||(window.__petals={});
K.ramp=(o)=>{const {p,yaw=0,L=11,H=1.75,W=4.6}=o,key=[L,H,W].join(),m=made[key]||(made[key]=shape(L,H,W)),c=Math.cos(yaw),s=Math.sin(yaw),base=K.gy(p[0],p[1]),id='petal'+(K._rn=(K._rn||0)+1),M=K.M4([p[0],base,p[1]],yaw);
  K.grounds.push({in:(x,z)=>{const a=x-p[0],b=z-p[1],d=a*c-b*s,w=a*s+b*c;return d>0&&d<L&&Math.abs(w)<W/2;},at:(x,z,g)=>{const d=cl(((x-p[0])*c-(z-p[1])*s)/L,0,1),k=H/L*POW*Math.pow(d,POW-1),l=Math.hypot(1,k);g.y=base+.02+H*Math.pow(d,POW);g.n[0]=-k*c/l;g.n[1]=1/l;g.n[2]=k*s/l;g.surf='concrete';}});
  const top=[p[0]+c*L,base+H,p[1]-s*L];
  return {top,push:(k=o.k??1,col=o.col||[.10,.89,.83])=>{K.props.push({mesh:m.steel,mat:steel(),M,id});if(k>.002){K.props.push({mesh:m.line,mat:glow(),M,id:id+'l',u:{uCol:col.map(v=>v*k*3.2)}});if(K.lamps.length<10)K.lamps.push({p:[top[0]+c*.5,base+.5*H,top[2]-s*.5],r:12,col:col.map(v=>v*k*7),type:0});}}};};
K.jump=o=>{const {u,v,yaw,V,S,from}=o,w=-K.clock(S,from),c=Math.cos(yaw),s=Math.sin(yaw),L=o.L||11,H=o.H??1.75,lat=o.lat||0,X=u+s*lat,Z=v+c*lat,d=V*w+L-1.55,V1=o.V1||V*.72,tau=.6;
  const ramp=o.ramp===false?null:K.ramp({p:[X-c*d,Z+s*d],yaw,L,H,W:o.W||4.6,col:o.col,k:o.k});
  const dist=q=>q<0?V*q:V1*q+(V-V1)*tau*(1-Math.exp(-q/tau));
  return {ramp,w,path:q=>{const e=dist(q-(o.late||0));return [X+c*e,Z-s*e];},spin:o.spin??5,air:[Object.assign({a:-w+(o.late||0),b:o.late||0,g:o.g||9.81,nose:.08,nose1:.03},o.air||{})]};};
return 'petals ready';
})()
