// capture.js: reads any witch back as plain posed triangles. The graphics chip has already bent, draped and pushed every
// point when it draws; WebGL2's transform feedback hands those points back, in the world, so nothing is worked out twice.
let GL, on = false, cur = null, out = null, R0;
export function installCapture(renderer) {
  GL = renderer.getContext();
  const link = GL.linkProgram.bind(GL);
  GL.linkProgram = (p) => { const s = GL.getAttachedShaders(p) || []; for (const q of s) if (GL.getShaderParameter(q, GL.SHADER_TYPE) === GL.VERTEX_SHADER && GL.getShaderSource(q).includes('tfP =')) { GL.transformFeedbackVaryings(p, ['tfP', 'tfN'], GL.INTERLEAVED_ATTRIBS); p.__tf = true; } link(p); };
  R0 = renderer.renderBufferDirect.bind(renderer);
  renderer.renderBufferDirect = function (cam, sc, geo, mat, obj, grp) { cur = obj; R0(cam, sc, geo, mat, obj, grp); };
  const de = GL.drawElements.bind(GL), da = GL.drawArrays.bind(GL);
  const grab = () => { const p = GL.getParameter(GL.CURRENT_PROGRAM); if (!p || !p.__tf || !cur || out.has(cur)) return; const n = cur.geometry.attributes.position.count, b = GL.createBuffer(), tf = GL.createTransformFeedback();
    GL.bindTransformFeedback(GL.TRANSFORM_FEEDBACK, tf); GL.bindBufferBase(GL.TRANSFORM_FEEDBACK_BUFFER, 0, b); GL.bufferData(GL.TRANSFORM_FEEDBACK_BUFFER, n * 24, GL.STREAM_READ);
    GL.enable(GL.RASTERIZER_DISCARD); GL.beginTransformFeedback(GL.POINTS); da(GL.POINTS, 0, n); GL.endTransformFeedback(); GL.disable(GL.RASTERIZER_DISCARD); GL.bindBufferBase(GL.TRANSFORM_FEEDBACK_BUFFER, 0, null); GL.bindTransformFeedback(GL.TRANSFORM_FEEDBACK, null);
    const a = new Float32Array(n * 6); GL.bindBuffer(GL.TRANSFORM_FEEDBACK_BUFFER, b); GL.getBufferSubData(GL.TRANSFORM_FEEDBACK_BUFFER, 0, a); GL.bindBuffer(GL.TRANSFORM_FEEDBACK_BUFFER, null); GL.deleteBuffer(b); GL.deleteTransformFeedback(tf); out.set(cur, a); };
  GL.drawElements = (m, c, t, o) => { if (on) grab(); else de(m, c, t, o); }; GL.drawArrays = (m, f, c) => { if (on) grab(); else da(m, f, c); };
}
// every lit material carries its finished point and direction out of the vertex shader
export function teach(root) {
  root.traverse((o) => { const ms = o.isMesh && o.material ? [].concat(o.material) : []; for (const m of ms) { if (!m || m.__tf || m.isShaderMaterial || m.isRawShaderMaterial) continue; m.__tf = true; const ob = m.onBeforeCompile, key = m.customProgramCacheKey;
    m.onBeforeCompile = function (sh, r) { if (typeof ob === 'function') ob.call(this, sh, r); const lit = sh.vertexShader.includes('#include <beginnormal_vertex>') || sh.vertexShader.includes('objectNormal'); const i = sh.vertexShader.lastIndexOf('}');
      sh.vertexShader = 'varying vec3 tfP; varying vec3 tfN;\n' + sh.vertexShader.slice(0, i) + '\n tfP = (modelMatrix * vec4(transformed, 1.0)).xyz; tfN = ' + (lit ? 'normalize(mat3(modelMatrix) * objectNormal)' : 'vec3(0.0,1.0,0.0)') + ';\n}'; };
    m.customProgramCacheKey = function () { return 'tf' + (key ? key.call(this) : '') + (ob ? String(ob).length : 0); }; m.needsUpdate = true; } });
}
export function captureWitch(renderer, scene, camera, w) {
  out = new Map(); on = true; const t = performance.now(); const sm = renderer.shadowMap.enabled; renderer.shadowMap.autoUpdate = false;
  try { renderer.render(scene, camera); } finally { on = false; renderer.shadowMap.autoUpdate = true; }
  const got = []; let v = 0, tr = 0; for (const [o, a] of out) { let mine = false; for (let p = o; p; p = p.parent) if (p === w.root || p === w.fx) mine = true; if (!mine) continue; const g = o.geometry; got.push({ mesh: o, name: o.name, data: a, index: g.index && g.index.array, uv: g.attributes.uv && g.attributes.uv.array }); v += a.length / 6; tr += (g.index ? g.index.count : a.length / 6) / 3; }
  return { parts: got, verts: v, tris: tr, ms: performance.now() - t };
}
