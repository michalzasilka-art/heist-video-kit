# The look and the cut

One rule is above all: **it is an action film, not an explanation.** If a picture only shows what the voice says, make it a picture in which something happens.

## 1. Numbers

| What | Number |
| --- | --- |
| Picture | 1080 x 1920, 30 pictures a second, H.264 + AAC, index in front, under 95 MB |
| Length | 20 to 35 s, best around 25 to 30 s. A loop without a voice may be 7 to 12 s |
| Cuts | a new angle every 0.8 to 1.8 s, at least 14 cuts in 20 s. One slow-motion peak may have 2.5 s |
| First 4 s | 5 to 6 pictures, each of a different size |
| Spoken text | 55 to 80 words for 20 to 30 s, sentences of 2 to 9 words |
| 3D words | 1 to 3 in a film, each readable for 0.5 s or longer |
| Flat words | 3 to 4 words at once, size 168, key word up to 290 (of 1920 high) |
| Flashing | never faster than 3 times a second, at most one white flash |
| Title | under 70 letters, 4 to 6 tags |
| Small picture | 540 x 960, under 300 KB, taken from the peak |

## 2. Story: always a chase
1. **Hook (0 to 2 s):** the strongest moment of the whole film, already in the middle of it. No greeting, no logo, no "today".
2. **Why (2 to 5 s):** what he wants or what he did, in one or two pictures.
3. **Surprise (between 4 and 9 s):** something goes wrong.
4. **Worse:** the way out is closed, a second danger comes.
5. **Peak (at about two thirds):** slow motion, silence, then the biggest hit.
6. **Last twist and loop:** he is almost safe ... and the last picture and the last sentence lead back into the first picture. No "subscribe", no end card.

One idea for a film. It must be true in the game (see `facts.md`). It is funny by picture and timing, never by jokes about people.

## 3. Camera
- **Never the same angle twice.** Take turns: wide, very close, low in front of the runner, from above, over the shoulder, through something (bars, a car window, letters), the view of the hunter.
- **It always moves:** runs along, pushes in, falls, whips, circles in slow motion at the peak. A still camera is only right for a beat of stillness, for example before the twist.
- Tilt it: 3 to 8 degrees, up to 16 from above. Angle of view 44 to 66 degrees. Close means the head fills a third of the width.
- Shake: 0.03 to 0.15 while running, a short hit of 0.8 to 1.4 that is gone after 0.4 s.
- Cut **on a movement** (a foot lands, a hand grabs, a car turns) and on the beat.
- More angles come from **the same scene**: build one place well and film it eight times.
- Changes: hard cut for most. `whip` when the direction changes, `push` into a peak, `slam` for a hit. At most 4 of 10 cuts have an effect.

## 4. Movement: in every second something happens
- Look for a second in which nothing moves. There must be none, except the one beat of stillness you want.
- Things fly: notes from the bag, dust at the feet, sparks, smoke at the tyres, pieces.
- Feet do not slide, nothing floats, nobody stands in a wall. Running pace is about 28 studs a second with the running step of `acting.py`.
- **The hero has no eyes and no mouth.** He shows feelings with the tilt of the head, the shoulders, the hands, and by standing still for a moment. His habit: after the biggest mess he calmly puts his tie right.

## 5. Words
**3D words in the scene** (`words3d.py`) are the trademark:
- Big thick letters that stand in the place, in its light. People run past in front of them. They get hit, fall, break, burn.
- White, or the letter colour of `character.json`. **No outline.** Written exactly as it is spoken.
- Never over a face, never in the lowest fifth.

**Flat words** (`SAY` in `cut.js`) only where the scene has no place for a 3D word:
- Oswald bold, capitals, white. The key word bigger and in the letter colour. Only a soft dark shadow, **no outline**.
- They pop in with the voice, word by word. One group at a time, two lines at most.

**Safe area:** in the height 9 to 80 percent, in the width 5 to 88 percent. The apps lay buttons over the right edge and the lowest part.

## 6. Colours and light
- The places are **dark blue, violet and night blue**, with a few warm accents in orange and warm yellow. Then the hero's colour shines.
- The hero's colour (mask, tie, letters, sign on the bag) is for him only. Money may be green, police blue and red.
- Three lights: a warm key, a cool rim from behind, and something that glows in the picture (a street lamp, a sign, head lights, fire). Black suit in front of black: always a rim light.
- Depth: something near, something in the middle, a skyline in soft haze.
- Smooth, clean, blocky. Small round edges, no grey clay look, no noise.

## 7. Sound
- **Every action has its sound**, 1 or 2 pictures early: steps, cloth, notes, doors, tyres, hits. In the example there are 40 sounds in 8 seconds.
- Music rises to the peak. **0.3 s of silence right before the biggest hit.** It ends on the same bar it starts with, so the film runs in a loop.
- While somebody speaks, music and sounds go down by themselves (`mix.py` prints the distance, it must be over 8 dB).
- Only music from `music.py`, or music you have the rights for. Popular songs only through the sound library of the app itself.

## 8. Voice
- Short films do not need a voice. If there is one, it **plays** the scene, it does not explain.
- Write for the ear: short sentences, real pauses, one surprise. The first sentence is the surprise. Examples of a good start: "He has nine seconds.", "This door should be closed."
- Tags: `[whispers] [low voice] [fast] [slow] [shouting] [panicked] [excited] [confident] [serious] [mischievously] [amused] [curious] [calm] [cheerfully] [impressed] [sleepily] [pause 0.4]`. Use one only when the feeling changes.
- Never a long talking part with one picture, never a talking head.
- Let the words lead the cuts: the picture comes 0.05 s before its word.

## 9. Limits
- No blood, no wounds, no attack on a child, no weapon pointed at the viewer in the small picture.
- No classic emojis. If you need a sign: a coin, a key, a lock, built in 3D.
- No brands, no real cars or shops, no faces or avatars of real people, no characters from films or other games.
- No gambling, no pack opening, no free Robux.
- If a place marks synthetic or altered content, the person who publishes decides about the label.

## 10. Check before it is ready
Open `out/check.jpg` and really look at it, then play the film with sound.
- [ ] The first picture alone makes you want to see the next one.
- [ ] No two neighbouring pictures have the same angle or size.
- [ ] No second without movement, none too dark to read on a phone.
- [ ] Hero always easy to find, no eyes, right colours, nothing cut through him.
- [ ] 3D words readable, spelled right, in the safe area, no outline.
- [ ] Every action has a sound, the silence before the hit is there, the voice is clear.
- [ ] Everything said and shown is true in the game of today.
- [ ] The end leads into the start.
- [ ] 1080 x 1920, right length, sound in the file (the line `CHECK` tells you).
