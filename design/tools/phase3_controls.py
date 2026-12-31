#!/usr/bin/env python3
"""Controls for phase3_oracles.py, and the end state it must report.

    python3 -I design/tools/phase3_controls.py base [--root DIR]
    python3 -I design/tools/phase3_controls.py end

base  The 29 controls: each oracle is shown to fail when its claim is false
      and to pass when it is true, on disposable copies of the pages as the
      base commit holds them. The pages come out of git at BASE3, so this
      mode gives the same answer on any checkout, finished or not: what it
      tests is the oracle in this checkout, not the pages in it. With
      --root DIR the copies are made from DIR instead, and the run is
      REFUSED (exit 2) unless DIR's pages are the base's, byte for byte:
      controls built on converted pages do not mean anything.

end   The lines the oracles must print on this checkout when Phase 3 is
      done. Each is compared exactly. On an unfinished tree it exits 1 and
      says which are not yet so.

The first line printed says which mode ran. A mode must be named. Nothing in
the checkout is written. Exit 0: every control behaved as wanted (base), or
every line is as required (end). Exit 2: the run could not mean anything.
"""
import hashlib
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
TOOL = REPO / "design/tools/phase3_oracles.py"
BASE3 = "2077ae128b7207bec88540760d5782f688c4f1b9"
TALLY = {"as wanted": 0, "WRONG": 0}
TMP = None   # the disposable directory, made in base()
SRC = None   # the pages every control starts from


def refuse(why):
    print(f"REFUSED: {why}")
    if TMP is not None:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(2)


def base_blobs():
    """path under site/public -> git blob id, for every page BASE3 holds."""
    shown = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", BASE3, "--", "site/public"],
                           capture_output=True, text=True)
    if shown.returncode != 0:
        refuse(f"{BASE3[:8]} is not in this repository's object store, so the base's pages cannot be read "
               f"(a shallow clone?): {shown.stderr.strip()}")
    blobs = {}
    for line in shown.stdout.splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".html"):
            blobs[path[len("site/public/"):]] = meta.split()[2]
    return blobs


def pages_from_git(dst):
    packed = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", BASE3, "--",
                             ":(glob)site/public/**/*.html"], capture_output=True)
    if packed.returncode != 0:
        refuse(f"git archive {BASE3[:8]} failed: {packed.stderr.decode().strip()}")
    with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
        for member in tar.getmembers():
            if member.isfile():
                out = dst / member.name[len("site/public/"):]
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tar.extractfile(member).read())


def must_be_the_base(root, said):
    """A control is a known change to a known page. Refuse anything else."""
    want = base_blobs()
    have = {}
    for p in root.rglob("*.html"):
        data = p.read_bytes()
        have[str(p.relative_to(root))] = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    differ = sorted(k for k in want if k in have and have[k] != want[k])
    missing = sorted(k for k in want if k not in have)
    extra = sorted(k for k in have if k not in want)
    if differ or missing or extra:
        named = ", ".join((differ + missing + extra)[:3])
        refuse(f"{said} is not the base. Of the {len(want)} pages {BASE3[:8]} holds, {len(differ)} differ, "
               f"{len(missing)} are missing and {len(extra)} are new here (first: {named}). The base controls "
               f"change unconverted pages in known ways; run `base` with no --root, which reads the base's "
               f"pages from git, or run `end` to check a finished tree.")
    return len(want)


def fresh():
    root = TMP/'public'
    if root.exists(): shutil.rmtree(root)
    shutil.copytree(SRC, root)
    return root
def run(cmd, root, tool=TOOL, extra=()):
    r = subprocess.run([sys.executable, '-I', str(tool), cmd, '--root', str(root), '--historical', *extra], capture_output=True, text=True)
    return r.returncode, r.stdout.strip().splitlines()
def edit(root, rel, a, b, count=1):
    p = root/rel; s = p.read_text()
    if a not in s:
        refuse(f"a control cannot be built: {rel} does not hold {a!r}")
    p.write_text(s.replace(a, b, count))
def show(name, want, got):
    code, lines = got
    verdict = 'as wanted' if (code == 0) == (want == 'pass') else 'WRONG'
    TALLY[verdict] += 1
    print(f'{name}: wants {want}, exit {code} [{verdict}]')
    for l in lines[-3:]: print('     ', l[:170])
def controls():
    P11 = 'blog/cohdl-0-11-0/index.html'
    LEDE = re.search(r'<p class="head__lede t-lead">.*?</p>', (SRC/P11).read_text(), re.S).group(0)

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
    return 1 if TALLY["WRONG"] or TALLY["as wanted"] != 29 else 0


# --- end: what the oracles must print on a finished tree ----------------------

END_STATE = [
    ("words", (), ["words: 79 slots read, 79 pinned, 0 changed"]),
    ("skeleton", (), ["skeleton: 10 posts read, 0 not the template"]),
    ("markup", (), ["markup: 10 posts read, 0 with old markup"]),
    ("old-sheet", ("--phase-end",),
     ["old-sheet: pinned 52 (sha256 36791e4d91b3b8fb), now 43, added 0, removed 9, of which converted 9",
      "phase end: 9 posts due, 9 left the old sheet, 0 others left it"]),
    ("cases", (), ["cases: 58 states, 174 cases, 10 route identities"]),
    ("old-classes", (), ["old-classes: 342 names at 2077ae12"]),
]


def end_state():
    print(f"mode: end. The oracles on this checkout's pages ({REPO / 'site/dist'}), "
          f"against the lines a finished Phase 3 prints.")
    good = 0
    for cmd, extra, wanted in END_STATE:
        r = subprocess.run([sys.executable, "-I", str(TOOL), cmd, *extra], capture_output=True, text=True)
        lines = r.stdout.strip().splitlines()
        # `cases` ends its line with the list of identities; the count before it is what is required.
        met = r.returncode == 0 and all(any(l.strip() == w or l.strip().startswith(w + ":") for l in lines)
                                        for w in wanted)
        good += met
        name = " ".join((cmd,) + extra)
        print(f"{'as required' if met else 'NOT YET    '}  {name}: exit {r.returncode}")
        for w in wanted:
            found = next((l.strip() for l in lines if l.strip().split(":")[0] == w.split(":")[0]), "(no such line)")
            print(f"      wants  {w}")
            if not met:
                print(f"      found  {found[:len(w) + 60]}")
    print(f"end state: {good} of {len(END_STATE)} as required")
    return 0 if good == len(END_STATE) else 1


def base(argv):
    global TMP, SRC
    TMP = Path(tempfile.mkdtemp(prefix="phase3-controls-"))
    SRC = TMP / "base"
    if "--root" in argv:
        given = Path(argv[argv.index("--root") + 1]).resolve()
        if not given.is_dir():
            refuse(f"--root {given} is not a directory")
        for p in given.rglob("*.html"):
            dst = SRC / p.relative_to(given); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, dst)
        count = must_be_the_base(SRC, str(given))
        print(f"mode: base. The 29 controls, on copies of the {count} pages in {given}, "
              f"which are byte for byte the pages {BASE3[:8]} holds.")
    else:
        pages_from_git(SRC)
        count = must_be_the_base(SRC, f"what git archive {BASE3[:8]} gave")
        print(f"mode: base. The 29 controls, on copies of the {count} pages {BASE3[:8]} holds, read from git. "
              f"This checkout's own pages are not read.")
    return controls()


def main(argv):
    if len(argv) < 2 or argv[1] not in ("base", "end"):
        print(__doc__)
        print("Say which: base or end.")
        return 2
    return base(argv) if argv[1] == "base" else end_state()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
