# voice_kokoro.py: a script with tags -> voice/v.wav and voice/words.json (when which word is spoken), with the free voice Kokoro on your own PC.
#   python tools/voice_kokoro.py example/street-chase/voice.txt [voice=am_fenrir] [speed=1.06] [out=<folder>]
#   voice.txt: one sentence or more in a line, tags in brackets count until the next tag or the end of the line:
#       [low voice] The bag is full. [fast] And the street is not empty.
#       [pause 0.4]
#       [shouting] RUN!
#   Honest: Kokoro does not act. A tag only changes speed, loudness, pitch, colour and pause. For real acting see docs/voice.md.
#   Setup: pip install "kokoro>=0.9.4" soundfile   + espeak-ng (docs/voice.md). Python 3.10 to 3.13.
import sys, os, re, json, wave
import numpy as np
R = 24000
# tag: (speed, loudness, pitch in half tones, colour: "" normal / "breath" whisper / "drive" shout, pause after the sentence)
TAGS = {"normal": (1, 1, 0, "", .10), "whispers": (.92, .62, 0, "breath", .16), "low voice": (.92, .9, -1.5, "", .14), "fast": (1.22, 1, 0, "", .04), "slow": (.84, 1, 0, "", .18), "shouting": (1.08, 1.25, 1.2, "drive", .10), "panicked": (1.26, 1.1, 1.4, "", .03), "excited": (1.12, 1.08, .8, "", .07), "confident": (1, 1.05, -.5, "", .10), "serious": (.94, 1, -1, "", .14), "mischievously": (.95, .95, .4, "", .14), "amused": (1.02, 1, .5, "", .10), "curious": (.98, .95, .6, "", .12), "calm": (.92, .92, -.4, "", .18), "cheerfully": (1.08, 1.05, .9, "", .08), "impressed": (.94, 1, .3, "", .14), "sleepily": (.80, .75, -1, "breath", .25)}
def parts(text):
    """[(tag, sentence)] or ("pause", seconds)"""
    L = []
    for line in text.splitlines():
        line = line.split("#")[0].strip(); tag = "normal"
        for t, s in re.findall(r"\[([^\]]+)\]|([^\[]+)", line):
            t = t.strip().lower(); m = re.match(r"pause\s*([\d.]*)", t)
            if m: L.append(("pause", float(m.group(1) or .35)))
            elif t in TAGS: tag = t
            elif t: print(f"Warning: the tag [{t}] is unknown, it is left out. Known: {', '.join(TAGS)}")
            for q in re.findall(r"[^.!?]+[.!?]*", s):
                if re.search(r"\w", q): L.append((tag, q.strip()))
    return L
def resample(x, k): return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
def shape(x, loud, colour):
    """loudness and colour of one sentence"""
    x = x / max(1e-5, np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) if (np.abs(x) > .01).any() else 1) * .12 * loud
    if colour == "breath":      # the voice itself quieter, air of the same loudness curve over it
        e = np.sqrt(np.convolve(x ** 2, np.ones(600) / 600, "same")); n = np.random.default_rng(1).standard_normal(len(x)); n = np.append(0, np.diff(n)); x = .55 * np.append(0, np.diff(x)) * 2.2 + .25 * x + .30 * n * e
    if colour == "drive": x = np.tanh(x * 3.2) / 2.1
    return x
def main():
    a = [x for x in sys.argv[1:] if "=" not in x]; k = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
    if not a: raise SystemExit("\n".join(l[2:] for l in open(__file__, encoding="utf8").read().splitlines()[:10]))
    src = os.path.abspath(a[0]); O = os.path.abspath(k.get("out", os.path.join(os.path.dirname(src), "voice"))); os.makedirs(O, exist_ok=True); voice, sp = k.get("voice", "af_heart"), float(k.get("speed", 1.06)); P = parts(open(src, encoding="utf8").read())
    try: from kokoro import KPipeline
    except ImportError: raise SystemExit('Kokoro is not installed: pip install "kokoro>=0.9.4" soundfile   (and espeak-ng, see docs/voice.md)')
    pipe = KPipeline(lang_code="b" if voice.startswith("b") else "a"); out, words, t = [], [], 0.0      # a = American, b = British English
    def add(x): nonlocal t; out.append(x); t += len(x) / R
    for tag, s in P:
        if tag == "pause": add(np.zeros(int(s * R))); continue
        v, loud, pitch, colour, gap = TAGS[tag]; q = 2 ** (pitch / 12)
        for r in pipe(s, voice=voice, speed=sp * v / q):      # spoken slower or faster, then resampled: the pitch moves, the length stays
            if r.audio is None: continue
            x = np.asarray(r.audio.detach().cpu().numpy() if hasattr(r.audio, "detach") else r.audio, dtype=float).ravel(); n0 = len(x); x = resample(x, q); loudp = np.where(np.abs(x) > .012)[0]; i0, i1 = (max(0, loudp[0] - 480), min(len(x), loudp[-1] + 1200)) if len(loudp) else (0, len(x)); T = [w for w in (r.tokens or []) if re.search(r"\w", w.text)]; W = r.graphemes.split()
            W = [w for w in W if re.search(r"\w", w)]; ts = [getattr(w, "start_ts", None) for w in T]; te = [getattr(w, "end_ts", None) for w in T]
            if len(W) == len(T) and all(v is not None for v in ts): L = [(w, b / q, (e if e is not None else b + .2) / q) for w, b, e in zip(W, ts, te)]
            else:      # no times from the model: shared out by the length of the words
                from voice_words import share; L = share(W, i0 / R, i1 / R)
            words += [dict(w=w, t=round(t + max(0, b - i0 / R), 3), e=round(t + max(.05, e - i0 / R), 3)) for w, b, e in L]; x = shape(x[i0:i1], loud, colour); f = min(120, len(x) // 4); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); add(x)
        add(np.zeros(int(gap * R)))
    y = np.concatenate(out) if out else np.zeros(R); y = y / max(1e-5, np.abs(y).max()) * .9
    with wave.open(os.path.join(O, "v.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y * 32767).astype("<i2").tobytes())
    json.dump(dict(words=words, end=round(len(y) / R, 3)), open(os.path.join(O, "words.json"), "w", encoding="utf8"), indent=1); n = len(words); print("words", n, "length", round(len(y) / R, 2), "s,", round(n / max(.1, len(y) / R), 2), "words a second ->", O)
if __name__ == "__main__": sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); main()
