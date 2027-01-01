# mix.py: voice + sounds + music by cut.json -> <film>/build/mix.wav.   python mix.py <film folder> <folder with the sounds>
#   FX in cut.json: [name, time, loudness, left-right -1..1, length, start inside the sound]. The voice is optional (voice/v.wav + voice/words.json). Music and sounds step back under every spoken word.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; H, X = os.path.abspath(a[0]), os.path.abspath(a[1]); C = json.load(open(os.path.join(H, "cut.json"), encoding="utf8")); END = C["END"]; N = int(round(END * R)); V, F = np.zeros((N, 2)), np.zeros((N, 2)); cache = {}
def sound(n):
    for p in (os.path.join(H, "sounds", n + ".wav"), os.path.join(X, n + ".wav")):      # own sounds of the film come first
        if os.path.exists(p): cache[n] = cache[n] if n in cache else load(p); return cache[n]
    raise SystemExit(f'Error: no sound "{n}" (see tools/sound/fx.py)')
for q in C["FX"]:
    n, t, g, lr, d, o = (list(q) + [1, 0, None, 0][len(q) - 2:])[:6]; x = sound(n)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    if t >= END: continue
    x = x[int(o * R):] * np.array([1 - max(0, lr), 1 + min(0, lr)]) * 1.15 if lr else x[int(o * R):]; x = fade(x[:int(d * R)], .002, min(.15, d * .5)) if d else x; put(F, x, t, g)
p = os.path.join(H, "build", "music.wav"); M = load(p)[:N] if os.path.exists(p) else np.zeros((N, 2)); M = np.vstack([M, np.zeros((max(0, N - len(M)), 2))]); sm = lambda x, s: np.convolve(x, np.ones(max(1, int(s * R))) / max(1, int(s * R)), "same")
vf = os.path.join(H, "voice", "v.wav"); on = np.zeros(N); talk = os.path.exists(vf)
if talk:
    VO = load(vf); VO = np.repeat(VO, 2, 1) if VO.shape[1] == 1 else VO; import wave; r0 = wave.open(vf).getframerate()
    if r0 != R: k = np.arange(int(len(VO) * R / r0)) * r0 / R; VO = np.stack([np.interp(k, np.arange(len(VO)), VO[:, c]) for c in (0, 1)], 1)      # other sample rates are fine
    VO = VO * (.16 / max(1e-6, np.sqrt(np.mean(VO[np.abs(VO) > .02] ** 2)))) if (np.abs(VO) > .02).any() else VO; put(V, VO, C.get("VOICE", 0)); e = np.sqrt(sm(V[:, 0] ** 2, .025)); V = V * (np.minimum(1, .13 / np.maximum(e, 1e-4)) ** .5)[:, None]; V = high(V, 70); V = V + .22 * band(V, 2800, 7000, 1); V = np.tanh(V * 2.3) / np.tanh(2.3)      # studio voice: even loudness, a little air
    on = np.clip(sm(np.clip(sm(np.abs(V).max(1), .03) / .05, 0, 1), .22) * 1.4, 0, 1)
ms, fx = (.28 * (1 - .74 * on), .40 * (1 - .80 * on)) if talk else (np.full(N, .42), np.full(N, .62)); mb, fb = M * ms[:, None], F * fx[:, None]; y = np.tanh((V * .92 + fb + mb) * 1.12) / np.tanh(1.12 * 1.15); y = fade(y, .002, .03)
os.makedirs(os.path.join(H, "build"), exist_ok=True); save(os.path.join(H, "build", "mix.wav"), np.clip(y, -.985, .985)); db = lambda x: round(20 * float(np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1); print("mix", round(END, 2), "s, dB: all", db(y), "music", db(mb), "sounds", db(fb), "voice", db(V) if talk else "none", "broken samples", int(np.isnan(y).sum()))
if talk:
    i = on > .8; k = db(V[i] * .92) - db(mb[i] + fb[i]) if i.any() else 99; print("while he speaks the voice is", round(k, 1), "dB over the rest" + ("" if k > 8 else "  Warning: under 8 dB, make sounds quieter under the words"))
