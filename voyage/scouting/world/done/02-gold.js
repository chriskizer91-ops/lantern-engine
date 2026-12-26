const look=req('look.js'),shots=req('shots.js');
if(S.f){try{await S.f.close()}catch(e){}}
S.f=await start({W:960,H:408,film:{treeMul:3},code:look(look.moods.golden).code});const f=S.f;log('load',f.load,f.errs);
for(const k of ['high','leaf','snow','coast','fen','keep']){const a=Date.now();const r=await f.shot(shots[k],'gold-'+k+'.jpg',{n:5});log(k,Date.now()-a,r)}
log(f.errs);
