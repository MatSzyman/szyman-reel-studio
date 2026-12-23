# Motion studio rules

The studio's `szyman-*` and `brand-dna` skills live in `.agents/skills/`. Edit those originals. Claude Code uses local
copies in `.claude/skills/` after `npm run setup`. If a copy is missing or outdated, read the original.

Use `brand-dna` to learn a personal brand from several reels, update it or reuse it on request.
Both agents share the local profiles in `.agents/skills/brand-dna/profiles/`. Analysis alone ends with
the profile. For a new reel using a profile, read it before planning and follow the render contract below.

Write and edit reel scripts directly, without writing or rewriting skills. When revising a draft, preserve
the author's voice and limit changes to what they asked for.

## HyperFrames Studio preview
When you start building or revising a reel in HyperFrames, tell the user they can follow progress in the
HyperFrames Studio browser editor, scrub the timeline and select elements in the Design tab.
As soon as the project can open, reuse its running preview or run `npx hyperframes preview hf` from
`reels/<slug>/`. Verify the URL and immediately share a clickable project link with the actual port,
before showing the board.

For new projects, copy `tools/lib/preview-storage.js` into `hf/assets/lib/` and load it with
`<script src="assets/lib/preview-storage.js"></script>` before GSAP in the root HTML.
It keeps storage in memory if the isolated Studio frame blocks access. Keep the iframe sandbox intact.

## Render contract
- **Build and render every new or reworked film in HyperFrames.** Start with the `/hyperframes` skill and put the
  project in the film's own folder (`reels/<slug>/hf/`); render with `npx hyperframes render`. HyperFrames is the only
  renderer (the tools in `tools/captions/` render through it too). Snapshots come from `npx hyperframes snapshot`; `tools/sheet.py` joins them into one board.
- **HyperFrames makes the reel, GSAP makes the motion.** HyperFrames owns the project, scenes, audio, captions and
  render. Every animation is written in GSAP: before the first line of animation code, load the `gsap-core` and
  `gsap-timeline` skills (plus `gsap-plugins` for SplitText, MotionPath, CustomEase and the like, `gsap-utils` for
  mapRange, interpolate, wrap). The GSAP skills are written for websites: skip their scroll, React and matchMedia
  parts, and never use `gsap.utils.random` (unseeded).
- Every film is a pure function of time: one paused GSAP timeline per composition, which HyperFrames seeks. Three.js
  and canvas layers draw frame t from that timeline's time; hand-written per-frame math only there.
- No CSS transitions, no setTimeout, no requestAnimationFrame as a clock, no state carried between frames.
  Seeded noise only (mulberry32), never Math.random.
- Where the style calls for depth, use real 3D (Three.js inside the composition: perspective camera with parallax,
  glass, reflections, bloom, motion blur), not flat cards.
- Delivery: H.264 yuv420p, CRF 16, 30 fps. For 60 fps, deliver HEVC 10-bit from a near-lossless master (recipe in
  `reels/CLAUDE.md`, "HyperFrames"): it comes out smaller than the 30 fps H.264 file.
- HyperFrames render traps: vendored libraries live in `assets/` (other folders are not served in render), and no
  `url(...)` inside JavaScript strings (the render compiler rewrites it). After a render, grab one frame of the file.

## Look
- Banned defaults: centered title on gradient, everything fading in,
  corner labels and frame borders, glow on UI chrome, generic particle bursts.
- One display face, one UI face. One accent color unless the brief says otherwise.
- Every 2 to 4 seconds something new must happen on screen.
- Text inside glowing 3D scenes stays calm: labels under the bloom threshold, small halo at most.

## Sound
- Score and SFX are synthesized in code unless a track is supplied.
- Place hits on the measured beat grid (beats.json). Loudness -14 LUFS.
- Measure loudness on the file as delivered: a mono mix on two channels reads 3 dB louder than the mono file.
- Speed up a voice with ffmpeg `atempo`, not rubberband with smooth transients (it dulled the voice). Check that
  effects do not mask speech: run Whisper on the final audio when I ask for a check.

## One board before the render
1. Build the whole film, with the effort on the look.
2. Make ONE board of key moments: the strongest frame of each scene plus about 3 from transitions, scale 0.3.
   Look at it once yourself, fix what is plainly broken, then show it to me and stop.
3. After my approval: one full render. Report the path and the length.
4. No 1-10 scoring loops, no advisor, no repeated checks, no verify.py or Whisper unless I ask: they cost a lot of
   tokens and did not find what I saw at once (8-blokow v1).
