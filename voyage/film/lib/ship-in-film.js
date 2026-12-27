// The airship on the film set (scratchpad/world/film.js + look.js). Load after airship-kit.js. Everything is a function of the film's time t.
//   await SHIPF.load('brig', {rail:1, wood:true, pilot:true})
//   SHIPF.seat = t => ({x, y, z, yaw, roll, pitch, rudder, wheel, furnace, bob})      where the ship is and what she does at time t
window.SHIPF = { near: 0.4, seat: null, async load(id, { rail = 1, wood = true, pilot = true, fine = null } = {}) {
  const A = AETHER, F = FILM, T = THREE; const K = AIRSHIP, base = K.FLEET.find((r) => r.id === id);
  const R = { ...base, rail: { ...base.rail, h: rail, quarterH: rail * .95 }, ports: null, bowGuns: [], sternGuns: [], swivels: [] };
  const art = await K.loadShipArt(A.renderer); if (fine) await this.finer(art, fine);
  const s = this.s = await K.make(A.renderer, id, { recipe: R, art }), M = s.art.M; if (wood) await K.finerWood(s.art);
  const S = A.sunDir, es = new T.Scene(); es.add(new T.Mesh(new T.SphereGeometry(100, 48, 24), new T.ShaderMaterial({ side: T.BackSide, uniforms: { s: { value: S } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 d;uniform vec3 s;void main(){vec3 n=normalize(d);float h=n.y;vec3 c=h>0.?mix(vec3(.62,.70,.78),vec3(.16,.32,.6),smoothstep(0.,.7,h)):mix(vec3(.42,.46,.42),vec3(.13,.17,.11),smoothstep(0.,-.6,h));float k=max(dot(n,normalize(s)),0.);c+=vec3(1.,.84,.6)*(pow(k,12.)*.4+smoothstep(.985,.995,k)*14.);gl_FragColor=vec4(c,1.);}' })));
  const pm = new T.PMREMGenerator(A.renderer), env = pm.fromScene(es, .02, 1, 300).texture; pm.dispose();
  const wear = (m) => { m.envMap = env; m.envMapIntensity = window.SHIP_ENV ?? 1.3; m.needsUpdate = true; };
  for (const [k, m] of Object.entries(M)) { wear(m); if (!['gem', 'parts', 'crystal'].includes(k)) m.emissiveIntensity *= .3; }
  for (const l of s.lamps) l.visible = false;
  s.root.frustumCulled = false; A.scene.add(s.root);
  if (pilot) { const n = this.noi = K.makeNoi(), z = R.wheel.z - .62 * (R.wheel.r / .6); s.body.add(n.root); n.root.position.set(0, s.hull.deckY(z), z); n.root.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; for (const m of [].concat(o.material)) wear(m); } }); }
  // the page asks every mesh for material.userData.water: a mesh with a LIST of materials (Noi) has none and stops the page, so give the list one
  s.root.traverse((o) => { if (Array.isArray(o.material)) o.material.userData ??= {}; });
  // her shadow on herself (three's own shadow map: only she casts and receives) and on the land (a depth picture for the finishing pass)
  const sun = A.scene.children.find((o) => o.isDirectionalLight), sh = A.renderer.shadowMap, r = R.length * .7; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; A.scene.add(sun.target);
  Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: r * 6 }); sun.shadow.camera.updateProjectionMatrix(); sh.enabled = true; sh.type = T.PCFSoftShadowMap;
  const N = 2048, range = 6000, rt = new T.WebGLRenderTarget(N, N, { depthTexture: new T.DepthTexture(N, N, T.UnsignedIntType) }), oc = new T.OrthographicCamera(-r, r, r, -r, 1, range), ds = new T.Scene(), Z = new T.Matrix4();
  const cam = A.camera, place = (t) => { const q = this.seat(t); s.root.position.set(q.x, q.y, q.z); s.root.rotation.y = q.yaw || 0; s.pose({ t, pxHeight: A.renderer.domElement.height, fov: cam.fov, ...q }); s.root.updateMatrixWorld(true);
    sun.target.position.copy(s.root.position); sun.position.copy(s.root.position).addScaledVector(S, r * 3); sun.target.updateMatrixWorld(); sun.updateMatrixWorld(); sh.needsUpdate = true;
    if (F.U?.shipMap) { oc.position.copy(sun.position); oc.lookAt(s.root.position); oc.updateMatrixWorld(); const back = sh.enabled; sh.enabled = false; ds.add(s.root); const p = A.renderer.getRenderTarget(); A.renderer.setRenderTarget(rt); A.renderer.clear(); A.renderer.render(ds, oc); A.renderer.setRenderTarget(p); A.scene.add(s.root); sh.enabled = back;
      F.U.shipMap.value = rt.depthTexture; F.U.shipMat.value.multiplyMatrices(oc.projectionMatrix, oc.matrixWorldInverse).premultiply(Z.makeTranslation(0, 0, -2 * 10 / range)); F.U.shipOn.value = 1; } };
  const film0 = F.film, before0 = F.before; F.film = (q, q2, t, dt, n) => { cam.near = this.near; if (this.noi) { const d = Math.min(.1, Math.max(0, t - (this.nt ?? t - .1))); this.nt = t; this.noi.update(d); } place(t); return film0(q, q2, t, dt, n); };
  F.before = (a, m, t) => { place(t); before0?.(a, m, t); };
  return { tri: s.stats.triangles, noi: this.noi?.tris, moves: this.noi?.moves };
},
// the same painted pictures (cabin windows, lamp drum, rudder, fins, hatch, brass band) four times finer: lib/shipart, made by lib/shipart/build.py. Sails and crystals keep theirs
async finer(art, dir) { const T = THREE, M = art.M, W = 704, H = 512, tex = async (f, srgb, wrap) => { const im = new Image(); im.src = dir + f + '.png'; await im.decode(); const t = new T.Texture(im); if (srgb) t.colorSpace = T.SRGBColorSpace; if (wrap) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 16; t.needsUpdate = true; return t; };
  const [p, n, o, g, b, bn, bo] = await Promise.all([tex('parts', 1), tex('parts-n'), tex('parts-orm'), tex('parts-glow', 1), tex('band', 1, 1), tex('band-n', 0, 1), tex('band-orm', 0, 1)]);
  Object.assign(M.parts, { map: p, normalMap: n, metalnessMap: o, roughnessMap: o, emissiveMap: g, needsUpdate: true }); Object.assign(M.band, { map: b, emissiveMap: b, normalMap: bn, metalnessMap: bo, roughnessMap: bo, needsUpdate: true });
  for (const [k, x, y] of [['windows2', 8, 8], ['hatch', 366, 8], ['fin', 8, 188], ['furnace', 260, 188], ['rudder', 524, 8], ['lantern', 524, 242], ['windows3', 8, 370]]) { const r = art.rects[k]; art.rects = { ...art.rects, [k]: { ...r, u0: x / W, v0: y / H, u1: (x + r.w) / W, v1: (y + r.h) / H } }; } },
// a camera seat written in the ship's own measure (x to port, y up, z to the bow): p where the lens is, q what it looks at
cam(t, p, q, fov = 40) { const s = this.seat(t), c = Math.cos(s.yaw || 0), n = Math.sin(s.yaw || 0), w = ([x, y, z]) => [s.x + x * c + z * n, s.y + y, s.z - x * n + z * c], a = w(p); return { x: a[0], y: a[1], z: a[2], look: w(q), fov, t }; } };
