"""Download Instagram reels/posts as MP4 (best video + best audio, merged) into temp/.

usage: python tools/download/download_video.py <url> [<url> ...] [--cookies cookies.txt]
       (no URL: the script asks for one)
"""
import sys

from common import ask_urls, parser, run

args = parser('Download reels as MP4 into temp/.').parse_args()

sys.exit(run(ask_urls(args.urls), {
    'format': 'bestvideo*+bestaudio/best',
    'merge_output_format': 'mp4',
}, args.cookies))
