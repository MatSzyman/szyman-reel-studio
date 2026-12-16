---
name: szyman-speaker-split
description: >-
  Find who speaks when in a dialogue recording (interview, street interview, podcast, call) and keep or mute one
  speaker without changing the file length: Whisper transcript, speaker labels from wav2vec2 anchors, cut points in
  pauses, muting with fades, verification by re-transcription. Use whenever the user wants only one person's lines
  ("zostaw tylko odpowiedzi", "wycisz dziennikarza", "usuń prowadzącego"), a transcript labelled by speaker, or an
  isolated voice track to send to ElevenLabs or another voice changer, even if they never say "diarization".
---

# Speaker split

Keep one speaker of a dialogue and silence the rest, on the original timeline, so the result can be re-voiced or laid
under the same video. The tools live in the repo, run them from the repo root:
`tools/audio/transcribe.py`, `speakers.py`, `quiet_points.py`, `mute_spans.py`. Reply in the user's language.

Put this reel's inputs in `reels/<slug>/data/` (tracked) and media in `temp/` (gitignored).

## 1. Transcribe and read it

```sh
python tools/audio/transcribe.py <audio> temp/<x>_whisper.json --lang en
```

Read the segments and mark the turns by content: questions and interjections against answers. Whisper merges both
speakers into one segment, so do this at word level. Two Whisper quirks to keep in mind:
- Without `--vad`, words get stretched over pauses. Trust `t0`, not `t1`.
- "Thank you." on digital silence is invented. The tool drops silent words and says so.

## 2. Anchors

Write `reels/<slug>/data/anchors.json`:

```json
{"speakers": {"J": [[0.05, 4.10], [13.12, 14.30]], "H": [[4.85, 6.65], [22.70, 28.55]]},
 "check": {"yeah yeah #1": [9.00, 9.88]}}
```

Take 3-5 spans of 1-6 s per speaker, chosen from turns whose speaker is certain from content (a full question, a long
answer). Use one-letter keys. Put every short or disputed bit (backchannels, echoes like "six figures?") under
`check`. Good anchors decide the result: one mixed anchor drags its whole speaker's centroid.

## 3. Label the frames

```sh
python tools/audio/speakers.py <audio> reels/<slug>/data/anchors.json temp/<x>_speakers.json
```

Read three things:
- **Held-out accuracy per layer.** Expect 95%+ with layer 7-8 winning. Below 90% usually means an anchor contains the
  other voice or music. Fix the anchors, do not push on.
- **The timeline.** It has 10 chars per second: letter = speaker, lowercase = weak, `.` = quiet. Turn boundaries show
  up as letter flips.
- **The check verdicts.** Short backchannels ("yeah", "mm", "right") are where it fails. In the street reel it gave
  both of the interviewee's "yeah, yeah" to the journalist at 78-100%, and only listening caught it. For each disputed
  backchannel, tell the user what you decided and ask them to confirm by ear.

## 4. Cut points and spans

For every rough turn change:

```sh
python tools/audio/quiet_points.py <audio> 4.6,6.9,15.0,29.0
```

- `pause` means cut at the printed point.
- `overlap?` means there is no silence. Cut at the frame where the speakers timeline flips; the 20 ms ramp hides the
  seam.

Then write `reels/<slug>/data/spans.json`, with `null` meaning "to the end":

```json
{"_doc": "who is muted and why the disputed bits went where they did",
 "mute": [[0.0, 4.66], [7.30, 9.15], [50.25, null]]}
```

## 5. Mute and check

```sh
python tools/audio/mute_spans.py <audio> reels/<slug>/data/spans.json temp/<x>_only.wav
ffmpeg -i temp/<x>_only.wav -c:a aac -b:a 192k temp/<x>_only.m4a      # for listening
python tools/audio/transcribe.py temp/<x>_only.m4a temp/<x>_only_whisper.json --lang en
```

The second transcript must contain only the kept speaker's words, and no question from the other one. Also confirm
the duration matches the source (ffprobe) and the muted spans are silent. The tool keeps the exact sample count.

## 6. Deliver

- `temp/<x>_only.m4a` + `.wav` (same length, same format as the source).
- A transcript with speaker labels and the cut times, written to `reels/<slug>/data/<x>_transkrypcja.txt`:

  ```
  [ 4.66- 7.30] GUEST: Um, I'm a senior JavaScript software engineer.
  [ 7.30- 9.15] HOST (muted): Experienced IT guy?
  ```

  Fix speaker labels by what you heard in the verification pass, not by raw Whisper times. Those are off at cuts.
- In the reply, list the kept lines and the residual risks: overlap cuts may clip a syllable, and the muted parts are
  digital silence, so street noise drops out there. Offer room tone if that matters.

If the next step is a voice changer, hand off to `szyman-revoice-merge` and keep `spans.json`, because it needs it.
