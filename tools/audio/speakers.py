"""Who speaks when: speaker labels per 20 ms frame from a few spans whose speaker you already know.

usage: python tools/audio/speakers.py <audio> <anchors.json> <out.json> [--layer N]
anchors.json: {"speakers": {"J": [[t0, t1], ...], "H": [[t0, t1], ...]},   2+ speakers, one-letter keys
               "check": {"name": [t0, t1], ...}}                             optional disputed spans to rule on
Pick anchors from content (full questions, long answers): 3-5 spans of 1-6 s per speaker.
Features are wav2vec2 (torchaudio MMS) layer outputs; each speaker is the mean of its anchor frames (cosine).
Every layer is scored by leave-one-anchor-out accuracy and the best is used (layer 7-8 won on street audio, 98%).
Prints a timeline, 10 chars per second (letter = speaker, lowercase = weak, '.' = quiet) and a verdict per check span.
Short backchannels ("yeah", "mm") are the weak spot: confirm them by ear or by pitch before cutting.
"""
import json, sys
import numpy as np
import torch, torchaudio
from audio_io import load

args = sys.argv[1:]
src, anchors_path, dst = args[:3]
A = json.load(open(anchors_path, encoding='utf-8'))
sr, x = load(src, sr=16000, mono=True)
model = torchaudio.pipelines.MMS_FA.get_model(with_star=False).eval()
w2v = model.model if hasattr(model, 'model') else model
with torch.inference_mode():
    layers, _ = w2v.extract_features(torch.from_numpy(x)[None])
layers = [l[0].numpy() for l in layers]
n = len(layers[0]); hop = len(x) / sr / n
db = np.array([20 * np.log10(np.sqrt(np.mean(x[int(i * hop * sr):int((i + 1) * hop * sr)] ** 2)) + 1e-9) for i in range(n)])
speech = db > np.percentile(db[db > -100], 30)  # quietest 30% of the non-silent frames = pauses
keys = list(A['speakers'])

def mask(sp):
    m = np.zeros(n, bool)
    for a, b in sp: m[int(a / hop):int(b / hop)] = True
    return m & speech
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def scores(L, spk):  # frames x speakers, cosine to each speaker centroid
    F = unit(L - L[speech].mean(0))
    return np.stack([F @ unit(F[mask(spk[k])].mean(0)) for k in keys], 1)

def loo(L):
    ok = []
    for k in keys:
        for i, sp in enumerate(A['speakers'][k]):
            held = {kk: (v[:i] + v[i + 1:] if kk == k else v) for kk, v in A['speakers'].items()}
            m = mask([sp]); ok.append(np.mean(np.argmax(scores(L, held)[m], 1) == keys.index(k)))
    return float(np.mean(ok)), float(np.min(ok))
if '--layer' in args:
    li = int(args[args.index('--layer') + 1])
else:
    res = [loo(L) for L in layers]
    for i, (m, w) in enumerate(res): print(f'layer {i:2d}: held-out mean {m:.0%}, worst anchor {w:.0%}')
    li = int(np.argmax([m for m, _ in res])); print(f'best layer {li}')
S = scores(layers[li], A['speakers'])
srt = np.sort(S, 1); margin = srt[:, -1] - srt[:, -2]; lab = np.argmax(S, 1)
scale = np.std(margin[speech])

sys.stdout.reconfigure(encoding='utf-8')
for sec in range(int(np.ceil(n * hop))):
    row = ''
    for t in range(sec * 10, sec * 10 + 10):
        idx = [i for i in range(int(t * 0.1 / hop), int((t + 1) * 0.1 / hop)) if i < n]
        if not idx or speech[idx].mean() < 0.3: row += '.'; continue
        k = np.bincount(lab[idx], weights=margin[idx], minlength=len(keys)).argmax()
        row += keys[k].upper() if margin[idx].mean() > 0.5 * scale else keys[k].lower()
    print(f'{sec:3d}s {row}')
verdicts = {}
for name, (a, b) in A.get('check', {}).items():
    m = mask([(a, b)])
    share = {k: float(np.mean(lab[m] == i)) for i, k in enumerate(keys)} if m.any() else {}
    verdicts[name] = share
    print(f'{name:28s} {a:6.2f}-{b:6.2f}  ' + ('  '.join(f'{k} {v:.0%}' for k, v in share.items()) if share else 'no speech frames'))
json.dump({'layer': li, 'hop': hop, 'speakers': keys, 'checks': verdicts,
           'frames': [{'t': round(i * hop, 3), 'spk': keys[lab[i]], 'margin': round(float(margin[i]), 4), 'speech': bool(speech[i])} for i in range(n)]},
          open(dst, 'w', encoding='utf-8'), indent=0)
