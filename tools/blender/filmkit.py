# filmkit.py: what every film shares.   from filmkit import *;  F = Film();  F.sky(); F.sun();  F.shoot("hook", 1.2, move)
#   ROBLOX axes everywhere: X right, Y up, Z; a figure with yaw 0 looks to -Z; 1 unit = 1 stud. move(t, u) sets everything for the time t (u = 0..1); then one picture is rendered.
#   arguments after "--":  out=<folder>  [w=540] [fps=30] [n=16 samples] [only=hook,jump] [t=.1,.5,.9 single pictures on one sheet, shares of the shot] [again=1] [cols=5] [nowords=1]
import bpy, sys, os, math, json, random, time, numpy as np
from mathutils import Vector, Matrix, Quaternion, noise as mnoise
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE); from rig import Figure, turn, r2b
ARG = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:] if "=" in x) if "--" in sys.argv else {}
W = int(ARG.get("w", 540)); H = int(ARG.get("h", W * 16 // 9)); FPS = float(ARG.get("fps", 30)); ONLY = ARG["only"].split(",") if "only" in ARG else None; TIMES = [float(x) for x in ARG["t"].split(",")] if "t" in ARG else None; OUTDIR = os.path.abspath(ARG.get("out", os.path.join(ROOT, "build", "frames")))
def character(path=None):
    """the colours of the hero: character.json in the root of the kit (or hero=<file>)"""
    with open(path or ARG.get("hero") or os.path.join(ROOT, "character.json"), encoding="utf8") as f: c = json.load(f)
    return {"mask": "#1FD36B", "suit": "#15161C", "shirt": "#F1F4FA", "skin": "#08080B", **c, "tie": c.get("tie") or c.get("mask") or "#1FD36B", "letters": c.get("letters") or c.get("mask") or "#1FD36B"}
HERO = character()

clamp = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
def ease(t, a=0.0, b=1.0): x = clamp((t - a) / (b - a) if b != a else float(t >= a)); return x * x * (3 - 2 * x)
def out(t, a=0.0, b=1.0): x = clamp((t - a) / (b - a)); return 1 - (1 - x) ** 3
def into(t, a=0.0, b=1.0): x = clamp((t - a) / (b - a)); return x ** 3
def back(t, a=0.0, b=1.0, s=1.9): x = clamp((t - a) / (b - a)) - 1; return x * x * ((s + 1) * x + s) + 1      # shoots a little over the goal
def spring(t, a=0.0, f=3.2, d=5.0): x = t - a; return 0.0 if x <= 0 else 1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x)
def bump(t, a, b): x = clamp((t - a) / (b - a)); return math.sin(math.pi * x)
def mix(a, b, k): return a + (b - a) * k if not isinstance(a, (tuple, list)) else tuple(x + (y - x) * k for x, y in zip(a, b))
def track(t, keys, e=ease):
    """track(t, [(0, v0), (.5, v1), ...]) numbers or tuples, eased between the keys"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: return mix(x, y, e(t, a, b))
    return keys[-1][1]
def spline(t, keys):
    """smooth path through keys [(time, (x,y,z)), ...]"""
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    i = next(i for i in range(len(keys) - 1) if t <= keys[i + 1][0]); g = lambda j: keys[clamp(j, 0, len(keys) - 1)]; (t0, p0), (t1, p1), (t2, p2), (t3, p3) = g(i - 1), g(i), g(i + 1), g(i + 2); u = (t - t1) / (t2 - t1); R = []
    for a, b, c, d in zip(p0, p1, p2, p3): m1 = (c - a) / max(1e-6, t2 - t0) * (t2 - t1); m2 = (d - b) / max(1e-6, t3 - t1) * (t2 - t1); R.append((2 * u ** 3 - 3 * u ** 2 + 1) * b + (u ** 3 - 2 * u ** 2 + u) * m1 + (-2 * u ** 3 + 3 * u ** 2) * c + (u ** 3 - u ** 2) * m2)
    return tuple(R)
def wob(t, seed, f=1.0): return mnoise.noise(Vector((t * f, seed * 7.31, seed * 1.7)))
def mat(name, color, rough=.6, metal=0, glow=0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = tuple(((int(color[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(color[i:i + 2], 16) > 10 else int(color[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if glow: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = glow
    if alpha < 1: b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True
    return m
def empty(name, parent=None): e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.rotation_mode = "QUATERNION"; return e
class Film:
    def __init__(s, look="AgX - High Contrast", exposure=.35, blend=None):
        """blend = a .blend file with a finished scene (your own map); without it the scene starts empty"""
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)) if blend else bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.t = 0; s.fogged = False; s.words = []; s.near = .6
        sc.render.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = int(ARG.get("n", 16)); e.use_raytracing = True; e.ray_tracing_method = "SCREEN"; e.fast_gi_method = "GLOBAL_ILLUMINATION"; e.use_shadows = True; e.shadow_resolution_scale = 1.0; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.shadow_pool_size = "1024"
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = look; sc.view_settings.exposure = exposure; sc.render.use_persistent_data = True
        cam = bpy.data.cameras.new("cam"); s.cam = bpy.data.objects.new("cam", cam); sc.collection.objects.link(s.cam); sc.camera = s.cam; cam.sensor_fit = "VERTICAL"; cam.clip_start, cam.clip_end = .15, 9000; s.cam.rotation_mode = "QUATERNION"; s.points = []
    def glowup(s, k):
        for m in bpy.data.materials:
            b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
            if b and b.inputs["Emission Strength"].default_value > 0 and max(b.inputs["Emission Color"].default_value[:3]) > .001: b.inputs["Emission Strength"].default_value = k
    # ---- sky, light, sea
    def sky(s, top=(.012, .022, .05), side=(.10, .17, .26), cloud=(.045, .07, .12), light=(.30, .42, .58), strength=1.0, cover=.5):
        w = bpy.data.worlds.new("sky"); s.sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
        m = lambda op, a, b=None, c=None: s._math(N, L, op, a, b, c); up = m("MAXIMUM", sep.outputs[2], .0); dn = m("ADD", up, .16); cx, cy = m("DIVIDE", sep.outputs[0], dn), m("DIVIDE", sep.outputs[1], dn); s.wind = N.new("ShaderNodeValue"); com = N.new("ShaderNodeCombineXYZ"); L.new(m("ADD", cx, s.wind.outputs[0]), com.inputs[0]); L.new(cy, com.inputs[1]); L.new(m("MULTIPLY", s.wind.outputs[0], .35), com.inputs[2])
        n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .85; n1.inputs["Detail"].default_value = 7; n1.inputs["Roughness"].default_value = .56; n1.inputs["Distortion"].default_value = .5; L.new(com.outputs[0], n1.inputs["Vector"])
        ramp = lambda fac, *st: s._ramp(N, L, fac, st); base = ramp(sep.outputs[2], (0, side), (.18, mix(side, top, .55)), (.6, top)); cl = ramp(n1.outputs[0], (.30, cloud), (.52, mix(cloud, light, .28)), (.70, light)); f = ramp(n1.outputs[0], (cover - .16, (0, 0, 0)), (cover + .06, (1, 1, 1)))
        hz = ramp(sep.outputs[2], (0, (.0,) * 3), (.05, (.55,) * 3), (.2, (1,) * 3)); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(m("MULTIPLY", s._bw(N, L, f), s._bw(N, L, hz)), mx.inputs["Factor"]); L.new(base, mx.inputs[6]); L.new(cl, mx.inputs[7])
        s.flash = N.new("ShaderNodeValue"); s.flash.outputs[0].default_value = 0; add = N.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs["Factor"].default_value = 1; L.new(mx.outputs[2], add.inputs[6]); fl = N.new("ShaderNodeMix"); fl.data_type = "RGBA"; fl.blend_type = "MULTIPLY"; fl.inputs["Factor"].default_value = 1; L.new(ramp(n1.outputs[0], (.32, (.06, .08, .14)), (.72, (.75, .85, 1))), fl.inputs[6]); cc = N.new("ShaderNodeCombineColor"); [L.new(s.flash.outputs[0], cc.inputs[i]) for i in range(3)]; L.new(cc.outputs[0], fl.inputs[7]); L.new(fl.outputs[2], add.inputs[7]); L.new(add.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength; s.bg = bg
    def _math(s, N, L, op, a, b=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def _bw(s, N, L, c): n = N.new("ShaderNodeRGBToBW"); L.new(c, n.inputs[0]); return n.outputs[0]
    def _ramp(s, N, L, fac, st):
        r = N.new("ShaderNodeValToRGB"); L.new(fac, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = (*c, 1)
        return r.outputs[0]
    def fog(s, color=(.10, .17, .26), density=.0011, start=60, top=.93):
        """air between the camera and the things: all materials"""
        g = bpy.data.node_groups.new("Fog", "ShaderNodeTree"); g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader"); N, L = g.nodes, g.links; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); cd = N.new("ShaderNodeCameraData"); d = s._math(N, L, "MAXIMUM", s._math(N, L, "SUBTRACT", cd.outputs["View Distance"], start), 0.0); s.fogd = N.new("ShaderNodeValue"); s.fogd.outputs[0].default_value = density
        k = s._math(N, L, "MULTIPLY", s._math(N, L, "SUBTRACT", 1.0, s._math(N, L, "EXPONENT", s._math(N, L, "MULTIPLY", s._math(N, L, "MULTIPLY", d, s.fogd.outputs[0]), -1.0), None)), top); lp = N.new("ShaderNodeLightPath"); k = s._math(N, L, "MULTIPLY", k, lp.outputs["Is Camera Ray"]); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); s.fogem = em; mx = N.new("ShaderNodeMixShader"); L.new(k, mx.inputs[0]); L.new(i.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        s.foggroup = g; s.fogged = True; s.fogall()
    def fogall(s):
        for m in bpy.data.materials:
            if not m.node_tree or m.get("nofog") or any(n.type == "GROUP" and n.node_tree == s.foggroup for n in m.node_tree.nodes): continue
            o = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if not o or not o.inputs[0].links: continue
            b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if b and (b.inputs["Alpha"].default_value < .99 or b.inputs["Alpha"].links): continue
            a = o.inputs[0].links[0].from_socket; q = m.node_tree.nodes.new("ShaderNodeGroup"); q.node_tree = s.foggroup; m.node_tree.links.new(a, q.inputs[0]); m.node_tree.links.new(q.outputs[0], o.inputs[0])
    def sun(s, name="moon", energy=2.2, color=(.62, .78, 1), rot=(48, 0, 30), angle=.6): l = bpy.data.lights.new(name, "SUN"); l.energy, l.color, l.angle = energy, color, math.radians(angle); q = bpy.data.objects.new(name, l); q.rotation_euler = [math.radians(v) for v in rot]; s.sc.collection.objects.link(q); return q
    def lamp(s, name, at, power, color=(1, .82, .55), size=.6, reach=60, shadow=True, kind="POINT"): l = bpy.data.lights.new(name, kind); l.energy, l.color = power, color; l.use_shadow = shadow; l.use_custom_distance = True; l.cutoff_distance = reach; l.shadow_soft_size = size; q = bpy.data.objects.new(name, l); q.location = r2b(at); s.sc.collection.objects.link(q); return q
    def aim(s, q, eye, to): q.location = r2b(eye); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (r2b(to) - r2b(eye)).to_track_quat("-Z", "Y")
    def beam(s, name, length=260, r0=1.4, r1=17, color=(1, .93, .75), strength=.55):
        """light cone of a searchlight: axis -Z of the object like a lamp; brighter near the lamp and in the middle"""
        n = 40; V = [(r0 * math.cos(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * i / n), 0) for i in range(n)] + [(r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), -length) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); [setattr(p, "use_smooth", True) for p in me.polygons]; q = bpy.data.objects.new(name, me); s.sc.collection.objects.link(q); q.visible_shadow = False
        m = bpy.data.materials.new(name); m.use_nodes = True; m["nofog"] = 1; m.surface_render_method = "BLENDED"; m.use_backface_culling = False; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, em, tr, ad = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeAddShader"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; f = s._math(N, L, "POWER", s._math(N, L, "SUBTRACT", 1.0, lw.outputs["Facing"]), 2.2); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); fall = s._math(N, L, "POWER", s._math(N, L, "MAXIMUM", s._math(N, L, "ADD", s._math(N, L, "DIVIDE", sp.outputs[2], float(length)), 1.0), 0.0), 1.7); v = N.new("ShaderNodeValue"); v.outputs[0].default_value = strength; L.new(s._math(N, L, "MULTIPLY", s._math(N, L, "MULTIPLY", f, fall), v.outputs[0]), em.inputs[1]); em.inputs[0].default_value = (*color, 1); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); me.materials.append(m); q["v"] = 1; return q
    def bolt(s, seed, a, b, width=2.2, name="bolt"):
        """a lightning from a to b (points), white, with side branches"""
        g = random.Random(seed); V, F = [], []
        def line(p, q, w, depth):
            pts = [Vector(p), Vector(q)]
            for _ in range(5): pts = [x for i in range(len(pts) - 1) for x in (pts[i], (pts[i] + pts[i + 1]) / 2 + Vector([g.uniform(-1, 1) for _ in range(3)]) * (pts[i + 1] - pts[i]).length * .2)] + [pts[-1]]
            for i in range(len(pts) - 1):
                k0, k1 = w * (1 - .7 * i / len(pts)), w * (1 - .7 * (i + 1) / len(pts)); n = len(V)
                for c, k in ((pts[i], k0), (pts[i + 1], k1)): V.extend([c + Vector((k, 0, 0)), c + Vector((-k / 2, k * .87, 0)), c + Vector((-k / 2, -k * .87, 0))])
                F.extend([(n + j, n + (j + 1) % 3, n + 3 + (j + 1) % 3, n + 3 + j) for j in range(3)])
                if depth and g.random() < .13: line(pts[i], pts[i] + (Vector(q) - Vector(p)).length * .3 * Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1.1, -.3))), k0 * .5, depth - 1)
        line(r2b(a), r2b(b), width, 2); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); m = mat("boltlight", "#CFE4FF", .5, 0, 26); m["nofog"] = 1; me.materials.append(m); q = bpy.data.objects.new(name, me); s.sc.collection.objects.link(q); q.visible_shadow = False; q.hide_render = True; return q
    def storm(s, **k):
        """night with lightning: sky, air, a cold moon; then v = F.strike(t, .4, 1.9) in every picture"""
        s.sky(**k); s.fog(); s.moon = s.sun(); s.lightning = s.sun("lightning", 0, (.8, .9, 1), (40, 0, -60), 2)
    def strike(s, t, *times):
        """brightness of the lightning at the time t: two or three short flashes for each strike"""
        v = 0
        for a in times:
            for d, g in ((0, 1), (.10, .55), (.21, .8)): x = t - a - d; v = max(v, g * math.exp(-x / .055) if x >= 0 else 0)
        s.flash.outputs[0].default_value = v * 1.6; s.lightning.data.energy = v * 9; return v
    # ---- camera
    def look(s, eye, to, fov=50, roll=0, shake=0, t=0): e, d = r2b(eye), r2b(to); s.cam.location = e + (Vector([wob(t, 3 + i, 9) for i in range(3)]) * shake if shake else Vector()); q = (d - e).to_track_quat("-Z", "Y"); s.cam.rotation_quaternion = q @ Quaternion((0, 0, 1), math.radians(roll + (wob(t, 9, 8) * shake * 2 if shake else 0))); s.cam.data.angle = math.radians(fov); s.eye, s.to = eye, to
    # ---- things
    def load(s, path, name=None, at=(0, 0, 0), yaw=0, size=1.0, parent=None):
        """a model of your own: .glb .gltf .obj .fbx (path from the root of the kit or absolute). Returns {part name: object}; R["root"] is the empty that moves everything: put(R["root"], at=..., y=...)"""
        p = path if os.path.isabs(path) else os.path.join(ROOT, path); old = set(bpy.data.objects); e = os.path.splitext(p)[1].lower()
        if not os.path.exists(p): raise SystemExit("MODEL MISSING: " + p + "  (see docs/models-from-roblox.md)")
        if e in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=p)
        elif e == ".obj": bpy.ops.wm.obj_import(filepath=p, forward_axis="NEGATIVE_Z", up_axis="Y")
        elif e == ".fbx": bpy.ops.import_scene.fbx(filepath=p)
        else: raise SystemExit("this kind of file is not known: " + e)
        root = empty(name or os.path.basename(p)); R = {}; new = [q for q in bpy.data.objects if q not in old and q != root]; bpy.context.view_layer.update()
        for q in [q for q in new if q.type == "MESH"]: w = q.matrix_world.copy(); q.parent = root; q.matrix_parent_inverse = Matrix(); q.matrix_basis = w; R[q.name.split(".")[0] if q.name.split(".")[0] not in R else q.name] = q
        for q in [q for q in new if q.type != "MESH"]: bpy.data.objects.remove(q)
        root.location = r2b(at); root.rotation_quaternion = turn(0, yaw, 0); root.scale = (size,) * 3; R["root"] = root; bpy.context.view_layer.update()
        B = [q.matrix_world @ Vector(c) for n, q in R.items() if n != "root" for c in q.bound_box]; d = [round(max(v[i] for v in B) - min(v[i] for v in B), 1) for i in (0, 2, 1)]; print("MODEL", os.path.basename(p), len(R) - 1, "parts, wide/high/deep in studs:", d); s.fogged and s.fogall(); return R
    # ---- filming
    def shoot(s, name, dur, move):
        """all pictures of one shot -> <out>/<name>/0000.jpg ...; pictures that exist are kept (again=1 makes them new)"""
        if ONLY and name not in ONLY: return
        s.fogged and s.fogall(); sc = s.sc; im = sc.render.image_settings; im.file_format = "JPEG" if not TIMES else "PNG"; im.color_mode = "RGB"; im.quality = 96; [w.place(move, dur) for w in s.words]; d = os.path.join(OUTDIR, name); os.makedirs(d, exist_ok=True); t0 = time.time()
        def step(t): s.t = t; move(t, clamp(t / dur)); [w.track(t) for w in s.words]
        if TIMES:
            L = []
            for i, f in enumerate(TIMES):
                p = os.path.join(d, f"t{i}.png"); step(f * dur); sc.render.filepath = p; bpy.ops.render.render(write_still=True); q = bpy.data.images.load(p); a = np.empty(W * H * 4, np.float32); q.pixels.foreach_get(a); L.append(a.reshape(H, W, 4)); bpy.data.images.remove(q); os.remove(p)
            C = min(len(L), int(ARG.get("cols", 5)))
            while len(L) % C: L.append(np.ones_like(L[0]))
            R = np.concatenate([np.concatenate(L[i:i + C], 1) for i in range(0, len(L), C)][::-1], 0); q = bpy.data.images.new("sheet", R.shape[1], R.shape[0]); q.pixels.foreach_set(R.ravel()); q.filepath_raw = os.path.join(OUTDIR, name + ".jpg"); q.file_format = "JPEG"; q.save(); bpy.data.images.remove(q); print("SHEET", os.path.join(OUTDIR, name + ".jpg"), flush=True); return
        # one animation run: the scene stays on the graphics card between two pictures (much faster than one render for each picture)
        n = int(round(dur * FPS)); miss = [i for i in range(n) if "again" in ARG or not os.path.exists(os.path.join(d, f"{i:04d}.jpg"))]; before = lambda sc_, *_: step(sc_.frame_current_final / FPS); h = bpy.app.handlers.frame_change_pre; h.append(before); sc.render.filepath = os.path.join(d, "####"); sc.render.use_overwrite = "again" in ARG; sc.render.use_lock_interface = True
        try:
            if miss: sc.frame_start, sc.frame_end = miss[0], miss[-1]; bpy.ops.render.render(animation=True)
        finally: h.remove(before)
        print(f"SHOT {name}: {len(miss)} of {n} pictures, {time.time() - t0:.1f} s", flush=True)
