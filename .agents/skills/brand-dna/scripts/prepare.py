"""Prepare independent reel evidence for brand-dna. Run from the project root."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


def download(url, folder):
    import yt_dlp

    saved = []
    options = {
        "outtmpl": str(folder / "source.%(ext)s"),
        "post_hooks": [saved.append],
        "format": "bestvideo*+bestaudio/best",
        "noplaylist": True,
        "playlist_items": "1",
        "socket_timeout": 20,
        "retries": 2,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }
    with yt_dlp.YoutubeDL(options) as client:
        client.download([url])
    if len(saved) != 1:
        raise ValueError("Expected one video per URL")
    return Path(saved[0])


def run(*args):
    return subprocess.run(args, capture_output=True, check=True, text=True, errors="replace")


def inspect_video(path):
    probe = run("ffprobe", "-v", "error", "-show_entries",
                "format=duration:stream=codec_type,width,height,avg_frame_rate",
                "-of", "json", path)
    info = json.loads(probe.stdout)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("No video stream")
    duration = float(info["format"]["duration"])
    if duration <= 0:
        raise ValueError("No usable duration")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    return {
        "video": str(path), "duration_s": duration, "stream": video,
        "has_audio": has_audio,
    }


def sample_frames(path, folder, duration):
    from PIL import Image, ImageDraw

    # Decode once. Log scene-change candidates separately from regularly sampled frames.
    step = 0.25
    filters = (
        "setpts=PTS-STARTPTS,scale=360:-2,scdet=threshold=10,"
        f"select='gte(t,selected_n*{step:.8f})',showinfo"
    )
    log = run("ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-an", "-vf", filters,
              "-fps_mode", "vfr", "-q:v", "3", folder / "frame-%02d.jpg").stderr
    times = [float(t) for t in re.findall(r"showinfo[^\n]*?pts_time:\s*(\S+)", log)]
    cuts = [float(t) for t in re.findall(r"lavfi\.scd\.time:\s*(\S+)", log)]
    frames = sorted(folder.glob("frame-*.jpg"), key=lambda f: int(f.stem.split("-")[-1]))
    if not frames or len(frames) != len(times):
        raise ValueError("Could not match sampled frames to timestamps")

    width, height = 240, 450
    # Keep the overview readable even for long clips. All samples stay on disk.
    overview = [round(i * (len(frames)-1) / 15) for i in range(16)] if len(frames) > 16 else range(len(frames))
    sheet = Image.new("RGB", (4 * width, ((len(overview) + 3) // 4) * height), "#161616")
    draw = ImageDraw.Draw(sheet)
    for i, index in enumerate(overview):
        frame, time = frames[index], times[index]
        x, y = i % 4 * width, i // 4 * height
        with Image.open(frame) as image:
            image.thumbnail((width - 2, height - 23))
            sheet.paste(image, (x + (width - image.width) // 2, y))
        draw.text((x + 5, y + height - 19), f"{time:.2f} s", fill="white")
    sheet.save(folder / "frames.jpg", quality=92)
    return {"sheet": str(folder / "frames.jpg"), "sample_times_s": times, "possible_cuts_s": cuts}


def prepare(source, folder, seen):
    result = {"id": folder.name}
    folder.mkdir()
    try:
        if source.lower().startswith(("https://", "http://")):
            result["host"] = urlsplit(source).hostname
            path = download(source, folder)
        else:
            path = Path(source).resolve(strict=True)
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        result["sha256"] = digest
        if digest in seen:
            return dict(result, status="duplicate", duplicate_of=seen[digest])

        result.update(inspect_video(path))
        result.update(sample_frames(path, folder, result["duration_s"]))
        if result["has_audio"]:
            audio = folder / "listen.mp3"
            run("ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-map", "0:a:0",
                "-ac", "1", "-ar", "44100", "-b:a", "128k", audio)
            result["audio"] = str(audio)
        seen[digest] = folder.name
        result["status"] = "ready"
    except Exception as error:
        # Keep the other reels usable and avoid storing signed URLs in error messages.
        result["status"] = "partial" if "video" in result else "error"
        if isinstance(error, subprocess.CalledProcessError):
            result["error"] = f"{error.cmd[0]} exited with code {error.returncode}"
        elif isinstance(error, (FileNotFoundError, ModuleNotFoundError, ValueError)):
            result["error"] = str(error)
        else:
            result["error"] = type(error).__name__
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos", nargs="+", help="individual reel URL or local video path")
    args = parser.parse_args()
    base = Path("temp/brand-dna")
    base.mkdir(exist_ok=True, parents=True)
    root = Path(tempfile.mkdtemp(dir=base, prefix="run-"))
    manifest = root / "manifest.json"
    print(manifest, flush=True)
    results, seen = [], {}
    for number, source in enumerate(args.videos, 1):
        item = prepare(source, root / f"R{number}", seen)
        results.append(item)
        manifest.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(item["id"], item["status"], flush=True)
    return int(any(r["status"] in ("partial", "error") for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
