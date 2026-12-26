/* A lamp in the shape of a ring (type 3, put in by studio.js) shone back from the place on the ring nearest to the ground, so its shine on wet
   ground was one white blob. Now the shine comes from the place that is really seen in the mirror; and on very smooth things it is left to the
   ring's own mirror picture (light.js draws that sharp), so it is not there twice. */
module.exports=r=>{
  r("if(type==3){vec3 q=s.P-Lc,","if(type==3){vec3 rd=reflect(-s.V,s.N),re;float rt=0.;{vec3 oc=Lc-s.P;float tc=dot(oc,rd),b2=dot(oc,oc)-tc*tc;rt=max(tc-sqrt(max(C.w*C.w-b2,0.)),.1);for(int i=0;i<3;i++){vec3 q=s.P+rd*rt-Lc;q-=C.xyz*dot(q,C.xyz);re=Lc+q*(C.w/max(length(q),1e-4))-s.P;rt=max(dot(re,rd),.1);}}\n    float rl=length(re),rk=smoothstep(.10,.34,s.rough);Surf sg=s;sg.diff=vec3(0.);sg.trans=0.;sg.spec*=rk;sg.clear*=rk;s.spec=0.;s.clear=0.;vec3 gl=vec3(0.);if(rl<r){float w=saturate(1.-pow(rl/r,4.));gl=brdfL(sg,re/rl,col*w*w/(rl*(1.+.6*rl/max(C.w,.1))+.12),.05);}\n    vec3 q=s.P-Lc,");
  r("c+=.5*brdfL(s,v2/b,col*u*u/(b*(1.+.6*b/max(C.w,.1))+.12),.04);}return c;","c+=.5*brdfL(s,v2/b,col*u*u/(b*(1.+.6*b/max(C.w,.1))+.12),.04);}return c+gl;");
};
