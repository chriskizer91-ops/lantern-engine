// makes home-isle-director.html (the built page) and kit/patched/*.js (the witch files) with the extra handles, nothing else changed
const fs=require('fs');const P=require('./kit/patches.cjs');let s=fs.readFileSync('/home/user/chriskizer91-ops/altars-of-thariea-/build/home-isle.html','utf8');
fs.mkdirSync('kit/patched',{recursive:true});const F={};for(const f of fs.readdirSync('src'))F[f]=fs.readFileSync('src/'+f,'utf8');
for(const [f,a,b,n] of P){const k=F[f].split(a).length-1;if(k!==n)throw new Error(f+' expected '+n+' found '+k+': '+a.slice(0,80));F[f]=F[f].split(a).join(b);}
for(const f in F)fs.writeFileSync('kit/patched/'+f,F[f]);
for(const [v,f] of [['uM','jester_kit.js'],['dM','io_plus.js']]){const m=new RegExp('[,; ]'+v+'=([`"\'])').exec(s);let i=m.index+m[0].length,q=m[1],j=i;while(s[j]!==q){if(s[j]==='\\')j++;j++;}s=s.slice(0,i-1)+JSON.stringify(F[f]).replace(/<\/script/g,'<\\/script')+s.slice(j+1);}
fs.writeFileSync('home-isle-director.html',s);console.log('ok',s.length);
