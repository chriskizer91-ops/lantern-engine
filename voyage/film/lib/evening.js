// The burning evening of the flight shots (d1, d2, d3): deep blue overhead, fire at the horizon, gold through the leaves, cool shade. Richer than lib/look.js "after".
//   const EV=require('../lib/evening.js');  mood:EV.mood(az,el,{…})   code:EV.leaves({k,c})+…     leaves: sun through leaves and water when we look towards it
const L=require('./look.js').moods;
const base={...L.ember.mood,sunC:[2.75,1.30,.50],shadeC:[.20,.26,.52],gain:1.0,contrast:1.15,sat:1.10,zen:[.012,.032,.130],midCool:[.055,.080,.22],midWarm:[.74,.21,.075],hazeCool:[.15,.17,.34],hazeWarm:[.90,.30,.10],hazeB:1/26000,
 glow:[1.5,.52,.15],cloudCool:[.24,.13,.25],cloudWarm:[1.65,.50,.17],cloudShade:[.038,.040,.110],cirrus:[.42,.14,.13],clouds:.25,dusk:1.0,top:.36,calm:.70,calm2:.70,seaShade:[.34,.42,.66],seaSun:[1.25,.86,.62]};
// every place its own colour: gold = green and gold wood under a deep blue-green sky (d1), silver = turquoise and silver water, pale sun (d2, d3)
const gold={gain:.92,contrast:1.20,sunC:[2.55,1.66,.60],shadeC:[.17,.31,.42],zen:[.006,.036,.095],midCool:[.030,.095,.170],midWarm:[.150,.200,.185],hazeCool:[.075,.17,.26],hazeWarm:[.62,.40,.14],warmPow:4,glow:[1.45,.84,.26],cloudCool:[.10,.17,.23],cloudWarm:[1.05,.68,.25],cloudShade:[.020,.044,.075],cirrus:[.20,.20,.15],calm:.30,calm2:.30,sat:1.12};
const silver={gain:.86,contrast:1.20,sunC:[1.80,1.74,1.46],shadeC:[.11,.29,.39],zen:[.004,.040,.080],midCool:[.018,.105,.145],midWarm:[.13,.27,.28],hazeCool:[.050,.155,.200],hazeWarm:[.40,.50,.46],glow:[.92,.90,.74],cloudCool:[.065,.165,.205],cloudWarm:[.82,.86,.78],cloudShade:[.010,.046,.066],cirrus:[.10,.19,.20],seaShade:[.24,.52,.60],seaSun:[1.0,1.1,1.02],calm:.6,calm2:.6,sat:1.14};
exports.gold=(az,el,o={})=>({az,el,mood:{...base,...gold,...o}});exports.silver=(az,el,o={})=>({az,el,mood:{...base,...silver,...o}});
// green:k  turns the pink crowns of the great wood to green and gold (only farther than `from` metres)
exports.green=(k=.8,from=6)=>`
{const p0=F.post,mark='float Y=dot(col,vec3(.26,.65,.09));';F.post=p0.replace(mark,()=>\`if(!isSky&&!onSea&&far>${from.toFixed(1)}){float mg=clamp((min(col.r,col.b*3.0)-col.g*1.02)/max(col.r,.001)*3.,0.,1.)*${k.toFixed(3)}*smoothstep(${from.toFixed(1)},${(from+3).toFixed(1)},far);float yy=dot(col,vec3(.30,.62,.08));col=mix(col,yy*vec3(1.02,1.10,.34),mg);}
  \`+mark);if(F.post===p0)console.error('no green');}
`;
// sunbox: the sun reaches into this box even when a ridge stands before it: {c:[x,y,z],h:[half sizes],k,soft}
exports.sunbox=(b)=>`
{const p0=F.post,mark='shadow*=mix(1.,1.-filmCloud(Q)';F.post=p0.replace(mark,()=>\`{vec3 eb=abs(Q-vec3(${b.c.map(x=>x.toFixed(2)).join(',')}))-vec3(${b.h.map(x=>x.toFixed(2)).join(',')});shadow=max(shadow,${(b.k??1).toFixed(3)}*(1.-smoothstep(0.,${(b.soft??4).toFixed(2)},max(eb.x,max(eb.y,eb.z)))));${b.her?`shadow=max(shadow,${b.her.toFixed(2)}*(1.-smoothstep(.72,.96,col.g/max(col.r,.001)))*(1.-smoothstep(9.,13.,far)));`:''}${b.tint?`{${b.shafts?`float sx=Q.x+Q.y*.16,sa=texture2D(filmWind,vec2(sx/37.,.37)).r*.7+texture2D(filmWind,vec2(sx/12.5,.71)).g*.3,sh=mix(${b.shafts[0].toFixed(3)},${b.shafts[1].toFixed(3)},smoothstep(.40,.60,sa));`:'float sh=1.;'}float iw=(1.-smoothstep(0.,2.,max(eb.x,max(eb.y,eb.z))))*smoothstep(${(b.blue||[.92,1.08]).map(x=>x.toFixed(2)).join(',')},col.b/max(col.r,.001))*smoothstep(.86,.98,col.g/max(col.r,.001)),il=dot(col,vec3(.3,.6,.1));float ct=clamp(pow(il/${(b.piv??.55).toFixed(2)},${(b.hard??0).toFixed(2)}),.12,1.7)*sh,fo=0.;col*=mix(vec3(1.),mix(vec3(${b.tint.map(x=>x.toFixed(3)).join(',')}),vec3(.90,1.02,1.03),fo)*ct,iw);${b.foam?'col*=mix(vec3(1.),vec3(.84,1.,1.04),(1.-smoothstep(0.,2.,max(eb.x,max(eb.y,eb.z))))*smoothstep(.86,.98,col.g/max(col.r,.001)));':''}}`:''}}
    \`+mark);if(F.post===p0)console.error('no sunbox');}
`;
exports.base=base;exports.mood=(az,el,o={})=>({az,el,mood:{...base,...o}});
exports.leaves=(o={})=>{const from=o.from??0;const v=a=>'vec3('+a.map(x=>(+x).toFixed(4)).join(',')+')';return `
{const p0=F.post,mark='float Y=dot(col,vec3(.26,.65,.09));';F.post=p0.replace(mark,()=>\`if(!isSky&&!onSea){float mu=max(0.,dot(dir,sunDir));float g=smoothstep(.02,.22,max(col.r,col.g));col+=col*${v(o.c||[2.4,1.15,.30])}*${(o.k??.9).toFixed(3)}*pow(mu,${(o.p??3).toFixed(2)})*(.25+.75*shadow)*g${from?`*smoothstep(${from.toFixed(1)},${(from*2).toFixed(1)},far)`:''};}
  \`+mark);if(F.post===p0)console.error('no leaves');}
`};
