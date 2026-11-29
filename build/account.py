"""Build the account's two pages from the files in account/. Run by build/build.py; standard library only.

    account/PART0.md        ->  account/index.html   Part 0 of the account as a page; each fact number opens its row in facts.html,
                                                     each saved copy's name links to the address that copy was taken from
    account/facts.tsv       ->  account/facts.html   one block per fact number: the fact, the words of the page, the page
    account/saved_pages.tsv     (read for the links)

The pages use the reader's own text typefaces and hold no script.
"""
import csv, html, re
from pathlib import Path

CSS = """:root{--bg:#fbfaf7;--ink:#1d1c1a;--mute:#6f6b63;--rule:#e4e0d6;--soft:#f2efe7;--link:#2b5a8c;--hit:#fff3b0}
@media (prefers-color-scheme:dark){:root{--bg:#15161a;--ink:#e4e2dc;--mute:#9a968c;--rule:#33353c;--soft:#1f2127;--link:#8fb8e6;--hit:#4a4320}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-padding-top:1rem}
body{font:1.0625rem/1.68 Charter,'Iowan Old Style','Noto Serif',Georgia,serif;max-width:43rem;margin:0 auto;padding:1.4rem 1.2rem 6rem;color:var(--ink);background:var(--bg)}
h1,h2,h3,h4,nav,th,.ids,.lab,.c,.top,.meta{font-family:system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif}
.top{font-size:.8rem;color:var(--mute);margin:0 0 2.2rem;display:flex;flex-wrap:wrap;gap:.3rem 1.1rem}.top a{color:inherit}
h1{font-size:2.1rem;line-height:1.15;letter-spacing:-.015em;margin:0 0 .7rem}h1+p{color:var(--mute);margin-top:0}
h2{font-size:1.5rem;line-height:1.25;letter-spacing:-.01em;margin:4rem 0 1.1rem;padding-top:1.3rem;border-top:2px solid var(--ink)}
h3{font-size:1.18rem;line-height:1.3;margin:2.6rem 0 .7rem}
p{margin:0 0 1rem}p,li,td,blockquote{position:relative}
ul,ol{margin:0 0 1.2rem;padding-left:1.35rem}li{margin:0 0 .75rem;padding-left:.15rem}li::marker{color:var(--mute);font-size:.85em}
a{color:var(--link);text-decoration-thickness:1px;text-underline-offset:2px;overflow-wrap:anywhere}strong{font-weight:650}
a.sv{color:inherit;text-decoration-style:dotted;text-decoration-color:var(--mute)}
code{font:.82em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--soft);padding:.08em .3em;border-radius:3px;overflow-wrap:anywhere}
blockquote{margin:0 0 .3rem;padding:.1rem 0 .1rem 1rem;border-left:3px solid var(--rule)}
.tw{overflow-x:auto;margin:1.2rem 0 1.8rem}table{border-collapse:collapse;font-size:.9rem;line-height:1.4;width:100%}
th{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);text-align:left;font-weight:600;padding:.45rem .8rem .45rem 0;border-bottom:1px solid var(--ink)}
td{padding:.5rem .8rem .5rem 0;vertical-align:top;border-bottom:1px solid var(--rule)}
.note{font-size:.86rem;line-height:1.5;color:var(--mute);background:var(--soft);padding:.75rem 1rem;border-radius:8px}
.c{cursor:pointer;outline:0;white-space:nowrap}
.c .n{margin-left:.2em;padding:.12rem .34rem;border:1px solid var(--rule);border-radius:.6rem;background:var(--soft);color:var(--mute);font-size:.62rem;font-weight:600;line-height:1;vertical-align:.5em}
.c:hover .n,.c:focus .n,.c:focus-within .n{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.c .pop{display:none;position:absolute;left:0;right:0;z-index:5;margin-top:.35rem;padding:.5rem .75rem;white-space:normal;background:var(--bg);border:1px solid var(--rule);border-radius:8px;box-shadow:0 8px 28px rgba(0,0,0,.16);font:.74rem/1.7 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--mute)}
.c:hover .pop,.c:focus .pop,.c:focus-within .pop{display:block}.pop a{margin-right:.8em;white-space:nowrap}
nav.toc{font-size:.86rem;line-height:1.45;margin:1.4rem 0 2.5rem;padding:1rem 1.1rem;background:var(--soft);border-radius:8px}
nav.toc strong{display:block;font-size:.72rem;letter-spacing:.07em;text-transform:uppercase;color:var(--mute);margin-bottom:.5rem}
nav.toc a{color:inherit;text-decoration:none}nav.toc a:hover{text-decoration:underline}
nav.toc details{margin:.3rem 0}nav.toc summary{cursor:pointer}nav.toc summary::marker{color:var(--mute)}nav.toc details div{margin:.22rem 0 .22rem 1.1rem;color:var(--mute)}
.fact{padding:1rem 0 .4rem;border-top:1px solid var(--rule)}.fact:target{background:var(--hit);outline:.6rem solid var(--hit)}
.fact h3{font-size:1rem;margin:0 0 .3rem}.meta{font-size:.74rem;line-height:1.5;color:var(--mute);margin:0 0 .9rem}.fact ul{list-style:none;padding-left:0}
@media (min-width:80rem){body.has-toc{margin-left:calc(19rem + max(1rem,(100vw - 62rem)/2 - 1rem))}nav.toc{position:fixed;top:1.25rem;left:1.25rem;width:16.5rem;max-height:calc(100vh - 2.5rem);overflow:auto;margin:0}}
@media (max-width:40rem){body{font-size:1rem;padding:1.2rem 1.05rem 4rem}h1{font-size:1.7rem}h2{font-size:1.32rem;margin-top:3rem}}
@media print{nav.toc,.pop,.top{display:none}body{max-width:none;margin:0}}"""

FACT = r'[A-Z]\d{1,2}-\d{1,3}-\d{1,3}'
CITE = re.compile(r' ?\[(' + FACT + r'(?:,\s*' + FACT + r')*)\]')
COPY = re.compile(r'(?<![\w/.-])((?:ms|man|cn|art|tb)-[a-z0-9][a-z0-9-]*[a-z0-9])(?![\w-])')
e = lambda s: html.escape(str(s), quote=True)


def rows(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def doc(title, body, toc=False, canonical=''):
    link = f'<link rel="canonical" href="{e(canonical)}">' if canonical else ''
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title>{link}<style>{CSS}</style></head><body{" class=" + chr(34) + "has-toc" + chr(34) if toc else ""}>\n' + body + '\n</body></html>\n')


def top(repo, here):
    links = [('../', 'The 14 slides'), ('./', 'The account, Part 0'), ('facts.html', 'Its facts'), (repo, 'The repository')]
    return '<div class="top">' + ''.join(f'<a href="{e(h)}">{e(t)}</a>' if h != here else f'<span>{e(t)}</span>' for h, t in links) + '</div>'


def account_page(md, copies, repo, canonical):
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'(?<![*\w])\*([^*\n]+?)\*(?![*\w])', r'<em>\1</em>', t)
        t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
        t = COPY.sub(lambda m: f'<a class="sv" href="{e(copies[m.group(1)])}" rel="noreferrer">{m.group(1)}</a>' if copies.get(m.group(1)) else m.group(1), t)
        def cite(m):
            ids = re.split(r',\s*', m.group(1))
            return ('<span class="c" tabindex="0"><span class="n">' + str(len(ids)) + '</span><span class="pop">'
                    + ' '.join(f'<a href="facts.html#{i}">{i}</a>' for i in ids) + '</span></span>')
        return CITE.sub(cite, t)
    out, para, lst, tbl, heads = [], [], None, [], []
    def flush():
        nonlocal para, lst, tbl
        if para: out.append('<p>' + inline(' '.join(para)) + '</p>'); para = []
        if lst: out.append(f'</{lst}>'); lst = None
        if tbl:
            body = [r for r in tbl if not re.fullmatch(r'\|?[\s:|-]+\|?', r)]
            out.append('<div class="tw"><table>' + ''.join('<tr>' + ''.join(f'<{"th" if i == 0 else "td"}>{inline(c.strip())}</{"th" if i == 0 else "td"}>'
                       for c in r.strip().strip('|').split('|')) + '</tr>' for i, r in enumerate(body)) + '</table></div>'); tbl = []
    for line in md.split('\n'):
        s = line.rstrip()
        if not s.strip(): flush(); continue
        m = re.match(r'(#{1,4})\s+(.*)', s)
        if m:
            flush(); n = len(m.group(1)); hid = 'top' if n == 1 else re.sub(r'[^a-z0-9]+', '-', m.group(2).lower()).strip('-')[:48]
            while any(h[1] == hid for h in heads): hid += '-'
            heads.append((n, hid, m.group(2))); out.append(f'<h{n} id="{hid}">{inline(m.group(2))}</h{n}>'); continue
        if s.lstrip().startswith('|'):
            if para or lst: flush()
            tbl.append(s); continue
        m = re.match(r'\s*(?:[-*]|(\d+)[.)])\s+(.*)', s)
        if m:
            kind = 'ol' if m.group(1) else 'ul'
            if para or tbl or (lst and lst != kind): flush()
            if not lst: lst = kind; out.append(f'<{kind}>')
            out.append('<li>' + inline(m.group(2)) + '</li>'); continue
        if lst and line.startswith(('  ', '\t')): out[-1] = out[-1][:-5] + ' ' + inline(s.strip()) + '</li>'; continue
        if lst or tbl: flush()
        para.append(s.strip())
    flush()
    first = next(k for k, x in enumerate(out) if x.startswith('<h2'))
    toc, open_ = ['<nav class="toc"><strong>Contents</strong>'], False
    for n, hid, text in heads:
        plain = e(re.sub(r'[*`]', '', text))
        if n == 2:
            if open_: toc.append('</details>')
            toc.append(f'<details><summary><a href="#{hid}">{plain}</a></summary>'); open_ = True
        elif n == 3 and open_: toc.append(f'<div><a href="#{hid}">{plain}</a></div>')
    toc.append('</details></nav>' if open_ else '</nav>')
    hint = ('<p class="note">A small number after a passage, like <span class="c"><span class="n">3</span></span>, counts the numbered '
            'facts behind it: point at it, or tap it, to see them, each linked to its page and the words relied on. A saved copy\'s name, '
            'such as one beginning “ms-”, links to the address the copy was taken from.</p>')
    out[first:first] = [hint, '\n'.join(toc)]
    title = re.sub(r'[*`]', '', heads[0][2]) if heads and heads[0][0] == 1 else 'The account'
    return doc(f'{title}: the account, Part 0', top(repo, './') + '\n' + '\n'.join(out), toc=True, canonical=canonical)


def facts_page(facts, repo, canonical):
    by = {}
    for r in facts: by.setdefault(r['fact_id'], []).append(r)
    out = [top(repo, 'facts.html'), '<h1>The facts Part 0 cites</h1>',
           f'<p class="note">{len(by)} fact numbers, in the order of their numbers. For each: the fact as the account states it, then '
           'the words of each page it rests on, the page, and when the copy that was read was saved, with the start of its SHA-256 '
           '(the whole value is in facts.tsv). A fact resting on several pages has several entries.</p>']
    key = lambda x: [int(y) if y.isdigit() else y for y in re.split(r'(\d+)', x)]
    for i in sorted(by, key=key):
        rs = by[i]
        out.append(f'<div class="fact" id="{e(i)}"><h3>{e(i)}</h3><p class="meta">{" · ".join(e(x) for x in (rs[0]["date"], rs[0]["basis"]) if x)}</p><p>{e(rs[0]["fact"])}</p><ul>')
        for r in rs:
            saved = ' · copy saved ' + e(r['copy_saved_utc']) if r['copy_saved_utc'] else ''
            fp = ' · sha256 ' + e(r['copy_sha256'][:12]) if r['copy_sha256'] else ''
            out.append(f'<li><blockquote>{e(r["page_words"])}</blockquote><p class="meta">{e(r["site"])} · '
                       f'<a href="{e(r["address"])}" rel="noreferrer">{e(r["address"][:96])}</a>{saved}{fp}</p></li>')
        out.append('</ul></div>')
    return doc('The facts Part 0 cites: the account, Part 0', '\n'.join(out), canonical=canonical)


def pages(top_dir, site_url, repo_url):
    """{relative path: text} for the account's two pages; empty when the repository holds no account."""
    A = Path(top_dir) / 'account'
    if not (A / 'PART0.md').is_file(): return {}
    copies = {r['saved_page']: r['address'] for r in rows(A / 'saved_pages.tsv') if r['address'].split(':', 1)[0] in ('http', 'https')}
    md = (A / 'PART0.md').read_text(encoding='utf-8')
    facts = rows(A / 'facts.tsv')
    cited = set(re.findall(FACT, md)); held = {r['fact_id'] for r in facts}
    assert cited <= held, ('fact numbers in PART0.md without a row in facts.tsv', sorted(cited - held)[:5])
    return {'account/index.html': account_page(md, copies, repo_url, site_url + 'account/'),
            'account/facts.html': facts_page(facts, repo_url, site_url + 'account/facts.html')}
