"""Forced alignment (torchaudio MMS_FA) of a known transcript over a whole clip -> word timings (~20 ms).

usage: python tools/audio/align_words.py <audio> <lines.json> <out.json> [--bursts]
lines.json: {"lines": [{"spk": "J", "text": "So, what was your job?"}, ...],
             "spoken": {"it": "ai ti", "javascript": "java script"}}   optional: how a word sounds, in plain letters
Writes {"words":[{"w","t0","t1","score","spk"}]}; display words keep their case and punctuation.
Fix the transcript first (transcribe.py output, corrected by ear): the aligner trusts it word for word.
Scores drop on synthetic or voice-changed speech (ElevenLabs gave 0.01-0.35 where real voices gave 0.5-0.99). There,
use --bursts: it prints the speech bursts (10 ms energy) with the aligned words, so onsets can be snapped by hand.
"""
import json, re, sys
import numpy as np
import torch, torchaudio
from audio_io import load

args = sys.argv[1:]
src, lines_path, dst = args[:3]
L = json.load(open(lines_path, encoding='utf-8'))
SPOKEN = {k.lower(): v for k, v in L.get('spoken', {}).items()}

FOLD = str.maketrans('ąćęłńóśźż', 'acelnoszz')  # the model reads plain latin letters; without this Polish words lose letters

def spoken(tok):
    k = re.sub(r"[^\w']", '', tok.lower().replace('’', "'"))
    return re.sub(r"[^a-z' ]", '', SPOKEN.get(k, k).lower().translate(FOLD)).split()

toks = [(ln.get('spk', ''), t) for ln in L['lines'] for t in ln['text'].split()]
sr, x = load(src, sr=16000, mono=True)
bundle = torchaudio.pipelines.MMS_FA
model = bundle.get_model(with_star=False).eval()
DICT = bundle.get_dict(star=None)
with torch.inference_mode():
    em, _ = model(torch.from_numpy(x)[None])
    em = torch.log_softmax(em, dim=-1)
sp = [spoken(t) for _, t in toks]
flat = [w for s in sp for w in s]
ali, sc = torchaudio.functional.forced_align(em, torch.tensor([[DICT[c] for w in flat for c in w]], dtype=torch.int32), blank=0)
spans = torchaudio.functional.merge_tokens(ali[0], sc[0].exp())
fr = len(x) / em.shape[1] / sr
ci, wsp = 0, []
for w in flat:
    s = spans[ci:ci + len(w)]; ci += len(w)
    wsp.append((s[0].start * fr, s[-1].end * fr, float(np.mean([q.score for q in s]))))
out, k = [], 0
for (spk, t), s in zip(toks, sp):
    g = wsp[k:k + len(s)]; k += len(s)
    out.append({'w': t, 't0': round(g[0][0], 3), 't1': round(g[-1][1], 3), 'score': round(float(np.mean([q[2] for q in g])), 3), 'spk': spk})
json.dump({'words': out}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

sys.stdout.reconfigure(encoding='utf-8')
for w in out:
    print(f"{w['spk']:2s}{w['t0']:7.2f}-{w['t1']:6.2f}  score {w['score']:.2f}{'  LOW' if w['score'] < 0.3 else ''}  {w['w']}")
if '--bursts' in args:
    hop = sr // 100; n = len(x) // hop
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i * hop:i * hop + 2 * hop] ** 2)) + 1e-9) for i in range(n)])
    on = db > np.percentile(db[db > -100], 15) + 9
    print('\nspeech bursts (start-end, peak dB, aligned words starting inside):')
    i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and (on[j] or on[j:j + 5].any()): j += 1
            if j - i >= 4:
                ws = ' '.join(w['w'] for w in out if i / 100 - .05 <= w['t0'] < j / 100)
                print(f'  {i / 100:7.2f}-{j / 100:6.2f}  {db[i:j].max():5.1f}  {ws}')
            i = j
        else: i += 1
