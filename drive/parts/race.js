/* RACING LINES. Drifts and races written the way a stunt coordinator says them: where the truck is on the drum, which way it is going,
   how fast, and how hard it turns before and after. The rest (where it comes from, where it ends, how far the nose hangs in) follows.

   K.drive({at:[x,z], yaw, V, turn, ...})   a truck for shot({trucks}). At stunt time 0 it is at `at`, going `yaw` (0 east, + toward north).
       V      metres a second      turn   how fast its way bends, radians a second, + to the left. 1 is a hard drift at 15 m/s
              Each a number, a function of s, or keys [[s,value],...] with soft steps between them
       slip   how far the nose hangs into the bend: left out, it follows from turn (gain .72, at most `hang` .85 rad), and goes in `lead` .22 s
              ahead of the bend, as a driver throws it in. Or a number, function or keys (+ nose left)
       spin   metres a second the driven wheels are faster than the ground: left out, more the more it hangs
       from,to   the seconds that are worked out (-12..12)          everything else (paint, dark, lift, dirt...) is passed on
   K.after(d,{t,lat,...})        the same line t seconds later and lat metres to the right of it: a truck chasing d
   K.keys([[s,v],...])           a function with soft steps          K.around(d,...) not needed: d.path, d.slip are plain functions
   K.camcar(d,h,at,fov,o)        a camera car: a camera on a K.drive line of its own, h metres up (number or function), looking at truck o.car (0), or at at(T,s)
   K.gap(from,to,k,o)            a warp for a gap in the bass: real speed, then k times slower between from and to, and back exactly on the drum */
(()=>{
const K=window.K,{ss,cl,mix}=K,TAU=Math.PI*2;
const keys=K.keys=L=>s=>{if(s<=L[0][0])return L[0][1];for(let i=1;i<L.length;i++)if(s<L[i][0])return mix(L[i-1][1],L[i][1],ss(L[i-1][0],L[i][0],s));return L[L.length-1][1];};
const fn=(v,d)=>v===undefined?()=>d:typeof v==='function'?v:Array.isArray(v)?keys(v):()=>v;
K.drive=o=>{const {at,yaw=0,V=20,turn=0,slip,spin,gain=.72,hang=.85,lead=.22,from=-12,to=12,...rest}=o,v=fn(V),w=fn(turn),H=1/120,n0=Math.ceil(-from/H),n1=Math.ceil(to/H),N=n0+n1+1,
    X=new Float64Array(N),Z=new Float64Array(N),Y=new Float64Array(N),S=new Float64Array(N);
  X[n0]=at[0];Z[n0]=at[1];Y[n0]=yaw;S[n0]=v(0);
  for(const d of [1,-1])for(let i=n0;d>0?i<N-1:i>0;i+=d){const s=(i-n0)*H,h=H*d,m=s+h/2,y=Y[i]+w(s+h/4)*h/2,q=v(m);X[i+d]=X[i]+Math.cos(y)*q*h;Z[i+d]=Z[i]-Math.sin(y)*q*h;Y[i+d]=Y[i]+w(m)*h;S[i+d]=v(s+h);}
  const path=s=>{const u=s/H+n0;if(u<=0||u>=N-1){const i=u<=0?0:N-1,t=(u-i)*H;return [X[i]+Math.cos(Y[i])*S[i]*t,Z[i]-Math.sin(Y[i])*S[i]*t];}
    const i=Math.floor(u),f=u-i,j=i+1,f2=f*f,f3=f2*f,a=2*f3-3*f2+1,b=f3-2*f2+f,c=3*f2-2*f3,e=f3-f2;return [X[i]*a+Math.cos(Y[i])*S[i]*H*b+X[j]*c+Math.cos(Y[j])*S[j]*H*e,Z[i]*a-Math.sin(Y[i])*S[i]*H*b+Z[j]*c-Math.sin(Y[j])*S[j]*H*e];};
  const sl=slip!==undefined?fn(slip):s=>{let a=0;for(let k=-3;k<=3;k++)a+=w(s+lead+k*.06);a=a/7*gain;return hang*Math.tanh(a/hang);};
  return Object.assign({path,slip:sl,spin:spin!==undefined?spin:s=>4+13*Math.min(1,Math.abs(sl(s))/.75),going:s=>{const u=cl(s/H+n0,0,N-1.001),i=Math.floor(u);return mix(Y[i],Y[i+1],u-i);},speed:v},rest);};
K.after=(d,o={})=>{const {t=.8,lat=0,...rest}=o,L=fn(lat),D=fn(t);const q={path:s=>{const u=s-D(s),p=d.path(u),y=d.going(u),l=L(s);return [p[0]+Math.sin(y)*l,p[1]+Math.cos(y)*l];},slip:s=>d.slip(s-D(s)),spin:s=>typeof d.spin==='function'?d.spin(s-D(s)):d.spin,going:s=>d.going(s-D(s)),speed:d.speed};return Object.assign(q,rest);};
/* the operator in the camera car follows with his hands: a little late, never quite still */
K.camcar=(d,h,at,fov,o={})=>(K,T,s,dt)=>{const g=x=>typeof x==='function'?x(T,s):x,p=d.path(s),n=K.noise,a=o.hand??.05,k=1-Math.exp(-(dt||1/30)*(o.k||8)),t=K.car(o.car||0),want=at?g(at):[t.p[0],t.p[1]+(o.up??.1),t.p[2]];let q=K.cs.cc;if(!q)q=K.cs.cc=want.slice();
  for(let i=0;i<3;i++)q[i]+=(want[i]-q[i])*k;const e=[p[0]+n(T*1.1,1)*a,g(h)+n(T*1.3,2)*a*.8,p[1]+n(T,3)*a];return {eye:e,at:[q[0]+n(T*.9,4)*a,q[1]+n(T,5)*a+K.thump(T)*(o.thump??.05),q[2]],fov:g(fov),roll:(o.roll?g(o.roll):0)+n(T*.7,6)*a*.15};};
K.gap=(a,b,k,o={})=>{const i=o.in??.16,u=o.out??.12,v=o.v??1;return [[a-i,v],[a+i*.6,k],[b-u,k],[b,o.v1??v]];};
return 'the stunt driver is in';
})()
