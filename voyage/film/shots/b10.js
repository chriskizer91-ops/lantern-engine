// Io close, from behind her left shoulder: the sun stands in front of her face under the brim, she turns to us and smiles
module.exports=require('../lib/railset.js')({code:require('../lib/dryrock.js'),near:.12,cast:{io:'io_close'},page(X,{A,F,shot}){
 X.seat=s=>RS.seat(shot.a+s);
 X.cast=s=>({io:RS.hold(.12,(s+.2)*30)});
 X.cam=s=>{const k=EASE(-.6,3.2,s);return X.ship(s,RS.mix([2.02,1.33,-1.62],[2.22,1.37,-1.42],k),RS.mix([2.60,1.42,.10],[2.62,1.44,.10],k),26)};
 X.before=s=>{DRYROCK('3.00');RAIL.at(s,X,1+.35*RS.drum(shot.a+s))}}});
