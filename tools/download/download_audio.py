"""Download only the audio of Instagram reels/posts into temp/.

usage: python tools/download/download_audio.py <url> [<url> ...] [--format mp3|m4a|wav] [--cookies cookies.txt]
       (no URL: the script asks for one)
  mp3  192 kbps (default)
  m4a  Instagram's own AAC track, copied without re-encoding
  wav  uncompressed, for editing
"""
import sys

from common import ask_urls, audio_opts, parser, run

p = parser('Download reel audio into temp/.')
p.add_argument('--format', choices=['mp3', 'm4a', 'wav'], default='mp3', help='audio format (default: mp3)')
args = p.parse_args()

sys.exit(run(ask_urls(args.urls), audio_opts(args.format), args.cookies))
