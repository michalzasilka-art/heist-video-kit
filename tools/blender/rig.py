# rig.py: a blocky R15 figure in Blender.   F = Figure("Hero", parts);  F.pose("ArmR:0,0,70/ForeR:-60,0,0/Hips@0,1,0");  F.root = the empty that carries everything (place, turn, scale it)
#   Everything is said in ROBLOX axes (X, Y up, Z; the figure looks to -Z, its right hand is at +X). Blender: x, -z, y.
#   Angles are degrees round X, Y, Z in the space of the parent joint. ArmR:90,0,0 = right arm forward; ArmR:0,0,90 = to the side; ForeR:88,0,0 = elbow bent; ShinR:-60,0,0 = knee bent.
import bpy, math
from mathutils import Vector, Matrix
r2b = lambda p: Vector((p[0], -p[2], p[1])); M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))      # roblox -> blender
JOINTS = {"Hips": ((0, 2.35, 0), None), "Chest": ((0, 2.585, 0), "Hips"), "Head": ((0, 4.31, 0), "Chest"), "ArmR": ((1.62, 3.8, 0), "Chest"), "ForeR": ((1.62, 3.05, 0), "ArmR"), "HandR": ((1.62, 2.42, 0), "ForeR"), "ArmL": ((-1.62, 3.8, 0), "Chest"), "ForeL": ((-1.62, 3.05, 0), "ArmL"), "HandL": ((-1.62, 2.42, 0), "ForeL"),
          "LegR": ((.539, 2.1, 0), "Hips"), "ShinR": ((.539, 1.2, 0), "LegR"), "FootR": ((.539, .323, 0), "ShinR"), "LegL": ((-.539, 2.1, 0), "Hips"), "ShinL": ((-.539, 1.2, 0), "LegL"), "FootL": ((-.539, .323, 0), "ShinL"), "Tie": ((0, 4.06, -.56), "Chest"), "TieLow": ((0, 3.62, -.56), "Tie")}
def turn(x, y, z):
    """degrees round the roblox axes, first X, then Z, then Y -> blender quaternion"""
    q = Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(x), 3, "X"); return (M @ q @ M.transposed()).to_quaternion()
def parse(p):
    R, T = {}, {}
    for x in p.split("/"):
        if "@" in x: k, v = x.split("@"); T[k] = tuple(float(q) for q in v.split(","))
        elif ":" in x: k, v = x.split(":"); R[k] = tuple(float(q) for q in v.split(","))
    return R, T
class Figure:
    def __init__(s, name, parts):
        """parts = [(joint, mesh)]: every mesh is made round the place of its joint (see hero.py)"""
        s.name, s.joints, s.parts = name, {}, []; link = bpy.context.scene.collection.objects.link; s.root = bpy.data.objects.new(name + "_root", None); link(s.root)
        for k, (at, up) in JOINTS.items(): e = bpy.data.objects.new(f"{name}_{k}", None); link(e); e.rotation_mode = "QUATERNION"; e.empty_display_size = .2; e.parent = s.joints[up] if up else s.root; e.location = r2b(at) - (r2b(JOINTS[up][0]) if up else Vector()); s.joints[k] = e
        for k, me in parts: q = bpy.data.objects.new(f"{name}_{k}_{me.name}", me); link(q); q.parent = s.joints[k]; s.parts.append(q)
        s.rest = {k: e.location.copy() for k, e in s.joints.items()}
    def reset(s):
        for k, e in s.joints.items(): e.rotation_quaternion = (1, 0, 0, 0); e.location = s.rest[k]
    def pose(s, p):
        R, T = parse(p) if isinstance(p, str) else p
        for k, v in R.items(): s.joints[k].rotation_quaternion = turn(*v)
        for k, v in T.items(): s.joints[k].location = s.rest[k] + r2b(v)
    def show(s, on=True):
        for q in s.parts: q.hide_render = not on
    def world(s, joint, off=(0, 0, 0)):
        """where a joint (plus an offset in its own axes) is now, in roblox axes"""
        bpy.context.view_layer.update(); w = s.joints[joint].matrix_world @ r2b(off); return Vector((w.x, w.z, -w.y))
