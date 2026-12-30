// Part 2: the day. He holds the glass to the sun; the valley, and him small in it; the footbridge; the water; the heron; he wades.
var cr = K.creek, mix = K.mix, gl = K.glide, ss = K.ss;

// ---------------------------------------------------------------- what this part changes on the set, it puts back before the next shot begins
var undo = [];
if (!K._begin2) { K._begin2 = K.begin; }
if (!K._draw2) K._draw2 = K.draw;   // the mirror is painted with the shadows of the picture before: at a cut those belong to another place, so the first picture is painted twice
var fresh = false; K.draw = function () { if (fresh) { fresh = false; var a = sun.intensity, b = hemi.intensity; K._draw2.call(K); sun.intensity = a; hemi.intensity = b; } K._draw2.call(K); };
K.begin = function (S) { fresh = true; undo.splice(0).reverse().forEach(function (f) { f(); }); return K._begin2.call(K, S); };
// the bed of the creek is painted blue-green, and where its last faces climb out of the water they stand on the bank like teal teeth: wet clay instead
function wetBank() {
  var land = null; scene.traverse(function (o) { if (!land && o.name === 'Land') land = o; }); if (!land) return;
  var set = function (cols) { var u = renderer.properties.get(land.material).uniforms; if (!u || !u.gM) return false; ['gD', 'gM', 'gL'].forEach(function (k, i) { u[k].value[6].copy(cols[i]); }); return true; };
  var u = renderer.properties.get(land.material).uniforms; if (!u || !u.gM) return; var was = ['gD', 'gM', 'gL'].map(function (k) { return u[k].value[6].clone(); });
  set(['gD', 'gM', 'gL'].map(function (k) { return u[k].value[4].clone().multiplyScalar(0.72); })); undo.push(function () { set(was); });
}
// plants standing nearer to the lens than r (from any of the points) are taken off the set
function clear(pts) {
  var m = new THREE.Matrix4(), p = new THREE.Vector3(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  scene.traverse(function (o) { if (!o.isInstancedMesh || !/^Inst/.test(o.name)) return; var c = 0; o.updateMatrixWorld();
    for (var i = 0; i < o.count; i++) { o.getMatrixAt(i, m); p.setFromMatrixPosition(m).applyMatrix4(o.matrixWorld); if (pts.some(function (q) { return Math.hypot(p.x - q[0], p.z - q[1]) < q[2]; })) { (function (i, was) { undo.push(function () { o.setMatrixAt(i, was); o.instanceMatrix.needsUpdate = true; }); })(i, m.clone()); o.setMatrixAt(i, zero); c++; } }
    if (c) o.instanceMatrix.needsUpdate = true; });
}
function hide(o) { if (o && o.visible) { o.visible = false; undo.push(function () { o.visible = true; }); } }
// the sun stands where the lens sees it through a given point
function sunThrough(eye, p) { var x = p[0] - eye[0], y = p[1] - eye[1], z = p[2] - eye[2]; return [Math.atan2(x, z), Math.atan2(y, Math.hypot(x, z))]; }

// ---------------------------------------------------------------- the glass, with the sun coming through it
var glassMat = null;
function litGlass() {
  if (!glassMat) glassMat = new THREE.ShaderMaterial({ uniforms: { S: FILM.FX.fSunD, C: FILM.FX.fSunC },
    vertexShader: 'varying vec3 vW; varying vec3 vL; varying vec3 vO; void main(){ vL = position; vO = mat3(modelMatrix) * position; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: ['uniform vec3 S; uniform vec3 C; varying vec3 vW; varying vec3 vL; varying vec3 vO;',
      'float h(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.7))) * 43758.5); }',
      'float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y), mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z); }',
      'void main(){ vec3 N = normalize(cross(dFdx(vW), dFdy(vW))), V = normalize(vW - cameraPosition); if (dot(N, V) > 0.0) N = -N; N = normalize(mix(N, normalize(vO), 0.45));',
      ' N = normalize(N + 0.10 * (vec3(n3(vL * 60.0), n3(vL * 60.0 + 9.0), n3(vL * 60.0 + 21.0)) - 0.5)); vec3 R = refract(V, N, 0.72); float g = max(dot(R, S), 0.0), rim = pow(1.0 - max(dot(-V, N), 0.0), 2.0);',
      ' vec3 c = vec3(0.012, 0.13, 0.055) + vec3(0.03, 0.42, 0.15) * pow(g, 3.0) + vec3(0.35, 1.0, 0.42) * pow(g, 16.0) * 0.9 + vec3(0.9, 1.0, 0.55) * pow(g, 90.0) * 0.55; c *= 0.8 + 0.4 * n3(vL * 45.0); c += vec3(0.25, 0.5, 0.4) * rim * 0.35;',
      ' gl_FragColor = vec4(c, 1.0); }'].join('\n'), extensions: { derivatives: true } });
  king.props.glassG.traverse(function (o) { if (o.isMesh && o.material.type === 'MeshToonMaterial') { var was = o.material; o.material = glassMat; undo.push(function () { o.material = was; }); } });
}
// a soft round light, for what the glass throws
function glow(col, r) { var c = document.createElement('canvas'); c.width = c.height = 128; var g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.3, 'rgba(255,255,255,.42)'); q.addColorStop(0.65, 'rgba(255,255,255,.1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128);
  var s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: col, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); s.scale.setScalar(r * 2); return s; }

// a little more than the game's own moves: turn some joints after the move has been played (and put them back before it plays again)
function pose(list) { var was = null; return { before: function () { if (was) was.forEach(function (q, i) { king.joints[list[i][0]].quaternion.copy(q); }); }, after: function (w) { was = list.map(function (l) { return king.joints[l[0]].quaternion.clone(); }); list.forEach(function (l) { king.joints[l[0]].quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(l[1] * w, l[2] * w, l[3] * w))); }); king.root.updateMatrixWorld(true); }, reset: function () { was = null; } }; }
// the big dark birds of the game circle low: not in every sky
function noBirds() { life.vultures.forEach(function (v) { (v.g || v).visible = false; }); }   // every frame, in after
// a stretch of quieter water: the current there runs k times as strong (fewer white streaks, a clearer mirror)
function calm(x0, x1, k) { K.W.waters.forEach(function (q) { var g = q.m.geometry, a = g.attributes.aFlow, p = g.attributes.position; if (!a || !p) return; q.m.updateMatrixWorld(); var o = q.m.matrixWorld.elements[12], was = null; for (var i = 0; i < a.count; i++) { var x = p.getX(i) + o; if (x > x0 && x < x1) { was = was || a.array.slice(); a.setXY(i, a.getX(i) * k, a.getY(i) * k); } } if (was) { a.needsUpdate = true; undo.push(function () { a.array.set(was); a.needsUpdate = true; }); } }); }
// a fallen leaf, big enough to be looked at: a pointed oval, folded a little along its rib, with a stem
function leaf(L, w, cols) {
  var P = [], n = 9, half = function (t) { return w * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.8)), 0.8) * (1 + 0.10 * Math.sin(t * 34)); }, y = function (t, s) { return 0.03 * L * (t - 0.5) * (t - 0.5) * 2 + s * s * 0.10 * w; };
  for (var i = 0; i < n; i++) { var a = i / n, b = (i + 1) / n; [-1, 1].forEach(function (s) { var A = [0, y(a, 0), (a - 0.5) * L], B = [0, y(b, 0), (b - 0.5) * L], C = [s * half(a), y(a, 1), (a - 0.5) * L], D = [s * half(b), y(b, 1), (b - 0.5) * L]; (s > 0 ? [A, B, C, C, B, D] : [A, C, B, C, D, B]).forEach(function (p) { P.push(p[0], p[1], p[2]); }); }); }
  var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); var m = new THREE.Mesh(g, PKToon.rampMat(cols[0], cols[1], cols[2], { side: THREE.DoubleSide, flat: true })), o = new THREE.Group(); o.add(m);
  var st = new THREE.Mesh(new THREE.CylinderGeometry(L * 0.012, L * 0.02, L * 0.3, 5), m.material); st.rotation.x = 1.45; st.position.set(0, L * 0.07, -L * 0.62); o.add(st); return o;
}
var LEAFC = [['#8a4a12', '#d98a1c', '#ffc94a'], ['#6e2212', '#b8431c', '#ef7c34'], ['#77601a', '#c9a62c', '#f4dc6a'], ['#4f2410', '#93491d', '#c9803c']];

// ---------------------------------------------------------------- hold 27.1-32.6
(function () {
  var kx = -45.2, kz = -7.9, yaw = -0.30, sunA = null, gw, arm = pose([['UpperArm_R', -0.22, 0, 0]]);
  function lens(u) { var g = gl(u), y = K.gy(kx, kz), a = mix(1.60, 1.74, g), r = mix(2.05, 1.75, g); return { eye: [kx + 0.10 - Math.sin(a) * r, y + 1.02, kz + 0.22 - Math.cos(a) * r], at: [kx + 0.10, y + 1.44, kz + 0.22] }; }
  K.shot('hold', 27.1, 32.6, {
    hour: 7.6, at: [kx + 6, kz], near: 24, wl: cr(-45)[3], wlOf: 'main',
    king: function (s, u) { return { x: kx, z: kz, yaw: yaw, act: 'look', item: 'glassG', rate: 0.4, look: [0.05, -0.12] }; },
    setup: function () { wetBank(); litGlass(); clear([[kx - 1.2, kz, 1.6]]); sunA = null; arm.reset(); gw = glow(0x2fd06a, 0.42); gw.material.opacity = 0.22; K.props.push(gw); scene.add(gw); },
    each: function () { arm.before(); }, after: function () { arm.after(1); var g = king.props.glassG.getWorldPosition(new THREE.Vector3()), e = K.cam.position; gw.position.copy(g).lerp(e, 0.12); },
    cam: function (s, u, k) { var c = lens(u); c.fov = 32; c.dof = 13; c.near = 0.1; c.foc = [kx, P.y + 1.4, kz + 0.1]; return c; },
    look: function (s, u) { var g = king.props.glassG.getWorldPosition(new THREE.Vector3()); K.glassAt = g; if (!sunA) sunA = sunThrough(lens(0.55).eye, [g.x, g.y, g.z]); return { sun: sunA, rays: 0.6, clouds: 0.3, shade: 8, fill: 1.25, bloom: 0.8, waves: 0.6 }; }
  });
})();

// ---------------------------------------------------------------- wide 32.6-37.6   from over the bluff: the whole valley, and one small crown on the path to the bridge
K.shot('wide', 32.6, 37.6, {
  hour: 8.2, at: [12, -4], near: 34, wl: cr(12)[3], wlOf: 'main',
  king: K.walker([[18, -18], [20.6, -14.6], [20.4, -11.4], [16, -7], [12, -4], [12, 0]], 0.8, 9.6),
  setup: function () { wetBank(); },
  cam: function (s, u) { var g = gl(u); return { eye: mix([31.5, 13.4, -29.5], [28.6, 11.6, -25.6], g), at: mix([7.6, 5.4, 6], [7.2, 4.4, 4.5], g), fov: 40, dof: 0 }; },
  look: { sun: [-0.5, 0.36], rays: 0.8, clouds: 0.55, clShadow: 0.6, shade: 46, shadeAt: [12, 1, -4], fog: [0.0075, 22, 0.72, 0], fogC: [0.50, 0.60, 0.60], ridge: 0.8, mist: [0.5, 0.6, 0.7, 0.45] }
});

// ---------------------------------------------------------------- bridge 37.6-43.5   from down at the water: he comes to the middle, stops at the rail, and looks down
(function () {
  var D = function (s) { return s < 2.6 ? 2.55 + 0.8 * s : 2.55 + 0.8 * 2.6 + 0.8 * (1.1 * (1 - Math.pow(1 - K.cl((s - 2.6) / 2.2), 2))); };
  K.shot('bridge', 37.6, 43.5, {
    hour: 9.5, at: [13, 1], near: 24, wl: cr(12)[3], wlOf: 'main',
    king: K.walker([[11.8, -5], [11.8, -1.6], [11.85, 0.1], [12.25, 0.85], [12.95, 1.05]], D, 0, function (s) { return { look: [0.25 * ss(3.4, 4.8, s), 0.12 * ss(0.5, 2, s) + 0.32 * ss(3.2, 4.8, s)] }; }),
    setup: function () { wetBank(); clear([[18.2, 0, 2.2]]); },
    after: noBirds,
    cam: function (s, u) { var g = gl(u), c = mix(cr(18.7), cr(16.9), g), y = cr(12)[3]; return { eye: [c[0], y + mix(0.36, 0.5, g), c[1]], at: [12, y + mix(1.35, 1.5, g), mix(0.2, 0.9, g)], fov: 46, dof: 3, foc: [12, 2, 1] }; },
    look: { waves: 0.5, rays: 0.8, clouds: 0.42, shade: 15 }
  });
})();

// ---------------------------------------------------------------- under 43.5-48.1   the water itself: him in it, broken by the current, and leaves going through him
(function () {
  var c0 = cr(6), y = c0[3], lv = [], kx = 6.05, kz = 2.0;
  K.shot('under', 43.5, 48.1, {
    hour: 9.2, at: [6, -1], near: 24, wl: y, wlOf: 'main', leaves: false,
    king: function (s, u) { return { x: kx, z: kz, yaw: Math.PI, act: 'idle', look: [0.06 * Math.sin(s * 0.8), 0.40] }; },
    setup: function () { wetBank(); calm(-4, 14, 0.5); clear([[kx, kz, 0.9], [kx, 0.6, 1.0]]); var R = K.seeded(12);
      lv = [[5.42, -1.20, 0], [5.02, -0.72, 1], [6.25, -1.12, 2], [4.62, -1.38, 1], [6.55, -0.50, 0], [4.55, -0.95, 3], [5.75, -0.25, 1]].map(function (p, i) { var o = K.put(leaf(0.10 + 0.035 * R(), 0.027 + 0.008 * R(), LEAFC[p[2]]), p[0], p[1], { y: y }); o.userData = { x: p[0], z: p[1], a: R() * 6.28, w: 0.3 * (R() - 0.5), k: i }; return o; }); },
    after: function (s) { noBirds(); lv.forEach(function (o) { var q = o.userData; o.position.set(q.x + 0.26 * s, y + 0.003 + 0.002 * Math.sin(s * 2 + q.k), q.z + 0.10 * s + 0.03 * Math.sin(s * 0.7 + q.k)); o.rotation.set(0.02 * Math.sin(s * 1.7 + q.k), q.a + q.w * s, 0.02 * Math.sin(s * 1.3 + 2 * q.k)); }); },
    cam: function (s, u) { var g = gl(u); return { eye: [mix(5.75, 6.05, g), y + mix(0.82, 0.74, g), mix(-2.3, -2.05, g)], at: [mix(5.95, 6.1, g), y, mix(-0.98, -0.86, g)], fov: 27, dof: 0 }; },
    look: { sun: [2.5, 0.65], waves: 0.9, mirror: 2.8, clouds: 0.5, shade: 12, vig: 0.5 }
  });
})();

// ---------------------------------------------------------------- the great blue heron, made for the lens: a neck that bends, wings of real feathers
var HER = null;
function heronModel() {
  if (HER) return HER;
  var M = function (a, b, c, o) { return PKToon.rampMat(a, b, c, Object.assign({}, o)); }, DS = { side: THREE.DoubleSide };
  var blue = M('#4d5862', '#76858f', '#b3c0c6', DS), slate = M('#3d4650', '#606d78', '#98a5ad', DS), dark = M('#14181f', '#262d38', '#46505e', DS), white = M('#a9b0b8', '#dfe2e2', '#ffffff', DS), neckC = M('#7d7c80', '#b3aeaa', '#e2dcd2', DS), bill = M('#8a5a14', '#d99a2b', '#ffd061', DS), legC = M('#2e2a26', '#4d463d', '#7d7263', DS), rust = M('#4d3528', '#77543f', '#a07c60', DS);
  function add(p, g, m, x, y, z, rx, ry, rz) { var o = new THREE.Mesh(g, m); o.position.set(x || 0, y || 0, z || 0); o.rotation.set(rx || 0, ry || 0, rz || 0); o.castShadow = o.receiveShadow = true; p.add(o); return o; }
  function sph(rx, ry, rz, n) { var g = new THREE.SphereGeometry(1, n || 18, (n || 18) * 0.7 | 0); g.scale(rx, ry, rz); return g; }
  // feathers: long blades with a round tip, all of one row in one mesh. each: [x, y, z, angle, length, width, droop]
  function row(list) { var P = []; list.forEach(function (f) { var N = 7, ca = Math.cos(f[3]), sa = Math.sin(f[3]), pt = function (t, s) { var w = f[5] * (0.42 + 0.58 * Math.sin(Math.PI * Math.min(1, 0.18 + t * 0.62))) * Math.sqrt(Math.max(0, 1 - Math.pow(t, 7))) * 0.5, l = f[4] * t, lx = s * w, y = -(f[6] || 0) * t * t * f[4] - Math.abs(s) * w * 0.12; return [f[0] + lx * ca + l * sa, f[1] + y, f[2] + lx * sa - l * ca]; };
    for (var i = 0; i < N; i++) { var a = i / N, b = (i + 1) / N, q = [pt(a, -1), pt(a, 0), pt(a, 1), pt(b, -1), pt(b, 0), pt(b, 1)]; [[0, 3, 1], [1, 3, 4], [1, 4, 2], [2, 4, 5]].forEach(function (t) { t.forEach(function (k) { P.push(q[k][0], q[k][1], q[k][2]); }); }); } });
    var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; }
  var g = new THREE.Group(), body = new THREE.Group(); g.add(body); body.position.y = 0.66;
  add(body, sph(0.105, 0.115, 0.27, 22), blue, 0, 0, 0); add(body, sph(0.085, 0.10, 0.16), neckC, 0, -0.012, 0.13);
  var tail = []; for (var i = -3; i <= 3; i++) tail.push([i * 0.012, 0.012 - Math.abs(i) * 0.003, -0.20, i * 0.11, 0.24, 0.055, 0.1]); add(body, row(tail), slate, 0, 0, 0);
  // the folded wings: long plates of feathers lying along the back
  var folded = []; [-1, 1].forEach(function (s) { var f = new THREE.Group(), L = []; for (var r = 0; r < 4; r++) for (var i = 0; i < 6; i++) L.push([(i - 2.5) * 0.022, 0.012 - r * 0.004, 0.17 - r * 0.075, (i - 2.5) * -0.05, 0.17 + r * 0.035, 0.05, 0.05]); add(f, row(L), blue); var T = []; for (i = 0; i < 6; i++) T.push([(i - 2.5) * 0.015, -0.006, -0.06, (i - 2.5) * -0.04, 0.30, 0.045, 0.06]); add(f, row(T), dark); f.position.set(s * 0.092, 0.035, 0); f.rotation.set(-0.02, s * 0.10, -s * 1.12); body.add(f); folded.push(f); });
  // long plumes on the breast and the back
  var pl = []; for (i = -3; i <= 3; i++) pl.push([i * 0.014, 0, 0, i * 0.10, 0.20 + 0.02 * (i & 1), 0.018, 0.1]); var br = add(body, row(pl), white, 0, 0.0, 0.235, -1.05, 0, 0);
  // the neck: a chain that bends
  var neck = [], p = body, NS = 22, NL = 0.028; for (i = 0; i < NS; i++) { var j = new THREE.Group(); j.position.set(0, i ? NL : 0.055, i ? 0 : 0.20); p.add(j); var r0 = 0.052 * Math.pow(1 - i / NS, 1.4) + 0.021; add(j, sph(r0, NL * 1.5, r0, 14), i > NS - 6 ? white : neckC, 0, NL * 0.5, 0); if (i > 3 && i < NS - 2 && i % 2) add(j, sph(r0 * 0.30, NL * 0.95, r0 * 0.2, 8), dark, (i % 4 > 1 ? 1 : -1) * r0 * 0.28, NL * 0.5, r0 * 0.88); neck.push(j); p = j; }
  var head = new THREE.Group(); head.position.y = NL; p.add(head); add(head, sph(0.032, 0.034, 0.062, 16), white, 0, 0.012, 0.018); [-1, 1].forEach(function (s) { add(head, sph(0.012, 0.012, 0.062, 10), dark, s * 0.021, 0.034, -0.004, 0.06, 0, 0); add(head, sph(0.008, 0.008, 0.008, 10), bill, s * 0.029, 0.016, 0.042); add(head, sph(0.0045, 0.0045, 0.0045, 8), dark, s * 0.0345, 0.016, 0.044); });
  add(head, row([[-0.008, 0, 0, 0.05, 0.19, 0.010, 0.35], [0.008, 0, 0, -0.05, 0.17, 0.010, 0.3]]), dark, 0, 0.036, -0.045); var bk = new THREE.ConeGeometry(0.0165, 0.17, 10); add(head, bk, bill, 0, 0.008, 0.152, Math.PI / 2, 0, 0); add(head, new THREE.ConeGeometry(0.0115, 0.15, 8), legC, 0, 0.0155, 0.142, Math.PI / 2, 0, 0);
  // legs: thigh, long shin
  var legs = [-1, 1].map(function (s) { var hip = new THREE.Group(); hip.position.set(s * 0.045, -0.07, -0.03); body.add(hip); add(hip, sph(0.034, 0.10, 0.042, 12), rust, 0, -0.05, 0); add(hip, new THREE.CylinderGeometry(0.0095, 0.008, 0.20, 7), legC, 0, -0.20, 0); var kn = new THREE.Group(); kn.position.y = -0.30; hip.add(kn); add(kn, sph(0.0125, 0.016, 0.0125, 8), legC); add(kn, new THREE.CylinderGeometry(0.008, 0.007, 0.40, 7), legC, 0, -0.20, 0); var ft = new THREE.Group(); ft.position.y = -0.40; kn.add(ft); [-0.5, 0, 0.5, Math.PI].forEach(function (a) { add(ft, new THREE.CylinderGeometry(0.0035, 0.006, 0.09, 5), legC, Math.sin(a) * 0.045, 0, Math.cos(a) * 0.045, Math.PI / 2, 0, -a); }); return { hip: hip, knee: kn, foot: ft }; });
  // wings: arm, forearm, hand; two rows of coverts, the long grey feathers, the black fingers
  var wings = [-1, 1].map(function (s) { var a = new THREE.Group(), b = new THREE.Group(), c = new THREE.Group(); a.position.set(s * 0.075, 0.055, 0.07); body.add(a); a.add(b); b.position.x = s * 0.24; b.add(c); c.position.x = s * 0.27; var bone = function (p, L, r0, r1) { var g2 = new THREE.CylinderGeometry(r1, r0, L, 9); g2.scale(1, 1, 0.55); add(p, g2, blue, s * L / 2, 0, 0, 0, 0, -s * Math.PI / 2); };
    bone(a, 0.25, 0.034, 0.026); bone(b, 0.28, 0.026, 0.020); bone(c, 0.17, 0.020, 0.010);
    var k, F = [], C1 = [], C2 = []; for (k = 0; k < 7; k++) { F.push([s * (0.0 + k * 0.038), -0.006 + 0.001 * k, -0.01, -s * 0.02 * k, 0.27, 0.062, 0.10]); C1.push([s * k * 0.038, 0.006, 0.0, 0, 0.15, 0.058, 0.08]); C2.push([s * k * 0.038, 0.014, 0.012, 0, 0.085, 0.055, 0.1]); } add(a, row(F), slate); add(a, row(C1), blue); add(a, row(C2), blue);
    F = []; C1 = []; C2 = []; for (k = 0; k < 8; k++) { F.push([s * k * 0.036, -0.006, -0.008, s * (0.0 + k * 0.022), 0.265 - 0.002 * k, 0.060, 0.10]); C1.push([s * k * 0.036, 0.006, 0.0, s * 0.05, 0.145, 0.055, 0.08]); C2.push([s * k * 0.036, 0.013, 0.010, s * 0.05, 0.08, 0.052, 0.1]); } add(b, row(F), dark); add(b, row(C1), blue); add(b, row(C2), blue);
    F = []; C1 = []; for (k = 0; k < 9; k++) { var t = k / 8; F.push([s * t * 0.17, -0.004, -0.006, s * (0.20 + 1.12 * Math.pow(t, 0.9)), 0.27 + 0.13 * Math.sin(t * 2.6), 0.050 - 0.012 * t, 0.10 + 0.10 * t]); if (k < 7) C1.push([s * t * 0.18, 0.006, 0, s * (0.25 + 0.9 * t), 0.12, 0.045, 0.08]); } add(c, row(F), dark); add(c, row(C1), slate); return { a: a, b: b, c: c, s: s }; });
  HER = { g: g, body: body, neck: neck, head: head, legs: legs, wings: wings, folded: folded, breast: br };
  // poses of the neck, from the shoulders up (radians, + leans forward)
  HER.N = { rest: [0.10, -0.20, -0.34, -0.34, -0.20, 0.10, 0.34, 0.42, 0.34, 0.20, 0.10], tall: [0.42, -0.14, -0.20, -0.16, -0.08, 0.02, 0.09, 0.12, 0.10, 0.06, 0.04], fly: [1.35, -0.35, -0.85, -1.00, -0.65, 0.30, 1.15, 1.15, 0.35, -0.55, -0.75] };
  HER.pose = function (q) {   // q: tilt, neck {rest, tall, fly}, head, crouch, open 0..1, flap [arm, forearm, hand], sweep, twist, legs 0 standing..1 trailing
    body.rotation.x = -q.tilt; var c = q.crouch || 0, a = c * 1.05, L = q.legs, i;
    neck.forEach(function (j, i) { var n = i >> 1; j.rotation.x = 0.5 * (HER.N.rest[n] * (q.rest || 0) + HER.N.tall[n] * (q.tall || 0) + HER.N.fly[n] * (q.fly || 0)); }); head.rotation.set(q.head[0], q.head[1], 0);
    var down = -0.66 + 0.30 * 1 + 0; body.position.y = 0.76 - 0.30 * (1 - Math.cos(a)) - 0.40 * (1 - Math.cos(a * 0.72));
    legs.forEach(function (l, i) { l.hip.rotation.x = mix(q.tilt + a, 1.50 + q.tilt * 0.4, L); l.knee.rotation.x = mix(-a * 1.72, 0.10 + 0.05 * i, L); l.foot.rotation.x = mix(0.72 * a, 1.1, L); });
    var o = q.open; wings.forEach(function (w) { var s = w.s; w.a.visible = o > 0.01; w.a.scale.setScalar(0.35 + 0.65 * o); w.a.rotation.set(q.twist || 0, s * mix(1.25, (q.sweep || 0), o), s * q.flap[0] * o, 'YZX'); w.b.rotation.set(0, s * mix(-1.9, -0.10 + (q.bend || 0), o), s * q.flap[1] * o, 'YZX'); w.c.rotation.set(0, s * mix(1.9, 0.12 - (q.bend || 0) * 1.4, o), s * q.flap[2] * o, 'YZX'); });
    folded.forEach(function (f) { f.scale.set(1, 1, 1); f.visible = o < 0.55; }); };
  return HER;
}

// ---------------------------------------------------------------- heron 48.1-52.6
(function () {
  var wl = cr(-62)[3], ST = [-64.3, -4.75], UP = 2.0, H0 = wl - 0.10, drops = [], rings = [], H;
  function bird(s) {
    var t = s - UP, r = Math.max(0, t), cro = ss(1.35, 1.82, s) * (1 - ss(1.84, 2.06, s)), open = ss(1.62, 2.02, s), v = 2.35;
    // the way it goes: up, and to the left across the sun, a little towards the lens
    var d = v * (r - 0.75 * (1 - Math.exp(-r / 0.75))), h = 0.66 * r * r / (1 + 0.42 * r) + 0.22 * ss(0, 0.28, t), yawS = 2.86, dir = 2.86 - 0.06 * r;
    var ph = 2 * Math.PI * (2.35 * t - 0.10 * r * r) , f = Math.cos(ph), A = 0.95 - 0.18 * ss(0.5, 1.6, t), lag = Math.cos(ph - 0.75), lag2 = Math.cos(ph - 1.35);
    return { x: ST[0] + Math.sin(dir) * d, z: ST[1] + Math.cos(dir) * d, y: H0 + h + (t > 0 ? -0.045 * Math.sin(ph - 0.3) * ss(0, 0.4, t) : 0), yaw: yawS - 0.06 * r, t: t, cro: cro, open: open, flap: [0.10 + A * f, 0.34 * lag + 0.02, 0.55 * lag2 + 0.05], down: Math.sin(ph) };
  }
  K.shot('heron', 48.1, 52.6, {
    hour: 7.2, at: [-63, -6], near: 26, wl: wl, wlOf: 'main', king: null,
    setup: function () {
      wetBank(); calm(-74, -52, 0.35); H = heronModel(); scene.add(H.g); K.props.push(H.g); H.g.rotation.order = 'YXZ'; life.heron.g.visible = false; undo.push(function () { life.heron.g.visible = true; });
      var m = PKToon.rampMat('#9fb6c2', '#e6eef0', '#ffffff', {}), R = K.seeded(4); drops = []; for (var i = 0; i < 22; i++) { var q = new THREE.Mesh(new THREE.SphereGeometry(0.006 + 0.007 * R(), 7, 5), m); scene.add(q); K.props.push(q); var a = R() * 6.28, sp = 0.2 + 0.7 * R(); drops.push({ m: q, vx: Math.cos(a) * sp, vz: Math.sin(a) * sp - 0.5, vy: 1.0 + 1.5 * R(), d: 0.16 * R() }); }
      rings = [0, 0.16, 0.36, -1.6].map(function (d) { var r = new THREE.Mesh(new THREE.RingGeometry(0.975, 1, 96), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); r.rotation.x = -Math.PI / 2; r.position.set(ST[0], wl + 0.012, ST[1]); scene.add(r); K.props.push(r); return { m: r, d: d }; });
    },
    after: function (s) {
      noBirds(); life.heron.g.visible = false; var b = bird(s), t = b.t, air = ss(0, 0.5, t), al = ss(0.25, 0.85, s);
      H.g.position.set(b.x, b.y - 0.02, b.z); H.g.rotation.set(0, b.yaw, -0.05 * air);
      H.pose({ tilt: mix(0.30 + 0.16 * al - 0.25 * b.cro, 0.16 + 0.30 * (1 - ss(0.2, 1.1, t)), air), rest: (1 - al) * (1 - ss(1.4, 2.0, s)), tall: al * (1 - ss(1.9, 2.9, s)) + (1 - al) * 0, fly: ss(1.9, 2.9, s), head: [mix(0.30 - 0.16 * al, 0.10, air), -0.55 * ss(0.5, 1.0, s) * (1 - ss(1.5, 1.9, s))], crouch: b.cro, open: b.open, flap: b.flap, sweep: 0.05, bend: 0.26 * Math.max(0, -b.down) * air, twist: 0.22 * b.down * air, legs: ss(0.10, 0.95, t) });
      drops.forEach(function (q) { var a = t - q.d - 0.02, y = wl + 0.02 + q.vy * a - 4.9 * a * a; q.m.visible = a > 0 && y > wl - 0.01; q.m.position.set(ST[0] + q.vx * a, y, ST[1] + q.vz * a); });
      rings.forEach(function (q) { var a = t - q.d; q.m.visible = a > 0; q.m.scale.setScalar(0.05 + 0.75 * Math.max(0, a)); q.m.material.opacity = 0.6 * Math.exp(-Math.max(0, a) * 1.1) * ss(0, 0.1, a); });
      H.g.updateMatrixWorld(true);
    },
    cam: function (s, u) { var g = gl(u), b = bird(s), k = 0.72 * ss(1.6, 3.6, s), f0 = [mix(-64.5, -64.6, g), wl + 0.72, mix(-5.75, -5.85, g)]; return { eye: [mix(-69.9, -69.5, g), wl + mix(0.42, 0.50, g), mix(-7.9, -7.8, g)], at: mix(f0, [b.x, b.y + 0.7, b.z], k), fov: 33, dof: 5, foc: [b.x, b.y + 0.7, b.z] }; },
    look: { sun: [1.28, 0.235], waves: 0.4, rays: 0.7, clouds: 0.45, shade: 10, mist: [0.09, 1.94, 0.3, 0.45], fog: [0.010, 7, 0.8, 0] }
  });
})();

// ---------------------------------------------------------------- wade 52.6-57.0
(function () {
  var path = [-27, -25, -23, -21, -19, -17, -15].map(function (x) { var c = cr(x); return [c[0], c[1]]; });
  K.shot('wade', 52.6, 57.0, {
    hour: 16.9, at: [-20, -6], near: 26, wl: cr(-20)[3], wlOf: 'main',
    king: K.walker(path, 0.45, 3.6, function (s) { return { look: [-0.25, 0.28] }; }),
    setup: function () { wetBank(); }, after: noBirds,
    cam: function (s, u, k) { var g = gl(u), y = cr(-20)[3], c = mix(cr(-16.5), cr(-17.1), g); return { eye: [c[0], y + mix(0.42, 0.5, g), c[1]], at: [k.x, y + 0.92, k.z], fov: 36, dof: 5 }; },
    look: { sun: [-1.60, 0.25], glitter: 1.6, waves: 0.6, rays: 0.45, fill: 1.25, shade: 14 }
  });
})();
