/* THE FILM KIT for "What the Water Brings". Runs inside the game (through the __ev door, see studio.js) and turns it into a film set.
   T is film time in seconds. s is the shot's own clock (0 where the shot begins), u the same from 0 to 1.
   x is east, z is south, y is up, metres. A yaw of 0 looks south (+z), PI/2 looks east.

   K.shot(id, from, to, { hour, storm, flow, at:[x,z], near, king, grass, props, setup, each, cam, look })   see films/*.js
   K.begin(shot) sets the place, K.picture(T) draws, K.grab(T) draws and hands back a jpeg. Every shot begins from the same place each time. */
(function () {
  var W = world, X = FILM.FX, K = window.K = { SHOTS: [], WORDS: {}, shot0: null, props: [], n: 0, W: world };
  // ---------------------------------------------------------------- small sums
  var cl = K.cl = function (x, a, b) { a = a == null ? 0 : a; b = b == null ? 1 : b; return x < a ? a : x > b ? b : x; }, ss = K.ss = function (a, b, x) { var t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); }, s5 = K.s5 = function (u) { u = cl(u); return u * u * u * (u * (6 * u - 15) + 10); };
  // a glide that is already moving when the cut comes and still moving when it goes: no stops at either end
  K.glide = function (u, soft) { soft = soft == null ? 0.5 : soft; return u + soft * (s5(u) - u); };
  var mix = K.mix = function (a, b, t) { return Array.isArray(a) ? a.map(function (v, i) { return v + (b[i] - v) * t; }) : a + (b - a) * t; };
  var noise = K.noise = function (t, k) { return Math.sin(t * 0.71 + k * 7.1) * 0.5 + Math.sin(t * 1.23 + k * 3.7 + 1.3) * 0.3 + Math.sin(t * 2.17 + k * 1.9 + 4.1) * 0.2; };
  var wrap = function (a) { return Math.atan2(Math.sin(a), Math.cos(a)); };
  // a smooth line through points, by distance (for walking) or by keys (for the camera: [s, x, y, z] ...)
  K.line = function (pts) { var c = new THREE.CatmullRomCurve3(pts.map(function (p) { return new THREE.Vector3(p[0], 0, p[1]); }), false, 'centripetal'); c.arcLengthDivisions = 400; var L = c.getLength(); return { L: L, at: function (d) { var u = cl(d / L), p = c.getPointAt(u), t = c.getTangentAt(u); return { x: p.x, z: p.z, yaw: Math.atan2(t.x, t.z) }; } }; };
  K.keys = function (k) { return function (s) { var n = k.length, i = 0; while (i < n - 2 && s > k[i + 1][0]) i++; var a = k[Math.max(0, i - 1)], b = k[i], c = k[i + 1], d = k[Math.min(n - 1, i + 2)], h = c[0] - b[0], t = cl((s - b[0]) / h); return b.slice(1).map(function (_, q) { q++; var m0 = i > 0 ? (c[q] - a[q]) / (c[0] - a[0]) * h : (c[q] - b[q]), m1 = i < n - 2 ? (d[q] - b[q]) / (d[0] - b[0]) * h : (c[q] - b[q]), t2 = t * t, t3 = t2 * t; return b[q] * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + c[q] * (3 * t2 - 2 * t3) + m1 * (t3 - t2); }); }; };
  K.gy = function (x, z) { return W.height(x, z); }; K.wy = function (x, z) { var w = W.water(x, z); return w == null ? null : w; };
  // where the creek runs: a point f along it by x, side metres to the right of the flow
  K.creek = function (x, side, id) { var c = W.CHN[id === 'dry' ? 1 : id === 'teal' ? 2 : 0], b = 0, bd = 1e9; for (var i = 0; i < c.n; i++) { var d = Math.abs((id ? c.Z[i] : c.X[i]) - x); if (d < bd) { bd = d; b = i; } } return [c.X[b] - c.TZ[b] * (side || 0), c.Z[b] + c.TX[b] * (side || 0), Math.atan2(c.TX[b], c.TZ[b]), c.WL[b], c.HW[b]]; };   // the nearest of points half a metre apart: to move along it, mix two of these
  var seeded = function (s) { return function () { s = (s + 0x6D2B79F5) >>> 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }; K.seeded = seeded;

  // ---------------------------------------------------------------- the set: nothing runs by itself
  WWB.start(); paused = true; frame = function () {}; playing = true; save.voice = false; setSound(false);
  var stream0 = W.stream, ensure0 = W.ensure; W.stream = function () { return 0; };
  // the game's ripples (hidden here) keep their own dice, so that they do not disturb anybody else's
  var upd0 = W.update, dice = Math.random; W.update = function (a, b, c) { var r = Math.random; Math.random = dice; upd0(a, b, c); Math.random = r; };
  audioStart = natUpdate = musicUpdate = function () {}; BIRDS.update = function () {}; AU.nat = AU.creek = AU.rain = null; try { if (AU.ctx) { AU.ctx.close(); AU.ctx = null; } } catch (e) {}   // the sound is made elsewhere
  PERF.off = true; toast = function () {}; caption = function () {}; drawMini = function () {}; fogSave = persist = function () {}; reveal = function () {}; sightUpdate = function () {}; pickUp = function () {};
  var FC = K.cam = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.06, 420);
  K.tgt = new THREE.Vector3(); camAim = function (o) { return o.copy(K.tgt); };
  render = function () {};
  sun.shadow.mapSize.set(3072, 3072); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.05; sun.shadow.radius = 1.6;
  showHalo(false); STONE.m.visible = false;
  // ---------------------------------------------------------------- light of the hour
  var SUNC = [[0, [0, 0, 0]], [5.2, [0, 0, 0]], [5.9, [0.75, 0.30, 0.16]], [6.6, [1.0, 0.52, 0.26]], [7.6, [1.0, 0.72, 0.44]], [9.5, [0.95, 0.84, 0.62]], [13, [0.9, 0.86, 0.72]], [16.5, [1.0, 0.78, 0.48]], [18.2, [1.05, 0.55, 0.25]], [19.4, [0.8, 0.28, 0.14]], [20.2, [0, 0, 0]], [24, [0, 0, 0]]];
  function tab(T, h) { for (var i = 1; i < T.length; i++) if (h <= T[i][0]) { var a = T[i - 1], b = T[i], u = (h - a[0]) / (b[0] - a[0]); return mix(a[1], b[1], u); } return T[0][1]; }
  K.dir = function (az, el) { return new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); };
  function skyAt(h) { h = ((h % 24) + 24) % 24; var day = h > 5.4 && h < 20.2, u = day ? (h - 5.6) / 14.6 : ((h + 24 - 20.2) % 24) / 9.4; return { day: day, az: Math.PI / 2 - u * Math.PI, el: Math.sin(cl(u) * Math.PI) * 0.92 + 0.015 + Math.min(0, u) * 1.2 }; }
  // the light: one sun (or moon) for the sky, the shadows, the water and the leaves
  function light(L, st) {
    var h = ((SKY.hour % 24) + 24) % 24, A = skyAt(h), az = L.sun ? L.sun[0] : A.az, el = L.sun ? L.sun[1] : A.el, d = K.dir(az, el), n = LOOK.n, c = tab(SUNC, h).map(function (v, i) { return v * (L.sunC ? L.sunC[i] : 1) * (1 - st); });
    X.fSunD.value.copy(A.day ? d : K.dir(0, -1)); X.fSunC.value.set(c[0], c[1], c[2]); X.fMoonD.value.copy(L.moon ? K.dir(L.moon[0], L.moon[1]) : A.day ? K.dir(0, -1) : d);
    var sc2 = tableAt(SKYC, h), top = sc2[0], hor = sc2[1], g = [0.27, 0.31, 0.37], dk = 0.35 + 0.65 * (1 - n); if (st > 0) { top = mix(top, g.map(function (v) { return v * 0.62 * dk; }), st * 0.94); hor = mix(hor, g.map(function (v) { return v * 1.25 * dk; }), st * 0.94); }
    if (L.top) top = L.top; if (L.hor) hor = L.hor;
    X.fTop.value.fromArray(top); X.fHor.value.fromArray(hor); X.fSky.value.set(L.clouds == null ? 0.42 + 0.5 * st : L.clouds, L.stars == null ? Math.max(0, n * 1.3 - 0.3) * (1 - st) : L.stars, time, 1 - n);
    var fr = mix([0.20, 0.30, 0.28], [0.05, 0.07, 0.12], n); X.fRidge.value.set(fr[0], fr[1], fr[2], L.ridge == null ? 1 : L.ridge); FILM.px.uniforms.fogC.value.fromArray(L.fogC || hor);
    X.fWat.value.set(L.mirror == null ? 1 : L.mirror, L.glitter == null ? 1 : L.glitter, L.waves == null ? 1 : L.waves, 0); X.fLeaf.value = L.leaf == null ? 1 : L.leaf;
    // the shadows' box: in front of the lens, as big as the shot needs
    var R = L.shade || 16, c0 = L.shadeAt || [K.tgt.x, K.tgt.y, K.tgt.z], ld = A.day || L.sun ? K.dir(az, Math.max(L.lowSun || 0.16, el)) : L.moon ? K.dir(L.moon[0], Math.max(0.3, L.moon[1])) : d; if (ld.y < 0.16) { ld.y = 0.16; ld.normalize(); }
    sun.target.position.set(c0[0], c0[1], c0[2]); sun.position.copy(ld).multiplyScalar(60).add(sun.target.position); sun.target.updateMatrixWorld(); var sc = sun.shadow.camera; if (sc.right !== R) { sc.left = sc.bottom = -R; sc.right = sc.top = R; } sc.near = 1; sc.far = 130; sc.updateProjectionMatrix();
    if (L.key != null) sun.intensity *= L.key; if (L.fill != null) hemi.intensity *= L.fill;
    FX0.uDith.value.set(0, 2); if (L.clShadow != null) FX0.uCloud.value.w = L.clShadow; if (L.wind != null) FX0.uWind.value.set(0.05 * L.wind, 0.014 * L.wind, 0.5 + 0.3 * L.wind, FX0.uWind.value.w);
  }
  var FX0 = PKToon.FX, RIPM = W.group.getObjectByName('Ripples');
  // ---------------------------------------------------------------- the mirror: the valley from under the water, for the water to show
  var RC = new THREE.PerspectiveCamera(), RT = null, pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), up = new THREE.Vector3(), at = new THREE.Vector3(), bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  function mirror(h) {
    if (h == null) { FX0.uReflOn.value = 0; return; }
    var w = Math.round(FILM.px.w * 0.75), hh = Math.round(FILM.px.h * 0.75); if (!RT || RT.width !== w) { RT = new THREE.WebGLRenderTarget(w, hh, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); }
    RC.fov = FC.fov; RC.aspect = FC.aspect; RC.near = 0.1; RC.far = 420; RC.updateProjectionMatrix(); var e = FC.position; RC.position.set(e.x, 2 * h - e.y, e.z); up.set(0, 1, 0).applyQuaternion(FC.quaternion); RC.up.set(up.x, -up.y, up.z); FC.getWorldDirection(at); at.y = -at.y; at.add(RC.position); RC.lookAt(at); RC.updateMatrixWorld();
    X.uReflM.value.copy(bias).multiply(RC.projectionMatrix).multiply(RC.matrixWorldInverse);
    var ws = W.waters, vis = ws.map(function (q) { return q.m.visible; }), rv = RAIN.m.visible, bg = scene.background, au = sun.shadow.autoUpdate; ws.forEach(function (q) { q.m.visible = false; }); RAIN.m.visible = false; if (K.gr) K.gr.visible = false;
    scene.background = null; renderer.setClearColor(0, 0); pl.constant = -h + 0.03; renderer.clippingPlanes = [pl]; FX0.uReflOn.value = 0; renderer.shadowMap.autoUpdate = true; renderer.setRenderTarget(RT); renderer.clear(); renderer.render(scene, RC); renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(null); renderer.clippingPlanes = [];
    ws.forEach(function (q, i) { q.m.visible = vis[i]; }); RAIN.m.visible = rv; scene.background = bg; if (K.gr) K.gr.visible = true; X.uRefl.value = RT.texture; FX0.uReflOn.value = 1;
  }
  // ---------------------------------------------------------------- grass: thousands of blades where the lens is near, rooted in the game's own ground
  var bladeG = (function () {
    var P = [], N = [], S = [], R = seeded(5); for (var b = 0; b < 6; b++) { var a = b / 6 * 6.283 + R(), lean = 0.16 + 0.5 * R(), H = 0.6 + 0.4 * R(), w = 0.030 + 0.012 * R(), ox = (R() - 0.5) * 0.36, oz = (R() - 0.5) * 0.36, cx = Math.cos(a), sx = Math.sin(a), pt = function (t, side) { var out = lean * t * t, ww = w * (1 - t * 0.55) * side; return [ox + cx * out - sx * ww, H * t * (1 - 0.18 * lean * t), oz + sx * out + cx * ww]; };
      [[pt(0, 1), pt(0, -1), pt(0.55, 1)], [pt(0.55, 1), pt(0, -1), pt(0.55, -1)], [pt(0.55, 1), pt(0.55, -1), pt(1, 0)]].forEach(function (t, i) { [[0, 1, 2], [0, 2, 1]].forEach(function (o) { o.forEach(function (k) { var v = t[k]; P.push(v[0], v[1], v[2]); N.push(cx * 0.25, 0.97, sx * 0.25); S.push(v[1] * v[1] * 0.9); }); }); }); }
    var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('sway', new THREE.Float32BufferAttribute(S, 1)); return g; })();
  var GK = { 0: 'grass', 1: 'grassL', 2: 'grassD', 7: 'grass', 15: 'grassD' };
  K.grass = function (list) {   // [[x, z, radius, tufts, height], ...]
    var key = JSON.stringify(list); if (K.grKey === key) return; K.grKey = key; if (K.gr) { scene.remove(K.gr); K.gr.children.forEach(function (m) { m.geometry.dispose(); m.dispose && m.dispose(); }); K.gr = null; } if (!list || !list.length) return;
    var B = {}, o = new THREE.Object3D(), g = K.gr = new THREE.Group();
    list.forEach(function (q, li) { var R = seeded(91 + li), n = q[3] || 9000, hh = q[4] || 0.2; for (var i = 0; i < n; i++) { var a = R() * 6.283, r = q[2] * Math.pow(R(), 0.62), x = q[0] + Math.cos(a) * r, z = q[1] + Math.sin(a) * r, r1 = R(), r2 = R(), r3 = R(), p = W.probe(x, z), h = p.h, wet = p.ch >= 0 && h < p.hb - 0.1; if (wet) continue; var dx = W.terrain(x + 0.3, z) - h, dz = W.terrain(x, z + 0.3) - h; W.probe(x, z); var ty = W.typeAt(x, z, h, Math.hypot(dx, dz) / 0.3), k = GK[ty]; if (!k || (ty === 7 && r1 < 0.6)) continue; if (W.height(x, z) > h + 0.02) continue;
      var pn = 0.5 + 0.5 * Math.sin(x * 0.9 + 2 * Math.sin(z * 0.6)) * Math.cos(z * 0.8), H = hh * (0.45 + 0.55 * pn + 0.55 * r2) * (ty === 7 ? 0.55 : 1) * (1 - 0.35 * ss(0.75, 1, r / q[2])); if (r3 < 0.10) k = 'grassL'; else if (r3 < 0.13) k = 'cyp'; o.position.set(x, h - 0.012, z); o.rotation.set((r1 - 0.5) * 0.25 - dz * 1.2, r2 * 6.283, (r3 - 0.5) * 0.25 + dx * 1.2); o.scale.set(0.75 * (0.8 + 0.5 * r1), H, 0.75 * (0.8 + 0.5 * r1)); o.updateMatrix(); (B[k] = B[k] || []).push(o.matrix.clone()); } });
    for (var k in B) { var im = new THREE.InstancedMesh(bladeG.clone(), PKValley.paint(k, { soft: true, sway: true }), B[k].length); B[k].forEach(function (m, i) { im.setMatrixAt(i, m); }); im.frustumCulled = false; im.castShadow = false; im.receiveShadow = true; im.name = 'FilmGrass_' + k; g.add(im); }
    scene.add(g);
  };
  // ---------------------------------------------------------------- things to put on the set
  K.put = function (id, x, z, o) { o = o || {}; var g = typeof id === 'string' ? PKWaterFinds.prop(id) : id, h = new THREE.Group(); h.add(g); if (typeof id === 'string' && g.userData.lying) g.position.y = 0.0; h.scale.setScalar(o.s || 1); h.position.set(x, o.y != null ? o.y : W.terrain(x, z) + (o.up || 0), z); h.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); h.traverse(function (m) { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); scene.add(h); K.props.push(h); return h; };
  // ---------------------------------------------------------------- the king
  var hq = {}, JJ = ['Head', 'Neck'];
  K.king = { act: function (name, fade) { if (P.anim !== name) { P.anim = name; king.play(name, fade == null ? 0.45 : fade); } }, item: function (id) { king.setItem(id || null); }, rate: function (n, r) { king.actions[n].timeScale = r; } };
  // each frame: k = {x, z, yaw, act, rate, y, look:[yaw, pitch], item}
  function actor(k, dt) {
    if (!k) { king.root.visible = false; P.x = K.shot0.at[0]; P.z = K.shot0.at[1]; P.wade = 0; return; }
    king.root.visible = k.hide !== true; P.x = k.x; P.z = k.z; P.yaw = k.yaw; if (k.act) K.king.act(k.act, k.fade); if (k.rate) king.actions[k.act].timeScale = k.rate; if (k.item !== undefined && king.item !== k.item) king.setItem(k.item);
  }
  // walking: path points, metres a second, where along it he is at s = 0. His feet keep step with the ground.
  K.walker = function (pts, v, d0, more) { var L = K.line(pts); return function (s) { var sp = typeof v === 'function' ? v : null, d = (d0 || 0) + (sp ? sp(s) : v * s), q = L.at(cl(d, 0, L.L)), vel = sp ? Math.max(0, (sp(s + 0.05) - sp(s - 0.05)) / 0.1) : v, go = vel > 0.12 && d < L.L && d > 0, wade = W.wading(q.x, q.z, W.height(q.x, q.z)); return Object.assign({ x: q.x, z: q.z, yaw: q.yaw, act: go ? (wade > 0.2 ? 'wade' : 'walk') : 'idle', rate: go ? Math.max(0.55, vel / (wade > 0.2 ? 0.7 : 0.67)) : 1, v: vel, d: d }, more ? more(s) : {}); }; };

  // ---------------------------------------------------------------- shots
  K.shot = function (id, a, b, d) { K.SHOTS.push(Object.assign({ id: id, a: a, b: b, warm: 3, near: 40, at: [0, 0] }, d)); };
  var DT = 1 / 30;
  function step(s, dt) {
    var S = K.shot0, u = cl(s / (S.b - S.a)), k = typeof S.king === 'function' ? S.king(s, u) : S.king; K.s = s; K.u = u;
    SKY.hour = typeof S.hour === 'function' ? S.hour(s, u) : S.hour; if (S.each) S.each(s, dt, u);
    JJ.forEach(function (j) { if (hq[j]) king.joints[j].quaternion.copy(hq[j]); }); actor(k, dt);
    var c = K.c = S.cam(s, u, k), sh = S.shakes === false ? 0 : (S.hand == null ? 1 : S.hand), eye = c.eye.slice(), look = c.at.slice(), D = Math.hypot(eye[0] - look[0], eye[1] - look[1], eye[2] - look[2]);
    // the lens is held by a person who is holding their breath
    for (var i = 0; i < 3; i++) { look[i] += noise(s * 0.9 + S.a, i + 1) * 0.004 * D * sh; eye[i] += noise(s * 0.7 + S.a, i + 5) * 0.006 * sh * Math.min(1, D * 0.3); }
    FC.fov = c.fov || 32; FC.near = c.near || 0.22; FC.up.set(Math.sin(c.roll || 0), Math.cos(c.roll || 0), 0); FC.position.fromArray(eye); FC.lookAt(look[0], look[1], look[2]); FC.updateProjectionMatrix(); FC.updateMatrixWorld();
    K.tgt.set(k ? k.x : look[0], k ? P.y + 0.9 : look[1], k ? k.z : look[2]); if (S.tgt) K.tgt.fromArray(S.tgt); view.tgt.copy(K.tgt); view.az = view.azGoal = Math.atan2(eye[0] - look[0], eye[2] - look[2]);
    P.lock = 'film'; P.speed = 0; P.jumpT = -1; P.target = null; IDLE.busy = 0; if (P.wade > 0.03 && k && k.v > 0.1) P.stepT -= dt * 0.75;
    update(dt);
    JJ.forEach(function (j) { hq[j] = king.joints[j].quaternion.clone(); });
    if (k && k.look) { var q = new THREE.Quaternion().setFromEuler(new THREE.Euler(k.look[1] * 0.6, k.look[0] * 0.6, 0, 'YXZ')), q2 = new THREE.Quaternion().setFromEuler(new THREE.Euler(k.look[1] * 0.4, k.look[0] * 0.4, 0, 'YXZ')); king.joints.Head.quaternion.multiply(q); king.joints.Neck.quaternion.multiply(q2); }
    if (k && k.dy != null) king.root.position.y += k.dy;
    ITEMS.forEach(function (f) { findObj[f.id].g.visible = false; }); POEMS.forEach(function (p) { poemObj[p.id].g.visible = false; }); SKIPS.forEach(function (q) { q.g.visible = false; }); AMB.mist.forEach(function (M) { M.m.visible = false; }); if (RIPM) RIPM.visible = false; PKValley.CUT.r.value = 0; AMB.leaves.forEach(function (L) { if (S.leaves === false) { L.m.count = 0; return; } var m = L.m.instanceMatrix.array; for (var i = 0; i < L.m.count; i++) { var q = i * 16; if (Math.hypot(m[q + 12] - eye[0], m[q + 13] - eye[1], m[q + 14] - eye[2]) < 1.6) m[q + 13] = -90; } });
    if (S.after) S.after(s, dt, u);
    king.root.updateMatrixWorld(true);
  }
  K.step = function (s) { step(s, DT); };
  K.begin = function (S) {
    if (typeof S === 'string') S = K.SHOTS.filter(function (q) { return q.id === S; })[0]; if (!S) throw new Error('no such shot');
    K.shot0 = S; Math.random = seeded(1000 + K.SHOTS.indexOf(S) * 77); K.props.forEach(function (p) { scene.remove(p); }); K.props = []; hq = {}; time = 200 + S.a;
    // everything that drifts starts from the same place every time: clouds, gusts, leaves, fireflies, rain, birds and beasts
    var R = Math.random; LOOK.drift[0] = -time * 0.07; LOOK.drift[1] = -time * 0.012; LOOK.gust = 0.4; LOOK.gustGoal = R();
    AMB.leaves.forEach(function (L) { L.d.forEach(function (d) { d.x = (R() - 0.5) * 18; d.y = R() * 5; d.z = (R() - 0.5) * 14; d.ph = R() * 6.28; d.sp = 0.35 + R() * 0.3; d.rx = R() * 6; d.ry = R() * 6; }); }); AMB.flies.forEach(function (f) { f.x = (R() - 0.5) * 22; f.z = (R() - 0.5) * 16; f.y = 0.3 + R() * 1.3; f.ph = R() * 100; f.per = 2.2 + R() * 3; f.on = 0.35 + R() * 0.4; }); AMB.mist.forEach(function (M) { M.life = 0; }); AMB.birds.t = -1; AMB.birds.m.visible = false; AMB.birdT = 25; AMB.riseT = 2; RAIN.d.forEach(function (d) { d[0] = (R() - 0.5) * 30; d[1] = R() * 10; d[2] = (R() - 0.5) * 30; });
    scene.remove(life.group); life = PKValleyLife.create(W, scene); P.stepT = 0; P.wade = 0; IDLE.t = 0; view.tgt.set(S.at[0], 0, S.at[1]); scene.traverse(function (o) { if (o.userData && o.userData.dur != null && o.userData.s != null) { o.userData.t = 9; o.userData.dur = 1; o.visible = false; } });
    save.weather = S.storm ? 'storm' : 'clear'; save.stormed = true; save.struck = !!S.struck; W.setStruck(!!S.struck); save.wave = 1; save.day = 1; SKY.storm = S.storm ? 1 : 0; SKY.boltT = 1e9; SKY.flash = 0; SKY.thunder = []; save.tools = S.lantern ? { lantern: 1 } : {}; FIRE.want = FIRE.amt = 0; FIRE.g.visible = false; SH.mesh.visible = false; LOOK.gustT = 0;
    var fl = Object.assign({ main: 'normal', dry: 'pools', teal: 'normal', pond: 'normal' }, S.flow); Object.keys(fl).forEach(function (k) { save.flow[k] = fl[k]; W.setFlowNow(k, fl[k]); });
    W.setNear(S.near, S.near); ensure0(S.at[0], S.at[1]); W.setNear(S.near, 1e9); hemi.color.setHex(0xfffaf2); (S.also || []).forEach(function (p) { ensure0(p[0], p[1]); });
    FILM.lace(W.group); K.grass(S.grass || null); king.setItem(null); P.anim = ''; king.mixer.stopAllAction(); var no = 1000 + K.SHOTS.indexOf(S) * 77; Math.random = seeded(no + 1); if (S.setup) S.setup(); Math.random = seeded(no + 2);   // (three.js throws dice for every mesh it makes, so begin them again after the building)
    var k = typeof S.king === 'function' ? S.king(-S.warm, 0) : S.king; if (k) { P.y = W.height(k.x, k.z); P.vy = 0; king.play(k.act || 'idle', 0); P.anim = k.act || 'idle'; }
    for (var i = Math.round(S.warm / DT); i > 0; i--) step(-i * DT, DT); K.n = 0; return { tris: tris(scene) };
  };
  K.draw = function () {
    var dice1 = Math.random; Math.random = dice; try { paint(); } finally { Math.random = dice1; }
  };
  function paint() {
    var S = K.shot0, L = Object.assign({}, S.look0 || {}, typeof S.look === 'function' ? S.look(K.s, K.u) : S.look), c = K.c, st = LOOK.st; light(L, st);
    if (c.dof || L.blur) { var f = c.foc || c.at, fw = new THREE.Vector3(); FC.getWorldDirection(fw); var z = fw.dot(new THREE.Vector3(f[0], f[1], f[2]).sub(FC.position)); L.dof = [z, (c.dof || L.blur) * FILM.px.h / 1080, (L.maxBlur || 16) * FILM.px.h / 1080, c.keep == null ? 0.12 * z : c.keep]; }
    L.time = time; L.flash = Math.max(0, SKY.flash) * (L.flashK == null ? 0.5 : L.flashK); FILM.look = L; mirror(S.wl == null ? null : S.wl + (S.wlOf ? W.levels[S.wlOf] : 0)); FILM.px.render(scene, FC); renderer.shadowMap.autoUpdate = true;
  }
  // the picture at film time T (they must be asked for in order, 30 a second)
  K.picture = function (T) { step(T - K.shot0.a, DT); K.draw(); };
  // a lone still: begin the shot a little before it
  K.still = function (id, s) { var S = K.SHOTS.filter(function (q) { return q.id === id; })[0]; K.begin(S); for (var t = 0; t < s; t += DT) step(t, DT); step(s, DT); K.draw(); return document.getElementById('view').toDataURL('image/jpeg', 0.95); };
  K.grab = function (T, q) { K.picture(T); return document.getElementById('view').toDataURL('image/jpeg', q || 0.97); };
  // a shot that is only being tried out
  K.trial = function (d, s) { K.SHOTS = K.SHOTS.filter(function (q) { return q.id !== '_'; }); K.shot('_', 0, d.len || 6, d); return K.still('_', s || 0); };
})();
// for the picture maker: run a shot up to picture i without drawing, then draw picture i. Pictures are counted from the start of the film.
(function () { var K = window.K; K.first = function (S) { return Math.ceil(S.a * 30 - 1e-6); }; K.run = function (i) { var S = K.shot0; K.step((i - K.first(S)) / 30); }; K.jpeg = function (i, q) { K.run(i); K.draw(); return document.getElementById('view').toDataURL('image/jpeg', q || 0.97); }; })();
