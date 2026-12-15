"""Word-level transcription with faster-whisper large-v3 (CPU int8 on this box), any language.

usage: python tools/audio/transcribe.py <audio> <out.json> [--lang en] [--vad] [--model large-v3] [--from S] [--to S]
Writes {"language", "segments":[{"t0","t1","text","words"}], "words":[{"w","t0","t1","p"}]}, times on the full file.
- Without --vad Whisper stretches words over pauses: t0 is usually right, t1 often is not.
- --vad tightens the timing but quiet fillers ("um", a soft "yeah") can disappear.
- Whisper invents "Thank you." on digital silence; words whose span is silent are dropped and reported.
"""
import json, sys, time
import numpy as np
from faster_whisper import WhisperModel
from audio_io import load

args = sys.argv[1:]
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
src, dst = args[0], args[1]
sr, x = load(src, sr=16000, mono=True)
a = float(opt('--from', 0)); b = float(opt('--to', len(x) / sr))
t = time.time()
model = WhisperModel(opt('--model', 'large-v3'), device='cpu', compute_type='int8', cpu_threads=8)
segs, info = model.transcribe(x[int(a * sr):int(b * sr)], language=opt('--lang'), word_timestamps=True, beam_size=5,
                              vad_filter='--vad' in args, vad_parameters={'min_silence_duration_ms': 100} if '--vad' in args else None,
                              condition_on_previous_text=False)
out, dropped = {'language': info.language, 'segments': [], 'words': []}, []
for s in segs:
    ws = []
    for w in s.words:
        t0, t1 = round(w.start + a, 3), round(w.end + a, 3)
        seg = x[int(t0 * sr):max(int(t1 * sr), int(t0 * sr) + 1)]
        if np.sqrt(np.mean(seg ** 2)) < 1e-4: dropped.append(f'{w.word.strip()}@{t0}'); continue  # silent span = hallucination
        ws.append({'w': w.word.strip(), 't0': t0, 't1': t1, 'p': round(w.probability, 3)})
    if ws:
        out['segments'].append({'t0': ws[0]['t0'], 't1': ws[-1]['t1'], 'text': ' '.join(w['w'] for w in ws), 'words': ws})
        out['words'] += ws
json.dump(out, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.stdout.reconfigure(encoding='utf-8')
print(f"{info.language}, {len(out['words'])} words, {time.time() - t:.0f}s" + (f", dropped as silence: {' '.join(dropped)}" if dropped else ''))
for s in out['segments']:
    print(f"{s['t0']:7.2f}-{s['t1']:7.2f}  {s['text']}")
