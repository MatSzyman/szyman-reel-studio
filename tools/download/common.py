"""Shared yt-dlp setup for the download scripts in this folder.

Paths resolve from this file, not the current directory, so the scripts run from anywhere.
Everything is saved to <repo>/temp (gitignored). Instagram usually needs a logged-in session: export a
cookies.txt from the browser and put it next to these scripts (tools/download/cookies.txt, gitignored)
or pass --cookies <path>.
"""
import argparse
import os
import sys

import yt_dlp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEMP = os.path.join(ROOT, 'temp')
WORK = os.path.join(TEMP, '.work')
COOKIES = os.path.join(HERE, 'cookies.txt')
# "<title> [<id>].<ext>": the id keeps reels from one account (all titled "Video by <user>") from overwriting each other
OUTTMPL = os.path.join(TEMP, '%(title).80B [%(id)s].%(ext)s')

# titles carry emoji; a cp1250 console would crash on print
sys.stdout.reconfigure(errors='replace')
sys.stderr.reconfigure(errors='replace')


def parser(description, cookies=True):
    """Argument parser with the URL list (and --cookies unless cookies=False)."""
    p = argparse.ArgumentParser(description=description)
    p.add_argument('urls', nargs='*', help='post / reel URLs (none: the script asks for them)')
    if cookies:
        p.add_argument('--cookies', default=COOKIES, help='cookies.txt of a logged-in session (default: tools/download/cookies.txt)')
    return p


def ask_urls(urls):
    """URLs from the command line, or typed in when the script is started without any."""
    return urls or input('URL(s), separated by spaces: ').split()


def audio_opts(codec, outtmpl=OUTTMPL):
    """yt-dlp options for audio only, converted to codec (mp3 / m4a / wav).

    The source is downloaded and converted inside temp/.work. The conversion deletes its source file, so doing it
    in temp/ would delete a video or audio file saved there earlier under the same name. saver() moves the result out.
    """
    return {
        'outtmpl': {'default': os.path.join(WORK, os.path.basename(outtmpl)), 'subtitle': outtmpl},
        'format': 'bestaudio/best',
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': codec, 'preferredquality': '192'}],
    }


def saver(saved):
    """yt-dlp post hook: moves a finished file from temp/.work into temp/ and records its path in saved."""
    def hook(path):
        if os.path.dirname(os.path.abspath(path)) == WORK:
            dst = os.path.join(TEMP, os.path.basename(path))
            os.replace(path, dst)
            path = dst
        saved.append(path)
    return hook


def run(urls, opts, cookies=None):
    """Download each URL with the given yt-dlp options. Returns the exit code (1 if any URL failed)."""
    os.makedirs(TEMP, exist_ok=True)
    saved, failed = [], []
    opts = {
        'outtmpl': OUTTMPL,
        'post_hooks': [saver(saved)],  # final path of each file, after merging / audio extraction
        **opts,
    }
    if cookies and os.path.exists(cookies):
        opts['cookiefile'] = cookies
    elif cookies:
        print(f'No cookies file at {cookies}, downloading without a login (Instagram may refuse).')

    with yt_dlp.YoutubeDL(opts) as ydl:
        for url in urls:
            try:
                ydl.download([url])
            except yt_dlp.utils.DownloadError:
                failed.append(url)  # yt-dlp has already printed the reason
    return report(saved, failed)


def report(saved, failed):
    """Print what was saved and what failed. Returns the exit code (1 if anything failed)."""
    print()
    for f in saved:
        print('saved ', f)
    for url in failed:
        print('FAILED', url)
    return 1 if failed else 0
