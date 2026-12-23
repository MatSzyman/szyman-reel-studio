"""Second pass over a local brand-dna manifest. Keep machine evidence separate from decisions."""
import argparse
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    tmp.replace(path)


def stats(values):
    if not values:
        return None
    return dict(count=len(values), min=round(min(values), 4), max=round(max(values), 4),
                median=round(statistics.median(values), 4))


def anchor(t, words):
    if not words:
        return None
    i = min(range(len(words)), key=lambda i: abs(words[i]["t0"] - t))
    word = words[i]
    delta = round(t - word["t0"], 4)
    if abs(delta) > .5:
        return None
    return dict(index=i, word=word['w'], delta_s=delta)


def cut_stats(duration, cuts, words):
    if cuts != sorted(set(cuts)) or any(not 0 < t < duration for t in cuts):
        raise ValueError("Cuts must be strictly increasing inside the video")
    return dict(count=len(cuts), per_min=round(60*len(cuts)/duration, 2),
                shots_s=stats([b-a for a, b in zip([0]+cuts, cuts+[duration])]),
                events=[dict(t=t, anchor=anchor(t, words)) for t in cuts])


def speech(duration, words):
    words = [w for w in words if any(c.isalnum() for c in w['w']) and 0 <= w['t0'] < duration]
    if not words:
        return None
    pauses, windows = [], []
    end = 0
    for word in words:
        if word['t0']-end >= .2-1e-6:
            pauses.append([end, word['t0']])
        end = max(end, min(word['t1'], duration))
    if duration-end >= .2-1e-6:
        pauses.append([end, duration])
    active = duration - sum(b-a for a, b in pauses)
    for t in range(0, math.ceil(duration), 10):
        stop = min(t+10, duration)
        count = sum(t <= w['t0'] < stop for w in words)
        windows.append(dict(start=t, end=stop, words=count, wpm=round(count*60/(stop-t), 1)))
    return dict(count=len(words), wpm=round(60*len(words)/duration, 1),
                active_wpm=round(60*len(words)/active, 1) if active > 0 else None,
                gaps_s=pauses, windows=windows)


def quiet(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    samples = np.frombuffer(raw, np.float32)
    frames = samples[:len(samples)//320*320].reshape(-1, 320)
    low = np.mean(frames**2, axis=1) < 10**(-38/10)
    edges = np.flatnonzero(np.diff(np.r_[False, low, False])).reshape(-1, 2)
    return [[a/50, b/50] for a, b in edges if b-a >= 10]


def analyze(item, folder, args):
    import vision
    duration = item["duration_s"]
    config = read(folder/"review.json") if (folder/"review.json").exists() else {}
    cuts = config.get("cuts", item["possible_cuts_s"])
    bands = config.get("bands", [])
    if any(t < 0 or t >= duration or (y is not None and not 0 < y < 1) for t, y in bands):
        raise ValueError("Invalid caption band")
    if bands and (bands[0][0] != 0 or any(b[0] <= a[0] for a, b in zip(bands, bands[1:]))):
        raise ValueError("Caption bands must begin at zero in chronological order")
    words, audio = [], {}
    warnings = []
    if item["has_audio"]:
        src = folder/"words.json"
        if config.get("speech", True):
            if not src.exists():
                cmd = [sys.executable, "tools/audio/transcribe.py", item["video"], src, "--vad", "--model", args.model]
                if args.lang:
                    cmd += ["--lang", args.lang]
                try:
                    subprocess.run(cmd, check=True)
                except subprocess.CalledProcessError:
                    warnings.append("Transcription unavailable")
            if src.is_file():
                words = read(src)["words"]
        audio = dict(speech=speech(duration, words), quiet_s=quiet(item["video"]))
    result = dict(sha256=item['sha256'], duration_s=duration, audio=audio or None, warnings=warnings,
                  cuts=cut_stats(duration, cuts, words), cuts_confirmed='cuts' in config)
    cache = folder/"vision.json"
    raw = read(cache) if cache.exists() else {}
    key = dict(cuts=cuts, bands=bands)
    if raw.get('config') != key or raw.get('sha256') != item['sha256']:
        track, phrases = vision.scan(item['video'], duration, cuts, bands, folder)
        raw = dict(config=key, sha256=item['sha256'], track=track, phrases=phrases)
        write(cache, raw)
    stream = item["stream"]
    events = list(vision.movements(raw["track"], stream["width"], stream["height"]))
    for e in events:
        e.update(anchor=anchor(e['start'], words), end_anchor=anchor(e['end'], words))
    result['motion_candidates'] = events
    result['tracked_frames'] = sum(p['inliers'] is not None for p in raw['track'])
    result['frames'] = len(raw['track'])
    if bands:
        phrases = config.get('phrases', raw['phrases'])
        for p in phrases:
            p['anchor'] = anchor(p['start'], words)
        result["captions"] = dict(confirmed='phrases' in config, phrases=phrases,
                                  duration_s=stats([p['end']-p['start'] for p in phrases]),
                                  coverage_s=round(sum(p['end']-p['start'] for p in phrases), 3))
    else:
        result["captions"] = None
        warnings.append("No caption bands reviewed")
    write(folder/"metrics.json", result)
    return not warnings or warnings == ["No caption bands reviewed"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--lang")
    parser.add_argument("--model", default="large-v3")
    args = parser.parse_args()
    failed = False
    for item in read(args.manifest):
        if item['status'] != 'ready':
            continue
        folder = args.manifest.parent/item['id']
        try:
            ok = analyze(item, folder, args)
            print(item['id'], folder/"metrics.json", "OK" if ok else "partial")
            failed |= not ok
        except (ValueError, KeyError, OSError, ImportError, subprocess.CalledProcessError) as exc:
            print(item['id'], str(exc), file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
