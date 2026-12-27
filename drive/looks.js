/* HIGH COUNTRY: the light. Load it before (or paste it into) the film; every name goes into K.LOOKS.
   All eight have been seen in the game, in films/high_country.js.

   In a shot:  look:{like:'hc_rose',sunDir:[-.84,.055]}   sunDir is [yaw, height] in radians. Always give your own yaw.

   WHAT THE NUMBERS DO                                                                                              safe range
   base       which of the game's hours fills in what is left out (day, golden, night)
   night      0 day ... 1 night. Over .6 the sun turns into a moon, the clouds go dark blue. Keep .915 for night: at .92 and over
              water stops mirroring the sky sharply. Over .5 the land is drawn to 1,800 m instead of 3,000 (the Great Dune stays)   0-.5 or .915
   sunDir     height: under .12 long red light, .16-.25 gold, .35-.45 morning, over .6 noon. The disc is only painted above 1.4
              degrees (height .025), so .020 is a sun that has just gone                                             .02-1.1
   sunCol     the sun's (moon's) strength and colour: ground, truck, lit mist, halo                                   red 5-9 by day, .2-.7 at night
   sunSize    half the width of the disc in radians (real: .0047)                                                     .003-.045
   skyZen/skyHor   the sky straight up and at the edge. The mix is exp(-4.1 x height): at 10 degrees half is still skyHor
   skyGlow    only with the evening patches (patches.json): light from under the horizon round the sun, rose belt across from it, lit
              clouds, thin high cloud, shafts, coloured stars and Milky Way. [0,0,0] or left out switches all of that off
                                                                                     0-.8
   ambUp/ambDn     light from the sky and from the ground: the colour of every shadow, and all the light at dusk      about .3-.6 of the sky it stands under
   fogCol     30 % of the haze's colour far away (70 % is the sky low down)
   fogDen     how much air. Also veils the sky low down. Over .008 mountains go. OVER .027 THE WHOLE SKY BECOMES ONE FLAT COLOUR        .0006-.008, mist up to .016
   fogFall    how fast the air clears with height in metres above sea level: .20 is mist 5 m deep, .025 is haze 40 m deep. On the
              summit (2,300-3,048 m) anything over .002 means no air at all; never exactly 0 (black land)              .0003-.25
   fogAmb     the light in the mist where no sun falls. Low = strong shafts between trees (only things within 140 m cast them)
   cloud      0 none, .34 to .54 all the same full clouds, over .54 turns grey and takes the sun away. Under .34 they thin out     0-.50
   stars      0-1.5. Without the patches they exist only when night is over .6
   key        how bright the whole picture settles: the camera divides it by the grey it sees (middle of the picture counts most)     .08-.40
   bloom      each .01 lays about 6 % of the picture's light over everything as a veil                                .035-.08
   grade      [colour, contrast] after the film curve. Contrast over 1.04 turns night shadows black                   [.95-1.2, 1-1.04]
   lamps, pods, LOOK.hl   lamps on, roof lamps, strength of the headlights
   warm       (new, this file) colour of the headlights; the game's are a cold white
   print      (new, this file) {vig: dark corners, the game's .46; grain: the game's .0095, more hides steps in smooth skies}

   WHEN A STILL IS WRONG
   too dark: key up a quarter.  Only the shadows too dark: ambUp x1.4.  Sky fine, ground too dark: ambUp and sunCol up together, key as it is.
   too pale: fogDen down by a third, then bloom to .04, then LOOK.con 1.03.  Too strong a colour: grade[0] down .08; if only the sky, bring skyHor's three
   numbers closer together.  Steps in the sky: print.grain .014-.018, then skyZen and skyHor closer together, never more contrast. */
(()=>{
const soft={vig:.30,grain:.0095},dim={vig:.30,grain:.015},halogen=[1.14,.93,.66];
Object.assign(K.LOOKS,{
/* before dawn: the harp on the cover. A small moon going down, mist a few metres deep, lamps on */
hc_blue:{base:'night',night:.915,sunDir:[-.35,.20],sunCol:[.27,.40,.64],sunSize:.013,skyZen:[.0080,.027,.078],skyHor:[.066,.142,.245],skyGlow:[.085,.060,.060],ambUp:[.052,.100,.185],ambDn:[.018,.030,.050],
  fogCol:[.050,.105,.185],fogDen:.013,fogFall:.20,fogAmb:[.036,.074,.132],cloud:.26,stars:.55,key:.112,expoRange:[.1,8],bloom:.05,grade:[1.0,1.0],lightsOn:1,lamps:true,pods:0,warm:halogen,print:dim,LOOK:{hl:.35,con:1.02}},
/* the sun on the edge: rose, gold, glowing mist */
hc_rose:{base:'golden',night:.24,sunDir:[-.84,.055],sunCol:[7.6,4.25,2.55],sunSize:.022,skyZen:[.115,.185,.40],skyHor:[.80,.57,.57],skyGlow:[.40,.20,.21],ambUp:[.29,.32,.46],ambDn:[.18,.135,.13],
  fogCol:[.68,.52,.51],fogDen:.0048,fogFall:.11,fogAmb:[.16,.135,.16],cloud:.42,stars:0,key:.240,expoRange:[.04,6],bloom:.06,grade:[1.16,1.0],lightsOn:.55,lamps:true,pods:0,warm:halogen,print:soft,LOOK:{hl:.35}},
/* clear pale gold, long shadows, soft clouds */
hc_morning:{base:'day',night:0,sunDir:[-.60,.36],sunCol:[8.4,6.0,3.7],sunSize:.014,skyZen:[.045,.205,.56],skyHor:[1.04,.93,.73],skyGlow:[.20,.13,.05],ambUp:[.42,.51,.64],ambDn:[.28,.21,.15],
  fogCol:[.80,.72,.58],fogDen:.0010,fogFall:.03,fogAmb:[.27,.29,.32],cloud:.36,stars:0,key:.365,expoRange:[.02,3],bloom:.045,grade:[1.18,1.0],lightsOn:0,lamps:false,pods:0,print:soft,LOOK:{}},
/* turquoise and white, big clean clouds */
hc_noon:{base:'day',night:0,sunDir:[-1.57,.95],sunCol:[6.8,6.3,5.5],sunSize:.010,skyZen:[.030,.215,.50],skyHor:[.56,.92,1.02],skyGlow:[.0001,.0001,.0001],ambUp:[.46,.64,.80],ambDn:[.32,.28,.23],
  fogCol:[.50,.74,.84],fogDen:.0007,fogFall:.02,fogAmb:[.28,.43,.53],cloud:.36,stars:0,key:.330,expoRange:[.02,3],bloom:.04,grade:[1.16,1.0],lightsOn:0,lamps:false,pods:0,print:soft,LOOK:{}},
/* the long late gold */
hc_gold:{base:'golden',night:.24,sunDir:[-2.7,.19],sunCol:[8.6,4.8,2.0],sunSize:.017,skyZen:[.085,.19,.42],skyHor:[1.02,.72,.43],skyGlow:[.34,.18,.06],ambUp:[.28,.33,.44],ambDn:[.21,.155,.11],
  fogCol:[.72,.53,.35],fogDen:.0011,fogFall:.025,fogAmb:[.17,.14,.12],cloud:.40,stars:0,key:.220,expoRange:[.04,6],bloom:.055,grade:[1.12,1.0],lightsOn:.55,lamps:false,pods:0,warm:halogen,print:soft,LOOK:{hl:.4}},
/* the sun in the picture, water of copper */
hc_copper:{base:'golden',night:.24,sunDir:[-2.14,.075],sunCol:[9.0,3.7,1.20],sunSize:.030,skyZen:[.070,.100,.235],skyHor:[.86,.42,.22],skyGlow:[.52,.19,.06],ambUp:[.21,.20,.30],ambDn:[.15,.09,.065],
  fogCol:[.55,.29,.17],fogDen:.0014,fogFall:.03,fogAmb:[.12,.078,.068],cloud:.44,stars:0,key:.165,expoRange:[.04,6],bloom:.07,grade:[1.06,1.0],lightsOn:.55,lamps:true,pods:0,warm:halogen,print:soft,LOOK:{hl:.3}},
/* ten minutes after sunset, on snow */
hc_dusk:{base:'golden',night:.45,sunDir:[-2.99,.020],sunCol:[2.8,1.2,.95],sunSize:.003,skyZen:[.036,.085,.225],skyHor:[.255,.275,.43],skyGlow:[.68,.27,.21],ambUp:[.17,.235,.42],ambDn:[.13,.13,.19],
  fogCol:[.24,.23,.36],fogDen:.0009,fogFall:.0004,fogAmb:[.06,.07,.12],cloud:.16,stars:.16,key:.145,expoRange:[.04,8],bloom:.05,grade:[1.04,1.0],lightsOn:1,lamps:true,pods:0,warm:halogen,print:dim,LOOK:{hl:.35}},
/* deep blue, stars, moonlit snow, warm lamps */
hc_night:{base:'night',night:.915,sunDir:[.60,.42],sunCol:[.62,.88,1.42],sunSize:.026,skyZen:[.0036,.0118,.040],skyHor:[.028,.062,.122],skyGlow:[.012,.010,.012],ambUp:[.030,.056,.110],ambDn:[.016,.024,.042],
  fogCol:[.022,.042,.080],fogDen:.0009,fogFall:.0004,fogAmb:[.009,.017,.033],cloud:.12,stars:1.2,key:.090,expoRange:[.1,10],bloom:.05,grade:[1.0,1.0],lightsOn:1,lamps:true,pods:0,warm:halogen,print:dim,LOOK:{hl:.25,con:1.02}}});

/* print and warm: two things a look could not say before. A look without them gets the game's own numbers back */
const whole=n=>{const b=typeof n==='string'?K.LOOKS[n]||TOD[n]:n,l=b.like?Object.assign({},K.LOOKS[b.like]||TOD[b.like],b):b;return Object.assign({skyGlow:[0,0,0]},TOD[l.base||'golden'],l);};
if(!K.look0){K.look0=K.look;const print=()=>{const p=K.L&&K.L.print||{},f=R.po&&R.po.finU;if(f){f.uVig=p.vig??.46;f.uGrain=p.grain??.0095;}};
  /* the game never forgets a glow by itself: a look without one puts it out */
  K.look=o=>{K.look0(o);SKY.skyGlow=whole(K.L).skyGlow;print();};
  /* another size of picture (K.fastScale) makes these numbers afresh */
  const s0=R.resize;R.resize=function(...a){const r=s0.apply(this,a);print();return r;};
  const c0=carLights;carLights=function(t,L){c0(t,L);const w=K.L&&K.L.warm;if(w&&L.headlights)L.headlights.col=L.headlights.col.map((v,i)=>v*w[i]);};}

/* the light moves on inside one long take. In the shot's each():  K.env=E=>K.lightTo(E,'hc_night',ss(0,9,s));
   Slowly (over 6 s or more). Between hc_blue and hc_rose use a cut: a moon cannot turn into a sun. */
K.lightTo=(E,name,k)=>{const B=whole(name),m=(a,b)=>a+(b-a)*k;
  for(const f of ['sunCol','ambUp','ambDn','skyZen','skyHor','skyGlow','fogCol','fogAmb'])if(E[f]&&B[f])E[f]=E[f].map((v,i)=>m(v,B[f][i]));
  for(const f of ['fogDen','fogFall','cloud','stars','key','bloom','night'])if(E[f]!==undefined&&B[f]!==undefined)E[f]=m(E[f],B[f]);return E;};
/* the sun climbs or sinks by itself: K.env=E=>K.sunTo(E,-.84,.040+.0011*s) */
K.sunTo=(E,yaw,height)=>{const c=Math.cos(height);E.sunDir=[c*Math.cos(yaw),Math.sin(height),-c*Math.sin(yaw)];return E;};
})();
