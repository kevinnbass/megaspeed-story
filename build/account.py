"""Build the account's two pages from the files in account/. Run by build/build.py; standard library only.

    account/PART0.md        ->  account/index.html   Part 0 of the account as a page; each fact number opens its row in facts.html,
                                                     each saved copy's name links to the address that copy was taken from
    account/facts.tsv       ->  account/facts.html   one block per fact number: the fact, the words of the page, the page
    account/saved_pages.tsv     (read for the links)

The pages use the reader's own text typefaces and hold no script.
"""
import csv, html, json, re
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
.c .n,.ex .n{margin-left:.2em;padding:.12rem .34rem;border:1px solid var(--rule);border-radius:.6rem;background:var(--soft);color:var(--mute);font-size:.62rem;font-weight:600;line-height:1;vertical-align:.5em}
.c:hover .n,.c:focus .n,.c:focus-within .n{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.c .pop{display:none;position:absolute;left:0;right:0;z-index:5;margin-top:.45rem;padding:.15rem 0;white-space:normal;text-align:left;background:var(--bg);border:1px solid var(--rule);border-radius:10px;box-shadow:0 12px 34px rgba(0,0,0,.18);font:.8rem/1.5 system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:var(--ink);max-height:min(28rem,62vh);overflow:auto;overscroll-behavior:contain}
.c:hover .pop,.c:focus .pop,.c:focus-within .pop{display:block}
.pop>a{display:inline-block;margin:.4rem 0 .4rem .85rem;font:.74rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.pop .src{padding:.7rem .95rem .6rem;border-top:1px solid var(--rule)}.pop .src:first-child{border-top:0}
.pop .sm{font-size:.7rem;letter-spacing:.02em;color:var(--mute);margin:0 0 .3rem}.pop .sf{margin:0 0 .45rem;font-size:.84rem;line-height:1.45}
.pop blockquote{margin:0 0 .5rem;padding:0 0 0 .75rem;border-left:2px solid var(--rule);font:italic .86rem/1.5 Charter,'Iowan Old Style','Noto Serif',Georgia,serif;color:var(--mute);overflow-wrap:anywhere}
.pop .sl a{margin-right:1.1rem;font-size:.75rem;white-space:nowrap}td .c .pop{min-width:min(22rem,80vw)}
@media (max-width:40rem){.c:focus .pop,.c:focus-within .pop{position:fixed;left:0;right:0;bottom:0;top:auto;margin:0;max-height:58vh;border-radius:16px 16px 0 0;box-shadow:0 -10px 34px rgba(0,0,0,.28);padding-bottom:env(safe-area-inset-bottom)}}
nav.toc{font-size:.86rem;line-height:1.45;margin:1.4rem 0 2.5rem;padding:1rem 1.1rem;background:var(--soft);border-radius:8px}
nav.toc strong{display:block;font-size:.72rem;letter-spacing:.07em;text-transform:uppercase;color:var(--mute);margin-bottom:.5rem}
nav.toc a{color:inherit;text-decoration:none}nav.toc a:hover{text-decoration:underline}
nav.toc details{margin:.3rem 0}nav.toc summary{cursor:pointer}nav.toc summary::marker{color:var(--mute)}nav.toc details div{margin:.22rem 0 .22rem 1.1rem;color:var(--mute)}
.fact{padding:1rem 0 .4rem;border-top:1px solid var(--rule)}.fact:target{background:var(--soft);box-shadow:-.8rem 0 0 var(--soft),.8rem 0 0 var(--soft);border-top-color:transparent}.fact:target h3{color:var(--link)}
.fact h3{font-size:1rem;margin:0 0 .3rem}.fact blockquote,.fact .meta{overflow-wrap:anywhere}.meta{font-size:.74rem;line-height:1.5;color:var(--mute);margin:0 0 .9rem}.fact ul{list-style:none;padding-left:0}
@media (min-width:80rem){body.has-toc{margin-left:calc(19rem + max(1rem,(100vw - 62rem)/2 - 1rem))}nav.toc{position:fixed;top:1.25rem;left:1.25rem;width:16.5rem;max-height:calc(100vh - 2.5rem);overflow:auto;margin:0}}
.pager{display:flex;justify-content:space-between;gap:1rem;font:.84rem/1.4 system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;margin:0 0 2.2rem;padding:.7rem 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.pager>span{flex:1 1 0;min-width:0}.pager .mid{flex:none;white-space:nowrap;align-self:center}.c{-webkit-tap-highlight-color:transparent}.pager a{text-decoration:none}.pager a:hover{text-decoration:underline}.pager .mid{color:var(--mute)}.pager span:last-child{text-align:right}
.parts{list-style:none;padding:0;margin:1rem 0 2.5rem;border-top:1px solid var(--rule)}.parts li{margin:0;padding:.85rem 0;border-bottom:1px solid var(--rule)}
.parts a{font:600 1.05rem/1.35 system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;text-decoration:none}.parts .meta{margin:.2rem 0 0}
@media (max-width:40rem){body{font-size:1rem;padding:1.2rem 1.05rem 4rem}h1{font-size:1.7rem}h2{font-size:1.32rem;margin-top:3rem}}
@media print{nav.toc,.pop,.top{display:none}body{max-width:none;margin:0}}"""

FACT = r'[A-Z]\d{1,2}-\d{1,3}-\d{1,3}'
CITE = re.compile(r' ?\[(' + FACT + r'(?:,\s*' + FACT + r')*)\]')
COPY = re.compile(r'(?<![\w/.-])((?:ms|man|cn|art|tb)-[a-z0-9][a-z0-9-]*[a-z0-9])(?![\w-])')
e = lambda s: html.escape(str(s), quote=True)
JS = ("(function(){var C={};function J(u){return C[u]||(C[u]=fetch(u).then(function(r){return r.ok?r.json():{}}).catch(function(){return {}}))}"
      "function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}"
      "function fill(c){if(c.getAttribute('data-f'))return;c.setAttribute('data-f','1');var p=c.querySelector('.pop');if(!p)return;var as=[].slice.call(p.querySelectorAll('a'));"
      "Promise.all(as.map(function(a){var h=a.getAttribute('href'),k=h.split('#');return J(k[0].replace(/\\.html$/,'.json')).then(function(d){return [h,k[1],d[k[1]]]})})).then(function(rs){"
      "if(!rs.some(function(r){return r[2]}))return;var f=document.createDocumentFragment();rs.forEach(function(r){var h=r[0],id=r[1],x=r[2],s=el('div','src');"
      "if(!x){var a=el('a',null,id);a.href=h;s.appendChild(a);f.appendChild(s);return}var s0=x.s[0]||[];s.appendChild(el('div','sm',[s0[0],x.d,x.b,id].filter(Boolean).join(' \u00b7 ')));"
      "s.appendChild(el('p','sf',x.f));if(s0[2])s.appendChild(el('blockquote',null,s0[2]));var l=el('div','sl');"
      "if(/^https?:/.test(s0[1]||'')){var o=el('a',null,'Open the page');o.href=s0[1];o.rel='noreferrer';l.appendChild(o)}"
      "var m=el('a',null,x.n>1?'All '+x.n+' passages':'The entry');m.href=h;l.appendChild(m);s.appendChild(l);f.appendChild(s)});p.textContent='';p.appendChild(f)})}"
      "function on(e){var c=e.target&&e.target.closest&&e.target.closest('.c');if(c)fill(c)}document.addEventListener('mouseover',on);document.addEventListener('focusin',on)})();")


def shown(t):
    """Page words as the page shows them: a saved copy's text can hold the page's own markup (tags, escaped quotes, *emphasis*); the TSV keeps the words exactly."""
    t = re.sub(r'<[^>]{1,400}>', '', str(t)).replace('\\"', '"')
    t = re.sub(r'(?<![\w*])\*(?=\S)([^*\n]{1,300}?)(?<=\S)\*(?![\w*])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()


def facts_json(facts):
    """{fact number: {f: fact, d: date, b: basis, s: [[site, address, page words (cut at about 420 characters)], ...] (the first two), n: rows}} for the popovers."""
    by = {}
    for r in facts: by.setdefault(r['fact_id'], []).append(r)
    cut = lambda t: t if len(t) <= 420 else t[:420].rsplit(' ', 1)[0] + '\u2026'
    return json.dumps({i: {'f': rs[0]['fact'], 'd': rs[0]['date'], 'b': rs[0]['basis'], 's': [[r['site'], r['address'], cut(shown(r['page_words']))] for r in rs[:2]], 'n': len(rs)}
                       for i, rs in sorted(by.items(), key=lambda x: KEY(x[0]))}, ensure_ascii=False, separators=(',', ':')) + '\n'


def rows(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def doc(title, body, toc=False, canonical='', script=''):
    link = f'<link rel="canonical" href="{e(canonical)}">' if canonical else ''
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title>{link}<style>{CSS}</style></head><body{" class=" + chr(34) + "has-toc" + chr(34) if toc else ""}>\n' + body + (f'\n<script>{script}</script>' if script else '') + '\n</body></html>\n')


def top(repo, here, extra=(), links=None):
    links = links or [('../', 'The 14 slides'), ('./', 'The account, Part 0'), ('facts.html', 'Its facts'), *extra, (repo, 'The repository')]
    return '<div class="top">' + ''.join(f'<a href="{e(h)}">{e(t)}</a>' if h != here else f'<span>{e(t)}</span>' for h, t in links) + '</div>'


def account_page(md, copies, repo, canonical, href=lambda i: f'facts.html#{i}', title=None, bar=None, hint=None, links=None, levels=(2, 3), at=0):
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'(?<![*\w])\*([^*\n]+?)\*(?![*\w])', r'<em>\1</em>', t)
        t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
        if links is not None: t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{e(links.get(m.group(2), m.group(2)))}">{m.group(1)}</a>', t)
        t = COPY.sub(lambda m: f'<a class="sv" href="{e(copies[m.group(1)])}" rel="noreferrer">{m.group(1)}</a>' if copies.get(m.group(1)) else m.group(1), t)
        def cite(m):
            ids = re.split(r',\s*', m.group(1))
            return ('<span class="c" tabindex="0"><span class="n">' + str(len(ids)) + '</span><span class="pop">'
                    + ' '.join(f'<a href="{e(href(i))}">{i}</a>' for i in ids) + '</span></span>')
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
        m = re.match(r'(#{1,6})\s+(.*)', s)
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
    first = next(k for k, x in enumerate(out) if x.startswith('<h2')) + at
    toc, open_ = ['<nav class="toc"><strong>Contents</strong>'], False
    for n, hid, text in heads:
        plain = e(re.sub(r'[*`]', '', text))
        if n == levels[0]:
            if open_: toc.append('</details>')
            toc.append(f'<details><summary><a href="#{hid}">{plain}</a></summary>'); open_ = True
        elif n == levels[1] and open_: toc.append(f'<div><a href="#{hid}">{plain}</a></div>')
    toc.append('</details></nav>' if open_ else '</nav>')
    hint = hint or ('<p class="note">A small number after a passage, like <span class="ex"><span class="n">3</span></span>, counts the numbered '
            'facts behind it: point at it, or tap it, to see them, each linked to its page and the words relied on. A saved copy\'s name, '
            'such as one beginning “ms-”, links to the address the copy was taken from.</p>')
    out[first:first] = [hint] + (['\n'.join(toc)] if open_ else [])      # a page with no heading at levels[0] gets no contents box (it would be empty)
    if title is None:
        title = re.sub(r'[*`]', '', heads[0][2]) if heads and heads[0][0] == 1 else 'The account'; title = f'{title}: the account, Part 0'
    body = '\n'.join(out)
    return doc(title, (bar or top(repo, './')) + '\n' + body, toc=open_, canonical=canonical, script=JS if 'class="c"' in body else '')


def facts_page(facts, repo, canonical, head='The facts Part 0 cites', bar=None, title=None, what=None, tsv='facts.tsv'):
    by = {}
    for r in facts: by.setdefault(r['fact_id'], []).append(r)
    out = [bar or top(repo, 'facts.html'), f'<h1>{e(head)}</h1>',
           f'<p class="note">{what or str(len(by)) + " fact numbers"}, in the order of their numbers. For each: the fact as the account states it, then '
           'the words of each page it rests on, the page, and when the copy that was read was saved, with the start of its SHA-256 '
           f'(the whole value is in {tsv}). A fact resting on several pages has several entries.</p>']
    key = lambda x: [int(y) if y.isdigit() else y for y in re.split(r'(\d+)', x)]
    for i in sorted(by, key=key):
        rs = by[i]
        out.append(f'<div class="fact" id="{e(i)}"><h3>{e(i)}</h3><p class="meta">{" · ".join(e(x) for x in (rs[0]["date"], rs[0]["basis"]) if x)}</p><p>{e(rs[0]["fact"])}</p><ul>')
        for r in rs:
            saved = ' · copy saved ' + e(r['copy_saved_utc']) if r['copy_saved_utc'] else ''
            fp = ' · sha256 ' + e(r['copy_sha256'][:12]) if r['copy_sha256'] else ''
            out.append(f'<li><blockquote>{e(shown(r["page_words"]))}</blockquote><p class="meta">{e(r["site"])} · '
                       f'<a href="{e(r["address"])}" rel="noreferrer">{e(r["address"][:96]) + ("…" if len(r["address"]) > 96 else "")}</a>{saved}{fp}</p></li>')      # a shortened address says so
        out.append('</ul></div>')
    return doc(title or 'The facts Part 0 cites: the account, Part 0', '\n'.join(out), canonical=canonical)


KEY = lambda x: [int(y) if y.isdigit() else y for y in re.split(r'(\d+)', x)]
PER = 1200          # fact rows a facts page holds at most: the supplement's 28,128 rows on one page would be a page of tens of MB


def split_facts(facts):
    """[(page name, [rows])]: the rows by fact number, grouped by the number's first part (G4, L15, ...), at most PER rows a page."""
    by = {}
    for r in facts: by.setdefault(r['fact_id'], []).append(r)
    groups = {}
    for i in sorted(by, key=KEY): groups.setdefault(i.split('-')[0], []).append(i)
    out = []
    for g in sorted(groups, key=KEY):
        chunk, n, k = [], 0, 1
        many = sum(len(by[i]) for i in groups[g]) > PER
        for i in groups[g]:
            if chunk and n + len(by[i]) > PER: out.append((f'facts-{g.lower()}-{k}.html', chunk)); chunk, n, k = [], 0, k + 1
            chunk += by[i]; n += len(by[i])
        out.append((f'facts-{g.lower()}-{k}.html' if many else f'facts-{g.lower()}.html', chunk))
    return out


def parts(md, group_front=False):
    """(text before the first ## heading, [(slug, heading, text)]): one entry for each ## heading; with group_front the ## headings
    before the first '## Part ' heading make one entry, Part 0."""
    pos = [m.start() for m in re.finditer(r'(?m)^## ', md)]
    lead = md[:pos[0]] if pos else md; out = []
    for a, b in zip(pos, pos[1:] + [len(md)]):
        h = md[a + 3:md.index('\n', a)].strip(); out.append([h, md[a:b]])
    if group_front:
        k = next(j for j, (h, _) in enumerate(out) if h.startswith('Part '))
        if k: out[:k] = [['Part 0. The short account', '## Part 0. The short account\n\n' + re.sub(r'(?m)^(#{2,5}) ', r'#\1 ', ''.join(x for _, x in out[:k]))]]
    slug = lambda h: (re.match(r'(Part \d+|Appendix [A-Z])\b', h).group(1).lower().replace(' ', '-') if re.match(r'(Part \d+|Appendix [A-Z])\b', h)
                      else re.sub(r'[^a-z0-9]+', '-', h.lower()).strip('-')[:40])
    return lead, [(slug(h), h, x) for h, x in out]


def book(A, md_name, facts_name, folder, label, site_url, repo_url, copies, links, group_front):
    """{path: html} for one document (the whole account or the supplement): a contents page, a page for each part, its facts pages."""
    md = (A / md_name).read_text(encoding='utf-8'); facts = rows(A / facts_name)
    cited = set(re.findall(FACT, md)); held = {r['fact_id'] for r in facts}
    assert cited <= held, (f'fact numbers in {md_name} without a row in {facts_name}', sorted(cited - held)[:5])
    lead, ps = parts(md, group_front)
    assert len({s for s, _, _ in ps}) == len(ps), [s for s, _, _ in ps]
    fp = split_facts(facts); where = {r['fact_id']: name for name, rs in fp for r in rs}
    base = f'account/{folder}/'; out = {}
    nav = lambda here: ('<div class="top">' + ''.join(f'<a href="{e(h)}">{e(t)}</a>' if h != here else f'<span>{e(t)}</span>' for h, t in
                        [('../../', 'The 14 slides'), ('../', 'The account, Part 0'), ('../whole/', 'The whole account'), ('../supplement/', 'The supplement'),
                         ('facts.html', f'Facts of the {label}'), (repo_url, 'The repository')]) + '</div>')
    title = re.sub(r'^# ', '', lead.strip().split('\n')[0]).strip()
    for k, (slug, h, x) in enumerate(ps):
        prev = f'<a href="{ps[k - 1][0]}.html">← {e(ps[k - 1][1])}</a>' if k else '<span></span>'
        nxt = f'<a href="{ps[k + 1][0]}.html">{e(ps[k + 1][1])} →</a>' if k + 1 < len(ps) else '<span></span>'
        pager = f'<nav class="pager"><span>{prev}</span><a class="mid" href="./">Contents</a><span>{nxt}</span></nav>'
        page = account_page(x, copies, repo_url, site_url + base + f'{slug}.html', href=lambda i: f'{where[i]}#{i}', title=f'{h}: {title}',
                            bar=nav(f'{slug}.html') + pager, links=links, levels=(3, 4), at=1)
        page = re.sub(r'<h2 id="([^"]+)">(.*?)</h2>', r'<h1 id="\1">\2</h1>', page, count=1)      # the part's own heading is the page's title
        out[base + f'{slug}.html'] = page.replace('\n</body></html>', f'\n<nav class="pager" style="margin-top:3.5rem"><span>{prev}</span><a class="mid" href="./">Contents</a><span>{nxt}</span></nav>\n</body></html>', 1) if '<script>' not in page else page.replace('\n<script>', f'\n<nav class="pager" style="margin-top:3.5rem"><span>{prev}</span><a class="mid" href="./">Contents</a><span>{nxt}</span></nav>\n<script>', 1)
    size = lambda x: f'{len(re.sub(r"\\[[^\\]]*\\]", "", x).split()):,} words · {len(CITE.findall(x)):,} passages with their facts'
    toc = ''.join(f'<li><a href="{s}.html">{e(h)}</a><p class="meta">{size(x)}</p></li>' for s, h, x in ps)
    body_front = account_page('## x\n\n' + lead.split('\n', 1)[1], copies, repo_url, '', links=links, hint='<span></span>', bar='')
    intro = body_front.split('<h2 id="x">x</h2>', 1)[1].split('</body>', 1)[0] if '<h2 id="x">x</h2>' in body_front else ''
    intro = re.sub(r'<nav class="toc">.*?</nav>', '', intro, flags=re.S).replace('<span></span>', '')
    out[base + 'index.html'] = doc(f'{title}', nav('./') + f'\n<h1>{e(title)}</h1>\n{intro}\n<h2 id="parts">Parts</h2><ol class="parts">{toc}</ol>', canonical=site_url + base)
    flist = ''.join(f'<li><a href="{n}">{e(rs[0]["fact_id"])} to {e(rs[-1]["fact_id"])}</a> ({len({r["fact_id"] for r in rs}):,} facts, {len(rs):,} rows)</li>' for n, rs in fp)
    out[base + 'facts.html'] = doc(f'Facts of the {label}: {title}', nav('facts.html') + f'\n<h1>The facts the {e(label)} cites</h1><p class="note">{len(held & cited):,} fact numbers cited, '
                                   f'{len(facts):,} rows in {e(facts_name)}, on {len(fp)} pages by the first part of the number.</p><ul>{flist}</ul>', canonical=site_url + base + 'facts.html')
    for n, rs in fp:
        out[base + n.replace('.html', '.json')] = facts_json(rs)
        out[base + n] = facts_page(rs, repo_url, site_url + base + n, head=f'Facts of the {label}: {rs[0]["fact_id"]} to {rs[-1]["fact_id"]}', bar=nav(n),
                                   title=f'Facts {rs[0]["fact_id"]} to {rs[-1]["fact_id"]}: {title}', what=f'{len({r["fact_id"] for r in rs}):,} fact numbers', tsv=facts_name)
    return out


def pages(top_dir, site_url, repo_url):
    """{relative path: text} for the account's two pages; empty when the repository holds no account."""
    A = Path(top_dir) / 'account'
    if not (A / 'PART0.md').is_file(): return {}
    copies = {r['saved_page']: r['address'] for r in rows(A / 'saved_pages.tsv') if r['address'].split(':', 1)[0] in ('http', 'https')}
    md = (A / 'PART0.md').read_text(encoding='utf-8')
    facts = rows(A / 'facts.tsv')
    cited = set(re.findall(FACT, md)); held = {r['fact_id'] for r in facts}
    assert cited <= held, ('fact numbers in PART0.md without a row in facts.tsv', sorted(cited - held)[:5])
    whole = (A / 'ACCOUNT.md').is_file() and (A / 'SUPPLEMENT.md').is_file()
    extra = [('whole/', 'The whole account'), ('supplement/', 'The supplement')] if whole else []
    out = {'account/index.html': account_page(md, copies, repo_url, site_url + 'account/', bar=top(repo_url, './', extra), links={} if whole else None),      # with the whole account published, Part 0's note links to it
           'account/facts.html': facts_page([r for r in facts if r['fact_id'] in cited], repo_url, site_url + 'account/facts.html', bar=top(repo_url, 'facts.html', extra))}
    out['account/facts.json'] = facts_json([r for r in facts if r['fact_id'] in cited])
    if whole:      # the whole account and its supplement, each a contents page, a page for each part and its facts split into pages
        out.update(book(A, 'ACCOUNT.md', 'facts.tsv', 'whole', 'whole account', site_url, repo_url, copies, {'supplement.html': '../supplement/'}, True))
        out.update(book(A, 'SUPPLEMENT.md', 'supplement_facts.tsv', 'supplement', 'supplement', site_url, repo_url, copies, {}, False))
    return out
