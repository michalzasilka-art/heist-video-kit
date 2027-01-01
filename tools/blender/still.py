# still.py: pictures of the hero, to check colours and poses before a film.
#   node tools/make.cjs still [hero=character.json] [out=build/hero.jpg] [w=540] [view=20,8] [y=3.1] [zoom=1] ["pose=ArmR:60,0,-40/ForeR:80,0,0"] [who=hero|officer|crew] [bag=1]
#   view = degrees round the figure (0 = from the front, 180 = from behind), height angle
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fxkit import *
F = Film(exposure=.25); F.sky(top=(.05, .07, .22), side=(.34, .16, .42), cloud=(.10, .10, .3), light=(.5, .3, .6), strength=.9); o = os.path.abspath(ARG.get("file", "hero.jpg")); yaw, up = (math.radians(float(v)) for v in ARG.get("view", "20,7").split(","))
thing("floor", mesh("floor", [(hard((-60, -1, -60), (60, 0, 60)), mat("floor", "#2B3568", .38))]), weighted=False); thing("wall", mesh("wall", [(hard((-60, 0, 13), (60, 50, 14)), mat("wall", "#33408A", .8))] + [(hard((x - .25, 0, 12.6), (x + .25, 50, 13)), mat("strip", "#FF8A2A", .4, 0, 4)) for x in (-9, 9)]), weighted=False)
L = [hero(F)] if ARG.get("who", "hero") == "hero" else [officer(F)] if ARG["who"] == "officer" else [hero(F), hero(F, "B", mask="#FF8A1E"), hero(F, "C", mask="#E85BD8"), officer(F)]
poses = [ARG.get("pose", "ArmR:8,0,14/ForeR:10,0,0/ArmL:60,0,18/ForeL:74,0,0/Head:0,-10,4/Hips:0,8,0/LegR:3,0,7/LegL:-3,0,-7")] + ["ArmR:20,0,50/ForeR:90,0,0/ArmL:20,0,-50/ForeL:90,0,0", "ArmR:160,0,-10/ArmL:10,0,-20", "ArmR:14,0,16/ArmL:14,0,-16"]
for i, A in enumerate(L): A.pose(poses[i]); place(A, (0 if len(L) == 1 else (i - 1.5) * 4.6, 0, 0), -math.degrees(yaw))
if ARG.get("bag"): b = bag(F); onback(L[0], b)
F.sun("key", 3.2, (1, .93, .84), (50, 0, 150), 2); F.sun("rimR", 4.5, (.45, .65, 1), (64, 0, 40), 2); F.sun("rimL", 3.5, (1, .5, .8), (66, 0, -45), 2); F.near = .1
y, d = float(ARG.get("y", 3.0)), (15.5 if len(L) == 1 else 34) / float(ARG.get("zoom", 1)); F.look((0, y + math.sin(up) * d, -math.cos(up) * d), (0, y, 0), 27, roll=0); F.fogged and F.fogall(); r = F.sc.render; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94; r.filepath = o; bpy.ops.render.render(write_still=True); print("PICTURE", o)
