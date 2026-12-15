"""Best cut points near rough speaker changes: the quietest 40 ms within a window, so cuts land in pauses.

usage: python tools/audio/quiet_points.py <audio> <t1,t2,...> [--window 0.35]
Prints per time: the quietest point within +/- window, its level, the noise floor and a 50 ms level profile.
- quietest point within ~4 dB of the floor = a real pause: cut there;
- still 10+ dB above the floor = the speakers overlap: cut at the frame where speakers.py changes label instead.
"""
import sys
import numpy as np
from audio_io import load

args = sys.argv[1:]
src, times = args[0], [float(t) for t in args[1].split(',')]
win = float(args[args.index('--window') + 1]) if '--window' in args else 0.35
sr, x = load(src, sr=16000, mono=True)
hop = sr // 100
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i * hop:i * hop + 2 * hop] ** 2)) + 1e-9) for i in range(len(x) // hop)])
floor = np.percentile(db[db > -100], 10)
print(f'noise floor ~{floor:.1f} dB')
for t in times:
    a, b = max(0, int((t - win) * 100)), min(len(db), int((t + win) * 100))
    sm = np.convolve(db[a:b], np.ones(4) / 4, 'same')
    i = int(np.argmin(sm)); q = sm[i]
    kind = 'pause' if q < floor + 4 else 'overlap?' if q > floor + 10 else 'soft'
    print(f'~{t:6.2f}: quietest {(a + i) / 100:6.2f} s at {q:5.1f} dB ({kind}) | 50 ms: ' + ' '.join(f'{v:4.0f}' for v in db[a:b:5]))
