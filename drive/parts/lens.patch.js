// What parts/lens.js needs changed inside the game's renderer. Both changes draw nothing by themselves: without lens.js the picture is the same to the bit.
module.exports=r=>{
  // the lens stands between the finished light and the glow round bright things: R.lens(S) may change the picture there, or keep it back (true) while it adds up several
  r('const Pb = G.use(this.P.bdown);','if(this.lens&&this.lens(S))return;const Pb = G.use(this.P.bdown);');
  // mirrors also say how far away the thing they show is (as 1/metres, 0 the sky), so that a reflection can be out of focus
  r('o=vec4(min(col,vec3(60.)),1.0);','o=vec4(min(col,vec3(60.)),huv.x>=0.0?1.0/max(hitT,.1):0.0);');
};
