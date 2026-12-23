"""Offline test for the brand-dna assistant's input preparation."""
import functools
import http.server
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/brand-dna"


class BrandDnaTests(unittest.TestCase):
    def test_skill_resources(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: brand-dna\n", skill)
        for file in ("references/profile.md", "scripts/prepare.py"):
            self.assertIn(file, skill)
            self.assertTrue((SKILL / file).is_file())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe")
                         and importlib.util.find_spec("yt_dlp") and importlib.util.find_spec("PIL"),
                         "requires ffmpeg, ffprobe and the studio's Python dependencies")
    def test_urls_duplicates_audio_and_partial_failure(self):
        with tempfile.TemporaryDirectory() as work:
            media = Path(work) / "media"
            media.mkdir()
            for index in (1, 2, 3):
                audio = ["-f", "lavfi", "-i", "sine=frequency=600:duration=1"] if index < 3 else []
                subprocess.run([
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=90x160:r=25:d=1",
                    "-f", "lavfi", "-i", f"color=yellow:s=90x160:r=25:d={index}", *audio,
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]",
                    "-map", "2:a" if audio else "0:a?", "-c:v", "mpeg4", media / f"{index}.mp4"
                ], check=True)

            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(media))
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                urls = [f"http://127.0.0.1:{server.server_port}/{i}.mp4" for i in (1, 2, 3)]
                try:
                    run = subprocess.run([
                        sys.executable, SKILL / "scripts/prepare.py", urls[0], "missing.mp4",
                        *urls[1:], media / "1.mp4"
                    ], cwd=work, capture_output=True, text=True, timeout=60)
                finally:
                    server.shutdown()
                    thread.join()

            self.assertEqual(run.returncode, 1, run.stderr)
            manifest, = Path(work).glob("temp/brand-dna/*/manifest.json")
            items = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual([r["status"] for r in items],
                             ["ready", "error", "ready", "ready", "duplicate"], run.stderr)
            self.assertEqual(items[4]["duplicate_of"], "R1")
            self.assertTrue(Path(items[0]["audio"]).is_file())
            self.assertFalse(items[3]["has_audio"])
            self.assertNotIn("audio", items[3])
            for item, duration_s in ((items[0], 2), (items[2], 3), (items[3], 4)):
                self.assertEqual(item["possible_cuts_s"], [1.0])
                self.assertEqual(len(item["sample_times_s"]), duration_s * 4)
                self.assertTrue(Path(item["sheet"]).is_file())
