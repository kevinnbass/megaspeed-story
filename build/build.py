#!/usr/bin/env python3
"""Build the two pages of this site from the slide pages under src/.

    python3 build/build.py
    python3 build/build.py --fonts <folder that holds the Inter 4 .otf files>

Run it from anywhere; it works on the repository it sits in. Python 3.9 or later; the first form needs nothing installed.

It reads   src/deck.json (the slides' words, in order) and src/slides/NN.desktop.html and NN.phone.html (each slide as a page of
           its own, in a wide and a narrow drawing), the sizes of the pictures under slides/, and the row counts of data/*.tsv.
It writes  index.html, m/index.html (the same page held to the narrow drawing), README.md, LICENSE.md, assets/fonts/OFL-NOTICE.txt,
           and, from the files in account/, the account's two pages account/index.html and account/facts.html (build/account.py).
           On an unchanged checkout it writes the bytes that are already there: "git status" stays clean. That is the test.

How the pages work. Every slide page is placed, markup and stylesheet, in a shadow root, so one slide's stylesheet cannot touch
another's or the page's, and is scaled as a whole to the screen. On a wide screen the page snaps from slide to slide (wheel, keys,
two buttons, a click on a slide's "Next" line) and a slide plays an entrance when it arrives: its words rise in and its figure is
drawn in reading order (lines are drawn, bars grow, marks pop, labels fade in). On a narrow screen the narrow drawings are read down
the page and each part enters when it is reached. Without scripts the pictures under slides/ are shown. On paper every slide is
drawn in full.

The type. The slide pages ask for weights between the faces (550, 620, 630, 650, 680). Each served face is declared with the range
of weights it stands for (FACES below), so that every browser picks the face the slides were designed with; with single weights a
browser picks heavier faces, text runs about 3% wider and a paragraph wraps to another line. With --fonts the six typeface files
are cut again from Inter's .otf files to the characters the pages use (needs the fontTools and brotli packages; another version of
fontTools may write other bytes for the same letters).
"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
WHOLE = (TOP / 'account' / 'ACCOUNT.md').is_file() and (TOP / 'account' / 'SUPPLEMENT.md').is_file()      # the whole account published too (Parts 1 to 5, appendices, supplement)
SITE_URL = 'https://kevinnbass.github.io/megaspeed-story/'
REPO_URL = 'https://github.com/kevinnbass/megaspeed-story'
CC_URL = 'https://creativecommons.org/licenses/by/4.0/'
OFL_URL = 'https://openfontlicense.org'
AS_OF = 'November 26, 2026'
TITLE = 'The Megaspeed story'
PARTS = {'answer': 'The answer at once', 'story': 'The story in order', 'map': 'The map: what rests on what'}
# a face and the range of weights it stands for
FACES = [('Inter', '1 449', 'Inter-Regular'), ('Inter', '450 565', 'Inter-Medium'), ('Inter', '566 635', 'Inter-SemiBold'), ('Inter', '636 1000', 'Inter-Bold'),
         ('Inter Display', '1 655', 'InterDisplay-SemiBold'), ('Inter Display', '656 1000', 'InterDisplay-Bold')]
Y_FIRST = {1, 2, 4, 5, 7}      # wide slides whose figure reads down the page; the others read across. Narrow figures all read down.
N = 14


def esc(s): return html.escape(s, quote=True)


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def visible(raw):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', raw); t = re.sub(r'(?s)<!--.*?-->', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'(?s)<[^>]+>', ' ', t))).strip()


def png_size(p):
    b = Path(p).read_bytes()[:24]; assert b[:8] == b'\x89PNG\r\n\x1a\n', p
    return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')


def scope_css(css):
    """A slide page's stylesheet for use inside a shadow root: html and :root become the host, body becomes the wrapper."""
    assert '@' not in css and '/*' not in css, 'the slide page stylesheet has an at-rule or a comment: read it before scoping'
    out = []
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', css):
        sels = []
        for sel in m.group(1).split(','):
            sel = re.sub(r'(?<![\w.#-])(?:html|:root)(?![\w-])', ':host', sel.strip())
            sels.append(re.sub(r'(?<![\w.#:-])body(?![\w-])', '.ms-body', sel))
        out.append(', '.join(sels) + '{' + ' '.join(m.group(2).split()) + '}')
    assert out and re.sub(r'[^{}]+\{[^{}]*\}', '', css).strip() == '', 'part of the slide page stylesheet was not read'
    return '\n'.join(out)


def slide_page(raw):
    """The stylesheet (scoped), the body's classes and style, and the body's markup of one slide page."""
    styles = re.findall(r'(?s)<style>(.*?)</style>', raw); assert len(styles) == 1 and '<script' not in raw and '<link' not in raw
    m = re.search(r'(?s)<body([^>]*)>(.*)</body>', raw); assert m
    cls = re.search(r'class="([^"]*)"', m.group(1)); sty = re.search(r'style="([^"]*)"', m.group(1)); inner = m.group(2).strip()
    assert '<template' not in inner and '<style' not in inner and 'ms-body' not in inner
    return {'css': scope_css(styles[0]), 'cls': cls.group(1) if cls else '', 'sty': sty.group(1) if sty else '', 'inner': inner}


def load():
    deck = json.loads((TOP / 'src/deck.json').read_text(encoding='utf-8')); out = []
    for i, rec in enumerate(deck['slides'], 1):
        s = dict(rec); assert s['i'] == i and s['part'] in PARTS, i
        s['numbers'] = [tuple(x) for x in s['numbers']]; s['names'] = [tuple(x) for x in s['names']]
        for kind in ('desktop', 'phone'):
            raw = (TOP / f'src/slides/{i:02d}.{kind}.html').read_text(encoding='utf-8')
            if kind == 'desktop':
                vis = visible(raw)
                for x in s['printed']: assert x in vis, (i, 'not printed on its slide', x)
            w, h = png_size(TOP / f'slides/{i:02d}.{kind}.png')
            assert (w == 2880 and h == 1800) if kind == 'desktop' else w == 780, (i, kind, w, h)
            s[kind] = dict(slide_page(raw), w=w // 2, h=h // 2)
        out.append(s)
    assert len(out) == N
    return out


def counts():
    """Rows of the two tables under data/, counted here so that the README never states a number by hand."""
    import csv
    csv.field_size_limit(10 ** 9); c = {}
    for name in ('sentences', 'sources'):
        with open(TOP / f'data/{name}.tsv', encoding='utf-8', newline='') as f: rows = list(csv.DictReader(f, delimiter='\t'))
        c[name] = len(rows)
        if name == 'sentences': c['facts_cited'] = len({x for r in rows for x in r['facts'].split()})
        else: c['facts'] = len({r['fact_id'] for r in rows}); c['pages'] = len({r['address'] for r in rows})
    assert c['facts_cited'] == c['facts'], c
    return c


SHADOW_RESET = ':host{all:initial;display:block;-webkit-text-size-adjust:100%;text-size-adjust:100%}'

SHADOW_ANIM = r'''.u{opacity:0;transform:translateY(10px);transition:opacity .5s cubic-bezier(.22,.7,.2,1) var(--d,0s),transform .6s cubic-bezier(.22,.7,.2,1) var(--d,0s)}
.u.in{opacity:1;transform:none}
.fig .a{opacity:0;transition:opacity .55s cubic-bezier(.22,.7,.2,1) calc(var(--b,0s) + var(--d,0s))}
.fig .gx,.fig .gy,.fig .pop{transform-box:fill-box;transition:transform .8s cubic-bezier(.22,.7,.2,1) calc(var(--b,0s) + var(--d,0s))}
.fig .gx{transform-origin:left center;transform:scaleX(0)}
.fig .gy{transform-origin:center bottom;transform:scaleY(0)}
.fig .pop{transform-origin:center;transform:scale(0)}
.fig .dr{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);transition:stroke-dashoffset 1s cubic-bezier(.22,.7,.2,1) calc(var(--b,0s) + var(--d,0s))}
.fig.in .a{opacity:var(--o,1)}
.fig.in .gx,.fig.in .gy,.fig.in .pop{transform:none}
.fig.in .dr{stroke-dashoffset:0}
:host(.still) *{transition:none!important}
.jsb .next{cursor:pointer}
.jsb .next::after{content:"\2193";display:inline-block;margin-left:.45em;font-weight:500;color:#666960;animation:nudge 2.4s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}
@media (prefers-reduced-motion:reduce){*,*::after{transition-duration:.01s!important;transition-delay:0s!important;animation:none!important}}
@media print{*,*::after{transition:none!important;animation:none!important}.u{opacity:1!important;transform:none!important}.fig .a{opacity:var(--o,1)!important}.fig .gx,.fig .gy,.fig .pop{transform:none!important}.fig .dr{stroke-dashoffset:0!important}.jsb .next::after{content:none!important}}'''

CSS = r'''%(faces)s
:root{--paper:#f7f4ee;--ink:#191b1a;--muted:#666960;--rule:#d9d4c8;--accent:#eb6834;--ease:cubic-bezier(.22,.7,.2,1);--kd:1;--kp:1;color-scheme:light}
*{box-sizing:border-box}
html{background:var(--paper);-webkit-text-size-adjust:100%%;text-size-adjust:100%%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration-color:var(--rule);text-underline-offset:3px}
a:hover{text-decoration-color:var(--ink)}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}

/* ---------- a slide: its own page, scaled as a whole to the screen ---------- */
main{padding-bottom:96px}
.slide{position:relative;border-top:1px solid var(--rule)}
.slide:first-child{border-top:0}
.fit{position:relative;margin:0 auto;overflow:hidden;width:calc(var(--w)*var(--k)*1px);height:calc(var(--h)*var(--k)*1px)}
.fit.d{--w:1440;--h:900;--k:var(--kd);display:none}
.fit.p{--w:390;--k:var(--kp)}
.stage{position:absolute;left:0;top:0;width:calc(var(--w)*1px);transform:scale(var(--k));transform-origin:0 0}
.stage.d{height:900px}
.js .stage{visibility:hidden}
.js .stage.ready{visibility:visible}
.pic img{display:block;width:100%%;height:auto;max-width:440px;margin:0 auto}

/* ---------- the line of progress, the two buttons, the contents ---------- */
#prog{position:fixed;z-index:7;left:0;top:0;height:3px;width:100%%;pointer-events:none}
#prog i{display:block;height:100%%;width:0;background:var(--accent);transition:width .6s var(--ease)}
#nav{position:fixed;z-index:6;left:0;right:0;bottom:0;max-width:440px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 14px calc(8px + env(safe-area-inset-bottom));background:linear-gradient(rgba(247,244,238,0),rgba(247,244,238,.97) 40%%);font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
#nav button{width:42px;height:42px;border-radius:50%%;border:1px solid var(--rule);display:grid;place-items:center;color:var(--ink);background:var(--paper);transition:border-color .2s,opacity .2s}
#nav button:hover:not(:disabled){border-color:var(--ink)}
#nav button:disabled{opacity:.35;cursor:default}
#nav .where{flex:1;text-align:center}
#nav .where b{color:var(--ink);font-weight:600}
#nav .where span{display:none}
#nav .menu{width:auto;border-radius:999px;padding:0 16px;font-size:13px}
#hint{display:none;position:fixed;z-index:6;right:24px;bottom:24px;margin:0;font-size:12.5px;color:var(--muted);transition:opacity .4s}
body:not([data-step="0"]) #hint{opacity:0}
#toc{position:fixed;z-index:20;inset:0;background:rgba(247,244,238,.985);overflow:auto;overscroll-behavior:contain;opacity:0;visibility:hidden;transition:opacity .25s,visibility 0s .25s}
#toc.on{opacity:1;visibility:visible;transition:opacity .25s,visibility 0s}
#toc .x{position:fixed;z-index:1;right:max(14px,3vw);top:14px;width:42px;height:42px;border-radius:50%%;border:1px solid var(--rule);font-size:22px;line-height:1;color:var(--ink);background:var(--paper)}
#toc .x:hover{border-color:var(--ink)}
.col{max-width:820px;margin:0 auto;padding:36px 16px 8px}
.col:first-of-type{padding-top:64px}
.col h2{margin:0 0 20px;font-size:13px;letter-spacing:.07em;text-transform:uppercase;font-weight:700}
.part{margin:26px 0 6px;font-size:13px;color:var(--muted)}
.part:first-of-type{margin-top:0}
.toc{list-style:none;margin:0;padding:0}
.toc li{border-top:1px solid var(--rule)}
.toc a{display:grid;grid-template-columns:34px 1fr;gap:4px;padding:11px 0;text-decoration:none}
.toc a:hover .h,.toc a.cur .h{text-decoration:underline;text-decoration-color:var(--ink);text-underline-offset:3px}
.toc a.cur .n{color:var(--accent);font-weight:700}
.toc .n{font-variant-numeric:tabular-nums;color:var(--muted);font-size:14px;padding-top:2px}
.toc .k{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:2px}
.toc .h{font-weight:700;font-size:17px;line-height:1.3;letter-spacing:-.01em}
.about p{margin:0 0 14px;max-width:68ch}
.about p b{font-weight:700}
.marks{display:grid;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.marks li{display:grid;grid-template-columns:44px 1fr;align-items:center;gap:6px}
details.text{border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
details.text summary{cursor:pointer;padding:14px 0;font-weight:700}
details.text article{padding:6px 0 18px;border-top:1px solid var(--rule)}
details.text h3{margin:14px 0 4px;font-size:17px;line-height:1.3;letter-spacing:-.01em}
details.text .k{margin:14px 0 -10px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
details.text p{margin:6px 0;max-width:68ch}
details.text ul{margin:6px 0;padding-left:20px;max-width:68ch}
details.text .dk{color:var(--muted)}
footer.end{max-width:820px;margin:0 auto;padding:24px 16px 56px;font-size:13px;color:var(--muted)}
footer.end p{margin:0 0 6px}

/* ---------- on paper: every slide drawn in full, whether or not it has been reached on the screen ---------- */
@media print{#nav,#prog,#hint,#toc{display:none!important}.js .stage{visibility:visible!important}html{scroll-snap-type:none!important}main{padding-bottom:0}.slide{break-inside:avoid}}

/* ---------- a wide screen: one slide a screen, and the page snaps from one to the next ---------- */
@media (min-width:900px){
  html:not(.fp){scroll-snap-type:y mandatory;overscroll-behavior-y:none}
  html:not(.fp) main{padding-bottom:0}
  html:not(.fp) .slide{min-height:100vh;min-height:100dvh;scroll-snap-align:start;scroll-snap-stop:always;display:grid;place-items:center;padding:14px 24px 64px;border-top:0}
  html:not(.fp) .fit.d{display:block}
  html:not(.fp) .fit.p{display:none}
  html:not(.fp) .pic img{max-width:none;width:min(calc(100vw - 48px),1440px)}
  html:not(.fp) #nav{left:24px;right:auto;bottom:13px;max-width:none;margin:0;padding:0;background:none;justify-content:flex-start}
  html:not(.fp) #nav button{height:38px}
  html:not(.fp) #nav button:not(.menu){width:38px}
  html:not(.fp) #nav .where{flex:none;text-align:left;margin:0 8px 0 4px}
  html:not(.fp) #nav .where span{display:inline}
  html:not(.fp) #hint{display:block}
  .col{padding:44px 24px 8px}
  footer.end{padding:28px 24px 64px}
}
'''

NOSCRIPT_CSS = '.fit,#nav,#prog,#hint,#toc .x{display:none!important}#toc{position:static;opacity:1;visibility:visible}main{padding-bottom:0}.slide{min-height:0!important;padding:24px 0!important}html{scroll-snap-type:none!important}'

JS = r'''(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var slides = Array.prototype.slice.call(d.querySelectorAll('.slide')), n = slides.length, cur = -1;
  var held = root.classList.contains('fp');                      // this page keeps the narrow drawing at any width
  var wideQ = window.matchMedia('(min-width: 900px)'), calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var prog = d.querySelector('#prog i'), nav = d.getElementById('nav'), where = nav.querySelector('.where');
  var prev = nav.querySelector('.prev'), next = nav.querySelector('.next'), toc = d.getElementById('toc');
  var SPAN = 0.9, slideIO = null, unitIO = null, mode = null, opener = null, timer = null;
  var SVG = 'http://www.w3.org/2000/svg';
  var INLINE = { SPAN: 1, STRONG: 1, B: 1, EM: 1, I: 1, A: 1, BR: 1, SMALL: 1, SUB: 1, SUP: 1 };
  var PAPER = { 'rgb(247, 244, 238)': 1, 'rgb(255, 255, 255)': 1 };

  // shadow roots, where the browser did not make them from the markup
  Array.prototype.forEach.call(d.querySelectorAll('template[shadowrootmode]'), function (t) {
    var host = t.parentNode;
    if (!host.shadowRoot) { host.attachShadow({ mode: 'open' }).appendChild(t.content); }
    t.remove();
  });

  function isWide() { return !held && wideQ.matches; }
  function stageOf(slide) { return slide.querySelector(isWide() ? '.stage.d' : '.stage.p'); }
  function pad(k) { return (k < 10 ? '0' : '') + k; }

  // the slide is scaled as a whole: a wide slide to the screen, a narrow one to the screen's width
  function fit() {
    var w = root.clientWidth, h = window.innerHeight;
    root.style.setProperty('--kd', Math.max(0.2, Math.min((w - 48) / 1440, (h - 78) / 900, 1.6)).toFixed(4));
    root.style.setProperty('--kp', (Math.min(w, 440) / 390).toFixed(4));
  }
  function measure() {
    if (mode !== 'narrow') return;
    slides.forEach(function (s) {
      var st = s.querySelector('.stage.p'), page = st && st.shadowRoot && st.shadowRoot.querySelector('.ms-body');
      if (page && page.offsetHeight) st.parentNode.style.setProperty('--h', page.offsetHeight);
    });
  }

  // what enters: each block of words, each small drawing, and each figure, whose marks enter one by one
  function isSvg(el) { return el.namespaceURI === SVG && el.tagName.toLowerCase() === 'svg'; }
  function isFigure(el) { var vb = el.viewBox && el.viewBox.baseVal; return !!vb && vb.height >= 150; }
  function isLeaf(el) {
    if (!el.textContent.trim()) return false;
    for (var c = el.firstElementChild; c; c = c.nextElementSibling) {
      if (isSvg(c)) { if (isFigure(c)) return false; } else if (!INLINE[c.tagName]) return false;
    }
    return true;
  }
  function collect(node, out) {
    for (var c = node.firstElementChild; c; c = c.nextElementSibling) {
      if (c.tagName === 'STYLE') continue;
      if (isSvg(c) || isLeaf(c)) out.push(c); else collect(c, out);
    }
    return out;
  }
  // a figure is drawn in its reading direction: lines are drawn, bars grow, marks pop, labels and dashed lines fade in
  function tagFigure(svg, dir) {
    var box = svg.getBoundingClientRect();
    if (!box.width || !box.height) return;
    var chart = svg.classList.contains('chart') || svg.classList.contains('figure'), jobs = [];
    Array.prototype.forEach.call(svg.querySelectorAll('line,path,polyline,polygon,circle,ellipse,rect,text'), function (el) {
      if (el.closest('defs,marker,clipPath,mask,pattern,symbol')) return;
      var r = el.getBoundingClientRect(), cs = getComputedStyle(el), tag = el.tagName.toLowerCase();
      var cx = ((r.left + r.right) / 2 - box.left) / box.width, cy = ((r.top + r.bottom) / 2 - box.top) / box.height;
      var rw = r.width / box.width, rh = r.height / box.height;
      var moved = el.hasAttribute('transform'), stroked = tag === 'line' || cs.fill === 'none';
      var dashed = !!cs.strokeDasharray && cs.strokeDasharray !== 'none';
      var marked = (!!cs.markerEnd && cs.markerEnd !== 'none') || (!!cs.markerStart && cs.markerStart !== 'none') || (!!cs.markerMid && cs.markerMid !== 'none');
      var line = tag === 'line' || tag === 'path' || tag === 'polyline';
      var t = Math.max(0, Math.min(1, dir === 'y' ? cy * 0.85 + cx * 0.15 : cx * 0.85 + cy * 0.15)), fx = 'a', len = 0;
      if (tag === 'text') { t += 0.07; }
      else if (line && stroked && ((rw > 0.85 && rh < 0.03) || (rh > 0.85 && rw < 0.03))) { t = 0; }      // a rule that frames the figure
      else if (tag === 'circle' || tag === 'ellipse') { fx = moved ? 'a' : 'pop'; }
      else if (tag === 'rect') {
        if (rw > 0.4 && rh > 0.2) { t = 0; }                                                               // a panel behind the marks
        else if (moved || cs.fill === 'none' || PAPER[cs.fill]) { fx = 'a'; }
        else if (rw < 0.02 && rh < 0.04) { fx = 'pop'; }
        else { fx = r.width >= r.height ? 'gx' : 'gy'; }
      }
      else if (line) {
        if (stroked && !dashed && !marked && !moved && el.getTotalLength) {
          try { len = el.getTotalLength(); } catch (e) { len = 0; }
          if (len > 0 && isFinite(len)) fx = 'dr';
        }
        if (marked) t += 0.25;                                                                              // a link follows the things it joins
      }
      if (chart && cy > 0.9 && t !== 0) { fx = 'a'; t = 1.05; }                                             // the key under a chart comes last
      jobs.push([el, fx, t, len, cs.opacity]);
    });
    jobs.forEach(function (j) {
      var el = j[0];
      if (j[4] !== '1') el.style.setProperty('--o', j[4]);
      if (j[1] === 'dr') el.style.setProperty('--len', (j[3] + 1).toFixed(1));
      el.style.setProperty('--d', (j[2] * SPAN).toFixed(2) + 's');
      el.classList.add(j[1]);
    });
  }
  function prepare(st) {
    if (st._u) return;
    var sr = st.shadowRoot, page = sr && sr.querySelector('.ms-body');
    st._u = [];
    if (page) {
      st.classList.add('still');
      page.classList.add('jsb');
      st._u = collect(page, []);
      st._u.forEach(function (u) {
        if (isSvg(u) && isFigure(u)) { u._fig = true; u.classList.add('fig'); tagFigure(u, st.getAttribute('data-dir')); }
        else u.classList.add('u');
      });
      Array.prototype.forEach.call(sr.querySelectorAll('.next'), function (b) {       // a slide's "Next" line leads on
        var on = function () { go(slides.indexOf(st.closest('.slide')) + 1); };
        b.setAttribute('role', 'link'); b.setAttribute('tabindex', '0');
        b.addEventListener('click', on);
        b.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); ev.stopPropagation(); on(); } });
      });
      void st.offsetWidth;
      st.classList.remove('still');
    }
    st.classList.add('ready');
  }
  function delay(u, s) { u.style.setProperty(u._fig ? '--b' : '--d', s.toFixed(2) + 's'); }
  function play(st) { if (st && st._u) st._u.forEach(function (u, i) { delay(u, Math.min(0.05 + 0.08 * i, 1.3)); u.classList.add('in'); }); }
  function rewind(st) {
    if (!st || !st._u) return;
    st.classList.add('still');
    st._u.forEach(function (u) { u.classList.remove('in'); });
    void st.offsetWidth;
    st.classList.remove('still');
  }

  function set(i) {
    if (i === cur || i < 0 || i >= n) return;
    cur = i;
    var s = slides[i], b = d.createElement('b'), act = d.createElement('span');
    d.body.setAttribute('data-step', i);
    prog.style.width = (n > 1 ? 100 * i / (n - 1) : 100) + '%';
    b.textContent = pad(i + 1); act.textContent = ' · ' + s.getAttribute('data-act');
    where.textContent = ''; where.appendChild(b); where.appendChild(d.createTextNode(' / ' + pad(n))); where.appendChild(act);
    prev.disabled = i === 0; next.disabled = i === n - 1;
    Array.prototype.forEach.call(toc.querySelectorAll('.toc a'), function (a) { a.classList.toggle('cur', a.getAttribute('href') === '#' + s.id); });
    if (d.getElementById(location.hash.slice(1)) !== s) history.replaceState(null, '', i === 0 ? location.pathname + location.search : '#' + s.id);
  }
  function go(i) {
    if (i < 0 || i >= n) return;
    slides[i].scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth', block: 'start' });
  }
  // read down the page, the current slide is the one that has passed the upper third of the screen
  function track() {
    if (mode !== 'narrow') return;
    var y = window.innerHeight * 0.35, k = 0;
    for (var i = 0; i < n; i++) { if (slides[i].getBoundingClientRect().top <= y) k = i; }
    set(k);
  }

  function start() {
    mode = isWide() ? 'wide' : 'narrow';
    if (slideIO) { slideIO.disconnect(); slideIO = null; }
    if (unitIO) { unitIO.disconnect(); unitIO = null; }
    fit();
    var stages = slides.map(stageOf);
    stages.forEach(prepare);
    measure();
    slides.forEach(function (s) { s.classList.remove('on'); });
    if (mode === 'wide') {
      // a slide plays its entrance each time it arrives
      stages.forEach(rewind);
      slideIO = new IntersectionObserver(function (es) {
        if (mode !== 'wide' || !isWide()) return;      // the window has just been narrowed: the page is about to be set up again
        es.forEach(function (e) {
          var s = e.target, k = slides.indexOf(s);
          if (e.intersectionRatio >= 0.55) { if (!s.classList.contains('on')) { s.classList.add('on'); play(stages[k]); } set(k); }
          else if (e.intersectionRatio < 0.1 && s.classList.contains('on')) { s.classList.remove('on'); rewind(stages[k]); }
        });
      }, { threshold: [0, 0.1, 0.25, 0.55, 0.8] });
      slides.forEach(function (s) { slideIO.observe(s); });
    } else {
      // each part enters when it is reached, and then stays
      unitIO = new IntersectionObserver(function (es) {
        var k = 0;
        es.forEach(function (e) {
          if (!e.isIntersecting) return;
          delay(e.target, 0.07 * k++);
          e.target.classList.add('in');
          unitIO.unobserve(e.target);
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -5% 0px' });
      stages.forEach(function (st) { st._u.forEach(function (u) { if (!u.classList.contains('in')) unitIO.observe(u); }); });
      cur = -1; track();
    }
  }

  function open() { opener = d.activeElement; toc.classList.add('on'); toc.scrollTop = 0; root.style.overflow = 'hidden'; toc.querySelector('.x').focus(); }
  function shut() { toc.classList.remove('on'); root.style.overflow = ''; if (opener && opener.focus) opener.focus(); opener = null; }

  prev.addEventListener('click', function () { go(cur - 1); });
  next.addEventListener('click', function () { go(cur + 1); });
  nav.querySelector('.menu').addEventListener('click', open);
  toc.addEventListener('click', function (ev) {
    var t = ev.target;
    if ((t.closest && t.closest('a[href^="#s"]')) || (t.classList && t.classList.contains('x'))) shut();
  });
  d.addEventListener('keydown', function (ev) {
    if (ev.altKey || ev.ctrlKey || ev.metaKey) return;
    if (toc.classList.contains('on')) { if (ev.key === 'Escape') shut(); return; }
    var t = ev.target;
    if (t && t.closest && t.closest('input, textarea, select, [contenteditable="true"]')) return;
    if (mode !== 'wide') {
      if (ev.key === 'ArrowRight') { ev.preventDefault(); go(cur + 1); } else if (ev.key === 'ArrowLeft') { ev.preventDefault(); go(cur - 1); }
      return;
    }
    if (ev.key === ' ' && t && t.closest && t.closest('button, a, summary')) return;
    if (ev.key === ' ' && ev.shiftKey) { ev.preventDefault(); go(cur - 1); }
    else if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown' || ev.key === 'PageDown' || ev.key === ' ') { ev.preventDefault(); go(cur + 1); }
    else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp' || ev.key === 'PageUp') { ev.preventDefault(); go(cur - 1); }
    else if (ev.key === 'Home') { ev.preventDefault(); go(0); }
    else if (ev.key === 'End') { ev.preventDefault(); go(n - 1); }
  });
  window.addEventListener('scroll', track, { passive: true });
  window.addEventListener('resize', function () {
    fit();
    clearTimeout(timer);
    timer = setTimeout(function () {
      if ((isWide() ? 'wide' : 'narrow') !== mode) { var k = cur; start(); if (k > 0) slides[k].scrollIntoView({ block: 'start' }); }
      else if (mode === 'wide') { if (cur >= 0) slides[cur].scrollIntoView({ block: 'start' }); }
      else measure();
    }, 150);
  });
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(measure);
  window.addEventListener('load', measure);
  start();
})();
'''


def mark(filled, dashed):
    dash = ' stroke-dasharray="4 3"' if dashed else ''
    return ('<svg width="40" height="13" viewBox="0 0 40 13" aria-hidden="true"><path d="M1 6.5H33" stroke="#666960" stroke-width="1.45"%s/>'
            '<circle cx="33" cy="6.5" r="3.6" fill="%s" stroke="#666960" stroke-width="1.4"/></svg>') % (dash, '#666960' if filled else '#f7f4ee')


def fonts(site, chars, src):
    """The six faces the slides are set in, cut down to the characters used, from the Inter .otf files in the folder src."""
    from fontTools import subset
    want = set(range(0x20, 0x7F)) | set(range(0xA0, 0x100)) | {0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x2190, 0x2191, 0x2192, 0x2193}
    want |= {ord(c) for c in chars if ord(c) > 0x20}
    out = []
    for family, weight, name in FACES:
        opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']; opts.recalc_timestamp = False; opts.notdef_outline = True
        font = subset.load_font(str(src / f'{name}.otf'), opts)
        have = set(font.getBestCmap()); missing = sorted(want - have)
        sub = subset.Subsetter(opts); sub.populate(unicodes=sorted(want & have)); sub.subset(font)
        tmp = site / 'assets/fonts' / f'.{name}.tmp'; subset.save_font(font, str(tmp), opts)
        dst = site / 'assets/fonts' / f'{name}.woff2'
        if not dst.exists() or sha(dst) != sha(tmp): shutil.copyfile(tmp, dst)
        tmp.unlink()
        used_missing = [c for c in missing if chr(c) in chars]; assert not used_missing, (name, 'lacks', [hex(c) for c in used_missing])
        out.append((family, weight, name, dst.stat().st_size))
    return out


def faces_css(prefix):
    return '\n'.join(f'@font-face{{font-family:"{fam}";src:url({prefix}assets/fonts/{name}.woff2) format("woff2");font-weight:{w};font-style:normal;font-display:swap}}'
                     for fam, w, name in FACES)


def alt(s): return f'Slide {s["i"]} of {N}. {s["headline"]} {s["deck"]}'.strip()


def stage_html(s, kind):
    pg = s[kind]; k = kind[0]
    sty = f' style="{esc(pg["sty"])}"' if pg['sty'] else ''
    direction = 'y' if (kind == 'phone' or s['i'] in Y_FIRST) else 'x'
    fit = f' style="--h:{pg["h"]}"' if kind == 'phone' else ''
    return (f'<div class="fit {k}"{fit}><div class="stage {k}" data-dir="{direction}"><template shadowrootmode="open">'
            f'<style>{SHADOW_RESET}\n{pg["css"]}\n{SHADOW_ANIM}</style>'
            f'<div class="{("ms-body " + pg["cls"]).strip()}"{sty}>{pg["inner"]}</div></template></div></div>')


def slide_html(s, phone_page):
    d, p = s['desktop'], s['phone']; name = f'{s["i"]:02d}'
    if phone_page:
        stages = stage_html(s, 'phone')
        pic = f'<img src="../slides/{name}.phone.png" width="{p["w"]}" height="{p["h"]}" alt="{esc(alt(s))}">'
    else:
        stages = stage_html(s, 'desktop') + stage_html(s, 'phone')
        pic = (f'<picture><source media="(max-width: 899px)" srcset="slides/{name}.phone.png" width="{p["w"]}" height="{p["h"]}">'
               f'<img src="slides/{name}.desktop.png" width="{d["w"]}" height="{d["h"]}" alt="{esc(alt(s))}"></picture>')
    return (f'<section class="slide" id="s{s["i"]}" data-act="{esc(PARTS[s["part"]])}" aria-label="Slide {s["i"]} of {N}: {esc(s["headline"])}">'
            f'{stages}<noscript><div class="pic">{pic}</div></noscript></section>')


def contents_html(slides):
    out = ['<section class="col"><h2>Contents</h2>']; part = None; kicker = None
    for s in slides:
        if s['part'] != part:
            if part is not None: out.append('</ol>')
            part = s['part']; kicker = None
            out.append(f'<p class="part">{esc(PARTS[part])}</p><ol class="toc">')
        k = ''
        if part == 'story' and s['kicker'] != kicker and s['i'] > 2:
            kicker = s['kicker']; k = f'<span class="k">{esc(kicker)}</span>'
        elif part == 'story': kicker = s['kicker']
        out.append(f'<li><a href="#s{s["i"]}"><span class="n">{s["i"]}</span><span>{k}<span class="h">{esc(s["headline"])}</span></span></a></li>')
    out.append('</ol></section>')
    return ''.join(out)


ABOUT = [
    ('p', '<b>What this is.</b> Fourteen slides on Megaspeed International, a Singapore company that the U.S. Commerce '
          'Department put on its Entity List with effect from November 23, 2026. Slide 1 gives the answer at once. Slides 2 to 13 '
          'tell the story in order. Slide 14 is a map of who is linked to whom, and of what each link rests on. The slides '
          'take the story to %s.' % AS_OF),
    ('p', '<b>What nobody has shown.</b> No public document shows that chips sold to Megaspeed reached mainland China, and '
          'nobody has shown who ultimately controls Swiftdata, Megaspeed’s owner. Megaspeed denies wrongdoing.'),
    ('marks', None),
    ('p', '<b>“In the account”.</b> Each slide ends with a line such as “In the account: 0.2, point 8”. The account is the '
          'longer written record these slides were made from, and the line names the part of it a slide rests on. '
          'The repository lists, for every sentence on the slides, the passage of the account it was written from and the pages '
          'that passage rests on. The account’s short part, Part 0, is published: <a href="%saccount/">read it</a>.'),
    ('p', '<b>How the slides were made.</b> They were drafted with AI models from that account, which is tied to saved copies '
          'of public documents and press reports. They may be corrected; the repository’s history will show each correction.'),
]


def about_html(up=''):
    out = ['<section class="col about"><h2>About these slides</h2>']
    for kind, txt in ABOUT:
        if kind == 'p' and WHOLE and '%saccount/' in txt:
            txt = txt.replace('The account’s short part, Part 0, is published: <a href="%saccount/">read it</a>.',
                              'The account is published: <a href="%saccount/">its short part, Part 0</a>, <a href="%saccount/whole/">the whole account</a> (Parts 1 to 5 and two appendices) and <a href="%saccount/supplement/">its supplement</a>.')
            out.append(f'<p>{txt.replace("%saccount/", up + "account/")}</p>')
        elif kind == 'p': out.append(f'<p>{txt % up if "%saccount/" in txt else txt}</p>')
        else:
            out.append('<p><b>How to read the marks.</b></p><ul class="marks">'
                       f'<li>{mark(True, False)}<span>A filled mark or a solid line rests on a document or a named statement.</span></li>'
                       f'<li>{mark(False, True)}<span>An open mark or a dashed line rests on a press report. Where a report cites unnamed sources, the slide says so.</span></li></ul>')
    out.append('</section>')
    return ''.join(out)


def text_html(slides):
    out = ['<section class="col"><h2>The slides as text</h2><details class="text"><summary>Read the words of all 14 slides</summary>']
    for s in slides:
        out.append(f'<article><p class="k">Slide {s["i"]} · {esc(PARTS[s["part"]])}</p><h3>{esc(s["headline"])}</h3>')
        if s['deck']: out.append(f'<p class="dk">{esc(s["deck"])}</p>')
        if s['story']: out.append('<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in s['story']) + '</ul>')
        for x in s['extra']: out.append(f'<p>{esc(x)}</p>')
        if s['names']: out.append('<p>On the map: ' + '; '.join(f'{esc(a)} ({esc(b)})' for a, b in s['names']) + '.</p>')
        if s['numbers']: out.append('<p>' + ' '.join(f'{esc(v)}: {esc(lab)}.' for v, lab in s['numbers']) + '</p>')
        if s['leaves_out']: out.append(f'<p>What this leaves out: {esc(s["leaves_out"])}</p>')
        if s['next']: out.append(f'<p>Next: {esc(s["next"])}</p>')
        out.append('</article>')
    out.append('</details></section>')
    return ''.join(out)


CHEVRON = '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="%s" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def page(slides, phone_page):
    up = '../' if phone_page else ''
    desc = ('Fourteen slides on Megaspeed International, the Singapore company put on the U.S. Entity List in November 2026: '
            'the answer at once, the story in order, and a map of what rests on documents and what on press reports.')
    head = f'''<!doctype html>
<html lang="en"{' class="fp"' if phone_page else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#f7f4ee">
<title>{esc(TITLE)}: 14 slides{' (phone edition)' if phone_page else ''}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE_URL}{'m/' if phone_page else ''}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(slides[0]['headline'])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE_URL}{'m/' if phone_page else ''}">
<meta property="og:image" content="{SITE_URL}slides/01.desktop.png">
<meta property="og:image:width" content="2880">
<meta property="og:image:height" content="1800">
<meta name="twitter:card" content="summary_large_image">
<script>document.documentElement.classList.add('js')</script>
<style>{CSS % {'faces': faces_css(up)}}</style>
<noscript><style>{NOSCRIPT_CSS}</style></noscript>
</head>
'''
    other = ('<a href="../">Desktop edition</a>' if phone_page else '<a href="m/">Phone edition</a>')
    chrome = ('<div id="prog" aria-hidden="true"><i></i></div>\n'
              '<nav id="nav" aria-label="Slides">'
              f'<button type="button" class="prev" aria-label="Previous slide" disabled>{CHEVRON % "M2 9l5-5 5 5"}</button>'
              f'<button type="button" class="next" aria-label="Next slide">{CHEVRON % "M2 5l5 5 5-5"}</button>'
              f'<span class="where"><b>01</b> / {N:02d}<span> · {esc(PARTS[slides[0]["part"]])}</span></span>'
              '<button type="button" class="menu">Contents</button></nav>\n'
              '<p id="hint" aria-hidden="true">Scroll, or use the arrow keys</p>\n')
    sheet = ('<div id="toc" role="dialog" aria-label="Contents and about"><button type="button" class="x" aria-label="Close">×</button>\n'
             + contents_html(slides) + '\n' + about_html(up) + '\n' + text_html(slides) + '\n'
             f'<footer class="end"><p>Slides and text: <a href="{CC_URL}" rel="license noopener">CC BY 4.0</a>. Quoted words, names and marks belong to their owners.</p>'
             f'<p>Corrections, the sources of every sentence and the files that build this page: <a href="{REPO_URL}" rel="noopener">the repository</a>. {other}.</p></footer>\n</div>\n')
    return (head + '<body data-step="0">\n' + chrome + '<main>\n' + '\n'.join(slide_html(s, phone_page) for s in slides) + '\n</main>\n'
            + sheet + '<script>' + JS + '</script>\n</body>\n</html>\n')


LICENSE = f'''# Licence

This repository holds three kinds of material, and each is offered on its own terms.

## 1. The pages' stylesheet and script (inside `index.html` and `m/index.html`) and the scripts under `build/`: MIT License

Copyright (c) 2026 the author of this repository

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## 2. The 14 slides, the text written for this repository and its tables: CC BY 4.0

The slides (as pictures under `slides/`, as pages under `src/slides/` and as live pages inside the two pages), the two pages' text, the
README and the other notes, and the tables under `data/` as a compilation are offered under the Creative Commons Attribution 4.0
International licence: {CC_URL}

You may copy, share and adapt them for any purpose if you give credit, link to this repository and say what you
changed. If you reuse a slide, please keep its marks with it: a filled mark or solid line rests on a document or a
named statement, an open mark or dashed line on a press report, and a report that cites unnamed sources is named as
such. The slides are drafts made with AI models and may be corrected; the repository's history shows every correction.

## 3. What is not ours to license

- Words quoted on the slides from news reports, company statements, rules and officials belong to their publishers,
  authors and speakers. They are quoted so that a reader can see who said what.
- The words of pages quoted in `data/sources.tsv` belong to their publishers, authors and speakers. They are quoted, briefly, so
  that a reader can find the passage a statement rests on. The passages of the account quoted in `data/sentences.tsv` are ours
  and fall under 2. So does the text of the account under `account/`, except the words it quotes; the page words in
  `account/facts.tsv` are quoted, briefly, as in `data/sources.tsv`, and the rows of the tables under `account/tables/` are read
  from public filings.
- Names and marks of companies and organisations belong to their owners.
- The typeface files under `assets/fonts/` are subsets (Latin text, digits and punctuation) of Inter and Inter
  Display, by The Inter Project Authors, under the SIL Open Font License 1.1 ({OFL_URL}).

Nothing here is legal advice, and nothing here grants rights in that third-party material.
'''


def readme(slides, c):
    L = [f'# {TITLE}', '',
         f'**Fourteen slides on Megaspeed International, the Singapore company that the U.S. Commerce Department put on its Entity List with effect from November 23, 2026. The story to {AS_OF}.**', '',
         f'- On a wide screen: {SITE_URL} (one slide a screen; scroll, or use the arrow keys)',
         f'- On a phone: {SITE_URL}m/ (the same 14 slides drawn for a narrow screen)', '',
         f'[![{slides[0]["headline"]}](slides/01.desktop.png)]({SITE_URL})', '',
         'Slide 1 gives the answer at once. Slides 2 to 13 tell the story in order. Slide 14 is a map of who is linked to whom, and of what each link rests on.', '',
         '## What nobody has shown', '',
         'No public document shows that chips sold to Megaspeed reached mainland China, and nobody has shown who ultimately controls Swiftdata, Megaspeed’s owner. Megaspeed denies wrongdoing.', '',
         '## The 14 slides', '']
    part = None
    for s in slides:
        if s['part'] != part:
            L += ([''] if part else []) + [f'**{PARTS[s["part"]]}**', '']; part = s['part']
        L.append(f'{s["i"]}. [{s["headline"]}]({SITE_URL}#s{s["i"]})')
    L += ['', '## How to read the slides', '',
          '- A filled mark or a solid line rests on a document or a named statement.',
          '- An open mark or a dashed line rests on a press report. Where a report cites unnamed sources, the slide says so.',
          '- Each slide ends with a line such as “In the account: 0.2, point 8”. The account is the longer written record these slides were made from, and the line names the part of it a slide rests on.', '',
          '## Check it yourself', '',
          'Every sentence on the slides can be traced from this repository to the page it rests on, and the two pages can be built again from the files here. `REPRODUCE.md` gives the steps.', '',
          f'- `data/sentences.tsv`: every sentence, label and number the 14 slides print ({c["sentences"]:,} rows), each with the passage of the account it was written from and the numbered facts behind it.',
          f'- `data/sources.tsv`: for each of those {c["facts"]:,} numbered facts, the words of the page it rests on, the page’s address and date, whether it is a document, a named statement or a press report, and when the copy that was read was saved, with its sha256 ({c["sources"]:,} rows, {c["pages"]:,} pages). `data/README.md` explains the columns.',
          '- `src/`: each slide as a page of its own (`src/slides/`) and the slides’ words as data (`src/deck.json`).',
          '- `build/build.py` writes `index.html`, `m/index.html` and this README from `src/`; on an unchanged checkout it writes the same bytes. `build/check.py` opens the built pages in a browser and compares every slide with its source page. `build/render.py` draws the pictures under `slides/`.', '',
          '**What is not here, and why.** The saved copies of the pages themselves: news reports belong to their publishers, so the tables give each page’s address and the fingerprint of the copy that was read.' + ('' if WHOLE else ' The account beyond Part 0: Parts 1 to 5, its appendices and its supplement are not yet published; `data/sentences.tsv` quotes the passages the slides rest on.'), '',
          *(['## The account', '',
            f'The slides were made from a longer written account, published here whole: its short part, Part 0, on the site at {SITE_URL}account/ (text: `account/PART0.md`); the whole account, Part 0 again and then Parts 1 to 5 and two appendices, at {SITE_URL}account/whole/ (text: `account/ACCOUNT.md`); and its supplement, what the pages read last add to Parts 1 to 5, at {SITE_URL}account/supplement/ (text: `account/SUPPLEMENT.md`). Part 0 gives the story in order, what documents establish, what nobody has shown, the open questions, what comes next, and how the account was made; Parts 1 to 5 tell the story in full and take the open questions and the sixteen statements one by one.', '',
            '- `account/facts.tsv`: for each fact number the account cites, the fact, the words of the page it rests on, the page’s address and date, and the time and sha256 of the copy that was read (the columns of `data/sources.tsv`); `account/supplement_facts.tsv` does the same for the supplement.',
            '- `account/saved_pages.tsv`: for each saved copy the account or its tables name (the lower-case names such as `ms-gf-…`), its address, when and how it was saved, its size and sha256.',
            '- `account/tables/`: the six tables the account names (insider forms and trading plans, Super Micro’s sales by country, a complaint’s figures against the forms, Cantor Fitzgerald’s holdings).',
            '- `build/build.py` also writes the account’s pages from these files: `account/index.html` and `account/facts.html` (Part 0), `account/whole/` and `account/supplement/` (a page for each part, and the facts split into pages by the first part of the fact number).', '']
            if WHOLE else [
          '## The account, Part 0', '',
          f'The slides were made from a longer written account. Its short part, Part 0, is published here: on the site at {SITE_URL}account/ and as text in `account/PART0.md`. It gives the story in order, what documents establish, what nobody has shown, the open questions, what comes next, and how the account was made.', '',
          '- `account/facts.tsv`: for each fact number Part 0 cites, the fact, the words of the page it rests on, the page’s address and date, and the time and sha256 of the copy that was read (the columns of `data/sources.tsv`).',
          '- `account/saved_pages.tsv`: for each saved copy Part 0 or its tables name (the lower-case names such as `ms-gf-…`), its address, when and how it was saved, its size and sha256.',
          '- `account/tables/`: the six tables Part 0 names (insider forms and trading plans, Super Micro’s sales by country, a complaint’s figures against the forms, Cantor Fitzgerald’s holdings).',
          '- `build/build.py` also writes the account’s two pages, `account/index.html` and `account/facts.html`, from these files.', '',
          ]),
          '## How the slides were made', '',
          'They were drafted with AI models from that account, which is tied to saved copies of public documents and press reports. They may be corrected; this repository’s history will show each correction. To report a fault, open an issue here.', '',
          '## What is here', '',
          '- `index.html` and `m/index.html`: the two pages. Each holds the 14 slides as live pages, its stylesheet and its script.',
          '- `slides/`: the 14 slides as pictures, each in a wide and a narrow drawing (shown where scripts are off).',
          ('- `account/`: the account (Part 0, the whole account and its supplement), its facts, saved copies and tables, and its pages, as above.' if WHOLE else '- `account/`: Part 0 of the account, its facts, saved copies and tables, and its two pages, as above.'),
          '- `src/`, `build/`, `data/`, `REPRODUCE.md`: the slides’ source pages, the scripts that build and check the site, and the tables of sources, as above.',
          '- `assets/fonts/`: the typeface files.', '',
          '## Licence', '',
          'Slides, text and tables: CC BY 4.0. The pages’ stylesheet and script and the scripts under `build/`: MIT. See `LICENSE.md`, which also says what is not ours to license.', '']
    return '\n'.join(L)


def main():
    args = sys.argv[1:]; font_src = None
    if len(args) == 2 and args[0] == '--fonts': font_src = Path(args[1]).resolve()
    elif args: sys.exit(__doc__)
    slides = load(); c = counts()
    notice = ('Inter and Inter Display: Copyright (c) The Inter Project Authors.\n'
              f'Licensed under the SIL Open Font License, Version 1.1 ({OFL_URL}).\n'
              'The .woff2 files here are subsets of those fonts (Latin text, digits and punctuation only).\n')
    texts = {'index.html': page(slides, False), 'm/index.html': page(slides, True), 'README.md': readme(slides, c), 'LICENSE.md': LICENSE.replace('`account/facts.tsv` are quoted, briefly, as in `data/sources.tsv`', '`account/facts.tsv` and `account/supplement_facts.tsv` are quoted, briefly, as in `data/sources.tsv`') if WHOLE else LICENSE,
             'assets/fonts/OFL-NOTICE.txt': notice}
    for d in ('m', 'assets/fonts'): (TOP / d).mkdir(parents=True, exist_ok=True)
    if font_src: fonts(TOP, set(''.join(texts.values())), font_src)
    import importlib.util      # the account's pages use the reader's own typefaces, so they come after the typeface files are cut
    spec = importlib.util.spec_from_file_location('account_pages', TOP / 'build/account.py'); acc = importlib.util.module_from_spec(spec); spec.loader.exec_module(acc)
    texts.update(acc.pages(TOP, SITE_URL, REPO_URL))
    changed = []
    for rel, txt in texts.items():
        p = TOP / rel
        if not p.exists() or p.read_text(encoding='utf-8') != txt: p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding='utf-8'); changed.append(rel)
    print('slides', len(slides), '| index.html', len(texts['index.html'].encode()), sha(TOP / 'index.html')[:12], '| m/index.html', len(texts['m/index.html'].encode()), sha(TOP / 'm/index.html')[:12],
          '| faces', ', '.join(f'{name} {(TOP / "assets/fonts" / (name + ".woff2")).stat().st_size}' for _, _, name in FACES),
          '| sentences', c['sentences'], '| facts', c['facts'], '| source rows', c['sources'], '| account pages', sum(1 for k in texts if k.startswith('account/')),
          '| files rewritten:', ', '.join(changed) or 'none')


if __name__ == '__main__':
    main()
