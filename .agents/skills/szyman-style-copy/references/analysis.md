# Measuring the reference

Goal: a breakdown in which every property of the look is a number the copy can be checked against. Do it before you
write any code. In the first style copy the guesses from watching ("about 140 px letters", "a photo every ~0.1 s") were close,
but the measured values made the text match to 2 px and the cuts match frame for frame.

All measuring goes through `npx --yes hyperframes@0.10.46 measure` (JSON on stdout, pictures in `-o <dir>`) and
`npx hyperframes audio`. They need ffmpeg on PATH, which HyperFrames uses underneath; no Python tool of ours is needed.
Send pictures to `reels/<slug>/analiza/` (gitignored), JSON next to them.

## Contents
1. Get the reference
2. Probe: the canvas
3. Events and cuts: the timeline
4. Look at the frames
5. Typography
6. Colour, layout, motion
7. Sound
8. What goes into the README

## 1. Get the reference

```
python tools/download/download_video.py <url>     # yt-dlp, best video + audio as MP4 into temp/
```

Instagram needs a logged-in `cookies.txt` (in `tools/download/` or `--cookies <path>`). Move the file to
`reels/<slug>/src/reel.mp4`. A file the user gives you goes to the same place.

## 2. Probe: the canvas

```
npx hyperframes measure probe reels/<slug>/src/reel.mp4
```

Gives size as displayed, fps (`fps_text` keeps NTSC fractions like `30000/1001`), duration in picture frames, sound
yes/no, VFR and HDR warnings. These become the root's `data-width`, `data-height`, `data-fps` and `data-duration`,
and `--fps` of the render. A VFR or odd-sized reference: read its `notes` before measuring anything else.

## 3. Events and cuts: the timeline

```
npx hyperframes measure events reels/<slug>/src/reel.mp4 --map -o reels/<slug>/analiza/events > reels/<slug>/analiza/events.json
npx hyperframes measure cuts reels/<slug>/src/reel.mp4 > reels/<slug>/analiza/cuts.json
```

- `events --map`: cuts, flashes, appears, disappears, changes and holds, on a 4×4 grid, with the sound's onsets and
  beats, grouped into windows worth looking at. This is the source of the timeline.
- `cuts`: hard cuts and the shots between them; whips, flashes and fast moves are listed apart as `not_cuts`.
- Small elements (a sticker, a small photo) may stay under the default threshold: lower `--thr`, or measure their
  region alone with `--roi x,y,w,h`. Compression noise stays far below a real change.

Decide early what kind of motion the reel has:
- **hard cuts only** (a photo dump): the events are the whole timeline;
- **moves** (slides, zooms, camera): changes spread over many frames; measure them with `curve` (section 6);
- **mixed**: split by phase.

Turn events into a timeline in a numbered script (`scripts/01_timeline.py`), never by hand: it reads the JSON and
writes `data/timeline.json` (the one source) and `hf/assets/data/timeline.js` from it. The pattern that worked:
- **appear** = every event before the phase split. Look at frame 0 of the reference: an element on frame 0 is
  there from the start, not a cut. If the event count doesn't equal the element count, stop and look at the frames
  around the extra or missing events. Don't trim the weakest by default (that once dropped a real cut);
- **exit**: count the visible exits. If there are fewer than elements (covered elements vanish unseen), spread the
  N exits over the measured events by index (`np.interp`), then force strictly increasing frames;
- times as frames; seconds = frame ÷ fps. Assert the counts and the order, and print the times, so a wrong parse
  fails loudly.

## 4. Look at the frames

```
npx hyperframes measure frames reels/<slug>/src/reel.mp4 --every 0.25 -o reels/<slug>/analiza/sheet     # overview sheets
npx hyperframes measure frames reels/<slug>/src/reel.mp4 --events -o reels/<slug>/analiza/strips        # around every event
npx hyperframes measure frames reels/<slug>/src/reel.mp4 --range 2.0,2.6 --width 0 -o reels/<slug>/analiza/move   # every frame of a move
npx hyperframes measure frames reels/<slug>/src/reel.mp4 --at 0.1,4.0,9.0 --width 0 -o reels/<slug>/analiza/key   # full frames
```

Describe the film in phases with times, e.g. "0.1–2.4 s: a new photo every 3 frames; 2.4–3.8 s: slowing to
0.15–0.25 s; 4.1–8.1 s: photos leave in arrival order; 8.1–9.17 s: text alone". Pick key frames: one with the
content alone (first moments), one at the peak (fullest frame), one where the graphic stands alone (often the end).
Sheets a quarter second apart miss 1–3-frame timing: read the strips wherever something enters, leaves or changes.

## 5. Typography

```
npx hyperframes measure ink reels/<slug>/src/reel.mp4 --at <t> --roi x,y,w,h
```

On a frame where the text stands alone: the ink's bounds, cap height and the lines, in the video's pixels. Note the
letter shape too: grotesk or serif, condensed or wide, stem thickness relative to cap height.

Fit a free font (fontsource/OFL; copy the woff2 into `hf/assets/fonts/` with its licence): render candidates
(`npx hyperframes snapshot reels/<slug>/hf --at <t>`) and compare with `npx hyperframes diff src/reel.mp4 hf --at <t>
--drawn x,y,w,h`, which scores the text box by itself and reports offset and ink (under 1 = lighter, thinner or
smaller). In the first copy, Anton was tried and Inter Black won: 186 px, `scaleX(0.37)`, tracking +10, stroke 2, stems
thickened by 4 pairs of same-colour `text-shadow` at ±2.5·k px. It matched to 2 px in height and line position.

Uneven line spacing is part of the style. Keep the measured tops, and for other line counts keep the same rhythm
(the first copy: a short gap after line 1, the longest in the middle).

## 6. Colour, layout, motion

- **Colours:** `measure look --at <t> --grid 8x6` gives the mean colour of each cell; read exact values on a flat area
  (background, the middle of a thick stem) from a full frame (`frames --at … --width 0`) with Pillow `getpixel`.
  `measure look` over a window gives brightness, contrast, saturation and warmth, the grade to match.
- **Layout:** the content's bounding box at the fullest frame, element sizes (min/max), how elements fill the area
  (the first copy: an oval stack, top to bottom in arrival order, alternating left/right). Note where the reference breaks
  our 130 px side margin; the copy keeps the margin anyway.
- **Motion:** `measure curve --start a --end b --roi x,y,w,h` gives each move's start, duration, overshoot and the
  closest GSAP ease. The same command with `--compare <render>` checks the copy later.
- **Layering:** what's on top, all the time. In the first copy the text sat above every photo.
- **Absences matter:** no borders, shadows, rotation, fades or camera. Write them down, so nobody "improves" the copy.

## 7. Sound

```
npx hyperframes audio reels/<slug>/src/reel.mp4 --only onsets,beats,bpm
```

Compare the onsets and beats with the cut times. Cuts on the hits mean the song carries the rhythm: tell the user,
so they pick a track with the same kind of hits. Separate effects show up as short broadband onsets that don't
follow the beat. Ask the user before you build any sound. The reference's song never goes into the file.

## 8. What goes into the README

A "Style breakdown" section with Background / Text / Elements / Rhythm / Motion / Sound, each with numbers and times.
Then "Our version", which lists every place where the copy deliberately differs (margin, sound, font differences in
px). See `readme-template.md`.
