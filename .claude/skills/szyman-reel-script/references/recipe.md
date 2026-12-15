# The recipe (from the speedy_devv keyboard reel)

## Contents
1. The reference reel, measured
2. Why it went viral
3. Topic check
4. Beat template
5. Picture
6. Sound
7. CTA and comment engines

## 1. The reference reel, measured

Source: https://www.instagram.com/p/DeZ-ddqMWFE/ by speedy_devv, posted 2026-10-12. Our analysis is in
`temp/viral_DeZ-ddqMWFE/` (gitignored, so a fresh clone does not have it): the MP4, 2 fps contact sheets, a Whisper
transcript with word times, and spectrograms.

- **Format:** 78.6 s, 1080×1920, 30 fps.
- **Engagement:** 446k likes and 9.9k comments, on an account showing 68K followers. Likes were about 6.5× the
  follower count, so most of the reach came from non-followers.
- **Topic:** "Every key on your iPhone keyboard is smaller than your thumb, and you still hit the right letter almost
  every time." Hidden touch zones grow around the letter you will probably type next.
- **Voice:**
  - 281 words in 77.6 s, about 217 wpm.
  - "you/your" appears 24 times, about every 3 s.
  - One technical term in the whole film ("hit region").
  - The median sentence is 16 words.
- **Audio:**
  - Voice only: no music and no SFX. Between sentences there is digital silence at -120 dB.
  - Mono, -14.2 LUFS, true peak -0.5 dBTP, LRA 3.0 LU.
  - Sentences are joined by exactly 0.20 s gaps (10 times) with no breaths, which suggests TTS generated sentence by
    sentence.
- **Picture:**
  - Only about 7 hard cuts. Everything else happens as camera moves inside one world, the keyboard.
  - The frame never stands still for more than 0.5 s.
  - The hook is the busiest stretch outside the cuts.
  - Background #181818, one accent (amber #FCB43C) used only for the hidden zones.
  - A cartoon mascot of the author reacts to every sentence.

## 2. Why it went viral (most important first)

1. **Topic.** The viewer holds the object while watching, it has a hidden mechanism, and they can test it right away.
   Comments were full of people typing "Timw" and "Time".
2. **No run-up.** The voice starts on frame 0 with a paradox, and asks "So how is that possible?" at 5.8 s.
3. **The invisible made visible.** The film rests on one exploded view: "what you see" on top, "what you touch"
   below. The only color marks the secret.
4. **Proof on screen:**
   - word counts (904,786,469 vs 0),
   - the 44 px × 10 > 320 px math with the overflow in red,
   - a real engineer and his book, a patent scan,
   - small honesty footnotes ("Zones drawn visible. On a real iPhone they are invisible.").
5. **Re-hooks every 10–15 s:** "On the screen, nothing moves", "Apple built this into the very first iPhone",
   "And it comes with a second trick".
6. **A punchline about the viewer:** "So you're not that accurate with your thumbs."
7. **A CTA that is a joke:**
   - a Follow tap on a mock of his own profile,
   - "send this to the friend who blames autocorrect for everything",
   - a DM mock where that friend (seeded earlier in the story) replies "ok so it was never autocorrect".

## 3. Topic check (needs 5 of 6)

- The viewer uses the thing daily, ideally holds it while watching.
- The hidden mechanism can be drawn as a layer: "co widzisz" over "co naprawdę się dzieje".
- The viewer can test it in 10 seconds (this drives comments).
- There is a real number and a real person or document (a patent, a paper, a book, an official post).
- There is a punchline about the viewer ("to nie ty, to X").
- There is a type of friend to send it to ("ten, co zawsze zwala na autokorektę / chwali się FPS-ami").

Example topics in this key: how Shazam recognises a song in a few seconds, how a contactless card pays without a
battery, how Face ID works in the dark, how the phone knows you are lifting it.

## 4. Beat template (~78 s)

Polish takes more syllables than English for the same content. Budget about **450–470 syllables** (≈230–240 words)
for 78 s at 6 syl/s with 0.2 s gaps, and check it with `scripts/vo_length.py`.

| Time | Beat | What it does |
|---|---|---|
| 0–6 s | Hook: paradox | The character and the impossible-sounding fact, from frame 0; the paradox number lands by ~6 s |
| 6–10 s | Open loop and thesis | "Jak to możliwe?", then the one-sentence answer right away ("co") |
| 10–30 s | Concrete scene | One moment of use (typing T-I-M; an enemy running out from a corner) explained slowly: "jak dokładnie" |
| 30–52 s | Origin and constraint | "Brzmi jak oszustwo / skąd to się wzięło": a person, a book or an old trick, the constraint as numbers with a red overflow, the version timeline |
| 52–62 s | Second trick | A second hidden layer, the strongest number of the film (the cover frame) |
| 62–75 s | Catch / punchline about the viewer | What this means for you; corrects a belief the viewer actually holds |
| 75–80 s | CTA | Follow plus "send it to <friend type>", visualised as real UI with a punchline that closes the character's thread |

The curiosity moves from "co" to "jak dokładnie" to "skąd" to "jest jeszcze coś" to "a ty?". The answer to "co"
comes early. The tension comes from the "how", not from withholding.

## 5. Picture

- **Three fixed zones for the whole film:**

  | Zone | Height |
  |---|---|
  | Captions | 11–16% |
  | Stage | 18–66% |
  | Mascot or HUD | 68–80%, kept clear of the IG icon column on the right |
  | Instagram UI | 80–100%, kept empty |

- **Captions:** 1–4 words at a time, entering word by word on the voice. The current word is white and bold, the
  earlier ones gray, and one keyword per phrase gets a frame. Give the frame the user's own signature (e.g. the accent
  color). The Figma box with handles is speedy_devv's trademark; an exact copy reads as a knock-off.
- **Color:** a dark graphite background and **one accent that means "the hidden thing"** (amber zones; green AI
  frames). Other colors appear only inside real footage and UI. Red is allowed for a single overflow or warning.
- **One world:** pick one stage object (the keyboard; a film strip of frames) and keep the camera inside it: exploded
  views, push-ins, overlays, a zoom down to pixels. Allow ≤7 hard cuts, no stock footage, no centered title on a
  gradient, no fade-ins.
- **Cadence:** something new every 1–2 s, and the frame is never still for more than 0.5 s.
- **Mascot or HUD:** the reference used a cartoon of the author whose pose matches every line. Without a mascot, a
  HUD strip of counters that react to every sentence does the same job (the DLSS reel used `NA EKRANIE 240` /
  `POLICZYŁA GRA 40` / `OPÓŹNIENIE`).
- **Real anchors:** real UI (iMessage, IG profile), real photos and documents, real footage. The explainer graphics
  are labelled "Ilustracja".
- **Footnotes:** small, gray, attached under the diagram, never in the corners (the project CLAUDE.md bans corner
  labels). Use them for sources ("PCGH, CES 2025"), own calculations ("Wyliczenie własne: …") and honesty ("Klatki
  AI zaznaczone na zielono. W grze ich nie odróżnisz.").

## 6. Sound

- **Voice only, no music.** At ~200 wpm, music competes with the information, and the captions carry the film for
  muted viewers. This deliberately breaks the project CLAUDE.md rule of a synthesized score; say so when proposing
  it. At most, add one quiet synthesized tick as a signature on the key reveals.
- Mono, -14 LUFS, heavy compression (LRA about 3).
- Generate the TTS paragraph by paragraph, then make every gap between sentences ~0.2 s.

## 7. CTA and comment engines

- **CTA:**
  - a mock of the user's real IG profile with a Follow tap;
  - the share line names a friend type;
  - a DM mock: that friend's earlier message (seeded in the hook or the scene), the shared reel, and a reply that
    lands the punchline ("czyli realnie mam 40?" then "usuń to").
- **Comments come from:**
  - testing on your own device ("Timw" / "Time"),
  - a known community dispute (e.g. gamers arguing over "fake frames"), handled fairly, with numbers and footnotes,
  - "my phone does the opposite" style replies.

  Do not bait with a question when testing will do the job.
