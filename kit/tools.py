#!/usr/bin/env python3
"""What is here to do the job well. Installs nothing: show the user what is missing and let them choose."""
import importlib.util, shutil
have = lambda *c: any(shutil.which(x) for x in c)
mod = lambda m: importlib.util.find_spec(m) is not None
TOOLS = [
    ('browser: look at your own work and real examples', have('google-chrome', 'chromium', 'chromium-browser'), 'install Chrome or Chromium'),
    ('cut a photo out of its background (rembg)', mod('rembg') or have('rembg'), 'pip install "rembg[cpu,cli]"'),
    ('crop, resize, combine images (ImageMagick or Pillow)', have('magick', 'convert') or mod('PIL'), 'pip install pillow'),
    ('read PDFs (pdftotext)', have('pdftotext'), 'install poppler-utils'),
    ('video and audio (ffmpeg)', have('ffmpeg'), 'install ffmpeg'),
]
if __name__ == '__main__':
    for what, ok, how in TOOLS: print(f"{'have   ' if ok else 'MISSING'} {what}" + ('' if ok else f'   -> {how}'))
    print('Also yours: web search and page reading, if your agent has them; connected services; helpers.')
    print('A job that needs a MISSING one: ask the user which to install, with the command above. Never install it yourself.')
