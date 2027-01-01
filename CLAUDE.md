# Heist video kit

Private toolkit for the Heist City 2 team: vertical action films for the Roblox game, made with Blender and code.

**For every film, hero or cut use the skill `heist-video`** (`.claude/skills/heist-video/SKILL.md`). It starts with one question: which hero. Before you write a picture or a sentence read its `references/style.md` and `references/facts.md`.

## From the idea to the mp4
1. Hero: `node tools/character.cjs green|blue|new ...` writes `character.json`. Every colour comes from there, never write a hero colour into a film.
2. Idea, checked in the game. 3. Shot list. 4. Copy `example/street-chase` to `films/<name>`. 5. Voice, if any. 6. Drafts, look at every sheet. 7. Film. 8. Check sheet, list of style.md. 9. The person watches and publishes.

## Commands
| | |
| --- | --- |
| `node tools/make.cjs doctor` | is everything installed |
| `node tools/make.cjs example` | the example film, from start to mp4 |
| `node tools/make.cjs draft films/x only=hook` | small sheet of a shot |
| `node tools/make.cjs film films/x` | the whole film in 1080 x 1920 |
| `node tools/make.cjs still view=20,7` | picture of the hero |
| `python tools/voice_kokoro.py films/x/voice.txt` | free voice + times of the words |
| `python tools/voice_words.py voice.wav voice.txt films/x` | times of the words for any other voice |

## What is where
- `tools/blender/`: `filmkit` (light, sky, camera, rendering), `hero`, `rig`, `acting` (poses, run), `props` (bag, money, police car, street), `fxkit` (explosions, dust, notes, hands), `words3d`. `tools/sound/`: sounds, music, mix, all made by code. `tools/compose/`: cut, flat words, mp4, check sheet.
- `models/`: models exported from the game. `fonts/`: two free fonts. `films/`: your films. `build/` and `out/` can be deleted at any time.
- Axes are those of Roblox: x right, **y up**, a figure looks to **-z**, 1 unit = 1 stud, a figure is about 5.6 high.

## Rules that are never broken
- No eyes and no mouth on the hero. No outlines on letters, no classic emojis.
- No brands, no gambling, no opening of card packs, no promise of free Robux, no real people or their avatars.
- The game is 16+ at first: never "everybody can play". Only facts from `facts.md` that were checked in the game.
- Own stories in the same look, no copies of films that exist.
- No keys, passwords or private names in this folder. Never publish or send anything without being asked for it.
- Look at the pictures yourself before you say that something is good.
