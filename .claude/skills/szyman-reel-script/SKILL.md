---
name: szyman-reel-script
description: >-
  Writes Polish scripts for 9:16 explainer reels (Instagram/TikTok) with the recipe taken from a viral reel
  (speedy_devv, "how your iPhone keyboard really works", 446k likes): a concept and beat outline first, then a
  voiceover with a picture, a caption and a footnote for every sentence, plus a TTS-ready text for the user's
  ElevenLabs voice clone. Every number is fact-checked with sources and the length is measured by syllables. Use it
  whenever the user wants a reel script, scenariusz rolki, voice over / VO do rolki, a "rolka o ..." on a tech or
  science topic, a hook, a concept, or a script "w stylu tamtej rolki", even if they only ask for an idea or an
  outline for now. Not for captions on a finished video (szyman-karaoke-captions) or building and
  rendering the film itself.
---

# Reel script: viral explainer recipe

This skill turns a topic into a ~80 s Polish explainer reel built like the reference reel. The script explains one
hidden mechanism of something the viewer uses every day, tells it through a concrete person, backs every claim with a
number on screen, and ends with a CTA that is itself a joke.

- Worked example: a reel on NVIDIA frame generation with CoD as the hook (not in this repo); the accepted and rejected
  lines are quoted in `references/polish-vo.md`.
- The recipe, with the measured facts about the reference reel: `references/recipe.md`. Read it before stage 1.
- How the voiceover should sound, the TTS spelling rules and the anti-AI checklist: `references/polish-vo.md`. Read
  it before stage 2.

## Ground rules

- Reply in the user's language and keep technical flags in English.
- **Two stages, with a stop between them.** The user gates every stage: they first asked for "zarys i koncepcja, VO
  później", then made choices (the game, no avatar, the voice), and only then wanted the voiceover. Do not write the
  full VO in stage 1.
- **Every fact needs a source.** The reference reel convinced people with real numbers and a disclaimer under every
  diagram. Look things up with WebSearch (check today's date; "hot" means this week), keep the URL for each number,
  label your own calculations as such, and never claim more than the source says. For example, NVIDIA did not say
  which MW4 modes have frame generation, so the script does not mention multiplayer.
- **Take the structure from the reference, never its sentences.** The first DLSS script copied the reference's lines
  into Polish calques and was rejected as "mega nudny, widać że napisany przez AI". `references/polish-vo.md` shows
  what changed.
- Spend no credits. Script writing needs none. If a mascot or other generated asset comes up, say it costs credits
  and leave that for later.

## Stage 0: inputs

Take what you can from the conversation and ask only for what is missing, in one message:
- the topic, plus an optional angle: a hot release or game, a Polish accent, a product;
- the target length (default ~78 s, like the reference);
- the voice (default: the user's ElevenLabs clone);
- the audience (default: Polish, general tech; gamers if the topic is a game).

Create `reels/<slug>/`, where the slug is short, ASCII and kebab-case, e.g. `cod-dlss`.

## Stage 1: concept and outline (stop here)

1. **Topic check.** Score the topic against the six conditions in `references/recipe.md` (daily object, a hidden
   layer you can draw, testable in 10 s, a real number plus a person or document, a punchline about the viewer, a
   type of friend to send it to). If it meets fewer than 5, propose a sharper angle before going on.
2. **Research.** Find the facts the beats need: the hook number, the mechanism, the origin (a person, a book, a
   patent, a historical trick), a constraint expressed in numbers, and the latest version or news. Write down what
   the sources do not say.
3. **Concept.** Give it in a few lines:
   - a working title and the idea in one sentence;
   - why now;
   - the hidden-layer picture ("what you see" over "what really happens");
   - the character with a stake (the reference used "the friend who blames autocorrect"; ours used Kuba, who
     brags about 240 FPS);
   - the one accent color and what it means;
   - the single "world" the camera stays in.
4. **Beat outline.** A table with the columns `Time | Stage | What we say (meaning, not wording) | On screen`. Follow
   the beat template in `references/recipe.md`. Mark the open loops: "co", "jak dokładnie", "skąd", "jest jeszcze
   coś", "a ty?".
5. **Facts table.** List each fact with its source link. Label own calculations and examples.
6. **Decisions.** At most 3 choices the user must make (e.g. the hook game, mascot or HUD, the voice). Put your
   recommendation first, with one line of why.

Stop and wait for the user's answer.

## Stage 2: voiceover and shot table

1. **Write the captions version first.** Captions show the spoken words verbatim, with numbers as digits. Write one
   paragraph per beat, in the voice described in `references/polish-vo.md`.
2. **Derive the TTS version.** Save it to `reels/<slug>/vo_elevenlabs.txt` with the same paragraphs. Spell numbers
   out in the right grammatical case, and write acronyms and English names phonetically (the table is in
   `references/polish-vo.md`).
3. **Measure the length:**
   ```bash
   python .claude/skills/szyman-reel-script/scripts/vo_length.py reels/<slug>/vo_elevenlabs.txt
   ```
   It estimates every sentence and paragraph at 5.5 / 6.0 / 6.5 syllables per second, with 0.2 s gaps, and lints the
   text (leftover digits, dashes, fragments, very long sentences). Trim until the 6.0 estimate is at most the target
   + 4 s, and the hook's paradox lands by ~6 s. Cut whole clauses that the picture already shows. Do not speed the
   text up by making it terse.
4. **Run the anti-AI pass.** Load the `humanizer` skill and go through the checklist in `references/polish-vo.md`.
   Read the text aloud in your head as the user's voice. If a line sounds like a textbook or a translation, rewrite
   it.
5. **Shot table.** Write it in `reels/<slug>/scenariusz.md` with the columns
   `# | Time | Voice / captions ([boxed word]) | Picture | HUD/character | Footnote under the diagram`.
   Take the times from `vo_length.py`. Something new must appear every 1–2 s. Use the layout, colors and caption
   mechanics from `references/recipe.md`.
6. **Close `scenariusz.md`** with these sections:
   - the curiosity rhythm,
   - sound and ElevenLabs settings,
   - the cut order (what to drop first if the recording runs long),
   - the materials to collect,
   - the sources.

In the chat, show the captions version of the VO and a condensed shot table (`# | Time | Voice | Picture`). Then give
the length estimate and the open risks (facts that are examples, missing footage), and ask the user to read the text
aloud and point at any line that does not sound like them.

## After the script (hand-off)

1. The user generates the VO in ElevenLabs **paragraph by paragraph** (one file per beat, speed 1.05–1.1). That
   keeps the intonation consistent.
2. Normalise the gaps between sentences to ~0.2 s with `tools/motion/vo_edit.py --reel reels/<slug> [--tempo 1.06]`
   (it can also drop word ranges and keeps the word times in step). Loudness is set in the final mix.
3. Get word timings with `tools/audio/align_words.py`. Put the caption words in `lines.json` and the phonetic
   spellings in its `"spoken"` map (e.g. `"240": "dwiescie czterdziesci"`). On ElevenLabs voices the MMS scores are
   low, so use `--bursts` and snap the onsets by hand.
4. Then build the film in HyperFrames (the `/hyperframes` skill, the recipe in `reels/CLAUDE.md`): recommendations and a monotony test first, then the build, one board, one render. For captions on a finished video, use
   `szyman-karaoke-captions`.
