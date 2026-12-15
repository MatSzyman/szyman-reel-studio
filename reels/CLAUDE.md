# Reels: rules and notes

Rules for every render in this folder. They add to the root `CLAUDE.md`.

1. **130 px side margin** (details below). Check it on a board cropped by 90 px on each side before the full render.
2. **A note "for the future" is not an order for a new render.** Write it down here and apply it to the next reel.
   Do not re-render a finished film unless asked.
3. **Build and render new and reworked reels in HyperFrames, always** (the `/hyperframes` skill, project in the reel's
   folder). The recipe and commands are in "HyperFrames" below. Where the style has depth, use real 3D and effects,
   not flat cards.
4. **One board instead of a critic loop.** Build the whole film, show one board of key moments (about one frame per
   scene plus a few from transitions), wait for approval, do one full render. No 1–10 scores, no advisor, no repeated
   checks. After the render give the path and the length; run verification or Whisper only when asked.
5. **Output goes to the reel's own `out/` folder** (finished films, single parts and joined sequences).

One folder per reel, each with its own data, scripts and README:

| folder | what it is |
|---|---|
| _(none yet)_ | |

## The side margin

**No graphic may sit closer than 130 px to the left or right edge of the 1080×1920 frame.** The safe band is x 130 to 950.

Where it comes from: in a published reel a label started 20 px from the edge and was cut in half on a phone. The label
was 137 px wide, so the phone crops about 90 px on each side. 130 px is that value with a safety margin. It is one
observation on one phone, not a measurement across devices.

It applies to everything added in the edit: cards, labels, titles, captions. Faces and hands in footage are also best
kept inside the band. Only objects in camera motion may cross it briefly.

## HyperFrames

The default path for every new and reworked reel.

1. **Project layout.** `npx --yes hyperframes@0.10.46 init hf --example blank --resolution portrait --skip-skills
   --non-interactive` in the reel's folder. Init loads GSAP from a CDN: replace that tag with
   `<script src="assets/lib/gsap.min.js">` and copy the file from `tools/lib/`. One scene per file in `compositions/`; the root `index.html` only holds the scene hosts and
   the audio. Finished data from earlier stages (voice, word timings, mix) stays; times are taken from the recorded words.
2. **Real 3D:** one Three.js world for the whole film (`compositions/world.html`): glass with transmission, a dark
   studio as the environment map (a few light strips, not `RoomEnvironment`: its bright panels washed flat cards
   white), fresnel rims, bloom, a grid floor, stars at several depths, a drifting camera (parallax), motion blur from
   sub-frames (8–28 renders across a 180° shutter; at 8 you see steps). Draw from the GSAP tween's `clock`, with state
   computed from time t only (own keyframe paths, not tweens on objects, because of GSAP's child render order).
   Titles, chips, the progress bar and captions are HTML above the scene.
3. **Render traps** (the snapshot worked, the render was empty): libraries only in `assets/` (`assets/lib/gsap.min.js`,
   `assets/lib/three/`), no `url(...)` inside JS strings (the render compiler rewrites it), and
   `renderer.autoClear = false` when accumulating sub-frames. After the render pull out one frame: 1.3 MB for 42 s
   meant an empty film.
4. **Calm labels inside the 3D scene:** label colour about 0.75, a small halo at most (at full brightness they glowed
   too much).
5. **A progress bar that tells viewers where they are:** empty outlines ahead, the current segment twice as wide and
   filling during the scene with a "NN · NAME" label, finished segments at half colour.
6. **Render** from the `hf/` folder:
   `npx hyperframes render --browser-gpu --quality delivery --crf 16 -w 4 -o ../out/<name>.mp4`
   (RTX 3090: 42 s of film in about 1.3 min).
7. **60 fps in HEVC** (a smaller file than 30 fps H.264): `data-fps="60"` on the root, shutter `0.5 / FPS`, grain
   changing 30 times per second. Master with `--crf 8 -f 60`, then from `hf/`:
   `ffmpeg -i master.mp4 -c:v libx265 -preset slow -crf 18 -pix_fmt yuv420p10le -profile:v main10 -tag:v hvc1 -c:a copy -movflags +faststart ../out/<name>-60fps.mp4`.
   The "8 klocków" reel: 24.5 MB instead of 62.4 MB, VMAF 97 against the master (visually lossless, not mathematically).

## Explainers in motion graphics only

Build and check them as in "HyperFrames" above. Rules that worked (from the Independence Day reel, 98 s):

1. **Recommendations first, then the build.** Length priced in seconds, a monotony test measured on the recorded
   timings (the longest unbroken stretch on one picture), an act plan "one world, N objects", facts checked at the
   source. Build only after approval.
2. **Times from the recorded words** (`tools/motion/vo_edit.py`, then anchors like `F.w(sentence, "word")`). Changing
   a sentence means a new voice edit, and the film recalculates itself.
3. **Every prop has an entrance and an exit.** Entrances are physical, not crossfades.
4. **Sound:**
   - speed up with `atempo`; rubberband made the voice sound "behind a curtain";
   - gentle voice compression before the limiter;
   - −14 LUFS measured on the stereo file;
   - a sound-only fix is a new audio track muxed onto the existing picture, no picture render.
5. **Report:** the file and its length, deviations from what was promised, what nobody has listened to.
6. **Contested numbers** (crowd counts and the like) always go to the author before they go on screen.

## Copying the style of someone else's reel

Measuring and comparing go through the HyperFrames CLI (`npx hyperframes measure`,
`npx hyperframes diff`). The skill `szyman-style-copy` describes the method and `PROMPT_style_copy.md` has prompts to
paste. Rules that worked:

1. **Copy the form; the content is yours.** The original's frames and audio are for measurement only (`src/`,
   `analiza/*.png` are gitignored). They never go into placeholders or onto a page. Credit the original creator and the
   music in the README.
2. **Numbers first, code second.** Timings come from a script reading `measure events` / `measure cuts`
   (`data/timeline.json`), never typed by hand. If you parse raw ffmpeg output, read numbers with `[-0-9.eE+]+`:
   reading `1.4e-05` as 1.4 once moved about 11 cuts.
3. **Do not "improve" anything.** Every deviation from the original (130 px margin, no sound, typeface differences in px)
   is listed in the README and in the report.
4. **Photos go through a script.** Numbered placeholders, any file names in `my_photos/` mapped to slots, a rename log
   written after each file. The last slot stays on screen the longest, so it gets the best shot.
5. **Compare with the original before the report.** `npx hyperframes diff src/reel.mp4 hf --range 0,<duration>` lists the original's cuts
   the copy misses and its extra ones, without a render. Its SSIM is low by design (other photos); judge cuts and
   duration. PSNR only between two renders of the same photos.
6. **Sound: ask.** In the first style copy (a 35-photo dump) the "ticks" turned out to be hits in the music itself,
   so the film went out silent.
