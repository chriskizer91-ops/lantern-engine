// What parts/lens.js needs changed inside the game's renderer. The first two draw nothing by themselves; the third clears ghosts out of a day sky.
module.exports=r=>{
  // the lens stands between the finished light and the glow round bright things: R.lens(S) may change the picture there, or keep it back (true) while it adds up several
  r('const Pb = G.use(this.P.bdown);','if(this.lens&&this.lens(S))return;const Pb = G.use(this.P.bdown);');
  // mirrors also say how far away the thing they show is (as 1/metres, 0 the sky), so that a reflection can be out of focus
  r('o=vec4(min(col,vec3(60.)),1.0);','o=vec4(min(col,vec3(60.)),huv.x>=0.0?1.0/max(hitT,.1):0.0);');
  // a trunk that passes in front of a day sky leaves no copies of itself in it: pure sky keeps little of the picture before (not at night: stars want the averaging)
  r('float a=clamp(.1*wmax*1.3/max(scale*scale*.6+.4,1.0),.035,.2)+saturate(speed/40.)*.12;','float a=clamp(.1*wmax*1.3/max(scale*scale*.6+.4,1.0),.035,.2)+saturate(speed/40.)*.12;if(nd>=.999999)a=max(a,.6*smoothstep(.05,.15,mu.x));');
};
