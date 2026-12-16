# README template for reels/<slug>/

Write it in English, in plain sentences with numbers.

```markdown
# <slug>

A style copy of the reel <link> (<creator>, <who they are>, <about N likes>, <date>).
Music in the original: <artist – title>.

## Files

| path | contents |
|---|---|
| `src/reel.mp4` | the original, <s> s, <w×h>, <fps> fps (not in the repo) |
| `analiza/events.json`, `cuts.json` | `npx hyperframes measure events --map` and `measure cuts`: the source of the timings below |
| `analiza/sheet/`, `strips/`, `key/` | overview sheets, strips around events, full frames (pictures not in the repo) |
| `hf/` | the HyperFrames project (`npx hyperframes preview reels/<slug>/hf`) |

## Style breakdown

- **Background:** <hex colour>, <what it does not have: gradient, frames>.
- **Title / graphics:** <text, position in px, typeface, letter height, colour, layer (above/below)>.
- **Elements:** <how many, sizes in px, how they fill the frame, what they do not have: frames, shadows, rotation>.
- **Rhythm** (`measure events`): <phases with times>.
- **Motion:** <cuts / moves with times and the ease `measure curve` named>.
- **Sound:** <what you hear, whether the cuts sit on the hits (`npx hyperframes audio --only onsets,beats`)>.

## Our version

- <typeface and settings, match in px against the original, what differs>.
- <timing: where it comes from, how many events, how the invisible ones are spread>.
- <130 px margin: where the original breaks it and how much narrower ours is>.
- <sound: the author's decision, with the date>.

## Your photos

1. <where to put them, which formats, slot order, which slot matters most>.
2. From the repo root:

    python -I reels/<slug>/scripts/02_photos.py
    python reels/<slug>/scripts/04_render.py --sheet
    python reels/<slug>/scripts/04_render.py

## Scripts

| script | what it does |
|---|---|
| `01_timeline.py` | ... |

## Status (<date>)

<what is rendered, the `npx hyperframes diff` result (cuts within 1 frame, duration), what was not checked>.
```
