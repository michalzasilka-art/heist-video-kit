# voice_words.py: when is which word spoken? For any voice that gives you only a sound file (your own microphone, Piper, ElevenLabs ...).
#   python tools/voice_words.py voice.wav voice.txt <film folder>     -> <film>/voice/v.wav + words.json
#   Needs numpy and a WAV file with 16 bit (an mp3 first: ffmpeg -i voice.mp3 -ar 48000 voice.wav). No numpy? Use the python inside Blender, "node tools/make.cjs doctor" shows its path.
#   It finds the silences between the sentences and shares out the words in between by their length: good to about 0.1 s. Check the important words by ear and correct words.json by hand.
import sys, os, re, json, wave, shutil
import numpy as np
def share(W, a, b):
    """words W between the times a and b, longer words get more time"""
    k = [1.6 + len(re.sub(r"\W", "", w)) + (1.2 if re.search(r"[,.!?:]$", w) else 0) for w in W]; s, t, L = (b - a) / max(1, sum(k)), a, []
    for w, q in zip(W, k): L.append((w, t, t + q * s)); t += q * s
    return L
def load(f):
    with wave.open(f) as w:
        if w.getsampwidth() != 2: raise SystemExit("please a WAV with 16 bit")
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768; return x, w.getframerate()
def spoken(x, r, quiet=.16):
    """[(from, to)] of everything that is not silence; pauses shorter than quiet do not count"""
    n = int(r * .02); e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), n)) / n); on = e > max(.006, .07 * np.percentile(e, 95)); L = []
    for i in np.where(on)[0]:
        if L and i * .02 - L[-1][1] <= quiet: L[-1][1] = (i + 1) * .02
        else: L.append([i * .02, (i + 1) * .02])
    return [tuple(v) for v in L if v[1] - v[0] > .05]
def match(S, B):
    """sentences S (weights) on pieces of sound B: which pieces belong to which sentence, so that the speed is as even as possible"""
    n, m = len(S), len(B); tot = sum(S) / max(1e-6, sum(b - a for a, b in B)); inf = 1e9; C = [[inf] * (m + 1) for _ in range(n + 1)]; K = [[0] * (m + 1) for _ in range(n + 1)]; C[0][0] = 0
    for i in range(1, n + 1):
        for j in range(i, m + 1):
            for k in range(i - 1, j):
                d = B[j - 1][1] - B[k][0]; c = C[i - 1][k] + (np.log(max(.05, d) * tot / S[i - 1])) ** 2
                if c < C[i][j]: C[i][j], K[i][j] = c, k
    if C[n][m] >= inf: return None
    L, j = [], m
    for i in range(n, 0, -1): k = K[i][j]; L.append((B[k][0], B[j - 1][1])); j = k
    return L[::-1]
def times(text, B):
    text = re.sub(r"\[[^\]]*\]", " ", re.sub(r"#.*", "", text)); S = [[w for w in s.split() if re.search(r"\w", w)] for s in re.findall(r"[^.!?\n]+[.!?]*", text)]; S = [s for s in S if s]; w = [sum(1.6 + len(x) for x in s) for s in S]; M = match(w, B) if len(S) <= len(B) else None
    if not M: M = [(B[0][0], B[-1][1])]; S = [[x for s in S for x in s]]
    return [dict(w=q, t=round(a, 3), e=round(b, 3)) for s, (x, y) in zip(S, M) for q, a, b in share(s, x, y)]
if __name__ == "__main__":
    if len(sys.argv) < 4: raise SystemExit("python tools/voice_words.py voice.wav voice.txt <film folder>")
    f, t, D = sys.argv[1:4]; x, r = load(f); B = spoken(x, r)
    if not B: raise SystemExit("the file is silent")
    O = os.path.join(D, "voice"); os.makedirs(O, exist_ok=True); o = os.path.join(O, "v.wav"); L = times(open(t, encoding="utf8").read(), B)
    if os.path.abspath(o) != os.path.abspath(f): shutil.copyfile(f, o)
    json.dump(dict(words=L, end=round(len(x) / r, 3)), open(os.path.join(O, "words.json"), "w", encoding="utf8"), indent=1); print("words", len(L), "in", round(len(x) / r, 2), "s ->", O)
