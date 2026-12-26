// airship-kit: Skies of Aethermoor's ship builder for ANY three.js page (r150+). Set window.__AIRSHIP_T = the page's THREE, then load.
import * as THREE from 'three';
import { loadShipArt } from './ship/materials.js';
import { buildShip } from './ship/build.js';
import { FLEET } from './ships/index.js';
import { makeNoi } from '../noi/noi.js';
import deckJpg from '../hires/deck.jpg';
import planksJpg from '../hires/planks.jpg';
// Christopher's own 1254-pixel boardwalk planks (Coven's texture pack), tinted to the ship's paint, instead of the 144 x 39 and 254 x 44 cuttings
async function finerWood(art) {
  const load = (u) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.src = u; }), N = 1024;
  const bump = (im, k) => { const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); g.drawImage(im, 0, 0, N, N); const d = g.getImageData(0, 0, N, N), a = d.data, L = new Float32Array(N * N); for (let i = 0; i < L.length; i++) L[i] = (a[i * 4] * .3 + a[i * 4 + 1] * .59 + a[i * 4 + 2] * .11) / 255; const at = (x, y) => L[((y + N) % N) * N + ((x + N) % N)];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = (at(x - 1, y) - at(x + 1, y)) * k, dy = (at(x, y + 1) - at(x, y - 1)) * k, l = Math.hypot(dx, dy, 1), o = (y * N + x) * 4; a[o] = (dx / l * .5 + .5) * 255; a[o + 1] = (dy / l * .5 + .5) * 255; a[o + 2] = (1 / l * .5 + .5) * 255; a[o + 3] = 255; } g.putImageData(d, 0, 0); return new THREE.CanvasTexture(c); };
  for (const [key, url, rx, ry] of [['deck', deckJpg, 2.65 / 2.6, 0.72 / 2.6], ['hull', planksJpg, 4.67 / 4.0, 0.81 / 4.0]]) {
    const im = await load(url), t = new THREE.Texture(im), n = bump(im, 5); t.colorSpace = THREE.SRGBColorSpace;
    for (const q of [t, n]) { q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(rx, ry); q.anisotropy = 16; q.needsUpdate = true; }
    for (const m of key === 'deck' ? [art.M.deck, art.M.wood] : [art.M.hull]) { m.map = t; m.emissiveMap = t; m.normalMap = n; m.needsUpdate = true; }
  }
}
const peaceful = (R) => ({ ...R, ports: null, bowGuns: [], sternGuns: [], swivels: [] });
window.AIRSHIP = { THREE, makeNoi, finerWood, FLEET, loadShipArt, buildShip, peaceful,
  async make(renderer, id, { level = 'full', guns = true, recipe = null, art = null } = {}) {
    art = art || (this.art ??= await loadShipArt(renderer));
    let R = recipe || FLEET.find((r) => r.id === id); if (!guns) R = peaceful(R);
    const s = buildShip(R, level, art); s.art = art;
    // everything the film sets, at one moment t: no hidden clock, so a frame can be drawn twice the same
    s.pose = ({ t = 0, bob = 1, roll = 0, pitch = 0, rudder = 0, wheel = 0, furnace = 1, wind = 1, pxHeight = 816, fov = 40 } = {}) => {
      const k = R.railScale;
      s.body.position.y = (Math.sin(t * 0.9) * 0.12 + Math.sin(t * 0.47) * 0.08) * bob * k;
      s.body.rotation.z = Math.sin(t * 0.6) * 0.012 * bob + roll; s.body.rotation.x = Math.sin(t * 0.73) * 0.008 * bob - pitch;
      s.rudderTurn.rotation.y = rudder; s.wheel.rotation.z = wheel;
      art.M.canvas.userData.time.value = t * wind;
      s.glow.material.uniforms.uTime.value = t; const sc = pxHeight / (2 * Math.tan(fov * Math.PI / 360)); s.glow.material.uniforms.uScale.value = sc;
      if (s.sparks) { s.sparks.material.uniforms.uTime.value = t; s.sparks.material.uniforms.uScale.value = sc; }
      const p = Math.sin(t * 2.4); art.M.gem.emissiveIntensity = (0.55 + p * 0.09) * furnace; art.M.parts.emissiveIntensity = 1.6 * furnace;
      s.lamps.forEach((l, i) => { l.intensity = (0.88 + Math.sin(t * 2.4 + i) * 0.12) * s.lights[i].power * 6 * furnace; });
    };
    return s;
  } };
