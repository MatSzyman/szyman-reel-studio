"""One contact sheet from a folder of HyperFrames snapshots (frame-NN-at-<t>s.png), each tile labelled with its time.
`npx hyperframes snapshot` splits its own sheet into pages of 9 frames; the studio's review is ONE board.

usage: python tools/sheet.py <snapshot dir> <out.png|jpg> [--cols 6] [--scale 0.25]
"""
import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--cols', type=int, default=6)
ap.add_argument('--scale', type=float, default=0.25)
a = ap.parse_args()

NAME = re.compile(r'^frame-(\d+)-at-([-0-9.eE+]+)s\.png$')
frames = sorted((int(m[1]), float(m[2]), p) for p in Path(a.src).iterdir() if (m := NAME.match(p.name)))
if not frames:
    raise SystemExit(f'no frame-NN-at-<t>s.png in {a.src}')
first = Image.open(frames[0][2])
tw, th = round(first.width * a.scale), round(first.height * a.scale)
pad, cap = 10, 22
cols = min(a.cols, len(frames))
rows = -(-len(frames) // cols)
sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + cap + pad) + pad), (13, 13, 15))
draw = ImageDraw.Draw(sheet)
font = ImageFont.load_default()   # bitmap font: Pillow's FreeType text crashes on this machine (Pillow 9.5)
for k, (_, t, p) in enumerate(frames):
    x, y = pad + (k % cols) * (tw + pad), pad + (k // cols) * (th + cap + pad)
    sheet.paste(Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
    draw.text((x, y + th + 5), f'{t:.2f} s', fill=(204, 204, 204), font=font)
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
sheet.save(a.out)
print(f'sheet -> {a.out} ({len(frames)} frames)')
