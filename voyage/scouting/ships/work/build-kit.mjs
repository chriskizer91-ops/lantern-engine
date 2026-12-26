import { build } from 'esbuild';
// 'three' becomes whatever THREE the page already has
const shim = { name: 'page-three', setup(b) {
  b.onResolve({ filter: /^three$/ }, () => ({ path: 'three', namespace: 'pt' }));
  b.onLoad({ filter: /.*/, namespace: 'pt' }, () => ({ contents: 'module.exports = globalThis.__AIRSHIP_T;', loader: 'js' })); } };
const o = await build({ entryPoints: ['kitsrc/kit-entry.js'], bundle: true, format: 'iife', minify: false, target: 'es2020', outfile: 'airship-kit.js', plugins: [shim], loader: { '.webp': 'dataurl', '.json': 'json', '.jpg': 'dataurl' }, logLevel: 'info' });
