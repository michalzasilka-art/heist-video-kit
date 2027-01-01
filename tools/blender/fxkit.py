# fxkit.py: the one import for a shot file: figures, things, moves, 3D words, explosions, dust, money, sparks.
#   X = Fx(F);  X.boom(at, t0, size);  dust(X, at, t0);  X.set(t) in every picture   (all in ROBLOX axes, all times on the clock of the shot)
from acting import *
from words3d import Word
from props import *
from hero import hero, officer
sin, cos, pi, V3 = math.sin, math.cos, math.pi, Vector; lin = lambda t, a, b: clamp((t - a) / (b - a))
PUFF = [f"Puff_{i}" for i in range(1, 6)]; CLOD = [f"Clod_{i}" for i in range(1, 7)]
def vec(p): return Vector(p)
def emission(h): return [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]
class Burst:
    def __init__(s, X, src, at, t0, n=12, speed=(8, 16), size=(.6, 1.4), life=(.5, 1.0), g=0, drag=3, axis=(0, 1, 0), cone=180, spin=300, seed=1, every=0, tint=None, floor=None, drift=(0, 0, 0), hold=.55, flat=1.0):
        r = random.Random(seed); s.X, s.at, s.g, s.drag, s.floor, s.drift, s.hold, s.P = X, at, g, drag, floor, Vector(drift), hold, []
        ax = Vector(axis).normalized(); u = ax.cross(Vector((.3, .8, .5))).normalized(); w = ax.cross(u)
        for i in range(n):
            a = math.radians(cone) * math.sqrt(r.random()) if cone < 180 else math.acos(1 - 2 * r.random()); b = r.random() * 6.2832; d = ax * math.cos(a) + (u * math.cos(b) + w * math.sin(b)) * math.sin(a); d = Vector((d.x, d.y * flat, d.z))
            s.P.append(dict(q=X.copy(r.choice(src), tint), v=d * r.uniform(*speed), size=r.uniform(*size), t0=t0 + every * i, life=r.uniform(*life), ax=Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), sp=math.radians(r.uniform(.4, 1) * spin * r.choice((-1, 1))), a0=r.random() * 6.28))
    def set(s, t):
        for p in s.P:
            x = t - p["t0"]; on = 0 <= x < p["life"]
            for q in p["q"]: q.hide_render = not on
            if not on: continue
            a = Vector(s.at(p["t0"]) if callable(s.at) else s.at); k = (1 - math.exp(-s.drag * x)) / s.drag if s.drag else x; w = a + p["v"] * k + Vector((0, -s.g * x * x / 2, 0)) + s.drift * x; u = x / p["life"]; z = p["size"] * min(1, .35 + x / .07) * (1 if u < s.hold else 1 - ((u - s.hold) / (1 - s.hold)) ** 2)
            if s.floor is not None and w.y < s.floor: w.y = s.floor + abs(math.sin((w.y - s.floor) * 1.1)) * .5 * (1 - u)
            if (r2b(w) - s.X.F.cam.location).length < getattr(s.X.F, "near", .5) + 1.5 * z:      # never right in front of the lens
                for q in p["q"]: q.hide_render = True
                continue
            for q in p["q"]: q.location = r2b(w); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = Quaternion(p["ax"], p["a0"] + p["sp"] * x); q.scale = (z,) * 3
def pieces():
    """the small parts of all effects, made by code: puffs, clods, sparks, stars, a ring, flames"""
    T = {}; r = random.Random(8); white, ash = mat("puff", "#EEF0F6", .95), mat("clod", "#4A4C5C", .9)
    def add(n, me): q = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(q); T[n] = q
    def flat(n, V, F, m): me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.materials.append(m); return me
    def balls(n, L, m, smooth=True, sub=2):
        b = bmesh.new()
        for c, k in L: bmesh.ops.create_icosphere(b, subdivisions=sub, radius=k, matrix=Matrix.Translation(c))
        me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); return me
    for n in PUFF: add(n, balls(n, [(Vector((0, 0, 0)), .62)] + [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .52, r.uniform(.30, .48)) for _ in range(11)], white))
    for n in CLOD:
        me = balls(n, [(Vector((0, 0, 0)), .6)], ash, False, 1)
        for v in me.vertices: v.co *= r.uniform(.7, 1.25)
        add(n, me)
    add("Spark", flat("Spark", [(0, 0, 1), (.09, 0, 0), (0, .09, 0), (-.09, 0, 0), (0, -.09, 0), (0, 0, -1)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], mat("spark", "#FFC65A", .5, 0, 16)))
    for i, (c, g, k, n) in enumerate((("#FF8A1E", 7, .40, 9), ("#FFC22E", 9, .36, 8), ("#FFF3D0", 14, .45, 10)), 1):
        V = [(0, 0, 0)]
        for j in range(2 * n): q = r.uniform(.8, 1.1) if j % 2 == 0 else k; V.append((math.sin(math.pi * j / n) * q, 0, math.cos(math.pi * j / n) * q))
        add(f"Star_{i}", flat(f"Star_{i}", V, [(0, 1 + j, 1 + (j + 1) % (2 * n)) for j in range(2 * n)], mat(f"star{i}", c, .5, 0, g)))
    add("Ring", flat("Ring", [(math.cos(math.pi * j / 24) * q, math.sin(math.pi * j / 24) * q, z) for j in range(48) for q, z in ((1, 0), (.93, .035), (.86, 0), (.93, -.035))], [(j * 4 + k, j * 4 + (k + 1) % 4, ((j + 1) % 48) * 4 + (k + 1) % 4, ((j + 1) % 48) * 4 + k) for j in range(48) for k in range(4)], mat("ring", "#FFE2B0", .5, 0, 3)))
    for k, c, g, z in (("", "#FF8A00", 1.7, 1.0), ("In", "#FFC820", 2.6, .6)):
        for i in range(1, 5):
            me = balls(f"Flame{k}_{i}", [(Vector((0, 0, 0)), .5 * z)], mat("flame" + k, c, .5, 0, g))
            for v in me.vertices: u = v.co.z / z + .5; v.co = Vector((v.co.x * (1.1 - .9 * u) + .18 * math.sin(u * 4 + i * 1.7) * u, v.co.y * (1.1 - .9 * u), u * 1.9 * z))
            add(f"Flame{k}_{i}", me)
    for n, q in T.items():
        q.visible_shadow = n.startswith(("Puff", "Clod"))
        if n.startswith(("Star", "Spark", "Ring", "Flame")):
            for m in q.data.materials: m["nofog"] = 1
    return T
class Fx:
    def __init__(s, F):
        s.F = F; s.T = pieces(); s.sets = []
        for n, q in s.T.items(): q.hide_render = True
    def tinted(s, color, glow=0):
        m = mat("tint" + color + str(glow), color, .8, 0, glow)
        if glow: b = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]; c = emission(color); b.default_value = (c[0] * .1, c[1] * .1, c[2] * .1, 1); m["nofog"] = 1      # fire makes its own light, the lamps must not turn it pink
        return m
    def copy(s, name, tint=None):
        """name of a small part (see pieces()), or a list of objects that belong together"""
        L = [s.T[name]] if isinstance(name, str) else list(name); R = []
        for a in L:
            q = bpy.data.objects.new(a.name + "_c", a.data); s.F.sc.collection.objects.link(q); q.hide_render = True; R.append(q)
            if tint: q.data = a.data.copy(); q.data.materials.clear(); q.data.materials.append(s.tinted(*tint) if isinstance(tint, tuple) else s.tinted(tint))
        return R
    def burst(s, src, at, t0, **k): b = Burst(s, src, at, t0, **k); s.sets.append(b.set); return b
    def facing(s, qs, at, size, roll=0):
        d = (s.F.cam.location - r2b(at)).normalized(); r = d.to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), roll)
        for q in qs: q.location = r2b(at); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = r; q.scale = (size,) * 3; q.hide_render = False
    def flash(s, at, t0, size=6, life=.16, tints=None):
        S = [s.copy(f"Star_{i}", (tints or (None, None, None))[i - 1]) for i in (1, 2, 3)]; l = s.F.lamp("flash", at, 0, (1, .72, .35), 1, 200)
        def f(t):
            x = t - t0; l.data.energy = size * size * 1500 * math.exp(-x / .12) if x >= 0 else 0
            for i, q in enumerate(S):
                if 0 <= x < life: k = size / 2 * (1.0, .72, .42)[i] * out(x, 0, .06) * (1 - into(x, life * .4, life)); s.facing(q, Vector(at) + (Vector(getattr(s.F, 'eye', (0, 5, 20))) - Vector(at)).normalized() * .3 * i, max(.01, k), x * 6)
                else: q[0].hide_render = True
        s.sets.append(f); return f
    def ring(s, at, t0, size=14, life=.4, tint=None):
        q = s.copy("Ring", tint)[0]
        def f(t):
            x = (t - t0) / life; q.hide_render = not 0 <= x < 1
            if not q.hide_render: k = size * out(x); q.location = r2b(at); q.scale = (k, k, max(.02, 1.6 * (1 - x)))
        s.sets.append(f)
    def boom(s, at, t0, size=6, seed=1, sparks=30, clods=0, floor=None, axis=(0, 1, 0), cone=180, sz=1, dark=1):
        """a hot explosion: white core, yellow and orange fire in many small balls, black smoke, sparks, pieces"""
        k = size / 6; K, k = k, k * sz; s.flash(at, t0, size * .8, .10); a = dict(axis=axis, cone=cone)
        s.burst(PUFF, at, t0, n=26, speed=(8 * K, 34 * K), size=(.5 * k, 1.3 * k), life=(.16, .36), tint=("#FFD23A", 3), seed=seed, **a); s.burst(PUFF, at, t0 + .02, n=46, speed=(12 * K, 50 * K), size=(.5 * k, 1.5 * k), life=(.3, .65), tint=("#FF9000", 1.15), seed=seed + 1, spin=160, **a)
        s.burst(PUFF, at, t0 + .05, n=44, speed=(16 * K, 60 * K), size=(.5 * k, 1.6 * k), life=(.4, .85), tint=("#FF6400", .75), seed=seed + 2, spin=160, **a); s.burst(PUFF, at, t0 + .12, n=int(54 * dark), speed=(16 * K, 62 * K), size=(.8 * k, 2.4 * k), life=(.8, 1.7), tint=("#17151A", 0), seed=seed + 3, drift=(0, 3 * k, 0), spin=110, **a)
        s.burst(["Spark"], at, t0, n=sparks, speed=(40 * k, 110 * k), size=(.2 * k, .6 * k), life=(.4, 1.0), g=50 * k, drag=1.6, seed=seed + 4, **a)
        if clods: s.burst(CLOD, at, t0, n=clods, speed=(26 * k, 75 * k), size=(.2 * k, .8 * k), life=(.9, 1.7), g=60 * k, drag=.8, seed=seed + 5, axis=axis, cone=min(cone, 110), floor=floor, spin=900, tint=("#23232B", 0))
    def fire(s, at, on, size=1.0, n=4, seed=1, down=False):
        """flames at a moving place at(t), burning while on(t) (0..1)"""
        L = [s.copy(f"Flame_{i}") + s.copy(f"FlameIn_{i}") for i in range(1, n + 1)]
        def f(t):
            k = on(t)
            for i, qs in enumerate(L):
                a = Vector(at(t)); z = size * k * (.75 + .5 * abs(math.sin(t * 31 + i * 1.9)) + .25 * math.sin(t * 53 + i)); b = i * 2.4 + t * 9
                for q in qs: q.hide_render = k < .02; q.location = r2b(a + Vector((math.cos(b) * .35 * size, 0, math.sin(b) * .35 * size))); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = turn(180 if down else 0, b * 57, 0); q.scale = (z * .8, z * .8, z * 1.3)
        s.sets.append(f)
    def set(s, t):
        for f in s.sets: f(t)
def put(e, at=None, x=0, y=0, z=0, size=1):
    if at is not None: e.location = r2b(at)
    e.rotation_mode = "QUATERNION"; e.rotation_quaternion = turn(x, y, z); e.scale = (size,) * 3 if not isinstance(size, tuple) else (size[0], size[2], size[1])
def inhand(A, side, e, off=(0, -.45, 0), rot=(0, 0, 0), size=1):
    """thing e (an empty) in the hand of the figure; off, rot in the axes of the hand"""
    bpy.context.view_layer.update(); e.rotation_mode = "QUATERNION"; e.matrix_world = A.joints["Hand" + side].matrix_world @ Matrix.Translation(r2b(off)) @ turn(*rot).to_matrix().to_4x4() @ Matrix.Scale(size, 4)
def hide(qs, off=True):
    for q in qs: q.hide_render = off
def jolt(t, t0, a=1.0, d=6): x = t - t0; return a * math.exp(-x * d) if x >= 0 else 0
def dust(X, at, t0, seed=1, n=14, size=(.5, 1.2), speed=(5, 15), tint="#E8E2E6"):
    """white round dust clouds of a landing or a brake"""
    return X.burst(PUFF, at, t0, n=n, speed=speed, size=size, life=(.35, .75), tint=(tint, 0), axis=(0, 1, 0), cone=88, seed=seed, drag=4, spin=120, flat=.35, drift=(0, 1.2, 0))
def smoke(X, src, t0, t1, n=26, seed=1, size=(.8, 1.9), tint="#CFC6C2", life=(.5, 1.0), axis=(0, .5, 1), speed=(3, 11)):
    """a trail: src(t0) = where it comes out (tyres, a fuse, a chimney)"""
    return X.burst(PUFF, src, t0, n=n, every=(t1 - t0) / n, speed=speed, size=size, life=life, tint=(tint, 0), axis=axis, cone=60, seed=seed, drag=2.4, spin=140, drift=(0, 1.6, 0))
class Money:
    """notes that leave a moving place: src(t0) -> place, vel(t0) -> speed of that place; they flutter down behind it.   M.set(t) in every picture"""
    def __init__(s, F, src, t0, t1, n=60, vel=None, size=(.55, .9), seed=1, life=2.6, spread=5, up=(3, 11), carry=.25, g=9, drag=1.6, floor=None):
        r = random.Random(seed); s.L = []; s.F, s.life, s.g, s.drag, s.floor = F, life, g, drag, floor; me = notemesh(); src = src if callable(src) else (lambda T, p=src: p)
        for i in range(n):
            q = bpy.data.objects.new("note_", me); F.sc.collection.objects.link(q); q.rotation_mode = "QUATERNION"; T = t0 + (t1 - t0) * (i + r.random()) / n
            v = Vector((r.uniform(-1, 1) * spread, r.uniform(*up), r.uniform(-1, 1) * spread)) + (Vector(vel(T)) * carry if vel else Vector((0, 0, 0))); s.L.append((q, T, v, Vector(src(T)) + Vector([r.uniform(-.5, .5) for _ in range(3)]), Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), r.uniform(4, 13) * r.choice((-1, 1)), r.uniform(*size), r.random() * 6))
    def set(s, t):
        cam = s.F.cam.location
        for q, T, v, p, ax, w, z, f in s.L:
            x = t - T; on = 0 <= x < s.life; a = p + v * ((1 - math.exp(-s.drag * x)) / s.drag) + Vector((sin(x * 3 + f) * .9, -s.g * .5 * (x * x if x < .5 else x * .9 - .2), cos(x * 2.6 + f) * .9)) if on else p
            if s.floor is not None: a = Vector((a.x, max(a.y, s.floor), a.z))
            on = on and (r2b(a) - cam).length > s.F.near + 4.5; q.hide_render = not on
            if on: q.location = r2b(a); q.rotation_quaternion = Quaternion(ax, f + w * x); q.scale = (z * min(1, .2 + x * 8),) * 3
def rain(F, at, t0, t1, n=120, w=(16, 12), life=3.2, seed=1, size=(.6, 1.0)):
    """notes that fall from above on a field w round at"""
    r = random.Random(seed); return Money(F, lambda T: (at[0] + r.uniform(-1, 1) * w[0], at[1] + r.uniform(-2, 2), at[2] + r.uniform(-1, 1) * w[1]), t0, t1, n=n, spread=3, up=(-6, -1), g=7, life=life, seed=seed, size=size)
def coins(X, at, t0, n=60, speed=(14, 36), axis=(0, 1, 0), cone=60, size=(.5, .9), g=46, seed=1, life=(1.0, 1.8), floor=None, every=0):
    if "Coin" not in X.T: q = bpy.data.objects.new("Coin", coinmesh()); X.F.sc.collection.objects.link(q); q.hide_render = True; X.T["Coin"] = q
    return X.burst(["Coin"], at, t0, n=n, speed=speed, size=size, life=life, g=g, drag=.6, axis=axis, cone=cone, seed=seed, floor=floor, spin=700, every=every)
def laser(F, a, b, w=.10, color="#FF1010", glow=4.5):
    """a thin glowing line from a to b"""
    m = mat("laserline" + color, color, .5, 0, glow); m["nofog"] = 1; me = bpy.data.meshes.new("laser"); me.from_pydata([(cos(k * pi / 3) * w, y, sin(k * pi / 3) * w) for y in (0, 1) for k in range(6)], [], [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)]); me.materials.append(m); q = bpy.data.objects.new("laser", me); F.sc.collection.objects.link(q); p, e = r2b(a), r2b(b); q.location = p; q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (e - p).to_track_quat("Y", "Z"); q.scale = (1, (e - p).length, 1); q.visible_shadow = False; return q
def jumps(t, L):
    """path over platforms: L = [(arrive, leave, (x, y, z)), ...]; between two of them a jump -> place, how much in the air (0..1)"""
    for (a, b, p), (c, d, q) in zip(L, L[1:]):
        if t <= b: return V3(p), 0
        if t < c: k = lin(t, b, c); return V3(p).lerp(V3(q), k) + V3((0, 10.4 * k * (1 - k), 0)), min(1, 5 * k, 5 * (1 - k))
    return V3(L[-1][2]), 0
JUMP = P("Hips:-16,0,0/LegR:80,0,8/ShinR:-14,0,0/LegL:-26,0,-8/ShinL:-56,0,0/ArmR:150,0,30/ArmL:70,0,-50/Head:-4,0,0")
def hop(A, t, j, f=2.7, more=""):
    """run (j = 0) that goes over into a jump (j = 1)"""
    r = run(t, f); act(A, t, [(0, 0, more or "Hips:0,0,0")], add=plus({k: v * (1 - j) for k, v in r.items()}, {k: v * j for k, v in JUMP.items()}))
def W_(F, text, u, v, dist, share, t=0, **k):
    """a 3D word that stands in the scene where the camera has the point (u, v) of the picture at the time t; share = part of the picture's width"""
    return Word(F, text, fit=(t, u, v, dist, share), **k)
def away(*As):
    for a in As: place(a, (0, -900, 0))
def wipe(F, X, *more):
    """between two shots: everything that belongs to one shot goes away"""
    X.sets.clear(); F.words = []; hide([q for q in bpy.data.objects if q.name.split(".")[0].endswith("_c") or q.name.startswith(("note_", "let"))]); [setattr(q.data, "energy", 0) for q in bpy.data.objects if q.type == "LIGHT" and q.name.startswith("flash")]; [f() for f in more]
def on(name): return not ONLY or name in ONLY
def near(F, at, r=60):
    """only things near this place (x, z) throw shadows: saves much time in a big map"""
    bpy.context.view_layer.update()
    for q in bpy.data.objects:
        if q.type != "MESH": continue
        c = [q.matrix_world @ Vector(x) for x in q.bound_box]; x0, x1, y0, y1 = min(v.x for v in c), max(v.x for v in c), min(v.y for v in c), max(v.y for v in c); q.visible_shadow = math.hypot(max(x0 - at[0], 0, at[0] - x1), max(y0 + at[1], 0, -at[1] - y1)) < r
# ---- hands that reach something (two bones, elbow down and out)
def reach(A, side, to, elbow=(.75, -1, .35)):
    """the hand of the figure ("R" or "L") goes to the place "to" (roblox axes of the world): a wheel, a bag, a gun, a ledge.   Call it after act() and place()"""
    from rig import M
    bpy.context.view_layer.update(); C = A.joints["Chest"].matrix_world; k = C.to_scale().x; inv = C.normalized().inverted(); b2r = lambda v: Vector((v.x, v.z, -v.y)); T = b2r(inv @ r2b(to)) / k; S = b2r(A.rest["Arm" + side]); a, b = .75, .86; d = T - S; L = min(a + b - .01, max(.35, d.length)); d.normalize(); T = S + d * L
    h = Vector((elbow[0] * (1 if side == "R" else -1), elbow[1], elbow[2])); h = (h - d * h.dot(d)).normalized(); c = (a * a + L * L - b * b) / (2 * a * L); E = S + d * (a * c) + h * (a * math.sqrt(max(0, 1 - c * c))); u, f = (E - S).normalized(), (T - E).normalized(); x = u.cross(f); x = x.normalized() if x.length > .02 else Vector((1, 0, 0))
    fr = lambda q: Matrix((x, -q, x.cross(-q))).transposed(); conv = lambda R: (M @ R @ M.transposed()).to_quaternion(); Ru, Rf = fr(u), fr(f); A.joints["Arm" + side].rotation_quaternion = conv(Ru); A.joints["Fore" + side].rotation_quaternion = conv(Ru.transposed() @ Rf)
def holdgun(A, gun, target, grip=(0, 0, 0), fore=(0, .05, -1.0), size=1.0, at=(.55, 3.55, -1.25), kick=0):
    """a gun (the "root" of F.load, barrel to -Z) in both hands, aimed at the target.   grip, fore = places for the right and the left hand in the axes of the gun; kick 0..1 = recoil"""
    bpy.context.view_layer.update(); m = A.root.matrix_world @ r2b((at[0], at[1], at[2] + .5 * kick)); q = (r2b(target) - m).to_track_quat("Y", "Z") @ Quaternion((1, 0, 0), .16 * kick); gun.parent = None; gun.rotation_mode = "QUATERNION"; gun.rotation_quaternion = q; gun.scale = (size,) * 3; gun.location = m - q @ (r2b(grip) * size); bpy.context.view_layer.update()
    for side, p in (("R", grip), ("L", fore)): v = gun.matrix_world @ r2b(p); reach(A, side, (v.x, v.z, -v.y))
