# hero.py: the figures, built by code from simple parts (no avatar file needed).
#   A = hero(F)                       the hero in the colours of character.json
#   B = hero(F, mask="#FF8A1E")       a friend or a member of the crew in another colour
#   G = officer(F)                    a police officer (cap, dark glasses, badge)
#   Black smooth head without hair, mask with BLACK holes (never eyes), black suit, white shirt, tie, white cuffs, black gloves.
from shapes import *
from rig import JOINTS
def cloth(name, color, rough=.82, grain=.10):
    """a dark woven stuff: a very fine noise in the surface, a soft light edge"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, color, rough); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t, n, u = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeBump"); n.inputs["Scale"].default_value = 34; n.inputs["Detail"].default_value = 3; u.inputs["Strength"].default_value = grain; u.inputs["Distance"].default_value = .03; L.new(t.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"]); b.inputs["Sheen Weight"].default_value = .25; b.inputs["Sheen Roughness"].default_value = .4; return m
def limb(k, y0, y1, w, x=0, d=None, rv=.10, rh=.08): return rblock((w, y1 - y0, d or w), (x, (y0 + y1) / 2, 0), rv, rh)
HW, HR = .66, .34      # half width of the head, radius of its standing edges
def onhead(x, lift):
    """z of the front of the head at x, lifted"""
    a = abs(x) - (HW - HR); return -(HW + lift) if a <= 0 else -(HW - HR) - math.sqrt(max(0, (HR + lift) ** 2 - a * a))
def soft(P, keep=(), n=2):
    """cuts the corners of a closed line; the points in keep stay sharp"""
    for _ in range(n):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]): Q += [a if a in keep else (a[0] * .78 + b[0] * .22, a[1] * .78 + b[1] * .22), b if b in keep else (a[0] * .22 + b[0] * .78, a[1] * .22 + b[1] * .78)]
        P = [p for i, p in enumerate(Q) if p != Q[i - 1]]
    return P
def maskmesh(m, y=5.0, holes=True, lift=.045):
    """the mask: a band with two swept holes that lies round the front of the head"""
    half = [(0, .085), (.17, .15), (.40, .225), (.635, .335), (.625, .03), (.50, -.17), (.27, -.245), (.11, -.14), (0, -.06)]; tip = (.635, .335); O = soft(half + [(-a, b) for a, b in half[-2:0:-1]], (tip, (-tip[0], tip[1]))); E = [(.125, .035), (.30, .105), (.535, .18), (.525, .0), (.42, -.105), (.27, -.145), (.155, -.07)]
    c = bpy.data.curves.new("mask", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"
    for P in [O] + ([soft(E, (E[2],)), soft([(-a, b) for a, b in E], ((-E[2][0], E[2][1]),))] if holes else []): s = c.splines.new("POLY"); s.points.add(len(P) - 1); [s.points[i].co.__setitem__(slice(0, 4), (a, b, 0, 1)) for i, (a, b) in enumerate(P)]; s.use_cyclic_u = True
    o = bpy.data.objects.new("mask", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    for i in range(-16, 17): bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), dist=1e-5, plane_co=(i * .04, 0, 0), plane_no=(1, 0, 0))
    F = list(b.faces); r = bmesh.ops.extrude_face_region(b, geom=F); top = {v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)}; J = r2b(JOINTS["Head"][0]); E2 = []
    for v in b.verts: x, h = v.co.x, v.co.y; v.co = r2b((x, y + h, onhead(x, lift if v in top else -.03))) - J
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40)); return me
def body(c, M, suit, extra):
    """the parts all figures share; M = materials, extra(add) adds the details"""
    P = {k: [] for k in JOINTS}; add = lambda j, vf, m: P[j].append((vf, m)); S = suit
    add("Hips", limb("Hips", 2.165, 3.05, 2.13, d=1.055), M["legs"]); add("Chest", limb("Chest", 2.585, 4.31, 2.154, d=1.077, rv=.12, rh=.10), S); add("Head", rblock((2 * HW, 1.30, 2 * HW), (0, 4.958, 0), HR, .24, 7), M["head"])
    for s, x in (("R", 1), ("L", -1)):
        add("Arm" + s, limb("", 3.06, 4.31, 1.06, 1.62 * x, rh=.10), S); add("Fore" + s, limb("", 2.43, 3.54, 1.03, 1.62 * x), S); add("Hand" + s, limb("", 2.06, 2.78, .95, 1.62 * x, rv=.14, rh=.12), M["hand"]); add("Leg" + s, limb("", 1.21, 2.60, 1.05, .539 * x), M["legs"]); add("Shin" + s, limb("", .30, 1.68, 1.03, .539 * x), M["legs"]); add("Foot" + s, rblock((1.05, .34, 1.12), (.539 * x, .17, -.03), .14, .10), M["shoe"])
    extra(add); return P
def figure(F, name, P, more=()):
    A = Figure(name, [(k, mesh(k, v, 32, origin=JOINTS[k][0])) for k, v in P.items() if v] + list(more))
    for q in A.parts:
        if "mask" not in q.name: m = q.modifiers.new("w", "WEIGHTED_NORMAL"); m.keep_sharp = True
    F.fogged and F.fogall(); return A
def hero(F, name="Hero", **colors):
    c = {**HERO, **({"tie": colors["mask"]} if "mask" in colors else {}), **colors}; k = c["suit"]; S = cloth("suit" + k, k); lap = cloth("lapel" + k, shade(k, 1.05), .6, .05); dark = mat("seam" + k, shade(k, .45), .8); white = mat("shirt" + c["shirt"], c["shirt"], .7); tie = mat("tie" + c["tie"], c["tie"], .42, 0, .12); msk = mat("mask" + c["mask"], c["mask"], .35, 0, .35); head = mat("head" + c["skin"], c["skin"], .62); glove = mat("glove", "#0B0B0F", .7); shoe = mat("shoe", "#060608", .22); btn = mat("button", "#2C2E38", .3)
    def extra(add):
        f = -.5385; fold = lambda P, z, m, t=.05: (add("Chest", plate(P, z, t), m), add("Chest", plate([(-a, b) for a, b in P], z, t), m))
        add("Chest", plate([(-.40, 4.27), (.40, 4.27), (0, 3.10)], f - .008, .04), white); fold([(.30, 4.30), (.62, 4.27), (.66, 3.92), (.80, 3.86), (.10, 3.04), (-.02, 3.10)], f - .035, lap); fold([(.0, 4.28), (.36, 4.30), (.24, 4.02)], f - .055, white); add("Chest", plate([(-.012, 3.06), (.012, 3.06), (.012, 2.62), (-.012, 2.62)], f - .006, .02), dark)
        for y in (2.95, 2.72): add("Chest", cyl(.045, .04, (.07, y, f - .012), "z", 14), btn)
        add("Chest", plate([(-.46, 3.66), (-.86, 3.66), (-.86, 3.60), (-.46, 3.60)], f - .018, .03), lap); add("Chest", plate([(-.52, 3.66), (-.80, 3.66), (-.60, 3.90)], f - .014, .02), tie); add("Chest", plate([(-.012, 2.6), (.012, 2.6), (.012, 4.24), (-.012, 4.24)], .535, .012), dark)
        fold([(.45, 2.80), (.95, 2.80), (.95, 2.68), (.45, 2.68)], f - .012, lap, .03); add("Tie", plate([(-.13, 4.27), (.13, 4.27), (.085, 4.06), (-.085, 4.06)], f - .095, .07), tie); add("Tie", plate([(-.085, 4.06), (.085, 4.06), (.135, 3.62), (-.135, 3.62)], f - .070, .04), tie); add("TieLow", plate([(-.135, 3.62), (.135, 3.62), (.165, 3.34), (0, 3.16), (-.165, 3.34)], f - .070, .04), tie)
        for s, x in (("R", 1.62), ("L", -1.62)): add("Fore" + s, rblock((1.056, .10, 1.056), (x, 2.52, 0), .11, .02), white)
        add("Head", rblock((2 * HW + .03, .11, 2 * HW + .03), (0, 5.07, .012), HR, .02, 7), mat("strap" + c["mask"], shade(c["mask"], .55), .5))
    return figure(F, name, body(c, dict(legs=S, head=head, hand=glove, shoe=shoe), S, extra), [("Head", maskmesh(msk))])
def officer(F, name="Officer", suit="#20356F", skin="#E0AE84"):
    S = cloth("uniform" + suit, suit, .75); legs = cloth("uniformlegs", shade(suit, .55)); dark = mat("leather", "#0D0E14", .35); gold = mat("badge", "#FFC53D", .25, .8); white = mat("policetext", "#F4F7FF", .5, 0, .3); glass = mat("glasses", "#07090F", .08, .3); cap = cloth("cap" + suit, shade(suit, .8), .6)
    def extra(add):
        f = -.5385; add("Hips", rblock((2.17, .24, 1.10), (0, 2.58, 0), .10, .04), dark); add("Hips", rblock((.34, .22, .08), (0, 2.58, f - .03), .05, .03), gold); add("Chest", plate([(-.34, 3.95), (-.62, 3.95), (-.64, 3.70), (-.48, 3.52), (-.32, 3.70)], f - .03, .05), gold); add("Chest", plate([(-.20, 4.30), (.20, 4.30), (.09, 4.05), (.14, 3.0), (0, 2.86), (-.14, 3.0), (-.09, 4.05)], f - .03, .05), dark)
        add("Chest", moved(textmesh("POLICE", .52, .03), (0, 3.62, .55), 180), white); add("Chest", moved(textmesh("POLICE", .22, .03), (.56, 3.72, f - .01)), white); [add("Arm" + s, rblock((1.075, .10, 1.075), (x, 3.34, 0), .11, .02), gold) for s, x in (("R", 1.62), ("L", -1.62))]
        add("Head", rblock((1.46, .30, 1.46), (0, 5.50, 0), .38, .06, 6), dark); add("Head", rblock((1.80, .42, 1.76), (0, 5.80, .03), .55, .18, 6), cap); add("Head", rblock((1.24, .07, .62), (0, 5.40, -.80), .28, .03, 6), dark); add("Head", plate([(-.13, 5.92), (.13, 5.92), (.15, 5.72), (0, 5.58), (-.15, 5.72)], -.90, .07), gold)
        for x in (.27, -.27): add("Head", rblock((.46, .26, .10), (x, 5.06, -.655), .05, .09), glass)
        add("Head", rblock((.16, .06, .06), (0, 5.12, -.67), .02, .02), glass); add("Head", plate([(-.22, 4.64), (.22, 4.64), (.17, 4.585), (-.17, 4.585)], -.667, .03), mat("mouth", "#5A2A22", .7))
    return figure(F, name, body({}, dict(legs=legs, head=mat("skin" + skin, skin, .6), hand=mat("skin" + skin, skin, .6), shoe=mat("shoe", "#060608", .22)), S, extra))
