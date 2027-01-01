# arrange.py: what the music plays when; run by tools/sound/music.py in the same names (A = start of every shot, B = one beat, END)
hit(0, 31, .9); drive(0, A["hunter"], crashes=0, brass=.8)                      # full speed from the first picture
fill(A["hunter"] - B, A["hunter"], .6); drive(A["hunter"], A["jump"] - .02, first=2); riser(A["hunter"], A["jump"], .5)
cut(A["jump"]); hit(A["jump"] + .02, 31, .55, 1.4); pulse(A["jump"] + .4, A["crash"] - .3, .7, .5); riser(A["jump"] + .3, A["crash"] - .28, .9)
cut(A["crash"] - .28, .03); hit(A["crash"] + .14, 27, 1.25, 1.8); drive(A["crash"] + .4, A["close"], first=1)      # 0.3 s of silence right before the biggest hit
cut(A["close"]); [put(L["str"], spic(67 + k, .3, True), A["close"] + .12 * i, .8) for i, k in enumerate((0, 3, 7))]; put(L["drum"], taiko(31), A["close"] + .44, .9); fill(A["more"] - .3, A["more"], .6)
drive(A["more"], END, brass=.8, crashes=0)                                      # ends on the same bar it starts with: the film can run in a loop
