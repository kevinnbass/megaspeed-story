#!/usr/bin/env python3
"""Check the built pages in a browser, as served from this repository over a local address.

    python3 build/check.py <folder for the captures> [fidelity|behaviour|frames|narrow|plain|all]

Needs Playwright with its Chromium and Pillow (pip install playwright pillow; playwright install chromium). About five minutes
for "all". It writes report_<mode>.json and pictures into the folder; read the report and open the pictures.

fidelity   each live slide, drawn to its end, against its own page under src/slides drawn by the same browser at the same size,
           element by element: the same elements, the same words, and how far any element's box moved (a line that wraps
           differently moves a box by a line). Two planted changes must be seen (a larger headline; one changed word). It is run
           twice: with letters at their own widths, as phones, Macs and Windows set type, and with letter widths rounded to whole
           pixels, as some browsers set served typefaces. A share of differing pixels would prove nothing here: a changed word did
           not move it.
behaviour  keys, buttons, the contents sheet, a slide's "Next" line, the address, the line of progress, the snap
frames     five moments of a slide's entrance, for a few slides, as strips to look at
narrow     the narrow page scrolled to its end: every part entered, no sideways overflow, strips of the first screens
plain      the page without scripts, with reduced motion, and as it would be printed
"""
import json, subprocess, sys, time, socket
from pathlib import Path
from PIL import Image
if len(sys.argv) < 2: sys.exit(__doc__)
site = Path(__file__).resolve().parent.parent; out = Path(sys.argv[1]); what = sys.argv[2] if len(sys.argv) > 2 else 'all'
out.mkdir(parents=True, exist_ok=True)
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', str(site)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
rep = {}
STATE = '''() => ({y: Math.round(scrollY), h: innerHeight, where: document.querySelector('#nav .where').textContent, hash: location.hash, step: document.body.dataset.step,
  on: [...document.querySelectorAll('.slide.on')].map(s => s.id), prog: document.querySelector('#prog i').style.width, toc: document.getElementById('toc').classList.contains('on')})'''
SETTLED = '''() => [...document.querySelectorAll('.slide')].map(s => { const st = s.querySelector(matchMedia('(min-width: 900px)').matches && !document.documentElement.classList.contains('fp') ? '.stage.d' : '.stage.p');
  const us = st._u || []; return [s.id, us.length, us.filter(u => u.classList.contains('in')).length]; })'''

def page_for(b, w, h, scale=1, **kw):
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale, **kw); pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append('page error: ' + str(e)[:200]))
    pg.on('requestfailed', lambda r: errs.append('failed ' + r.url[-60:]))
    return pg, errs

GEOM = """(root) => { const o = root.getBoundingClientRect(), out = [], w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
  for (let e = w.nextNode(); e; e = w.nextNode()) { const tag = e.tagName.toLowerCase(); if (tag === 'style' || tag === 'script') continue;
    const r = e.getBoundingClientRect(); out.push([tag, r.x - o.x, r.y - o.y, r.width, r.height, (e.getAttribute('class') || '').slice(0, 40), (e.childElementCount ? '' : e.textContent.trim().slice(0, 40))]); }
  return {rows: out, text: root.textContent.replace(/\\s+/g, ' ').trim(), size: [o.width, o.height]}; }"""
LIVE_ROOT = "document.querySelector('#s%d .stage.%s').shadowRoot.querySelector('.ms-body')"
BIGGER_H1 = """(h) => { h.style.fontSize = (parseFloat(getComputedStyle(h).fontSize) + 6) + 'px'; }"""
OTHER_WORD = """(h) => { h.style.fontSize = ''; h.dataset.was = h.innerHTML; h.innerHTML = h.innerHTML.replace('board', 'broad'); }"""
PUT_BACK = """(h) => { h.innerHTML = h.dataset.was; delete h.dataset.was; }"""

def geometry(ref, live):
    """element by element: the slide's own page against the live slide, both drawn by this browser at the same size.
    A line that wraps differently moves a height or a top by a line (14 px or more); letter advances move a left or a width by a little."""
    r, l = ref['rows'], live['rows']
    res = {'elements': (len(r), len(l)), 'same_tags': [x[0] for x in r] == [x[0] for x in l], 'same_text': ref['text'] == live['text'], 'size': (ref['size'], live['size'])}
    if not res['same_tags']: return res
    d = [[abs(x[k] - y[k]) for k in (1, 2, 3, 4)] for x, y in zip(r, l)]
    # not judged: parts that draw nothing (defs, markers: no box on either side); the width of the "Next" line, which the live page ends with an arrow
    drawn = [i for i in range(len(r)) if r[i][3] or r[i][4] or l[i][3] or l[i][4]]
    bad = [(i, d[i]) for i in drawn if d[i][1] >= 3 or d[i][3] >= 3 or d[i][0] >= 8 or (d[i][2] >= 8 and not l[i][5].startswith('next'))]
    res['largest_move_px'] = dict(zip(('left', 'top', 'width', 'height'), [round(max(d[i][k] for i in drawn if not (k == 2 and l[i][5].startswith('next'))), 2) for k in range(4)]))
    res['next_line_wider_px'] = [round(l[i][3] - r[i][3], 1) for i in drawn if l[i][5].startswith('next')]
    res['moved'] = len(bad); res['moved_first'] = [(l[i][0], l[i][5], l[i][6], [round(q, 1) for q in r[i][1:5]], [round(q, 1) for q in l[i][1:5]]) for i, v in bad[:8]]
    return res

def fidelity(b, base, tag, shots):
    rep = {}
    res = {}; refs = {}
    for kind, (w, h) in (('desktop', (1440, 900)), ('phone', (390, 844))):      # the slides' own pages
        pg, errs = page_for(b, w, h, 2)
        for i in range(1, 15):
            pg.goto(base + f'src/slides/{i:02d}.{kind}.html', wait_until='load'); pg.evaluate('document.fonts.ready.then(() => 1)'); pg.wait_for_timeout(150)
            refs[(i, kind)] = pg.evaluate(GEOM, pg.evaluate_handle('document.body'))
        pg.context.close()
    pg, errs = page_for(b, 1488, 978, 2); pg.goto(base, wait_until='load'); pg.evaluate('document.fonts.ready.then(() => 1)'); pg.wait_for_timeout(600)
    rep['fonts_wide'] = pg.evaluate('[...document.fonts].map(f => f.family + " " + f.weight + " " + f.status)')
    rep['kd'] = pg.evaluate('getComputedStyle(document.documentElement).getPropertyValue("--kd")')
    for i in range(1, 15):
        pg.evaluate(f'document.getElementById("s{i}").scrollIntoView({{block: "start"}})'); pg.wait_for_timeout(3300)
        if shots: pg.locator(f'#s{i} .fit.d').screenshot(path=str(out / f'live_{i:02d}.desktop.png'))
        res[f'{i:02d}.desktop'] = geometry(refs[(i, 'desktop')], pg.evaluate(GEOM, pg.evaluate_handle(LIVE_ROOT % (i, 'd'))))
        if i == 3:      # controls: a larger headline must move elements, a changed word must change the text
            h1 = pg.evaluate_handle(LIVE_ROOT % (3, 'd') + ".querySelector('h1')")
            pg.evaluate(BIGGER_H1, h1); pg.wait_for_timeout(200)
            c = geometry(refs[(3, 'desktop')], pg.evaluate(GEOM, pg.evaluate_handle(LIVE_ROOT % (3, 'd')))); rep['control_headline_6px_larger'] = {'moved': c.get('moved'), 'largest_move_px': c.get('largest_move_px')}
            pg.evaluate(OTHER_WORD, h1); pg.wait_for_timeout(200)
            c = geometry(refs[(3, 'desktop')], pg.evaluate(GEOM, pg.evaluate_handle(LIVE_ROOT % (3, 'd')))); rep['control_one_word_changed'] = {'same_text': c['same_text'], 'moved': c.get('moved')}
            pg.evaluate(PUT_BACK, h1)
    rep['wide_errors'] = errs
    pg, errs = page_for(b, 390, 844, 2); pg.goto(base + 'm/', wait_until='load'); pg.evaluate('document.fonts.ready.then(() => 1)'); pg.wait_for_timeout(600)
    rep['kp'] = pg.evaluate('getComputedStyle(document.documentElement).getPropertyValue("--kp")')
    for i in range(1, 15):
        pg.evaluate(f'document.getElementById("s{i}").scrollIntoView({{block: "start"}})'); pg.wait_for_timeout(300)
        hh = pg.evaluate(f'document.querySelector("#s{i} .fit.p").getBoundingClientRect().height'); y = 0
        while y < hh: pg.evaluate(f'window.scrollBy(0, 500)'); pg.wait_for_timeout(250); y += 500
        pg.wait_for_timeout(2300)
        if shots: pg.locator(f'#s{i} .fit.p').screenshot(path=str(out / f'live_{i:02d}.phone.png'))
        res[f'{i:02d}.phone'] = geometry(refs[(i, 'phone')], pg.evaluate(GEOM, pg.evaluate_handle(LIVE_ROOT % (i, 'p'))))
    rep['narrow_errors'] = errs; rep['fidelity'] = res
    rep['fidelity_sum'] = {'slides': len(res), 'same_tags': sum(1 for v in res.values() if v['same_tags']), 'same_text': sum(1 for v in res.values() if v['same_text']),
                           'with_moved_elements': sorted(k for k, v in res.items() if v.get('moved')),
                           'largest_move_px': {k: max(v['largest_move_px'][k] for v in res.values() if 'largest_move_px' in v) for k in ('left', 'top', 'width', 'height')}}
    return rep

try:
    time.sleep(1.0)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        # A headless browser sets served faces with letter advances rounded to whole pixels unless hinting is off; phones, Macs and Windows
        # set them at their own widths. So everything here is drawn with hinting off, and fidelity is measured a second time with it on.
        b = p.chromium.launch(args=['--font-render-hinting=none']); base = f'http://127.0.0.1:{port}/'
        if what in ('fidelity', 'all'):
            rep['letters_at_their_own_widths'] = fidelity(b, base, 'own', True)
            b2 = p.chromium.launch(); rep['letters_at_whole_pixel_widths'] = fidelity(b2, base, 'whole', False); b2.close()
        if what in ('behaviour', 'all'):
            pg, errs = page_for(b, 1440, 900); pg.goto(base, wait_until='load'); pg.wait_for_timeout(900); log = [('load', pg.evaluate(STATE))]
            for i in range(13): pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(1100)
            log.append(('13 x ArrowDown', pg.evaluate(STATE)))
            pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(600); log.append(('one more at the end', pg.evaluate(STATE)))
            pg.keyboard.press('Home'); pg.wait_for_timeout(2600); log.append(('Home', pg.evaluate(STATE)))
            pg.click('#nav .next'); pg.wait_for_timeout(1100); log.append(('next button', pg.evaluate(STATE)))
            pg.keyboard.press('PageDown'); pg.wait_for_timeout(1100); pg.keyboard.press(' '); pg.wait_for_timeout(1100); log.append(('PageDown, space', pg.evaluate(STATE)))
            pg.click('#nav .prev'); pg.wait_for_timeout(1100); log.append(('prev button', pg.evaluate(STATE)))
            pg.evaluate('''() => document.querySelector('#s3 .stage.d').shadowRoot.querySelector('.next').click()'''); pg.wait_for_timeout(1100); log.append(('click the Next line of slide 3', pg.evaluate(STATE)))
            pg.click('#nav .menu'); pg.wait_for_timeout(500); log.append(('contents open', pg.evaluate(STATE))); pg.screenshot(path=str(out / 'wide_contents.png'))
            pg.click('#toc a[href="#s9"]'); pg.wait_for_timeout(1300); log.append(('contents: slide 9', pg.evaluate(STATE)))
            pg.click('#nav .menu'); pg.wait_for_timeout(300); pg.keyboard.press('Escape'); pg.wait_for_timeout(400); log.append(('contents closed by Escape', pg.evaluate(STATE)))
            pg.mouse.move(700, 450); pg.mouse.wheel(0, 500); pg.wait_for_timeout(1500); log.append(('one wheel turn down', pg.evaluate(STATE)))
            pg.goto(base + '#s14', wait_until='load'); pg.wait_for_timeout(1200); log.append(('address ends #s14', pg.evaluate(STATE)))
            pg.set_viewport_size({'width': 800, 'height': 900}); pg.wait_for_timeout(900); log.append(('window narrowed to 800', pg.evaluate(STATE))); rep['narrowed_settled'] = pg.evaluate(SETTLED)[-2:]
            pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(1500); log.append(('window widened again', pg.evaluate(STATE)))
            rep['behaviour'] = log; rep['behaviour_errors'] = errs
        if what in ('frames', 'all'):
            pg, errs = page_for(b, 1440, 900); pg.goto(base, wait_until='load'); pg.wait_for_timeout(1500)
            for i in (1, 2, 4, 7, 10, 14):
                if i == 1: pg.goto(base + '#s2', wait_until='load'); pg.wait_for_timeout(800); pg.evaluate('document.getElementById("s1").scrollIntoView({block: "start"})')
                else: pg.evaluate(f'document.getElementById("s{i - 1}").scrollIntoView({{block: "start"}})'); pg.wait_for_timeout(700); pg.evaluate(f'document.getElementById("s{i}").scrollIntoView({{block: "start"}})')
                shots = []; t0 = time.time()
                for ms in (250, 600, 1000, 1500, 2900):
                    pg.wait_for_timeout(max(0, ms - int((time.time() - t0) * 1000))); f = out / f'frame_{i:02d}_{ms}.png'; pg.screenshot(path=str(f)); shots.append(Image.open(f).convert('RGB').resize((720, 450), Image.LANCZOS))
                sheet = Image.new('RGB', (720 * 3 + 20, 450 * 2 + 10), (90, 90, 90))
                for j, im in enumerate(shots): sheet.paste(im, ((j % 3) * 730, (j // 3) * 460))
                sheet.save(out / f'strip_wide_{i:02d}.png')
            rep['frames_errors'] = errs
        if what in ('narrow', 'all'):
            pg, errs = page_for(b, 390, 844, 2); pg.goto(base, wait_until='load'); shots = []
            for ms in (200, 700, 1800): pg.wait_for_timeout(ms if ms == 200 else 600); f = out / f'narrow_top_{ms}.png'; pg.screenshot(path=str(f)); shots.append(Image.open(f).convert('RGB'))
            rep['narrow_start'] = pg.evaluate(STATE); before = pg.evaluate(SETTLED)
            for k in range(3): pg.evaluate('window.scrollBy(0, 640)'); pg.wait_for_timeout(450); f = out / f'narrow_scroll_{k}.png'; pg.screenshot(path=str(f)); shots.append(Image.open(f).convert('RGB'))
            sheet = Image.new('RGB', (len(shots) * 790, shots[0].size[1]), (90, 90, 90))
            for j, im in enumerate(shots): sheet.paste(im, (j * 790, 0))
            sheet.save(out / 'strip_narrow.png')
            hgt = pg.evaluate('document.documentElement.scrollHeight'); y = pg.evaluate('scrollY')
            while y < hgt: pg.evaluate('window.scrollBy(0, 600)'); pg.wait_for_timeout(120); y += 600
            pg.wait_for_timeout(1500); after = pg.evaluate(SETTLED)
            rep['narrow_units_before'] = before[:3]; rep['narrow_units_not_entered_after_scroll'] = [r for r in after if r[1] != r[2]]; rep['narrow_units_total'] = sum(r[1] for r in after)
            rep['narrow_end'] = pg.evaluate(STATE)
            rep['narrow_heights'] = pg.evaluate('''() => [...document.querySelectorAll('.fit.p')].map(f => Math.round(f.getBoundingClientRect().height))''')
            rep['narrow_overflow'] = pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
            pg.evaluate('window.scrollTo(0, 3000)'); pg.wait_for_timeout(500); pg.click('#nav .menu'); pg.wait_for_timeout(500); pg.screenshot(path=str(out / 'narrow_contents.png'))
            pg.click('#toc a[href="#s14"]'); pg.wait_for_timeout(900); rep['narrow_contents_14'] = pg.evaluate(STATE); pg.screenshot(path=str(out / 'narrow_s14.png'))
            rep['narrow_page_errors'] = errs
            for w in (360, 430):
                pg, errs = page_for(b, w, 800, 2); pg.goto(base, wait_until='load'); pg.wait_for_timeout(1800); pg.screenshot(path=str(out / f'narrow_{w}.png'))
                rep[f'narrow_{w}'] = pg.evaluate('[getComputedStyle(document.documentElement).getPropertyValue("--kp"), document.documentElement.scrollWidth, Math.round(document.querySelector("#s1 .fit.p").getBoundingClientRect().width)]')
            pg, errs = page_for(b, 1440, 900); pg.goto(base + 'm/', wait_until='load'); pg.wait_for_timeout(1800); pg.screenshot(path=str(out / 'held_page_on_wide.png')); rep['held_on_wide'] = pg.evaluate(STATE)
        if what in ('plain', 'all'):
            pg, errs = page_for(b, 1440, 900, java_script_enabled=False); pg.goto(base, wait_until='load'); pg.wait_for_timeout(600); pg.screenshot(path=str(out / 'noscript_wide.png'))
            rep['noscript_wide'] = pg.evaluate('''() => ({fit: getComputedStyle(document.querySelector('.fit.d')).display, nav: getComputedStyle(document.getElementById('nav')).display, pics: [...document.images].filter(i => i.complete && i.naturalWidth > 0).length, toc: getComputedStyle(document.getElementById('toc')).visibility})''')
            pg, errs = page_for(b, 390, 844, 2, java_script_enabled=False); pg.goto(base, wait_until='load'); pg.wait_for_timeout(600); pg.screenshot(path=str(out / 'noscript_narrow.png'))
            rep['noscript_narrow_first_picture'] = pg.evaluate('document.images[0].currentSrc.split("/").pop()')
            pg, errs = page_for(b, 1440, 900, reduced_motion='reduce'); pg.goto(base, wait_until='load'); pg.wait_for_timeout(350); pg.screenshot(path=str(out / 'calm_wide_350ms.png'))
            rep['calm_units_entered_at_350ms'] = pg.evaluate(SETTLED)[0]; rep['calm_errors'] = errs
            # on paper: a slide not yet reached on the screen must still be drawn (control: on the screen its parts are not yet shown)
            OP = '''(k) => { const st = document.querySelector('#s9 .stage.' + k), us = [...st.shadowRoot.querySelectorAll('.u, .fig .a')]; return [getComputedStyle(st).visibility, us.length, us.filter(u => getComputedStyle(u).opacity === '0').length]; }'''
            for name, (w, h, k) in (('wide', (1440, 900, 'd')), ('narrow', (390, 844, 'p'))):
                pg, errs = page_for(b, w, h); pg.goto(base, wait_until='load'); pg.wait_for_timeout(900); on_screen = pg.evaluate(OP, k)
                pg.emulate_media(media='print'); pg.wait_for_timeout(300); rep[f'paper_from_{name}'] = {'slide 9 on the screen [stage, parts, parts not shown]': on_screen, 'on paper': pg.evaluate(OP, k), 'on paper, narrow stage': pg.evaluate(OP, 'p'), 'nav': pg.evaluate("getComputedStyle(document.getElementById('nav')).display")}
        b.close()
finally:
    srv.terminate(); srv.wait(timeout=5)
(out / f'report_{what}.json').write_text(json.dumps(rep, indent=1, default=str))
print(json.dumps(rep, indent=0, default=str))
