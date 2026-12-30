/* THE FILM PAINTER for "What the Water Brings". Loaded before the game (see studio.js).
   The game paints its valley as pixel art from straight above-and-aside, with a lens that has no perspective. A film wants a real lens.
   This paints the same valley, the same colours and the same ink outlines, but with perspective, a sky with a sun, a moon, stars and far
   ridges, air that thickens with distance, mist that lies on the water, light through leaves, water that mirrors, bloom, and focus.

     FILM.painter   takes the place of the game's own pixel painter (same doors, so the game does not notice)
     FILM.ramp      wraps the game's three-tone paints: soft edges instead of dots, bark, strata, blades and leaf veins, light through leaves
     FILM.leaves / needles   real leaves on every canopy and bush
     FILM.look      everything a shot may set (see the bottom of kit.js) */
window.FILM = (function () {
  'use strict';
  var F = { ss: window.FILM_SS || 1.5, look: {}, leafK: 1 };
  var NOISE = [
    'float fHash(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }',
    'float fNoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(fHash(i), fHash(i + vec2(1.0, 0.0)), f.x), mix(fHash(i + vec2(0.0, 1.0)), fHash(i + vec2(1.0, 1.0)), f.x), f.y); }',
    'float fFbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * fNoise(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; a *= 0.5; } return s; }'
  ].join('\n');
  // the sky, as light coming from a direction: shared by the picture and by the water that mirrors it
  var SKY = [
    'uniform vec3 fTop; uniform vec3 fHor; uniform vec3 fSunD; uniform vec3 fSunC; uniform vec4 fSky; uniform vec3 fMoonD; uniform vec4 fRidge;',
    // fSky: x clouds 0..1, y stars 0..1, z time, w daylight; fRidge: rgb colour, a how much
    'vec3 skyLight(vec3 d, float sharp){',
    '  float e = max(d.y, 0.0); vec3 c = mix(fHor, fTop, pow(clamp(e * 1.55, 0.0, 1.0), 0.62));',
    '  float sd = max(dot(d, fSunD), 0.0), low = exp(-e * 5.0);',
    '  c += fSunC * (pow(sd, 6.0) * 0.16 * (0.35 + low) + pow(sd, 40.0) * 0.28 + pow(sd, 400.0) * 0.5);',
    '  if (fSky.y > 0.0) { vec2 g = vec2(atan(d.x, d.z) * 60.0, asin(clamp(d.y, -1.0, 1.0)) * 60.0 + 7.0);',
    '    vec3 mw = normalize(vec3(0.45, 0.42, -0.79)); float band = exp(-pow(dot(d, mw) * 3.2, 2.0)), dust = fFbm(d.xz * 5.0 + d.y * 3.0);',
    '    c += fSky.y * vec3(0.55, 0.6, 0.85) * band * smoothstep(0.25, 0.8, dust) * 0.17 * smoothstep(0.02, 0.25, d.y);',
    '    if (sharp > 0.5) for (int k = 0; k < 2; k++) { vec2 q = g * (k == 0 ? 1.0 : 2.1) + float(k) * 17.0, id = floor(q), f = fract(q) - 0.5; float h = fHash(id + 3.7); vec2 o = vec2(fHash(id + 9.1), fHash(id + 5.3)) * 0.6 - 0.3;',
    '      float on = step(1.0 - (k == 0 ? 0.11 : 0.16) * (1.0 + 2.2 * band), h), r = length((f - o) * vec2(max(0.25, sqrt(1.0 - d.y * d.y)), 1.0)), m = pow(fHash(id + 1.9), 5.0);',
    '      float tw = 0.8 + 0.2 * sin(fSky.z * (1.0 + 3.0 * h) + h * 90.0); c += fSky.y * on * tw * mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.88, 0.7), fHash(id + 2.2)) * exp(-r * r * (k == 0 ? 190.0 : 120.0)) * (0.35 + 2.6 * m) * smoothstep(0.0, 0.12, d.y); } }',
    '  if (fSky.x > 0.0 && d.y > 0.005) { vec2 p = d.xz / (d.y + 0.16) * 1.05 + fSky.z * vec2(0.006, 0.002); float n = fFbm(p * 1.3), n2 = fFbm(p * 1.3 + fSunD.xz * 0.13 + 0.02);',
    '    float cv = smoothstep(1.0 - fSky.x, 1.0 - fSky.x + 0.24, n + 0.08), li = clamp(0.5 + (n - n2) * 5.0, 0.0, 1.0);',
    '    vec3 dark = mix(fTop, fHor, 0.55) * 0.82, lit = mix(fHor, vec3(1.0), 0.35) * (0.25 + 0.75 * fSky.w) + fSunC * (0.10 + 0.35 * pow(sd, 5.0)); c = mix(c, mix(dark, lit, li), cv * smoothstep(0.0, 0.16, d.y) * 0.9); }',
    '  return c; }',
    'vec3 skyBodies(vec3 d){ vec3 c = vec3(0.0); float s = dot(d, fSunD); c += fSunC * smoothstep(0.99935, 0.99955, s) * 5.0;',
    '  float m = dot(d, fMoonD); if (m > 0.99) { float disc = smoothstep(0.99972, 0.9998, m); vec3 r = normalize(cross(vec3(0.0, 1.0, 0.0), fMoonD)), u = cross(fMoonD, r); vec2 q = vec2(dot(d, r), dot(d, u)) * 52.0; float sea = smoothstep(0.35, 0.7, fFbm(q * 1.6 + 4.0)); c += fSky.y * (disc * vec3(1.35, 1.32, 1.2) * (1.0 - 0.32 * sea) + vec3(0.5, 0.58, 0.8) * pow(max(m, 0.0), 900.0) * 0.28); }',
    '  return c; }',
    // three ridges of far hills, each paler than the one in front
    'vec4 ridges(vec3 d){ float a = atan(d.x, d.z); vec4 o = vec4(mix(fRidge.rgb, fHor, 0.6), 0.0); for (int i = 0; i < 3; i++) { float k = float(i), h = 0.085 - 0.022 * (2.0 - k) + 0.05 * (fNoise(vec2(a * (3.0 + k * 1.7) + k * 11.0, k)) - 0.35) + 0.012 * fNoise(vec2(a * (26.0 + 14.0 * k), k + 3.0)) + 0.004 * fNoise(vec2(a * 160.0, k)); float w = 0.0016; float m = 1.0 - smoothstep(h - w, h + w, d.y); vec3 c = mix(fRidge.rgb, fHor, 0.34 + 0.2 * k); o = vec4(mix(c, o.rgb, o.a), max(o.a, m)); } return o; }'
  ].join('\n');
  F.NOISE = NOISE;

  // ================================================================ the paints
  var BARK = { trunk: 1, syc: 1, char: 1, knee: 1 }, ROCK = { lime: 1, limeD: 1, limeBed: 1, rock: 1, shale: 1, concrete: 1 }, WOOD = { board: 1, wood: 1, tie: 1, post: 1 }, BLADE = { grass: 1, grassL: 1, grassD: 1, reed: 1, fern: 1, maiden: 1 };
  F.ramp = function (orig, T) {
    var FX = T.FX, THREE = window.THREE;
    FX.fSunD = { value: new THREE.Vector3(0, 1, 0) }; FX.fSunC = { value: new THREE.Vector3(1, 1, 1) }; FX.fTop = { value: new THREE.Vector3(0.4, 0.6, 0.8) }; FX.fHor = { value: new THREE.Vector3(0.8, 0.9, 1) };
    FX.fSky = { value: new THREE.Vector4(0.4, 0, 0, 1) }; FX.fMoonD = { value: new THREE.Vector3(0, 1, 0) }; FX.fRidge = { value: new THREE.Vector4(0.2, 0.3, 0.3, 1) };
    FX.fWat = { value: new THREE.Vector4(1, 1, 1, 0) };   // water: x mirror, y glitter, z waves, w 0
    FX.fLeaf = { value: 1 };                               // how much the sun shines through leaves
    F.FX = FX;
    return function (dark, mid, light, o) {
      o = o || {}; var m = orig(dark, mid, light, o), base = m.onBeforeCompile, k = o.kind || '', leafy = o.leafy > 0;
      var kind = o.water ? 'water' : o.ground ? 'ground' : BARK[k] ? 'bark' : ROCK[k] ? 'rock' : WOOD[k] ? 'wood' : BLADE[k] ? 'blade' : leafy ? 'leaf' : 'plain';
      m.onBeforeCompile = function (sh) {
        base(sh);
        var f = sh.fragmentShader, head = NOISE + '\nfloat fTone(float x, float t, float w){ return smoothstep(t - w, t + w, x); }\n' + (kind === 'water' ? 'uniform vec4 fWat;\n' + SKY + '\n' : 'uniform vec3 fSunD; uniform vec3 fSunC; uniform float fLeaf; uniform vec4 fSky;\n');
        // no dots: the tones meet in a soft, slightly ragged edge
        f = f.replace(/float dth = [^\n]*\n/, function () {
          var d = 'float dth = 0.0, fw = 0.035, px1 = length(fwidth(vWPos)) , fine = 1.0 - smoothstep(0.006, 0.05, px1); vec3 fMul = vec3(1.0);\n';
          if (kind === 'bark') d += '{ vec3 q = vWPos; float a = (q.x + q.z) * 21.0; float r = fNoise(vec2(a + 2.0 * fNoise(vec2(a * 0.2, q.y * 1.3)), q.y * 3.2)); float r2 = fNoise(vec2(a * 2.6, q.y * 9.0)); Lf += ((r - 0.5) * 0.5 + (r2 - 0.5) * 0.28) * mix(0.35, 1.0, fine); fMul *= 0.9 + 0.2 * r2; }\n';
          if (kind === 'wood') d += '{ vec3 q = vWPos; float r = fNoise(vec2((q.x + q.z) * 6.0 + q.y * 38.0, (q.x - q.z) * 1.2)); Lf += (r - 0.5) * 0.28 * fine; fMul *= 0.95 + 0.1 * r; }\n';
          if (kind === 'rock') d += '{ vec3 q = vWPos; float s = fNoise(vec2(q.y * 16.0 + 1.5 * fNoise(q.xz * 1.4), (q.x + q.z) * 0.7)), g = fFbm(vec2(q.x + q.y * 0.7, q.z - q.y * 0.6) * 5.0); Lf += (s - 0.5) * 0.22 + (g - 0.5) * 0.5; fMul *= 0.92 + 0.16 * fNoise(vec2(q.x - q.z, q.y + q.z) * 34.0) * fine; }\n';
          if (kind === 'leaf') d += '{ float g = fNoise(vWPos.xz * 1.1 + vWPos.y), card = 0.0, one = 0.5;\n#ifndef FLAT_SHADED\n card = 1.0 - smoothstep(0.00002, 0.0004, length(fwidth(vNormal))); one = fHash(floor(vNormal.xy * 611.0) + floor(vNormal.z * 97.0));\n#endif\n vec2 lq = vec2(vWPos.x + vWPos.z * 0.6, vWPos.y * 1.3 - vWPos.z * 0.5) * 8.5; float dab = fNoise(lq) * 0.6 + fNoise(lq * 2.3 + 4.0) * 0.4;\n fMul *= 0.88 + 0.2 * g; fMul *= mix(0.74 + 0.40 * smoothstep(0.35, 0.65, dab), 0.72 + 0.56 * one, card); Lf += mix((dab - 0.5) * 0.35, (one - 0.5) * 0.34, card); }\n';
          if (kind === 'blade') d += '{ fMul *= 0.88 + 0.26 * fNoise(vWPos.xz * 1.7); }\n';
          if (kind === 'ground') d += '{ vec2 q = vWPos.xz; float g = fFbm(q * 2.2), b = fNoise(vec2(q.x * 46.0 + 5.0 * g, q.y * 17.0)) * 0.6 + fNoise(q * 71.0) * 0.4; Lf += (g - 0.5) * 0.34 + (b - 0.5) * 0.30 * fine; fMul *= 0.93 + 0.14 * fNoise(q * 0.8 + 3.0); }\n';
          return d;
        });
        f = f.replace('vec3 tone = (Lf + dth) < tD ? gd : ( (Lf + dth) < tL ? gm : gl );', 'vec3 tone = mix(mix(gd, gm, fTone(Lf, tD, fw * 1.6)), gl, fTone(Lf, tL, fw * 1.6)) * fMul;');
        f = f.replace('vec3 tone = (Lf + dth) < tD ? cD : ( (Lf + dth) < tL ? cM : cL );', 'vec3 tone = mix(mix(cD, cM, fTone(Lf, tD, fw)), cL, fTone(Lf, tL, fw)) * fMul;' +
          (kind === 'leaf' || kind === 'blade' ? ' { vec3 vd = normalize(vWPos - cameraPosition); float thr = pow(max(dot(vd, fSunD), 0.0), 3.0); tone += cL * fSunC * thr * fLeaf * (0.25 + 0.75 * smoothstep(tD - 0.25, tL, Lf)) * ' + (kind === 'leaf' ? '0.55' : '0.75') + ' * fSky.w; }' : ''));
        if (kind === 'water') {
          // the water: what is under it near by, what is over it far off (the flatter one looks, the more it mirrors); the current draws the mirror out
          // into streaks, wind ruffles it, and the sun lies on it in a road of sparks
          var i0 = f.indexOf('float sp = length(vFlow)'), i1 = f.indexOf('gl_FragColor = vec4( tone, diffuseColor.a );');
          if (i0 < 0 || i1 < 0) throw new Error('water paint not found');
          f = f.slice(0, i0) + [
            'float sp = length(vFlow) * (1.0 + 0.9 * uDay.y); vec2 wp = vWPos.xz, q = vUV; float tt = uTime;',
            'vec3 V = cameraPosition - vWPos; float vd = length(V); V /= vd; float det = 1.0 - smoothstep(0.02, 0.22, px1);',
            // two sheets of ripples sliding with the current, one of wind
            'vec2 qa = vec2(q.x * 1.15 - tt * sp * 0.9, q.y * 3.4), qb = vec2(q.x * 3.1 - tt * sp * 1.25, q.y * 7.0 + tt * 0.1), qc = wp * 2.3 + vec2(tt * 0.35, tt * 0.21), qd = wp * 9.0 - vec2(tt * 0.9, -tt * 0.6);',
            'float e = 0.06; vec2 n = vec2(fNoise(qa + vec2(e, 0.0)) - fNoise(qa - vec2(e, 0.0)), fNoise(qa + vec2(0.0, e)) - fNoise(qa - vec2(0.0, e))) * (0.35 + 1.6 * sp)',
            '  + vec2(fNoise(qb + vec2(e, 0.0)) - fNoise(qb - vec2(e, 0.0)), fNoise(qb + vec2(0.0, e)) - fNoise(qb - vec2(0.0, e))) * (0.18 + 1.5 * sp) * det',
            '  + vec2(fNoise(qc + vec2(e, 0.0)) - fNoise(qc - vec2(e, 0.0)), fNoise(qc + vec2(0.0, e)) - fNoise(qc - vec2(0.0, e))) * 0.35',
            '  + vec2(fNoise(qd + vec2(e, 0.0)) - fNoise(qd - vec2(e, 0.0)), fNoise(qd + vec2(0.0, e)) - fNoise(qd - vec2(0.0, e))) * 0.28 * det;',
            'n *= fWat.z; vec3 N = normalize(vec3(n.x, 1.0, n.y));',
            'float fr = 0.03 + 0.97 * pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0); fr = clamp(fr * 1.35 + 0.05, 0.0, 0.94);',
            'float dp = clamp(vDeep / 1.0, 0.0, 1.0), sun = smoothstep(tD - 0.12, tL, Lf);',
            'vec3 body = mix(cM, cD * 0.72, smoothstep(0.05, 0.85, dp)) * (0.62 + 0.42 * sun);',
            // light nets on the bottom in the shallows
            'float ca = 1.0 - abs(fNoise(wp * 3.0 + n * 1.5 + tt * 0.22) - fNoise(wp * 3.3 - n * 1.5 - tt * 0.19 + 7.0)) * 3.2; body += cL * smoothstep(0.72, 1.0, ca) * (1.0 - dp) * sun * 0.28 * uDay.x * det;',
            'vec3 R = reflect(-V, N); R.y = abs(R.y) + 0.004; vec3 rs = skyLight(normalize(R), 0.0);',
            'vec3 rc = rs * rs; if (uReflOn > 0.0) { vec2 rq = vRefl.xy / vRefl.w + n * vec2(0.05, 0.11) / (1.0 + vd * 0.03); vec4 t = texture2D(uRefl, clamp(rq, 0.002, 0.998)); vec3 tc = t.rgb; rc = mix(rc, tc, smoothstep(0.1, 0.4, t.a)); }',
            'rc *= mix(vec3(1.0), cM * 1.6 + 0.35, 0.35); vec3 tone = mix(body, rc, fr * fWat.x);',
            // the sun's road of sparks, and the moon's
            'vec3 H = normalize(V + fSunD); float gl1 = pow(max(dot(N, H), 0.0), 900.0) * 5.0 + pow(max(dot(N, H), 0.0), 90.0) * 0.35; tone += fSunC * gl1 * fWat.y * smoothstep(tD - 0.1, tD + 0.2, Lf + 0.25);',
            'vec3 Hm = normalize(V + fMoonD); tone += vec3(0.75, 0.85, 1.0) * fSky.y * (pow(max(dot(N, Hm), 0.0), 500.0) * 1.6 + pow(max(dot(N, Hm), 0.0), 60.0) * 0.12) * fWat.y;',
            // streaks on the running water, foam at the shore and where it runs fast
            'float st = fNoise(vec2(q.x * 0.42 - tt * sp * 0.6, q.y * 4.4)) * 0.62 + fNoise(vec2(q.x * 1.6 - tt * sp * 0.95, q.y * 11.0) + 7.3) * 0.38; tone = mix(tone, cL, smoothstep(0.70, 0.82, st) * clamp(sp * 1.1, 0.0, 0.65) * (0.35 + 0.65 * sun));',
            'float fo = vEdge + 0.24 * (fNoise(q * vec2(3.4, 6.6) + vec2(-tt * 0.6 * (0.25 + sp), 0.0)) - 0.5) + 0.10 * (fNoise(wp * 21.0) - 0.5) + 0.05 * sp; tone = mix(tone, cF * (0.55 + 0.45 * sun), smoothstep(0.86, 0.94, fo) * 0.8);',
            // over the last hand's breadth the water runs out to nothing on the bank
            ''
          ].join('\n') + f.slice(i1);
        }
        sh.fragmentShader = f.replace(/^/, '').replace('void main() {', head + 'void main() {');
      };
      var key = 'film-' + kind + '-' + !!o.sway + '-' + !!o.flat; m.customProgramCacheKey = function () { return key; };
      return m;
    };
  };

  // ================================================================ leaves
  function rng(s) { s = (Math.abs(Math.floor(s)) % 2147483647) >>> 0; return function () { s = (s + 0x6D2B79F5) >>> 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var SHAPE = { gold: [0.085, 0.062], pecan: [0.12, 0.034], elm: [0.082, 0.05], oak: [0.075, 0.045], oak2: [0.075, 0.045], cyp: [0.10, 0.022], cypR: [0.10, 0.022], bush: [0.065, 0.042] };
  function sheet(n, put, nrm) {
    var THREE = window.THREE, P = new Float32Array(n * 18), N = new Float32Array(n * 18), k = 0;
    for (var i = 0; i < n; i++) { var q = put(i), c = q.c, u = q.u, v = q.v, L = q.l, W = q.w, m = q.n;
      var a = [c[0] - u[0] * L, c[1] - u[1] * L, c[2] - u[2] * L], b = [c[0] + u[0] * L, c[1] + u[1] * L, c[2] + u[2] * L], l = [c[0] - v[0] * W, c[1] - v[1] * W, c[2] - v[2] * W], r = [c[0] + v[0] * W, c[1] + v[1] * W, c[2] + v[2] * W];
      [a, l, r, l, b, r].forEach(function (p) { P[k] = p[0]; P[k + 1] = p[1]; P[k + 2] = p[2]; N[k] = m[0]; N[k + 1] = m[1]; N[k + 2] = m[2]; k += 3; }); }
    var g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
  }
  // a leaf lying more or less along a surface with outward normal n, turned any way, tilted a good deal
  function lie(R, c, n, l, w) {
    var t = [R() - 0.5, R() - 0.5, R() - 0.5], d, L, m = [n[0] + t[0] * 1.5, n[1] + t[1] * 1.5 + 0.12, n[2] + t[2] * 1.5]; L = Math.hypot(m[0], m[1], m[2]) || 1; m = [m[0] / L, m[1] / L, m[2] / L];
    var a = R() * 6.283, h = Math.abs(m[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], x = [h[1] * m[2] - h[2] * m[1], h[2] * m[0] - h[0] * m[2], h[0] * m[1] - h[1] * m[0]]; L = Math.hypot(x[0], x[1], x[2]); x = [x[0] / L, x[1] / L, x[2] / L];
    var y = [m[1] * x[2] - m[2] * x[1], m[2] * x[0] - m[0] * x[2], m[0] * x[1] - m[1] * x[0]], ca = Math.cos(a), sa = Math.sin(a), u = [0, 1, 2].map(function (i) { return x[i] * ca + y[i] * sa; }), v = [0, 1, 2].map(function (i) { return -x[i] * sa + y[i] * ca; });
    return { c: c, u: u, v: v, n: [n[0] + t[0] * 1.15, n[1] + t[1] * 1.15, n[2] + t[2] * 1.15], l: l, w: w };
  }
  F.leaves = function (B, key, r, x, y, z, sy, bush) {
    var S = SHAPE[key] || [0.08, 0.05], n = Math.round((bush ? 1100 : 900) * r * r * F.leafK * (0.08 / S[0]) * (S[1] < 0.03 ? 1.5 : 1)), R = rng(x * 971 + z * 7919 + r * 1e4 + y * 37); if (n < 8) return;
    n = Math.min(n, 4200);
    B.add(key + '||c|L', sheet(n, function () {
      var a = R() * 6.283, h = R() * 1.86 - 0.86, q = Math.sqrt(Math.max(0, 1 - h * h)), d = [Math.cos(a) * q, h, Math.sin(a) * q], k = r * (0.965 + 0.15 * R() + 0.10 * Math.pow(R(), 4)), s = 0.75 + 0.6 * R();
      return lie(R, [x + d[0] * k, y + d[1] * k * sy, z + d[2] * k], d, S[0] * s, S[1] * s);
    }));
  };
  // the shadow of a canopy: full of small holes, because the sun finds its way through leaves
  var lace = null;
  F.lace = function (root) {
    var THREE = window.THREE; if (!lace) { lace = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); lace.onBeforeCompile = function (sh) {
      sh.vertexShader = 'varying vec3 vLW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vLW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = NOISE + '\nvarying vec3 vLW;\n' + sh.fragmentShader.replace('void main() {', 'void main() {\n vec2 q = vec2(vLW.x + vLW.y * 0.55, vLW.z - vLW.y * 0.4); if (fNoise(q * 4.6) * 0.55 + fNoise(q * 11.0 + 3.0) * 0.45 > 0.545) discard;'); }; lace.customProgramCacheKey = function () { return 'film-lace'; }; }
    root.traverse(function (m) { if (!m.isMesh || !/^Batch_/.test(m.name)) return; var k = m.name.slice(6).split('|'); if (k[3] === 'L') m.castShadow = false; else if (k[2] === 'c' && !m.customDepthMaterial) m.customDepthMaterial = lace; });
  };
  F.needles = function (B, x, y, z, R0, H) {
    var n = Math.round(1100 * R0 * H * F.leafK), R = rng(x * 877 + z * 6841 + y * 1301);
    B.add('cedar||c|L', sheet(n, function () {
      var u = Math.sqrt(R()), a = R() * 6.283, rr = R0 * u * (0.98 + 0.16 * R()), d = [Math.cos(a) * 0.86, 0.42, Math.sin(a) * 0.86], s = 0.7 + 0.7 * R();
      return lie(R, [x + Math.cos(a) * rr, y + H * (0.5 - u) - 0.03 * R(), z + Math.sin(a) * rr], d, 0.085 * s, 0.021 * s);
    }));
  };

  // ================================================================ the picture
  var VERT = 'void main(){ gl_Position = vec4(position.xy, 0.0, 1.0); }';
  var LIN = 'uniform vec2 zr; float lin(float d){ float n = d * 2.0 - 1.0; return 2.0 * zr.x * zr.y / (zr.y + zr.x - n * (zr.y - zr.x)); }\n';
  var COMPOSE = [
    'precision highp float; uniform highp sampler2D tColor; uniform highp sampler2D tDepth; uniform vec2 res; uniform vec2 tanH; uniform mat3 camR; uniform vec3 camP;',
    'uniform vec3 gradeD; uniform vec3 gradeL; uniform vec3 lift; uniform float sat; uniform vec4 lp[3]; uniform vec4 lc[3]; uniform float lsh[3];',
    'uniform vec4 ink; uniform vec4 fog; uniform vec4 mist; uniform vec3 fogC; uniform vec2 ao; uniform float flash; uniform float glowK;',
    LIN, NOISE, SKY,
    'vec3 vpos(vec2 uv, float z){ return vec3((uv * 2.0 - 1.0) * tanH * z, -z); }',
    'float iz(vec2 uv){ return 1.0 / lin(texture2D(tDepth, uv).r); }',
    'vec3 grade(vec3 c){ float L = dot(c, vec3(0.299, 0.587, 0.114)); c = max(vec3(0.0), mix(vec3(L), c, sat)); return c * mix(gradeD, gradeL, smoothstep(0.18, 0.72, L)) + lift; }',
    'vec3 toLin(vec3 c){ return pow(max(c, vec3(0.0)), vec3(2.2)); }',
    'void main(){',
    '  vec2 uv = gl_FragCoord.xy / res, t = 1.0 / res; float d0 = texture2D(tDepth, uv).r, z = lin(d0); vec3 vd = normalize(vec3((uv * 2.0 - 1.0) * tanH, -1.0)), wd = normalize(camR * vd);',
    '  bool sky = d0 >= 0.9999995; vec3 col; float outZ = z;',
    '  vec3 air = toLin(fogC) + toLin(fSunC) * pow(max(dot(wd, fSunD), 0.0), 7.0) * 0.45 * fSky.w;',
    '  if (sky) { vec3 s = toLin(skyLight(wd, 1.0)) + skyBodies(wd); vec4 rg = ridges(wd); if (fRidge.a > 0.0) s = mix(s, toLin(rg.rgb), rg.a * fRidge.a); col = s * (1.0 + flash * 2.2) + flash * vec3(0.05, 0.06, 0.09); outZ = 900.0; }',
    '  else {',
    '    vec4 src = texture2D(tColor, uv); float a = src.a; bool shine = a > 0.2 && a < 0.3, hero = a > 0.82 && a < 0.93, soft = a > 0.4 && a < 0.56;',
    '    vec3 P = vpos(uv, z), c = src.rgb;',
    // a surface's own slope is a straight line in 1/z, so what is left over is a rim; it belongs to the nearer shape
    '    vec2 o = t * ink.x; float w = 1.0 / z, wl = iz(uv - vec2(o.x, 0.0)), wr = iz(uv + vec2(o.x, 0.0)), wd2 = iz(uv - vec2(0.0, o.y)), wu = iz(uv + vec2(0.0, o.y));',
    '    float thr = ink.y + z * 0.012, tx = thr + 1.3 * min(abs(1.0 / wl - z), abs(1.0 / wr - z)), ty = thr + 1.3 * min(abs(1.0 / wd2 - z), abs(1.0 / wu - z));',
    // ground seen edge-on falls away on both sides of every crease; an outline jumps on one side only
    '    float rim = shine ? 0.0 : max(smoothstep(tx, tx * 1.9, (2.0 * w - wl - wr) * z * z), smoothstep(ty, ty * 1.9, (2.0 * w - wd2 - wu) * z * z)) * ink.z * (soft ? 0.28 : 1.0) * (hero ? 1.0 : 1.0 - smoothstep(ink.w * 0.35, ink.w, z));',
    // normal from depth, taking the flatter side each way
    '    vec3 Pl = vpos(uv - vec2(o.x, 0.0), 1.0 / wl), Pr = vpos(uv + vec2(o.x, 0.0), 1.0 / wr), Pd = vpos(uv - vec2(0.0, o.y), 1.0 / wd2), Pu = vpos(uv + vec2(0.0, o.y), 1.0 / wu);',
    '    vec3 dx = abs(Pr.z - P.z) < abs(P.z - Pl.z) ? Pr - P : P - Pl, dy = abs(Pu.z - P.z) < abs(P.z - Pd.z) ? Pu - P : P - Pd, N = normalize(cross(dx, dy)); if (dot(N, P) > 0.0) N = -N;',
    '    float occ = 0.0; if (ao.x > 0.0 && !shine && z < 60.0) { float rot = fHash(gl_FragCoord.xy) * 6.283, rp = ao.y / z / tanH.y * 0.5; for (int i = 0; i < 10; i++) { float fi = float(i), an = fi * 2.39996 + rot; vec2 q = vec2(cos(an) * res.y / res.x, sin(an)) * rp * sqrt((fi + 0.5) / 10.0); vec3 D = vpos(uv + q, lin(texture2D(tDepth, uv + q).r)) - P; float l = length(D); occ += max(0.0, dot(N, D) / (l + 0.02) - 0.12) * (1.0 - smoothstep(ao.y * 0.8, ao.y * 1.6, l)); } occ = clamp(occ / 10.0 * 2.6, 0.0, 1.0) * ao.x * (hero ? 0.35 : 1.0); }',
    '    c *= 1.0 - 0.55 * occ * vec3(1.0, 0.94, 0.86);',
    '    vec3 g = shine ? c * glowK : grade(c);',
    '    if (!shine) g = mix(g, grade(c * 0.34 + vec3(0.010, 0.012, 0.022)), rim * (hero ? 0.92 : 0.72));',
    '    g = toLin(g); vec3 bl = toLin(c);',
    '    if (!shine) for (int i = 0; i < 3; i++) { if (lc[i].a <= 0.0) continue; vec3 L = lp[i].xyz - P; float dl = length(L); if (dl > lp[i].w) continue; float at = 1.0 - dl / lp[i].w; at *= at; float lam = clamp(dot(N, L / max(dl, 1e-3)), 0.0, 1.0) * 0.75 + 0.25, sh = 1.0;',
    '      if (lsh[i] > 0.5 && dl > 0.3) { for (int s = 1; s < 14; s++) { vec3 S = P + N * 0.03 + L * (float(s) / 14.0); vec2 u2 = S.xy / (-S.z * tanH) * 0.5 + 0.5; float zs = lin(texture2D(tDepth, u2).r), dz = -S.z - zs; if (dz > 0.05 && dz < 0.6) { sh = 0.2; break; } } }',
    '      g += bl * toLin(lc[i].rgb) * at * lam * sh * lc[i].a * 2.4 * (1.0 - 0.6 * rim); }',
    '    g *= 1.0 + flash * 3.0;',
    '    if (shine) g *= 2.4;',
    // the air between
    '    vec3 W = camP + wd * (z / -vd.z); float dist = z / -vd.z, fa = 1.0 - exp(-max(0.0, dist - fog.y) * fog.x); fa = min(fa, fog.z);',
    '    col = mix(g, air, fa);',
    '    outZ = z; }',
    // mist lying on the water: how much of it the eye looks through, and drifting banks of it
    '  if (mist.x > 0.0) { float dist = sky ? 220.0 : z / -vd.z, y0 = camP.y - mist.y, k = 1.0 / mist.z, dy = wd.y; float e0 = exp(-max(y0, 0.0) * k), am = abs(dy) < 1e-3 ? dist * e0 : e0 * (1.0 - exp(-clamp(dist * dy * k, -8.0, 40.0))) / (dy * k); vec3 W = camP + wd * min(dist, 60.0); vec2 mq = W.xz * 0.16 + fSky.z * vec2(0.05, 0.02);',
    '    float n = 0.35 + 1.1 * fFbm(mq); float m = 1.0 - exp(-max(0.0, am) * mist.x * n); col = mix(col, air * 1.06, min(m, mist.w)); }',
    '  gl_FragColor = vec4(min(col, vec3(24.0)), outZ);',
    '}'].join('\n');
  var DOWN = 'precision highp float; uniform highp sampler2D t0; uniform vec2 px; uniform vec2 res; uniform float thr; void main(){ vec2 uv = gl_FragCoord.xy / res; vec4 s = vec4(0.0); for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) s += min(texture2D(t0, uv + (vec2(float(x), float(y)) * 2.0 - 1.0) * px), vec4(14.0, 14.0, 14.0, 900.0)); s *= 0.25; if (thr > 0.0) { float l = max(s.r, max(s.g, s.b)); s.rgb *= max(0.0, l - thr) / max(l, 1e-4); } gl_FragColor = s; }';
  var BLUR = 'precision highp float; uniform highp sampler2D t0; uniform vec2 dir; uniform vec2 res; void main(){ vec2 uv = gl_FragCoord.xy / res; vec3 s = texture2D(t0, uv).rgb * 0.1964; s += (texture2D(t0, uv + dir * 1.4118).rgb + texture2D(t0, uv - dir * 1.4118).rgb) * 0.2969; s += (texture2D(t0, uv + dir * 3.2941).rgb + texture2D(t0, uv - dir * 3.2941).rgb) * 0.0945; s += (texture2D(t0, uv + dir * 5.1765).rgb + texture2D(t0, uv - dir * 5.1765).rgb) * 0.0104; gl_FragColor = vec4(s, 1.0); }';
  // light shafts: from each point walk towards the sun, and add up the open sky on the way
  var RAYS = 'precision highp float; uniform highp sampler2D t0; uniform vec2 res; uniform vec3 sun; uniform float asp; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } void main(){ vec2 uv = gl_FragCoord.xy / res, d = (sun.xy - uv) * 0.9 / 40.0, p = uv + d * h(gl_FragCoord.xy); float s = 0.0, w = 1.0; for (int i = 0; i < 40; i++) { vec2 q = clamp(p, 0.0, 1.0); float open = step(500.0, texture2D(t0, q).a), r = length((q - sun.xy) * vec2(asp, 1.0)); s += open * w * exp(-r * r * 7.0); w *= 0.965; p += d; } gl_FragColor = vec4(vec3(s / 22.0 * sun.z), 1.0); }';
  var FINAL = [
    'precision highp float; uniform highp sampler2D t0; uniform sampler2D b1; uniform sampler2D b2; uniform sampler2D b3; uniform sampler2D tr; uniform vec2 res; uniform vec2 px; uniform vec4 dof; uniform vec4 fin; uniform vec3 rayC; uniform float time; uniform vec4 fade; uniform vec2 asp;',
    'float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }',
    // dof: x focus distance (m), y strength (pixels of blur for something very far off), z most blur (pixels), w kept sharp round the focus (m)
    'float coc(float z){ float d = abs(z - dof.x); d = max(0.0, d - dof.w); return min(dof.z, dof.y * d / max(z, 0.05)); }',
    'vec3 curve(vec3 x){ x *= fin.x; vec3 a = x * (2.51 * x + 0.03), b = x * (2.43 * x + 0.59) + 0.14; vec3 f = clamp(a / b, 0.0, 1.0); return f; }',
    'void main(){ vec2 uv = gl_FragCoord.xy / res; vec4 c0 = vec4(0.0); for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) c0 += texture2D(t0, uv + (vec2(float(x), float(y)) - 0.5) * px * fin.w); c0 *= 0.25; vec3 c = c0.rgb;',
    '  if (dof.y > 0.0) { float z0 = texture2D(t0, uv).a, r0 = coc(z0); float rot = h(gl_FragCoord.xy) * 6.283; vec3 s = c; float w = 1.0; float R = dof.z; if (R > 0.5) for (int i = 0; i < 80; i++) { float fi = (float(i) + 0.5) / 80.0, a = float(i) * 2.39996 + rot, r = sqrt(fi) * R; vec2 q = uv + vec2(cos(a), sin(a)) * r / res; vec4 v = texture2D(t0, q); float rc = coc(v.a); if (v.a > z0 + 0.1) rc = min(rc, r0 * 1.4 + 0.3); float k = smoothstep(r - 1.2, r + 0.6, rc); k *= 1.0 + min(3.0, dot(v.rgb, vec3(0.6))) ; s += v.rgb * k; w += k; } c = s / w; }',
    '  c += (texture2D(b1, uv).rgb * 0.35 + texture2D(b2, uv).rgb * 0.4 + texture2D(b3, uv).rgb * 0.5) * fin.y; c += rayC * texture2D(tr, uv).r;',
    '  vec2 v = (uv - 0.5) * vec2(1.0, 0.86); c *= 1.0 - fin.z * smoothstep(0.18, 0.78, length(v) * 1.35);',
    '  c = curve(c); c = pow(c, vec3(1.0 / 2.2)); float L = dot(c, vec3(0.3, 0.59, 0.11)); c = mix(vec3(L), c, 1.12); c = mix(fade.rgb, c, fade.a); c += (h(gl_FragCoord.xy + fract(time * 7.13) * 911.0) - 0.5) * 0.012; gl_FragColor = vec4(c, 1.0); }'].join('\n');

  F.painter = function (renderer, o) {
    var THREE = window.THREE; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    var v2 = function (x, y) { return { value: new THREE.Vector2(x, y) }; }, v3 = function (x, y, z) { return { value: new THREE.Vector3(x, y, z) }; }, v4 = function (x, y, z, w) { return { value: new THREE.Vector4(x, y, z, w) }; };
    var X = F.FX, U = {
      tColor: { value: null }, tDepth: { value: null }, res: v2(1, 1), tanH: v2(1, 1), camR: { value: new THREE.Matrix3() }, camP: v3(0, 0, 0), zr: v2(0.1, 400),
      gradeD: v3(1, 1, 1), gradeL: v3(1, 1, 1), lift: v3(0, 0, 0), sat: { value: 1 }, lp: { value: [v4().value, v4().value, v4().value] }, lc: { value: [v4(0, 0, 0, 0).value, v4(0, 0, 0, 0).value, v4(0, 0, 0, 0).value] }, lsh: { value: [0, 0, 0] },
      ink: v4(1.2, 0.05, 1, 60), fog: v4(0.008, 6, 0.9, 0), mist: v4(0, 0, 0.5, 0.8), fogC: v3(0.8, 0.9, 1), ao: v2(1, 0.35), flash: { value: 0 }, glowK: { value: 1 },
      fTop: X.fTop, fHor: X.fHor, fSunD: X.fSunD, fSunC: X.fSunC, fSky: X.fSky, fMoonD: X.fMoonD, fRidge: X.fRidge
    };
    var mk = function (frag, u) { return new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: frag, depthTest: false, depthWrite: false }); };
    var mC = mk(COMPOSE, U), mD = mk(DOWN, { t0: { value: null }, px: v2(0, 0), res: v2(1, 1), thr: { value: 0 } }), mB = mk(BLUR, { t0: { value: null }, dir: v2(0, 0), res: v2(1, 1) }), mR = mk(RAYS, { t0: { value: null }, res: v2(1, 1), sun: v3(0, 0, 0), asp: { value: 1 } }),
      mF = mk(FINAL, { t0: { value: null }, b1: { value: null }, b2: { value: null }, b3: { value: null }, tr: { value: null }, res: v2(1, 1), px: v2(0, 0), dof: v4(5, 0, 0, 0), fin: v4(1, 1, 0.3, 1), rayC: v3(0, 0, 0), time: { value: 0 }, fade: v4(0, 0, 0, 1), asp: v2(1, 1) });
    var post = new THREE.Scene(), pc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mC); quad.frustumCulled = false; post.add(quad);
    var px = { k: 1, w: 0, h: 0, uniforms: U, final: mF.uniforms }, rt = null, rc, q1, B = [];
    var half = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat, type: THREE.HalfFloatType, depthBuffer: false };
    px.setSize = function (cw, ch) {
      px.w = cw; px.h = ch; if (rt) { rt.dispose(); rc.dispose(); q1.dispose(); B.forEach(function (b) { b[0].dispose(); b[1].dispose(); }); }
      var w = Math.round(cw * F.ss), h = Math.round(ch * F.ss);
      rt = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, format: THREE.RGBAFormat }); rt.texture.encoding = THREE.sRGBEncoding; rt.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
      rc = new THREE.WebGLRenderTarget(w, h, half); q1 = new THREE.WebGLRenderTarget(cw >> 2, ch >> 2, half); B = [4, 8, 16].map(function (k) { return [0, 1].map(function () { return new THREE.WebGLRenderTarget(Math.ceil(cw / k), Math.ceil(ch / k), half); }); });
      U.tColor.value = rt.texture; U.tDepth.value = rt.depthTexture; U.res.value.set(w, h);
    };
    px.setThick = px.setGlow = px.setGrade = function () {};
    px.setGrade2 = function (d, l, lift) { U.gradeD.value.set(d[0], d[1], d[2]); U.gradeL.value.set(l[0], l[1], l[2]); if (lift) U.lift.value.set(lift[0], lift[1], lift[2]); };
    px.setFX = function (f) { if (f.sat != null) U.sat.value = f.sat; };
    var lights = [], _l = new THREE.Vector3(); px.setLights = function (l) { lights = l || []; }; px.lights = function () { return lights; };
    function pass(m, to) { if (F.clock) F.clock(m === mC ? 'compose' : m === mF ? 'final' : m === mR ? 'rays' : 'bloom'); quad.material = m; renderer.setRenderTarget(to); renderer.render(post, pc); }
    px.render = function (scene, cam) {
      if (!cam.isPerspectiveCamera) return;   // the game's own calls while a shot is set up
      var L = F.look, bg = scene.background; scene.background = null; cam.updateMatrixWorld(); U.zr.value.set(cam.near, cam.far); var th = Math.tan(cam.fov * Math.PI / 360); U.tanH.value.set(th * cam.aspect, th); U.camR.value.setFromMatrix4(cam.matrixWorld); U.camP.value.setFromMatrixPosition(cam.matrixWorld);
      for (var i = 0; i < 3; i++) { var q = lights[i]; if (!q || !(q.a > 0)) { U.lc.value[i].w = 0; continue; } _l.set(q.x, q.y, q.z).applyMatrix4(cam.matrixWorldInverse); U.lp.value[i].set(_l.x, _l.y, _l.z, q.r); U.lc.value[i].set(q.c[0], q.c[1], q.c[2], q.a); U.lsh.value[i] = q.shadow ? 1 : 0; }
      var s4 = function (u, a) { u.value.set(a[0], a[1], a[2], a[3]); };
      s4(U.ink, [F.ss * (L.inkW || 0.8), 0.05, L.ink == null ? 1 : L.ink, L.inkFar || 70]); s4(U.fog, L.fog || [0.008, 6, 0.9, 0]); s4(U.mist, L.mist || [0, 0, 0.5, 0.8]); U.ao.value.set(L.ao == null ? 1 : L.ao, L.aoR || 0.4); U.flash.value = L.flash || 0; U.glowK.value = L.glowK || 1;
      renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, cam); scene.background = bg;
      pass(mC, rc);
      var f = mF.uniforms, sz = function (m, t) { m.uniforms.res.value.set(t.width, t.height); };
      B.forEach(function (b, k) { mD.uniforms.t0.value = k ? B[k - 1][0].texture : rc.texture; var s = k ? B[k - 1][0] : rc; mD.uniforms.px.value.set(1 / s.width, 1 / s.height); mD.uniforms.thr.value = k ? 0 : (L.bloomAt == null ? 0.85 : L.bloomAt); sz(mD, b[0]); pass(mD, b[0]);
        for (var n = 0; n < (k === 2 ? 2 : 1); n++) { sz(mB, b[1]); mB.uniforms.t0.value = b[0].texture; mB.uniforms.dir.value.set(1 / b[0].width, 0); pass(mB, b[1]); mB.uniforms.t0.value = b[1].texture; mB.uniforms.dir.value.set(0, 1 / b[0].height); pass(mB, b[0]); } });
      var ray = 0; if (L.rays > 0) { _l.copy(X.fSunD.value).multiplyScalar(300).add(U.camP.value).project(cam); var fwd = new THREE.Vector3(); cam.getWorldDirection(fwd); if (fwd.dot(X.fSunD.value) > 0.05 && Math.abs(_l.x) < 1.9 && Math.abs(_l.y) < 2.2) { ray = L.rays * (1 - Math.max(0, Math.abs(_l.x) - 1) / 0.9) * (1 - Math.max(0, Math.abs(_l.y) - 1) / 1.2); mR.uniforms.t0.value = rc.texture; mR.uniforms.sun.value.set(_l.x * 0.5 + 0.5, _l.y * 0.5 + 0.5, 1); mR.uniforms.asp.value = cam.aspect; sz(mR, q1); pass(mR, q1); } }
      f.t0.value = rc.texture; f.b1.value = B[0][0].texture; f.b2.value = B[1][0].texture; f.b3.value = B[2][0].texture; f.tr.value = q1.texture; f.res.value.set(px.w, px.h); f.px.value.set(1 / rc.width, 1 / rc.height);
      s4(f.dof, L.dof || [5, 0, 0, 0]); s4(f.fin, [L.expo || 1, L.bloom == null ? 0.7 : L.bloom, L.vig == null ? 0.42 : L.vig, F.ss > 1.2 ? 1 : 0]); f.rayC.value.copy(X.fSunC.value).multiplyScalar(ray * 0.9); f.time.value = L.time || 0; s4(f.fade, L.fade || [0, 0, 0, 1]);
      pass(mF, null);
    };
    F.px = px; return px;
  };
  return F;
})();
