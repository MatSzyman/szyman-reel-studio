"""Put a re-voiced take (e.g. ElevenLabs voice changer on mute_spans.py output) back into the original dialogue.

usage: python tools/audio/revoice_merge.py <original> <revoice> <spans.json> <out.wav> [--max-offset-ms 60]
spans.json: {"mute": [...]}  the other speaker's spans; the re-voiced speaker is everything between them
         or {"keep": [...]}  the re-voiced speaker's spans directly (t1 null = to the end)
- offset: the re-voice is slid onto the original timeline by 1 ms envelope cross-correlation over the kept spans
  (an mp3 round trip adds ~25 ms; a voice changer keeps the timing, not the waveform);
- gain per kept span, matched on the frames where the new voice is active (clipped to +/-6 dB);
- a voice changer returns studio-clean audio, so a room-tone bed built from the original's speech-free pauses runs
  under the new voice at the original ambience level (otherwise the street drops out whenever he speaks);
- 20 ms crossfades at every cut; the output has exactly the original length.
"""
import json, sys
import numpy as np
from audio_io import load, save, spans, complement

args = sys.argv[1:]
src, rev, spec_path, dst = args[:4]
max_off = int(args[args.index('--max-offset-ms') + 1]) if '--max-offset-ms' in args else 60
sr, o = load(src); o = o.astype(np.float64)
_, e = load(rev, sr=sr, mono=True); e = e.astype(np.float64)
om, N = o.mean(1), len(o)
DUR = N / sr
spec = json.load(open(spec_path, encoding='utf-8'))
KEEP = spans(spec, DUR, 'keep') if 'keep' in spec else complement(spans(spec, DUR), DUR)

hop = sr // 1000  # 1. offset at 1 ms
def env(x): n = len(x) // hop; return np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
Eo, Ee = env(om), env(e)
m = np.zeros(len(Eo), bool)
for a, b in KEEP: m[int(a * 1000):int(b * 1000)] = True
idx = np.arange(len(Eo))[m]; idx = idx[idx + max_off < len(Ee)]
corr, k = max((np.corrcoef(Ee[idx + k], Eo[idx])[0, 1], k) for k in range(0, max_off))
off = k * hop
print(f'offset {k} ms (envelope corr {corr:.3f})')
v = np.zeros(N); seg = e[off:off + N]; v[:len(seg)] = seg

F = int(sr * 0.02)  # 2. gain per kept span
def frames_rms(x, a, b):
    s = x[int(a * sr):int(b * sr)]; n = len(s) // F
    return np.sqrt((s[:n * F].reshape(n, F) ** 2).mean(1))
gains = []
for a, b in KEEP:
    rv, ro = frames_rms(v, a, b), frames_rms(om, a, b)
    act = rv > rv.max() * 10 ** (-25 / 20)
    g = np.clip(np.sqrt((ro[act] ** 2).mean() / (rv[act] ** 2).mean()), 10 ** (-6 / 20), 10 ** (6 / 20)) if act.any() else 1.0
    gains.append(g); print(f'span {a:6.2f}-{b:6.2f}: gain {20 * np.log10(g):+5.1f} dB')

r = frames_rms(om, 0, DUR); db = 20 * np.log10(r + 1e-12)  # 3. room tone from speech-free stretches (not digital silence)
live = db > -90
floor = np.percentile(db[live], 8); quiet = (db < floor + 4) & live
runs, i = [], 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if j - i >= 10: runs.append((i * F + F, j * F - F))  # >= 200 ms, one frame trimmed each side
        i = j
    else: i += 1
X = int(0.03 * sr)
bed = o[runs[0][0]:runs[0][1]]
for a, b in runs[1:]:
    p = o[a:b]; x = int(min(X, len(p) // 2, len(bed) // 2)); w = np.linspace(0, 1, x)[:, None]
    bed = np.concatenate([bed[:-x], bed[-x:] * (1 - w) + p[:x] * w, p[x:]])
print(f'room tone: {len(runs)} pauses, {len(bed) / sr:.2f} s, {20 * np.log10(np.sqrt((bed ** 2).mean())):.1f} dBFS')
tone = np.concatenate([bed] * (N // len(bed) + 2))[:N]

t = np.arange(N) / sr  # 4. assemble with 20 ms crossfades
R = 0.010
w = np.zeros(N)
for (a, b), g in zip(KEEP, gains):
    w = np.maximum(w, np.minimum(np.clip((t - (a - R)) / (2 * R), 0, 1), np.clip(((b + R) - t) / (2 * R), 0, 1)))
    v[max(0, int((a - R) * sr)):int((b + R) * sr)] *= g
y = o * (1 - w[:, None]) + (v[:, None] + tone) * w[:, None]
peak = np.abs(y).max()
if peak > 0.99: y *= 0.99 / peak
save(dst, sr, y)
print(f'{dst}: peak {20 * np.log10(np.abs(y).max()):.1f} dBFS, {len(y) / sr:.3f} s (original {DUR:.3f} s)')
