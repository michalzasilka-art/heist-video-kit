# props.py: things built by code, so that a film works without any model of the game: bag, notes, coins, police car, street of boxes.
#   Your own models replace them: F.load("models/...") and Car(F, model="models/police-car.glb"), see docs/models-from-roblox.md
from shapes import *
from hero import cloth, soft
from rig import JOINTS
GREEN, GREEN2, PALE = "#35B257", "#1E7A3A", "#BFF0C4"
def notemesh():
    """one bank note, 2 studs wide, a little bent"""
    if "note" in bpy.data.meshes: return bpy.data.meshes["note"]
    g, d, p = mat("note", GREEN, .7, 0, .10), mat("noteedge", GREEN2, .7), mat("notepale", PALE, .7, 0, .10); xs = [-1, -.9, -.6, -.3, 0, .3, .6, .9, 1]; zs = [-.45, -.36, -.16, .16, .36, .45]; h = lambda x: .16 * math.cos(x * 1.5); V = [(x, h(x), z) for x in xs for z in zs]; F, I = [], []
    for i in range(8):
        for k in range(5): F.append((i * 6 + k, i * 6 + k + 1, i * 6 + k + 7, i * 6 + k + 6)); I.append(1 if i in (0, 7) or k in (0, 4) else 2 if k == 2 and i in (1, 3, 4, 6) else 0)
    me = bpy.data.meshes.new("note"); me.from_pydata([tuple(r2b(v)) for v in V], [], F); [me.materials.append(m) for m in (g, d, p)]; me.polygons.foreach_set("material_index", I); me.polygons.foreach_set("use_smooth", [True] * len(F)); return me
def bundle(name="bundle"):
    """a pack of notes, 2 wide, with a pale band"""
    me = bpy.data.meshes.get("bundle") or mesh("bundle", [(rblock((2, .42, .95), (0, .21, 0), .03, .03, 2), mat("note", GREEN, .7, 0, .10)), (rblock((.5, .45, .98), (0, .21, 0), .03, .03, 2), mat("notepale", PALE, .7, 0, .10))]); e = empty(name); thing(name + "_m", me, e); return e
def coinmesh(): return bpy.data.meshes.get("coin") or mesh("coin", [(cyl(.5, .14, n=22), mat("gold", "#FFB21E", .25, .9)), (cyl(.36, .18, n=22), mat("gold2", "#FFD45E", .3, .8))], bevel=.02)
def goldbar(name="gold"): e = empty(name); thing(name + "_m", bpy.data.meshes.get("goldbar") or mesh("goldbar", [(extrude([(-.55, 0), (.55, 0), (.42, .5), (-.42, .5)], -1, 1, .84), mat("gold", "#FFB21E", .25, .9))], bevel=.06), e); return e
def emblem(m, k=1):
    """the mask as a flat sign, readable from -Z"""
    half = [(0, .085), (.17, .15), (.40, .225), (.635, .335), (.625, .03), (.50, -.17), (.27, -.245), (.11, -.14), (0, -.06)]; E = [(.125, .035), (.30, .105), (.535, .18), (.525, .0), (.42, -.105), (.27, -.145), (.155, -.07)]; c = bpy.data.curves.new("emblem", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = .02
    for P in (soft(half + [(-a, b) for a, b in half[-2:0:-1]], ((.635, .335), (-.635, .335))), soft(E, (E[2],)), soft([(-a, b) for a, b in E], ((-E[2][0], E[2][1]),))):
        s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for i, (a, b) in enumerate(P): s.points[i].co = (a * k, b * k, 0, 1)
    c.materials.append(m); h = bpy.data.objects.new("emblem", c); bpy.context.scene.collection.objects.link(h); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(h)
    for v in me.vertices: v.co = r2b(v.co)
    return thing("emblem", me, weighted=False)
def bag(F, name="bag", full=True, color=None):
    """the black bag, 3.2 wide, its middle is the handle for put(); emblem in the colour of the mask; full = notes look out of the top"""
    c = color or HERO["mask"]; S = cloth("bag", "#1B1C24", .7, .12); dark = mat("bagdark", "#0A0A0E", .5); steel = mat("steel", "#C9CEDB", .3, .9); line = mat("bagline" + c, c, .45, 0, .25); e = empty(name); I = [(rblock((3.2, 1.35, 1.5), (0, -.08, 0), .42, .30, 5), S)] + [(rblock((.18, 1.42, 1.57), (x, -.08, 0), .07, .3, 4), dark) for x in (1.0, -1.0)] + [(rblock((.24, .16, 1.62), (x, .18, 0), .03, .03, 2), steel) for x in (1.0, -1.0)]
    P = [(-.75, .45), (-.68, .95), (-.35, 1.22), (.35, 1.22), (.68, .95), (.75, .45)]
    for z in (-.55, .55):      # two handles, bent from five straight pieces
        for (a, b), (c_, d) in zip(P, P[1:]):
            n, w, mx, my = math.hypot(c_ - a, d - b) + .08, math.atan2(d - b, c_ - a), (a + c_) / 2, (b + d) / 2; v, f = rblock((n, .13, .20), (0, 0, 0), .03, .04, 2); V = []
            for x, y, q in v: X, Y = x * math.cos(w) - y * math.sin(w) + mx, x * math.sin(w) + y * math.cos(w) + my; V.append((X, Y, q + z * (1 - .5 * max(0, Y - .4))))
            I.append(((V, f), dark))
    thing(name + "_m", mesh(name, I, 32), e)
    for z, r in ((-.77, 0), (.77, math.pi)): q = emblem(line, .95); q.parent = e; q.location = r2b((0, -.12, z)); q.rotation_euler = (0, 0, r)
    if full:
        r = random.Random(4)
        for i in range(10): b = bundle(f"{name}_b{i}"); b.parent = e; b.location = r2b((-.95 + 1.9 * (i % 5) / 4 + r.uniform(-.1, .1), .46 + .14 * (i // 5) + r.uniform(0, .08), r.uniform(-.25, .25))); b.rotation_quaternion = turn(r.uniform(-18, 18), r.uniform(-50, 50), r.uniform(-16, 16)); b.scale = (.6,) * 3
    return e
def onback(A, e, at=(0, 3.35, 1.30), size=.85, rot=(0, 180, 0)):
    """a thing (empty) that the figure carries on its back"""
    c = JOINTS["Chest"][0]; e.parent = A.joints["Chest"]; e.matrix_parent_inverse = Matrix(); e.location = r2b([a - b for a, b in zip(at, c)]); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = turn(*rot); e.scale = (size,) * 3
# ---- cars
WHEEL = 1.32; _CAR = {}
def policecar():
    """the meshes of a blocky police car, front to -Z, wheels on y = 0"""
    if _CAR: return _CAR
    wh, nv, bk, gl, hl, tl, rim, ye = mat("carwhite", "#EDF1FA", .25, .1), mat("carnavy", "#16244F", .25, .2), mat("carblack", "#0C0D13", .5), mat("carglass", "#0A1020", .06, .6), mat("headlight", "#FFE3A8", .3, 0, 7), mat("taillight", "#FF2A1C", .3, 0, 5), mat("carrim", "#AEB6C8", .3, .8), mat("carbar", "#3A4257", .4, .5)
    side = [(-8.0, 1.05), (-8.15, 2.1), (-7.7, 2.75), (-3.3, 3.2), (6.4, 3.3), (7.9, 3.05), (8.1, 1.2), (7.7, .85), (-7.6, .85)]; mid = [(-3.1, .80), (-3.1, 3.24), (3.3, 3.33), (3.3, .80)]; cab = [(-3.6, 3.1), (-1.4, 4.95), (3.5, 5.05), (6.0, 3.2)]
    I = [(extrude(side, -3.5, 3.5), nv), (extrude(mid, -3.56, 3.56), wh), (extrude(cab, -3.05, 3.05, .84), gl), (extrude([(-1.55, 4.86), (-1.45, 5.14), (3.5, 5.2), (3.75, 4.9)], -2.72, 2.72), wh)]
    I += [(box((-3.1, 1.1, -8.28), (3.1, 2.0, -8.0)), bk), (box((-3.55, .75, -8.35), (3.55, 1.15, -7.6)), bk), (box((-3.55, .75, 7.7), (3.55, 1.25, 8.3)), bk)] + [(box((x - .16, .9, -8.75), (x + .16, 2.55, -8.3)), ye) for x in (-1.2, 1.2)] + [(box((-1.3, 2.2, -8.75), (1.3, 2.5, -8.45)), ye), (box((-1.5, 5.15, .2), (1.5, 5.35, 1.3)), bk)]
    I += [(cyl(WHEEL + .28, .1, (s * 3.50, WHEEL, z), "x", 28), bk) for z in (-5.0, 5.2) for s in (-1, 1)]
    _CAR["body"] = mesh("pc_body", I, 32, bevel=.10); _CAR["lights"] = mesh("pc_lights", [(rblock((1.15, .52, .25), (s * 2.55, 2.16, -8.12), .08, .08, 3), hl) for s in (-1, 1)] + [(rblock((1.25, .46, .2), (s * 2.6, 2.3, 8.08), .08, .08, 3), tl) for s in (-1, 1)])
    _CAR["red"] = mesh("pc_red", [(rblock((1.95, .52, .85), (1.25, 5.58, .75), .16, .14, 3), mat("sirenred0", "#FF1B12", .3, 0, .4))]); _CAR["blue"] = mesh("pc_blue", [(rblock((1.95, .52, .85), (-1.25, 5.58, .75), .16, .14, 3), mat("sirenblue0", "#1558FF", .3, 0, .4))])
    T, f = textmesh("POLICE", 1.35, .03); _CAR["text"] = mesh("pc_text", [(([(s * (3.58 - z), y + 2.05, s * x + .1) for x, y, z in T], f), nv) for s in (1, -1)])
    _CAR["wheel"] = mesh("pc_wheel", [(cyl(WHEEL, .95, axis="x", n=28), bk), (cyl(.78, 1.0, axis="x", n=20), rim), (box((-.52, -.72, -.10), (.52, .72, .10)), ye), (box((-.52, -.10, -.72), (.52, .10, .72)), ye)], 35, bevel=.05); return _CAR
class Car:
    """C = Car(F).siren();  C.put(at, yaw, dist=metres driven, steer=20, t=t, tip=quaternion) in every picture.
    model = your own file: its wheels must have "wheel" in their names, front ones also "front" (yaw and size turn and scale the file); paint = hex for a plain car without police signs"""
    def __init__(s, F, model=None, paint=None, size=1.0, yaw=0, radius=None):
        s.F = F; s.e = empty("car"); s.b = empty("carbody", s.e); s.w = []; s.parts = []; s.lamps = None; s.red = s.blue = None; s.R = radius or WHEEL
        if model:
            R = F.load(model); root = R.pop("root"); root.parent = s.b; root.rotation_quaternion = turn(0, yaw, 0); root.scale = (size,) * 3; bpy.context.view_layer.update(); s.parts = list(R.values())
            for n, q in R.items():
                if "wheel" not in n.lower() or "steering" in n.lower(): continue
                c = sum((q.matrix_world @ Vector(v) for v in q.bound_box), Vector()) / 8; h = empty("steer", s.e); h.location = c; v = empty("wheel", h); w = q.matrix_world.copy(); q.parent = v; q.matrix_parent_inverse = Matrix(); q.matrix_basis = Matrix.Translation(-c) @ w; s.w.append((h, v, "front" in n.lower())); s.R = radius or max(.1, c.z)
            return
        L = policecar()
        for k in ("body", "lights") if paint else ("body", "lights", "text", "red", "blue"):
            q = thing("car_" + k, L[k].copy() if k in ("red", "blue") or paint else L[k], s.b); s.parts.append(q)
            if k == "red": s.red = q
            if k == "blue": s.blue = q
            if paint:
                m = mat("paint" + paint, paint, .25, .3)
                for i, x in enumerate(q.data.materials):
                    if x and x.name.startswith(("carwhite", "carnavy")): q.data.materials[i] = m
        for x in (3.18, -3.18):
            for z in (-5.0, 5.2): h = empty("steer", s.b); h.location = r2b((x, WHEEL, z)); v = empty("wheel", h); s.parts.append(thing("car_wheel", L["wheel"], v)); s.w.append((h, v, z < 0))
    def siren(s, power=2400, reach=80):
        s.lamps = [s.F.lamp(n, (0, -900, 0), 0, c, .3, reach, False) for n, c in (("sirenR", (1, .05, .04)), ("sirenB", (.05, .25, 1)))]; s.spw = power; s.on = [mat("sirenred1", "#FF1408", .3, 0, 3.2), mat("sirenblue1", "#0A48FF", .3, 0, 4.5)]; s.off = [mat("sirenred0", "#FF1B12", .3, 0, .4), mat("sirenblue0", "#1558FF", .3, 0, .4)]
        for m in s.on: m["nofog"] = 1
        return s
    def beams(s, power=15000, reach=90):
        """real head lights: a spot that falls on the road and on the back of the runner"""
        l = s.F.lamp("beam", (0, 2.3, -8.9), power, (1, .93, .78), .5, reach, True, "SPOT"); l.data.spot_size = math.radians(60); l.data.spot_blend = .7; l.parent = s.b; l.rotation_mode = "QUATERNION"; l.rotation_quaternion = Quaternion((1, 0, 0), math.radians(87)); return s
    def put(s, at, yaw=0, pitch=0, roll=0, dist=0, steer=0, t=0, tip=None, up=0):
        """pitch: nose up; roll: leaning; tip: free turn (quaternion) round its own middle for a car that flies through the air"""
        q = turn(0, yaw, 0) @ turn(pitch, 0, 0) @ turn(0, 0, roll); s.e.rotation_quaternion = q; c = Vector((0, 2.6, 0)); s.e.location = r2b(Vector(at) + Vector((0, up, 0)))
        if tip is not None: s.e.rotation_quaternion = q @ tip; s.e.location = r2b(Vector(at) + Vector((0, up, 0)) + c) - (q @ tip) @ r2b(c)
        for h, v, front in s.w: h.rotation_quaternion = Quaternion((0, 0, 1), math.radians(steer if front else 0)); v.rotation_quaternion = Quaternion((1, 0, 0), -dist / s.R)
        if s.lamps:
            k = (t * 2.6) % 1; on = (k < .5, k >= .5); bpy.context.view_layer.update()      # changes 2.6 times a second: never faster than 3
            for i, q in enumerate((s.red, s.blue)):
                if q: q.data.materials[0] = (s.on if on[i] else s.off)[i]
                s.lamps[i].location = s.e.matrix_world @ r2b((1.3 * (-1 if i else 1), 7.2, .6)); s.lamps[i].data.energy = s.spw if on[i] else 0
    def world(s, p): bpy.context.view_layer.update(); w = s.e.matrix_world @ r2b(p); return Vector((w.x, w.z, -w.y))
    def away(s):
        s.put((0, -900, 0))
        for l in s.lamps or (): l.data.energy = 0
# ---- a street of boxes
def house(name, x0, x1, z0, z1, h, color, face, seed=1, shop=None):
    """a house with rows of windows; face = +1 (its front looks to +X) or -1; shop = colour of a lit shop on the ground floor"""
    r = random.Random(seed); wall, trim, frame, off = mat("wall" + color, color, .85), mat("trim" + color, shade(color, 1.18), .7), mat("frame", "#161A2B", .6), mat("winoff", "#20294A", .12, .5); lit = [mat("winA", "#FFA63C", .4, 0, 1.7), mat("winB", "#FF7F2A", .4, 0, 1.2), mat("winC", "#5AA0FF", .4, 0, .9)]; fx = x1 if face > 0 else x0
    def front(d, y0, y1, a, b): return hard((min(fx, fx + d * face), y0, a), (max(fx, fx + d * face), y1, b))
    I = [(box((x0, 0, z0), (x1, h, z1)), wall), (box((x0 - .35, h - .9, z0 - .35), (x1 + .35, h + .5, z1 + .35)), trim), (box((x0 - .2, 8.6, z0 - .2), (x1 + .2, 9.3, z1 + .2)), trim)]; n = max(1, int((z1 - z0) // 5.4)); p = (z1 - z0) / n; m = max(1, int((x1 - x0) // 6))
    for y in np.arange(11, h - 4, 6.2):
        for i in range(n): c = z0 + (i + .5) * p; I += [(front(.22, y - .25, y + 3.75, c - 1.55, c + 1.55), frame), (front(.30, y, y + 3.5, c - 1.3, c + 1.3), r.choice(lit) if r.random() < .46 else off), (front(.62, y - .55, y - .2, c - 1.8, c + 1.8), trim)]
        for zf, sg in ((z1, 1), (z0, -1)):
            for i in range(m): c = x0 + (i + .5) * (x1 - x0) / m; I.append((hard((c - 1.3, y, min(zf, zf + .25 * sg)), (c + 1.3, y + 3.5, max(zf, zf + .25 * sg))), r.choice(lit) if r.random() < .4 else off))
    if shop:
        sm, aw = mat("shop" + shop, shop, .4, 0, 2.0), mat("awning" + shop, shade(shop, .75), .7); A = [(0, 8.2), (3.0, 6.6), (3.0, 6.2), (0, 7.8)]; V = [(fx + d * face, y, z) for z in (z0 + .8, z1 - .8) for d, y in A]; I += [(front(.3, 1.2, 6.6, z0 + 1.5, z1 - 1.5), mat("shopglass", "#FFAE52", .3, 0, 1.0)), (front(.35, .2, 1.2, z0 + 1.2, z1 - 1.2), frame), ((V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), aw), (front(.5, 9.6, 10.3, (z0 + z1) / 2 - 4, (z0 + z1) / 2 + 4), sm)] + [(front(.5, .6, 6.8, c - .18, c + .18), frame) for c in np.linspace(z0 + 1.5, z1 - 1.5, 4)]
    return thing(name, mesh(name, I, 30), weighted=False)
def street(F, z0=-260, z1=160, half=13, walk=9, seed=3, lit=5, gap=None):
    """a city street along Z. half = half width of the road, walk = width of the pavement; lit = how many street lamps really throw light (near z 0); gap = (from, to): a side street on the right (+X)"""
    r = random.Random(seed); road, line, kerb, pav, pav2 = mat("road", "#2B3150", .72), mat("roadline", "#E9EDF8", .6, 0, .12), mat("kerb", "#8C93AD", .8), mat("pave", "#69718F", .8), mat("pave2", "#5D6583", .8); I = [(hard((-half - 70, -1, z0), (half + 70, 0, z1)), road)] + [(hard((-.22, 0, z), (.22, .03, z + 6)), line) for z in np.arange(z0 + 4, z1, 12)] + [(hard((min(s * (half - 1.1), s * (half - .8)), 0, z0), (max(s * (half - 1.1), s * (half - .8)), .03, z1)), line) for s in (-1, 1)] + [(hard((x - .75, 0, z), (x + .75, .035, z + 7)), line) for z in (-96, 24) for x in np.arange(-half + 2.2, half - 1.5, 2.9)]
    for s in (-1, 1):
        for a0, a1 in ([(z0, z1)] if s < 0 or not gap else [(z0, gap[0]), (gap[1], z1)]):
            a, b = sorted((s * half, s * (half + .7))); I.append((hard((a, 0, a0), (b, .62, a1)), kerb)); a, b = sorted((s * (half + .7), s * (half + walk)))
            for i, z in enumerate(np.arange(a0, a1 - .1, 6)): I += [(hard((a + k * (b - a) / 2 + .05, 0, z + .05), (a + (k + 1) * (b - a) / 2 - .05, .6, min(a1, z + 6) - .05)), (pav, pav2)[(i + k) % 2]) for k in range(2)]
    thing("street", mesh("street", I, 30), weighted=False); C = ["#3A4580", "#57408A", "#2F5C86", "#7A4668", "#46508F", "#8A5548", "#35406F"]; SH = ["#FF8A1E", "#25D0C8", "#FF4F7B", "#FFC22E", "#5B8CFF"]
    for s in (-1, 1):
        z, i = z0, 0
        while z < z1 - 8:
            e = min(z + r.choice((22, 26, 30, 34)), z1); h, dd = r.uniform(30, 62), r.uniform(18, 26)
            if s > 0 and gap and z < gap[1] and e > gap[0]:
                if z < gap[0] - 8: e = gap[0]
                else: z = gap[1]; continue
            a, b = sorted((s * (half + walk), s * (half + walk + dd))); house(f"house{s}{i}", a, b, z + .3, e - .3, h, r.choice(C), -s, seed * 100 + i + 50 * s, r.choice(SH) if r.random() < .75 else None); z = e; i += 1
    pole, bulb = mat("pole", "#151A2C", .5, .4), mat("bulb", "#FFC26A", .4, 0, 7); me = mesh("streetlamp", [(rblock((.9, .5, .9), (0, .85, 0), .1, .1, 2), pole), (cyl(.20, 12, (0, 6.6, 0), n=10), pole), (rblock((.3, .3, 3.6), (0, 12.5, -1.6), .08, .08, 2), pole), (rblock((.9, .35, 1.9), (0, 12.3, -3.0), .15, .1, 3), pole), (rblock((.7, .14, 1.6), (0, 12.08, -3.0), .1, .05, 2), bulb)], 35); L = []
    for z in np.arange(z0 + 20, z1, 30):
        for s in (-1, 1):
            zz = z + 15 * (s > 0)
            if s > 0 and gap and gap[0] - 2 < zz < gap[1] + 2: continue
            q = thing("streetlamp", me); q.location = r2b((s * (half + 1.6), 0, zz)); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = turn(0, 90 * s, 0); L.append((abs(zz), s * (half - 1.4), zz))
    for k, (_, x, z) in enumerate(sorted(L)[:lit]): F.lamp(f"street{k}", (x, 11.6, z), 5200, (1, .74, .42), .5, 46, k < 2)
    return F
def clutter(F, places):
    """things on the street: places = [(kind, x, z, yaw)], kinds: crate, cone, bin, hydrant, barrier"""
    wood, wood2, org, wht, grn, red, ste = mat("crate", "#B97A45", .8), mat("crate2", "#8C5730", .8), mat("cone", "#FF6A1A", .6, 0, .12), mat("roadline", "#E9EDF8", .6, 0, .12), mat("bin", "#2C6E63", .5), mat("hydrant", "#E2382C", .4), mat("pole", "#151A2C", .5, .4); D, R = {}, []
    def make(k):
        if k == "crate": return [(box((-1.4, 0, -1.4), (1.4, 2.8, 1.4)), wood)] + [(box((a - .2, 0, b - .2), (a + .2, 2.86, b + .2)), wood2) for a in (-1.3, 1.3) for b in (-1.3, 1.3)] + [(box((-1.48, y, -1.48), (1.48, y + .36, 1.48)), wood2) for y in (.0, 2.5)]
        if k == "cone": return [(rblock((1.5, .16, 1.5), (0, .08, 0), .15, .05, 3), org), (cyl(.55, 1.9, (0, 1.1, 0), n=18, r2=.12), org), (cyl(.46, .42, (0, 1.1, 0), n=18, r2=.37), wht)]
        if k == "bin": return [(rblock((2.0, 2.8, 2.0), (0, 1.4, 0), .3, .1, 4), grn), (rblock((2.2, .4, 2.2), (0, 2.95, 0), .35, .15, 4), ste)]
        if k == "hydrant": return [(cyl(.42, 1.7, (0, .9, 0), n=16), red), (cyl(.6, .2, (0, .1, 0), n=16), red), (cyl(.5, .25, (0, 1.75, 0), n=16, r2=.25), red), (cyl(.2, 1.3, (0, 1.2, 0), "x", 12), red)]
        slant = lambda a: ([(x + (y - 2.1) * .6, y, z) for x, y, z in hard((a, 2.1, -.17), (a + .8, 3.2, .17))[0]], hard((0, 0, 0), (1, 1, 1))[1]); return [(box((-3.4, 2.1, -.14), (3.4, 3.2, .14)), wht)] + [(slant(a), org) for a in (-3.3, -1.7, -.1, 1.5)] + [(box((a - .14, 0, -.8), (a + .14, 2.2, .8)), ste) for a in (-2.8, 2.8)]
    for k, x, z, y in places:
        if k not in D: D[k] = mesh(k, make(k), 32, bevel=.05 if k in ("bin", "crate") else 0)
        q = thing("prop_" + k, D[k]); q.location = r2b((x, .6 if abs(x) > 13 else 0, z)); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = turn(0, y, 0); R.append(q)
    return R
# ---- light
def evening(F, height=66, sunturn=-34, power=3.0, strength=.5, fog=.0016, start=70):
    """our evening: dark blue above, orange at the end of the street, warm low sun, cool second light"""
    F.sky(top=(.035, .055, .26), side=(.95, .30, .14), cloud=(.24, .08, .26), light=(.95, .38, .22), strength=strength, cover=.55); F.fog(color=(.30, .12, .20), density=fog, start=start, top=.8); F.sun("cool", power * .30, (.40, .52, 1), (52, 0, sunturn + 170), 4); return F.sun("sun", power, (1, .62, .34), (height, 0, sunturn), 1.2)
def three(F, key=(1, .86, .66), rim=(.35, .6, 1)):
    """two lamps that go with the figure, so that a black suit never gets lost: k(at, eye, power) in every picture"""
    A, B = F.lamp("k_key", (0, -900, 0), 0, key, 1.6, 60), F.lamp("k_rim", (0, -900, 0), 0, rim, 1.2, 60); A.data.use_shadow = B.data.use_shadow = False
    def k(at, eye, power=3600, r=.9):
        a, e = Vector(at), Vector(eye); d = e - a; d.y = 0; d = d.normalized() if d.length > .01 else Vector((0, 0, -1)); s = Vector((-d.z, 0, d.x)); A.location = r2b(a + d * 9 + s * 7 + Vector((0, 11, 0))); B.location = r2b(a - d * 8 - s * 6 + Vector((0, 11, 0))); A.data.energy = power; B.data.energy = power * r
    return k
