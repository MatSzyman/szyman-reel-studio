# Writing the Polish voiceover

## Contents
1. What the voice should be
2. Rejected vs accepted (DLSS reel, 2026-10-23)
3. Anti-AI checklist
4. TTS spelling (vo_elevenlabs.txt)
5. Facts and honesty

## 1. What the voice should be

The user reads the text with their own ElevenLabs clone, so it has to sound like a person talking to a friend. It
must not sound like a lecture, a press release or a translation.

- **A character with a stake carries the story.** In the DLSS reel that character is Kuba, who brags about 240 FPS.
  He opens the reel ("Kuba chwali się, że…"), the explanation is about what he sees, and he comes back in the CTA
  ("Każdy ma takiego Kubę, więc mu to wyślij") and in the DM punchline. The reference reel's equivalent was
  addressing "you" plus the friend who blames autocorrect.
- **Write spoken, colloquial Polish:** "zmyślonych", "zgaduje na oko", "Brzmi jak oszustwo", "nawet na 5090".
  Gamer slang fits a gaming topic. Avoid textbook verbs like "wstrzymuje", "podpowiada jej" and "dokonuje".
- **Vary sentence length.** Merge clipped clauses into longer spoken sentences and keep a short one only when it
  carries a new fact. A row of 2–4 word sentences is the most obvious tell.
- **Use a contrast only to correct a belief the viewer actually holds:** "Brzmi jak oszustwo, ale…" answers the
  "fake frames" crowd, and "płynniej nie znaczy szybciej" corrects "more FPS = more responsive". Cut any other
  "to nie X, tylko Y".
- **Keep the hard term on screen.** The DLSS VO never says "Frame Generation"; it appears as a label. Allow at most
  one technical term in the VO, and only if the audience uses it.
- **Make every number concrete and physical:** "4 milisekundy na klatkę" against "ponad 30". Do not stack more than
  two numbers in one sentence, and let the picture carry the rest (timelines, footnotes).
- **Use a reaction or opinion where a person would have one** ("Brzmi jak oszustwo", "Wygląda płynnie"). Never
  invent a personal experience for the user ("jak pierwszy raz to odpaliłem…") unless they told you it happened.

## 2. Rejected vs accepted (DLSS reel, 2026-10-23)

The user called the first version "mega nudny, widać że napisany przez AI" ("deadly boring, you can tell AI wrote it").

| Rejected | Problem | Accepted |
|---|---|---|
| "Bo klatki, które widzisz, to nie klatki, które policzyła gra." | a calque of "the keys you see are not the keys you touch" | "Między każde dwie klatki, które policzyła gra, karta wciska kilka zmyślonych." |
| "Karta na moment wstrzymuje świeżą klatkę. Gra podpowiada jej, gdzie leci każdy piksel." | textbook register, two clipped sentences | "Karta przytrzymuje tę drugą, bo AI musi zobaczyć obie, żeby wymyślić, co było pomiędzy." |
| "Resztę ej aj zgaduje sama: dym, błysk z lufy, odbicia." | a triad | "…a dym czy odbicia AI zgaduje na oko." |
| "Dwieście co sekundę." / "Dziś już pięć." / "Jak?" | dramatic fragments | merged into the sentence before, or "Najpierw dorysowywała jedną klatkę, dziś pięć." |
| "I jest drugi trik." | a calque of "And it comes with a second trick", a staged run-up | "Do tego nawet prawdziwą klatkę karta potrafi liczyć w ćwiartce pikseli…" |
| "Twoje 240 to płynność dla oczu. Dla ręki masz 40." | an aphorism split into fragments | "Kuba ma więc 240 klatek dla oczu i 40 dla ręki." (one sentence, about the character) |
| "Obserwuj i wyślij to kumplowi, który chwali się FPS-ami." | a template CTA | "Każdy ma takiego Kubę, więc mu to wyślij. A jeśli chcesz wiedzieć, co jeszcze karta robi za twoimi plecami, obserwuj." |

## 3. Anti-AI checklist (run it with the `humanizer` skill)

- No row of fragments, and no one-line closer that repeats the point ("I to jest klucz.", "Dziś już pięć.").
- No "to nie X, to Y" unless X is a real belief of the viewer.
- No staged run-ups: "I jest jeszcze jedna rzecz", "Ale to nie wszystko", "Uwaga:", "Szczerze?".
- No forced triads: list two things, or one concrete example.
- No dashes in the VO. Use commas, colons or a new sentence; ElevenLabs reads dashes as odd pauses anyway.
- No inflated words ("rewolucyjny", "przełomowy", "niesamowity") and no sales tone.
- No sentence copied or calqued from the reference reel.
- Sentence lengths vary, and you can say each sentence in one breath.
- The character or "ty" appears roughly every 3 s.
- Read it aloud as the user. Rewrite anything that sounds like a textbook, a translation or an ad.

## 4. TTS spelling (vo_elevenlabs.txt)

Keep two versions of the same text. The captions version has digits and real names, and is what appears on screen
word for word. The TTS version is spelled so the voice says it right. Keep the paragraphs identical: one per beat,
which is also one ElevenLabs generation each.

| Captions | TTS | Note |
|---|---|---|
| 240 | dwieście czterdzieści / dwustu czterdziestu | decline for the case ("przy dwustu czterdziestu klatkach") |
| 4K | cztery ka | |
| AI | ej aj | if the clone mangles it, try "a i" or "sztuczna inteligencja" |
| NVIDIA | Enwidia | |
| RTX 5090 | er te iks pięćdziesiąt dziewięćdziesiąt | "na 5090" alone is how gamers say it |
| FPS-ami | efpeesami | |
| CoD-zie | Kodzie | how Polish gamers say it |
| Cyberpunk | Sajberpank | write English names in Polish spelling |
| 240 Hz | dwieście czterdzieści herców | |
| 100 lat | sto lat | |

- Ask the user to listen to these words first after generating.
- Speed 1.05–1.1. Generate per paragraph, not per sentence (too choppy) and not the whole text at once (it drifts).
- For alignment, the same pairs go into the `"spoken"` map of `tools/audio/align_words.py`, written without
  diacritics.

## 5. Facts and honesty

- Every number in the VO or on screen has a source URL in the facts table and a short footnote on screen.
- **Examples** (e.g. "40 z 240" at 6X) get a footnote: "Przykład: RTX 50, generowanie klatek do 6X".
- **Own calculations** (e.g. 6 × 4 = 1 z 24 pikseli) get one: "Wyliczenie własne: …". Put the official figure next
  to it ("NVIDIA dla DLSS 4 podaje 15 z 16").
- **Simplifications** get one: "Uproszczenie. Reflex częściowo to nadrabia."
- **Missing information:** if the sources do not say it, the script does not say it. For example, frame generation
  in MW4 multiplayer is not confirmed, so the scene is generic.
- **Dated claims:** "topowa karta" ages. Name the product ("nawet na 5090") and date the source ("pokaz CES 2025").
