# acting.py: moves for the figures.   K = [(0, 0, "pose"), (start, length, "pose"), ...] ; act(F, t, K, talk=voice("voice/v.wav", start)) sets the figure for the time t
#   Arms follow the shoulder a little later (fore .03, hand .06), so nothing moves like a board.
from filmkit import *; import wave
DELAY = {"ForeR": .03, "ForeL": .03, "HandR": .06, "HandL": .06, "Head": .025, "Tie": .06, "TieLow": .10, "ShinR": .02, "ShinL": .02}
def P(p):
    if not isinstance(p, str): return p
    R, T = {}, {}
    for x in p.split("/"):
        if "@" in x: k, v = x.split("@"); T["@" + k] = np.array([float(q) for q in v.split(",")])
        elif ":" in x: k, v = x.split(":"); R[k] = np.array([float(q) for q in v.split(",")])
    return {**R, **T}
Z = np.zeros(3)
def plus(*ps):
    D = {}
    for p in ps:
        for k, v in P(p).items(): D[k] = D.get(k, Z) + v
    return D
def at(t, K, over=1.5):
    L = [(a, d, P(p)) for a, d, p in K]; names = {k for _, _, p in L for k in p}; D = {}
    for k in names:
        tk = t - DELAY.get(k.lstrip("@"), 0); v = L[0][2].get(k, Z)
        for a, d, p in L[1:]:
            if tk > a: v = v + (p.get(k, Z) - v) * (back(tk, a, a + d, over) if d else 1)
        D[k] = v
    return D
_env = {}
def voice(clip, start=0.0, frm=0.0):
    """loudness 0..1 of a voice file (.wav, 16 bit); start = when it begins on the clock of the scene"""
    if clip not in _env: w = wave.open(clip); n = w.getnframes(); a = np.frombuffer(w.readframes(n), "<i2").reshape(-1, w.getnchannels())[:, 0] / 32768; h = w.getframerate() // 100; e = np.sqrt(np.convolve(a ** 2, np.ones(h * 7) / (h * 7), "same"))[::h]; _env[clip] = e / np.percentile(e, 96)
    e = _env[clip]; return lambda t: float(e[int((t - start + frm) * 100)]) if 0 <= (t - start + frm) * 100 < len(e) else 0.0
def talking(t, e):
    v = clamp(e, 0, 1.3); return {"Head": np.array([-5.5 * v + 1.5 * math.sin(t * 5.1), 3.5 * math.sin(t * 2.3 + 1), 2.5 * math.sin(t * 3.1)]), "Chest": np.array([-1.6 * v + 1.1 * math.sin(t * 2.6), 0, 0]), "Tie": np.array([2.5 * math.sin(t * 7), 0, 2 * math.sin(t * 5)]), "TieLow": np.array([4 * math.sin(t * 7 - .8), 0, 3 * math.sin(t * 5 - .7)]), "@Hips": np.array([0, .035 * v, 0])}
def act(F, t, K, talk=None, add=None):
    D = at(t, K); parts = [D]
    if talk: parts.append(talking(t, talk(t)))
    if add: parts.append(add)
    D = plus(*parts); F.reset(); F.pose(({k: v for k, v in D.items() if k[0] != "@"}, {k[1:]: v for k, v in D.items() if k[0] == "@"}))
def run(t, f=2.6, lean=16, arms=1.0):
    """run on the spot, f = double steps a second"""
    p = 2 * math.pi * f * t; s, c = math.sin(p), math.cos(p); leg = lambda s, c: (18 + 52 * s, -38 - 46 * (c if c > 0 else c * .35))
    r, l = leg(s, c), leg(-s, -c); return {"@Hips": np.array([0, .22 * abs(math.cos(p)) - .12, 0]), "Hips": np.array([-lean, 5 * s, 0]), "Chest": np.array([-4, -11 * s, 0]), "Head": np.array([lean * .7, 6 * s, 0]), "LegR": np.array([r[0], 0, 0]), "ShinR": np.array([r[1], 0, 0]), "FootR": np.array([-10 + 14 * s, 0, 0]), "LegL": np.array([l[0], 0, 0]), "ShinL": np.array([l[1], 0, 0]), "FootL": np.array([-10 - 14 * s, 0, 0]), "ArmR": np.array([-62 * s * arms, 0, 12]), "ForeR": np.array([88, 0, 0]), "ArmL": np.array([62 * s * arms, 0, -12]), "ForeL": np.array([88, 0, 0])}
def walk(t, f=1.0, cool=1.0):
    p = 2 * math.pi * f * t; s, c = math.sin(p), math.cos(p); return {"@Hips": np.array([.05 * s, .06 * abs(c) - .05, 0]), "Hips": np.array([-3, 6 * s, 3 * s * cool]), "Chest": np.array([0, -9 * s, -4 * s * cool]), "Head": np.array([3, 3 * s, 2 * s]), "LegR": np.array([4 + 30 * s, 0, 0]), "ShinR": np.array([-12 - 26 * max(0, c), 0, 0]), "LegL": np.array([4 - 30 * s, 0, 0]), "ShinL": np.array([-12 - 26 * max(0, -c), 0, 0]), "ArmR": np.array([-34 * s, 0, 12]), "ForeR": np.array([22 + 8 * s, 0, 0]), "ArmL": np.array([34 * s, 0, -12]), "ForeL": np.array([22 - 8 * s, 0, 0])}
def place(F, at=(0, 0, 0), yaw=0, tilt=(0, 0), size=1): F.root.location = r2b(at); F.root.rotation_mode = "QUATERNION"; F.root.rotation_quaternion = turn(tilt[0], yaw, tilt[1]); F.root.scale = (size,) * 3
def studio(F, rim=(.25, .55, 1), rimpower=6.5, key=2.6, sky=.55):
    """light for a figure alone in front of nothing"""
    w = bpy.data.worlds.new("st"); F.sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.42, .55, .85, 1); b.inputs[1].default_value = sky; F.sun("key", key, (1, .95, .88), (52, 0, 146), 3); F.sun("rimR", rimpower, rim, (62, 0, 38), 2); F.sun("rimL", rimpower * .8, rim, (66, 0, -48), 2)
