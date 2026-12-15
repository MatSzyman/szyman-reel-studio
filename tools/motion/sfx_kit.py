"""Synthesized sound for motion explainers: a library of paper / ink / wood / UI effects in numpy, and a mixer that puts
them under an edited voiceover (tools/motion/vo_edit.py) and delivers -14 LUFS, true peak <= -1 dBTP.

usage:
  (write the events to reels/<slug>/data/sfx.json: one {t, type, params} per event, taken from the film's timeline)
  python tools/motion/sfx_kit.py --reel reels/<slug> [--trim morse=0.55,swell=0.6] [--drone-open 58.9,85] [--no-drone]
  python tools/motion/sfx_kit.py --list                                 # the event types and their parameters

An event is {"t": seconds, "type": name, ...params} (gain, dur, n, step, text). Writes audio/mix.wav (stereo, dual mono),
audio/stem_vo|sfx|drone.wav and a copy in hf/assets/audio/mix.wav (the HyperFrames project's <audio>).

Lessons from the first explainer reel (Polish Independence Day, 2026-11-11), built in:
- Loudness is measured on the delivered layout. A mono signal on two channels measures 3 dB louder than the mono file;
  measuring the mono file gave a -11.2 LUFS MP4 instead of -14.
- The voice goes through a gentle compressor before the limiter. A recording with a ~20 dB crest factor otherwise needs
  ~8 dB of limiting per syllable to reach -14 LUFS, which dulls the consonants. Default: -24 dB, 2:1.
- Effects that sit under speech get trimmed (--trim). Measure where they come within 6 dB of the voice and
  check intelligibility with Whisper on the final audio: a camera whoosh under "wolne, które masz" made Whisper invent words.
- Shots are soft paper pops, never realistic gunfire. No melody, no samples.

Added for the glass-blocks reel (no paper): glass, sweep, type, lock, check, drop, click, and a second bed, `--bed pad`
(a D major add9 pad instead of the A drone). They are new names and new functions: the old types, the drone and the default
path are untouched, and the earlier paper reel's mix stayed bit-identical (checked by SHA-256 on a copy of its inputs).
`glass` is the only pitched sound: one note of the D major pentatonic scale per block, a bell, not a tune.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import synth as sy  # noqa: E402  (tools/synth.py)

SR = sy.SR
rng = np.random.default_rng(1111)
T, noise, lp, hp, bp = sy.T, sy.noise, sy.lp, sy.hp, sy.bp


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))


def sine_sweep(f0, f1, dur, k=8.0):
    t = T(dur)
    f = f1 + (f0 - f1) * np.exp(-t * k)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def click(bright=3000, dur=0.012, body=0.0):
    n = noise(dur)
    x = bp(n, bright * 0.5, min(bright * 2.2, 20000)) * env(len(n), 0.0003, dur / 5)
    if body:
        x = x + body * np.sin(2 * np.pi * 900 * T(dur)) * env(len(n), 0.0005, dur / 4)
    return x


def paperish(dur, lo=900, hi=6500, a=0.02, d=None, crackle=0.0):
    n = noise(dur)
    x = bp(n, lo, hi) * env(len(n), a, d or dur / 3)
    if crackle:
        c = (rng.random(len(n)) < crackle * 0.004) * rng.standard_normal(len(n))
        x = x + hp(c, 2000) * 2.0 * env(len(n), a, dur / 2)
    return x


def thud(gain=1.0):
    d = 0.32
    return (sine_sweep(95, 46, d, 14) * env(int(d * SR), 0.002, 0.09) * 1.0 + lp(noise(d), 900) * env(int(d * SR), 0.001, 0.03) * 0.5) * gain


def knock(gain=1.0):
    d = 0.14
    return (bp(noise(d), 300, 1400) * env(int(d * SR), 0.0005, 0.03) * 1.2 + np.sin(2 * np.pi * 190 * T(d)) * env(int(d * SR), 0.001, 0.04)) * gain


def stamp(gain=1.0):
    d = 0.35
    x = sine_sweep(120, 62, d, 18) * env(int(d * SR), 0.001, 0.07) * 1.1
    x += lp(noise(d), 2200) * env(int(d * SR), 0.0005, 0.025) * 0.9
    x += bp(noise(d), 180, 600) * env(int(d * SR), 0.002, 0.06) * 0.5
    return x * gain


def tickrun(dur, gain=1.0):
    out = np.zeros(int((dur + 0.1) * SR))
    t, k = 0.0, 0
    while t < dur:
        p = t / dur
        rate = 9 + 30 * np.sin(np.pi * min(1, p * 1.1)) ** 0.6   # speeds up, then settles
        c = click(3200, 0.01, 0.3) * (0.5 + 0.5 * rng.random())
        i = int(t * SR); out[i:i + len(c)] += c[:len(out) - i]
        t += 1 / rate; k += 1
    return out * gain


def flaprun(dur, gain=1.0):
    out = np.zeros(int((dur + 0.2) * SR))
    t = 0.0
    while t < dur:
        p = t / dur
        rate = 18 + 42 * np.sin(np.pi * min(1, p)) ** 0.5
        c = click(1800 + 1400 * rng.random(), 0.018, 0.6) * (0.4 + 0.6 * rng.random())
        i = int(t * SR); out[i:i + len(c)] += c[:len(out) - i]
        t += 1 / rate
    return out * gain


def flapstop(gain=1.0):
    out = np.zeros(int(0.35 * SR))
    c = click(1600, 0.03, 1.0) * 1.4; out[:len(c)] += c
    t = thud(0.25); out[:min(len(t), len(out))] += t[:len(out)]
    return out * gain


def pen(dur, gain=1.0):
    n = noise(dur)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * (9 + 5 * rng.random()) * T(dur) + rng.random() * 6)
    return bp(n, 2200, 7000) * am * env(len(n), 0.02, dur * 0.8) * 0.5 * gain


def cut(dur, gain=1.0):
    n = noise(dur)
    scrape = bp(n, 2500, 9000) * np.linspace(0.3, 1, len(n)) * env(len(n), 0.01, dur)
    snip_d = 0.09
    snip = (bp(noise(snip_d), 3500, 9000) * 1.5 + np.sin(2 * np.pi * 4300 * T(snip_d)) * 0.6) * env(int(snip_d * SR), 0.0004, 0.02)
    out = np.zeros(int((dur + snip_d) * SR)); out[:len(scrape)] += scrape * 0.6
    i = int(dur * SR) - int(0.02 * SR); out[i:i + len(snip)] += snip
    return out * gain


def rewind(dur, gain=1.0):
    w = sy.whoosh(dur, 0.8, 400, 6000)[::-1]
    tone = np.sin(2 * np.pi * np.cumsum(np.linspace(300, 1400, int(dur * SR))) / SR) * env(int(dur * SR), dur * 0.7, 0.05) * 0.12
    return (w * 0.8 + tone) * gain


def popsfx(n=1, step=0.1, gain=1.0):
    out = np.zeros(int((n * step + 0.2) * SR))
    for k in range(n):
        p = sy.pop(76 + (k * 3) % 9, 0.09) * 0.5
        i = int(k * step * SR); out[i:i + len(p)] += p
    return out * gain


def popup(n=1, step=0.1, gain=1.0):
    out = np.zeros(int((n * step + 0.3) * SR))
    for k in range(n):
        d = 0.14
        x = sy.sweep_lp(noise(d), 600, 7000) * env(int(d * SR), 0.03, 0.05) * 0.8
        i = int(k * step * SR); out[i:i + len(x)] += x * (0.6 + 0.4 * rng.random())
    return out * gain


def shot(gain=1.0):
    d = 0.4
    x = sine_sweep(150, 55, d, 22) * env(int(d * SR), 0.0008, 0.05) * 0.9
    x += lp(noise(d), 1500) * env(int(d * SR), 0.0004, 0.02) * 0.8
    return x * gain


def splat(gain=1.0):
    d = 0.5
    n = noise(d)
    wet = lp(n * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * T(d))), 1400) * env(len(n), 0.004, 0.12)
    t = thud(0.5); out = wet * 1.2; out[:len(t)] += t[:len(out)]
    return out * gain


def fold(gain=1.0):
    d = 0.3
    x = sy.sweep_lp(noise(d), 6000, 500) * env(int(d * SR), 0.02, 0.12) * 0.7
    t = thud(0.35); out = np.zeros(int(0.5 * SR)); out[:len(x)] += x; i = int(0.18 * SR); out[i:i + len(t)] += t[:len(out) - i]
    return out * gain


def tear(gain=1.0):
    return paperish(0.45, 800, 6000, 0.01, 0.2, crackle=6) * 1.2 * gain


def train(dur, gain=1.0):
    out = np.zeros(int((dur + 0.5) * SR))
    t = 0.0
    while t < dur:
        d = 0.09
        x = lp(noise(d), 900) * env(int(d * SR), 0.004, 0.03) * (0.8 if int(t * 7) % 2 else 0.5)
        i = int(t * SR); out[i:i + len(x)] += x[:len(out) - i]
        t += 1 / 7.0
    wd = 0.5
    whistle = (np.sin(2 * np.pi * 740 * T(wd)) + 0.6 * np.sin(2 * np.pi * 932 * T(wd))) * env(int(wd * SR), 0.05, 0.3) * 0.18
    out[:len(whistle)] += whistle
    return out * gain


def creak(gain=1.0):
    d = 0.6
    f = sine_sweep(210, 120, d, 3)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * T(d)))
    return (f * am * 0.25 + bp(noise(d), 400, 1600) * 0.3) * env(int(d * SR), 0.03, 0.3) * gain


def shuffle(dur, gain=1.0):
    out = np.zeros(int((dur + 0.2) * SR))
    for k in range(int(dur * 22)):
        x = paperish(0.06, 1200, 6000, 0.004, 0.02) * (0.3 + 0.7 * rng.random())
        i = int((k / 22 + rng.random() * 0.02) * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out * 0.6 * gain


def morse(text, gain=1.0, unit=0.055, f=700):
    seq = []
    for ch in text:
        if ch == ".": seq += [(1, 1), (0, 1)]
        elif ch == "-": seq += [(1, 3), (0, 1)]
        else: seq += [(0, 2)]
    out = np.zeros(int((sum(u for _, u in seq) * unit + 0.2) * SR))
    t = 0.0
    for on, u in seq:
        d = u * unit
        if on:
            x = np.sin(2 * np.pi * f * T(d)); r = int(0.004 * SR)
            x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
            i = int(t * SR); out[i:i + len(x)] += x * 0.35
        t += d
    return out * gain


def ding(gain=1.0):
    x = np.asarray(sy.bell(88, 0.9), dtype=np.float64)
    if x.ndim > 1: x = x.mean(0)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.4 * gain


def swell(dur, gain=1.0):
    d = dur + 1.4
    t = T(d)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((220, 0.5), (329.6, 0.35), (440, 0.3), (554.4, 0.15)))
    e = np.minimum(1, t / (dur * 0.7)) * np.exp(-np.maximum(0, t - dur * 0.7) / 0.5)
    return lp(x, 2500) * e * 0.18 * gain


def stitch(dur, gain=1.0):
    out = np.zeros(int((dur + 0.2) * SR))
    for k in range(int(dur * 9)):
        x = click(5000, 0.01) * 0.6
        z = paperish(0.07, 2500, 7000, 0.01, 0.03) * 0.35
        i = int(k / 9 * SR); out[i:i + len(x)] += x; j = i + int(0.03 * SR); out[j:j + len(z)] += z[:len(out) - j]
    return out * gain


def tug(gain=1.0):
    d = 0.25
    out = sy.sweep_lp(noise(d), 1500, 6000) * env(int(d * SR), 0.05, 0.05) * 0.6
    k = knock(0.3); out[:min(len(k), len(out))] += k[:len(out)]
    return out * gain


def note(gain=1.0):
    return (paperish(0.1, 900, 5000, 0.004, 0.03) * 0.9) * gain


def thread(dur, gain=1.0):
    n = noise(dur)
    return bp(n, 2000, 5500) * env(len(n), dur * 0.3, dur * 0.4) * 0.35 * gain


def flick(gain=1.0):
    return paperish(0.05, 1500, 7000, 0.002, 0.012) * 1.1 * gain


def strike(dur, gain=1.0):
    n = noise(dur)
    return bp(n, 900, 4500) * env(len(n), 0.03, dur * 0.6) * 0.9 * gain


def burst(dur, gain=1.0):
    out = np.zeros(int((dur + 0.3) * SR))
    for k in range(260):
        tt = (rng.random() ** 1.6) * dur
        x = click(5000 + 4000 * rng.random(), 0.008) * (0.2 + 0.4 * rng.random())
        i = int(tt * SR); out[i:i + len(x)] += x
    w = sy.whoosh(dur, 0.25, 600, 7000) * 0.6
    out[:len(w)] += w
    return out * gain


def crowd(dur, gain=1.0):
    d = dur
    n = noise(d)
    pink = lp(n, 700) + 0.4 * bp(n, 700, 2500)
    am = 0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * T(d)) * np.sin(2 * np.pi * 1.9 * T(d) + 1)
    e = np.minimum(1, T(d) / 0.8) * np.minimum(1, (d - T(d)) / 0.8)
    return pink * am * e * 0.35 * gain


def plop(gain=1.0):
    d = 0.16
    return (sine_sweep(170, 85, d, 30) * env(int(d * SR), 0.002, 0.04) + lp(noise(d), 800) * env(int(d * SR), 0.001, 0.02) * 0.6) * gain


def pierce(gain=1.0):
    out = sy.pop(84, 0.06) * 0.3; c = click(7000, 0.01) * 1.5; out[:len(c)] += c
    return out * gain


def slide(gain=1.0):
    d = 0.28
    return sy.sweep_lp(noise(d), 1200, 5500) * env(int(d * SR), 0.04, 0.09) * 0.7 * gain


def flip(gain=1.0):
    out = np.zeros(int(0.12 * SR))
    for k, b in ((0, 2600), (0.045, 3400)):
        c = click(b, 0.015, 0.4); i = int(k * SR); out[i:i + len(c)] += c
    return out * 0.8 * gain


def paper(gain=1.0):
    return paperish(0.16, 900, 6000, 0.01, 0.06, crackle=3) * gain


def whoosh(dur, gain=1.0):
    return sy.whoosh(dur, 0.55, 220, 4800) * 0.8 * gain


PENTA = [587.33, 659.26, 739.99, 880.00, 987.77, 1174.66, 1318.51, 1479.98]   # D major pentatonic, D5 ... F#6


def glass(step=0, gain=1.0, f=None):
    """short glass bell (0.34 s): FM with a carrier x1 and a modulator x3.5 that dies fast; `step` picks a note of PENTA"""
    f = f or PENTA[int(step) % len(PENTA)]
    d = 0.34
    t = T(d)
    x = np.sin(2 * np.pi * f * t + 2.6 * np.exp(-t * 16) * np.sin(2 * np.pi * f * 3.5 * t)) * env(len(t), 0.002, 0.075)
    x += 0.18 * np.sin(2 * np.pi * f * 2.0 * t) * env(len(t), 0.002, 0.04)
    return x * np.minimum(1, (d - t) / 0.03) * 0.6 * gain


def sweep(dur, gain=1.0):
    """soft rising whoosh for a scene change (the existing whoosh with a short duration and a higher band), quiet"""
    return sy.whoosh(dur, 0.45, 700, 6500) * 0.5 * gain


def keytick(gain=1.0):
    """one keyboard tick for a typed letter, about 8 dB under a glass note"""
    return click(3600 + 900 * rng.random(), 0.009, 0.35) * (0.6 + 0.4 * rng.random()) * 0.5 * gain


def lock(gain=1.0):
    out = np.zeros(int(0.14 * SR))
    c = click(2600, 0.02, 1.0) * 1.2
    out[:len(c)] += c
    s = np.sin(2 * np.pi * 1200 * T(0.06)) * env(int(0.06 * SR), 0.002, 0.02) * 0.35
    i = int(0.012 * SR)
    out[i:i + len(s)] += s
    return out * gain


def check(gain=1.0):
    """two glass notes a fifth apart, 0.09 s apart, going up (a ring closes)"""
    out = np.zeros(int(0.6 * SR))
    for k, f in ((0.0, 880.0), (0.09, 1318.51)):
        g = glass(f=f)
        i = int(k * SR)
        out[i:i + len(g)] += g[:len(out) - i]
    return out * gain


def drop(gain=1.0):
    """four quiet glass notes going down, 0.12 s apart (avatars sinking down the funnel)"""
    out = np.zeros(int(0.9 * SR))
    for k, f in enumerate((1479.98, 1174.66, 987.77, 880.0)):
        g = glass(f=f) * 0.5
        i = int(k * 0.12 * SR)
        out[i:i + len(g)] += g[:len(out) - i]
    return out * gain


def uiclick(gain=1.0):
    return sy.ui_click(2400, 1.0) * 0.5 * gain


def pad_bed(N, dur, opens=()):
    """D major add9 pad (D3 A3 E4 F#4): 3 saws per note detuned +-6 cents, low-passed at 900 Hz with a slow breathing;
    the filter opens a step (to 1.6 kHz over 4 s) at each time in `opens`"""
    raw = sum(sy.supersaw(sy.midi(m), N / SR, 3, 0.06) for m in (50, 57, 64, 66)) / 4
    lo, hi = lp(raw, 900), lp(raw, 1600)
    t = np.arange(N) / SR
    step = sum(np.clip((t - o) / 4, 0, 1) for o in opens) / max(1, len(opens)) if opens else 0
    x = lo * (1 - step) + hi * step
    x = x * (0.85 + 0.15 * np.sin(2 * np.pi * 0.09 * t + 0.6))
    return x * np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 0.8)


GEN = {
    "thud": lambda e: thud(e.get("gain", 1)), "knock": lambda e: knock(e.get("gain", 1)), "stamp": lambda e: stamp(e.get("gain", 1)),
    "slide": lambda e: slide(e.get("gain", 1)), "flip": lambda e: flip(e.get("gain", 1)), "tickrun": lambda e: tickrun(e["dur"], e.get("gain", 1)),
    "pen": lambda e: pen(e["dur"], e.get("gain", 1)), "rewind": lambda e: rewind(e["dur"], e.get("gain", 1)), "cut": lambda e: cut(e["dur"], e.get("gain", 1)),
    "pop": lambda e: popsfx(e.get("n", 1), e.get("step", 0.1), e.get("gain", 1)), "whoosh": lambda e: whoosh(e["dur"], e.get("gain", 1)),
    "flaprun": lambda e: flaprun(e["dur"], e.get("gain", 1)), "flapstop": lambda e: flapstop(e.get("gain", 1)), "paper": lambda e: paper(e.get("gain", 1)),
    "popup": lambda e: popup(e.get("n", 1), e.get("step", 0.1), e.get("gain", 1)), "shot": lambda e: shot(e.get("gain", 1)),
    "splat": lambda e: splat(e.get("gain", 1)), "fold": lambda e: fold(e.get("gain", 1)), "tear": lambda e: tear(e.get("gain", 1)),
    "train": lambda e: train(e["dur"], e.get("gain", 1)), "creak": lambda e: creak(e.get("gain", 1)), "shuffle": lambda e: shuffle(e["dur"], e.get("gain", 1)),
    "morse": lambda e: morse(e["text"], e.get("gain", 1)), "ding": lambda e: ding(e.get("gain", 1)), "swell": lambda e: swell(e["dur"], e.get("gain", 1)),
    "stitch": lambda e: stitch(e["dur"], e.get("gain", 1)), "tug": lambda e: tug(e.get("gain", 1)), "note": lambda e: note(e.get("gain", 1)),
    "thread": lambda e: thread(e["dur"], e.get("gain", 1)), "flick": lambda e: flick(e.get("gain", 1)), "strike": lambda e: strike(e["dur"], e.get("gain", 1)),
    "burst": lambda e: burst(e["dur"], e.get("gain", 1)), "crowd": lambda e: crowd(e["dur"], e.get("gain", 1)), "plop": lambda e: plop(e.get("gain", 1)),
    "pierce": lambda e: pierce(e.get("gain", 1)),
    "glass": lambda e: glass(e.get("step", 0), e.get("gain", 1)), "sweep": lambda e: sweep(e.get("dur", 0.34), e.get("gain", 1)),
    "type": lambda e: keytick(e.get("gain", 1)), "lock": lambda e: lock(e.get("gain", 1)), "check": lambda e: check(e.get("gain", 1)),
    "drop": lambda e: drop(e.get("gain", 1)), "click": lambda e: uiclick(e.get("gain", 1)),
}


HELP = {"thud": "gain", "knock": "gain", "stamp": "gain", "slide": "gain", "flip": "gain (card flip, 2 clicks)",
        "tickrun": "dur, gain (odometer)", "pen": "dur, gain (scratch)", "rewind": "dur, gain", "cut": "dur, gain (knife + snip)",
        "pop": "n, step, gain", "whoosh": "dur, gain", "flaprun": "dur, gain (split-flap clatter)", "flapstop": "gain",
        "paper": "gain", "popup": "n, step, gain (pop-up card)", "shot": "gain (soft paper pop)", "splat": "gain (ink)",
        "fold": "gain", "tear": "gain", "train": "dur, gain (chug + whistle)", "creak": "gain", "shuffle": "dur, gain",
        "morse": "text of dots/dashes/spaces, gain", "ding": "gain", "swell": "dur, gain (soft chord)", "stitch": "dur, gain",
        "tug": "gain", "note": "gain (banknote)", "thread": "dur, gain", "flick": "gain (calendar page)", "strike": "dur, gain",
        "burst": "dur, gain (sparkle)", "crowd": "dur, gain", "plop": "gain", "pierce": "gain",
        "glass": "step (0-7, D pentatonic), gain (FM bell)", "sweep": "dur (0.34), gain (soft scene-change whoosh)", "type": "gain (keyboard tick)",
        "lock": "gain (click + 1.2 kHz tone)", "check": "gain (two glass notes, a fifth up)", "drop": "gain (four glass notes down)",
        "click": "gain (button click)"}


def lufs(x, work):
    """integrated loudness and true peak of x as delivered: a 1-D signal is measured as dual mono"""
    tmp = work / "_measure.wav"
    wavfile.write(tmp, SR, np.vstack([x, x]).T.astype(np.float32) if x.ndim == 1 else x.astype(np.float32))
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tmp.unlink()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel")
    ap.add_argument("--events", default="data/sfx.json")
    ap.add_argument("--vo", default="audio/vo_edit.wav")
    ap.add_argument("--words", default="work/words_edit.json", help="film length = last word + --tail (when --dur is not given)")
    ap.add_argument("--dur", type=float)
    ap.add_argument("--tail", type=float, default=1.35)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--trim", default="", help="type=factor,... e.g. morse=0.55,swell=0.6")
    ap.add_argument("--vo-comp", default="acompressor=threshold=-24dB:ratio=2:attack=12:release=160:knee=6:makeup=1:detection=rms")
    ap.add_argument("--levels", default="-16,-25.5,-36", help="voice, sfx, drone LUFS before the final -14")
    ap.add_argument("--no-drone", action="store_true")
    ap.add_argument("--bed", default="drone", choices=["drone", "pad"], help="the bed under everything: the A drone (default) or a D major add9 pad")
    ap.add_argument("--drone-open", default="", help="times where the drone brightens a step, e.g. 58.9,85")
    ap.add_argument("--copy-to", default="hf/assets/audio/mix.wav")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for k in GEN: print(f"{k:10s} {HELP.get(k, '')}")
        return
    R = Path(a.reel); work = R / "work"; work.mkdir(exist_ok=True); (R / "audio").mkdir(exist_ok=True)
    events = json.loads((R / a.events).read_text(encoding="utf-8"))
    trim = {k: float(v) for k, v in (p.split("=") for p in a.trim.split(",") if p)}
    comp = work / "vo_comp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(R / a.vo), "-af", a.vo_comp, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le", str(comp)], check=True)
    _, vo = wavfile.read(comp); vo = vo.astype(np.float64)
    dur = a.dur or round((json.loads((R / a.words).read_text(encoding="utf-8"))["words"][-1]["t1"] + a.tail) * a.fps) / a.fps
    N = int(round(dur * SR))
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]

    sfx = np.zeros(N + SR); missing = set()
    for e in events:
        g = GEN.get(e["type"])
        if not g: missing.add(e["type"]); continue
        x = np.asarray(g(e), dtype=np.float64) * trim.get(e["type"], 1.0)
        if x.ndim > 1: x = x.mean(0)
        i = int(e["t"] * SR)
        if 0 <= i < len(sfx): sfx[i:i + len(x)] += x[:len(sfx) - i]
    sfx = sfx[:N]
    if missing: print("no generator for:", sorted(missing))

    t = np.arange(N) / SR
    if a.no_drone:
        drone = np.zeros(N)
    elif a.bed == "pad":
        drone = pad_bed(N, dur, [float(v) for v in a.drone_open.split(",") if v])
    else:   # A1 + E2 + A2, slow beating; optional brightening steps (an E3 comes in)
        drone = 0.6 * np.sin(2 * np.pi * 55 * t) + 0.35 * np.sin(2 * np.pi * 82.41 * t + 0.4) + 0.2 * np.sin(2 * np.pi * 110.3 * t)
        drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
        opens = [float(v) for v in a.drone_open.split(",") if v]
        step = sum(np.clip((t - o) / 4, 0, 1) for o in opens) / max(1, len(opens)) if opens else 0
        drone = drone + step * 0.25 * np.sin(2 * np.pi * 164.8 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * t))
        drone *= np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.8)

    hop = int(0.01 * SR)   # duck drone and sfx a little under the voice
    env_ = np.sqrt(np.convolve(vo ** 2, np.ones(hop * 4) / (hop * 4), mode="same"))
    pres = np.clip(env_ / (np.percentile(env_, 90) + 1e-9), 0, 1)
    k = int(0.15 * SR); pres = np.convolve(pres, np.ones(k) / k, mode="same")
    drone *= 1 - 0.45 * pres; sfx *= 1 - 0.25 * pres

    lv, ls, ld = (float(v) for v in a.levels.split(","))
    to = lambda x, target: x * 10 ** ((target - lufs(x, work)[0]) / 20) if np.any(x) else x
    vo_, sfx_, drone_ = to(vo, lv), to(sfx, ls), to(drone, ld)
    mix = hp(vo_ + sfx_ + drone_, 30)
    pre, ceil = -14.0, -1.5
    for _ in range(6):
        y = sy.limiter(np.vstack([to(mix, pre)] * 2), ceil)[0]
        I, tp = lufs(y, work)
        if tp <= -1.0 and abs(I + 14) <= 0.15: break
        pre += -14 - I
        if tp > -1.0: ceil -= 0.3
    out = R / "audio" / "mix.wav"
    wavfile.write(out, SR, np.vstack([y, y]).T.astype(np.float32))
    if a.copy_to:
        (R / a.copy_to).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(out, R / a.copy_to)
    g = 10 ** ((pre - lufs(mix, work)[0]) / 20)
    for name, x in (("vo", vo_), ("sfx", sfx_), ("drone", drone_)):
        wavfile.write(R / "audio" / f"stem_{name}.wav", SR, (x * g).astype(np.float32))
    print(f"mix: {I:.2f} LUFS, true peak {tp:.2f} dBTP, {dur:.3f} s, {len(events)} events -> {out}")


if __name__ == "__main__":
    main()
