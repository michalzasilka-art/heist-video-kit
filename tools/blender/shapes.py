# shapes.py: simple solid shapes with clean round edges, made by code. All sizes in studs, ROBLOX axes (Y up).
from filmkit import *
import bmesh
def rrect(w, d, r, seg=4):
    """a rectangle with round corners in x, z (counter clockwise seen from above in blender)"""
    r = min(r, w / 2 - 1e-3, d / 2 - 1e-3); P = []
    for cx, cz, a0 in ((1, -1, 0), (-1, -1, 90), (-1, 1, 180), (1, 1, 270)):
        for i in range(seg + 1): a = math.radians(a0 + 90 * i / seg); P.append((cx * (w / 2 - r) + r * math.cos(a), cz * (d / 2 - r) - r * math.sin(a)))
    return P
def rblock(size, at=(0, 0, 0), rv=.10, rh=.07, seg=4):
    """(verts, faces) of a block: rv = radius of the standing edges, rh = radius of the top and bottom edge"""
    w, h, d = size; rh = min(rh, h / 2 - 1e-3); L = []
    for i in range(seg + 1): a = math.pi / 2 * i / seg; L.append((rh * (1 - math.sin(a)), -h / 2 + rh * (1 - math.cos(a))))
    L += [(e, -y) for e, y in reversed(L)]; V, F = [], []; n = 4 * (seg + 1)
    for e, y in L: V += [(at[0] + x, at[1] + y, at[2] + z) for x, z in rrect(w - 2 * e, d - 2 * e, max(rv - e, .012), seg)]
    for k in range(len(L) - 1): F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return V, F + [tuple(range(n))[::-1], tuple((len(L) - 1) * n + i for i in range(n))]
def plate(pts, z, t=.05):
    """a flat shape pts [(x, y)] on the front of a figure, its face at z, t thick towards +Z; the order of the points does not matter"""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0: pts = pts[::-1]
    n = len(pts); V = [(x, y, z) for x, y in pts] + [(x, y, z + t) for x, y in pts]; return V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
def cyl(r, h, at=(0, 0, 0), axis="y", n=20, r2=None):
    r2 = r if r2 is None else r2; V = [(math.cos(2 * math.pi * i / n) * q, y, -math.sin(2 * math.pi * i / n) * q) for q, y in ((r, -h / 2), (r2, h / 2)) for i in range(n)]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    if axis == "x": V = [(y, -x, z) for x, y, z in V]
    if axis == "z": V = [(x, -z, y) for x, y, z in V]
    return [(a + at[0], b + at[1], c + at[2]) for a, b, c in V], F
def extrude(pts, x0, x1, top=1.0):
    """a side view pts [(z, y)] pulled from x0 to x1 (car bodies); top < 1 makes the upper points narrower"""
    ys = [p[1] for p in pts]; lo, hi = min(ys), max(ys); k = lambda y: 1 - (1 - top) * (y - lo) / max(1e-6, hi - lo)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]
    n = len(pts); V = [(x0 * k(y), y, z) for z, y in pts] + [(x1 * k(y), y, z) for z, y in pts]; return V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
def mesh(name, items, smooth=35, bevel=0, origin=(0, 0, 0)):
    """one mesh of many shapes: items = [((verts, faces), material), ...]"""
    V, F, I, MS = [], [], [], []
    for (v, f), m in items:
        if m not in MS: MS.append(m)
        k = len(V); V += [r2b((a[0] - origin[0], a[1] - origin[1], a[2] - origin[2])) for a in v]; F += [tuple(i + k for i in q) for q in f]; I += [MS.index(m)] * len(f)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(m) for m in MS]; me.polygons.foreach_set("material_index", I); me.update(); b = bmesh.new(); b.from_mesh(me)
    if bevel: E = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]; bmesh.ops.bevel(b, geom=E, offset=bevel, segments=2, profile=.6, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth)); return me
def thing(name, me, parent=None, weighted=True, shadow=True):
    q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); q.parent = parent; q.visible_shadow = shadow
    if weighted: m = q.modifiers.new("w", "WEIGHTED_NORMAL"); m.keep_sharp = True
    return q
def box(a, b): return rblock([b[i] - a[i] for i in range(3)], [(a[i] + b[i]) / 2 for i in range(3)], .012, .012, 1)
def hard(a, b):
    """a plain box from corner a to corner b: 6 faces, for things that are there many times"""
    V = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def textmesh(text, size=1, depth=.03, font=None):
    """a line of text as (verts, faces) in the plane x, y looking to -Z, its middle at 0"""
    c = bpy.data.curves.new("t", "FONT"); c.body = text; c.size = size; c.extrude = depth / 2; c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 3
    if font: c.font = font
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = [(-v.co.x, v.co.y, -v.co.z) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return V, F
def moved(vf, at=(0, 0, 0), yaw=0, size=1):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return [((x * c + z * s) * size + at[0], y * size + at[1], (-x * s + z * c) * size + at[2]) for x, y, z in vf[0]], vf[1]
def shade(color, k):
    """a hex colour made darker (k < 1) or mixed with white (k > 1)"""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; c = [v * k if k <= 1 else v + (255 - v) * (k - 1) for v in c]; return "#" + "".join(f"{int(clamp(v, 0, 255)):02X}" for v in c)
