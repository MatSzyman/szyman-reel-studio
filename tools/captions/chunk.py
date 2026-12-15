"""Group timed words into caption chunks for tools/captions/render.mjs.

usage: python tools/captions/chunk.py <words.json> <out.json> [--max-words 3] [--max-chars 18] [--gap 0.45]
                                     [--accent "#11F431"] [--emoji home=🏠,money=💰]
                                     [--mode fill|active] [--top 1270] [--size 80]
--mode fill keeps spoken words lit, active lights only the current word; --top / --size place and size the text
(px on the 1080x1920 frame; keep the block above the bottom ~20% that Reels/TikTok cover with their UI).
words.json: {"words": [{"w", "t0", "t1", "spk"?}]}  (tools/audio/align_words.py output, onsets corrected where needed)
1. Hard breaks: speaker change, a word ending in . ? !, a pause longer than --gap.
2. Soft break: a comma, once the run has 2+ words (a lone "Um," stays with what follows).
3. Each run is cut into the fewest chunks that respect --max-words / --max-chars, with lengths as even as possible,
   so phrases do not leave one-word orphans ("Experienced" / "IT guy?", not "Experienced IT" / "guy?").
Each emoji goes on the first word that matches (case and punctuation ignored). Read the output before rendering.
"""
import json, re, sys
from functools import lru_cache

args = sys.argv[1:]
opt = lambda k, d: args[args.index(k) + 1] if k in args else d
src, dst = args[:2]
max_w, max_c, gap = int(opt('--max-words', 3)), int(opt('--max-chars', 18)), float(opt('--gap', 0.45))
emoji = dict(p.split('=', 1) for p in opt('--emoji', '').split(',') if '=' in p)
key = lambda w: re.sub(r"[^\w']", '', w.lower())

words = [{'w': w['w'], 't0': w['t0'], 't1': w['t1'], **({'spk': w['spk']} if 'spk' in w else {})}
         for w in json.load(open(src, encoding='utf-8'))['words']]
for k, e in emoji.items():
    hit = next((w for w in words if key(w['w']) == k.lower()), None)
    if hit: hit['emoji'] = e

runs, cur = [], []
for w in words:
    if cur:
        prev = cur[-1]
        if (w.get('spk') != prev.get('spk') or re.search(r'[.?!]$', prev['w']) or w['t0'] - prev['t1'] > gap
                or (prev['w'].endswith(',') and len(cur) >= 2)):
            runs.append(cur); cur = []
    cur.append(w)
if cur: runs.append(cur)

def split(run):  # fewest chunks within the limits (chars relaxed if a single word is longer), then the most even
    n = len(run); text = lambda a, b: len(' '.join(w['w'] for w in run[a:b]))
    ok = lambda a, b: b - a <= max_w and (text(a, b) <= max_c or b - a == 1)
    @lru_cache(None)
    def best(a, k):  # (cost, cuts) splitting run[a:] into k chunks
        if k == 1: return (text(a, n) ** 2, (n,)) if ok(a, n) else (float('inf'), ())
        return min(((text(a, b) ** 2 + best(b, k - 1)[0], (b,) + best(b, k - 1)[1]) for b in range(a + 1, n) if ok(a, b)),
                   default=(float('inf'), ()))
    k = next(k for k in range(1, n + 1) if best(0, k)[0] < float('inf'))
    cuts = (0,) + best(0, k)[1]
    return [run[a:b] for a, b in zip(cuts, cuts[1:])]

chunks = [c for r in runs for c in split(r)]
style = {k: int(opt('--' + k, 0)) for k in ('top', 'size') if '--' + k in args}
json.dump({'accent': opt('--accent', '#11F431'), 'mode': opt('--mode', 'fill'), **({'style': style} if style else {}),
           'chunks': [{'words': [{k: v for k, v in w.items() if k != 'spk'} for w in c]} for c in chunks]},
          open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sys.stdout.reconfigure(encoding='utf-8')
for c in chunks:
    print(f"{c[0]['t0']:7.2f}  {' '.join(w['w'] for w in c)}" + (f"  {''.join(w['emoji'] for w in c if 'emoji' in w)}" if any('emoji' in w for w in c) else ''))
print(f'{len(chunks)} chunks -> {dst}')
