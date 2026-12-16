---
name: szyman-revoice-merge
description: >-
  Insert a re-voiced take (ElevenLabs Voice Changer / speech-to-speech, a dub, a re-recorded line) back into the
  original dialogue so only one speaker's voice changes: finds the offset, matches loudness per line, lays room tone
  under the clean new voice, crossfades every cut, keeps the exact length, then verifies by re-transcription. Use
  whenever the user brings an ElevenLabs or voice-changed file and says "wstaw mój głos w te miejsca", wants their voice
  in place of someone in a recording, asks to replace a speaker's voice, or says a swapped voice sounds pasted in.
---

# Re-voice merge

Swap one speaker's voice in a dialogue for a re-voiced take while the other speaker, the timing and the street noise
stay original. The tool is `tools/audio/revoice_merge.py` (run from the repo root). Reply in the user's language.

## Before the voice changer

The merge is exact only if the re-voice keeps the original timeline. So the file sent to ElevenLabs should be the
other-speaker-muted track from `szyman-speaker-split` (`temp/<x>_only.wav`): full length, silences included. Tell the
user:
- Use Voice Changer (speech to speech), not text to speech, so timing and intonation follow the original.
- Do not trim or split the file. If the service forces chunks, export each chunk with its start time.
- "Remove background noise" is fine. The merge adds the original room tone back.

## Preflight

```sh
ffprobe -v error -show_entries format=duration -of csv=p=0 <original>
ffprobe -v error -show_entries format=duration -of csv=p=0 <revoice>
```

Durations should match within ~0.1 s, since an mp3 round trip adds 25-50 ms. A bigger difference means the service
trimmed silence or the user sent another cut. Stop and ask, because one global offset will not fit; this case needs
alignment per line. Also check you have the spans that describe who is re-voiced: `reels/<slug>/data/spans.json`, with
`mute` = the other speaker or `keep` = the re-voiced one.

## Merge

```sh
python tools/audio/revoice_merge.py <original> <revoice> reels/<slug>/data/spans.json temp/<x>_revoiced.wav
ffmpeg -i temp/<x>_revoiced.wav -c:a aac -b:a 192k temp/<x>_revoiced.m4a
```

Read the report before you trust the file:
- **offset.** About 20-40 ms is normal for mp3. The envelope correlation is a sanity number, not a quality score.
- **gain per span.** About ±3 dB is typical. A span pinned at ±6 dB means its level could not be matched (e.g. near
  silence on one side). Listen to that line.
- **room tone.** It needs a few seconds of pauses in the original. Under ~3 s, the bed loops audibly; say so and
  offer to drop the bed for that reel.

## Verify

1. `python tools/audio/transcribe.py temp/<x>_revoiced.m4a temp/<x>_revoiced_whisper.json --lang en`. The whole
   dialogue should come back in order, with the re-voiced lines intelligible. Phrases Whisper mishears only in the new
   take ("sleep in doorways" heard as "sleep into a way") are probably mumbled by the voice changer. Point the user to
   those timestamps.
2. Length is identical to the original (ffprobe).
3. At every cut, compare the largest sample step in the mix with the same window of the original and of the re-voice.
   If the mix step is no bigger than the sources', the cut adds no click; a sharp onset in the re-voice is just
   speech.

```python
import sys, numpy as np; sys.path.insert(0, 'tools/audio'); from audio_io import load
sr, y = load('temp/<x>_revoiced.wav'); y = y.mean(1)
for c in [15.02, 29.48]:   # cut times
    s = slice(int((c - .012) * sr), int((c + .012) * sr)); print(c, np.abs(np.diff(y[s])).max())
```

## Deliver

Give the paths (`.m4a` + `.wav`), the offset, the gain range and whether room tone was used. Add one line on what to
listen for (the flagged phrases). If this audio goes under a video made from a different cut of the same scene, align
the two cuts before muxing.
