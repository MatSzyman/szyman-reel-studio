# Checking the copy before anyone sees it

A style copy is judged against the reference, so every check compares the two. Your own taste comes second. All of
it runs on the HyperFrames CLI (`npx --yes hyperframes@0.10.46`).

## 1. Against the reference, before any render

```
npx hyperframes diff reels/<slug>/src/reel.mp4 reels/<slug>/hf --range 0,<duration> --json --out reels/<slug>/work/diff
```

Given the project folder, `diff` captures the film at the reference's frame times without rendering. It needs
`--range` (every frame of a span) or `--at` (chosen moments), and it takes about 15 s per second of film. Read:
- **cuts**: the reference's cuts that the copy misses, and the copy's extra ones. Every reference cut should have a
  copy cut within 1 frame. Explain every miss by looking at the frames (`measure frames --range` on the reference,
  `snapshot --at` on the copy); don't assume. In the first copy, 10 of 11 misses were exits spread on purpose (25 visible
  exits, 35 photos), and one was a real bug (photo 1 on frame 0 instead of frame 3). A miss you can't explain is a bug:
  check the timeline script's assumptions first;
- **SSIM and the worst moments**: low by design, because the photos are the user's. Use the worst-moment sheet to see
  layout and phase, not to chase the score;
- **text**: `--at <t> --drawn x,y,w,h` scores the title's box by itself, with its offset and ink ratio.

`measure curve … --compare` checks a move's ease and duration against the reference; `measure look … --compare`
checks the grade.

## 2. One board (root CLAUDE.md)

`04_render.py --sheet` (or `snapshot` + `tools/sheet.py`). Look once and fix what is plainly broken:
- readability at phone size (text over busy or same-coloured photos);
- cuts land on frames, nothing flickers for a single frame unless the reference does;
- material order: neighbouring colours and subjects;
- faithfulness to the measured style, and the 130 px margin.

Then show the board and the diff numbers to the user and stop. No scoring loop. With placeholders, judge layout and
timing only, and say that photo order and readability wait for the real photos.

## 3. After the one full render

- `npx hyperframes diff reels/<slug>/src/reel.mp4 reels/<slug>/out/<slug>.mp4`: the cuts and duration again, now on
  the delivered file (duration is compared only here, not on the project folder).
- Frame count and size: `ffprobe -count_frames` gives the expected count (the first copy: 276, 1080×1920, 30 fps).
- Pull one frame out of the file and look at it (an empty or broken render shows at once).
- Audio: a silent film has no `<audio>`; otherwise −14 LUFS measured on the delivered file.
- Every variant rendered, with the longest word inside the margin.

## 4. Report (in the user's language)

- Paths of the renders, length, frame count.
- What matches, with numbers: cuts within 1 frame, text in px, colours.
- What differs and why: margin, sound, font width, frame 0, exits spread over visible events.
- What wasn't checked: real photos, other devices, sound.
- Next steps: the exact commands for their material (`02_photos.py`, `04_render.py --sheet`, `04_render.py`).
