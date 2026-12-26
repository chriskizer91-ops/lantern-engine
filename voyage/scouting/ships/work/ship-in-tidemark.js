// Puts one of Christopher's airships into Aethermoor-Tidemark.html. Load airship-kit.js first (needs window.__AIRSHIP_T).
// AIR = await SHIP_IN_TIDEMARK('brig', {rail:1})     AIR.at(x,z,alt,yaw)   AIR.pose({t,roll,pitch,rudder,wheel})   AIR.cam = {p:[x,y,z], q:[x,y,z], fov}
window.SHIP_IN_TIDEMARK = async (id, { recipe = null, guns = false } = {}) => {
  const A = window.AETHER, T = window.__AIRSHIP_T;
  const s = await window.AIRSHIP.make(A.renderer, id, { recipe, guns }), M = s.art.M;
  // brass needs something to mirror: a small daylight sky (the page has no environment map at all)
  const es = new T.Scene(), sky = new T.Mesh(new T.SphereGeometry(100, 48, 24), new T.ShaderMaterial({ side: T.BackSide, uniforms: { s: { value: A.sunDir } },
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 s;void main(){vec3 n=normalize(d);float h=n.y;vec3 up=mix(vec3(.62,.72,.78),vec3(.16,.33,.62),smoothstep(0.,.7,h));
      vec3 dn=mix(vec3(.42,.46,.40),vec3(.13,.17,.10),smoothstep(0.,-.6,h));vec3 c=h>0.?up:dn;float k=max(dot(n,normalize(s)),0.);c+=vec3(1.,.86,.62)*(pow(k,12.)*.35+smoothstep(.985,.995,k)*14.);gl_FragColor=vec4(c,1.);}` }));
  es.add(sky); const pm = new T.PMREMGenerator(A.renderer), env = pm.fromScene(es, 0.02, 1, 300).texture; pm.dispose();
  for (const m of Object.values(M)) { m.envMap = env; m.envMapIntensity = 0.75; if (m !== M.gem && m !== M.parts && m !== M.crystal) m.emissiveIntensity *= 0.4; m.needsUpdate = true; }
  for (const l of s.lamps) l.visible = false;       // five point lights would relight the whole page; daylight needs none
  // the ship's own shadow on herself: the page's one sun, given a small shadow box that follows her (nothing else casts or receives)
  const sun = A.scene.children.find((o) => o.isDirectionalLight); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03;
  A.renderer.shadowMap.enabled = true; A.renderer.shadowMap.type = T.PCFSoftShadowMap; A.scene.add(sun.target);
  const r = s.recipe.length * 0.75; Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: r * 6 }); sun.shadow.camera.updateProjectionMatrix();
  s.root.name = 'airship'; A.scene.add(s.root);
  const AIR = window.AIR = { s, cam: null, last: {},
    at(x, z, alt, yaw = 0) { const y = Math.max(A.groundY(x, z), A.waterY?.(x, z) ?? -1e9) + alt; s.root.position.set(x, y, z); s.root.rotation.y = yaw; s.root.updateMatrixWorld(true);
      sun.target.position.copy(s.root.position); sun.position.copy(s.root.position).addScaledVector(A.sunDir, r * 3); sun.target.updateMatrixWorld(); sun.updateMatrixWorld(); return y; },
    pose(o) { AIR.last = o; s.pose({ pxHeight: A.renderer.domElement.height, fov: A.camera.fov, ...o }); } };
  // the last word on the lens, just before the page draws (the page keeps its own ground detail round its own eye)
  const draw = A.draw; A.draw = () => { const c = AIR.cam, k = A.camera; if (c) { if (c.p) k.position.fromArray(c.p); if (c.q) k.lookAt(...c.q); k.near = c.near ?? 0.3; if (c.fov) k.fov = c.fov; k.updateProjectionMatrix(); k.updateMatrixWorld(); } draw(); };
  return AIR;
};
