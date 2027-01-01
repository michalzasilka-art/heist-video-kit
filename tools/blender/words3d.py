# words3d.py: letters that really stand in the scene: white or the colour of the mask, no outlines
#   w = Word(F, "OUT!", at=(0, 0, 214), width=16, yaw=0, style="wide", color="key", t0=.18, t1=.67, how="rise", smash=(0, 14, 40));  w(t) in every picture
#   yaw 0: the word is read by a camera that looks to -Z (it stands at +Z of the word); yaw 180: camera looks to +Z; yaw -90: camera looks to +X; yaw 90: camera looks to -X.   at = middle of the foot line
from filmkit import *
from shapes import shade
def fontfile(names):
    """first the free fonts in the folder fonts/ (see fonts/README.md), then a heavy font of the system, else the one inside Blender"""
    for n in names:
        for d in (os.path.join(ROOT, "fonts"), "C:/Windows/Fonts", "/System/Library/Fonts/Supplemental", "/Library/Fonts", "/usr/share/fonts/truetype/dejavu"):
            if os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
FT = {"wide": (("Montserrat-Black.ttf", "ariblk.ttf", "Arial Black.ttf", "DejaVuSans-Bold.ttf"), 1, 0), "cond": (("Oswald-Bold.ttf", "impact.ttf", "Impact.ttf", "DejaVuSansCondensed-Bold.ttf"), 1, 0), "ital": (("Montserrat-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"), 1, .25)}
COL = {"white": ("#FFFFFF", 1.2, "#6F7FA6"), "key": (HERO["letters"], .8, shade(HERO["letters"], .38))}      # front colour, glow, colour of the sides
def wmat(name, color, glow):
    m = mat(name, color, .9, 0, glow); m["nofog"] = 1; b = m.node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].default_value; k = .12 if glow > .5 else 1; b.inputs["Base Color"].default_value = (c[0] * k, c[1] * k, c[2] * k, 1); return m
def glyph(ch, style, depth):
    """one letter as a mesh: em = 1, foot line at y 0, middle at x 0; front glows, sides are darker and take the light"""
    f, sx, sk = FT[style]; p = fontfile(f); font = bpy.data.fonts.load(p, check_existing=True) if p else None; c = bpy.data.curves.new("ch", "FONT"); c.body = ch; c.size = 1; c.font = font or c.font; c.extrude = depth / 2; c.resolution_u = 6; o = bpy.data.objects.new("ch", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); n = len(me.vertices); a = np.empty(n * 3); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); a[:, 0] = a[:, 0] * sx + a[:, 1] * sk; x0, x1 = a[:, 0].min(), a[:, 0].max(); a[:, 0] -= (x0 + x1) / 2; me.vertices.foreach_set("co", a.ravel()); me.update(); return me, x1 - x0
class Word:
    def __init__(s, F, text, at=(0, 0, 0), width=1, size=None, yaw=0, pitch=0, roll=0, style="wide", color="white", t0=0, t1=99, how="pop", smash=None, depth=.20, gap=None, step=.022, glow=None, float_=0, seed=1, g=60, fit=None, turnby=0, tip=0, lock=.88):
        s.F, s.t0, s.t1, s.how, s.smash, s.step, s.fl, s.g = F, t0, t1, how, smash, step, float_, g; hexa, k, side = COL[color]; m0, m1 = wmat(f"word{color}{glow or k}", hexa, glow or k), wmat(f"wordside{color}", side, .12); gap = gap if gap is not None else {"wide": .055, "cond": .05, "ital": .03}[style]
        L, x = [], 0
        for ch in text:
            if ch == " ": x += .26; continue
            me, w = glyph(ch, style, depth); me.materials.clear(); me.materials.append(m0); me.materials.append(m1); fr = np.array([0 if p.normal.z > .5 else 1 for p in me.polygons], np.int32); me.polygons.foreach_set("material_index", fr); L.append((me, x + w / 2)); x += w + gap
        x -= gap; s.k = size or width / x; s.w = x * s.k; s.e = empty("w_" + text); s.at = at; s.rot = (pitch, yaw, roll); r = random.Random(seed); s.L = []
        for i, (me, cx) in enumerate(L):
            q = bpy.data.objects.new("let", me); F.sc.collection.objects.link(q); q.parent = s.e; q.rotation_mode = "QUATERNION"; q.visible_shadow = False; s.L.append((q, (cx - x / 2) * s.k, Vector((r.uniform(-1, 1), r.uniform(.2, 1), r.uniform(-1, 1))), Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), r.uniform(.6, 1.4)))
        s.up = Quaternion((1, 0, 0), math.radians(90)); hide_(s.L, True); s.text, s.fit, s.turnby, s.tip, s.lock, s.base, s.dq = text, fit, turnby, tip, lock, None, None; F.words = F.words + [s]
    def __call__(s, t):
        if ARG.get("nowords") == "1": return
        at = s.at(t) if callable(s.at) else s.at; rot = s.rot; s.e.location = r2b(tuple(at)); s.e.rotation_mode = "QUATERNION"; s.e.rotation_quaternion = turn(*rot)
        if s.dq is not None: s.e.rotation_quaternion = s.dq
        for i, (q, x, v, ax, sp) in enumerate(s.L):
            a = t - s.t0 - i * s.step; b = t - s.t1 - (0 if s.smash else i * s.step * .5)
            if a < 0 or (b > .10 and not s.smash) or b > 1.6: q.hide_render = True; continue
            q.hide_render = False; p, z, tw = Vector((x, 0, 0)), s.k, Quaternion()
            if s.how == "pop": c = back(a, 0, .11, 2.4); z *= max(.01, c); p.y += .35 * s.k * (1 - c)
            elif s.how == "rise": c = back(a, 0, .15, 1.5); p.y -= 1.0 * s.k * (1 - c)
            elif s.how == "slam": c = ease(a, 0, .09); z *= 2.6 - 1.6 * c; p.z += 1.5 * s.k * (1 - c)
            elif s.how == "fly": c = out(a, 0, .22); p += v * s.k * 2.2 * (1 - c); tw = Quaternion(ax, 3.4 * sp * (1 - c)); z *= max(.01, min(1, a / .06))
            if s.fl: p.y += s.fl * s.k * math.sin(t * 3.1 + i * .7)
            if b > 0 and s.smash: d = Vector(s.smash); w = s.e.rotation_quaternion.inverted() @ r2b(tuple(d)); m = Vector((w.x, w.z, -w.y)); p += (m * (.7 + .5 * abs(v.y)) + v * d.length * .55) * b + Vector((0, -s.g * b * b / 2, 0)); tw = Quaternion(ax, 9 * sp * b); z *= max(.001, 1 - clamp((b - .16) / .12))
            elif b > 0: z *= max(.001, 1 - b / .10)
            q.rotation_quaternion = s.up @ tw; q.location = Vector((p.x, -p.z, p.y)); q.scale = (z,) * 3
    # ---- fit = (t, u, v, distance, share of the picture's width[, last t]): the word stands still in the world, but where the camera has it at (u, v) of the picture at the time t; it gets smaller until it is whole in the picture from t0 to the end
    def corners(s):
        h, w = .36 * s.k, s.w / 2; m, k = s.e.rotation_quaternion, s.e.scale[0]; return [s.e.location + m @ Vector((x * k, 0, z * k)) for x in (-w, w) for z in (0, 2 * h)]
    def screen(s, cam, asp):
        i = (Matrix.Translation(cam.location) @ cam.rotation_quaternion.to_matrix().to_4x4()).inverted(); T = math.tan(cam.data.angle / 2); P = [i @ p for p in s.corners()]; U = [.5 + p.x / max(.01, -p.z) / T / asp / 2 for p in P]; V = [.5 - p.y / max(.01, -p.z) / T / 2 for p in P]; return min(U), max(U), min(V), max(V)
    def place(s, move, dur):
        if ARG.get("nowords") == "1": return
        cam = s.F.cam; asp = W / H; s.end = min(s.t1, dur)
        if s.fit: t, u, v, d, share = s.fit[:5]; move(t, clamp(t / dur)); s.resize(share * 2 * d * math.tan(cam.data.angle / 2) * asp / (s.w / s.k)); s.base, s.yaw0 = s.spot(); s.angle0 = cam.data.angle
        for x in (max(0, s.t0) + .14, (max(0, s.t0) + s.end) / 2, s.end - .04): move(x, clamp(x / dur)); s.track(x); b = s.screen(cam, asp); print(f"WORD {s.text} t {x:.2f}: x {b[0]:.2f} to {b[1]:.2f}, y {b[2]:.2f} to {b[3]:.2f}")
    def spot(s):
        """where the camera has the word now, and which way it must look"""
        cam, (_, u, v, d) = s.F.cam, s.fit[:4]; q = cam.rotation_quaternion; T = math.tan(cam.data.angle / 2); f, right, up = (q @ Vector(x) for x in ((0, 0, -1), (1, 0, 0), (0, 1, 0))); return cam.location + (f + right * ((u - .5) * 2 * T * W / H) - up * ((v - .5) * 2 * T)) * d, math.atan2(-f.x, f.y)
    def track(s, t):
        """after the camera has moved: 85 % of the way with it, so that the word stays whole in the picture but still drifts and turns like a thing in the room"""
        if not s.fit or (ARG.get("nowords") == "1"): return
        c, yaw = s.spot(); d = (yaw - s.yaw0 + math.pi) % (2 * math.pi) - math.pi; k = clamp((t - max(0, s.t0)) / max(.01, s.end - max(0, s.t0))); s.dq = Quaternion((0, 0, 1), s.yaw0 + .85 * d + math.radians(s.turnby * (1.25 - 1.6 * k))) @ Quaternion((1, 0, 0), math.radians(s.tip)); z = math.tan(s.F.cam.data.angle / 2) / math.tan(s.angle0 / 2); s.e.scale = (z ** .85,) * 3
        s.e.rotation_quaternion = s.dq; s.e.location = s.base.lerp(c, s.lock) - s.dq @ Vector((0, 0, .36 * s.k * s.e.scale[0]))
    def resize(s, k):
        f = k / s.k; s.k = k; s.w *= f; s.L = [(q, x * f, v, ax, sp) for q, x, v, ax, sp in s.L]
def hide_(L, off):
    for q in L: q[0].hide_render = off
