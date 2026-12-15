<p align="center">
  <img src="brand/logo/logo.svg" width="140" alt="Szyman Reels Studio logo">
</p>

<h1 align="center">Szyman Reels Studio</h1>

<p align="center">
  <b>Code-driven vertical films, directed by an agent.</b><br>
  9:16 reels built from HTML, GSAP and Three.js, rendered frame by frame with HyperFrames.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-E1306C?style=flat-square" alt="MIT licence"></a>
  <a href="https://hyperframes.heygen.com"><img src="https://img.shields.io/badge/HyperFrames-0.10.46-F56040?style=flat-square" alt="HyperFrames 0.10.46"></a>
  <img src="https://img.shields.io/badge/node-20%2B-FCAF45?style=flat-square" alt="Node 20+">
  <img src="https://img.shields.io/badge/python-3.12-C13584?style=flat-square" alt="Python 3.12">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Claude_Code-ready-5851DB?style=flat-square" alt="Claude Code ready"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-a-film-is-made">How a film is made</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#tools">Tools</a> ·
  <a href="#manual-setup">Manual setup</a> ·
  <a href="#licence">Licence</a>
</p>

---

Every film here is a **pure function of time**: HTML, CSS and Three.js scenes that a renderer seeks frame by frame and
encodes to MP4. Voice timings, synthesized sound, captions and checks are scripts. [Claude Code](https://claude.com/claude-code)
drives the whole pipeline through the rules in [`CLAUDE.md`](CLAUDE.md) and the skills in `.claude/skills/`.

| | |
|---|---|
| **Format** | 1080×1920, 30 fps H.264 (CRF 16), or 60 fps HEVC 10-bit |
| **Motion** | one paused GSAP timeline per scene, seeded noise only, real 3D where the style has depth |
| **Sound** | score and SFX synthesized in code, hits on the measured beat grid, −14 LUFS |
| **Review** | one board of key moments before every render, no endless critic loops |

## Quick start

Open [Claude Code](https://claude.com/claude-code) or [Codex](https://github.com/openai/codex) in the folder where the
repo should go and paste the prompt below. It clones the repo and runs the first-use setup with the repo's own commands.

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

> [!IMPORTANT]
> Restart the agent inside `szyman-reel-studio/` once setup is done. The studio rules and skills only load from there.

## How a film is made

```mermaid
flowchart LR
    A[Brief or<br>reference reel] --> B[Script<br>and voice]
    B --> C["HyperFrames project<br>reels/slug/hf/"]
    C --> D[One board of<br>key moments]
    D -->|your approval| E[One full render<br>MP4]
    D -.->|fixes| C
```

Open Claude Code in the repo root and describe the film. Claude starts from the `/hyperframes` skill, builds the
project in `reels/<slug>/hf/`, shows **one board of key moments** and waits for your approval before the full render.

**Render by hand**, from the film's `hf/` folder:

```sh
npx hyperframes render --browser-gpu --quality delivery --crf 16 -w 4 -o ../out/<name>.mp4
```

> [!TIP]
> For 60 fps, render a near-lossless master and encode it to HEVC 10-bit: it comes out smaller than the 30 fps
> H.264 file. The recipe is in [`reels/CLAUDE.md`](reels/CLAUDE.md), section "HyperFrames".

## Skills

The studio's own skills live in `.claude/skills/`. They reply in your language and also trigger on Polish requests.

| skill | use it when you want to… |
|---|---|
| `szyman-reel-script` | write a Polish explainer reel script: concept and beats first, then a voiceover with sources and a TTS-ready text |
| `szyman-style-copy` | give it a reel (Instagram link or file) and your photos, clips and words: it measures the reel with `npx hyperframes measure` and renders your reel in that style |
| `szyman-karaoke-captions` | burn TikTok-style word-by-word captions onto a video |
| `szyman-speaker-split` | find who speaks when and keep or mute one speaker |
| `szyman-revoice-merge` | put a re-voiced take (e.g. ElevenLabs) back into the original dialogue |

<details>
<summary><b>External skills</b> installed by <code>npm run setup</code></summary>
<br>

External skills are not copied into this repo: each stays under its own repository's licence. `npm run setup` runs
`tools/install-skills.mjs`, which installs the latest version of each into `.claude/skills/` (gitignored) and records
it in `skills-lock.json`. `npm run setup:codex` installs them into `.agents/skills/` for Codex and copies the
`szyman-*` skills next to them.

| source | skills |
|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes` (entry point for every film: it installs the workflow a film needs), `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `style-sampling`, `motion-doctrine`, `seam-craft`, `cut-the-curve`, `captions-overlay`, `oversized-cursor`, `changelog-video`, `agent-wrapped` |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-utils`, `gsap-performance`, `gsap-scrolltrigger`, `gsap-react`, `gsap-frameworks`: the GSAP API that HyperFrames timelines are written in |
| [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) | `higgsfield-generate`, `-soul-id`, `-video-explainer`, `-brandkit`, `-product-photoshoot`, `-marketplace-cards`, `-youtube-thumbnail`, `-websites`, `-faceless-video` |
| others | `skill-creator` (anthropics/skills), `find-skills` (vercel-labs/skills), `caveman` (juliusbrussee/caveman) |

</details>

## Tools

| path | what it does |
|---|---|
| `tools/audio/` | Whisper transcription, MMS word alignment, speaker labels, muting one speaker, merging a re-voiced take |
| `tools/captions/` | word-by-word karaoke captions burned onto any video (a generated HyperFrames project) |
| `tools/motion/` | voice edit, synthesized SFX and mix |
| `tools/download/` | reference downloaders (yt-dlp): Instagram video and audio, LinkedIn posts; everything lands in `temp/` |
| `tools/sheet.py` | one contact sheet from `npx hyperframes snapshot` frames (the one review board) |
| `tools/synth.py` | the small numpy synth the scores are built from |
| `tools/lib/` | GSAP, copied into the projects the tools generate |

**Download a reference:**

```sh
python tools/download/download_video.py <instagram url>               # -> temp/<title> [<id>].mp4
python tools/download/download_audio.py <instagram url> --format m4a  # mp3 (default), m4a or wav
python tools/download/download_linkedin.py <linkedin post url>        # video + post text; image posts save the images
```

> [!NOTE]
> Instagram needs a logged-in `cookies.txt` exported from your browser. Put it in `tools/download/` (gitignored) or
> pass `--cookies <path>`.

**Studio rules and docs:**

| file | contents |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | rules Claude Code follows on every film: render contract, look, sound, one review board before the render |
| [`AGENTS.md`](AGENTS.md) | the same rules for Codex and other agents, and where their skills are after `npm run setup:codex` |
| [`reels/CLAUDE.md`](reels/CLAUDE.md) | reel rules: the 130 px side margin, the HyperFrames recipe (3D world, render traps, 60 fps HEVC), explainers, style copies |
| [`reels/PROMPT_style_copy.md`](reels/PROMPT_style_copy.md) | prompts to paste for copying a reel's style, stage by stage |

## Manual setup

The [Quick start](#quick-start) prompt does all of this for you. By hand you need **git, Node 20+, ffmpeg and ffprobe
on `PATH`, and Python 3.12**.

**1. Clone and install the agent skills**

```sh
git clone https://github.com/MatSzyman/szyman-reel-studio.git
cd szyman-reel-studio
npm run setup          # Claude Code
npm run setup:codex    # Codex
```

**2. Python environment**

```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-voice.txt   # optional: voice tools, several GB with torch
```

**3. HyperFrames** (runs through `npx`, pinned to 0.10.46)

```sh
npx --yes hyperframes@0.10.46 browser ensure   # fetches its Chrome
npx --yes hyperframes@0.10.46 doctor           # checks the rest
```

> [!TIP]
> A GPU helps: HyperFrames renders with `--browser-gpu`.

## Not in the repo

Media is never committed:

- voice recordings and generated audio (`*.wav`)
- renders (`out/`, except contact sheets)
- reference reels and frames of other creators (`src/`, `analiza/*.png`)
- your own photos (`my_photos/`)
- the libraries copied into each film (`hf/assets/lib/`, restored from `tools/lib/`)

Your films go to `reels/<slug>/`.

## Licence

Code and docs: [MIT](LICENSE). Fonts and libraries keep their own licences, listed in [`LICENSE`](LICENSE).

---

<p align="center">
  <sub>Made with <a href="https://claude.com/claude-code">Claude Code</a> and <a href="https://hyperframes.heygen.com">HyperFrames</a>.</sub>
</p>
