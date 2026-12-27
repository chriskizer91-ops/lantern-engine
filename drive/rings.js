/* ==== THE HARP ON THE WATER ====
   When a string sounds, a drop falls, and thin clean rings run outwards over still water and bend whatever is mirrored
   in it. Load after kit.js and slow.js. Needs the patches in patches.json (they teach the game's water the three words
   uRing, uRingN and uCalm); without them everything here is silent and harmless.

   K.rings=[[t,x,z,strength,size],...]   t film time of the pluck in seconds; x,z in the world; strength 1 is a clear
                                         note (.4 to 1.3); size 1 is a ring of waves 30 to 46 cm long (.8 fine, 1.35 broad)
   K.calm=0..1 (or a function of T)      takes the wind off all water: .9 is a mirror that still lives, 1 is glass
   K.ringDrops=2                         droplets thrown up by each drop, 0 for none
   K.harp(plucks,place,opt)              where each pluck of the song falls: gives a list for K.rings

   In a shot these are said like everything else:   rings:K=>K.harp(K.PLUCKS,{...},{from,to}),  calm:.9
   and they are wiped at the beginning of the next one. Rings go by film time T, so they stay on the note when a shot
   runs in slow motion, and every moment of the slow camera sees them a little further on. */
(()=>{
const MAX=24,LIFE=6,TAU=Math.PI*2,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},val=(v,T)=>typeof v==='function'?v(T):v;
K.rings=K.rings||[];K.calm=K.calm||0;K.ringDrops=K.ringDrops??2;

/* one ring, a seconds after the drop, as eight numbers the water understands:
   x,z, R how far the packet has come, S how steep it is, w half its width, k and c the waves in it (longer in front,
   shorter behind, as real ones are), p how far the crests have slipped through it. null when there is nothing to see */
K.ringAt=(q,T)=>{const a=T-q[0];if(!(a>0&&a<LIFE))return null;const g=q[4]||1,
  lam=.30*g*(.3+.7*(1-Math.exp(-a/.45)))*(1+.11*a),R=.62*Math.sqrt(g)*(a-.10*(1-Math.exp(-a/.10))),n=1.2+.14*a,k=TAU*n,
  S=.15*(q[3]??1)*(1-Math.exp(-a/.05))*Math.exp(-a/4.5)/Math.sqrt(1+R/.5)*(1-ss(LIFE-2,LIFE,a));
  return [q[1],q[2],R,S,lam*n,k,.16*k,-TAU*.22*a];};
/* all that are alive at T, against the origin o; more than MAX and the faintest are left out */
const PK={a:new Float32Array(MAX*8),n:0};
K.ringPack=(T,o=[0,0,0])=>{let L=[];for(const q of K.rings){const r=K.ringAt(q,T);if(r&&r[3]>2e-4)L.push(r);}if(L.length>MAX)L=L.sort((a,b)=>b[3]-a[3]).slice(0,MAX);
  PK.n=L.length;L.forEach((r,i)=>{PK.a.set(r,i*8);PK.a[i*8]=r[0]-o[0];PK.a[i*8+1]=r[1]-o[2];});return PK;};
/* the same sum as the one in the water's shader: how the water leans at x,z. For tests, and for things that float */
K.ringSlope=(x,z,T,px=0)=>{let sx=0,sz=0;for(const q of K.rings){const r=K.ringAt(q,T);if(!r)continue;const [cx,cz,R,S,w,k,c,p]=r,dx=x-cx,dz=z-cz,d=Math.hypot(dx,dz),u=(d-R)/w;if(u>=1||u<=-1)continue;
  const e=1-u*u,K1=(k-2*c*u)/w,f=S*e*e*Math.sin(u*(k-c*u)+p)*ss(0,2,d*K1)*(px?ss(1.5,4,TAU/(K1*px)):1),l=Math.max(d,1e-4);sx+=dx/l*f;sz+=dz/l*f;}return [sx,sz];};

/* the water is told about them each time it is drawn */
if(typeof hcBindWater==='function'){const hb=window.__bindWater||(window.__bindWater=hcBindWater);
  hcBindWater=function(){hb();const P=CUR&&CUR.P;if(!P||!P.u.uRingN)return;const G=R.G,q=K.ringPack(K.T,RO);G.uni(P,'uRingN',q.n);if(q.n)G.uni(P,'uRing',q.a);G.uni(P,'uCalm',cl(+val(K.calm,K.T)||0));};}

/* the drop itself: one droplet that jumps straight up again and one or two that fly aside */
const rnd=s=>{let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const drops=T=>{if(!K.ringDrops||!K.done||K.dry)return;K.rings.forEach((q,i)=>{const a=T-q[0],id='ring'+i+'@'+q[0];if(a<0||a>.12||K.done[id])return;K.done[id]=1;
  const E=K.C&&K.C.eye;if(E&&Math.hypot(E[0]-q[1],E[2]-q[2])>22)return;const y=K.water(q[1],q[2]);if(y<-1e8)return;const s=q[3]??1,col=hcsWater(q[1],q[2]);
  for(let j=0;j<K.ringDrops;j++){const n=(q[0]*1000|0)*31+j*977+i,b=rnd(n)*TAU,o=j?.22+.2*rnd(n+1):.03,up=(j?.8+.5*rnd(n+2):1.35+.35*rnd(n+3))*Math.sqrt(s);
    hcsAdd(q[1],y+.012,q[2],Math.cos(b)*o,up,Math.sin(b)*o,.55,(j?.008:.012)*(.7+.4*s),0,.9,5,col,.05,y-.02);}});};

/* hung on the kit: a shot's own rings and calm, and the droplets before each moment is moved on */
if(!K.ring0){K.ring0={begin:K.begin};const b0=K.begin;
  K.begin=(S,T0)=>{K.calm=S.calm||0;K.ringDrops=S.ringDrops??2;K.rings=[];if(S.rings)K.rings=typeof S.rings==='function'?S.rings(K)||[]:S.rings;return b0(S,T0);};}
/* the hand that lets the drops go sits in front of every moment. slow.js and speed.js make K.moment0 new when they are read again: speed.js then calls K.ringHang itself */
K.ringDrop=drops;
K.ringHang=()=>{const w=K.moment0?'moment0':'picture',m0=K[w];if(!m0||m0.drops)return;K[w]=(T,dt)=>{K.ringDrop(T);return m0(T,dt);};K[w].drops=true;};K.ringHang();

/* ---------- where the notes fall ----------
   plucks: [[time,pitch in Hz,strength],...]          (K.PLUCKS, from plucks.js)
   place, one of:
     {eye:[x,y,z],at:[x,y,z],fov}    the shot's own camera: the notes fall in its picture. near and far in metres from the
                                     eye (left out: from just inside the lower edge of the picture to four times that),
                                     side .78 how much of the picture's width is used, left/right the same in radians
     {quad:[nearLeft,nearRight,farRight,farLeft]}     four corners [x,z] as the camera sees them
     {x,z,wide,deep,yaw}             a rectangle round x,z; yaw is the way the camera looks
   opt: from,to   which part of the song (seconds)
        per 3     at most so many in any second, and never closer than gap .24 s: the clearest are kept
        low 144   nothing deeper than this: the lowest bin is the drum
        top 110   nothing stronger than this: that is the drum too
        soft .45  0: every pitch has one place, 1: anywhere
        room 1.0  metres between two rings at the near edge (more further off, in proportion)
        lead .03  the drop comes this much before the sound
        k 1       all of them stronger or fainter;  seed;  dry:true does not ask whether there is water */
K.harp=(plucks,place,opt={})=>{const o=Object.assign({from:-1e9,to:1e9,per:3,gap:.24,low:144,top:110,soft:.45,room:1,lead:.03,k:1,seed:1,size:1},opt);
  /* the clearest first, as long as there is time around them */
  const all=(plucks||[]).filter(p=>p[0]>=o.from&&p[0]<o.to&&p[1]>=o.low&&p[2]<o.top),keep=[];
  for(const p of all.slice().sort((a,b)=>b[2]-a[2])){let ok=true;for(const q of keep)if(Math.abs(q[0]-p[0])<o.gap){ok=false;break;}if(!ok)continue;
    const near=[...keep,p].filter(q=>Math.abs(q[0]-p[0])<1).map(q=>q[0]).sort((a,b)=>a-b);for(let i=0;i+o.per<near.length&&ok;i++)if(near[i+o.per]-near[i]<1)ok=false;if(ok)keep.push(p);}
  keep.sort((a,b)=>a[0]-b[0]);const info=K.harp.last={heard:all.length,kept:keep.length,lost:0,closest:null};if(!keep.length)return [];
  /* pitch 0 to 1: half by the note itself, half by its rank among the others, so that few notes still use all the water */
  const lg=keep.map(p=>Math.log2(p[1])),a=Math.min(...lg),b=Math.max(...lg),so=lg.slice().sort((x,y)=>x-y),pitch=lg.map(v=>{let lo=0,eq=0;for(const w of so){if(w<v-1e-9)lo++;else if(w<v+1e-9)eq++;}return b-a<.01?.5:.5*(v-a)/(b-a)+.5*(lo+eq/2)/so.length;});
  const st=keep.map(p=>p[2]).sort((x,y)=>x-y),ref=st[Math.floor(.8*(st.length-1))]||1;
  /* the water: at(u,v) with u 0 left to 1 right, v 0 near to 1 far */
  let at,scale=()=>1;const Q=place.quad;
  if(place.eye){const E=place.eye,A=place.at,ey=E.length>2,ez=E[ey?2:1],az=A[A.length>2?2:1],yaw=Math.atan2(-(az-ez),A[0]-E[0]),fov=place.fov||.7,hw=Math.atan(Math.tan(fov/2)*(place.aspect||1920/864))*(place.side??.78),l=place.left??-hw,r=place.right??hw;let n=place.near;
    if(!n){n=4;if(ey&&A.length>2){const y=place.y??K.water(E[0],ez),H=E[1]-(y>-1e8?y:K.gy(E[0],ez)),dn=fov/2-Math.atan2(A[1]-E[1],Math.hypot(A[0]-E[0],az-ez));if(H>0&&dn>.02)n=Math.max(1.5,1.2*H/Math.tan(Math.min(1.4,dn)));}}
    const f=place.far||n*4;at=(u,v)=>{const d=n*Math.pow(f/n,v),y=yaw-(l+(r-l)*u);return [E[0]+Math.cos(y)*d,ez-Math.sin(y)*d];};scale=v=>Math.pow(f/n,v);info.near=n;info.far=f;}
  else{let q=Q;if(!q){const y=place.yaw||0,f=[Math.cos(y),-Math.sin(y)],r=[Math.sin(y),Math.cos(y)],W=(place.wide||10)/2,D=(place.deep||10)/2,c=(i,j)=>[place.x+r[0]*W*i+f[0]*D*j,place.z+r[1]*W*i+f[1]*D*j];q=[c(-1,-1),c(1,-1),c(1,1),c(-1,1)];}
    at=(u,v)=>[0,1].map(i=>(q[0][i]*(1-u)+q[1][i]*u)*(1-v)+(q[3][i]*(1-u)+q[2][i]*u)*v);const n=Math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1])||1,f=Math.hypot(q[2][0]-q[3][0],q[2][1]-q[3][1]);scale=v=>cl(1+(f/n-1)*v,.6,4);}
  const wet=(x,z)=>{if(o.dry)return true;for(const [i,j] of [[0,0],[.5,0],[-.5,0],[0,.5],[0,-.5]])if(K.water(x+i,z+j)-K.gy(x+i,z+j)<.03)return false;return !(place.not||[]).some(c=>Math.hypot(x-c[0],z-c[1])<c[2]);};
  const out=[];keep.forEach((p,i)=>{let best=null,bs=-1e9;const n0=(p[0]*1000|0)+o.seed*7919;
    for(let j=0;j<60;j++){const w=Math.min(1,o.soft*(j<30?1:1+(j-30)/15)),mix=(q,r)=>cl(q*(1-w)+r*w),u=mix(pitch[i],rnd(n0+j*131+1)),v=mix(pitch[i],rnd(n0+j*173+7)),[x,z]=at(u,v);if(!wet(x,z))continue;
      /* how free the spot is, counted in rooms; older rings count less, but never for nothing */
      let free=9,bare=9;for(const q of out){const d=Math.hypot(x-q[1],z-q[2])/o.room;bare=Math.min(bare,d);free=Math.min(free,d*2/(scale(v)+q.v)*(1+Math.max(0,p[0]-o.lead-q[0]-LIFE)*.06));}
      const sc=Math.min(free,1.3)-(j<30?0:.25)-(bare<.8?3:0)-.9*Math.hypot(u-pitch[i],v-pitch[i]);if(sc>bs){bs=sc;best={x,z,v,free,bare};}}
    if(!best||best.bare<.5){info.lost++;return;}
    const s=cl(.42+.58*Math.sqrt(p[2]/ref),.5,1.3)*o.k,g=cl((1.22-.36*pitch[i])*Math.pow(scale(best.v),.25),.8,1.35)*o.size,q=[+(p[0]-o.lead).toFixed(3),+best.x.toFixed(3),+best.z.toFixed(3),+s.toFixed(2),+g.toFixed(2)];
    for(const e of out)info.closest=Math.min(info.closest??1e9,Math.hypot(e[1]-q[1],e[2]-q[2]));q.v=scale(best.v);out.push(q);});
  for(const q of out)delete q.v;info.rings=out.length;return out;};
return 'rings ready';
})()
