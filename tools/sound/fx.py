# fx.py: all sound effects, made with numpy, nothing is downloaded.   python fx.py <folder> [name ...]   (only the missing ones are made; names = make these new)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
FX = {}
def fx(f): FX[f.__name__] = f; return f
@fx
def boom():
    d = 2.2; b = sine(curve(d, (0, 150), (.08, 62), (.5, 40), (d, 30))) * np.exp(-T(d) / .5); c = low(noise(d), 900) * np.exp(-T(d) / .16); k = high(noise(d), 1500) * np.exp(-T(d) / .015); return reverb(sat(1.1 * b + .8 * c + .5 * k, 2), 1.8, .22, 2500)
@fx
def slam():
    d = 1.0; b = sine(curve(d, (0, 190), (.05, 70), (d, 45))) * np.exp(-T(d) / .16); c = band(noise(d), 200, 2600) * np.exp(-T(d) / .05); w = sum(sine(f, d) * np.exp(-T(d) / t) for f, t in ((311, .06), (478, .05), (701, .03))); return reverb(sat(1.2 * b + .9 * c + .3 * w, 2.2), .9, .16)
@fx
def explosion():
    d = 4.0; t = T(d); body = low(noise(d), 1400) * np.exp(-t / .5) + low(noise(d), 260) * 3 * np.exp(-t / 1.0); sub = sine(curve(d, (0, 110), (.15, 48), (1.5, 30), (d, 24))) * np.exp(-t / .9) * 1.6; crack = high(noise(d), 1800) * np.exp(-t / .03) * 1.4; deb = np.zeros(len(t))
    for _ in range(70): i = int((.25 + rng.random() ** 1.6 * 2.6) * R); q = band(noise(.05), 500 + rng.random() * 1800, 5000) * dec(.05, .009); deb[i:i + len(q)] += q[:len(deb) - i] * rng.random() * .8
    return reverb(sat(norm(body + sub + crack) * 1.5, 3) + .35 * deb, 2.4, .25, 3000)
@fx
def thunder():
    d = 4.5; t = T(d); e = np.zeros(len(t))
    for a, b, g in ((0, .05, 1.2), (.09, .1, .9), (.24, .3, 1), (.7, .5, .7), (1.5, .8, .5), (2.4, .8, .25)): m = t >= a; e[m] += g * np.exp(-(t[m] - a) / b)
    x = low(noise(d), 420) * 2.4 * e + band(noise(d), 700, 5000) * np.exp(-t / .07) * 1.3 + band(noise(d), 1200, 7000) * np.exp(-np.abs(t - .1) / .03) * .8; return reverb(sat(norm(x) * 1.4, 2.4), 3, .3, 2200)
def whoosh(d, lo, hi, peak=.55, q=1.1, seed=1):
    t = T(d); f = lo + (hi - lo) * np.exp(-((t / d - peak) / .22) ** 2); return norm(slowband(np.random.default_rng(seed).standard_normal(len(t)), f, q)) * np.exp(-((t / d - peak) / .24) ** 2)
@fx
def whoosh1(): return fade(pan(whoosh(.45, 250, 3600), np.linspace(-.7, .7, int(.45 * R))))
@fx
def whoosh2(): return fade(pan(whoosh(.7, 160, 2200, .6, 1.0, 2), np.linspace(.7, -.7, int(.7 * R))))
@fx
def whoosh3(): return fade(pan(whoosh(.28, 500, 6000, .5, 1.3, 3), 0))
@fx
def pop(): d = .11; return fade(sine(curve(d, (0, 320), (.05, 980), (d, 1150))) * np.exp(-T(d) / .035), .002, .02)
@fx
def pop2(): d = .12; return fade(sine(curve(d, (0, 720), (.03, 420), (d, 260))) * np.exp(-T(d) / .03), .001, .02)
@fx
def plop(): d = .2; return fade(sine(curve(d, (0, 180), (.09, 620), (d, 900))) * np.sin(np.pi * T(d) / d) ** .7, .003, .03)
@fx
def click(): return fade(band(noise(.05), 900, 7000) * dec(.05, .004) + .4 * sine(1900, .05) * dec(.05, .006), .0005, .01)
@fx
def key(): return fade(add(band(noise(.09), 500, 4200) * dec(.09, .007), np.concatenate([np.zeros(int(.045 * R)), .5 * band(noise(.045), 700, 5000) * dec(.045, .006)]), .5 * sine(170, .09) * dec(.09, .012)), .0005, .01)
@fx
def scratch():
    d = .55; t = T(d); f = 900 + 2600 * np.abs(np.sin(2 * np.pi * 3.1 * t ** .8)) * np.interp(t, [0, .4, d], [1, .8, .1]); x = slowband(noise(d), f, 5) + .5 * saw(np.maximum(60, f * .22)) * .4; return fade(sat(norm(x) * np.interp(t, [0, .02, .16, .18, .2, .42, d], [0, 1, .9, .15, 1, .8, 0]), 2))
@fx
def riser():
    d = 4.0; t = T(d); u = t / d; n = slowband(noise(d), 300 * 24 ** u, 1.2); s = sum(saw(110 * 2 ** (2 * u) * (1 + k * .006)) for k in (-1, 0, 1)); s = low(s, 5000) * .25; g = u ** 1.7 * (1 - .45 * (np.sin(2 * np.pi * np.cumsum(3 + 15 * u ** 2) / R) > .2)); return fade(pan(norm(norm(n) + s) * g, .5 * np.sin(2 * np.pi * 1.3 * t)), .01, .01)
@fx
def reverse():
    d = 1.2; x = reverb(high(noise(.3), 2500) * dec(.3, .05), 1.1, .9)[:int(d * R)][::-1]; return fade(norm(x), .05, .003)
def vowel(f, form, d, breath=.03, seed=0, vib=5.3):
    g = np.random.default_rng(seed); t = T(d); f = f * (1 + .008 * np.sin(2 * np.pi * (vib + g.random()) * t + g.random() * 6)); p = phase(f) / 2 / np.pi; src = (1 - (p % 1)) ** 2 * 2 - .66 + breath * g.standard_normal(len(t)); y = 0
    for k in range(len(form)): F, q, a = form[k]; y = y + a * slowband(src, F, q)
    return y
@fx
def wow():
    d = 1.5; y = np.zeros((int(d * R), 2)); C = lambda *v: curve(d, *zip((0, .12, .5, .85, 1.2, d), v))
    for i in range(15):
        g = np.random.default_rng(40 + i); base = (145 if i % 3 == 0 else 235 if i % 3 == 1 else 320) * 2 ** (g.normal(0, 1.6) / 12); st = g.random() * .09; f = base * C(.9, 1.0, 1.34, 1.26, .92, .72); s = 1.0 if base < 200 else 1.13 if base < 290 else 1.25
        F1, F2, F3 = C(330, 380, 760, 740, 430, 330) * s, C(650, 750, 1180, 1120, 780, 650) * s, np.full(int(d * R), 2600.) * s; x = vowel(f, ((F1, 7, 1.0), (F2, 9, .6), (F3, 9, .22)), d, .05, i) * np.interp(T(d), [0, .1, .45, 1.0, 1.4, d], [0, .6, 1, .8, .1, 0]); put(y, pan(norm(x), g.uniform(-.8, .8)), st, .3)
    return reverb(norm(y), 1.4, .3)
@fx
def choir():
    d = 2.6; y = np.zeros((int(d * R), 2)); one = lambda v: np.full(int(d * R), float(v))
    for i, m in enumerate((60, 64, 67, 72, 76, 79, 84)):
        for k in range(2): f = one(440 * 2 ** ((m - 69) / 12) * (1 + (k - .5) * .008)); x = vowel(f, ((one(800), 6, 1), (one(1250), 8, .6), (one(2900), 8, .35), (one(3600), 8, .2)), d, .04, i * 2 + k, 5) * np.interp(T(d), [0, .25, 1.6, d], [0, 1, .9, 0]); put(y, pan(norm(x), (i - 3) / 4 * (1 if k else -1)), 0, .25)
    sh = sum(sine(2093 * r, d) * np.exp(-T(d) / .9) * .08 for r in (1, 1.5, 2, 3.01)); return reverb(add(norm(y), sh), 2.6, .5, 8000)
@fx
def sad():
    out = np.zeros((int(2.6 * R), 2)); t0 = 0
    for m, d in ((58, .34), (57, .34), (56, .34), (55, 1.2)):
        t = T(d); f = 440 * 2 ** ((m - 69) / 12) * (1 + (.03 if d > 1 else .004) * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t / .2)); wah = 500 + 900 * np.minimum(1, t / .08) * (1 - .55 * t / d) * (1 + (.35 * np.sin(2 * np.pi * 5.6 * t) if d > 1 else 0)); x = slowband(saw(f), wah, 2) + .4 * low(saw(f), 900); put(out, fade(norm(x), .02, .06), t0, .8); t0 += d + .02
    return reverb(out, 1, .15)
@fx
def alarm():
    d = 1.6; t = T(d); f = np.where((t % .4) < .2, 780, 590); x = sat(np.sin(phase(f)) + .4 * np.sin(phase(2 * f)), 3); return reverb(fade(band(x, 300, 4200), .01, .05), 1.2, .25)
@fx
def siren():
    d = 4; t = T(d); f = 640 + 520 * (.5 - .5 * np.cos(2 * np.pi * 1.35 * t)); x = sat(np.sin(phase(f)) + .3 * np.sin(phase(2 * f)), 2); return reverb(fade(pan(band(x, 400, 3000), .5 * np.sin(2 * np.pi * .35 * t)), .3, .6), 2, .35)
@fx
def rain():
    d = 8; x = np.stack([band(noise(d), 700, 9000, 1) * .5 + low(noise(d), 500) * .4 for _ in range(2)], 1)
    for _ in range(900): i = int(rng.random() * (d - .03) * R); q = band(noise(.012), 2500, 9000) * dec(.012, .002); x[i:i + len(q), rng.integers(2)] += q * rng.random() * 1.6
    return norm(x, .6)
@fx
def wind(): d = 8; t = T(d); return norm(np.stack([slowband(noise(d), 380 + 230 * np.sin(2 * np.pi * (.17 + .05 * c) * t + c) + 90 * np.sin(2 * np.pi * .6 * t), 2.2) for c in range(2)], 1), .6)
@fx
def rummage():
    d = 1.5; y = np.zeros((int(d * R), 2))
    for _ in range(26): m = rng.uniform(350, 2600); q = sum(sine(m * r, .14) * dec(.14, .03 / r) for r in (1, 1.47, 2.09, 2.83)) + .6 * band(noise(.14), 600, 6000) * dec(.14, .02); put(y, pan(fade(q), rng.uniform(-.7, .7)), rng.random() * 1.3, rng.uniform(.15, .5))
    return reverb(norm(y), .6, .12)
@fx
def dig():
    y = np.zeros((int(2.4 * R), 2)); t0 = 0; i = 0
    while t0 < 2.15: q = band(noise(.11), 300 + 200 * (i % 3), 3200) * np.interp(T(.11), [0, .02, .06, .11], [0, 1, .5, 0]); put(y, pan(q, (-.4, .4)[i % 2]), t0, .6); put(y, sine(curve(.08, (0, 210), (.08, 110))) * dec(.08, .02), t0 + .01, .5); t0 += .105; i += 1
    return norm(y)
@fx
def clang(): d = 1.1; return reverb(fade(sum(sine(f, d) * np.exp(-T(d) / t) * g for f, t, g in ((523, .3, .6), (1187, .22, .8), (1893, .16, .6), (2741, .1, .5), (3920, .06, .4))) + band(noise(d), 1000, 7000) * np.exp(-T(d) / .008)), 1.2, .2)
@fx
def fuse(): d = 2; return fade(pan(high(noise(d), 3000) * (.4 + .6 * (np.random.default_rng(3).random(int(d * R) // 480 + 1).repeat(480)[:int(d * R)])), np.linspace(-.4, .4, int(d * R))), .02, .05)
@fx
def beep(): d = .09; return fade(sat(sine(1320, d), 2), .002, .01)
@fx
def rocket(): d = 2.4; t = T(d); x = low(noise(d), 1500) * np.interp(t, [0, .1, 1.2, d], [0, 1, .7, 0]) + .5 * sine(curve(d, (0, 300), (1.2, 1500), (d, 2600))) * np.interp(t, [0, .2, 1.4, d], [0, .5, .5, 0]); return reverb(sat(norm(x), 2), 1.5, .2)
@fx
def flush(): d = 1.6; t = T(d); return fade(norm(slowband(noise(d), 500 + 350 * np.sin(2 * np.pi * 4 * t) + 700 * t / d, 1.6) * np.interp(t, [0, .1, 1, d], [0, 1, .8, 0])))
@fx
def squeak():
    y = np.zeros(int(2.4 * R))
    for i in range(6): f = 1500 + 500 * (i % 2); d = .2; q = sine(curve(d, (0, f), (.1, f * 1.25), (d, f * .95))) * np.sin(np.pi * T(d) / d) * .5; k = int(i * .4 * R); y[k:k + len(q)] += q
    return reverb(add(y, .5 * band(noise(2.4), 120, 700) * (.6 + .4 * np.sin(2 * np.pi * 5 * T(2.4)))), .8, .12)
@fx
def whistle():
    y = np.zeros(int(2.5 * R)); t0 = 0
    for m, d in ((79, .18), (76, .18), (72, .18), (76, .18), (79, .36), (81, .18), (79, .18), (76, .36), (74, .18), (76, .4)): t = T(d); f = 440 * 2 ** ((m - 69) / 12) * (1 + .012 * np.sin(2 * np.pi * 6 * t)) * np.interp(t, [0, .03], [.96, 1]); q = fade(np.sin(phase(f)) + .04 * band(noise(d), 1000, 6000), .015, .03); k = int(t0 * R); y[k:k + len(q)] += q[:len(y) - k]; t0 += d
    return reverb(y * .6, 1.2, .2)
@fx
def boing(): d = .6; t = T(d); return fade(sat(np.sin(phase(170 + 260 * t / d + 70 * np.sin(2 * np.pi * 17 * t) * np.exp(-t / .2))) * np.exp(-t / .25), 2))
@fx
def land(): d = .4; return fade(sine(curve(d, (0, 130), (.06, 60), (d, 45))) * np.exp(-T(d) / .08) + .6 * band(noise(d), 200, 2200) * np.exp(-T(d) / .04))
@fx
def coins():
    y = np.zeros((int(1.8 * R), 2))
    for i in range(34): m = rng.uniform(2300, 4800); d = .3; put(y, pan(fade(sum(sine(m * r, d) * dec(d, .05 / r) for r in (1, 1.52, 2.31))), rng.uniform(-.8, .8)), rng.random() ** 1.4 * 1.4, rng.uniform(.1, .35))
    return reverb(norm(y), .9, .15)
@fx
def kaching(): d = .9; b = lambda t0: np.concatenate([np.zeros(int(t0 * R)), sum(sine(f, d) * dec(d, .22) * g for f, g in ((2093, .6), (3136, .5), (4186, .3), (5274, .15)))]); return reverb(add(b(.12), .7 * b(.2), np.pad(band(noise(.1), 800, 6000) * dec(.1, .02), (0, 100))), 1, .2)
@fx
def bell(): d = 1.6; return reverb(fade(sum(sine(1568 * r, d) * dec(d, .5 / r) * g for r, g in ((1, 1), (2.01, .5), (3.02, .3), (4.2, .2)))), 1, .2)
@fx
def button(): return add(slam()[:int(.5 * R)] * .7, np.pad(click(), (0, 2000)))
@fx
def ding(): d = .7; return reverb(fade(sine(1760, d) * dec(d, .15) + .5 * sine(2637, d) * dec(d, .12)), .8, .15)
@fx
def tada():
    y = np.zeros((int(2 * R), 2))
    for t0, d, ch in ((0, .14, (60, 64, 67)), (.17, 1.4, (60, 64, 67, 72, 76))):
        for m in ch: f = 440 * 2 ** ((m - 69) / 12); q = low(sum(saw(f * (1 + k * .004), d) for k in (-1, 0, 1)), 3800) * np.interp(T(d), [0, .02, d * .6, d], [0, 1, .7, 0]); put(y, q, t0, .12)
    return reverb(norm(y), 1.6, .25)
@fx
def crowd():
    d = 3; y = np.zeros((int(d * R), 2))
    for i in range(12): g = np.random.default_rng(90 + i); b = g.uniform(180, 420); q = vowel(b * curve(d, (0, 1), (.3, 1.3), (1.5, 1.25), (d, 1.0)) * (1 + .02 * np.sin(2 * np.pi * g.uniform(3, 7) * T(d))), ((np.full(int(d * R), 780. * g.uniform(.9, 1.2)), 5, 1), (np.full(int(d * R), 1300. * g.uniform(.9, 1.2)), 6, .6)), d, .2, i) * np.interp(T(d), [0, .2, 1.8, d], [0, 1, .8, 0]); put(y, pan(norm(q), g.uniform(-1, 1)), g.random() * .1, .3)
    c = np.zeros((int(d * R), 2))
    for _ in range(260): put(c, pan(band(noise(.02), 900, 5000) * dec(.02, .004), rng.uniform(-1, 1)), rng.random() ** .8 * 2.8, rng.uniform(.1, .4))
    return reverb(add(norm(y), c * .5), 1.6, .3)
@fx
def quack():
    d = .22; return fade(norm(slowband(saw(curve(d, (0, 300), (.06, 340), (d, 230))), curve(d, (0, 900), (.08, 1500), (d, 1000)), 4) * np.interp(T(d), [0, .02, .15, d], [0, 1, .8, 0])))
@fx
def crickets():
    d = 1.6; t = T(d); return fade(sine(4300, d) * (np.sin(2 * np.pi * 34 * t) > 0) * ((t % .5) < .22) * .5, .02, .05)
@fx
def steps():
    y = np.zeros((int(1.6 * R), 2))
    for i in range(8): put(y, pan(sine(curve(.07, (0, 190), (.07, 90))) * dec(.07, .02) + .4 * band(noise(.07), 800, 3000) * dec(.07, .008), (-.3, .3)[i % 2]), i * .2, .7)
    return y
# ---- street, car, money
@fx
def skid():
    """tyres that scream"""
    d = 1.1; t = T(d); f = 1250 * (1 + .10 * np.sin(2 * np.pi * 7 * t) + .04 * low(noise(d), 30) * 20) * np.interp(t, [0, .15, .8, d], [.86, 1.05, .92, .70]); x = sum(slowband(noise(d), np.clip(f * k, 200, 7000), 16) * g for k, g in ((1, 1), (1.52, .6), (2.3, .3))) + .25 * band(noise(d), 300, 1400); return reverb(fade(sat(norm(x), 1.8) * np.interp(t, [0, .04, .7, d], [0, 1, .8, 0]), .005, .1), .8, .14)
@fx
def engine():
    """a motor that drives past: louder, then deeper"""
    d = 2.6; t = T(d); f = np.interp(t, [0, 1.1, 1.5, d], [74, 128, 96, 62]) * (1 + .01 * np.sin(2 * np.pi * 11 * t)); x = low(saw(f) + .8 * saw(f * .5) + .4 * saw(f * 1.51), 900) * (1 + .5 * np.sin(phase(f * .25))) + .3 * band(noise(d), 200, 2500); return fade(pan(sat(norm(x), 2.2) * np.interp(t, [0, 1.0, 1.35, d], [.15, .9, 1, .1]), np.interp(t, [0, 1, 1.5, d], [-.5, -.3, .5, .7])), .05, .3)
@fx
def crash():
    """metal and glass: two cars"""
    d = 1.9; t = T(d); y = sat(1.3 * sine(curve(d, (0, 140), (.08, 52), (d, 34))) * np.exp(-t / .2) + band(noise(d), 150, 3200) * np.exp(-t / .09) * 1.2, 2.4); z = np.zeros((int(d * R), 2)); put(z, y, 0)
    for f, k, g in ((233, .30, .4), (411, .25, .4), (737, .18, .35), (1310, .12, .25), (2150, .08, .2)): put(z, sine(f, d) * np.exp(-t / k) * g, 0)
    for _ in range(60): q = sum(sine(rng.uniform(2600, 7600), .12) * dec(.12, .018) for _ in range(2)); put(z, pan(fade(q, .0008), rng.uniform(-.8, .8)), .03 + rng.random() ** 2 * 1.3, rng.uniform(.03, .14))
    return reverb(z, 1.4, .2)
@fx
def smash():
    """big letters or a wall that break into pieces"""
    d = 1.3; z = np.zeros((int(d * R), 2)); put(z, slam()[:int(d * R)], 0, 1)
    for _ in range(26): m = rng.uniform(160, 520); q = sine(m, .16) * dec(.16, .03) + .5 * band(noise(.16), 500, 4200) * dec(.16, .014); put(z, pan(fade(q, .001), rng.uniform(-.7, .7)), .04 + rng.random() ** 1.5 * .9, rng.uniform(.1, .4))
    return reverb(z, .8, .14)
@fx
def paper():
    d = .8; y = np.zeros((int(d * R), 2))
    for _ in range(22): k = rng.uniform(.02, .06); put(y, pan(fade(band(noise(k), 1800, 9000) * np.sin(np.pi * T(k) / k), .002, .004), rng.uniform(-.8, .8)), rng.random() * (d - .07), rng.uniform(.15, .6))
    return norm(y)
@fx
def swish(): return fade(pan(whoosh(.2, 700, 5200, .5, 1.2, 5), 0))
@fx
def shot(): d = .7; t = T(d); return reverb(fade(sat(high(noise(d), 900) * np.exp(-t / .018) * 1.5 + low(noise(d), 700) * np.exp(-t / .06) + sine(curve(d, (0, 190), (.05, 60), (d, 40))) * np.exp(-t / .07), 3), .0005, .05), 1.3, .22, 3500)
@fx
def glass():
    d = 1.2; y = np.zeros((int(d * R), 2)); put(y, band(noise(.05), 2500, 9000) * dec(.05, .01), 0)
    for _ in range(50): q = sine(rng.uniform(2400, 8200), .2) * dec(.2, rng.uniform(.01, .05)); put(y, pan(fade(q, .0006), rng.uniform(-.9, .9)), rng.random() ** 2 * .8, rng.uniform(.05, .3))
    return reverb(y, .9, .15)
@fx
def heart():
    y = np.zeros(int(.9 * R))
    for a, g in ((0, 1), (.17, .7)): q = sine(curve(.18, (0, 78), (.18, 44))) * dec(.18, .05) * g; i = int(a * R); y[i:i + len(q)] += q
    return low(y, 300)
@fx
def zap(): d = .5; t = T(d); return reverb(fade(sat(saw(90 + 1400 * np.exp(-t / .05)) * (rng.random(len(t)) > .3) * np.exp(-t / .12) + high(noise(d), 3000) * np.exp(-t / .05), 2.5)), .9, .2)
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; D = os.path.abspath(A[0] if A else "fx"); os.makedirs(D, exist_ok=True)
    for n in A[1:] or [n for n in FX if not os.path.exists(os.path.join(D, n + ".wav"))]:
        rng.bit_generator.state = np.random.default_rng(sum(map(ord, n))).bit_generator.state; x = FX[n](); save(os.path.join(D, n + ".wav"), x, .92); print(n, round(len(x) / R, 2), "s", flush=True)
