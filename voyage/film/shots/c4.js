// She pulls out of the dive over the turquoise bay: head first out of the evening sky, the ship small behind her, the cliffs in blue shade with the last sun on their edges;
// she opens her arms (arrives on 64.9 to 65.05), levels out a hand's breadth above the waves, her veiled face to us, tears the water open and sweeps past the lens
const DV=require('../lib/divelight.js');
const S=module.exports=require('../lib/railset.js')({az:232,el:8,code:DV.code()+'window.RAILDRESS={sunP:[1.9,.86,.86],fillP:[.48,.33,.46]};',moodx:{gain:.95,mistB:0,hazeB:1/40000,cloudCool:[.19,.142,.275],top:.30},near:.15,shutter:1/140,cast:{kore:'kore_dive'},page(X,{A,F,shot}){
 const f=s=>(s+2.53)*30,D=Math.PI/180,az=250,P=[38170,1.75,24590];
 // Q: the seat that puts her middle over P when she has levelled out (step 126), flying to the compass az
 const fx=Math.sin(az*D),fz=-Math.cos(az*D),yaw=Math.atan2(-fz,fx),m0=RS.toShip(CAST.all.kore.middle(126,6),-1.0),w0=RS.world({x:0,y:0,z:0,yaw},m0),Q={x:P[0]-w0[0],y:P[1]-w0[1],z:P[2]-w0[2],yaw};
 const her=s=>RS.world(Q,RS.toShip(CAST.all.kore.middle(f(s),6),-1.0)),amp=s=>EASE(1.05,1.75,s);
 X.seat=s=>({...RS.seat(shot.a),x:38320-7*s,y:132,z:24497+1.8*s});
 X.cast=s=>({kore:RS.free(Q,-1.0,f(s))});
 // offset from her middle: the way she flies, up, to her right; what it looks at; fov
 const K=[[-1,4.6,-5.0,-2.6,1.6,-1.0,1.3,41],[0,3.6,-3.2,-2.1,1.0,-.8,1.0,41],[.85,2.9,-1.35,-1.8,.4,-.30,.25,42],[1.5,2.5,-.10,-1.2,.05,.0,-.05,44],[2.05,1.70,.10,-1.42,-.2,.05,-.0,45],[2.55,.45,.22,-1.72,-.85,.05,.0,46],[3.3,-1.2,.45,-1.95,-1.8,.1,0,46]];
 X.cam=s=>{const m=RS.toShip(CAST.all.kore.middle(f(s),6),-1.0),k=SMO(K,s,.42);return RS.cam(Q,[m[0]+k[0],m[1]+k[1],m[2]+k[2]],[m[0]+k[3],m[1]+k[4],m[2]+k[5]],k[6],0)};
 // drops torn off the water under her hands and hem
 if(!FLECKS.all.spray)FLECKS.add('spray',{n:3600,shape:'dot',color:[1.5,1.7,1.8],glow:[.22,.26,.30],vary:.45,place:(...a)=>window.SPRAY(...a)});
 const N=3600;window.SPRAY=(i,s,R,o)=>{const e=.9+2.0*(i+R(i))/N,t=s-e,big=R(i,1)<.2,life=big?.7+.5*R(i,2):.25+.5*R(i,2);if(t<=0||t>life||R(i,3)>amp(e)*1.05)return;
   const p=her(e),k=(1-Math.exp(-t*2))/2,side=R(i,14)<.3?0:R(i,14)<.65?1:-1,out=(big?.6+2.6*R(i,4):.2+2.6*R(i,4)*R(i,5))*(side||(R(i,15)-.5)),up=big?1.6+2.6*R(i,6):.5+2.6*R(i,6),fw=big?2.5+4*R(i,7):3+9*R(i,7)*R(i,8);
   const y=-.12+up*t-4.9*t*t;if(y<-.2)return;const a=side*(.55+.35*R(i,9))+out*k,b=(side?.15:-.8)+.5*(R(i,10)-.5)+fw*k;o.x=p[0]+fx*b-fz*a;o.y=y;o.z=p[2]+fz*b+fx*a;
   o.size=(big?.005+.010*R(i,12)*R(i,16):.0025+.005*R(i,12))*Math.min(1,t*25)*Math.min(1,(life-t)*6);const d=Math.exp(-t*2);o.vel=[-fz*out*d+fx*fw*d,up-9.8*t,fx*out*d+fz*fw*d]};
 FLECKS.eye=X.cam;FLECKS.shut=1/140/2.5;
 DIVE.solid(CAST.all.kore,.75);
 X.before=s=>{RAIL.at(s,X,0);FLECKS.at(s);const m=RS.world(Q,RS.toShip(CAST.all.kore.middle(f(s),3),-1.0)),q=X.seat(s);DIVE.set({rock:[.84,.88,1.68],wave:[P[0],P[2],.55,1],her:[...m,2.7],ship:[q.x,q.y+4,q.z,34],mark:[m[0],m[2],fx,fz],wake:[amp(s),14,.4,0]})};
 X.after=s=>DIVE.shadow(RS.world(Q,RS.toShip(CAST.all.kore.middle(f(s),3),-1.0)),3.2)}});
S.scripts.push('lib/divelight.js','lib/flecks.js');
