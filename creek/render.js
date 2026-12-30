// Draws the pictures of a creek film:  node creek/render.js breath out/creek/breath [--workers 3] [--threads 2] [--ss 1.5] [--size 1920x1080] [--shots a,b] [--every 1] [--dir pictures]
// The film is cut into pieces of two seconds; a worker begins the shot, runs it up to its piece without drawing, and draws. The same picture comes
// out whoever draws it. Pictures that are there already are left alone, so a stopped run carries on. Pictures: 00000.jpg ... at 30 a second.
const {open,film}=require('./studio'),fs=require('fs'),path=require('path');
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1];};
const workers=+opt('workers',3),threads=+opt('threads',2),ss=+opt('ss',1.5),[W,H]=opt('size','1920x1080').split('x').map(Number),only=opt('shots',''),every=+opt('every',1),sub=opt('dir','pictures'),q=+opt('jpeg',.97),PIECE=+opt('piece',60);
const [name,out]=A;if(!out){console.log('node creek/render.js <film> <out folder>');process.exit(1);}
const dir=path.join(out,sub);fs.mkdirSync(dir,{recursive:true});const file=i=>path.join(dir,String(i).padStart(5,'0')+'.jpg'),say=s=>console.log(new Date().toISOString().slice(11,19)+' '+s);
let todo=null,total=0,done=0,t0=0;const code=film(name);
async function worker(n){let g=null,fails=0;for(;;){
  if(!g){g=await open({W,H,ss,threads,log:s=>say('worker '+n+': '+s)});await g.ev(code);
    if(!todo){const L=JSON.parse(await g.ev('JSON.stringify(K.SHOTS.slice().sort((a,b)=>a.a-b.a).map(s=>[s.id,Math.ceil(s.a*30-1e-6),Math.ceil(s.b*30-1e-6)]))'));fs.writeFileSync(path.join(out,'shots.json'),JSON.stringify(L));
      if(!only&&L.some((s,i)=>i&&s[1]!==L[i-1][2]))throw Error('the shots do not join up: '+JSON.stringify(L));todo=[];
      for(const [id,a,b] of L){if(only&&!only.split(',').includes(id))continue;for(let p=a;p<b;p+=PIECE){const l=[];for(let i=p;i<Math.min(b,p+PIECE);i++)if((i-a)%every===0&&!fs.existsSync(file(i)))l.push(i);if(l.length)todo.push([id,a,l]);}}
      total=todo.reduce((k,t)=>k+t[2].length,0);t0=Date.now();say(`${todo.length} pieces, ${total} pictures to draw`);}}
  const t=todo.shift();if(!t)break;const [id,a,l]=t;
  try{await g.ev(`K.begin(${JSON.stringify(id)})`);let at=a;for(const i of l){if(i>at)await g.ev(`for(let j=${at};j<${i};j++)K.run(j);1`);const d=await g.ev(`K.jpeg(${i},${q})`);at=i+1;const buf=Buffer.from(d.split(',')[1],'base64');if(buf.length<4000)throw Error('empty picture '+i);fs.writeFileSync(file(i)+'.'+n,buf);fs.renameSync(file(i)+'.'+n,file(i));done++;}
    const k=(Date.now()-t0)/1000/done;say(`${id} to ${l[l.length-1]}; ${done}/${total}, ${k.toFixed(2)} s a picture, about ${Math.round((total-done)*k/60)} min left`);}
  catch(e){say('worker '+n+' stumbled in '+id+': '+String(e).slice(0,600));if(++fails>3)throw e;todo.push(t);try{await g.close();}catch(e){}g=null;}}
  if(g)await g.close();}
(async()=>{const all=[worker(0)];while(!todo)await Promise.race([new Promise(r=>setTimeout(r,300)),all[0]]);for(let i=1;i<Math.min(workers,todo.length);i++)all.push(worker(i));await Promise.all(all);say('all drawn');})().catch(e=>{console.error(e);process.exit(1);});
