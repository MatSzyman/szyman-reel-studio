"""Forced alignment (torchaudio MMS_FA) of a known transcript over a whole clip -> word timings (~20 ms).

usage: python tools/audio/align_words.py <audio> <lines.json> <out.json> [--bursts]
lines.json: {"lines": [{"spk": "J", "text": "So, what was your job?"}, ...],
             "spoken": {"it": "ai ti", "240": "dwieście czterdzieści"}}   required for tokens without letters
Writes {"words":[{"w","t0","t1","score","spk"}]}; display words keep their case and punctuation.
Fix the transcript first (transcribe.py output, corrected by ear): the aligner trusts it word for word.
Scores drop on synthetic or voice-changed speech (ElevenLabs gave 0.01-0.35 where real voices gave 0.5-0.99). There,
use --bursts: it prints the speech bursts (10 ms energy) with the aligned words, so onsets can be snapped by hand.
"""
import json
import re
import sys
import unicodedata


def normalize(text):
    return unicodedata.normalize('NFC', text.casefold().replace('’', "'"))


def spoken(token, overrides):
    key = normalize(token)
    bare = re.sub(r"[^\w']", '', key)
    # Match symbols literally, then try the usual punctuation-free spelling.
    text = overrides.get(key, overrides.get(bare, bare))
    if not isinstance(text, str):
        return []
    # MMS_FA expects plain Latin letters. NFKD does not decompose ł.
    folded = unicodedata.normalize('NFKD', normalize(text).replace('ł', 'l'))
    words = re.sub(r"[^a-z'\s]", '', folded).split()
    return [word for word in words if word.strip("'")]


def prepare_transcript(transcript):
    overrides = {normalize(k): v for k, v in transcript.get('spoken', {}).items() if k}
    tokens = []
    missing = []
    for line in transcript['lines']:
        for token in line['text'].split():
            words = spoken(token, overrides)
            if not words:
                missing.append(token)
            tokens.append((line.get('spk', ''), token, words))
    if missing:
        names = ', '.join(json.dumps(t, ensure_ascii=False) for t in dict.fromkeys(missing))
        raise ValueError(f'Brak wymowy dla {names}. Dodaj wymowę do mapy "spoken" '
                         'lub usuń niewypowiadane znaki z tekstu.')
    if not tokens:
        raise ValueError('Brak słów do synchronizacji.')
    return tokens


def align(src, tokens):
    import numpy as np
    import torch, torchaudio
    from audio_io import load

    sr, x = load(src, sr=16000, mono=True)
    bundle = torchaudio.pipelines.MMS_FA
    model = bundle.get_model(with_star=False).eval()
    labels = bundle.get_dict(star=None)
    with torch.inference_mode():
        em, _ = model(torch.from_numpy(x)[None])
        em = torch.log_softmax(em, dim=-1)
    flat = [w for _, _, words in tokens for w in words]
    targets = torch.tensor([[labels[c] for w in flat for c in w]], dtype=torch.int32)
    ali, sc = torchaudio.functional.forced_align(em, targets, blank=0)
    spans = torchaudio.functional.merge_tokens(ali[0], sc[0].exp())
    fr = len(x) / em.shape[1] / sr
    ci, wsp = 0, []
    for w in flat:
        s = spans[ci:ci + len(w)]
        ci += len(w)
        wsp.append((s[0].start * fr, s[-1].end * fr, float(np.mean([q.score for q in s]))))
    out, k = [], 0
    for spk, token, words in tokens:
        g = wsp[k:k + len(words)]
        k += len(words)
        out.append({'w': token, 't0': round(g[0][0], 3), 't1': round(g[-1][1], 3),
                    'score': round(float(np.mean([q[2] for q in g])), 3), 'spk': spk})
    return out, sr, x


def print_bursts(sr, x, out):
    import numpy as np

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


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    src, lines_path, dst = sys.argv[1:4]
    with open(lines_path, encoding='utf-8') as f:
        transcript = json.load(f)
    try:
        tokens = prepare_transcript(transcript)
    except ValueError as exc:
        sys.exit(f'{lines_path}: {exc}')
    out, sr, x = align(src, tokens)
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump({'words': out}, f, ensure_ascii=False, indent=1)
    for w in out:
        print(f"{w['spk']:2s}{w['t0']:7.2f}-{w['t1']:6.2f}  score {w['score']:.2f}{'  LOW' if w['score'] < 0.3 else ''}  {w['w']}")
    if '--bursts' in sys.argv[4:]:
        print_bursts(sr, x, out)
