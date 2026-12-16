"""Estimate how long a Polish TTS voiceover runs, and lint it before generation.

usage: python vo_length.py <vo_elevenlabs.txt> [--rate 6.0] [--gap 0.2] [--target 78]

The file is the TTS version: numbers spelled out, one paragraph per beat, paragraphs separated by a blank line.
Duration = syllables / rate + gap after every sentence. Syllables are counted as vowel groups (a ą e ę i o ó u y),
with "i" before another vowel not counted ("nie" = 1), which is close enough for Polish TTS timing.
The rate range 5.5-6.5 syl/s brackets an ElevenLabs clone at speed 1.0-1.1; measure the real file afterwards.

Lint: digits left in the text (TTS reads them inconsistently), dashes, fragments (<= 3 words) and long sentences.
"""
import argparse
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

VOWELS = 'aąeęioóuy'
WORD = re.compile(r'[^\W\d_]+')


def syllables(word):
    w = word.lower()
    n = sum(c in VOWELS for c in w) - len(re.findall('i(?=[aąeęoóuy])', w))
    return max(n, 1)


def sentences(paragraph):
    parts = re.findall(r'[^.?!]+[.?!]+|[^.?!]+$', paragraph.strip())
    return [p.strip() for p in parts if p.strip()]


def main():
    ap = argparse.ArgumentParser(description='Estimate Polish VO length and lint the TTS text.')
    ap.add_argument('path')
    ap.add_argument('--rate', type=float, default=6.0, help='syllables per second for the timeline (default 6.0)')
    ap.add_argument('--gap', type=float, default=0.2, help='pause after each sentence, seconds (default 0.2)')
    ap.add_argument('--target', type=float, help='target length in seconds, to print the difference')
    a = ap.parse_args()

    text = open(a.path, encoding='utf-8').read()
    paragraphs = [p for p in re.split(r'\n\s*\n', text) if p.strip()]

    t, total_syl, total_words, n_sent, issues = 0.0, 0, 0, 0, []
    rows = []
    for pi, para in enumerate(paragraphs, 1):
        p_start, p_syl = t, 0
        for s in sentences(para):
            words = WORD.findall(s)
            syl = sum(syllables(w) for w in words)
            dur = syl / a.rate
            n_sent += 1
            rows.append(f'  {n_sent:2d} {t:5.1f}-{t + dur:5.1f}  ({len(words):2d} w) {s}')
            if len(words) <= 3:
                issues.append(f'fragment, sentence {n_sent}: "{s}" (keep only if it carries a new fact or is the hook question)')
            if len(words) > 30 or dur > 8:
                issues.append(f'long, sentence {n_sent}: {len(words)} words / {dur:.1f} s, check it can be said in one breath')
            t += dur + a.gap
            p_syl += syl
            total_words += len(words)
        total_syl += p_syl
        rows.insert(len(rows) - len(sentences(para)), f'paragraph {pi}: {p_start:5.1f}-{t - a.gap:5.1f} s, {p_syl} syl')

    for m in re.finditer(r'\d+', text):
        issues.append(f'digit "{m.group()}" left in the TTS text, spell it out in the right case')
    for m in re.finditer(r'—|–| - | -- ', text):
        issues.append(f'dash at char {m.start()}, use a comma, colon or a new sentence')

    print(f'timeline at {a.rate} syl/s, {a.gap} s gaps:')
    print('\n'.join(rows))
    print(f'\nTOTAL {total_words} words, {total_syl} syllables, {n_sent} sentences, {len(paragraphs)} paragraphs')
    for r in (5.5, 6.0, 6.5):
        d = total_syl / r + a.gap * (n_sent - 1)
        extra = f'  ({d - a.target:+.1f} s vs target)' if a.target else ''
        print(f'  @{r} syl/s: {d:5.1f} s{extra}')
    print('\nlint:' if issues else '\nlint: clean')
    for i in issues:
        print('  -', i)


if __name__ == '__main__':
    main()
