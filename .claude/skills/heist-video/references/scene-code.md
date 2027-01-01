# Writing shots.py

Start from `example/street-chase/shots.py`. Axes: x right, y up, figures and cars look to **-z**; yaw 180 = to +z. 1 unit = 1 stud. Times are seconds of **this shot**, colours are hex.

```python
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "blender")); from fxkit import *
F = Film(exposure=.4); evening(F); street(F); X = Fx(F); K3 = three(F); A = hero(F)
def hook(t, u):                                  # t = seconds, u = 0..1. Put EVERYTHING in its place, every time
    z = -28 * t; act(A, t, [(0, 0, "Hips:0,0,0")], add=run(t)); place(A, (0, 0, z), 0)
    eye = (-3, 1.6, z - 12); K3((0, 0, z), eye); F.look(eye, (0, 4, z), 58, roll=4, shake=.06, t=t)
F.shoot("hook", 1.2, hook)                       # the name is the same as in cut.js
```
Make `Film(...)` first, before any figure or thing: it starts with an empty scene. Pictures of one shot must not depend on the picture before: the drafts jump in time.

## Camera, light, place
- `F.look(eye, to, angle, roll=, shake=, t=)`. `track(t, [(0, a), (.8, b)])` moves a number softly (`, lin` = evenly), `ease out into back bump(t, a, b) spring lin mix wob` are the curves. `jolt(t, t0, strength, fall)` for hits.
- `Film(look=, exposure=)`, `F.sky(top, side, cloud, light, strength)`, `F.fog(color, density, start, top)`, `F.sun(name, energy, color, rot)`, `F.lamp(name, at, power, color, size, reach, shadow)`. Ready: `evening(F)`, `three(F)`.
- `street(F, z0, z1, gap=)`, `house(...)`, `clutter(F, [(kind, x, z, yaw)])`. Own things: `thing("name", mesh("name", [(box(a, b), mat("wall", "#33408A"))]))` with `box rblock cyl extrude textmesh`.
- `F.load(file)`: own model. `near(F, (x, z), r)`: only near things throw shadows.

## Figures
- `hero(F)` in the colours of `character.json`, `hero(F, "B", mask="#FF8A1E")` another one of the crew, `officer(F)`.
- Poses are text: `"ArmR:90,0,0/ForeR:30,0,0/Hips@0,-.4,0"`: joint, then degrees round x, y, z; with `@` a shift. Joints: Hips Chest Head, Arm Fore Hand + R/L, Leg Shin Foot + R/L, Tie TieLow.
  Arm 90,0,0 = forward, 180 = up, 0,0,90 = right arm to the side (left arm -90). Fore 88 = elbow bent. Leg 60 = knee up, Shin -60 = knee bent. Hips -16 = leans forward. Head y = turns, + to his left.
- `act(A, t, K, add=)`: K = `[(0, 0, "pose"), (start, length, "pose")]`; add = `run(t)`, `walk(t)` or `plus(...)`. Only joints you name are moved.
- `place(A, (x, y, z), yaw, (pitch, roll))`. `hop` and `jumps` for jumping over things.
- After act and place: `reach(A, "R", (x, y, z))` puts a hand on a point of the world, `holdgun(A, gun, target)` both hands on a gun, `A.world("Head")` says where a joint is.
- `bag(F)` and `onback(A, bag)`, `put(e, place, turn x, y, z, size)`.

## Cars
`C = Car(F).siren()`, then `C.put((x, y, z), yaw, pitch, roll, dist=driven studs, steer=degrees, t=t)`; `tip=turn(x, y, z), up=height` for a car in the air; `paint="#FF8A1E"` a plain car; `.beams()` head lights. `C.away()` takes it out of the picture.

## Effects (X = Fx(F), then X.set(t) in every picture)
`X.boom(at, t0, size)`, `dust(X, at, t0)`, `smoke(X, src, t0, t1)`, `X.fire(...)`, `X.burst(...)`, `coins(X, at, t0)`, `Money(F, src, t0, t1, n=)` and `rain(F, at, t0, t1)` with their own `.set(t)`, `laser(F, a, b)`. `src` may be a function of the time, then it trails behind a runner.

## 3D words
- `w = Word(F, "RUN!", at=(0, 0, 20), width=18, yaw=180, style="cond", t0=0, t1=2, smash=(0, 14, -40))`, then `w(t)` in every picture. `yaw=0`: read by a camera that looks to -z. `yaw=180`: read by a camera that looks to +z. Mirrored letters in the draft mean yaw + 180.
- `W_(F, "TOO SLOW!", u, v, distance, share, t=.8, t0=.3, t1=1.5)`: stands in the scene where the camera has the point (u, v) of the picture at the time t; share = part of the picture's width. `lock=.98`: goes along with the camera.
- `t0` = it comes (`how="pop" | "slam" | "rise" | "fly"`), `t1` = it breaks. `color="white" | "key"`, `style="cond" | "wide" | "ital"`.

Between two shots: `wipe(F, X)` and everything that is not needed `away(...)`. `if on("hook"):` round each shot lets `only=hook` work quickly.
