// make.cjs: every step of a film with one command.
//   node tools/make.cjs doctor                       is everything installed?
//   node tools/make.cjs example [w=540]              the example from start to mp4
//   node tools/make.cjs draft  <film> [only=hook]    a few small pictures of every shot on a sheet (look at them before the long render)
//   node tools/make.cjs film   <film> [w=1080] [n=16] [only=a,b] [again=1] [steps=cut,pictures,sound,comp,film]
//   node tools/make.cjs still  [pose=...] [view=20,7] [who=hero|officer|crew] [bag=1]
//   <film> = a folder like example/street-chase with cut.js, shots.py and arrange.py; results: <film>/out/film.mp4, check.jpg, thumb.jpg
const fs = require('fs'), path = require('path'), { spawnSync, spawn } = require('child_process'), K = require('./config.cjs'), T = __dirname;
const [, , cmd = 'help', ...rest] = process.argv, A = K.args(rest), t0 = Date.now(), say = (s) => console.log(`[${((Date.now() - t0) / 1000).toFixed(0).padStart(4)} s] ${s}`), stop = (s) => { console.error('\nSTOPPED: ' + s); process.exit(1); };
const quiet = /^(Blender \d|Read blend|Info|Fra:|Saved:|\s*$)|INFO:|\| Mem:|\| Saved|Blender quit|Deprecat|use_nodes|^[\d:.]+\s+(render|blend|bke|wm)/;
function run(exe, args) { return new Promise((done) => { const p = spawn(exe, args, { cwd: K.ROOT }); let tail = [], buf = ''; const eat = (d) => { buf += d; const L = buf.split(/\r?\n/); buf = L.pop(); for (const l of L) if (!quiet.test(l)) { tail.push(l); if (tail.length > 30) tail.shift(); if (/^(SHOT|SHEET|PICTURE|WORD|MODEL|FILM|FAST|music|mix|while he|words|[a-z0-9]+ [\d.]+ s$|DONE|CHECK)|Error|MISSING|Warning: /.test(l)) console.log('    ' + l); } }; p.stdout.on('data', eat); p.stderr.on('data', eat); p.on('error', (e) => stop(`${exe}: ${e.message}`)); p.on('close', (c) => { if (buf) eat('\n'); if (c) { console.error(tail.join('\n')); stop(`${path.basename(exe)} ended with the code ${c} (${args.find((x) => /\.(py|cjs)$/.test(x))})`); } done(); }); }); }
const bpy = (script, ...a) => run(K.blender(), ['-b', '--factory-startup', '--python-exit-code', '3', '-P', script, '--', ...a]);
const py = (script, ...a) => { const p = K.python(); return p ? run(p, [script, ...a]) : bpy(script, ...a); };      // sound: numpy is enough
const node = (script, ...a) => run(process.execPath, [script, ...a]);
function doctor() {
  let bad = 0; const test = (n, f) => { try { console.log('  ok   ' + n + ': ' + f()); } catch (e) { bad++; console.log('  NO   ' + n + ': ' + e.message.split('\n')[0]); } };
  test('Node', () => { if (+process.versions.node.split('.')[0] < 18) throw new Error('version 18 or newer, here is ' + process.versions.node); return process.versions.node; });
  test('playwright-core', () => { try { return require('playwright-core/package.json').version; } catch { throw new Error('run "npm install" in this folder'); } });
  test('Blender', () => { const b = K.blender(), v = spawnSync(b, ['--version'], { encoding: 'utf8' }).stdout.split('\n')[0].trim(); if (parseFloat(v.replace(/\D+/, '')) < 5.2) throw new Error(v + ' is too old, 5.2 or newer is needed'); return v + '  ' + b; });
  test('Python of Blender', () => K.python() || 'not found, the sound runs inside Blender instead'); test('Browser', () => JSON.stringify(K.browser()));
  test('Character', () => { const c = K.character(); for (const k of ['mask', 'tie', 'letters']) if (!/^#[0-9a-f]{6}$/i.test(c[k])) throw new Error(k + ' in character.json must look like #16C95C'); return `${c.name || ''} mask ${c.mask} tie ${c.tie} letters ${c.letters}`; });
  test('Fonts', () => { const l = fs.readdirSync(path.join(K.ROOT, 'fonts')).filter((f) => /\.ttf$/i.test(f)); return l.length ? l.join(' ') : 'none in fonts/, a heavy font of the system is used (see fonts/README.md)'; }); return bad;
}
function plan(D) {      // cut.js of the film -> cut.json with everything the other tools need
  const v = path.join(D, 'voice/words.json'), V = fs.existsSync(v) ? JSON.parse(fs.readFileSync(v, 'utf8')) : { words: [], end: 0 }, f = path.join(D, 'cut.js'); if (!fs.existsSync(f)) stop('no cut.js in ' + D);
  const C = require(f)(V); for (const k of ['SAY', 'COUNT', 'FX']) C[k] = C[k] || []; C.S = C.S.map((s) => ({ in: 'cut', zoom: [1, 1], ...s })); C.END = C.END || C.S[C.S.length - 1].z; C.words = V.words;
  C.S.forEach((s, i) => { if (s.z <= s.a) stop(`shot ${s.src} has no length`); if (i && Math.abs(C.S[i - 1].z - s.a) > .002) stop(`hole or overlap before the shot ${s.src}`); });
  fs.writeFileSync(path.join(D, 'cut.json'), JSON.stringify(C, null, 1)); const n = C.S.length, m = C.END / n; say(`plan: ${C.END.toFixed(2)} s, ${n} shots, ${m.toFixed(2)} s on average${m > 1.8 ? '  TOO SLOW: shorts need a new angle every 0.8 to 1.8 s' : ''}`); C.S.forEach((s) => s.z - s.a > 2.6 && console.log(`    long shot: ${s.src} ${(s.z - s.a).toFixed(2)} s`)); return C;
}
async function film(D) {
  D = path.resolve(K.ROOT, D); const w = +(A.w || 1080), steps = (A.steps || 'cut,pictures,sound,comp,film').split(','), B = path.join(D, 'build', String(w)), O = path.join(D, 'out'), fx = path.join(K.ROOT, 'build/fx'); for (const d of [B, O, fx]) fs.mkdirSync(d, { recursive: true });
  const C = plan(D), frames = path.join(B, 'frames'), pics = path.join(B, 'pics'), extra = ['only', 'again', 'nowords'].filter((k) => k in A).map((k) => `${k}=${A[k]}`);
  if (steps.includes('pictures')) { say('pictures (Blender)'); await bpy(path.join(D, 'shots.py'), `out=${frames}`, `w=${w}`, `n=${A.n || 16}`, `cut=${path.join(D, 'cut.json')}`, ...extra); }
  if (steps.includes('sound')) { say('sound'); await py(path.join(T, 'sound/fx.py'), fx); if (fs.existsSync(path.join(T, 'sound/music.py')) && !('nomusic' in A)) await py(path.join(T, 'sound/music.py'), D); await py(path.join(T, 'sound/mix.py'), D, fx); }
  if (steps.includes('comp')) { say('cutting, words, light'); fs.rmSync(pics, { recursive: true, force: true }); await node(path.join(T, 'compose/comp.cjs'), D, `w=${w}`, `frames=${frames}`, `out=${pics}`, `thumb=${path.join(O, 'thumb.jpg')}`); }
  if (steps.includes('film')) { say('mp4'); await bpy(path.join(T, 'compose/encode.py'), pics, path.join(D, 'build/mix.wav'), path.join(B, 'raw.mp4'), `mbit=${A.mbit || (w >= 1080 ? 18 : 7)}`); await node(path.join(T, 'compose/faststart.cjs'), path.join(B, 'raw.mp4'), path.join(O, 'film.mp4')); await node(path.join(T, 'compose/sheet.cjs'), path.join(O, 'film.mp4'), path.join(O, 'check.jpg')); say('READY ' + path.join(O, 'film.mp4')); console.log('    now look at ' + path.join(O, 'check.jpg')); }
}
(async () => {
  if (cmd === 'doctor') return process.exit(doctor() ? 1 : 0);
  if (cmd === 'still') { const f = path.resolve(K.ROOT, A.out || 'build/hero.jpg'); fs.mkdirSync(path.dirname(f), { recursive: true }); return bpy(path.join(T, 'blender/still.py'), `file=${f}`, ...Object.keys(A).filter((k) => k !== 'out').map((k) => `${k}=${k === 'hero' ? path.resolve(K.ROOT, A[k]) : A[k]}`)); }
  if (cmd === 'example') { if (doctor()) stop('something is missing, see above'); A.w = A.w || '540'; A.n = A.n || '12'; return film('example/street-chase'); }
  const D = rest.find((x) => !x.includes('=')); if (!['film', 'draft', 'plan'].includes(cmd) || !D) return console.log(fs.readFileSync(__filename, 'utf8').split('\n').filter((l, i) => i < 7).join('\n'));
  if (cmd === 'film') return film(D); const d = path.resolve(K.ROOT, D); plan(d); if (cmd === 'plan') return;
  await bpy(path.join(d, 'shots.py'), `out=${path.join(d, 'build/draft')}`, `w=${A.w || 216}`, `n=${A.n || 6}`, `cut=${path.join(d, 'cut.json')}`, `t=${A.t || '.08,.3,.5,.7,.95'}`, ...['only', 'nowords'].filter((k) => k in A).map((k) => `${k}=${A[k]}`)); say('sheets in ' + path.join(d, 'build/draft'));
})();
