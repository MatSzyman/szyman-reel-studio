# tools/motion: voice and sound

Helpers that came out of the motion-graphics reels. New films are built and rendered in HyperFrames (see
`reels/CLAUDE.md`); these tools do the voice edit and the synthesized mix for them. Films render with
`npx hyperframes render`, boards come from `npx hyperframes snapshot` joined by `tools/sheet.py`. Check the 130 px margin on a board with the guide lines drawn in.

| file | what it does |
|---|---|
| `vo_edit.py` | Edits the voice: tightens pauses to 0.2 s, drops word ranges (`--drop S:FROM:TO`) and speeds up with `atempo`. Writes `audio/vo_edit.wav`, `work/words_edit.json` and `hf/assets/data/words.js` |
| `sfx_kit.py` | Synthesized effects (paper, ink, wood, stamps, Morse, flaps, crowd, glass bells, sweeps, keyboard ticks…), a drone or a pad (`--bed pad`) and the voice through a compressor. Mixed to −14 LUFS and −1 dBTP, measured on the delivered stereo file. `--list` shows the types |

## Voice and mix (from the repo root)

```
python tools/audio/align_words.py reels/<slug>/voice_over.mp3 reels/<slug>/data/lines.json reels/<slug>/work/words.json
python tools/motion/vo_edit.py --reel reels/<slug> --tempo 1.06 [--drop "13:^:liczy"]
python tools/motion/sfx_kit.py --reel reels/<slug> [--bed pad] [--trim sweep=0.6]
```

`sfx_kit.py` reads the sound events from `reels/<slug>/data/sfx.json` (one `{t, type, params}` per event) and writes
`audio/mix.wav` plus stems, with a copy in `hf/assets/audio/mix.wav` for the film's `<audio>`.

**Changing only the sound:** run `sfx_kit.py` again and mux the new mix onto the existing picture:
`ffmpeg -i out/<slug>.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest out/<slug>_v2.mp4`.
The picture does not need a new render.
