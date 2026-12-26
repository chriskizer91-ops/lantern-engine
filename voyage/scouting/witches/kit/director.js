// director.js: scouting test. Drives Coven's Io and Kore with one set of pose channels, on a fixed clock.
// Channels (metres, radians, her own space: +x her left, +y up, +z in front, feet on y=0):
//  hip [dx,dy,dz]  hipR [yaw,pitch,roll]  sp/hd [yaw,pitch,roll]  sh [r,l] shoulders up
//  hR/hL hand (wrist) targets  eR/eL elbow lean  fR/fL fingers [thumb,index,middle,ring,little,spread]
//  aR/aL {f:[..], n:[..]} where fingers point and palm faces (optional)   twR/twL forearm twist, wrR/wrL wrist (Kore only)
//  ftR/ftL [dx,dy,dz,yaw,pitch,roll,follow]  knR/knL knee lean   eyes 0..1 shut, mouth
export function makeDirector(THREE, w) {
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), Y = V(0, 1, 0), X = V(1, 0, 0), Z = V(0, 0, 1);
  const kore = w.kind === 'kore', C = w.coven, m = w.model, SK = m.debug.SK, root = C.root, cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const REST = kore ? C.debug.REST : {
    hip: [0, 0, 0], hipR: [0, 0, 0], sp: [0, 0, 0], hd: [0, 0, 0], sh: [0, 0], hR: [-0.25, 0.86, 0.05], hL: [0.25, 0.86, 0.05], eR: [-0.55, -0.1, -1], eL: [0.55, -0.1, -1],
    fR: [0.32, 0.30, 0.36, 0.42, 0.48, 0.12], fL: [0.32, 0.30, 0.36, 0.42, 0.48, 0.12], ftR: [0, 0, 0, -0.10, 0, 0, 0], ftL: [0, 0, 0, 0.10, 0, 0, 0], knR: [-0.12, 0, 1], knL: [0.12, 0, 1], twR: 0, twL: 0, wrR: [0.1, 0], wrL: [0.1, 0], eyes: 0, mouth: 0, glow: 0 };
  const D = { on: false, P: {}, w, clock: 0 };
  const ch = (k) => { const r = REST[k], v = D.P[k]; if (typeof r === 'number') return v == null ? r : v; return v == null ? r : v.length < r.length ? v.concat(r.slice(v.length)) : v; };
  const basisQ = (x, z) => { const y = V().crossVectors(z, x).normalize(), z2 = V().crossVectors(x, y).normalize(); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z2)); };
  const A_POSE = 15 * Math.PI / 180, armDir = { R: V(-Math.sin(A_POSE), -Math.cos(A_POSE), 0), L: V(Math.sin(A_POSE), -Math.cos(A_POSE), 0) };
  const rest = (n) => SK[n].userData.rest, LIMB = {}, HAND0 = {};
  for (const [S, s] of [['R', -1], ['L', 1]]) {
    const ax = armDir[S].clone(), az = V(0, 0, -1).cross(ax).normalize(); LIMB['arm' + S] = { inv: basisQ(ax, az).invert() };
    const hip = rest('thigh' + S), kn = rest('shin' + S), an = rest('foot' + S), lx = kn.clone().sub(hip).normalize(), lz = V(0, 0, 1).cross(lx).normalize(), lx2 = an.clone().sub(kn).normalize(), lz2 = V(0, 0, 1).cross(lx2).normalize();
    LIMB['leg' + S] = { inv: basisQ(lx, lz).invert(), inv2: basisQ(lx2, lz2).invert() };
    const p0 = V(-s * Math.cos(A_POSE), -Math.sin(A_POSE), 0); HAND0[S] = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(ax, p0, V().crossVectors(ax, p0))).invert();
  }
  const wp = (b) => b.getWorldPosition(V()), wq = (b) => b.getWorldQuaternion(Q());
  function limb(a, b, end, T, pole, L, pq) {        // two bones onto a point, the middle joint leaning toward pole; all in the world
    const A = wp(a), l1 = A.distanceTo(wp(b)), l2 = wp(b).distanceTo(wp(end)); const d0 = V().subVectors(T, A); let d = d0.length(); d0.normalize(); const reach = d / (l1 + l2); d = cl(d, Math.abs(l1 - l2) + 0.02, (l1 + l2) * 0.9985);
    const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)), pp = pole.clone().addScaledVector(d0, -pole.dot(d0)).normalize(), hinge = V().crossVectors(pp, d0).normalize();
    const d1 = d0.clone().multiplyScalar(k).addScaledVector(pp, h).normalize(), mid = A.clone().addScaledVector(d1, l1), d2 = A.clone().addScaledVector(d0, d).sub(mid).normalize();
    const qa = basisQ(d1, hinge).multiply(L.inv), qb = basisQ(d2, hinge).multiply(L.inv2 || L.inv);
    a.quaternion.copy(pq.clone().invert()).multiply(qa); b.quaternion.copy(qa.clone().invert()).multiply(qb); return { q: qb, reach };
  }
  const aim = (S, a, armQ, rq) => { const f = V(...a.f).normalize(), n = V(...a.n); n.addScaledVector(f, -f.dot(n)).normalize(); const q = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, n, V().crossVectors(f, n))).multiply(HAND0[S]); return armQ.clone().invert().multiply(rq.clone().multiply(q)); };
  D.reach = {};
  // ---- Io: her body() resets every bone each frame, then calls direct.fn, then plants and springs. We fill the bones here.
  function ioPose(E) {
    if (!D.on) return null; E.reaches.length = 0; E.aims.length = 0;      // whatever move she is in may not pull her hands away from us
    const rq = wq(root), e3 = (b, a, f) => SK[b].rotation.set(a[1] * f, a[0] * f, a[2] * f, 'YXZ');
    for (const k in SK) if (/^(spine|neck|head|clav|uarm|farm|ftw|thigh|shin|foot|toe|hand)/.test(k) && !/_\d+$/.test(k)) SK[k].rotation.set(0, 0, 0);
    const hh = SK.hips.userData.home, hp = ch('hip'), hr = ch('hipR'); SK.hips.position.set(hh.x + hp[0], hh.y + hp[1], hh.z + hp[2]); SK.hips.rotation.set(hr[1], hr[0], hr[2], 'YXZ');
    const sp = ch('sp'), hd = ch('hd'), sh = ch('sh'), br = Math.sin(E.clock * 1.5) * (D.P.breath == null ? 1 : D.P.breath);
    e3('spine1', sp, 0.25); e3('spine2', [sp[0], sp[1] + 0.03 * br, sp[2]], 0.35); e3('spine3', [sp[0], sp[1] + 0.02 * br, sp[2]], 0.40); e3('neck', hd, 0.35); e3('head', hd, 0.65);
    SK.clavR.rotation.set(0, 0, -sh[0]); SK.clavL.rotation.set(0, 0, sh[1]); root.updateMatrixWorld(true);
    for (const [S, s] of [['R', -1], ['L', 1]]) {
      const T = V(...ch('h' + S)).applyMatrix4(root.matrixWorld), pole = V(...ch('e' + S)).applyQuaternion(rq), r = limb(SK['uarm' + S], SK['farm' + S], SK['hand' + S], T, pole, LIMB['arm' + S], wq(SK['clav' + S])); D.reach['h' + S] = r.reach;
      if (D.P['a' + S]) SK['hand' + S].quaternion.copy(aim(S, D.P['a' + S], r.q, rq));
      const f = ch('f' + S), names = ['idx', 'mid', 'rng', 'pnk']; names.forEach((n, i) => { const c = f[i + 1] * 1.4; for (let k = 0; k < 3; k++) SK[n + k + S].rotation.z = -s * c * [0.85, 1.1, 0.7][k]; }); SK['thb1' + S].rotation.z = -s * f[0] * 0.35; SK['thb2' + S].rotation.z = -s * f[0] * 0.5;
      const fr = rest('foot' + S), ft = ch('ft' + S), TF = V(fr.x + ft[0], fr.y + ft[1], fr.z + ft[2]).applyMatrix4(root.matrixWorld), g = limb(SK['thigh' + S], SK['shin' + S], SK['foot' + S], TF, V(...ch('kn' + S)).applyQuaternion(rq), LIMB['leg' + S], wq(SK.hips)); D.reach['ft' + S] = g.reach;
      const ankle = Q().setFromAxisAngle(Y, ft[3]).multiply(Q().setFromAxisAngle(X, ft[4])).multiply(Q().setFromAxisAngle(Z, ft[5])), flat = g.q.clone().invert().multiply(rq.clone().multiply(ankle)); SK['foot' + S].quaternion.copy(flat).slerp(ankle, cl(ft[6] || 0, 0, 1));
    }
    if (D.after) D.after(E);
    // which way "down" is for her hair and skirt: the world's down plus the air, in her own space
    const dn = V(0, -9.8, 0).add(D.wind || V()); if (dn.length() < 0.5) dn.set(0, -1, 0); dn.normalize().applyQuaternion(rq.clone().invert()); m.direct.hang = Q().setFromUnitVectors(V(0, -1, 0), dn); m.direct.floor = D.floor == null ? -9 : D.floor;
    if (D.lift != null) for (const o of E.SOFT) if (!o.hair && o.out) o.lift = D.lift;
    return { plant: 0, eyes: D.P.eyes, mouth: D.P.mouthName, emo: D.P.emo };
  }
  // ---- Kore: a stance of our own whose live() overwrites every channel; hands are aimed in the springs' slot, just after her pose
  if (kore) {
    C.defStance('directed', 0.01, [], { rise: 50, live(B) { if (!D.on) return; const br = 0.012 * Math.sin(D.clock * 1.5) * (D.P.breath == null ? 1 : D.P.breath); for (const k in REST) { const v = ch(k); if (typeof REST[k] === 'number') B[k] = k === 'eyes' ? Math.max(B[k], v) : v; else for (let i = 0; i < REST[k].length; i++) B[k][i] = v[i] == null ? REST[k][i] : v[i]; } B.sp[1] += br; } });
    C.debug.chains.unshift({ reset() { }, update() { if (!D.on) return; const rq = wq(root); for (const S of ['R', 'L']) if (D.P['a' + S]) SK['hand' + S].quaternion.copy(aim(S, D.P['a' + S], wq(SK['farm' + S]), rq)); if (D.after) D.after(); root.updateMatrixWorld(true); } });
  } else m.direct.fn = ioPose;
  D.set = (P) => { D.P = P; D.on = true; if (kore) C.setStance('directed'); };
  D.step = (dt) => { D.clock += dt; if (kore) { if (D.wind) C.wind.copy(D.wind); C.FLOORK.y = D.floorY == null ? 0 : D.floorY; C.animate(0, 0, D.clock, dt, 0); } else C.animate(0, 0, D.clock, dt); };
  D.settle = (n = 60, dt = 1 / 30) => { for (let i = 0; i < n; i++) D.step(dt); };
  D.root = root; D.SK = SK; D.C = C; D.m = m;
  return D;
}
