// her boots: one lands on the rail, then the other, then she turns on one foot with her back to the drop. Landings at .49, 1.12 and 2.37 s (51.00, 51.63, 52.88)
module.exports=require('../lib/railset.js')({veil:true,code:require('../lib/dryrock.js'),near:.10,shutter:1/80,cast:{kore:'kore_step'},page(X,{A,F,shot}){
 X.seat=s=>RS.seat(shot.a+s);
 X.cast=s=>({kore:RS.at(-1.0,s*30)});
 X.cam=s=>{const k=EASE(-.5,3.0,s);return X.ship(s,RS.mix([1.75,1.16,-2.75],[2.10,1.24,-2.72],k),RS.mix([2.86,1.13,-1.02],[2.86,1.21,-1.14],k),31)};
 X.before=s=>{DRYROCK('3.00');RAIL.at(s,X,1+.35*RS.drum(shot.a+s))}}});
