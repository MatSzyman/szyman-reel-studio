"""Small numpy synth kit shared by the scores (instruments, envelopes, noise, loudness helpers)."""
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(20261011)

def T(n): return np.arange(int(round(n * SR))) / SR
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def nm(s): return 12 * (int(s[-1]) + 1) + NOTE[s[:-1]]   # 'A2' -> midi

def add(buf, x, t, gain=1.0, pan=0.0):
    i0 = int(round(t * SR))
    if i0 >= buf.shape[1] or i0 + len(x) <= 0: return
    if x.ndim == 1:
        gl, gr = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2), np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
        x = np.vstack([x * gl, x * gr])
    s0 = max(0, -i0); i0c = max(0, i0)
    n = min(x.shape[1] - s0, buf.shape[1] - i0c)
    buf[:, i0c:i0c + n] += gain * x[:, s0:s0 + n]

def lp(x, fc, order=2): b, a = signal.butter(order, min(fc, SR / 2 - 100) / (SR / 2), 'low'); return signal.lfilter(b, a, x)
def hp(x, fc, order=2): b, a = signal.butter(order, fc / (SR / 2), 'high'); return signal.lfilter(b, a, x)
def bp(x, lo, hi, order=2): b, a = signal.butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], 'band'); return signal.lfilter(b, a, x)
def env_ad(n, a, d, sustain=0.0):
    t = np.arange(n) / SR
    return np.where(t < a, t / max(a, 1e-6), sustain + (1 - sustain) * np.exp(-(t - a) / max(d, 1e-6)))
def saw(f, t, phase=0.0): return 2 * ((f * t + phase) % 1.0) - 1
def supersaw(f, dur, voices=5, detune=0.14):
    t = T(dur); out = np.zeros_like(t)
    for v in range(voices):
        cents = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune * 100 if voices > 1 else 0
        out += saw(f * 2 ** (cents / 1200), t, rng.random())
    return out / voices
def noise(dur): return rng.standard_normal(int(round(dur * SR)))
def reverb(x, secs=2.2, wet=0.25, pre=0.012, seed=3):
    r = np.random.default_rng(seed)
    n = int(secs * SR); t = np.arange(n) / SR
    irs = []
    for ch in range(2):
        ir = r.standard_normal(n) * np.exp(-t * 6.9 / secs)
        ir = lp(ir, 6500); ir[: int(pre * SR)] = 0; irs.append(ir / np.sqrt(np.sum(ir ** 2)))
    y = np.vstack([signal.fftconvolve(x[c], irs[c])[: x.shape[1]] for c in range(2)])
    return (1 - wet) * x + wet * y * 2.2

def kick(dur=0.42, punch=1.0, tight=1.0):
    t = T(dur)
    f = 44 + 110 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 6.5 * tight) * np.minimum(1, t / 0.0015)
    click = hp(noise(dur), 2500) * np.exp(-t * 400) * 0.35 * punch
    return np.tanh((body + click) * 1.6) / np.tanh(1.6)
def boom(dur=1.2, f0=70, f1=28):
    t = T(dur); f = f1 + (f0 - f1) * np.exp(-t * 3.5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) * np.minimum(1, t / 0.003)
def clap(dur=0.32):
    n = noise(dur); t = T(dur)
    e = np.zeros_like(t)
    for k, d in enumerate([0, 0.011, 0.022]): e += (t >= d) * np.exp(-np.maximum(t - d, 0) * (180 if k < 2 else 14))
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * 0.5
    return bp(n, 900, 4200) * e * 0.9 + body
def hat(dur=0.05, decay=60, bright=7000):
    t = T(dur); return hp(noise(dur), bright, 3) * np.exp(-t * decay)
def stab(notes, dur=0.22, cutoff=2600, detune=0.15):
    out = sum(supersaw(midi(m), dur, 5, detune) for m in notes) / len(notes)
    return lp(out, cutoff, 2) * env_ad(int(round(dur * SR)), 0.004, dur * 0.45)
def bass_note(m, dur=0.21, bright=520):
    t = T(dur); f = midi(m)
    x = 0.65 * np.sin(2 * np.pi * f * t) + 0.35 * lp(saw(f, t), bright)
    return np.tanh(x * 1.5) * env_ad(len(t), 0.004, 0.12, 0.35) * np.minimum(1, (dur - t) / 0.02)
def reese(m, dur, cutoff=420):
    t = T(dur); f = midi(m)
    x = saw(f * 2 ** (-0.09 / 12), t, 0.1) + saw(f * 2 ** (0.09 / 12), t, 0.6) + 0.8 * np.sin(2 * np.pi * f / 2 * t)
    x = lp(x, cutoff, 2)
    return np.tanh(x * 1.2) * np.minimum(1, t / 0.008) * np.minimum(1, (dur - t) / 0.03)
def pluck(m, dur=0.16, bright=3800):
    t = T(dur); f = midi(m)
    x = signal.square(2 * np.pi * f * t, 0.3) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5
    return lp(x, bright) * np.exp(-t * 22) * np.minimum(1, t / 0.002)
def bell(m, dur=1.6):
    t = T(dur); f = midi(m)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.4) * np.minimum(1, t / 0.002)
def glass(m, dur=1.2):
    t = T(dur); f = midi(m)
    mod = np.sin(2 * np.pi * f * 7.01 * t) * 1.3 * np.exp(-t * 9)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.2) * np.minimum(1, t / 0.001)
def pad(notes, dur, attack=0.35, cutoff=1500, release=0.4):
    out = sum(supersaw(midi(m), dur, 7, 0.22) for m in notes) / len(notes)
    out = lp(out, cutoff, 2)
    t = T(dur)
    return out * np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release)
def riser(dur, f0=300, f1=7000, tone=True):
    t = T(dur); n = noise(dur)
    fc = f0 * (f1 / f0) ** (t / dur)
    out = np.zeros_like(n); blk = 480; zi = None
    for i in range(0, len(n), blk):
        c = fc[i]; b, a = signal.butter(2, [max(40, c * 0.6) / (SR / 2), min(c * 1.4, SR / 2 - 200) / (SR / 2)], 'band')
        if zi is None: zi = signal.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = signal.lfilter(b, a, n[i:i + blk], zi=zi)
    x = out * (t / dur) ** 2.2
    if tone:
        f = 220 * (4 ** (t / dur)); x += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2
    return x
def whoosh(dur=0.45, peak=0.6, lo=250, hi=5200):
    t = T(dur); n = noise(dur); x = t / dur
    shape = np.where(x < peak, (x / peak) ** 2, np.exp(-(x - peak) / (1 - peak) * 4))
    fc = lo + (hi - lo) * np.sin(np.pi * np.clip(x / (peak * 1.6), 0, 1)) ** 2
    out = np.zeros_like(n); blk = 240; zi = None
    for i in range(0, len(n), blk):
        c = fc[i]; b, a = signal.butter(2, [max(60, c * 0.55) / (SR / 2), min(c * 1.6, SR / 2 - 200) / (SR / 2)], 'band')
        if zi is None: zi = signal.lfilter_zi(b, a) * 0
        out[i:i + blk], zi = signal.lfilter(b, a, n[i:i + blk], zi=zi)
    return out * shape
def ui_click(pitch=2400, body=1.0):
    dur = 0.06; t = T(dur)
    tick = hp(noise(dur), 3000) * np.exp(-t * 900)
    blip = np.sin(2 * np.pi * pitch * t) * np.exp(-t * 140) * 0.55
    thump = np.sin(2 * np.pi * 160 * t) * np.exp(-t * 60) * 0.45 * body
    return tick * 0.8 + blip + thump
def pop(m, dur=0.09):
    t = T(dur); f = midi(m) * (1 + 0.9 * np.exp(-t * 90))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38) * np.minimum(1, t / 0.0008)

def sweep_lp(x, f_start, f_end, blk=480):
    """time-varying low-pass (exponential cutoff sweep) on a mono signal"""
    n = len(x); out = np.zeros_like(x); zi = None
    for i in range(0, n, blk):
        c = f_start * (f_end / f_start) ** (i / max(1, n - 1))
        b, a = signal.butter(2, min(c, SR / 2 - 200) / (SR / 2), 'low')
        if zi is None: zi = signal.lfilter_zi(b, a) * x[0]
        out[i:i + blk], zi = signal.lfilter(b, a, x[i:i + blk], zi=zi)
    return out

def limiter(x, ceiling_db=-1.2, look=0.003, release=0.08):
    """look-ahead brickwall limiter on a (2, N) buffer; gain = min over the look-ahead window, smoothed release"""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    ceil = 10 ** (ceiling_db / 20)
    need = np.minimum(1.0, ceil / np.maximum(np.max(np.abs(x), axis=0), 1e-9))
    L = max(2, int(look * SR))
    # min over +-L, then a moving average over L: the attack ramps in smoothly and never exceeds `need`
    g = uniform_filter1d(minimum_filter1d(need, size=2 * L + 1, mode='nearest'), size=L, mode='nearest')
    g = np.minimum(g, need)
    a = np.exp(-1 / (release * SR))   # slow release: one-pole lag, clamped so it never lets a peak through
    gs = np.minimum(signal.lfilter([1 - a], [1, -a], g, zi=[g[0] * a])[0], g)
    return x * gs
