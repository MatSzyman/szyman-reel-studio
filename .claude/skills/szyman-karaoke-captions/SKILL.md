---
name: szyman-karaoke-captions
description: >-
  Burn TikTok/Reels-style word-by-word captions onto a vertical video: bold uppercase phrases of 1-3 words that pop in,
  each word lighting up in an accent colour exactly when it is spoken (fill or active-word mode), optional emoji,
  rendered deterministically from code with tools/captions and checked on a contact sheet before the full render. Use
  whenever the user wants napisy/captions/subtitles on a reel or short, "napisy jak w tym filmie", karaoke words that
  follow the voiceover, or the caption look of a reference video copied; also when only the timing or style of
  existing captions needs fixing.
---

# Karaoke captions

Word-timed captions burned into the picture, rendered by HyperFrames. The look is
`tools/captions/captions.html`: a HyperFrames composition template, the video underneath and one timed group per
caption chunk, animated by one paused GSAP timeline (no CSS transitions or timers, per the studio rules in CLAUDE.md).
`tools/captions/render.mjs` fills it into a project in `temp/captions/<video name>/` and snapshots or renders it with
`npx hyperframes`. Run everything from the repo root and reply in the user's language.

## 1. The words

Get the text right first, because the aligner trusts it word for word.

```sh
python tools/audio/transcribe.py <video-or-audio> temp/<x>_whisper.json --lang en
```

Correct the transcript by what is actually said: Whisper drops fillers and repeats. Then write
`reels/<slug>/data/lines.json`:

```json
{"spoken": {"it": "ai ti", "javascript": "java script"},
 "lines": [{"spk": "J", "text": "So, what was your job?"}, {"spk": "H", "text": "Um, I'm a senior JavaScript software engineer."}]}
```

`spoken` maps words the aligner would misread, such as acronyms, numbers or brand names, to plain letters. Keep a
filler ("um") only if you can hear it.

## 2. The timing

```sh
python tools/audio/align_words.py <video-or-audio> reels/<slug>/data/lines.json temp/<x>_words.json --bursts
```

- **Real voices** score 0.5-0.99. Trust those times.
- **Synthetic or voice-changed speech** (ElevenLabs) scores 0.01-0.35, and onsets can be 0.5 s off. For every `LOW`
  word, move `t0` to the start of the speech burst that holds its first syllable (the `--bursts` list). Use Whisper's
  `t0` as a tie-breaker, never its `t1`. Only the onset matters visually, since that is when the word lights up.

## 3. The chunks

```sh
python tools/captions/chunk.py temp/<x>_words.json reels/<slug>/data/captions.json --emoji home=🏠,money=💰
```

The tool breaks at speaker changes, sentence ends and pauses; after that, commas; then it splits each run evenly
(at most 3 words / 18 chars). Read the printed list and fix it by meaning: join a 1-word chunk spoken in one breath with
its neighbour, keep a question together. Use 1-2 emoji per reel at most, on the words that carry the story.

Style options (also editable in the JSON):
- `--mode fill`: spoken words stay lit. This is the default and was chosen for the street reel.
- `--mode active`: only the current word is lit, the classic TikTok look.
- `--top 1270 --size 80`: px on the 1080x1920 frame. Keep the block under the face and above the bottom ~20%, which
  Reels/TikTok cover with their UI.
- `--accent "#11F431"`: to match a reference video, sample its caption colour from a frame:

```python
import numpy as np; from PIL import Image
px = np.asarray(Image.open('frame.png').convert('RGB')).reshape(-1, 3).astype(int)
g = px[(px[:, 1] > 180) & (px[:, 0] < 120) & (px[:, 2] < 120)]   # adjust the mask to the colour family
print('#%02X%02X%02X' % tuple(np.median(g, 0).astype(int)))
```

## 4. Look before rendering (one board, root CLAUDE.md)

```sh
node tools/captions/render.mjs --video <in.mp4> --words reels/<slug>/data/captions.json --sheet temp/<x>_sheet.png
T=$(python -c "print(','.join(f'{2.10 + i/30:.3f}' for i in range(18)))")   # one chunk entrance, frame by frame
node tools/captions/render.mjs --video <in.mp4> --words reels/<slug>/data/captions.json --at "$T" --sheet temp/<x>_motion.png
```

Open both sheets once and fix what is plainly broken, then show them to the user and wait for approval before the
full render. Typical problems these sheets catch: word gaps too tight ("THATWAS") and a word pop so big that it
overlaps long words.

## 5. Render and verify

```sh
node tools/captions/render.mjs --video <in.mp4> --words reels/<slug>/data/captions.json --out temp/<x>_napisy.mp4
```

The output is 1080x1920 H.264 yuv420p, CRF 16, with the source audio copied; 22 s renders in under a minute. Pull 4-6
crops of the caption area from the finished MP4 at word moments, to confirm the captions are burned in and line up:

```sh
ffmpeg -ss 9.3 -i temp/<x>_napisy.mp4 -frames:v 1 -vf "crop=1080:720:0:1050,scale=360:-2" temp/<x>_check_9.3.png
```

Report the file, the style choices, and every word whose timing or presence you are unsure of (fillers, very quiet
words), so the user can check those spots.

## Changing the look

The constants live in `captions.html`: font (Montserrat Black, OFL, in `tools/captions/fonts/`), stroke, shadow,
the pop-in (160 ms, `back.out(1.6)`), the word pop (7%, 220 ms) and the exit before pauses (120 ms); the chunk timing
(show 40 ms before the first word, hold 0.6 s after the last) is in `render.mjs`. Keep every change on the GSAP
timeline, then re-sheet. To watch the result in a browser: `npx hyperframes preview temp/captions/<video name>`.
Emoji use Noto Color Emoji, which HyperFrames supplies, so they look the same on every machine.
