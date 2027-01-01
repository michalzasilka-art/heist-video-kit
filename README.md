# Heist video kit

Private toolkit for the Heist City 2 team.

You tell Claude Code an idea, and it makes a vertical action film in the look of the game: blocky hero with a mask, big 3D words in the scene, chase, own sounds, own music. Everything is made on your PC. Nothing is uploaded.

## Install once
1. **Blender 5.2 or newer**: https://www.blender.org/download/
2. **Node.js 20 or newer**: https://nodejs.org
3. **Microsoft Edge or Google Chrome** (you have one already)
4. **Claude Code**: https://claude.com/claude-code
5. In this folder: `npm install`, then `node tools/make.cjs doctor`. It tells you what is missing.

Better letters: two free fonts, see [fonts/README.md](fonts/README.md). Blender in an unusual place: copy `config.example.json` to `config.json` and write the path there.

## Your first film in 5 steps
1. Run the example: `node tools/make.cjs example`. After about 5 minutes (on a middle-class graphics card) you have `example/street-chase/out/film.mp4`. Bigger: add `w=1080`.
2. Open Claude Code in this folder and write: **"Make a film: ..."** and your idea.
3. It asks which hero: **green** (yours), **blue**, or a new one that you describe.
4. Look at the shot list, then at the small drafts. Say what you want different. This is fast and cheap.
5. Claude makes the film. Watch it **with sound**, then publish it yourself.

Make **your own stories in the same look**, not copies of films that are online already. Two different channels are better than two equal ones.

## Voice (free)
- **Kokoro**: https://github.com/hexgrad/kokoro (main choice)
- **Piper**: https://github.com/OHF-Voice/piper1-gpl (fast, check the licence of each voice)

How to: [docs/voice.md](docs/voice.md). Models from the game: [docs/models-from-roblox.md](docs/models-from-roblox.md). Blender live with Claude: [docs/blender-mcp.md](docs/blender-mcp.md).

## 10 film ideas
Check each one in the game before you start.
1. **The laundry express.** He escapes prison in the linen cart. The cart does not stop, and the hill is long.
2. **Wrong hut.** He only wants a place to hide, and finds the wand with the red lightning. The police outside do not know it yet.
3. **Rusty against everybody.** His first car is free and falls apart during the chase, piece after piece. He still wins.
4. **The crew works, he sleeps.** He snores on the sofa while the Lookout at Quick Mart does everything wrong.
5. **Two sides, one wall.** Left an entrepreneur carries plates, right a criminal drills. At the same moment the wall breaks.
6. **60 seconds.** The ways out of prison open after one minute. He has to stand still for exactly that long next to an angry officer.
7. **Moon Diner, one burger please.** In the middle of the robbery a hungry guest wants to order.
8. **The tie.** Everything explodes behind him, and he only cares about his tie. Until it catches fire.
9. **Storm Lab.** The last robbery. Lightning shows for a moment what stands behind him.
10. **Hammerbird.** He finally has the helicopter. He has never flown one.

## Rules
- The hero has no eyes. No classic emojis. Letters without outlines.
- The game is for players 16 and older at first: say "out now", never "everybody can play".
- No real brands, no real people or their avatars, no characters of other games or films.
- No gambling, no opening of card packs, no promise of free Robux.
- Only things that are true in the game today.
- Only music you have the rights for. The music of this kit is made by code, you can use it.
- Some platforms want a label for synthetic content. You decide and set it when you publish.

Parts of others and their licences: [THIRD_PARTY.md](THIRD_PARTY.md).
