"""Audio in/out for the tools in this folder: anything ffmpeg reads (wav, mp3, m4a, mp4...) -> float32 numpy; float32 WAV out."""
import json, subprocess
import numpy as np
from scipy.io import wavfile


def load(path, sr=None, mono=False):
    """(rate, samples) as float32: shape (n,) when mono, else (n, channels). sr resamples."""
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=sample_rate,channels',
                                      '-of', 'json', path], capture_output=True, check=True).stdout)['streams'][0]
    rate, ch = sr or int(info['sample_rate']), 1 if mono else int(info['channels'])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-f', 'f32le', '-acodec', 'pcm_f32le', '-ac', str(ch), '-ar', str(rate), '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return rate, (x if mono else x.reshape(-1, ch))


def save(path, rate, x):
    wavfile.write(path, rate, np.asarray(x, np.float32))


def spans(spec, dur, key='mute'):
    """[[t0, t1], ...] from a spans JSON ({"mute": [...]} or {"keep": [...]}); t1 null means the end of the file."""
    return [(float(a), dur if b is None else float(b)) for a, b in spec[key]]


def complement(sp, dur):
    """The gaps between sorted spans, i.e. everything the spans do not cover."""
    out, t = [], 0.0
    for a, b in sorted(sp):
        if a > t: out.append((t, a))
        t = max(t, b)
    if t < dur: out.append((t, dur))
    return out
