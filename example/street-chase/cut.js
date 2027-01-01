// cut.js: the plan of the film: which shot when, the sounds, the flat words. Everything sits on the beat of the music (BEAT = 0.4 s = 150 beats a minute).
// V = the words of the voice ({ words: [{ w, t, e }], end }) or empty; with a voice let the words lead the cuts: a: V.words[7].t - .05
module.exports = (V) => {
  const B = .4, L = [['hook', 3], ['side', 2, 'whip'], ['top', 2, 'push'], ['hunter', 2], ['jump', 4, 'push'], ['crash', 3, 'slam'], ['close', 2], ['more', 2, 'whipL']];      // [shot, beats, how it comes in]
  let t = 0; const S = L.map(([src, n, k]) => { const a = t; t = +(t + n * B).toFixed(4); return { src, a, z: t, in: k || 'cut' }; }), A = Object.fromEntries(S.map((s) => [s.src, s.a])), END = t;
  // sounds: [name, time, loudness, left-right, length, start inside the sound]: one for EVERY action
  const FX = [
    ['siren', 0, .30, .2, 3.2, .4], ['steps', 0, .7, 0, 1.15], ['paper', .1, .4], ['engine', -.35, .7, 0, 1.6], ['smash', A.hook + .62, 1.15], ['whoosh2', A.hook + .85, .6],
    ['whoosh1', A.side - .06, .6], ['steps', A.side, .9, 0, .8], ['swish', A.side + .30, .7, -.3], ['paper', A.side + .1, .7], ['swish', A.side + .62, .6, .3],
    ['whoosh3', A.top - .04, .6], ['skid', A.top + .05, .5, .3, .7], ['engine', A.top - .7, .8, 0, 1.5], ['steps', A.top, .4, 0, .8],
    ['engine', A.hunter - .5, 1.0, 0, 1.3, .2], ['skid', A.hunter + .22, .8, .5, .6], ['siren', A.hunter, .3, 0, .8, 1.4], ['land', A.hunter + .60, .7, .3],
    ['boing', A.jump - .02, .18], ['whoosh2', A.jump, .8], ['reverse', A.jump + .2, .5], ['heart', A.jump + .40, .9], ['heart', A.jump + .95, .9],
    ['crash', A.crash + .14, 1.25], ['explosion', A.crash + .16, 1.0, 0, 1.9], ['land', A.crash + .10, .6], ['steps', A.crash + .2, .6, 0, .9], ['whoosh2', A.crash + .42, .7, .2], ['slam', A.crash + .98, .9, -.2],
    ['skid', A.close, .25, 0, .25], ['swish', A.close + .18, .4], ['paper', A.close + .1, .3], ['pop2', A.close + .32, .35], ['siren', A.close + .44, .42, 0, 1.2, .7], ['scratch', A.close + .42, .22, 0, .3],
    ['whoosh1', A.more - .06, .6], ['skid', A.more + .04, .6, .5, .5], ['engine', A.more - .5, 1.0, 0, 1.3], ['squeak', A.more + .16, .3, 0, .2], ['steps', A.more + .28, .9, 0, .5]];
  // flat words (here none, the two words stand in the scene; see shots.py): { rows: [[{ s: 'GRAB', t: 1.2 }, { s: 'THE LOOT', t: 1.5, k: 1 }]], a: 1.2, b: 2.4 }
  return { BEAT: B, S, END, FX, SAY: [], COUNT: [], THUMB: A.jump + .9 };
};
