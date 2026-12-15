# Claude motion studio

Code-driven vertical films (9:16, 1080×1920) made with [Claude Code](https://claude.com/claude-code) and
[HyperFrames](https://hyperframes.heygen.com). Every film is a pure function of time: HTML, CSS and Three.js scenes
that a renderer seeks frame by frame and encodes to MP4. Voice timings, synthesized sound, captions and checks are
scripts, and Claude Code drives the whole pipeline through the rules in `CLAUDE.md` and the skills in `.claude/skills/`.

## Quick start with an agent

Paste this into [Claude Code](https://claude.com/claude-code) or [Codex](https://github.com/openai/codex), opened in
the folder where the repo should go. It clones the repo and runs the first-use setup with the repo's own commands.

```text
Clone https://github.com/MatSzyman/szyman-reel-studio and set it up for first use:
1. git clone https://github.com/MatSzyman/szyman-reel-studio.git, then work inside szyman-reel-studio/.
2. Check the prerequisites: git, Node 20+, ffmpeg and ffprobe on PATH, Python 3.12. Don't install system
   software yourself: if something is missing, give me the install command for my OS and wait.
3. Install the agent skills: `npm run setup` if you are Claude Code, `npm run setup:codex` if you are Codex.
4. Python: create .venv in the repo and install requirements.txt into it. Ask me before installing
   requirements-voice.txt (torch and faster-whisper, several GB, only needed for the voice tools).
5. Run `npx --yes hyperframes@0.10.46 browser ensure`, then `npx --yes hyperframes@0.10.46 doctor`.
6. Read README.md, CLAUDE.md and reels/CLAUDE.md. Report what is installed, what failed and which optional
   checks are missing. Don't start a film and don't commit anything.
7. Tell me to restart you inside szyman-reel-studio/, so its rules and skills load.
```

## What's inside

| path | contents |
|---|---|
| `CLAUDE.md` | studio rules Claude Code follows on every film: render contract, look, sound, one review board before the render |
| `AGENTS.md` | the same rules for Codex and other agents: where the skills are after `npm run setup:codex` |
| `reels/CLAUDE.md` | reel rules: the 130 px side margin, the HyperFrames recipe (3D world, render traps, 60 fps HEVC), explainers, style copies |
| `reels/PROMPT_style_copy.md` | prompts to paste for copying a reel's style, stage by stage |
| `.claude/skills/szyman-*` | Claude Code skills for this pipeline (table below) |
| `tools/audio/` | Whisper transcription, MMS word alignment, speaker labels, muting one speaker, merging a re-voiced take |
| `tools/captions/` | word-by-word karaoke captions burned onto any video (a generated HyperFrames project) |
| `tools/motion/` | voice edit, synthesized SFX and mix |
| `tools/sheet.py` | one contact sheet from `npx hyperframes snapshot` frames (the one review board) |
| `tools/lib/` | GSAP, copied into the projects the tools generate |
| `tools/download/` | reference downloaders (yt-dlp): Instagram video/audio, LinkedIn posts; everything lands in `temp/` |
| `tools/synth.py` | the small numpy synth the scores are built from |

### Skills

| skill | use it when you want to… |
|---|---|
| `szyman-reel-script` | write a Polish explainer reel script: concept and beats first, then a voiceover with sources and a TTS-ready text |
| `szyman-style-copy` | give it a reel (Instagram link or file) and your photos, clips and words: it measures the reel with `npx hyperframes measure` and renders your reel in that style |
| `szyman-karaoke-captions` | burn TikTok-style word-by-word captions onto a video |
| `szyman-speaker-split` | find who speaks when and keep or mute one speaker |
| `szyman-revoice-merge` | put a re-voiced take (e.g. ElevenLabs) back into the original dialogue |

The skills reply in the user's language and also trigger on Polish requests (the descriptions quote Polish phrases).

External skills are not copied into this repo (each stays under its own repository's licence). `npm run setup` runs
`tools/install-skills.mjs`, which installs the latest version of each into `.claude/skills/` (gitignored) and records
it in `skills-lock.json`. `npm run setup:codex` installs them into `.agents/skills/` for Codex and copies the
`szyman-*` skills next to them.

| source | skills |
|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes` (entry point for every film: it installs the workflow a film needs), `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `style-sampling`, `motion-doctrine`, `seam-craft`, `cut-the-curve`, `captions-overlay`, `oversized-cursor`, `changelog-video`, `agent-wrapped` |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-utils`, `gsap-performance`, `gsap-scrolltrigger`, `gsap-react`, `gsap-frameworks`: the GSAP API that HyperFrames timelines are written in |
| [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) | `higgsfield-generate`, `-soul-id`, `-video-explainer`, `-brandkit`, `-product-photoshoot`, `-marketplace-cards`, `-youtube-thumbnail`, `-websites`, `-faceless-video` |
| others | `skill-creator` (anthropics/skills), `find-skills` (vercel-labs/skills), `caveman` (juliusbrussee/caveman) |

## Setup

The prompt in "Quick start with an agent" does all of this. By hand:

- Node 20+ and ffmpeg (with ffprobe) on `PATH`
- `npm run setup` for Claude Code, `npm run setup:codex` for Codex (the external skills listed above)
- HyperFrames runs through `npx` (pinned to 0.10.46): `npx --yes hyperframes@0.10.46 browser ensure` fetches its
  Chrome, `npx --yes hyperframes@0.10.46 doctor` checks the rest
- Python 3.12: `pip install -r requirements.txt`; the voice tools (`tools/audio/`, several GB with torch) also need
  `pip install -r requirements-voice.txt`
- For `tools/download/`: Instagram needs a logged-in `cookies.txt` exported from your browser. Put it in
  `tools/download/` (gitignored) or pass `--cookies <path>`
- A GPU helps: HyperFrames renders with `--browser-gpu`

## Start a film

Open Claude Code in the repo root and describe the film. Claude starts from the `/hyperframes` skill, builds the
project in `reels/<slug>/hf/`, shows **one board of key moments** and waits for your approval before the full render
(see `CLAUDE.md`). To make your reel in the style of someone else's, paste its link and say "skopiuj styl": the
`szyman-style-copy` skill takes over.

```sh
python tools/download/download_video.py <instagram url>               # -> temp/<title> [<id>].mp4
python tools/download/download_audio.py <instagram url> --format m4a  # mp3 (default), m4a or wav
python tools/download/download_linkedin.py <linkedin post url>        # video + post text; image posts save the images
```

## Not in the repo

Media is never committed: voice recordings, generated audio (`*.wav`), renders (`out/`, except contact sheets),
the reference reels and frames of other creators (`src/`, `analiza/*.png`), your own photos (`my_photos/`) and the
libraries copied into each film (`hf/assets/lib/`, restored from `tools/lib/`). Your films go to `reels/<slug>/`.

## Licence

Code and docs: MIT (`LICENSE`). Fonts and libraries keep their own licences, listed in `LICENSE`.
