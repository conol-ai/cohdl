#!/usr/bin/env python3
"""Controls for phase3_oracles.py: each oracle is shown to fail when its claim
is false and to pass when it is true, on disposable copies of site/public.

    python3 -I design/tools/phase3_controls.py

Nothing in the checkout is written. Exits 0 only if every control behaved as
wanted; the last line says how many did.
"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
TMP = Path(tempfile.mkdtemp(prefix="phase3-controls-"))
TOOL = REPO / "design/tools/phase3_oracles.py"
TALLY = {"as wanted": 0, "WRONG": 0}
def fresh():
    root = TMP/'public'
    if root.exists(): shutil.rmtree(root)
    for p in (REPO/'site/public').rglob('*.html'):
        dst = root/p.relative_to(REPO/'site/public'); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, dst)
    return root
def run(cmd, root, tool=TOOL, extra=()):
    r = subprocess.run([sys.executable, '-I', str(tool), cmd, '--root', str(root), *extra], capture_output=True, text=True)
    return r.returncode, r.stdout.strip().splitlines()
def edit(root, rel, a, b, count=1):
    p = root/rel; s = p.read_text()
    assert s.count(a) >= 1, (rel, a)
    p.write_text(s.replace(a, b, count))
def show(name, want, got):
    code, lines = got
    verdict = 'as wanted' if (code == 0) == (want == 'pass') else 'WRONG'
    TALLY[verdict] += 1
    print(f'{name}: wants {want}, exit {code} [{verdict}]')
    for l in lines[-3:]: print('     ', l[:170])
P11 = 'blog/cohdl-0-11-0/index.html'
LEDE = re.search(r'<p class="head__lede t-lead">.*?</p>', (REPO/'site/public'/P11).read_text(), re.S).group(0)

r = fresh(); show('A2 base (0-11-0 only)', 'fail', run('skeleton', r))
r = fresh(); [(r/'blog'/d.name).exists() and d.name != 'cohdl-0-11-0' and shutil.rmtree(r/'blog'/d.name) for d in list((r/'blog').iterdir()) if d.is_dir()]
show('A2 the converted post alone', 'pass', run('skeleton', r))
def only11():
    root = fresh()
    for d in list((root/'blog').iterdir()):
        if d.is_dir() and d.name != 'cohdl-0-11-0': shutil.rmtree(d)
    return root
r = only11(); edit(r, P11, LEDE, ''); edit(r, P11, '<dl class="postmeta">', LEDE + '<dl class="postmeta">'); show('A2 c1 lede moved beside the article', 'fail', run('skeleton', r))
r = only11(); edit(r, P11, LEDE, ''); show('A2 c2 lede removed', 'fail', run('skeleton', r))
r = only11(); edit(r, P11, '<article class="prose">', '<article class="prose"><aside>x</aside>'); show('A2 c3 aside inside the article', 'fail', run('skeleton', r))
r = only11(); edit(r, P11, '<article class="prose">', '<aside>x</aside><article class="prose">'); show('A2 c4 aside outside the article', 'fail', run('skeleton', r))
r = only11(); edit(r, P11, '<dt>Author</dt>', '<dt>Reading time</dt>'); show('A2 c5 an invented fact in the margin', 'fail', run('skeleton', r))

r = fresh(); show('A4 base', 'pass', run('words', r))
r = fresh(); edit(r, 'blog/cohdl-0-10-0/index.html', 'A library part can now name', 'A library part may now name'); show('A4 c1 lede rewritten (outside article)', 'fail', run('words', r))
r = fresh(); s = (r/'blog/cohdl-0-9-0/index.html').read_text(); m = re.search(r'<article.*?(<p>.*?</p>)', s, re.S); (r/'blog/cohdl-0-9-0/index.html').write_text(s.replace(m.group(1), '', 1)); show('A4 c2 a paragraph removed', 'fail', run('words', r))
r = fresh(); edit(r, 'blog/cohdl-0-7-0/index.html', '    <span class="c-kw">ports</span>', '  <span class="c-kw">ports</span>'); show('A4 c3 code re-indented', 'fail', run('words', r))
r = fresh(); edit(r, 'blog/cohdl-0-9-0/index.html', 'Tony Huang', 'T. Huang'); show('A4 c4 author changed', 'fail', run('words', r))
r = fresh(); s = (r/'blog/cohdl-0-6-0/index.html').read_text(); body = s[s.find('<body'):]
body2 = body.replace('→', '›').replace('<em>', '<strong>').replace('</em>', '</strong>').replace('<br /><strong>and the STM32 Catalog</strong>', ' and the STM32 Catalog').replace('class="c-kw"', 'class="k"')
(r/'blog/cohdl-0-6-0/index.html').write_text(s[:s.find('<body')] + body2); show('A4 c5 only the allowed substitutions (0-6-0)', 'pass', run('words', r))

r = only11(); show('A8 the converted post alone', 'pass', run('markup', r))
r = only11(); edit(r, P11, '<meta name="description" content="', '<meta name="description" content="File → Import. '); show('A8 c1 arrow in a meta description', 'pass', run('markup', r))
r = only11(); edit(r, P11, 'was released on', '→ was released on'); show('A8 c2 arrow in running prose', 'fail', run('markup', r))
r = only11(); edit(r, P11, 'was released on', '<em>was</em> released on'); show('A8 c3 an em in running prose', 'fail', run('markup', r))

# A9: a private copy of the tool and its pins, pointed at the real repository for git.
def tool_copy():
    d = TMP/'design/tools'
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    for n in ('phase3_oracles.py', 'phase3-old-sheet-base3.txt', 'phase3-post-words.txt'):
        shutil.copy(REPO/'design/tools'/n, d/n)
    return d
OLD = '<link rel="stylesheet" href="/css/style.css" />'
NEWPAGE = '<!doctype html><html><head>' + OLD + '</head><body></body></html>'
G = ('--repo', str(REPO))
r = fresh(); d = tool_copy(); show('A9 base', 'pass', run('old-sheet', r, d/'phase3_oracles.py', G))
r = fresh(); d = tool_copy(); (r/'new').mkdir(); (r/'new/index.html').write_text(NEWPAGE); show('A9 c1 a new old-sheet page', 'fail', run('old-sheet', r, d/'phase3_oracles.py', G))
r = fresh(); d = tool_copy(); (r/'new').mkdir(); (r/'new/index.html').write_text(NEWPAGE)
pin = d/'phase3-old-sheet-base3.txt'; pin.write_text(''.join(sorted(pin.read_text().splitlines(True) + ['new/index.html\n'])))
show('A9 c2 page and list entry added together', 'fail', run('old-sheet', r, d/'phase3_oracles.py', G))
t = d/'phase3_oracles.py'; t.write_text(re.sub(r'OLD_PIN_SHA256 = "[0-9a-f]+"', 'OLD_PIN_SHA256 = "%s"' % hashlib.sha256(pin.read_bytes()).hexdigest(), t.read_text()))
show('A9 c3 page, entry and the tool\'s own hash all edited', 'fail', run('old-sheet', r, t, G))
r = fresh(); d = tool_copy(); (r/'new').mkdir(); (r/'new/index.html').write_text(NEWPAGE); (r/'404.html').unlink()
pin = d/'phase3-old-sheet-base3.txt'; pin.write_text(''.join(sorted([l for l in pin.read_text().splitlines(True) if l != '404.html\n'] + ['new/index.html\n'])))
t = d/'phase3_oracles.py'; t.write_text(re.sub(r'OLD_PIN_SHA256 = "[0-9a-f]+"', 'OLD_PIN_SHA256 = "%s"' % hashlib.sha256(pin.read_bytes()).hexdigest(), t.read_text()))
show('A9 c4 one path swapped for another, count still 52', 'fail', run('old-sheet', r, t, G))
r = fresh(); d = tool_copy(); (r/'404.html').unlink(); show('A9 c5 a page deleted, not converted', 'fail', run('old-sheet', r, d/'phase3_oracles.py', G))
r = fresh(); d = tool_copy(); s = (r/'404.html').read_text(); s = re.sub(r'<link[^>]*rel="stylesheet"[^>]*>\s*', '', s).replace('</head>', '<link rel="stylesheet" href="/css/tokens.css" /><link rel="stylesheet" href="/css/system.css" /><link rel="stylesheet" href="/css/site.css" /></head>'); (r/'404.html').write_text(s)
show('A9 c6 a page honestly converted', 'pass', run('old-sheet', r, d/'phase3_oracles.py', G))
r = fresh(); d = tool_copy(); s = (r/'404.html').read_text(); (r/'404.html').write_text(re.sub(r'<link[^>]*rel="stylesheet"[^>]*>\s*', '', s)); show('A9 c7 a page stripped of every sheet', 'fail', run('old-sheet', r, d/'phase3_oracles.py', G))
NEW3 = '<link rel="stylesheet" href="/css/tokens.css" /><link rel="stylesheet" href="/css/system.css" /><link rel="stylesheet" href="/css/site.css" /></head>'
def convert(root, rel):
    s = (root/rel).read_text()
    (root/rel).write_text(re.sub(r'<link[^>]*rel="stylesheet"[^>]*>\s*', '', s).replace('</head>', NEW3))
POSTS = [l for l in (REPO/'design/tools/phase3-old-sheet-base3.txt').read_text().split() if l.startswith('blog/')]
E = G + ('--phase-end',)
r = fresh(); d = tool_copy(); show('A9 c8 phase end, nothing converted', 'fail', run('old-sheet', r, d/'phase3_oracles.py', E))
r = fresh(); d = tool_copy(); [convert(r, p) for p in POSTS[:8]]; show('A9 c9 phase end, eight of the nine posts converted', 'fail', run('old-sheet', r, d/'phase3_oracles.py', E))
r = fresh(); d = tool_copy(); [convert(r, p) for p in POSTS]; show('A9 c10 phase end, the nine posts converted', 'pass', run('old-sheet', r, d/'phase3_oracles.py', E))
r = fresh(); d = tool_copy(); [convert(r, p) for p in POSTS + ['404.html']]; show('A9 c11 phase end, the nine and a page nobody authorised', 'fail', run('old-sheet', r, d/'phase3_oracles.py', E))
shutil.rmtree(TMP)
print(f"controls: {TALLY['as wanted']} as wanted, {TALLY['WRONG']} wrong")
sys.exit(1 if TALLY["WRONG"] or not TALLY["as wanted"] else 0)
