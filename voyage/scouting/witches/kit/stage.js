import * as THREE from 'three';
import { makeWitch, setVeil, animateWitch, setCamera, GLIDE } from './coven_chars.js';
import { makeDirector } from './director.js';
import { installCapture, captureWitch, teach } from './capture.js';
const W = innerWidth, H = innerHeight;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setPixelRatio(1); renderer.setSize(W, H); document.body.appendChild(renderer.domElement);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
installCapture(renderer);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, W / H, 0.05, 3000); setCamera(camera);
// a dusk sky, painted by arithmetic, that also lights the scene
const skyU = { top: { value: new THREE.Color(0x24304f) }, mid: { value: new THREE.Color(0x8d86a8) }, low: { value: new THREE.Color(0xf2b487) }, sun: { value: new THREE.Vector3(-0.55, 0.16, 0.62).normalize() }, k: { value: 1 } };
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: true, uniforms: skyU, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `varying vec3 d; uniform vec3 top, mid, low, sun; uniform float k;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
  float fb(vec2 p){ float s=0.0,a=0.5; for(int i=0;i<6;i++){ s+=a*n(p); p=p*2.03+7.1; a*=0.5; } return s; }
  void main(){ vec3 v = normalize(d); float y = v.y; vec3 c = mix(low, mid, smoothstep(-0.02, 0.22, y)); c = mix(c, top, smoothstep(0.12, 0.8, y)); c = mix(c, mix(low, mid, 0.55)*0.75, smoothstep(0.0,-0.35,y));
    float s = max(dot(v, sun), 0.0); c += vec3(1.0,0.62,0.32) * (pow(s, 900.0)*14.0 + pow(s, 40.0)*0.55 + pow(s, 6.0)*0.22);
    if (y > 0.0) { vec2 q = v.xz/(y+0.12); float f = smoothstep(0.48, 0.85, fb(q*0.9+vec2(3.0,1.0))); c = mix(c, mix(vec3(0.62,0.52,0.60), vec3(1.0,0.78,0.60), pow(s,2.0)), f*0.55*smoothstep(0.0,0.12,y)); }
    else { vec2 q = v.xz/(-y+0.10); float f = smoothstep(0.40, 0.75, fb(q*0.7)); c = mix(c, mix(vec3(0.55,0.50,0.62), vec3(1.0,0.80,0.66), pow(s,1.5)), f*0.7*smoothstep(0.0,-0.10,y)); }
    gl_FragColor = vec4(c*k, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
  }` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 32), skyM); scene.add(sky);
const pm = new THREE.PMREMGenerator(renderer); { const s2 = new THREE.Scene(); const m2 = sky.clone(); s2.add(m2); skyU.k.value = 1; scene.environment = pm.fromScene(s2, 0, 1, 3000).texture; scene.environmentIntensity = 0.55; }
const key = new THREE.DirectionalLight(0xffc690, 3.2); key.position.copy(skyU.sun.value).multiplyScalar(12); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.012; key.shadow.radius = 4; { const c = key.shadow.camera; c.left = c.bottom = -2.6; c.right = c.top = 2.6; c.near = 1; c.far = 30; } scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x9fb4ff, 1.4); rim.position.set(3, 4, -5); scene.add(rim, rim.target);
const fill = new THREE.PointLight(0xffe6d0, 3, 12, 1.6); scene.add(fill);
// a plain stand-in for a ship's edge: a deck and a rail (only to test hands and feet against; not the real ship)
const wood = new THREE.MeshStandardMaterial({ color: 0x5a3a26, roughness: 0.75 }), wood2 = new THREE.MeshStandardMaterial({ color: 0x3e2718, roughness: 0.7 });
{ const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#7a5236'; g.fillRect(0, 0, 512, 512); let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 1600; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? '40,22,12' : '190,140,95'},${0.05 + 0.12 * r()})`; const x = r() * 512; g.lineWidth = 0.5 + 1.5 * r(); g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 8 * r(), 170, x - 8 * r(), 340, x + 4 * r(), 512); g.stroke(); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; wood.map = t; wood.color.set(0xffffff); wood2.map = t; wood2.color.set(0xa58a78); }
const ship = new THREE.Group(); scene.add(ship);
const box = (x, y, z, w, h, d, m) => { const g = new THREE.BoxGeometry(w, h, d); const b = new THREE.Mesh(g, m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; ship.add(b); return b; };
const RAIL = { y: 0.98, z: 0.40 };
for (let i = -9; i <= 9; i++) box(i * 0.21, -0.03, -1.4, 0.203, 0.06, 4.0, wood);
box(0, RAIL.y - 0.035, RAIL.z, 4.2, 0.07, 0.15, wood2); box(0, 0.05, RAIL.z, 4.2, 0.1, 0.13, wood2); for (let i = -7; i <= 7; i++) { const g = new THREE.CylinderGeometry(0.022, 0.030, 0.84, 14), m = new THREE.Mesh(g, wood2); m.position.set(i * 0.29, 0.51, RAIL.z); m.castShadow = m.receiveShadow = true; ship.add(m); }
{ const g = new THREE.CylinderGeometry(0.014, 0.014, 4, 10), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0xb09a78, roughness: 1 })); m.position.set(0.62, 2.0, RAIL.z - 0.05); m.rotation.z = 0.10; m.castShadow = true; ship.add(m); }
// ground for the crouch: earth, moss and a few made-up flowers and a small creature stand-in
const meadow = new THREE.Group(); scene.add(meadow); meadow.visible = false;
{ const g = new THREE.CircleGeometry(30, 64); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x3c4a2a, roughness: 1 })); m.receiveShadow = true; meadow.add(m);
  let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647; const bl = new THREE.PlaneGeometry(0.012, 0.22, 1, 3); bl.translate(0, 0.11, 0); { const p = bl.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, y * y * 1.2); p.setX(i, p.getX(i) * (1 - y / 0.25)); } bl.computeVertexNormals(); }
  const N = 26000, im = new THREE.InstancedMesh(bl, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide }), N), o = new THREE.Object3D(), c = new THREE.Color(); for (let i = 0; i < N; i++) { const a = r() * 6.283, R = 0.1 + 7 * Math.pow(r(), 0.75); o.position.set(R * Math.cos(a), 0, R * Math.sin(a)); o.rotation.set(0, r() * 6.283, 0); o.scale.setScalar(0.5 + 0.8 * r()); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, c.setHSL(0.22 + 0.07 * r(), 0.45, 0.10 + 0.14 * r())); } im.receiveShadow = true; meadow.add(im);
  const flower = (x, z, h, col) => { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.006, h, 6), new THREE.MeshStandardMaterial({ color: 0x4c6a30 })); st.position.set(x, h / 2, z); meadow.add(st); const F = new THREE.Group(); F.position.set(x, h, z); for (let i = 0; i < 7; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.026, 12, 8), new THREE.MeshStandardMaterial({ color: col, roughness: 0.6 })); p.scale.set(1, 0.25, 0.55); const a = i / 7 * 6.283; p.position.set(0.03 * Math.cos(a), 0.004, 0.03 * Math.sin(a)); p.rotation.y = -a; F.add(p); } F.add(new THREE.Mesh(new THREE.SphereGeometry(0.012, 12, 8), new THREE.MeshStandardMaterial({ color: 0xf0c040 }))); F.rotation.x = 0.4; F.traverse((m) => { m.castShadow = true; }); meadow.add(F); };
  flower(-0.16, 0.52, 0.30, 0xd8c8ff); flower(-0.32, 0.62, 0.24, 0xffd9ec); flower(0.05, 0.70, 0.20, 0xd8c8ff); flower(0.5, 0.4, 0.22, 0xffffff); flower(-0.7, 0.3, 0.2, 0xffd9ec);
  const blob = new THREE.Mesh(new THREE.IcosahedronGeometry(0.10, 3), new THREE.MeshStandardMaterial({ color: 0x18141c, roughness: 0.9, flatShading: true })); blob.position.set(0.22, 0.10, 0.80); blob.castShadow = true; blob.name = 'creature'; meadow.add(blob); for (const x of [-0.03, 0.03]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0c0 })); e.position.set(0.22 + x - 0.03, 0.13, 0.80 - 0.095); meadow.add(e); } }
const T = {}; window.STAGE = { THREE, scene, camera, renderer, ship, meadow, key, rim, fill, sky, skyU, RAIL, T, GLIDE, setVeil, animateWitch, captureWitch: (w, o) => captureWitch(renderer, scene, camera, w, o),
  make(kind, cloth) { const t = performance.now(), w = makeWitch(kind, 'full', cloth); scene.add(w.root); w.root.traverse((o) => { if (o.isMesh && !o.material.transparent) { o.castShadow = true; o.receiveShadow = true; } }); if (w.veil) setVeil(w, 0.35); teach(w.root); if (w.fx) teach(w.fx); w.D = makeDirector(THREE, w); T[kind] = w; return { ms: performance.now() - t, tris: w.tris }; },
  look(px, py, pz, lx, ly, lz, fov = 30) { camera.fov = fov; camera.position.set(px, py, pz); camera.lookAt(lx, ly, lz); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); sky.position.copy(camera.position); fill.position.set(px, py + 0.6, pz); },
  light(x, y, z) { key.target.position.set(x, y, z); key.position.copy(key.target.position).addScaledVector(skyU.sun.value, 12); rim.target.position.set(x, y, z); rim.position.set(x + 3, y + 4, z - 5); }, draw() { renderer.render(scene, camera); } };
window.__ready = true;
