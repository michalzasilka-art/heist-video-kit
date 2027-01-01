# music.py: the instruments and the patterns of our music, made note by note with numpy (nothing is sampled from any song).   python music.py <film folder>  -> <film>/build/music.wav
#   The film folder has its own arrange.py: it says what plays when (drive, pulse, hit, riser, fill, cut). Without it a simple arrangement is made from the shots.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
H = os.path.abspath((sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])[0]); C = json.load(open(os.path.join(H, "cut.json"), encoding="utf8")); END = C["END"]; S = C["S"]; B = C.get("BEAT", 60 / 150); N = int((END + .5) * R); hz = lambda m: 440 * 2 ** ((m - 69) / 12)      # B = length of one beat in seconds
L = {k: np.zeros((N + R * 3, 2)) for k in ("drum", "bass", "gtr", "str", "brass", "fx")}; memo = {}
def once(f):
    def g(*a):
        k = (f.__name__, *[tuple(x) if isinstance(x, list) else x for x in a])
        if k not in memo: memo[k] = f(*a)
        return memo[k]
    return g
# --- drums
@once
def kick(): t = T(.30); f = 46 + 210 * np.exp(-t / .018); return fade(sat(np.sin(phase(f)) * np.exp(-t / .10) * 1.1 + .5 * high(noise(.30), 2500) * np.exp(-t / .003), 3.5), .0006)
@once
def snare(): t = T(.34); x = band(noise(.34), 700, 9000) * np.exp(-t / .075) + .9 * np.sin(phase(190 + 160 * np.exp(-t / .012))) * np.exp(-t / .055) + .35 * band(noise(.34), 1200, 6000) * np.exp(-t / .16); return fade(sat(x, 2.4), .0006, .03)
@once
def hat(d): return fade(high(noise(d + .04), 7600) * dec(d + .04, d * .45), .0006) * .6
@once
def taiko(m): t = T(1.1); f = hz(m) * (1 + 1.3 * np.exp(-t / .03)); return reverb(fade(sat(np.sin(phase(f)) * np.exp(-t / .22) + .35 * band(noise(1.1), 200, 2400) * np.exp(-t / .03), 2.2), .001, .1), 1.3, .35)
@once
def crash(): t = T(2.4); return pan(fade(high(noise(2.4), 4200) * np.exp(-t / .55), .001, .3), .2) * .5
# --- notes
def amp(x, k=9): y = np.tanh(high(x, 90) * k); y = np.tanh(band(y, 110, 4300, 2) * 1.6); return y + .35 * band(y, 1500, 3200, 1)
@once
def chug(m, d, mute):
    t = T(d); out = []
    for s in (-1, 1): x = sum(saw(hz(m + o + s * .05 + .03 * k), d) for k, o in enumerate((0, 7, 12))) / 3; e = np.exp(-t / (.045 if mute else .55)); y = amp(x * e); y = low(y, 1500 if mute else 4600, 1) * (np.exp(-t / .07) if mute else curve(d, (0, 1), (d * .8, .8), (d, 0))); out.append(fade(y, .001, .012))
    return np.stack(out, 1) * .5
@once
def sub(m, d): t = T(d); f = hz(m); x = np.sin(2 * np.pi * f * t) + .5 * sat(low(saw(f, d), 420), 3); return fade(x * curve(d, (0, 1), (d * .75, .85), (d, 0)), .002, .015)
@once
def spic(m, d, acc):
    t = T(d); x = 0
    for k, u in enumerate((-.11, -.04, .05, .12)): x = x + pan(saw(hz(m + u), d), (k - 1.5) * .5)
    e = np.minimum(1, t / .006) * np.exp(-t / (.085 if acc else .05)); return band(x, 260, 5200 if acc else 3400, 1) * e[:, None] * (.30 if acc else .19)
@once
def horns(ms, d, bite):
    t = T(d); x = 0
    for m in ms:
        for k, u in enumerate((-.10, 0, .09)): x = x + pan(saw(hz(m + u), d), (k - 1) * .8)
    f = low(x, 480) + low(x, 1100) * np.minimum(1, t / .03)[:, None] * .8 + low(x, 3600) * (np.exp(-t / bite) * np.minimum(1, t / .012))[:, None]; return fade(np.tanh(f * .16 * 6 / len(ms)), .004, .08) * curve(d, (0, 1), (d * .35, .72), (d, 0))[:, None]
@once
def bram(m, d): t = T(d); x = sum(saw(hz(m + o + u), d) for o in (0, 12, 19) for u in (-.12, .11)); y = np.tanh(low(x, 900) * .5 + low(x, 2600) * .35 * np.exp(-t / .25)); return reverb(fade(y * curve(d, (0, 1), (.12, .9), (d, 0)), .004, .2), 1.8, .35)
def riser(a, b, g=.5): d = b - a; t = T(d); put(L["fx"], pan(high(noise(d), 900) * (t / d) ** 2.4, np.sin(t * 9) * .5), a, g * .5); f = 180 * 2 ** (2.6 * (t / d) ** 1.5); put(L["fx"], np.tanh(low(saw(f), 3000) * 1.5) * (t / d) ** 2, a, g * .22)
P5 = [(0, 31), (0, 31), (-4, 27), (-2, 29)]                                                            # G G Eb F
OST = [0, 0, 3, 0, 7, 0, 8, 7, 0, 0, 3, 0, 10, 8, 7, 3]; OSTM = [0, 0, 4, 0, 7, 0, 9, 7, 0, 0, 4, 0, 12, 9, 7, 4]
CHUG = [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 2, 0, 2, 0]                                                # gallop: 1 = muted, 2 = open
def drive(a, b, drums=1, gtr=1, st=1, first=0, brass=1, crashes=1):
    """full speed: sixteenth notes; bars of four beats counted from a"""
    s16 = B / 4; n = int(np.ceil((b - a) / s16 - .1))
    for i in range(n):
        t = a + i * s16; q = i % 16; bar = i // 16; off, root = P5[(bar + first) % 4]
        if t >= b - .03: break
        if drums:
            if q in (0, 3, 6, 10): put(L["drum"], kick(), t, .95 * drums)
            if q in (4, 12): put(L["drum"], snare(), t, .80 * drums)
            if q in (7, 9, 15): put(L["drum"], snare(), t, .16 * drums)
            if q % 2 == 0: put(L["drum"], pan(hat(.10 if q % 4 == 2 else .035), .35), t, .32 * drums)
            if bar % 4 == 3 and q >= 12: put(L["drum"], taiko(43 - (q - 12) * 2), t, .5 * drums)
            if crashes and q == 0 and bar % 4 == 0: put(L["drum"], crash(), t, .5 * drums)
        if gtr and CHUG[q]: put(L["gtr"], chug(root + 12, min(s16 * (1.05 if CHUG[q] == 1 else 2.05), b - t), CHUG[q] == 1), t, .62 * gtr)
        if gtr and q % 2 == 0: put(L["bass"], sub(root, min(s16 * 1.9, b - t)), t, .52 * gtr)
        if st: O = OST if off == 0 else OSTM; m = 55 + off + O[q]; put(L["str"], spic(m, s16 * 1.5, q % 4 == 0), t, .85 * st); put(L["str"], spic(m + 12, s16 * 1.5, q % 4 == 0), t, .5 * st)
        if brass and q in (0, 6) and bar % 2 == 0: put(L["brass"], horns([m + off for m in (43, 50, 55, 58 if off == 0 else 59)], min(B * (1.4 if q == 0 else 2.2), b - t + .1), .10), t, .55 * brass)
def pulse(a, b, g=1, st=.6):
    """tension: strings and heart beat, no guitars"""
    s16 = B / 4
    for i in range(int((b - a) / s16)):
        t = a + i * s16; q = i % 16
        if st: put(L["str"], spic(43 + OST[q], s16 * 1.4, q % 4 == 0), t, st)
        if q in (0, 2): put(L["drum"], taiko(31), t, .55 * g * (1 if q == 0 else .6))
        if q % 4 == 0: put(L["bass"], sub(31, B * .8), t, .4 * g)
def hit(t, m=31, g=1.0, d=1.6): put(L["brass"], bram(m, d), t, .75 * g); put(L["drum"], taiko(31), t, 1.0 * g); put(L["drum"], crash(), t, .6 * g); put(L["drum"], kick(), t, g)
def fill(a, b, g=.7):
    s = B / 4; n = int(round((b - a) / s)); [(put(L["drum"], snare(), b - (n - i) * s, g * (.3 + .7 * i / n)), i % 2 == 0 and put(L["drum"], taiko(45 - i % 8), b - (n - i) * s, g * .6)) for i in range(n)]
A = {q["src"]: q["a"] for q in S}                                                                     # A["hook"] = when this shot starts
def cut(t, d=.05):                                                                                     # everything stops
    for k in L: i = int(t * R); m = int(d * R); L[k][i:i + m] *= np.linspace(1, 0, m)[:, None]; L[k][i + m:] = 0
p = os.path.join(H, "arrange.py")
if os.path.exists(p): exec(compile(open(p, encoding="utf8").read(), p, "exec"))
else: M = END * .55; hit(0); pulse(.1, M - 1, .8); riser(M - 1.4, M - .3); cut(M - .3); hit(M); drive(M, END)
x = L["drum"][:, 0]; e = np.abs(low(x, 95)); e = low(np.minimum(1, e * 2.0), 16, 1); duck = (1 - .5 * np.clip(e, 0, 1))[:, None]
mix = L["drum"] * .95 + L["bass"] * duck * .9 + reverb(L["gtr"], .7, .10)[:len(x)] * duck * .8 + reverb(L["str"], 1.3, .28)[:len(x)] * 1.1 + reverb(L["brass"], 1.6, .25)[:len(x)] * .8 + reverb(L["fx"], 1.2, .3)[:len(x)]
mix = np.tanh(mix * .85) * .92; mix = mix[:N]; os.makedirs(os.path.join(H, "build"), exist_ok=True); save(os.path.join(H, "build", "music.wav"), mix, .92); print("music", round(len(mix) / R, 2), "rms", round(float(np.sqrt((mix ** 2).mean())), 3), "nan", int(np.isnan(mix).sum()))
