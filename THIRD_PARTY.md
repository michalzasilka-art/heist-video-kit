# Third-party parts in this folder

Only the skills under `.claude/skills/blender-*` come from others. Everything else was made for this kit.

## 1. Blender agent skills (28 folders, all `blender-*` except `blender-lpm-skill`)

Source: https://github.com/EL4CTEO/blender-skills . Copied without changes (Python cache folders left out).

MIT License

Copyright (c) 2026 EL4CTEO

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## 2. Blender Low Poly Modelling Skill (`blender-lpm-skill`)

MIT License, Copyright (c) 2026 Ozan Zengin. The full text is in `.claude/skills/blender-lpm-skill/LICENSE`.
Changed here: the parts that call a paid picture service or an AI model with an unclear licence were taken out
(`references/reference-to-lowpoly.md`, `scripts/hy3d_local_mv.py`, `scripts/gen_to_lowpoly.py`) and the section "From a reference image" in `SKILL.md` was shortened.

## Not in this folder, you install them yourself

| What | Licence | Source |
| --- | --- | --- |
| Blender | GPL | https://www.blender.org/download/ |
| playwright-core | Apache-2.0 | https://github.com/microsoft/playwright |
| Kokoro (voice) | Apache-2.0 | https://github.com/hexgrad/kokoro |
| Piper (voice) | GPL-3.0, every voice has its own licence | https://github.com/OHF-Voice/piper1-gpl |
| espeak-ng | GPL-3.0 | https://github.com/espeak-ng/espeak-ng |
| Blender MCP | GPL-3.0-or-later | https://projects.blender.org/lab/blender_mcp |
| Oswald, Montserrat (fonts) | SIL Open Font License 1.1 | https://fonts.google.com |
