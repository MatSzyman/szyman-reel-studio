"""Download LinkedIn posts into temp/: the video (or only its audio) and the post text; image posts save their images.

usage: python tools/download/download_linkedin.py <url> [<url> ...] [--audio [mp3|m4a|wav]] [--subs]
       (no URL: the script asks for one)
  default   "<author> [<post id>].mp4" plus a .txt with the author, date, link and post text
  --audio   audio only instead of the video (mp3 unless a format is given)
  --subs    also save LinkedIn's captions (.vtt) when the post has them
Posts without a video save their images instead (800 px wide, the largest size LinkedIn serves publicly).
Public posts need no login, so no cookies are used here.
"""
import html
import json
import os
import re
import sys

import yt_dlp
from yt_dlp.utils import mimetype2ext, sanitize_filename

from common import TEMP, ask_urls, audio_opts, parser, report, saver


def parse_post(page):
    """Author, date, text, image URLs and whether there is a video, from a public post page."""
    post = {'author': None, 'date': None, 'text': None, 'images': [], 'video': '<video' in page}
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        # image posts carry "author", video posts "creator"
        person = d.get('author') or d.get('creator') or {}
        if isinstance(person, list):
            person = person[0] if person else {}
        if isinstance(person, dict):
            post['author'] = post['author'] or person.get('name')
        post['date'] = post['date'] or d.get('datePublished')
        post['text'] = post['text'] or d.get('articleBody') or d.get('description')
        post['video'] = post['video'] or d.get('@type') == 'VideoObject'
    if not post['text']:
        m = re.search(r'<meta property="og:description" content="([^"]*)"', page)
        post['text'] = html.unescape(m.group(1)) if m else None
    gallery = re.search(r'data-test-id="feed-images-content"(.*?)</ul>', page, re.S)
    if gallery:
        post['images'] = [html.unescape(u) for u in re.findall(r'data-delayed-url="([^"]+)"', gallery.group(1))]
    return post


def download_post(url, args, fetcher):
    """Save one post. Returns the saved file paths; raises on failure."""
    # fetch through yt-dlp's networking: with other headers LinkedIn serves a different page without the post markup
    page = fetcher.urlopen(url).read().decode('utf-8', 'replace')
    post = parse_post(page)
    m = re.search(r'\d{15,}', url)
    base = os.path.join(TEMP, sanitize_filename(f"{post['author'] or 'LinkedIn'} [{m.group() if m else 'post'}]"))
    kind = 'video' if post['video'] else f"{len(post['images'])} image(s)" if post['images'] else 'text only'
    print(f"[linkedin] {post['author']}, {(post['date'] or '')[:10]}: {kind}", flush=True)
    saved = []

    if post['video']:
        opts = {'outtmpl': base + '.%(ext)s', 'post_hooks': [saver(saved)], 'no_warnings': True}
        if args.audio:
            opts |= audio_opts(args.audio, base + '.%(ext)s')
        else:
            opts['format'] = 'best'  # LinkedIn serves single MP4 files with the audio inside
        if args.subs:
            opts |= {'writesubtitles': True, 'subtitleslangs': ['all']}
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
    elif args.audio:
        raise ValueError('this post has no video, so there is no audio to take')
    else:
        for i, img in enumerate(post['images'], 1):
            resp = fetcher.urlopen(img)
            ext = mimetype2ext(resp.headers.get('Content-Type', '').split(';')[0]) or 'jpg'
            path = f'{base}_{i}.{ext}' if len(post['images']) > 1 else f'{base}.{ext}'
            with open(path, 'wb') as f:
                f.write(resp.read())
            saved.append(path)

    if post['text']:
        path = base + '.txt'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"{post['author'] or ''}, {(post['date'] or '')[:10]}\n{url}\n\n{post['text'].strip()}\n")
        saved.append(path)
    return saved


p = parser('Download LinkedIn posts into temp/.', cookies=False)
p.add_argument('--audio', nargs='?', const='mp3', choices=['mp3', 'm4a', 'wav'], help='audio only (default format: mp3)')
p.add_argument('--subs', action='store_true', help="also save LinkedIn's captions (.vtt)")
args = p.parse_args()

os.makedirs(TEMP, exist_ok=True)
saved, failed = [], []
with yt_dlp.YoutubeDL({'quiet': True}) as fetcher:
    for url in ask_urls(args.urls):
        try:
            saved += download_post(url, args, fetcher)
        except yt_dlp.utils.DownloadError:
            failed.append(url)  # yt-dlp has already printed the reason
        except Exception as e:
            print(f'ERROR: {url}: {e}')
            failed.append(url)
sys.exit(report(saved, failed))
