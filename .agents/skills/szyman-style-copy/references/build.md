# Rebuilding the style as a HyperFrames film

There is no example project to copy: build the skeleton below for each reel, with its own layout and timing code.
The film follows the root `CLAUDE.md`
and the `/hyperframes` contract; load `gsap-core` and `gsap-timeline` before the first line of animation.

## Contents
1. Project layout
2. The film contract
3. Data flow: scripts write, the film reads
4. The user's material: photos, clips, placeholders, renames
5. Text variants and languages
6. Sound
7. Layout rules
8. Sheets and render

## 1. Project layout

```
reels/<slug>/
  README.md               breakdown, our version, how to add material, scripts, status (readme-template.md)
  src/reel.mp4            the reference (gitignored)
  analiza/                measure output: JSON tracked, pictures gitignored
  data/timeline.json      cut/move timing, the single source of time
  scripts/01_timeline.py  measure JSON -> data/timeline.json + hf/assets/data/timeline.js
  scripts/02_photos.py    my_photos/ -> hf/assets/photos/NN.jpg + hf/assets/data/photos.js
  scripts/04_render.py    variants -> hf/assets/data/variant.js, then the board or the render
  hf/                     the HyperFrames project: index.html, hyperframes.json, package.json (pinned CLI)
  hf/assets/              data/*.js (generated), fonts/ (OFL + licence), photos/ (gitignored), lib/ (gitignored)
  my_photos/              the user's files (gitignored)
  out/                    renders (gitignored)
  work/                   boards, diffs, scratch (gitignored)
```

Start the project with `npx --yes hyperframes@0.10.46 init hf --example blank --resolution portrait --skip-skills
--non-interactive` inside `reels/<slug>/`. Then replace init's CDN GSAP tag with `<script src="assets/lib/gsap.min.js">`
(the render serves only the project's files; `04_render.py` copies GSAP from `tools/lib/`). Add a row to the table
in `reels/CLAUDE.md`. The `.gitignore` already covers `src/`, `analiza/*.png|jpg`, `my_photos/`, `hf/assets/photos/`,
`hf/assets/lib/`, `work/` and `out/`.

## 2. The film contract

- The root `#root` takes the reference's canvas from `measure probe`: `data-width`, `data-height`, `data-fps` and
  `data-duration` (picture frames ÷ fps; `04_render.py` writes it from `data/timeline.json`).
- One paused GSAP timeline, registered as `window.__timelines['main']` at the end of a synchronous build (an async
  build trips `gsap_timeline_registered_before_async_build`). HyperFrames waits for fonts and images itself.
- No transitions, timers or `Math.random`; seeded layout with mulberry32.
- Everything the film loads lives under `hf/assets/`. Asset paths are `assets/...`, without a leading `/`.

A cut-based style reduces to
`tl.set(slot, { display: 'block' }, appear / fps); tl.set(slot, { display: 'none' }, exit / fps)` per slot, plus
`tl.set({}, {}, dur)` so the timeline runs to the end. Moves use the eases `measure curve` named. Write times as
frame ÷ fps (frame 83 at 30 fps is 2.766666…; a rounded 2.767 lands a frame late).

After every change: `npx hyperframes check reels/<slug>/hf --json`, and fix every error. Keep what the reference
itself does (its tight margins, tiny text) even when `check` warns about it.

## 3. Data flow: scripts write, the film reads

- `01_timeline.py`: `analiza/events.json` (and `cuts.json`) → `data/timeline.json` and `hf/assets/data/timeline.js`.
- `02_photos.py`: `my_photos/` → `hf/assets/photos/NN.jpg` and `hf/assets/data/photos.js` (aspect of each slot).
- `04_render.py`: writes `hf/assets/data/variant.js` (text lines, font settings, seed) for each language, copies
  GSAP in, syncs `data-duration`, then runs the board (`--sheet`) or `npx hyperframes render`.

Any measured number lives in exactly one place. The film reads it and never hard-codes a second copy.

## 4. The user's material: photos, clips, placeholders, renames

The pattern from `02_photos.py`, which the user asked for: "przygotuj placeholdery od 1 do 35, wstawię je później,
a ty zmienisz ich nazwy":
- `my_photos/` takes any file names. Natural sort of the names gives the slot order. Files already named `NN.jpg`
  keep their slot, so photos can be added in batches.
- Rename in place to `01.jpg … NN.jpg`. Convert non-JPEG files, and move the originals to `my_photos/_oryginaly/`.
  Write a log `zmiana_nazw.json` (new → old) **after every file**, so a crash leaves a complete record. Support `--dry`.
- Apply EXIF rotation (`ImageOps.exif_transpose`) and resize the copies (longest side 1000–1200 px).
- **Placeholders** for empty slots: muted photo-like colours with a soft light falloff, a big slot number, and
  aspect ratios that mix like the reference's. They must never show the reference's frames.
- More files than slots: list the extras and leave them untouched.
- Tell the user which slot matters most (in a photo dump the last slot stays on screen longest).

**Clips** instead of photos: each is a timed `<video class="clip" muted data-start data-duration
data-media-start>` in the HTML (`muted` unless its own sound is wanted: then `data-has-audio="true"`). Never seek,
play or pause it from code. Grades and blur go through `npx hyperframes media-treatment`, not CSS filters.

Test the import with odd names (spaces, Polish letters, PNG, EXIF-rotated, a `.txt`, more files than slots, a second
run), then delete the test files and restore the placeholders.

## 5. Text variants and languages

Keep every variant in `04_render.py` (`VARIANTS = {'en': [(text, top), …], 'pl': …}`). Shared font settings go in
one dict. One run renders all variants to `out/<slug>_<v>.mp4`. For a different line count, keep the measured
spacing rhythm, not even spacing. A long word gets squeezed further so it stays inside x 130–950. Check this on the
board for the longest word of every variant.

## 6. Sound

- Silent (the user adds a song in the app): no `<audio>` at all.
- The user's track: `hf/assets/audio/<file>` (gitignored) as `<audio id="music" class="clip" src="assets/audio/…"
  data-start="0" data-duration="…">`. Put the cuts on its beats when the reference's cuts sit on its song's hits:
  `npx hyperframes beats reels/<slug>/hf` writes the beat grid.
- Synthesized: see root `CLAUDE.md` ("Sound"), mixed to −14 LUFS measured on the delivered file.

## 7. Layout rules

- 130 px side margin: everything stays inside x 130–950, even when the reference goes wider. Fix the width per slot,
  so photos dropped in later can't break the margin. Only the height follows the photo's aspect, clamped (0.7–1.5)
  and cropped with `object-fit: cover`.
- Seeded randomness only (fixed seed in the variant). The same photos give the same film on every render.
- Use the reference's layering. In a photo dump the text usually stays above all photos (`z-index` on the word layer).

## 8. Sheets and render

```
python reels/<slug>/scripts/04_render.py --sheet      # work/snaps/sheet_<v>.png (4/s) and strip_<v>.png (first second, every frame)
python reels/<slug>/scripts/04_render.py              # out/<slug>_<v>.mp4 through npx hyperframes render
```

The board: `npx hyperframes snapshot hf --at … --no-end -o <dir>` then `python tools/sheet.py <dir> <out.png>`
(HyperFrames splits its own sheet into pages of 9). The render: `--quality delivery --crf 16 --fps <reference fps>`,
H.264 yuv420p at the reference's size. `npx hyperframes preview reels/<slug>/hf` opens the film in the browser.
