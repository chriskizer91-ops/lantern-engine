/* PART 4: THE NIGHT AND THE MORNING.  after 88-96.6 | trestle 96.6-104.2 | lantern 104.2-108.6 | teal 108.6-118.6
   After the storm the pond holds the sky; he walks the old line with a lantern; a luna moth takes the lantern for the moon; the sun comes up. */
var N = (K.NIGHT = {}), V3 = THREE.Vector3, _a = new V3(), _q = new THREE.Quaternion(), _e = new THREE.Euler();

// ---------------------------------------------------------------- taking things back: whatever this part changes on the set is put right before the next shot begins
// (and the wind and the drift of the cloud shadows start from the same place each time, so that a shot drawn in pieces has no seam in its grass)
K.nightUndo = K.nightUndo || [];
if (!K.begin.isNight) { (function (was) { K.begin = function (S) { K.nightUndo.splice(0).reverse().forEach(function (f) { f(); }); var id = typeof S === 'string' ? S : S.id; if (/^(after|trestle|lantern|teal)$/.test(id)) { LOOK.gust = LOOK.gustGoal = 0.3; LOOK.drift[0] = LOOK.drift[1] = 0; } return was.call(K, S); }; K.begin.isNight = true; })(K.begin); }
N.undo = K.nightUndo;
// takes everything out of the built sets whose corners lie inside inside(x, y, z), for the length of the shot. names: which batches to look through
N.carve = function (names, inside) {
  var v = new V3(); world.group.updateMatrixWorld(true);
  world.group.traverse(function (m) { if (!m.isMesh || m.isInstancedMesh || !names.test(m.name)) return; var a = m.geometry.attributes.position, was = null;
    for (var i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld); if (inside(v.x, v.y, v.z)) { was = was || a.array.slice(); a.setXYZ(i, 0, -90, 0); } }
    if (was) { a.needsUpdate = true; N.undo.push(function () { a.array.set(was); a.needsUpdate = true; }); } });
};

// ---------------------------------------------------------------- extra light in the painter, for this part only
// The painter asks FILM.look for its numbers at every picture. These add a few more, and are nothing at all in the shots that do not name them:
//   n_sky  1 = the Milky Way in clouds with dark lanes (and no hard edge), and a few great stars;  n_band [x, y, z] the pole it turns round
//   n_clear 0..1 = how much of the air and mist is held back in front of him;   n_rim [r, g, b, width] and n_from [x, y, z] = light on his edges, and where it comes from
//   n_shade [r, g, b] = how much of his own daylight he keeps (less: a silhouette)
//   n_soft 0..1 = lamplight that goes round his face smoothly, and turns it to amber;   n_calm [amount, low, high, how far off the bank stands] = takes the red out of clay between two heights, and out of its picture in the water below
//   n_pool [x, y, z, strength], n_poolw [water height, radius] = the lantern's light lying in still water
N.uni = {}; [['n_sky', 0], ['n_band', [0.45, 0.42, -0.79]], ['n_clear', 0], ['n_rim', [0, 0, 0, 1]], ['n_from', [0, 1, 0]], ['n_soft', 0], ['n_calm', [0, 0, 1, 18]], ['n_shade', [1, 1, 1]], ['n_pool', [0, 0, 0, 0]], ['n_poolw', [0, 1]]].forEach(function (q) {
  var d = q[1], w = Array.isArray(d) ? new THREE['Vector' + d.length]() : 0; N.uni[q[0]] = { get value() { var x = FILM.look[q[0]]; if (x == null) x = d; return Array.isArray(d) ? w.fromArray(x) : +x; } }; });
N.swap = function (t, a, b) { if (t.split(a).length !== 2) throw new Error('the painter is different inside. Looked for: ' + a.slice(0, 60)); return t.replace(a, function () { return b; }); };
N.skyGL = function (f) {
  f = N.swap(f, 'vec3 skyLight(vec3 d, float sharp){', ['uniform float n_sky; uniform vec3 n_band;',
    'vec3 milky(vec3 d){ vec3 n = normalize(n_band), a = normalize(cross(n, vec3(0.31, 0.2, 0.93))), e = cross(n, a); float b = dot(d, n); vec2 p = vec2(atan(dot(d, e), dot(d, a)), b);',
    '  float f1 = fFbm(p * vec2(3.2, 6.0) + 3.0), f2 = fFbm(p * vec2(9.0, 15.0) + f1 * 2.2 + 8.0), f3 = fFbm(p * vec2(2.4, 3.0) + 20.0);',
    '  float q = b + (f1 - 0.5) * 0.20, body = exp(-q * q * 11.0), core = exp(-q * q * 46.0), cl = smoothstep(0.30, 0.72, f1 * 0.45 + f2 * 0.60);',
    '  float r = b + (f3 - 0.5) * 0.34, lane = exp(-r * r * 260.0) * smoothstep(0.30, 0.55, f2 + 0.12) + 0.75 * smoothstep(0.52, 0.72, fFbm(p * vec2(7.0, 19.0) + f3 * 3.0 + 31.0)) * exp(-q * q * 30.0);',
    '  return (vec3(0.30, 0.37, 0.72) * body * (0.16 + 0.95 * cl) + vec3(0.80, 0.60, 0.62) * core * cl * cl * 0.85) * (1.0 - 0.82 * clamp(lane, 0.0, 1.0)); }',
    'vec3 skyLight(vec3 d, float sharp){'].join('\n'));
  f = N.swap(f, 'float band = exp(-pow(dot(d, mw) * 3.2, 2.0)), dust', 'float bq = dot(d, normalize(n_band)) * 3.2, band = n_sky > 0.5 ? exp(-bq * bq) : exp(-pow(dot(d, mw) * 3.2, 2.0)), dust');
  f = N.swap(f, 'c += fSky.y * vec3(0.55, 0.6, 0.85) * band * smoothstep(0.25, 0.8, dust) * 0.17 * smoothstep(0.02, 0.25, d.y);',
    'if (n_sky > 0.5) c += fSky.y * milky(d) * 0.24 * smoothstep(-0.02, 0.22, d.y); else c += fSky.y * vec3(0.55, 0.6, 0.85) * band * smoothstep(0.25, 0.8, dust) * 0.17 * smoothstep(0.02, 0.25, d.y);\n' +
    // a few great stars, each with a little breath of light round it
    ' if (sharp > 0.5 && n_sky > 0.5) { vec2 q = g * 0.30 + 41.0, id = floor(q), f = fract(q) - 0.5; float h = fHash(id + 6.3); if (h > 0.80) { vec2 o = vec2(fHash(id + 2.1), fHash(id + 8.4)) * 0.5 - 0.25; float r = length((f - o) * vec2(max(0.25, sqrt(1.0 - d.y * d.y)), 1.0)), tw = 0.86 + 0.14 * sin(fSky.z * (0.8 + h) + h * 70.0), big = 0.5 + 0.9 * fHash(id + 4.4); c += fSky.y * tw * big * mix(vec3(0.70, 0.82, 1.0), vec3(1.0, 0.80, 0.58), step(0.62, fHash(id + 1.2))) * (exp(-r * r * 2600.0) * 3.2 + exp(-r * 26.0) * 0.30) * smoothstep(0.0, 0.12, d.y); } }');
  return f; };
(function () {
  var mat = K.nightMat; if (!mat) { var real = renderer.render; renderer.render = function (s) { var q = s.children && s.children[0]; if (q && q.material && q.material.uniforms && q.material.uniforms.tDepth && q.material.uniforms.mist) mat = q.material; }; try { FILM.px.render(scene, K.cam); } finally { renderer.render = real; renderer.setRenderTarget(null); } if (!mat) throw new Error('the painter has no picture maker'); K.nightMat = mat; mat.userData.was = mat.fragmentShader; }
  for (var k in N.uni) mat.uniforms[k] = N.uni[k];
  var f = N.skyGL(mat.userData.was);
  f = N.swap(f, 'vec3 vpos(vec2 uv, float z)', 'uniform float n_clear; uniform vec4 n_rim; uniform vec3 n_from; uniform float n_soft; uniform vec4 n_calm; uniform vec4 n_pool; uniform vec2 n_poolw; uniform vec3 n_shade;\nvec3 vpos(vec2 uv, float z)');
  f = N.swap(f, '  bool sky = d0 >= 0.9999995;', '  float mine = 0.0; bool sky = d0 >= 0.9999995;');
  f = N.swap(f, '    vec3 P = vpos(uv, z), c = src.rgb;', ['    vec3 P = vpos(uv, z), c = src.rgb; vec3 Pw = camP + camR * P; if (hero) mine = 1.0; if (shine) mine = 0.8;',
    '    if (n_calm.x > 0.0 && !hero && !shine) { if (abs(Pw.y - n_calm.y) < 0.045 && wd.y < 0.0) Pw += vec3(wd.x, -wd.y, wd.z) * max(0.0, (n_calm.w - length(Pw.xz - camP.xz)) / length(wd.xz)); float red = smoothstep(0.03, 0.16, c.r - c.g) * smoothstep(n_calm.y - 0.06, n_calm.y - 0.03, Pw.y) * (1.0 - smoothstep(n_calm.z - 0.25, n_calm.z + 0.1, Pw.y)), lu = dot(c, vec3(0.3, 0.55, 0.15)); float gr = fFbm(vec2(Pw.x - Pw.z, Pw.y * 3.4) * 2.1), fl = fNoise(vec2((Pw.x - Pw.z) * 9.0, Pw.y * 30.0)); c = mix(c, lu * vec3(0.98, 0.90, 0.80) * (0.38 + 0.62 * smoothstep(0.25, 0.7, gr)) * (0.86 + 0.28 * fl), red * n_calm.x); Pw = camP + camR * P; }'].join('\n'));
  f = N.swap(f, '    float occ = 0.0;', ['    if (hero && n_soft > 0.0) { vec3 S = N * 1.0; float k = res.y / 1080.0, tn = fHash(gl_FragCoord.xy) * 6.283; for (int i = 0; i < 26; i++) { float fi = float(i), an = fi * 2.39996 + tn, ra = sqrt((fi + 0.5) / 26.0) * 24.0 * k; vec2 q = uv + vec2(cos(an), sin(an)) * ra / res; vec2 h2 = t * 5.0 * k; float z0 = lin(texture2D(tDepth, q).r), zx = lin(texture2D(tDepth, q + vec2(h2.x, 0.0)).r), zy = lin(texture2D(tDepth, q + vec2(0.0, h2.y)).r); float we = (1.0 - smoothstep(0.03, 0.10, abs(z0 - z))) * (1.0 - smoothstep(0.012, 0.035, max(abs(zx - z0), abs(zy - z0)))); if (we <= 0.0) continue; vec3 A = vpos(q, z0), M = normalize(cross(vpos(q + vec2(h2.x, 0.0), zx) - A, vpos(q + vec2(0.0, h2.y), zy) - A)); S += (dot(M, P) > 0.0 ? -M : M) * we; } N = normalize(mix(N, normalize(S), n_soft)); }',
    '    float occ = 0.0;'].join('\n'));
  f = N.swap(f, 'g = toLin(g); vec3 bl = toLin(c);', 'g = toLin(g); vec3 bl = toLin(c); if (hero) g *= n_shade; if (hero && n_soft > 0.0) { float lb = dot(bl, vec3(0.3, 0.6, 0.1)); bl = mix(bl, lb * vec3(1.16, 0.98, 0.66), 0.62 * n_soft); }');
  f = N.swap(f, '* 0.75 + 0.25, sh = 1.0;', '* 0.75 + 0.25, sh = 1.0; if (hero) lam = mix(lam, pow(clamp(dot(N, L / max(dl, 1e-3)) * 0.5 + 0.5, 0.0, 1.0), 1.5), n_soft);');
  f = N.swap(f, '    g *= 1.0 + flash * 3.0;', ['    g *= 1.0 + flash * 3.0;',
    // light on his edges: where, a few points of the picture away towards the light, there is nothing but far air
    '    if (hero && n_rim.w > 0.0 && dot(n_rim.rgb, vec3(1.0)) > 0.0) { vec3 F = n_from * camR; vec2 to = normalize(F.xy + vec2(1e-4)); float e = 0.0, k = res.y / 1080.0 * n_rim.w; for (int i = 0; i < 8; i++) { float an = float(i) * 0.7853982; vec2 dr = vec2(cos(an), sin(an)); float wgt = 0.10 + 0.90 * max(0.0, dot(dr, to)); for (int j = 1; j < 5; j++) { float zs = lin(texture2D(tDepth, uv + dr * float(j) * k / res).r); e += wgt * smoothstep(0.25, 0.8, zs - z) * (1.15 - 0.22 * float(j)); } } e = clamp(e / 5.0, 0.0, 1.0); e *= e * (3.0 - 2.0 * e); g += n_rim.rgb * e * (0.35 + 1.3 * dot(bl, vec3(0.34))) * (1.0 - 0.8 * smoothstep(15.0, 50.0, z)); }',
    // the lantern lying in the water: the bent ray from here passes this near to the flame
    '    if (n_pool.w > 0.0 && !hero && !shine && abs(Pw.y - n_poolw.x) < 0.035) { vec2 rp = vec2(fNoise(Pw.xz * vec2(5.0, 5.0) + fSky.z * 0.25), fNoise(Pw.zx * vec2(5.0, 5.0) - fSky.z * 0.21)) - 0.5; vec3 R = normalize(vec3(wd.x + rp.x * 0.05, -wd.y * (1.0 + rp.y * 0.55), wd.z)), D = n_pool.xyz - Pw; float tt = max(0.0, dot(D, R)); vec3 M = D - R * tt; M.y *= 0.62; float dd = length(M); g += vec3(1.0, 0.50, 0.17) * n_pool.w * (0.40 * exp(-dd * dd / (n_poolw.y * n_poolw.y)) + 1.5 * exp(-dd * dd * 90.0)); }'].join('\n'));
  f = N.swap(f, 'fa = min(fa, fog.z);', 'fa = min(fa, fog.z); fa *= 1.0 - n_clear * mine * (1.0 - 0.2 * smoothstep(8.0, 40.0, dist));');
  f = N.swap(f, 'col = mix(col, air * 1.06, min(m, mist.w)); }', 'col = mix(col, air * 1.06, min(m, mist.w) * (1.0 - n_clear * mine * (sky ? 1.0 : 1.0 - 0.2 * smoothstep(8.0, 40.0, dist)))); }');
  mat.fragmentShader = f; mat.needsUpdate = true;
})();

// ---------------------------------------------------------------- stars in the water
// The painter's water leaves the sharp stars out of its mirror. This puts them back: the same sky, looked up along the same bent ray,
// only where nothing else is mirrored. By day there are no stars, so it changes nothing for the other parts.
if (!K.starW) {
  K.starW = { value: 0 }; K.nightSky = N.uni;
  world.waters.forEach(function (q) {
    var m = q.m.material; if (m.userData.stars) return; m.userData.stars = 1; var base = m.onBeforeCompile, key = m.customProgramCacheKey();
    m.onBeforeCompile = function (sh) {
      base(sh); sh.uniforms.uStarW = K.starW; sh.uniforms.n_sky = K.nightSky.n_sky; sh.uniforms.n_band = K.nightSky.n_band; var A = 'tone = mix(body, rc, fr * fWat.x);', f = sh.fragmentShader; if (f.indexOf(A) < 0) throw new Error('no water mirror found');
      sh.fragmentShader = 'uniform float uStarW;\n' + N.skyGL(f).replace(A, A + ' if (uStarW > 0.0 && fSky.y > 0.0) { vec3 Ns = normalize(vec3(n.x * 0.35, 1.0, n.y * 0.35)), Rs = reflect(-V, Ns); Rs = normalize(vec3(Rs.x, abs(Rs.y) + 0.004, Rs.z)); float open = 1.0; if (uReflOn > 0.0) open = 1.0 - smoothstep(0.1, 0.4, texture2D(uRefl, clamp(vRefl.xy / vRefl.w + n * vec2(0.02, 0.04), 0.002, 0.998)).a); vec3 sd = max(skyLight(Rs, 1.0) - skyLight(Rs, 0.0), vec3(0.0)); tone += sd * uStarW * open * (0.35 + 0.65 * fr); }');
    };
    m.customProgramCacheKey = function () { return key + '-stars'; }; m.needsUpdate = true;
  });
}

// ---------------------------------------------------------------- the lantern: a real one, hung from his fingers
N.lantern = function () {
  var g = new THREE.Group(), pt = function (k, o) { return PKValley.paint(k, o); }, brass = pt('lampG') , add = function (geo, m, x, y, z, rx, ry, rz) { var q = new THREE.Mesh(geo, m); q.position.set(x || 0, y || 0, z || 0); q.rotation.set(rx || 0, ry || 0, rz || 0); g.add(q); return q; };
  var cyl = function (a, b, h, n) { return new THREE.CylinderGeometry(a, b, h, n || 20); }, Y = -0.335;
  add(cyl(0.060, 0.072, 0.035), brass, 0, Y + 0.018); add(cyl(0.066, 0.066, 0.012), brass, 0, Y + 0.041); add(cyl(0.030, 0.045, 0.022), brass, 0, Y + 0.056);
  // the glass: a round-bellied chimney with a flame standing in it. The flame is painted on the glass as the lens sees it: white at the heart, gold, then amber falling off to dark at the edge
  var glow = N.flame0 = N.flame0 || new THREE.ShaderMaterial({ uniforms: { time: { get value() { return time; } } },
    vertexShader: 'varying vec2 vF; varying float vE; varying float vD; void main(){ vec4 v = modelViewMatrix * vec4(position, 1.0), c = modelViewMatrix * vec4(0.0, position.y, 0.0, 1.0); vF = vec2(length((modelMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xyz) , position.y); vF.x = (v.x - c.x) / 0.052 / vF.x; vE = abs(normalize(normalMatrix * normal).z); vD = -v.z; gl_Position = projectionMatrix * v; }',
    fragmentShader: 'uniform float time; varying vec2 vF; varying float vE; varying float vD; void main(){ float y = (vF.y - 0.068) / 0.100, w = sin(time * 9.1) * 0.5 + sin(time * 5.3 + 1.0) * 0.35 + sin(time * 14.7) * 0.15, x = vF.x - 0.05 * w * clamp(y, 0.0, 1.0) * clamp(y, 0.0, 1.0); y /= 1.0 + 0.03 * sin(time * 7.7);' +
      ' float u = clamp(y, 0.0, 1.0), hw = 0.40 * pow(sin(3.14159 * pow(u, 0.62)), 0.85) * (1.0 - 0.25 * u) + 0.001, on = step(0.0, y) * step(y, 1.0), a = abs(x) / hw; float fl = on * (1.0 - smoothstep(0.62, 1.0, a)), core = on * (1.0 - smoothstep(0.15, 0.75, a)) * smoothstep(0.02, 0.22, y) * (1.0 - 0.35 * smoothstep(0.6, 1.0, y));' +
      ' float d = length(vec2(x * 0.92, (y - 0.42) * 1.05)), halo = exp(-d * d * 2.3); vec3 c = mix(vec3(0.20, 0.085, 0.03), vec3(0.86, 0.42, 0.12), halo); c = mix(c, vec3(1.0, 0.66, 0.24), fl); c = mix(c, vec3(1.0, 0.95, 0.76), core); c = mix(c, c * vec3(0.55, 0.62, 0.95), on * fl * (1.0 - smoothstep(0.0, 0.12, y)) * 0.7); c += vec3(0.30, 0.22, 0.13) * pow(1.0 - vE, 3.0) + vec3(0.16, 0.13, 0.09) * smoothstep(0.10, 0.0, abs(x + 0.62)) * smoothstep(0.1, 0.5, y); c = mix(c, vec3(1.0, 0.84, 0.50), 0.75 * smoothstep(4.0, 11.0, vD) * (0.35 + 0.65 * halo)); gl_FragColor = vec4(c, 0.25); }' });
  var P = []; for (var i = 0; i <= 12; i++) { var t = i / 12; P.push(new THREE.Vector2(0.026 + 0.026 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.12)), 0.8), 0.06 + t * 0.128)); }
  g.userData.glass = add(new THREE.LatheGeometry(P, 20), glow, 0, Y);
  add(cyl(0.040, 0.050, 0.016), brass, 0, Y + 0.196); add(cyl(0.024, 0.040, 0.030), brass, 0, Y + 0.218); add(cyl(0.030, 0.026, 0.014), brass, 0, Y + 0.240);
  [-1, 1].forEach(function (s) { add(cyl(0.005, 0.005, 0.165, 8), brass, s * 0.066, Y + 0.118); add(cyl(0.004, 0.004, 0.05, 6), brass, s * 0.045, Y + 0.202, 0, 0, 0, s * 1.35); });
  [0.09, 0.15].forEach(function (y) { add(new THREE.TorusGeometry(0.058, 0.0028, 6, 28), brass, 0, Y + y, 0, Math.PI / 2); });
  for (var k = 0; k < 4; k++) add(cyl(0.0026, 0.0026, 0.15, 6), brass, 0.057 * Math.cos(k * 1.5708 + 0.78), Y + 0.12, 0.057 * Math.sin(k * 1.5708 + 0.78));
  // the bail, up to his fingers
  add(new THREE.TorusGeometry(0.066, 0.0036, 6, 26, Math.PI), brass, 0, Y + 0.262, 0); [-1, 1].forEach(function (s) { add(cyl(0.0036, 0.0036, 0.066, 6), brass, s * 0.066, Y + 0.23); });
  g.children.forEach(function (m) { m.castShadow = false; m.receiveShadow = false; m.position.y -= 0.0; });
  g.userData.up = 0.335 - 0.262 - 0.066; return g;   // the top of the bail sits this far under the fingers' point
};
// his arm holds it: joints turned by hand after the moves are laid on. pose = {UpperArm_R:[x,y,z], ...}
N.save = {}; N.restore = function () { for (var j in N.save) king.joints[j].quaternion.copy(N.save[j]); N.save = {}; };
N.pose = function (p, w) { w = w == null ? 1 : w; for (var j in p) { var q = king.joints[j].quaternion; if (!N.save[j]) N.save[j] = q.clone(); _e.set(p[j][0], p[j][1], p[j][2], 'XYZ'); q.slerp(_q.setFromEuler(_e), w); } };
N.flick = function (t) { return 0.95 + 0.03 * Math.sin(t * 9.1) + 0.02 * Math.sin(t * 23.7 + 1.3) + 0.02 * Math.sin(t * 5.3); };
N.hang = function (L, swing, side, light) {   // hangs the lantern L under his right hand and puts the light where the flame is
  king.root.updateMatrixWorld(true); king.joints.Fingers_R.getWorldPosition(_a); var q = king.joints.Hand_R.getWorldPosition(new V3()); _a.lerp(q, -0.25);
  L.position.copy(_a); L.rotation.set(swing, P.yaw + (light.turn || 0), side || 0, 'YXZ'); L.updateMatrixWorld(true);
  var f = new V3(0, -0.21, 0).applyMatrix4(L.matrixWorld), k = N.flick(time); N.flame = f;
  px.setLights([{ x: f.x, y: f.y, z: f.z, r: (light.r || 5.2) * (0.97 + 0.03 * k), c: light.c || [1.3, 0.92, 0.55], a: (light.a || 1) * k, shadow: light.shadow !== false }].concat(light.more || []));
};

// ---------------------------------------------------------------- fireflies: soft round sparks that drift and breathe, always the same at the same moment
N.flies = function (n, x, z, rx, rz, seed, o) {
  o = o || {}; var R = K.seeded(seed), m = PKToon.rampMat('#c9d85a', '#e6f08a', '#f6ffc0', {}), D = [], H = new THREE.Object3D(); m.opacity = 0.25;
  var im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(o.r || 0.02, 1), m, n); im.frustumCulled = false; im.castShadow = im.receiveShadow = false;
  for (var i = 0; i < n; i++) { var a = R() * 6.283, r = Math.sqrt(R()); D.push({ x: x + Math.cos(a) * r * rx, z: z + Math.sin(a) * r * rz, y: (o.y0 || 0.25) + R() * (o.y1 || 1.4), p: R() * 60, per: 3.2 + R() * 3.4, on: 0.35 + 0.35 * R(), k: 0.6 + 0.6 * R() }); }
  D.forEach(function (d) { var h = W.height(d.x, d.z), w = W.water(d.x, d.z); d.h = w == null ? h : Math.max(h, w); }); scene.add(im); K.props.push(im);
  var W0 = 1; im.userData.go = function (t, amt) { D.forEach(function (d, i) { var ph = ((t + d.p) % d.per) / d.per, lit = ph < d.on ? Math.pow(Math.sin(ph / d.on * Math.PI), 0.8) : 0; var near = K.c ? Math.hypot(K.c.eye[0] - d.x, K.c.eye[2] - d.z) : 9;
    H.position.set(d.x + 0.7 * Math.sin(t * 0.23 + d.p) + 0.25 * Math.sin(t * 0.71 + d.p * 2), d.h + d.y + 0.16 * Math.sin(t * 0.8 + d.p) + 0.1 * Math.sin(t * 0.37 + d.p * 3), d.z + 0.7 * Math.cos(t * 0.19 + d.p * 1.3)); H.scale.setScalar(Math.max(0.0001, lit * d.k * (amt == null ? 1 : amt) * K.ss(1.0, 2.6, near) * Math.min(1, near / 7))); H.updateMatrix(); im.setMatrixAt(i, H.matrix); }); im.instanceMatrix.needsUpdate = true; };
  return im;
};
var W = world, POND = 4.0416;
N.away = function (ids) { life.bats.m.visible = false; life.sight.forEach(function (q) { if (ids.indexOf(q.id) >= 0) q.objs.forEach(function (o) { o.visible = false; }); }); };   // day creatures that have gone to bed

// reeds: tufts of long bent blades, standing in and beside still water. spots = [[x, z, scale], ...]
N.reeds = function (spots, seed, hang) {   // hang: soft grass that rises a little and falls over the edge
  var P = [], Nn = [], S = [], R = K.seeded(seed || 7);
  for (var b = 0; b < 9; b++) { var a = b / 9 * 6.283 + R(), H = 0.55 + 0.45 * R(), L = 0.10 + 0.34 * R() * R(), w = 0.0085 + 0.004 * R(), ox = (R() - 0.5) * 0.2, oz = (R() - 0.5) * 0.2, c = Math.cos(a), d = Math.sin(a), n = 6, row = function (i) { var t = i / n; if (hang) { var q = 0.10 + 0.5 * L * 2.4 * t, hy = 0.42 * H * t * (1 - t) * 2.2 - 0.62 * H * t * t * t, hw = 0.017 * (1 - Math.pow(t, 2.4)) + 0.0008; return [[ox + c * q - d * hw, hy, oz + d * q + c * hw], [ox + c * q + d * hw, hy, oz + d * q - c * hw]]; } var o = L * t * t * t + 0.05 * t, W1 = w * (1 - Math.pow(t, 2.2)) + 0.0006, y = H * (t - 0.16 * L * t * t * t); return [[ox + c * o - d * W1, y, oz + d * o + c * W1], [ox + c * o + d * W1, y, oz + d * o - c * W1]]; };
    for (var i = 0; i < n; i++) { var A = row(i), B = row(i + 1); [A[0], A[1], B[0], B[0], A[1], B[1]].forEach(function (v) { P.push(v[0], v[1], v[2]); Nn.push(c * 0.5, 0.8, d * 0.5); S.push(v[1] * v[1] * 0.7); }); } }
  var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('sway', new THREE.Float32BufferAttribute(S, 1));
  var im = new THREE.InstancedMesh(g, PKValley.paint(hang || 'reed', { soft: true, sway: true, side: true }), spots.length), o = new THREE.Object3D(); im.frustumCulled = false; im.castShadow = false; im.receiveShadow = true;
  spots.forEach(function (q, k) { o.position.set(q[0], q[3] != null ? q[3] : W.terrain(q[0], q[1]) - 0.02, q[1]); o.rotation.set((R() - 0.5) * 0.2, R() * 6.283, (R() - 0.5) * 0.2); o.scale.set(q[2], q[2] * (0.75 + 0.5 * R()), q[2]); o.updateMatrix(); im.setMatrixAt(k, o.matrix); }); scene.add(im); K.props.push(im); return im;
};

// ---------------------------------------------------------------- 88.0 the pond, after: last blue light going into stars
K.shot('after', 88.0, 96.6, {
  hour: function (s, u) { return 20.0 + 0.9 * u; }, struck: true, leaves: false, lantern: 1,
  at: [-66, 38], near: 36, wl: POND, grass: [[-70, 34, 6, 8000, 0.2], [-76.0, 34.2, 2.0, 2200, 0.95], [-62, 32.6, 3, 2500, 0.24]],
  // heaven is under our feet (he looks down, into the water) as well as over our heads (and up)
  king: function (s) { var d = K.ss(1.0, 3.2, s) * (1 - K.ss(4.6, 7.0, s)), up = K.ss(4.9, 7.6, s); return { x: -70.7, z: 36.4, yaw: 2.3, act: 'idle', look: [-0.35 * up, 0.42 * d - 0.62 * up] }; }, tgt: [-66, 5.0, 40],
  setup: function () { K.starW.value = 1.5; N.L = K.put(N.lantern(), -70.05, 35.75, { up: 0.33, ry: 0.4 });
    var R = K.seeded(12), S = [], i, x, z, h; for (i = 0; i < 9000 && S.length < 620; i++) { x = -80 + 26 * R(); z = 31 + 19 * R(); if (x > -62 && z > 38) continue; h = W.terrain(x, z) - POND; var cl = 0.5 + 0.5 * Math.sin(x * 1.3 + 2 * Math.sin(z * 0.9)); if (h < -0.16 || h > 0.42 || R() > 0.15 + 0.85 * cl * cl) continue; if (Math.hypot(x + 70.4, z - 36.1) < 1.5) continue; S.push([x, z, 0.35 + 0.55 * cl * (0.6 + 0.5 * R())]); }
    [[1.55, 0.95, 1.0], [1.7, 1.12, 0.9], [1.85, 1.0, 1.05], [2.1, 1.35, 1.1], [2.3, 1.2, 0.9], [2.6, 1.7, 1.1], [2.0, -1.15, 0.7], [2.3, -1.35, 0.8], [2.7, -1.5, 0.75]].map(function (q) { return [-57.4 - 0.85 * q[0] + 0.53 * q[1], 44.5 - 0.53 * q[0] - 0.85 * q[1], q[2], POND - 0.32]; }).forEach(function (q) { S.push(q); });
    // grass hanging over the lip of the bank, in clumps, so the clay shows only here and there
    var LP = [[], []], j; for (i = 0; i < 1500; i++) { x = -80 + 27 * R(); var cg = 0.5 + 0.5 * Math.sin(x * 2.3 + 1.7 * Math.sin(x * 0.7)), top = 0.62 + 0.26 * R(); if (R() > 0.15 + cg) continue; for (z = 38.5; z > 27; z -= 0.12) if (W.terrain(x, z) - POND > top) break; if (z <= 27 || Math.hypot(x + 70.4, z - 36.1) < 0.7) continue; LP[R() < 0.3 ? 1 : 0].push([x, z + 0.05, 0.40 + 0.55 * cg * (0.5 + R())]); }
    N.reeds(LP[0], 8, 'grass'); N.reeds(LP[1], 9, 'grassL');
    N.reeds(S, 7); for (i = 0; i < 90; i++) { x = -78 + 16 * R(); z = 32 + 11 * R(); h = W.terrain(x, z) - POND; var k = R(), sz = 0.04 + 0.16 * k * k; if (h < -0.05 || h > 0.7 || Math.hypot(x + 70.4, z - 36.1) < 0.9) continue; var g = new THREE.DodecahedronGeometry(sz, 1); var m = new THREE.Mesh(g, PKValley.paint('rock', { flat: true })); m.scale.set(1.3, 0.6, 1); K.put(m, x, z, { ry: R() * 6, up: sz * 0.15 }); }
    N.F = N.flies(80, -66, 38, 12, 9, 41, { r: 0.026 }); },
  after: function (s, dt, u) {
    AMB.fm.visible = false; N.F.userData.go(time, K.ss(-1, 3, s)); var p = N.L.position, k = N.flick(time);
    px.setLights([{ x: p.x, y: p.y - 0.2, z: p.z, r: 3.4, c: [1.3, 0.92, 0.55], a: k, shadow: false }]);
    N.pool = [p.x, p.y - 0.13, p.z, 0.8 * k]; N.away(['teal', 'dragonfly', 'butterfly', 'cardinal']);
  },
  cam: function (s, u) { var g = K.glide(u, 0.4); return { eye: [-56.0 - 1.4 * g, 4.44 + 0.05 * g, 45.4 - 0.9 * g], at: [-70.4, 5.75 + 0.35 * g, 35.9], fov: 35 }; },
  look: function (s, u) { return { stars: 0.25 + 1.15 * K.ss(0.0, 0.9, u), clouds: 0.1, waves: 0.16, hor: K.mix([0.54, 0.34, 0.40], [0.26, 0.24, 0.42], K.ss(0, 1, u)), top: K.mix([0.12, 0.17, 0.40], [0.055, 0.08, 0.22], K.ss(0, 1, u)), key: 0.45, fill: 0.7, mist: [0.028, 4.0, 0.3, 0.3], fogC: K.mix([0.34, 0.24, 0.36], [0.14, 0.16, 0.32], K.ss(0, 1, u)), fog: [0.005, 10, 0.6, 0], bloom: 0.85, shade: 20, moon: [2.6, 0.5], n_sky: 1, n_calm: [0.8, POND, POND + 0.93, 17.6], n_soft: 0.8, n_pool: N.pool, n_poolw: [POND, 0.75] }; }
});

// ---------------------------------------------------------------- 96.6 the trestle carries stars instead
N.pale = function () { N.carve(/^Batch_(syc|trunk)/, function (x, y, z) { return Math.hypot(x - 111, z - 15.4) < 0.9; }); };   // a pale sycamore trunk behind him that read as a lit post
K.shot('trestle', 96.6, 104.2, {
  hour: 22.5, lantern: 1, at: [92, 9], near: 40, leaves: false, wl: -0.57, wlOf: 'main',
  king: function (s) { return K.walker([[95.62, 19], [95.62, 0]], 0.62, 7.2)(s); }, tgt: [90, 1.0, 9],
  setup: function () { N.save = {}; N.pale(); N.L = K.put(N.lantern(), 96, 9, {}); K.starW.value = 1.5; N.F = N.flies(40, 91, 9, 6, 7, 17); },
  each: function () { N.restore(); },
  after: function (s) { AMB.fm.visible = false; N.away(['dragonfly', 'butterfly', 'cardinal', 'luna']); N.F.userData.go(time); N.pose({ UpperArm_R: [-0.62, 0, -0.22], Forearm_R: [-0.75, 0, 0], Fingers_R: [0, 0, 1.0] }); var ph = s * 2 * Math.PI * 0.62 / 0.67 / 1.1; N.hang(N.L, 0.07 * Math.sin(ph), 0.03 * Math.sin(ph * 0.5), { r: 6, a: 1 }); },
  cam: function (s, u) { var g = K.glide(u, 0.4); return { eye: [87.3 + 0.7 * g, 1.9, 4.5 + 0.7 * g], at: [96, 5.0, 9.9 - 1.3 * g], fov: 43 }; },
  look: { stars: 1.35, clouds: 0, fog: [0.004, 8, 0.6, 0], bloom: 0.9, moon: [2.6, -0.4], waves: 0.4, n_sky: 1, n_band: [-0.52, 0.52, 0.565], n_soft: 0.8 }
});

// ---------------------------------------------------------------- 104.2 close: the lantern, and what comes to it
// a spark of the flame in each eye
N.eyes = function () { var H = king.joints.Head, g = new THREE.SphereGeometry(0.0042, 10, 8), m = new THREE.MeshBasicMaterial({ color: '#ffd98a' }); m.opacity = 0.25; N.sparks.forEach(function (p) { var q = new THREE.Mesh(g, m); q.position.set(p[0], p[1], p[2]); q.castShadow = q.receiveShadow = false; H.add(q); N.undo.push(function () { H.remove(q); }); }); };
N.sparks = [[-0.0405, 0.1800, 0.1435], [0.0405, 0.1800, 0.1435]];
// a luna moth, pale green, that takes the lantern for the moon
N.moth = function () {
  var g = new THREE.Group(), M = function (a, b, c) { var m = PKToon.rampMat(a, b, c, { side: THREE.DoubleSide }); m.opacity = 0.5; return m; }, green = M('#8fbf8a', '#bfe3b0', '#dff5cc'), edge = M('#7a4a5a', '#9a5a6a', '#b87a86'), eye = M('#c9a050', '#efd27a', '#fff0b0'), white = M('#cfcbc2', '#eceae4', '#fbf9f4');
  var sh = function (pts) { var s = new THREE.Shape(); s.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i += 3) s.bezierCurveTo(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], pts[i + 2][0], pts[i + 2][1]); var q = new THREE.ShapeGeometry(s, 14); q.rotateX(Math.PI / 2); return q; };
  g.userData.w = [-1, 1].map(function (S) {
    var w = new THREE.Group(), f = function (pts) { return pts.map(function (p) { return [p[0] * S, p[1]]; }); }, add = function (geo, m, y) { var q = new THREE.Mesh(geo, m); q.position.y = y; q.castShadow = q.receiveShadow = false; w.add(q); return q; };
    add(sh(f([[0.004, 0.012], [0.02, 0.03], [0.05, 0.040], [0.062, 0.034], [0.066, 0.030], [0.058, 0.012], [0.050, 0.002], [0.035, -0.006], [0.015, -0.006], [0.004, -0.004]])), green, 0.0012);
    add(sh(f([[0.004, 0.004], [0.025, 0.004], [0.044, -0.004], [0.040, -0.018], [0.036, -0.030], [0.026, -0.032], [0.026, -0.044], [0.026, -0.058], [0.036, -0.066], [0.033, -0.074], [0.026, -0.078], [0.017, -0.062], [0.015, -0.044], [0.012, -0.026], [0.004, -0.018], [0.004, -0.006]])), green, 0);
    var c = new THREE.CircleGeometry(0.0034, 12); c.rotateX(-Math.PI / 2); add(c, eye, 0.0024).position.set(S * 0.038, 0.0024, 0.018); add(c, eye, 0.0012).position.set(S * 0.026, 0.0012, -0.014);
    add(sh(f([[0.002, 0.012], [0.02, 0.0312], [0.05, 0.0425], [0.063, 0.0345], [0.05, 0.0395], [0.02, 0.0265], [0.002, 0.009]])), edge, 0.002);
    g.add(w); w.S = S; return w; });
  var b = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), white); b.scale.set(0.006, 0.006, 0.018); g.add(b); g.scale.setScalar(1.5); return g;
};
K.shot('lantern', 104.2, 108.6, {
  hour: 22.8, lantern: 1, at: [96, 9], near: 40, leaves: false, king: function (s) {   // he hardly moves his head (his standing move looks about; most of that is taken back out)
    var f = king.actions.idle.time / 4 * 2 * Math.PI, sway = 0.23 * Math.sin(f) + 0.07 * Math.sin(2 * f + 1); return { x: 95.8, z: 6.5, yaw: -2.5, act: 'idle', look: [-0.20 - 0.85 * sway + 0.05 * Math.sin(s * 0.8), 0.02 + 0.13 * K.ss(1.4, 3.4, s)] }; },
  setup: function () { N.save = {}; N.pale(); N.L = K.put(N.lantern(), 96, 9, {}); N.M = K.put(N.moth(), 96, 9, {}); N.eyes(); N.F = N.flies(40, 99, 13, 8, 6, 23, { y1: 6 }); },
  each: function () { N.restore(); },
  after: function (s) {
    AMB.fm.visible = false; N.away(['dragonfly', 'butterfly', 'cardinal', 'luna']); N.F.userData.go(time); N.pose({ UpperArm_R: [-1.45, 0.1, -0.15], Forearm_R: [-0.85, 0, 0], Hand_R: [0.2, 0, 0], Fingers_R: [0, 0, 1.0] }); N.hang(N.L, 0.02 * Math.sin(s * 1.7), 0, { r: 4.6, a: 0.62, shadow: false });
    // she comes in on a slow turn, and settles on the lantern's shoulder
    var c = N.L.position, u = K.ss(-1.4, 2.5, s), a = -1.75 + 5.2 * (1 - u), r = 0.058 + 0.50 * Math.pow(1 - u, 1.1), y = -0.082 + 0.34 * (1 - u) + 0.03 * Math.sin(s * 5) * (1 - u), m = N.M; m.position.set(c.x + Math.sin(a) * r, c.y + y, c.z + Math.cos(a) * r);
    var fl = 1 - K.ss(2.1, 3.0, s), f = Math.sin(s * 2 * Math.PI * 5.2) * 0.9 * fl + (1 - fl) * (0.30 + 0.24 * Math.sin(s * 2.6)); m.rotation.set(-0.35 - 0.95 * K.ss(0.5, 1, u), a + Math.PI * (0.5 + 0.5 * K.ss(0.5, 1, u)), 0, 'YXZ'); m.children[0].userData.w.forEach(function (w) { w.rotation.z = w.S * f; });
    px.setLights(px.lights().concat([{ x: m.position.x - 0.30, y: m.position.y + 0.05, z: m.position.z - 0.12, r: 0.55, c: [1.25, 1.1, 0.68], a: 0.42 * u, shadow: false }]));   // a little of the light finds her back
  },
  cam: function (s, u) { var g = K.glide(u, 0.4); return { eye: [93.75 + 0.1 * g, 5.35, 5.6 + 0.15 * g], at: [95.62, 5.33, 6.2], fov: 27, dof: 12, foc: [95.5, 5.4, 6.1], keep: 0.35 }; },
  look: { stars: 1.4, clouds: 0, fog: [0.004, 8, 0.6, 0], bloom: 0.9, ink: 0.7, moon: [2.6, -0.4], n_sky: 1, n_band: [-0.52, 0.52, 0.565], n_soft: 1, n_shade: [0.50, 0.52, 0.62], n_rim: [0.12, 0.20, 0.42, 2.0], n_from: [0.9, 0.35, 0.2] }
});

// ---------------------------------------------------------------- 108.6 first light again
// the ribbon of the creek, far down the valley, where it turns towards the sun: sparks on water, coming and going
N.ribbon = function (pts, seed) {   // pts = [[metres ahead of the lens, metres to the right, half width], ...] along the line to the sun
  var ex = 40, ez = -35.6, dx = Math.sin(1.02), dz = Math.cos(1.02), c = K.keys(pts.map(function (p, i) { return [i].concat(p); })), P = [], U = [], n = (pts.length - 1) * 14, row = function (i) { var a = c(i / 14), b = c(Math.min(pts.length - 1, i / 14 + 0.05)), z = c(Math.max(0, i / 14 - 0.05)), tx = b[0] - z[0], ty = b[1] - z[1], L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L;
    return [-1, 1].map(function (S) { var d = a[0] + S * a[2] * ty, l = a[1] - S * a[2] * tx, x = ex + dx * d - dz * l, zz = ez + dz * d + dx * l; return [x, 0, zz, S, d, l]; }).map(function (q, k, A) { q[1] = Math.max(W.terrain(A[0][0], A[0][2]), W.terrain(A[1][0], A[1][2])) + 0.25; return q; }); };
  for (var i = 0; i < n; i++) { var A = row(i), B = row(i + 1); [A[0], A[1], B[0], B[0], A[1], B[1]].forEach(function (v) { P.push(v[0], v[1], v[2]); U.push(v[3], v[4], v[5]); }); }
  var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(U, 3));
  var m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { time: { get value() { return time; } }, up: { get value() { return N.sunup || 0; } } }, vertexShader: 'attribute vec3 aU; varying vec3 vU; void main(){ vU = aU; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: FILM.NOISE + '\nuniform float time; uniform float up; varying vec3 vU; void main(){ if (abs(vU.x) > 0.80 + 0.4 * (fNoise(vU.yz * 0.35) - 0.5)) discard; float road = exp(-pow(abs(vU.z) / (3.0 + vU.y * 0.10), 2.0)); vec3 c = mix(vec3(0.62, 0.44, 0.36), vec3(1.0, 0.78, 0.48), road * (0.35 + 0.65 * up)); float s = 0.0; for (int k = 0; k < 2; k++) { vec2 q = vec2(vU.y * 0.55, vU.z * 1.5) * (k == 0 ? 1.0 : 1.9) + float(k) * 9.0, id = floor(q), f = fract(q) - 0.5; float h = fHash(id), tw = max(0.0, sin(time * (1.3 + 2.0 * h) + h * 60.0)); s += step(0.45, h) * tw * tw * (1.0 - smoothstep(0.10, 0.5, length(f))); } c = mix(c, vec3(1.0, 0.97, 0.86), clamp(s * (0.35 + road) * (0.3 + 0.7 * up), 0.0, 1.0)); gl_FragColor = vec4(c, 0.25); }' }));
  m.frustumCulled = false; scene.add(m); K.props.push(m); return m;
};
// the teal, each one led by hand: eleven birds in a loose V, always in the same place at the same moment
N.flock = function () {
  life.flyOver([[0, -80, 0], [1, -80, 0]], 0.001); var B = []; life.group.traverse(function (g) { if (g.name === 'TealFlying') B.push(g); }); var R = K.seeded(5), paints = {};
  B.forEach(function (g, i) { g.traverse(function (m) { if (!m.isMesh) return; var was = m.material; if (!paints[was.uuid]) { var q = paints[was.uuid] = was.clone(); q.onBeforeCompile = was.onBeforeCompile; q.customProgramCacheKey = was.customProgramCacheKey; q.opacity = 0.875; } m.material = paints[was.uuid]; N.undo.push(function () { m.material = was; }); });
    g.userData.row = Math.ceil(i / 2); g.userData.side = i ? (i % 2 ? -1 : 1) : 0; g.userData.j = [R() - 0.5, R() - 0.5, R() - 0.5, R() * 6.283]; var sc = g.scale.x; g.scale.setScalar(2.0); N.undo.push(function () { g.visible = false; g.scale.setScalar(sc); }); });
  // [s, metres ahead of the lens, to the right, above it]
  N.B = B; N.path = K.keys([[2.6, -26, 1.0, 5.6], [3.8, -7, 2.6, 4.9], [4.8, 9, 4.4, 4.7], [6.1, 24, 6.0, 5.0], [7.5, 39, 4.6, 6.0], [8.9, 52, 0.4, 8.9], [10.2, 63, -5.6, 12.0], [11.6, 74, -12.5, 15.6]]);
};
N.fly = function (s) {
  var dx = Math.sin(1.02), dz = Math.cos(1.02), at = function (t) { var a = N.path(t); return [40.4 + dx * a[0] - dz * a[1], 10.6 + a[2], -35.3 + dz * a[0] + dx * a[1]]; };
  N.B.forEach(function (g) { var u = g.userData, lag = u.row * 0.135 + 0.03 * u.j[0], t = s - lag; g.visible = t > 2.7; if (!g.visible) return; var p = at(t), q = at(t + 0.08), o = at(t - 0.08), vx = q[0] - o[0], vy = q[1] - o[1], vz = q[2] - o[2], L = Math.hypot(vx, vz) || 1, yaw = Math.atan2(vx, vz), e = at(t + 0.5), e0 = at(t + 0.34), yaw2 = Math.atan2(e[0] - e0[0], e[2] - e0[2]), turn = Math.atan2(Math.sin(yaw2 - yaw), Math.cos(yaw2 - yaw));
    var w = u.side * u.row * (1.95 + 0.16 * u.j[1]) + 0.22 * Math.sin(s * 0.7 + u.j[3]); g.position.set(p[0] + vz / L * w, p[1] + u.row * 0.66 + 0.6 * u.j[2] + 0.12 * Math.sin(s * 1.3 + u.j[3]), p[2] - vx / L * w);
    g.rotation.set(-Math.atan2(vy, L) * 0.8, yaw, K.cl(-turn * 1.6, -0.6, 0.6), 'YXZ'); var ease = 0.42 + 0.58 * (1 - K.ss(8.6, 9.9, s)), f = Math.sin(s * 14 + u.j[3]), f2 = Math.sin(s * 14 + u.j[3] - 0.9);
    g.children.forEach(function (c) { if (!c.outer) return; c.rotation.z = c.side * (0.16 + f * 0.62 * ease); c.outer.rotation.z = c.side * f2 * 0.45 * ease; }); });
};
K.shot('teal', 108.6, 118.6, {
  hour: function (s, u) { return 5.96 + 0.25 * u; }, at: [60, -11], near: 47, leaves: false, wl: K.creek(60)[3], wlOf: 'main', grass: [[43.6, -35.2, 4.2, 7000, 0.15]],
  king: function (s) { return { x: 44.9, z: -31.2, yaw: 1.0, act: s > 4.75 ? 'wave' : 'idle', rate: s > 4.75 ? 0.72 : 1, fade: 0.6, look: [0.42 * K.ss(6.8, 9.6, s), -0.22 * K.ss(3.6, 5.2, s)] }; }, tgt: [44, 10.4, -30.6],
  setup: function () { N.carve(/^Batch_(wood|post)/, function (x, y, z) { return x > 39.5 && x < 48.8 && z > -30.2 && z < -28.2 && y > 8.6; }); N.carve(/^Batch_/, function (x, y, z) { return Math.hypot(x - 47.4, z + 35.5) < 1.9 && y > 8; }); N.carve(/^Batch_(sign|signK|post)/, function (x, y, z) { return Math.hypot(x - 70, z + 3) < 2.5 || Math.hypot(x - 75, z - 15) < 2.5; });
    world.group.traverse(function (m) { if (!m.isInstancedMesh || !/^Inst_(stem|mush)$/.test(m.name)) return; var M = new THREE.Matrix4(), v = new V3(); for (var i = 0; i < m.count; i++) { m.getMatrixAt(i, M); v.setFromMatrixPosition(M).applyMatrix4(m.matrixWorld); if (Math.hypot(v.x - 47, v.z + 36) > 4) continue; (function (i, was) { N.undo.push(function () { m.setMatrixAt(i, was); m.instanceMatrix.needsUpdate = true; }); })(i, M.clone()); M.elements[13] = -90; m.setMatrixAt(i, M); m.instanceMatrix.needsUpdate = true; } });
    N.ribbon([[88, 1, 2.6], [101, -13, 3.4], [117, -4, 4.2], [136, 9, 5.2], [160, -5, 6.4], [192, -20, 8], [235, 2, 10]], 3); N.flock(); },
  after: function (s, dt, u) { N.sunup = K.ss(0.15, 0.8, u); N.fly(s); },
  cam: function (s, u) { var g = K.glide(u, 0.4); return { eye: [40.9 - 0.9 * g, 10.25 + 0.75 * g, -34.9 - 0.7 * g], at: [45.6 - 0.1 * g, 10.85 + 0.05 * g, -31.7 - 0.7 * g], fov: 39 }; },
  look: function (s, u) { return { sun: [1.02, 0.045 + 0.085 * u], clouds: 0.42, stars: 0, rays: 0.32, n_clear: 0.97, n_shade: [0.36, 0.30, 0.30], n_rim: [2.7, 1.3, 0.46, 1.7], n_from: [Math.sin(1.32), 0.75, Math.cos(1.32)], mist: [0.29, 0.3, 1.4, 0.76], fog: [0.0095, 16, 0.9, 0], bloom: 0.8 }; }
});
