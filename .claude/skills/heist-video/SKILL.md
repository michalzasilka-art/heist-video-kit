---
name: heist-video
description: Make a vertical action film (YouTube Short, TikTok, Reel) for the Roblox game Heist City 2, from the idea to the finished mp4, with Blender, own sound and own music. Use it for "make a video / short / film / clip", "new hero", "change the colours of the hero", "draft", "render the film", "voice for the film".
---

# Heist video

Work in the folder of this kit. Write simple, short English to the person. The person decides about the story, you do the work.

## 0. First question: who is the hero?
At the start of **every new film** ask with the tool AskUserQuestion, one question, nothing else before it:

- Question: "Which hero is in this film?" Header: "Hero"
- Options: 1. **"Green (your hero)"** "green mask, green tie, green letters" (Recommended). 2. **"Blue"** "blue mask, blue tie, blue letters". 3. **"New one"** "describe him: colour of the mask and the tie, and what he is like".

Then store the answer, every tool reads it from `character.json`:
```
node tools/character.cjs green
node tools/character.cjs blue
node tools/character.cjs new name=Gold mask=#FFB020 tie=#FFB020 notes="calm, always late"
node tools/make.cjs still            # look at build/hero.jpg and show it
```
For a new one turn the words into colours yourself. A mask in a strong light colour works, a dark one gets lost on the black head. Do not ask again for changes to the same film.

## 1. Look once whether everything works
`node tools/make.cjs doctor`. If something is missing, help to install it (README). Read [references/style.md](references/style.md) and [references/facts.md](references/facts.md) now: both are short, both are rules.

## 2. Idea
Offer three ideas in two lines each: what happens, and the surprise. His own stories, not copies of films that exist already. Every idea must be true in the game: **ask him to check it in the game**, or look it up in facts.md and note its date.

## 3. Shot list and script
Write `films/<name>/story.md`: for each shot its number, length, what happens, angle, movement of the camera, sound, 3D word. Count: 14 cuts in 20 s or more, never the same angle twice. With a voice also `voice.txt`, 55 to 80 words, tags from style.md. Show him the list before you build: this is the cheapest place for changes.

## 4. Plan
Copy `example/street-chase` to `films/<name>` (without `build`, `out`, `voice`) and change it:
- `cut.js`: shots, sounds, flat words. Everything on the beat, or led by the voice (`V.words[i].t`).
- `shots.py`: the pictures. `arrange.py`: what the music does.
- `node tools/make.cjs plan films/<name>` checks the length and the rhythm.

## 5. Voice (only if the story needs one)
See `docs/voice.md`. `python tools/voice_kokoro.py films/<name>/voice.txt` writes `voice/v.wav` and the times of all words. Do it **before** the pictures: the cuts follow the words. Never write a key of a service into this folder.

## 6. Build and draft
Read [references/scene-code.md](references/scene-code.md) before you write `shots.py`. Build one shot after the other:
```
node tools/make.cjs draft films/<name> only=hook
```
Open the sheet `films/<name>/build/draft/hook.jpg` **and look at it**. Is the hero big enough, is he lit, does the eye know where to look, is the word readable, does a foot or a car cut through something? Correct it, look again. Only when every shot is good go on. For props with fine shapes use the blender-* skills; live work in Blender: `docs/blender-mcp.md`. Own models from the game: `docs/models-from-roblox.md`.

## 7. Film
```
node tools/make.cjs film films/<name> w=540 n=8         # quick, to judge rhythm and sound
node tools/make.cjs film films/<name>                   # final 1080 x 1920
```
Pictures that exist are kept: after a change of a shot add `only=<shot> again=1`; for a new cut or sound only `steps=cut,sound,comp,film`.

## 8. Check
Look at `out/check.jpg`, go through the list at the end of style.md, and say honestly what is weak. Correct it. Then give him the path of `out/film.mp4`, `out/thumb.jpg`, a title and 4 to 6 tags. **He** watches it with sound and **he** publishes it. Never publish, send or upload anything yourself unless he asks for exactly that.

## When something goes wrong
- Black picture: the camera is inside a thing, or the lamps are far away. Look at the numbers of `F.look`.
- Hero too dark: call `three(F)` and `k(at, eye, power)` in every picture, or raise `power`.
- "no pictures of the shot": the name in `cut.js` and in `F.shoot` must be the same.
- Too slow: smaller `w`, smaller `n`, fewer notes and puffs, `near(F, (x, z))` in big maps. Close other programs that use the graphics chip.
- Letters look different: put the free fonts into `fonts/`.
