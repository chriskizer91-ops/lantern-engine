// Draws the pictures of a driving film:  node render.js apesanteur ../out/song/song.json ../out/apesanteur [--workers 3] [--size 1920x864] [--shots a,b] [--slow 24]
// --slow 24: the slow camera (slow.js), every picture is the sum of 24 moments. Without it the film decides.
// Every shot is drawn on its own, from its own beginning, so workers share them out and a stopped run carries on:
// a shot whose pictures are all there is left alone. Pictures are 00000.jpg ... at 30 a second.
const {open}=require('./studio'),fs=require('fs'),path=require('path');
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1];};
const workers=+opt('workers',2),[W,H]=opt('size','1920x864').split('x').map(Number),only=opt('shots',''),quality=opt('quality','high'),slow=+opt('slow',0),piece=+opt('piece',0),q=+opt('jpeg',.96),fps=30;
const [film,song,out]=A;if(!out){console.log('node render.js <film> <song.json> <out folder>');process.exit(1);}
const dir=path.join(out,'pictures');tails=path.join(out,'tails');fs.mkdirSync(dir,{recursive:true});
/* fade:.7 in a shot: it goes on so many seconds under the beginning of the next one. Those pictures lie in 'tails', finish.py melts them together */
const name=(i,cut=1e9)=>path.join(i<cut?dir:tails,String(i).padStart(5,'0')+'.jpg');
const hits=JSON.parse(fs.readFileSync(song)).hits.low.map(h=>[+h[0].toFixed(3),+h[1].toFixed(3)]),read=f=>fs.readFileSync(path.join(__dirname,'films',f+'.js'),'utf8'),code=[read(film)];
/* a film that begins with  /* on other  is a new version of that film: the other one is read first */
for(let m;m=code[0].match(/^\/\* on (\w+)/);)code.unshift(read(m[1]));

let todo=null,total=0,done=0,t0=0;const say=s=>console.log(new Date().toISOString().slice(11,19)+' '+s);
const list=async g=>JSON.parse(await g.ev('JSON.stringify(K.SHOTS.map(s=>[s.id,Math.ceil(s.a*30-1e-6),Math.ceil(s.b*30-1e-6)+Math.round((s.fade||0)*30),Math.ceil(s.b*30-1e-6)]))'));
const missing=([,,,m0,m1,cut])=>{for(let i=m0;i<m1;i++)if(!fs.existsSync(name(i,cut)))return true;return false;};
/* --piece 120: a long shot is shared out in pieces of about so many pictures */
const pieces=([id,a,b,cut])=>{const n=piece?Math.max(1,Math.round((b-a)/piece)):1;return Array.from({length:n},(_,k)=>[id,a,b,a+Math.round((b-a)*k/n),a+Math.round((b-a)*(k+1)/n),cut]);};
/* the brightness the eye had settled on after every picture: a shot that goes on tomorrow goes on with the same eye */
const eyes=path.join(out,'eye.txt'),eyeAt=i=>{try{const l=fs.readFileSync(eyes,'utf8').split('\n').filter(l=>l.startsWith(i+' ')).pop();return l?+l.split(' ')[1]:0;}catch(e){return 0;}};
async function shot(g,[id,a,b,m0,m1,cut]){const at=i=>name(i,cut);
  /* the first missing picture. If the shot was stopped halfway, the truck drives there unseen and the eye opens just before */
  let m=m0;while(m<m1&&fs.existsSync(at(m)))m++;while(m1>m&&fs.existsSync(at(m1-1)))m1--;if(m>=m1)return;
  const late=m-a>2&&await g.ev('!!K.hush'),known=late&&fs.existsSync(at(m-1))?eyeAt(m-1<cut?m-1:'t'+(m-1)):0,peek=known?2:40,from=late?m:a;await g.ev('K.hush&&K.hush(false);1');
  const r=JSON.parse(await g.ev(`K.dry=false;JSON.stringify(K.begin(K.SHOTS.find(s=>s.id===${JSON.stringify(id)}),${a}/30))`));
  for(let i=a-r.warm;i<from;i++)await g.ev(`${late?`K.hush(${i<m-peek?true:"'peek'"});`:''}K.picture(${i}/30);1`);
  if(late)await g.ev(`${known?`K.eyeSet(${known});`:''}K.hush(false);1`);
  for(let i=from;i<m1;i++){const d=await g.ev(`K.grab(${i}/30,${q})`),buf=Buffer.from(d.split(',')[1],'base64');if(buf.length<3000)throw Error('empty picture '+i);fs.writeFileSync(at(i)+'.new',buf);fs.renameSync(at(i)+'.new',at(i));done++;const e=await g.ev('K.eyeNow?K.eyeNow():0');if(e)fs.appendFileSync(eyes,(i<cut?i:'t'+i)+' '+e+'\n');}}
async function worker(n){
  let g=null,fails=0;
  for(;;){
    if(!g){g=await open({W,H,quality,log:s=>say('worker '+n+': '+s)});if(slow)await g.ev('K.slow='+slow+';1');for(const c of code)await g.ev(c);await g.ev('K.hits='+JSON.stringify(hits)+';1');
      if(!todo){fs.writeFileSync(path.join(out,'show.json'),await g.ev('JSON.stringify(Object.assign({shots:K.SHOTS.map(s=>[s.id,s.a,s.b,s.fade||0])},K.WORDS))'));todo=(await list(g)).filter(s=>!only||only.split(',').includes(s[0]));if(!only&&todo.some((s,i)=>i&&s[1]!==todo[i-1][3]))throw Error('the shots do not join up');if(todo.some(s=>s[2]>s[3]))fs.mkdirSync(tails,{recursive:true});todo=todo.flatMap(pieces).filter(missing);total=todo.reduce((k,s)=>{for(let i=s[3];i<s[4];i++)k+=!fs.existsSync(name(i,s[5]));return k;},0);t0=Date.now();say(`${todo.length} shots, ${total} pictures to draw`);todo.sort((a,b)=>(b[4]-b[3])-(a[4]-a[3]));}}
    const s=todo.shift();if(!s)break;const t=Date.now();
    try{await shot(g,s);const k=(Date.now()-t0)/1000/done;say(`${s[0]} ${s[3]}-${s[4]-1} in ${((Date.now()-t)/1000).toFixed(0)} s; ${done}/${total}, about ${Math.round((total-done)*k/60)} min left`);}
    catch(e){say('worker '+n+' stumbled in '+s[0]+': '+String(e).slice(0,300));if(++fails>4)throw e;todo.push(s);try{await g.close();}catch(e){}g=null;}
  }
  if(g)await g.close();}
/* the first one finds out what there is to do, then the others join */
(async()=>{const all=[worker(0)];while(!todo)await Promise.race([new Promise(r=>setTimeout(r,300)),all[0]]);for(let i=1;i<Math.min(workers,todo.length);i++)all.push(worker(i));await Promise.all(all);say('all drawn');})().catch(e=>{console.error(e);process.exit(1);});
