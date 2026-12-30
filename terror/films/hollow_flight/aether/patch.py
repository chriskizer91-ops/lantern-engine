p='/home/user/chriskizer91-ops/thariea-system-maps/playable/Aethermoor-Tidemark.html'
s=open(p,encoding='utf8').read()
P=[
# ---- repair: strict GLSL drivers (Mesa) refuse the water shader because depthMap is highp in one stage only
("  uniform sampler2D waves,depthMap,hRockN,hSoilN,hPatina;","  uniform sampler2D waves,hRockN,hSoilN,hPatina;uniform highp sampler2D depthMap;"),
# ---- camera
("const sunDir=A.sunDir=new T.Vector3(-.58,.74,-.34).normalize();","const sunDir=A.sunDir=new T.Vector3(...(window.FILM?.sun||[-.58,.74,-.34])).normalize();"),
("camera.rotation.set(limit(C.pitch+offsetPitch),C.yaw+offsetYaw,0,'YXZ');","camera.rotation.set(limit(C.pitch+offsetPitch),C.yaw+offsetYaw,C.roll||0,'YXZ');"),
("camera.fov=mix(lens,","camera.fov=A.control.fov||mix(lens,"),
# ---- budgets
("const cap=(A.quality==='high'?1975000:A.quality==='medium'?1260000:825000)-(A.microOnly?0:A.microCost||0),slots=272;","const cap=(window.FILM?.cap||(A.quality==='high'?1975000:A.quality==='medium'?1260000:825000))-(A.microOnly?0:A.microCost||0),slots=window.FILM?.slots||272;"),
("const sampleCount=A.msaa=Math.min(4,R.capabilities.maxSamples);","const sampleCount=A.msaa=Math.min(window.FILM?.msaa??4,R.capabilities.maxSamples);"),
# ---- trees
("const focal=projection.value=min(829,(A.worldPixels?.()??.5*innerHeight*cam.projectionMatrix.elements[5])*levelScale());","const focal=projection.value=min(window.FILM?.treeCap||829,(A.worldPixels?.()??.5*innerHeight*cam.projectionMatrix.elements[5])*levelScale()*(window.FILM?.treeMul||1));"),
("[20000,11000,2500,1000][lod]","([20000,11000,2500,1000][lod]*(window.FILM?.treeRoom||1))"),
("const allowance=min(A.quality==='high'?865000:","const allowance=window.FILM?.treeTris||min(A.quality==='high'?865000:"),
("A.cardFocus=()=>Math.min(A.worldPixels(),860);","A.cardFocus=()=>Math.min(A.worldPixels()*(window.FILM?.cardMul||1),window.FILM?.cardCap||860);"),
("const breeze={value:0};\n const mat=(ctx","const breeze=(window.FILM||{}).breeze={value:0};\n const mat=(ctx"),
# ---- air
("scene.fog.density=U.fogDensity.value=1/(1190+height*(3.1+sky*5))+.016*wood*wood+.0019*fen*fen+.00042*ochre;","scene.fog.density=U.fogDensity.value=window.FILM?.fogAt?window.FILM.fogAt(height,sky,wood,fen,ochre):1/(1190+height*(3.1+sky*5))+.016*wood*wood+.0019*fen*fen+.00042*ochre;if(window.FILM?.air)window.FILM.air(A,U,scene.fog.color,height);"),
("const farFull=Math.min(210000,13200+height*5);","const farFull=window.FILM?.far||Math.min(210000,13200+height*5);"),
# ---- the far sea keeps its reflection of the sky
("      water=mix(water,col,outer);\n","      ${window.FILM?`water=mix(water,mix(col,sky,.04+.86*pow(1.-clamp(V.y,0.,1.),4.)),outer);`:'water=mix(water,col,outer);'}\n"),
("      if(outer>.999){","      if(outer>${window.FILM?'2.':'.999'}){"),
# ---- finishing pass: hook with depth, ray, world position
("  gl_FragColor=vec4(clamp(col+edgeColor,0.,1.),1.);\n  #include <colorspace_fragment>\n }`});\n const quad=","  col+=edgeColor;vec3 filmPos=model[3].xyz+ray*z;\n  ${window.FILM?.post||''}\n  gl_FragColor=vec4(clamp(col,0.,1.),1.);\n  #include <colorspace_fragment>\n }`});\n const quad="),
(" float luma(vec3 c){return dot(c,vec3(.26,.65,.09));}\n void main(){\n  vec2 p=coords,px=1./rez;"," float luma(vec3 c){return dot(c,vec3(.26,.65,.09));}\n ${window.FILM?.head||''}\n void main(){\n  vec2 p=coords,px=1./rez;"),
("focus:{value:0},canopy:{value:0},agl:{value:0},steps:{value:4},tablet:{value:1}};","focus:{value:0},canopy:{value:0},agl:{value:0},steps:{value:4},tablet:{value:1}};if(window.FILM){window.FILM.U=uniforms;Object.assign(uniforms,window.FILM.uniforms?.(T,A)||{})}"),
# ---- sky hook
(" void main(){\n  gl_FragColor=vec4(tharieaDay(normalize(rd)),1.);"," ${window.FILM?.skyHead||''}\n void main(){\n  vec3 day=tharieaDay(normalize(rd));vec3 d=normalize(rd);${window.FILM?.sky||''}\n  gl_FragColor=vec4(day,1.);"),
("await AetherEngine.start(THREE,{canvas:","window.THREE=THREE;await AetherEngine.start(THREE,{canvas:"),
]
def twice(a,b):
    global s
    assert s.count(a)==2,(s.count(a),a[:60]); s=s.replace(a,b)
# the same sky function lives in the sky dome and in the water (reflections)
twice("   day*=mix(vec3(1.),vec3(1.072,1.013,.936),terrainAir.y);","   ${window.FILM?.dayHook||''}\n   day*=mix(vec3(1.),vec3(1.072,1.013,.936),terrainAir.y);")
for a,b in P:
    n=s.count(a)
    print(n,a[:80].replace('\n',' '))
    assert n==1
    s=s.replace(a,b)
open('aether-film.html','w',encoding='utf8').write(s)
