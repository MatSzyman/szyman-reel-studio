"""Silence spans of an audio file with short ramps; the output keeps the exact length, rate and channels.

usage: python tools/audio/mute_spans.py <in> <spans.json> <out.wav> [--ramp-ms 10]
spans.json: {"mute": [[t0, t1], ...]} in seconds, t1 null = to the end. Each edge fades over 2 x ramp, centred on the cut.
Put cuts in pauses where there is one; at overlaps cut where speakers.py shows the change. Check the result by
running transcribe.py on the output: only the kept speaker should be heard.
"""
import json, sys
import numpy as np
from audio_io import load, save, spans

args = sys.argv[1:]
src, spec, dst = args[:3]
ramp = float(args[args.index('--ramp-ms') + 1]) / 1000 if '--ramp-ms' in args else 0.010
sr, x = load(src)
dur = len(x) / sr
t = np.arange(len(x)) / sr
g = np.ones(len(x), np.float32)
for a, b in spans(json.load(open(spec, encoding='utf-8')), dur):
    lo = np.clip((t - (a - ramp)) / (2 * ramp), 0, 1) if a > 0 else np.ones_like(t)   # 0 -> 1 across the start
    hi = np.clip(((b + ramp) - t) / (2 * ramp), 0, 1) if b < dur else np.ones_like(t)  # 1 -> 0 across the end
    g *= 1 - np.minimum(lo, hi).astype(np.float32)
save(dst, sr, x * g[:, None])
print(f'{dst}: {dur:.3f} s, {sr} Hz, {x.shape[1]} ch, {np.mean(g < 0.5):.0%} muted')
