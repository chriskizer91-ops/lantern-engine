// Kore from below and outside: she leans over the rail and looks down past us into the drop
module.exports=require('../lib/railset.js')({veil:true,near:.12,cast:{kore:'kore_rail'},page(X,{A,F,shot}){
 X.seat=s=>RS.seat(shot.a+s);
 X.cast=s=>({kore:RS.hold(-1.0,(s+2.3)*30)});
 X.cam=s=>{const k=EASE(-.6,3.2,s);return X.ship(s,RS.mix([4.42,.72,-.22],[4.12,.90,-.38],k),RS.mix([2.60,1.50,-1.10],[2.66,1.27,-1.14],k),29)};
 X.before=s=>RAIL.at(s,X,1+.35*RS.drum(shot.a+s))}});
