# kit.py: a small sound workshop in numpy (48 kHz, stereo as arrays n x 2). Everything is made here, nothing is downloaded.
import numpy as np, wave
R = 48000; rng = np.random.default_rng(7)
def T(d): return np.arange(int(d * R)) / R
def noise(d): return rng.standard_normal(int(d * R))
def fftfilt(x, f):
    """f(freqs) -> gain"""
    n = len(x); X = np.fft.rfft(x, axis=0); g = f(np.fft.rfftfreq(n, 1 / R)); return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), n, axis=0)
def band(x, lo, hi, s=2): return fftfilt(x, lambda f: 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * s)) / np.sqrt(1 + (f / hi) ** (2 * s)))
def low(x, hi, s=2): return fftfilt(x, lambda f: 1 / np.sqrt(1 + (f / hi) ** (2 * s)))
def high(x, lo, s=2): return fftfilt(x, lambda f: 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * s)))
def curve(d, *pts):
    """curve(1, (0,0), (.1,1), (1,0)): straight lines between points"""
    return np.interp(T(d), [p[0] for p in pts], [p[1] for p in pts])
def phase(f): return 2 * np.pi * np.cumsum(f) / R
def saw(f, n=None): p = phase(f) / 2 / np.pi if not np.isscalar(f) else T(n) * f; return 2 * (p % 1) - 1
def sine(f, d=None): return np.sin(phase(f)) if not np.isscalar(f) else np.sin(2 * np.pi * f * T(d))
def dec(d, t): return np.exp(-T(d) / t)
def fade(x, a=.004, b=.01):
    x = x.copy(); n, m = max(1, int(a * R)), max(1, int(b * R)); u, v = np.linspace(0, 1, n), np.linspace(1, 0, m); x[:n] = (x[:n].T * u).T; x[-m:] = (x[-m:].T * v).T; return x
def sat(x, k=2): return np.tanh(x * k) / np.tanh(k)
def norm(x, p=.9): return x * p / max(1e-9, np.abs(x).max())
def slowband(x, f, q=1.4, block=512):
    """band pass whose middle moves: f = curve in Hz (state variable filter)"""
    lo = bp = 0.0; y = np.empty_like(x); g = 2 * np.sin(np.pi * np.minimum(f, R / 6.5) / R); k = 1 / q
    for i in range(len(x)): lo += g[i] * bp; hp = x[i] - lo - k * bp; bp += g[i] * hp; y[i] = bp
    return y
def reverb(x, d=1.6, wet=.25, dark=4500, pre=.012):
    x2 = x if x.ndim == 2 else np.stack([x, x], 1); n = int(d * R); e = np.exp(-np.arange(n) / R / (d / 5)); out = []
    for c in range(2): h = low(np.random.default_rng(11 + c).standard_normal(n) * e, dark); h = np.concatenate([np.zeros(int(pre * R)), h]); h /= np.sqrt((h ** 2).sum()); m = len(x2) + len(h); N = 1 << int(np.ceil(np.log2(m))); out.append(np.fft.irfft(np.fft.rfft(x2[:, c], N) * np.fft.rfft(h, N), N)[:m])
    y = np.stack(out, 1) * wet; y[:len(x2)] += x2; return y
def pan(x, p=0): """-1 left .. 1 right (number or curve)"""; a = (np.asarray(p) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
def put(buf, x, t, g=1.0):
    """adds x into buf at time t"""
    x = x if x.ndim == 2 else np.stack([x, x], 1); i = int(t * R); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(buf) - i)
    if n > 0: buf[i:i + n] += x[j:j + n] * g
def save(path, x, peak=None):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = norm(x, peak) if peak else np.clip(x, -1, 1); w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def load(path): w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768; return a.reshape(-1, w.getnchannels())
def add(*xs):
    n = max(len(x) for x in xs); y = np.zeros((n, 2))
    for x in xs: y[:len(x)] += x if x.ndim == 2 else np.stack([x, x], 1)
    return y
