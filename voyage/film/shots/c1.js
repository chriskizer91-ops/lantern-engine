// Kore on the rail with her back to the drop. The lens climbs as her arms rise, so the horizon and the sun climb up behind her; she leans, and goes
module.exports=require('../lib/railset.js')({veil:true,code:require('../lib/dryrock.js'),near:.2,cast:{kore:'kore_stand',io:'io_watch'},page(X,{A,F,shot}){
 X.seat=s=>RS.seat(shot.a+s);
 X.cast=s=>({kore:RS.at(-1.0,s*30),io:RS.hold(1.75,s*30)});
 const K=[[-1,1.10,1.20,-4.55,2.62,1.86,-1.2,39],[1.2,1.10,1.28,-4.45,2.62,1.92,-1.2,39],[3.4,1.20,2.05,-4.15,2.72,2.05,-1.2,40],[4.6,1.25,2.25,-4.05,2.92,2.00,-1.2,40],[5.4,1.28,2.28,-4.00,3.08,1.92,-1.2,40]];
 X.cam=s=>{const k=SMO(K,s,.8);return X.ship(s,k.slice(0,3),k.slice(3,6),k[6])};
 X.before=s=>{DRYROCK('3.00');RAIL.at(s,X,1+.35*RS.drum(shot.a+s))}}});
