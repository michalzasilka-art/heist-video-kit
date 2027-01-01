# Models from the game

The example works without them. With the real cars, guns and buildings a film looks like the game. **Only take models that your account or your group owns.** Roblox refuses others.

## Way 1: glTF (good for whole models, keeps parts, names and textures)
From the official guide: https://create.roblox.com/docs/art/modeling/gltf-export
1. In Studio: **File > Beta Features**, switch on **glTF Export**, restart Studio if it asks.
2. Select the model in the Explorer (one building, one car; not the whole city).
3. Right-click it > **Save / Export > Export as glTF** > **Export**. The whole place: **File > Export as glTF**.
4. Put the files into an own folder: `models/getaway-car/`.

The guide says: meshes, textures, rigs and vertex colours are exported, animations are not.

## Way 2: OBJ
Right-click the model > **Export Selection...** and save as `.obj` (it writes an `.mtl` and textures beside it: keep them together). Parts may be joined, so wheels may not turn.

**Not verified:** the exact words of the OBJ menu in the Studio of today; whether the glTF export writes one `.glb` or a `.gltf` with files beside it (the kit reads both); how well transparent and neon parts arrive. Export one small model first and look at it.

## Put it into a film
```python
car = F.load("models/getaway-car/car.glb")     # {name of the part: object, "root": the handle}
place_it = car["root"]                         # move, turn and scale this
C = Car(F, model="models/police-car.glb", yaw=180).siren()   # a car with turning wheels
C.put((0, 0, z), yaw=0, dist=60 * t, steer=10, t=t)
bag_ = F.load("models/bag.glb")["root"]; onback(A, bag_)     # he carries it
gun = F.load("models/pistol.glb")["root"]; holdgun(A, gun, target=(0, 4, -40), grip=(0, -.3, .2), fore=(0, 0, -.8))
```

## Names, sizes, directions
- **Folder names:** small letters and lines: `models/quick-mart/`, `models/strada-x/`. One thing in one folder.
- **Size:** 1 unit must be 1 stud. The hero is about 5.6 high, a car about 16 long. If a model is 100 times or 0.28 times too big, give `size=` to `Car` or scale `root`. Measure it first:
  `print({n: o.dimensions[:] for n, o in car.items()})`
- **Front** is -z. A car that drives backwards gets `yaw=180`.
- **Cars:** every wheel is an own part with `wheel` in its name, front wheels also `front` (`Wheel_FrontLeft`). Otherwise they do not turn.
- **Middle:** stand the model on y = 0 in Studio before you export it, near the zero point of the world.
- **Glowing parts** (neon, lamps) often arrive without light. Make them shine: `part.data.materials[0] = mat("neon", "#25D0C8", glow=4)`.
- **Big maps:** export only the streets that are in the picture, and call `near(F, (x, z), 60)` so that only near things throw shadows.
- **Figures:** take the hero of this kit. Never export avatars of real players.
