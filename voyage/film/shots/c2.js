// the hush: her feet leave the rail; a third of the real speed. The lens falls beside her, the ship's side slides up and out
module.exports=require('../lib/railset.js')({veil:true,near:.2,shutter:1/110,cast:{kore:'kore_fall',io:'io_watch'},page(X,{A,F,shot}){
 const R=.80/(shot.b-shot.a);   // real seconds in a second of film
 X.seat=s=>RS.seat(shot.a+s*.34);
 X.cast=s=>({kore:RS.at(-1.0,s*R*120),io:RS.hold(1.75,(5.23+s*.4)*30)});
 X.cam=s=>{const m=RS.toShip(CAST.all.kore.middle(s*R*120,14),-1.0),k=EASE(-.4,2.6,s),c=RS.mix([1.75,-.62,-2.35],[1.45,-.40,-2.55],k);return X.ship(s,[m[0]+c[0],m[1]+c[1],m[2]+c[2]],[m[0]-.28,m[1]+.10,m[2]+.15],42)};
 X.before=s=>RAIL.at(s,X,1)}});
