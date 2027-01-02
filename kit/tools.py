#!/usr/bin/env python3
"""What is here to do the job well. Installs nothing: show the user what is missing and let them choose."""
import importlib.util, shutil, sys
from pathlib import Path
MAC = sys.platform == 'darwin'
have = lambda *c: any(shutil.which(x) for x in c)
mod = lambda m: importlib.util.find_spec(m) is not None
app = lambda *n: MAC and any((d / f'{x}.app').exists() for x in n for d in (Path('/Applications'), Path.home() / 'Applications'))   # a Mac app is not on the PATH
BREW = have('brew')
PIP = 'python3 -m pip install --user '
def browser(): return have('google-chrome', 'chromium', 'chromium-browser') or app('Google Chrome', 'Chromium', 'Microsoft Edge', 'Brave Browser')
TOOLS = [   # name, what it is for, is it here, how to get it
    ('browser', 'look at your own work and real examples', browser(), 'brew install --cask google-chrome' if BREW else 'install Chrome or Chromium'),
    ('rembg', 'cut a photo out of its background', mod('rembg') or have('rembg'), 'pipx install "rembg[cpu,cli]"'),
    ('images', 'crop, resize, combine images (ImageMagick or Pillow)', have('magick', 'convert') or mod('PIL'), 'brew install imagemagick' if BREW else PIP + 'pillow'),
    ('pdf', 'read PDFs (pdftotext or pypdf)', have('pdftotext') or mod('pypdf'), 'brew install poppler' if BREW else PIP + 'pypdf'),
    ('ffmpeg', 'video and audio', have('ffmpeg'), 'brew install ffmpeg' if BREW else 'install ffmpeg'),
]
if __name__ == '__main__':
    for name, what, ok, how in TOOLS: print(f"{'have   ' if ok else 'MISSING'} {name}: {what}" + ('' if ok else f'   -> {how}'))
    print('Also yours: web search and page reading, if your agent has them; connected services; helpers.')
    print('A job that needs a MISSING one: ask the user first, with the command above. Install it only after their yes, never with sudo.')
