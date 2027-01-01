// character.cjs: who is the hero? Writes character.json; the hero, the 3D words, the flat words and the bag take their colours from it.
//   node tools/character.cjs                       shows the hero of now
//   node tools/character.cjs green | blue          the two ready heroes
//   node tools/character.cjs new name=Gold mask=#FFB020 [tie=#..] [letters=#..] [suit=#..] [shirt=#..] [notes="calm, always puts his tie right"]
const fs = require('fs'), path = require('path'), K = require('./config.cjs'), F = path.join(K.ROOT, 'character.json'), [, , who, ...rest] = process.argv, P = K.json(path.join(K.ROOT, 'characters.json')), A = K.args(rest), hex = (s) => /^#?[0-9a-f]{6}$/i.test(s || '') ? '#' + s.replace('#', '').toUpperCase() : null;
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255), lin = (v) => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, light = (h) => { const [r, g, b] = rgb(h).map(lin); return .2126 * r + .7152 * g + .0722 * b; };
const brighter = (h) => { for (let k = 0; k <= 1; k += .04) { const c = '#' + rgb(h).map((v) => Math.round((v + (1 - v) * k) * 255).toString(16).padStart(2, '0')).join('').toUpperCase(); if (light(c) >= .34) return c; } return '#FFFFFF'; };      // letters must be readable on a dark street
if (!who) { console.log(fs.readFileSync(F, 'utf8')); process.exit(); }
let c; if (P[who]) c = { preset: who, ...P[who], notes: A.notes || '' };
else if (who === 'new') { for (const k of ['mask', 'tie', 'letters', 'suit', 'shirt']) if (k in A && !hex(A[k])) { console.error(`${k}=${A[k]} is not a colour like #FFB020`); process.exit(1); } if (!A.mask) { console.error('mask=#RRGGBB is missing'); process.exit(1); } const m = hex(A.mask); c = { preset: 'new', name: A.name || 'New', mask: m, tie: hex(A.tie) || m, letters: hex(A.letters) || brighter(m), suit: hex(A.suit) || '#1A1B22', shirt: hex(A.shirt) || '#F1F4FA', notes: A.notes || '' }; if (light(m) < .05) console.log('Careful: this mask is very dark, it gets lost on the black head.'); if (light(c.letters) < .2) console.log('Careful: dark letters are hard to read.'); }
else { console.error(`unknown hero "${who}": ${Object.keys(P).join(', ')} or new`); process.exit(1); }
fs.writeFileSync(F, JSON.stringify(c, null, 2) + '\n'); console.log(JSON.stringify(c)); console.log('Look at him: node tools/make.cjs still');
