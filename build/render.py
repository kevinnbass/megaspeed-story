#!/usr/bin/env python3
"""Draw the pictures under slides/ from the slide pages under src/slides/.

    python3 build/render.py          all 28 pictures
    python3 build/render.py 3 7      slides 3 and 7 only

Needs Playwright and its Chromium (pip install playwright; playwright install chromium).

The pictures are what a browser without scripts is shown and what a link preview shows. Each is its slide page, served from this
repository over a local address so that the typeface files load, and drawn at twice its size: the wide drawing 1440 by 900, the
narrow one 390 wide and as tall as its page. Letters are set at their own widths (font hinting off), as phones, Macs and Windows
set them. Another machine's browser may write other bytes for the same picture; build/check.py compares the slides themselves.
"""
import socket, subprocess, sys, time
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent


def main():
    only = [int(a) for a in sys.argv[1:]]
    from playwright.sync_api import sync_playwright
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', str(TOP)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = 0
    try:
        time.sleep(1.0)
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--font-render-hinting=none'])
            for kind, w, h in (('desktop', 1440, 900), ('phone', 390, 844)):
                pg = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2).new_page()
                for f in sorted((TOP / 'src/slides').glob(f'*.{kind}.html')):
                    if only and int(f.name[:2]) not in only: continue
                    pg.goto(f'http://127.0.0.1:{port}/src/slides/{f.name}', wait_until='load'); pg.evaluate('document.fonts.ready.then(() => 1)'); pg.wait_for_timeout(250)
                    faces = pg.evaluate('[...document.fonts].filter(x => x.status === "loaded").length'); assert faces, 'no typeface file loaded for ' + f.name
                    W, H = pg.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]')
                    assert W <= w and (kind == 'phone' or H <= h), (f.name, 'does not fit its frame', W, H)
                    pg.screenshot(path=str(TOP / 'slides' / f.name.replace('.html', '.png')), full_page=(kind == 'phone')); n += 1
            b.close()
    finally:
        srv.terminate(); srv.wait(timeout=5)
    print('pictures drawn', n)


if __name__ == '__main__':
    main()
