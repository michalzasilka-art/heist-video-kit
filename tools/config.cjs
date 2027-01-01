// config.cjs: where Blender and the browser are. Order: config.json, environment (BLENDER_PATH, BROWSER_PATH), the usual places.
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), ROOT = path.join(__dirname, '..');
const json = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { if (e.code === 'ENOENT') return {}; throw new Error(f + ': ' + e.message); } };
const C = json(path.join(ROOT, 'config.json')), has = (f) => f && fs.existsSync(f);
const dirs = (d, re) => { try { return fs.readdirSync(d).filter((n) => re.test(n)).sort((a, b) => parseFloat(b.replace(/^\D+/, '')) - parseFloat(a.replace(/^\D+/, ''))).map((n) => path.join(d, n)); } catch { return []; } };
const onpath = (n) => { const r = spawnSync(process.platform === 'win32' ? 'where' : 'which', [n], { encoding: 'utf8' }); return r.status === 0 ? r.stdout.split(/\r?\n/)[0].trim() : null; };
function blender() {
  const L = [C.blender, process.env.BLENDER_PATH];
  if (process.platform === 'win32') for (const d of [process.env.ProgramFiles, process.env['ProgramFiles(x86)']]) if (d) L.push(...dirs(path.join(d, 'Blender Foundation'), /^Blender \d/).map((x) => path.join(x, 'blender.exe')), path.join(d, 'Steam/steamapps/common/Blender/blender.exe'));
  if (process.platform === 'darwin') L.push('/Applications/Blender.app/Contents/MacOS/Blender');
  const f = L.find(has) || onpath('blender'); if (!f) throw new Error('Blender was not found. Install Blender 5.2 or newer, or write its path into config.json: {"blender": "..."}'); return f;
}
// the python that comes with Blender (it has numpy); null = run the script inside Blender instead
function python(b = blender()) {
  const d = path.dirname(b), P = [...dirs(d, /^\d+\.\d+$/), ...dirs(path.join(d, '../Resources'), /^\d+\.\d+$/)].map((v) => path.join(v, 'python/bin'));
  for (const p of P) { if (has(path.join(p, 'python.exe'))) return path.join(p, 'python.exe'); const q = dirs(p, /^python3\.\d+$/)[0]; if (q) return q; } return null;
}
// what playwright-core needs to start the browser that is already installed
function browser() {
  const f = [C.browser, process.env.BROWSER_PATH].find(has); if (f) return { executablePath: f };
  const E = process.platform === 'win32' ? [process.env['ProgramFiles(x86)'], process.env.ProgramFiles].filter(Boolean).map((d) => path.join(d, 'Microsoft/Edge/Application/msedge.exe')) : ['/Applications/Microsoft Edge.app', '/usr/bin/microsoft-edge'];
  return { channel: E.some(has) ? 'msedge' : 'chrome' };
}
const character = () => { const c = json(path.join(ROOT, 'character.json')), m = c.mask || '#16C95C'; return { ...c, mask: m, tie: c.tie || m, letters: c.letters || m }; };
const args = (L) => Object.fromEntries(L.filter((x) => x.includes('=')).map((x) => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)]));
module.exports = { ROOT, blender, python, browser, character, args, json };
