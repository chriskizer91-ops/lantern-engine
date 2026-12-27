// Kore skims the lake past the drowned altar, one wing at the water, the last sun standing in the arch behind her
const EV=require('../lib/evening.js');
const WK=require('../lib/wake.js'),VL=require('../lib/veil.js');
module.exports={mood:EV.silver(250,6.6,{mistY:24,mistH:10,mistB:1/1800,near:0}),film:{treeMul:1.2},near:.2,shutter:1/110,cast:{kore:'kore_glide'},scripts:['lib/shade.js','lib/flypath.js','lib/flecks.js','lib/wake.js','lib/veil.js'],code:EV.leaves({k:.2,c:[1.6,1.5,.9],from:6})+VL.air({},require('../lib/airfx.js')({moon:{r:.017,c:[3.6,3.4,2.8],halo:.16,cloud:.35},rays:{c:[.40,.44,.38],k:16,far:300}}))+WK.code({c:[.55,.72,.72]})
 // water leaves no depth behind: shadow and mist are worked out on its face, not on the lake bed and the drowned steps under it
 +"{const p0=F.post,a='vec3 Q=model[3].xyz+dir*far;';F.post=p0.replace(a,a+'float wq=(wkB.x-model[3].xyz.y)/min(dir.y,-1e-5);if(wkB.x>0.&&wq>0.&&wq<far){far=wq;Q=model[3].xyz+dir*wq;}');if(F.post===p0)console.error('no q');}"+require('../lib/dryrock.js')+VL.code({lit:true,air:true}),
setup:function(){SHADE.on('kore',{fill:[1.0,1.0,1.25],rim:2.1,rimC:[1.4,1.10,.72],thru:.8,thruC:[1.6,.34,.26]});VEIL.on('kore')},
page(X,{A}){const D=Math.PI/180,w=A.waterY(13980,24796),q=70*D,x=13980+13*Math.sin(q),z=24796-13*Math.cos(q);
 const P=FLYPATH({x,z,at:1.2,az:s=>340+12*(EASE(-.2,2.6,s)-.5),v:15,y:s=>w+1.20-.70*EASE(.0,.95,s)+.60*EASE(1.6,2.9,s)});X.P=P;
 X.cast=s=>({kore:P.cast(s,(s+3.1)*30)});
 const amp=s=>EASE(.1,1.1,s)*(1-.75*EASE(1.6,2.7,s));                    // how close to the water she is
 FLECKS.add('spray',{n:3600,shape:'dot',color:[.9,1.05,1.05],glow:[.10,.135,.135],vary:.45,place:(i,s,R,o)=>{const N=3600,e=-.3+3.*(i+R(i))/N,t=s-e,big=R(i,1)<.2,hem=R(i,14)<.35,life=big?.7+.5*R(i,2):.25+.5*R(i,2);if(t<=0||t>life)return;
   const a=amp(e);if(R(i,3)>a*1.05)return;const p=P(e),k=(1-Math.exp(-t*2))/2,out=(big?.6+2.6*R(i,4):.2+2.6*R(i,4)*R(i,5))*(R(i,15)<.25?-.7:1),up=big?1.6+2.4*R(i,6):.5+2.4*R(i,6),f=big?2.5+4*R(i,7):3+8*R(i,7)*R(i,8);
   const y=w+.02+up*t-4.9*t*t;if(y<w-.01)return;const q=P.at(e,[(hem?.05+.5*(R(i,9)-.5):.80+.2*(R(i,9)-.5))+out*k,0,(hem?-.75:.28)+.3*(R(i,10)-.5)+f*k],p);o.x=q[0];o.y=y;o.z=q[2];
   o.size=.5*(big?.004+.008*R(i,12)*R(i,16):.002+.004*R(i,12))*Math.min(1,t*25)*Math.min(1,(life-t)*6);const d=Math.exp(-t*2);o.vel=[p.r[0]*out*d+p.f[0]*f*d,up-9.8*t,p.r[2]*out*d+p.f[2]*f*d]}});
 X.before=s=>{DRYROCK((w+1.5).toFixed(2));FLECKS.at(s);const p=P(s);WAKE.at({x:p.x,y:w,z:p.z,f:p.f,v:15,amp:amp(s)})};
 const K=[[0,2.6,-.25,-2.9,0,.1,.9,44],[1.2,3.6,-.40,0,0,.15,.1,40],[2.6,3.4,-.2,2.3,0,.1,-.3,40]];
 X.cam=s=>{const k=SMO(K,s,.6),c=P.cam(s,[k[0],k[1],k[2]],[k[3],k[4],k[5]],k[6],-.03);c.y=Math.max(c.y,w+.40);return c};
 FLECKS.eye=X.cam;FLECKS.shut=1/110/2.5;
}};
