// Io and Kore at the rail, seen from outside the ship and ahead of them, the red light on their faces; the dolly slides aft towards them
module.exports=require('../lib/railset.js')({veil:true,cast:{kore:'kore_rail',io:'io_rail'},page(X,{A,F,shot}){
 X.seat=s=>RS.seat(shot.a+s);
 X.cast=s=>({kore:RS.hold(-1.0,(s+.15)*30),io:RS.hold(.12,(s+.1)*30)});
 X.cam=s=>{const k=EASE(-.6,3.2,s);return X.ship(s,RS.mix([5.35,1.50,2.05],[4.75,1.42,1.30],k),RS.mix([2.47,1.20,-.46],[2.47,1.27,-.52],k),25.5)};
 X.before=s=>RAIL.at(s,X,1+.35*RS.drum(shot.a+s))}});
