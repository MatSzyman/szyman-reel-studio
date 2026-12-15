"""Edit a recorded voiceover for a motion explainer and move the word times with it.

usage:
  python tools/motion/vo_edit.py --reel reels/<slug> [--src voice_over.mp3] [--words work/words.json]
                                 [--gap 0.2] [--tempo 1.06] [--drop "13:^:liczy"] [--drop "12:aktywnie:$"] ...

Input: the recording plus its forced alignment (tools/audio/align_words.py -> {"words":[{"w","t0","t1","spk"}]},
where spk is the sentence number from lines.json). Paths are relative to --reel.

1. Pauses between sentences are cut to --gap seconds, measured on the 10 ms energy envelope (speech end -> next onset),
   so nothing inside a word is touched. Joins get a 12 ms crossfade.
2. --drop S:FROM:TO removes the words of sentence S from FROM through TO (inclusive); "^" = first word, "$" = last.
   Words are matched without case or punctuation. Cut at a real pause: check the gaps the script prints first.
3. The splice is time-stretched with ffmpeg atempo (WSOLA, pitch unchanged). Do not use rubberband with smooth
   transients for speech: on an earlier reel it made the voice dull ("zza zasłony"), 2.9 dB quieter at the same
   peaks. atempo kept loudness and the 2-12 kHz balance within 0.2 dB of the recording.
4. Writes audio/vo_edit.wav (48 kHz mono), work/words_edit.json and hf/assets/data/words.js (window.WORDS with s = sentence).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--reel", required=True)
ap.add_argument("--src", default="voice_over.mp3")
ap.add_argument("--words", default="work/words.json")
ap.add_argument("--gap", type=float, default=0.20)
ap.add_argument("--tempo", type=float, default=1.0)
ap.add_argument("--drop", action="append", default=[], help='S:FROM:TO, e.g. "13:^:liczy"')
ap.add_argument("--out-wav", default="audio/vo_edit.wav")
ap.add_argument("--out-words", default="work/words_edit.json")
ap.add_argument("--out-js", default="hf/assets/data/words.js")
a = ap.parse_args()
R = Path(a.reel)
SR = 48000
for d in ("audio", "work"):
    (R / d).mkdir(exist_ok=True)

raw = R / "work" / "vo_raw48.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(R / a.src), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(raw)], check=True)
sr, x = wavfile.read(raw)
x = x.astype(np.float64)
words = json.load(open(R / a.words, encoding="utf-8"))["words"]
for w in words:
    w["s"] = int(w.get("spk", w.get("s", 0)))


def norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


dropped = []
for spec in a.drop:
    s, frm, to = spec.split(":")
    s = int(s)
    idx = [i for i, w in enumerate(words) if w["s"] == s]
    if not idx:
        sys.exit(f"--drop {spec}: no sentence {s}")
    i0 = idx[0] if frm == "^" else next(i for i in idx if norm(words[i]["w"]) == norm(frm))
    i1 = idx[-1] if to == "$" else next(i for i in idx if i >= i0 and norm(words[i]["w"]) == norm(to))
    dropped.append(" ".join(w["w"] for w in words[i0:i1 + 1]))
    words = words[:i0] + words[i1 + 1:]

# ---- 10 ms energy envelope
HOP = int(sr * 0.01)
nfr = len(x) // HOP
db = 20 * np.log10(np.sqrt((x[:nfr * HOP].reshape(nfr, HOP) ** 2).mean(1)) + 1e-9)
THR = float(np.percentile(db, 5)) + 12
fi = lambda t: int(np.clip(round(t / 0.01), 0, nfr - 1))


def speech_end(t1, limit):
    i, stop = fi(t1 - 0.04), fi(limit)
    while i < stop:
        if (db[i:i + 6] < THR).all():
            return i * 0.01
        i += 1
    return limit


def speech_onset(t0, limit):
    i, stop = fi(t0 + 0.04), fi(limit)
    while i > stop:
        if (db[i - 6:i] < THR).all():
            return i * 0.01
        i -= 1
    return limit


# ---- keep-list over the source; a sentence boundary (or a dropped stretch) is a cut point
bounds = [i for i in range(1, len(words)) if words[i]["s"] != words[i - 1]["s"] or words[i]["t0"] - words[i - 1]["t1"] > 0.6]
keep, start = [], max(0.0, words[0]["t0"] - 0.06)
gaps = []
for i in bounds:
    e = speech_end(words[i - 1]["t1"], words[i]["t0"])
    o = speech_onset(words[i]["t0"], e)
    if o - e > a.gap:
        keep.append((start, e + a.gap / 2))
        start = o - a.gap / 2
    gaps.append((words[i - 1]["s"], round(o - e, 3)))
end = speech_end(words[-1]["t1"], len(x) / sr) + 0.25
keep.append((start, min(end, len(x) / sr)))

XF = int(0.012 * sr)
out, starts = np.zeros(0), []
for (s0, s1) in keep:
    seg = x[int(round(s0 * sr)):int(round(s1 * sr))].copy()
    if not len(out):
        starts.append(0.0); out = seg; continue
    starts.append((len(out) - XF) / sr)
    ramp = np.linspace(0, 1, XF)
    out[-XF:] = out[-XF:] * (1 - ramp) + seg[:XF] * ramp
    out = np.concatenate([out, seg[XF:]])


def remap(t):
    for (s0, s1), st in zip(keep, starts):
        if t <= s1 + 1e-9:
            return (st + max(0.0, t - s0)) / a.tempo
    s0, _ = keep[-1]
    return (starts[-1] + (t - s0)) / a.tempo


spliced = R / "work" / "vo_spliced.wav"
wavfile.write(spliced, sr, out.astype(np.float32))
dst = R / a.out_wav
af = []
t = a.tempo
while t > 2.0: af.append("atempo=2.0"); t /= 2.0
while t < 0.5: af.append("atempo=0.5"); t /= 0.5
af.append(f"atempo={t:.6f}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(spliced), "-af", ",".join(af), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(dst)], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dst)], capture_output=True, text=True).stdout)

new = [{"w": w["w"], "t0": round(remap(w["t0"]), 3), "t1": round(remap(w["t1"]), 3), "s": w["s"]} for w in words]
json.dump({"source": a.src, "gap": a.gap, "tempo": a.tempo, "dropped": dropped, "duration": dur, "words": new},
          open(R / a.out_words, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
js = R / a.out_js
js.parent.mkdir(parents=True, exist_ok=True)
js.write_text("// Generated by tools/motion/vo_edit.py: word times on the edited voiceover.\nwindow.WORDS = "
              + json.dumps(new, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

print(f"source {len(x) / sr:.2f} s -> spliced {len(out) / sr:.2f} s -> tempo {a.tempo}: {dur:.2f} s")
for d in dropped: print("dropped:", d)
print("pauses before the cut (sentence, s):", gaps)
for s in sorted({w["s"] for w in new}):
    ws = [w for w in new if w["s"] == s]
    print(f"{s:>3} {ws[0]['t0']:6.2f}-{ws[-1]['t1']:6.2f}  {' '.join(w['w'] for w in ws)[:72]}")
