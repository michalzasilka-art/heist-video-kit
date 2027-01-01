# shots.py: the pictures of the example "street chase": a street of boxes, the hero, police, two words that stand in the scene.
#   node tools/make.cjs draft example/street-chase        small sheets, one for each shot
#   Every shot: a function move(t, u) that puts EVERYTHING in its place for the time t, then F.shoot(name, length, move).
#   The hero runs to -Z. Camera: F.look(eye, to, angle, roll, shake, t). z grows behind him.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "blender")); from fxkit import *
CUT = json.load(open(ARG.get("cut", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cut.json")), encoding="utf8")); D = {s["src"]: round(s["z"] - s["a"], 4) for s in CUT["S"]}
F = Film(exposure=.30); evening(F); street(F, -240, 190, lit=6); F.near = .8; X = Fx(F); K3 = three(F)
clutter(F, [("crate", 15.8, -18, 12), ("crate", 15.6, -21.4, -8), ("crate", -16, 12, 20), ("bin", -16, -30, 0), ("bin", -15.8, 30, 0), ("hydrant", 15, 6, 0), ("hydrant", -15, -52, 0), ("crate", 16, -60, 30), ("bin", 16, 40, 0), ("cone", 9.5, -62, 0), ("cone", 11, -58, 20), ("barrier", -9.2, -70, 8)])
A = hero(F); BG = bag(F); onback(A, BG); G = [officer(F, f"Officer{i}") for i in range(2)]; C = [Car(F).siren() for _ in range(4)]; HL = C[0].beams(4000)
clear = lambda: wipe(F, X, lambda: away(A, *G), lambda: [c.away() for c in C]); clear(); RUN = 28      # studs a second
def runs(A, t, at, yaw=0, look="Hips:0,0,0", f=2.7, tilt=(0, 0), ph=0): act(A, t, [(0, 0, look)], add=run(t + ph, f)); place(A, at, yaw, tilt)
def notes(z, t0=-.8, t1=1.2, n=60, seed=1, v=RUN, **k): return Money(F, lambda T: (0, 4.4, z(T) + 1.5), t0, t1, n=n, vel=lambda T: (0, 0, -v), seed=seed, **{**dict(spread=5, up=(4, 12), carry=.35, size=(.5, .85), life=1.5), **k})

if on("hook"):      # he runs at the lens, the police car breaks through the word
    HIT = .62; w1 = Word(F, "RUN!", at=(3.4, 0, 22), width=15.5, yaw=180, style="cond", t0=-1, t1=HIT, smash=(0, 16, -46), depth=.24, seed=3); M_ = notes(lambda T: 18 - RUN * T, n=70, seed=2); cz = lambda t: 30 - (75 * (t - HIT) if t < HIT else 46 * (t - HIT)); dust(X, (0, .5, 22), HIT, 5, 20, (.8, 1.9), (8, 24)); X.burst(["Spark"], (0, 2, 21), HIT, n=26, speed=(20, 60), size=(.3, .7), life=(.25, .6), g=40, axis=(0, .5, -1), cone=70, seed=4)
    def hook(t, u):
        z = 18 - RUN * t; x = track(t, [(0, -7.8), (.3, -6.0), (.6, -3.6), (.85, -1.6), (1.2, -.8)], lin); runs(A, t, (x, 0, z), -14 * (1 - ease(t, .6, .8)), "Head:0,%.1f,0" % (34 * bump(t, .5, .95))); C[0].put((0, 0, cz(t)), 0, 1.5 + 3 * jolt(t, HIT, 1, 6), 0, 75 * t, 0, t); C[1].put((-5.5, 0, cz(t) + 26), 0, 0, 0, 70 * t, 0, t); w1(t); M_.set(t); X.set(t)
        e = (track(t, [(0, -2.6), (1.2, -3.4)]), 1.5, track(t, [(0, -12), (.6, -14), (1.2, -25)], lin)); K3((x, 0, z), e, 4200); F.look(e, (0, track(t, [(0, 5.6), (.6, 5.4), (1.2, 4.2)]), 10), track(t, [(0, 60), (1.2, 64)]), roll=track(t, [(0, -5), (1.2, 4)]), shake=.05 + jolt(t, HIT, .9, 6), t=t)
    F.shoot("hook", D["hook"], hook); clear()
if on("side"):      # beside him: two hands grab at the bag
    M_ = notes(lambda T: -8 - RUN * T, n=56, seed=5, spread=3, up=(2, 8))
    def side(t, u):
        z = -8 - RUN * t; runs(A, t, (0, 0, z), 0, "Head:0,%.1f,0" % (46 * bump(t, .25, .8)))
        for i, g in enumerate(G):
            d = (5.4, 9.2)[i] - 1.3 * bump(t, .1 + .25 * i, .5 + .25 * i); act(g, t, [(0, 0, "ArmR:86,0,-6/ForeR:6,0,0/ArmL:80,0,6/ForeL:10,0,0/Head:6,0,0/Hips:-8,0,0")], add={k: v for k, v in run(t + .13 * (i + 1), 2.8, 16).items() if not k.startswith(("Arm", "Fore"))}); place(g, ((-.9, 1.1)[i], 0, z + d), 0)
        M_.set(t); cz = z + track(t, [(0, 4.2), (.35, 1.8), (.8, .4)]); e = (track(t, [(0, 14), (.8, 11.5)]), track(t, [(0, 2.0), (.8, 2.6)]), cz - 1.5); K3((0, 0, z), e, 4000); F.look(e, (0, 3.6, cz), track(t, [(0, 56), (.8, 50)]), roll=track(t, [(0, 7), (.8, -3)]), shake=.10, t=t)
    F.shoot("side", D["side"], side); clear()
if on("top"):      # from above: the cars close in
    M_ = notes(lambda T: 26 - RUN * T, n=46, seed=7, up=(6, 18)); xh = lambda t: 4.6 * sin(t * 5.2 + .4); xc = lambda t: 4.2 * sin((t - .16) * 5.2 + .4); smoke(X, lambda T: (xc(T) + 2.8, .8, 26 - RUN * T + 23), .0, .8, 26, 8, (.7, 1.6)); smoke(X, lambda T: (xc(T) - 2.8, .8, 26 - RUN * T + 23), .0, .8, 26, 9, (.7, 1.6))
    def top(t, u):
        z = 26 - RUN * t; runs(A, t, (xh(t), 0, z), -22 * cos(t * 5.2 + .4)); st = cos((t - .16) * 5.2 + .4); C[0].put((xc(t), 0, z + track(t, [(0, 19), (.8, 13.5)])), -16 * st, 0, 0, 60 * t, -24 * st, t); C[1].put((-xc(t) * .9, 0, z + 34), 12 * st, 0, 0, 60 * t, 20 * st, t); M_.set(t); X.set(t)
        K3((xh(t), 0, z), (0, 30, z - 10), 3200); F.look((track(t, [(0, 5), (.8, -3)]), track(t, [(0, 40), (.8, 33)]), z + 7.5), (track(t, [(0, 5), (.8, -3)]), 0, z + 5.5), 54, roll=track(t, [(0, 16), (.8, -14)]), shake=.10, t=t)
    F.shoot("top", D["top"], top); clear()
if on("hunter"):      # from the police car: the way ahead is closed
    ZB = -46; smoke(X, lambda T: (16 - 16 * out(T, 0, .6), .8, ZB + 3), .05, .7, 30, 12, (1, 2.2)); M_ = notes(lambda T: 6 - RUN * T, n=16, seed=11, up=(2, 7), life=.7)
    def hunter(t, u):
        z = 4 - RUN * t; zc = z + track(t, [(0, 17), (.8, 11.5)]); runs(A, t, (1.4 * sin(t * 5), 0, z)); k = out(t, 0, .62); C[0].put((0, 0, zc), 0, 0, 0, 60 * t, 3 * sin(t * 9), t); C[1].put((24 - 24 * k, 0, ZB), 90 - 16 * (1 - k), 0, -4 * (1 - k) + 3 * jolt(t, .62, 1, 8), 30 * k, -18 * (1 - k), t); M_.set(t); X.set(t)
        e = (-.5, 7.5, zc + 3.4); K3((0, 0, z), e, 3200); F.look(e, (track(t, [(0, .8), (.35, 2.2), (.8, 0)]), 3.1, zc - 17), track(t, [(0, 62), (.8, 56)]), roll=track(t, [(0, -3), (.8, 3)]), shake=.16 + jolt(t, .60, .25, 8), t=t)
    F.shoot("hunter", D["hunter"], hunter); clear()
if on("jump"):      # slow motion over the car that stands across the road: the peak of the film
    ZB = -46; s_ = lambda t: .30 * t + .10 * (1 - math.exp(-t * 6)) + .16 * into(t, 1.15, 1.6); M_ = notes(lambda T: ZB + 9 - RUN * T, -.5, .5, n=90, seed=14, spread=8, up=(8, 20), life=2.4, g=7); w2 = W_(F, "TOO SLOW!", .5, .17, 30, .90, .8, style="cond", color="key", t0=.34, t1=1.52, how="slam", lock=.985)
    def jump(t, u):
        s = s_(t); k = clamp(s / .74); z = ZB + 9.4 - 20 * k; y = 1.4 + 6.1 * 4 * (k * .86 + .07) * (1 - (k * .86 + .07)); act(A, t, [(0, 0, "Hips:-14,0,0/LegR:74,0,10/ShinR:-30,0,0/LegL:-24,0,-10/ShinL:-50,0,0/ArmR:150,0,34/ForeR:14,0,0/ArmL:60,0,-62/ForeL:24,0,0/Head:0,-18,0"), (.35, .7, "Hips:-4,10,6/LegR:96,0,16/ShinR:-64,0,0/LegL:74,0,-20/ShinL:-88,0,0/ArmR:120,0,64/ForeR:10,0,0/ArmL:96,0,-70/ForeL:10,0,0/Head:-6,-30,8"), (1.1, .45, "Hips:-10,0,0/LegR:34,0,10/ShinR:-20,0,0/LegL:20,0,-10/ShinL:-34,0,0/ArmR:70,0,80/ArmL:60,0,-80/Head:8,0,0")], add={"Tie": np.array([46 + 12 * sin(t * 7), 0, 8 * sin(t * 5)]), "TieLow": np.array([22 * sin(t * 7 - .8), 0, 0])}); place(A, (0, y, z), 0)
        C[1].put((0, 0, ZB), 90, 0, 0, 0, 0, t); C[0].put((0, 0, ZB + 44 - 34 * s), 0, 0, 0, 60 * s, 0, t); M_.set(s); w2(t); a = math.radians(track(t, [(0, -48), (1.6, 34)], lambda t, a, b: mix(lin(t, a, b), ease(t, a, b), .5))); r = track(t, [(0, 17), (.8, 14.5), (1.6, 16)]); e = (r * sin(a), track(t, [(0, 3.2), (.8, 4.2), (1.6, 3.4)]), z - r * cos(a)); K3((0, y, z), e, 4600); F.look(e, (0, y + track(t, [(0, 2.6), (.5, 4.0), (1.6, 3.6)]), z), track(t, [(0, 56), (.5, 50), (1.6, 54)]), roll=track(t, [(0, -9), (1.6, 7)]), shake=.02, t=t)
    F.shoot("jump", D["jump"], jump); clear()
if on("crash"):      # the hunter hits the other car and flies; he runs on
    ZB, TH = -46, .14; X.boom((1.5, 5.6, ZB + 1), TH, 10, seed=21, sparks=60, clods=18, floor=.2, axis=(0, .9, -.1), cone=120, sz=.85, dark=.7); dust(X, (3, .4, ZB - 19.5), .98, 23, 22, (1, 2.3), (8, 26)); M_ = Money(F, (0, 6, ZB - 6), -.1, .8, n=60, spread=12, up=(6, 20), seed=25, life=1.6); FL = F.lamp("fire", (0, 7, ZB + 2), 0, (1, .48, .14), 2, 90)
    def crash(t, u):
        z = ZB - 10 - 25 * t; runs(A, t, (track(t, [(0, -1.1), (1.2, -2.3)]), .0 + 1.0 * (1 - out(t, 0, .12)), z), 0, "Head:0,%.1f,0" % (-60 * bump(t, .30, .85))); q = lin(t, TH, 1.0); c0 = (0, 0, ZB + 12 - 26 * min(t, TH) / TH * .3)
        if t < TH: C[0].put((0, 0, ZB + 20 - 78 * t), 0, 0, 0, 70 * t, 0, t)
        else: C[0].put((3.2 * q, 0, ZB + 9 - 30 * q), 0, 0, 0, 30, 0, t, tip=turn(-200 * q - (40 * bump(t, 1.0, 1.25)), 16 * q, 30 * q), up=13.5 * 4 * q * (1 - q) * .62 + 2.0 * q)
        C[1].put((0, 0, ZB - 5 * out(t, TH, .8)), 90 - 24 * out(t, TH, .9), 0, 16 * bump(t, TH, .55), 0, 0, t); X.set(t); M_.set(t); FL.data.energy = 90000 * math.exp(-max(0, t - TH) * 2.6) * (t >= TH); e = (track(t, [(0, 1.2), (1.2, .2)]), track(t, [(0, 2.2), (1.2, 1.7)]), z - track(t, [(0, 13.5), (1.2, 10.5)])); K3((-3, 0, z), e, 4200); F.look(e, (track(t, [(0, .6), (1.2, -.9)]), track(t, [(0, 5.2), (.5, 7.0), (1.2, 5.6)]), z + 6), track(t, [(0, 58), (1.2, 66)]), roll=track(t, [(0, 4), (1.2, -5)]), shake=.05 + jolt(t, TH, 1.4, 5) + jolt(t, .98, .8, 7), t=t)
    F.shoot("crash", D["crash"], crash); FL.data.energy = 0; clear()
if on("close"):      # he puts his tie right ... and then red and blue light falls on him
    Z_, TS = -92, .44; M_ = Money(F, (0, 13, Z_ + 2), -1.4, .6, n=34, spread=6, up=(-3, 2), seed=31, life=2.4, g=6, size=(.4, .7)); RL, BL = F.lamp("warnR", (5, 5, Z_ - 9), 0, (1, .04, .03), 1, 60, False), F.lamp("warnB", (-5, 5, Z_ - 9), 0, (.04, .2, 1), 1, 60, False); FL = F.lamp("fire2", (3, 6, Z_ + 14), 16000, (1, .45, .14), 2, 60, False); X.fire(lambda t: (6.5, 2, Z_ + 36), lambda t: 1, 3.2, seed=33); X.fire(lambda t: (8.5, 1, Z_ + 34), lambda t: 1, 2.4, seed=34)
    def close(t, u):
        act(A, t, [(0, 0, "Hips:5,0,0/ArmR:14,0,16/ForeR:20,0,0/ArmL:14,0,-16/Head:-6,0,0/LegR:8,0,8/LegL:-8,0,-8"), (.02, .14, "Hips:0,0,0/ArmR:14,0,14/ForeR:16,0,0/Head:-4,8,7/ArmL:10,0,-12"), (TS - .02, .08, "Hips:3,0,0/Hips@0,.10,0/Head:6,0,0/ArmR:22,0,30/ForeR:24,0,0/ArmL:22,0,-30/ForeL:24,0,0")]); place(A, (0, 0, Z_), 0); k = ease(t, .08, .20) * (1 - ease(t, TS - .02, TS + .06))
        if k > .02: p = A.world("Chest", (-.5, -.1, -1.2)).lerp(A.world("Chest", (.05, 1.18 + .07 * sin(t * 42), -.95)), k); reach(A, "L", p, (.9, -.8, -.2))
        C[2].put((7.5, 0, Z_ + 38), 60, 0, 0, 0, 0, t); b = (t * 2.6) % 1; w = 2600 * ease(t, TS, TS + .05); RL.data.energy, BL.data.energy = w * (b < .5), 2.2 * w * (b >= .5); M_.set(t); X.set(t); e = (track(t, [(0, 2.6), (.8, 1.2)]), track(t, [(0, 4.3), (.8, 4.9)]), Z_ - track(t, [(0, 8.6), (TS, 7.2), (.8, 6.2)])); K3((0, 0, Z_), e, 3400); F.look(e, (0, track(t, [(0, 4.3), (.8, 4.75)]), Z_), 44, roll=track(t, [(0, -4), (TS, -2), (.8, 3)]), shake=.02 + jolt(t, TS, .12, 8), t=t)
    F.shoot("close", D["close"], close); RL.data.energy = BL.data.energy = FL.data.energy = 0; clear()
if on("more"):      # four more: he turns round and runs, back to the first picture
    ZM = 22; smoke(X, lambda T: (-9, .8, ZM - 42 + 34 * T), 0, .6, 20, 41, (1, 2.2)); smoke(X, lambda T: (9, .8, ZM - 38 + 34 * T), 0, .6, 20, 42, (1, 2.2)); M_ = Money(F, lambda T: (0, 4.4, ZM + 20 * max(0, T - .25)), -.2, .8, n=30, spread=5, up=(5, 12), seed=43, life=1.2)
    def more(t, u):
        k = ease(t, .10, .30); z = ZM + 30 * max(0, t - .22) * lin(t, .22, .34); j = lin(t, .24, .34)
        if t < .24: act(A, t, [(0, 0, "Hips:4,0,0/Head:4,0,0/ArmR:24,0,34/ForeR:26,0,0/ArmL:24,0,-34/ForeL:26,0,0/LegR:6,0,9/LegL:-6,0,-9"), (.06, .12, "Hips:-8,0,0/Hips@0,-.35,0/LegR:34,0,10/ShinR:-46,0,0/LegL:20,0,-10/ShinL:-40,0,0/ArmR:50,0,24/ForeR:70,0,0/ArmL:-30,0,-24/ForeL:70,0,0/Head:0,-30,0")]); place(A, (0, 0, z), 180 * k)
        else: act(A, t, [(0, 0, "Hips:0,0,0")], add=plus({n: v * j for n, v in run(t, 2.7, 18).items()}, {n: v * (1 - j) for n, v in P("Hips:-12,0,0/Hips@0,-.35,0/LegR:44,0,10/ShinR:-56,0,0/LegL:10,0,-10/ShinL:-50,0,0/ArmR:60,0,24/ForeR:80,0,0/ArmL:-40,0,-24/ForeL:80,0,0").items()})); place(A, (0, 0, z), 180 * k)
        for i, (x, zz, yw) in enumerate(((-3.6, -26, 180), (4.4, -30, 180), (-9.5, -40, 180), (10, -37, 180))): C[i].put((x + (1 - out(t, 0, .5)) * (0, 0, -12, 12)[i], 0, ZM + zz + 30 * t), yw + (0, 0, 24, -24)[i] * (1 - out(t, .1, .55)), 0, 0, 40 * t, 0, t + .11 * i)
        M_.set(t); X.set(t); e = (track(t, [(0, 2.2), (.8, 2.6)]), track(t, [(0, 3.0), (.8, 1.5)]), track(t, [(0, ZM + 10), (.3, ZM + 15), (.8, ZM + 31)])); K3((0, 0, z), e, 4000); F.look(e, (0, track(t, [(0, 4.2), (.8, 5.4)]), ZM - 6), track(t, [(0, 52), (.8, 60)]), roll=track(t, [(0, 6), (.8, -5)]), shake=.05 + jolt(t, .05, .3, 7), t=t)
    F.shoot("more", D["more"], more); clear()
