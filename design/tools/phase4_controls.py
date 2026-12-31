#!/usr/bin/env python3
"""Controls for phase4_oracles.py, and the end state it must report.

    python3 -I design/tools/phase4_controls.py base
    python3 -I design/tools/phase4_controls.py end
    PLAYWRIGHT_MODULE=… python3 -I design/tools/phase4_controls.py browser

base  Each oracle is shown to fail when its claim is false and to pass when it
      is true, on disposable copies of the pages BASE4 holds. The pages come
      out of git, never from the checkout, so this mode gives the same answer
      on a finished tree: what it tests is this checkout's copy of the oracle.
      The generator, its sources and the three sheets come out of git at BASE4
      as well; nothing a control reads is the checkout's but the oracle itself.
      Three of the controls are whole pages converted here (a record, hiring,
      the 404): they show that the rows can all hold of one page at once.

browser  The controls of phase4_browser.mjs, in Chrome: the census of
      requests, a table at a width, a heading a link lands on. Fixtures as in
      base. It needs an installed playwright-core and exits 2 without one.

end   The lines the oracles must print on this checkout when Phase 4 is done.
      On an unfinished tree it exits 1 and says which are not yet so.

The first line printed says which mode ran, and a mode must be named. Nothing
in the checkout is written. Exit 0: every control behaved as wanted (base), or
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

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import phase4_oracles as p4  # noqa: E402

TOOL = HERE / "phase4_oracles.py"
BASE4 = p4.BASE4
TALLY = {"as wanted": 0, "WRONG": 0, "shown failing": 0, "shown passing": 0}
RAN = {}
MANIFEST = HERE / "phase4-controls.txt"
BROWSER = HERE / "phase4_browser.mjs"
BROWSER_MANIFEST = HERE / "phase4-controls-browser.txt"
TMP = SRC = FULL = None
NEW3 = "".join(f'<link rel="stylesheet" href="{h}" />' for h in p4.NEW_SHEETS)
LINK = re.compile(r'<link[^>]*rel="stylesheet"[^>]*>\s*')


def refuse(why):
    print(f"REFUSED: {why}")
    if TMP is not None:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(2)


def pages_from_git(dst):
    packed = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", BASE4, "--",
                             ":(glob)site/public/**/*.html"], capture_output=True)
    if packed.returncode != 0:
        refuse(f"{BASE4[:8]} cannot be read from this repository (a shallow clone?): "
               f"{packed.stderr.decode().strip()}")
    with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
        for member in tar.getmembers():
            if member.isfile():
                out = dst / member.name[len("site/public/"):]
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tar.extractfile(member).read())


def sheets_from_git():
    """BASE4's three sheets; and the same with the one class this phase adds."""
    for name, more in (("css3", ""), ("css3x", "\n.tbl--labelled { }\n.tbl__val { }\n")):
        d = TMP / name
        d.mkdir()
        for sheet in p4.NEW_FILES:
            shown = subprocess.run(["git", "-C", str(REPO), "show", f"{BASE4}:site/public/css/{sheet}"],
                                   capture_output=True, text=True)
            if shown.returncode != 0:
                refuse(f"{BASE4[:8]}:site/public/css/{sheet} cannot be read")
            (d / sheet).write_text(shown.stdout + (more if sheet == "site.css" else ""), encoding="utf-8")


def tree_from_git(dst):
    packed = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", BASE4, "--", "site/public"],
                            capture_output=True)
    with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
        for member in tar.getmembers():
            if member.isfile():
                out = dst / member.name[len("site/public/"):]
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tar.extractfile(member).read())


def fresh(only=None):
    """A copy of the base's pages; with `only`, of those pages and no others."""
    root = TMP / "public"
    if root.exists():
        shutil.rmtree(root)
    if only is None:
        shutil.copytree(SRC, root)
    else:
        for page in only:
            (root / page).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(SRC / page, root / page)
    return root


def run(cmd, root=None, tool=TOOL, extra=(), repo=None):
    args = [sys.executable, "-I", str(tool), cmd]
    if root is not None:
        args += ["--root", str(root)]
    # The fixtures are BASE4's pages, so the pins alone are what they are held to. What has been
    # published since is controlled in phase4_since_controls.py.
    r = subprocess.run(args + ["--historical", "--repo", str(repo or REPO), *extra], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def edit(root, page, a, b):
    path = root / page
    s = path.read_text(encoding="utf-8")
    if a not in s:
        refuse(f"a control cannot be built: {page} does not hold {a!r}")
    path.write_text(s.replace(a, b, 1), encoding="utf-8")


def sub(root, page, pattern, b, flags=re.S):
    path = root / page
    s, n = re.subn(pattern, b, path.read_text(encoding="utf-8"), count=1, flags=flags)
    if n != 1:
        refuse(f"a control cannot be built: {page} has nothing matching {pattern!r}")
    path.write_text(s, encoding="utf-8")


def convert(root, page):
    path = root / page
    s = path.read_text(encoding="utf-8")
    path.write_text(LINK.sub("", s).replace("</head>", NEW3 + "</head>", 1), encoding="utf-8")


def show(name, want, got, because=None):
    """One control. A control that wants a failure is as wanted only if the
    oracle exits non-zero AND prints a line matching `because`: failing for
    another reason is WRONG. What ran is checked against the committed
    manifest at the end, by identity, so a control cannot be dropped or have
    its reason loosened without the manifest's digest moving."""
    code, lines = got
    ident = " ".join(name.split()[:2])
    because = because or BECAUSE.get(ident)
    if ident in RAN:
        refuse(f"two controls are called {ident}")
    if want == "fail" and not because:
        refuse(f"{ident} wants a failure and does not say which")
    said = next((l for l in lines if because and re.search(because, l)), None)
    ok = (code == 0) if want == "pass" else (code != 0 and said is not None)
    verdict = "as wanted" if ok else "WRONG"
    RAN[ident] = (want, because or "")
    TALLY[verdict] += 1
    TALLY["shown failing" if want == "fail" else "shown passing"] += ok
    print(f"{name}: wants {want}, exit {code} [{verdict}]")
    for line in ([said] if said else []) + lines[-1:]:
        print("     ", line[:170])
    if want == "fail" and code != 0 and said is None:
        print(f"      it failed, and not for the reason written: no line matches {because!r}")


def tool_copy():
    d = TMP / "design/tools"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in HERE.glob("phase[34]*"):
        shutil.copy(f, d / f.name)
    return d


def repin(d, pin, const):
    """Edit a copied tool's own digest to agree with its edited pin."""
    t = d / "phase4_oracles.py"
    digest = hashlib.sha256((d / pin).read_bytes()).hexdigest()
    t.write_text(re.sub(const + r' = "[0-9a-f]+"', f'{const} = "{digest}"', t.read_text()))


# --- the fixture a guide has to be: both halves of the sidebar -------------------

START, ERRORS, INDEX = "docs/getting-started/index.html", "docs/errors/index.html", "docs/index.html"


def errors_done(root):
    """docs/errors as the phase leaves it: its titled callout a heading and a paragraph, and On this page."""
    sub(root, ERRORS, r'<div class="callout">\s*<span class="callout-title">(.*?)</span>(.*?)</div>',
        lambda m: "<h3>%s</h3><p>%s</p>" % (m.group(1), m.group(2).strip()))
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', (root / ERRORS).read_text(encoding="utf-8"), re.S)
    sub(root, ERRORS, r'(<nav class="aside".*?)</nav>', lambda m: m.group(1) + "<h2>On this page</h2><ul>" + "".join(
        f'<li><a href="#{i}">{h}</a></li>' for i, h in heads) + "</ul></nav>")
    return root


def whole_guide(root=None):
    """getting-started (alone, unless given a tree), with the documentation groups docs/errors has."""
    root = root or fresh([START])
    nav = re.search(r'<nav class="aside"[^>]*>(.*?)</nav>', (SRC / ERRORS).read_text(encoding="utf-8"), re.S)
    groups = nav.group(1).replace(' aria-current="true"', "").replace(
        'href="/docs/getting-started/"', 'href="/docs/getting-started/" aria-current="true"')
    sub(root, START, r'(<nav class="aside"[^>]*>)', lambda m: m.group(1) + groups)
    return root


# --- whole pages, converted: the rows can hold together ----------------------------

def base_text(page):
    return (SRC / page).read_text(encoding="utf-8")


def rebuilt(root, page, main):
    """The page's own head, the docs index's masthead and footer, and `main`."""
    own, index = base_text(page), base_text(INDEX)
    top = index[index.index("<body"):index.index("<main")].replace(' aria-current="page"', "")
    bottom = index[index.index("</main>") + len("</main>"):].replace(' aria-current="page"', "")
    (root / page).write_text(own[:own.index("<body")] + top + main + bottom, encoding="utf-8")
    convert(root, page)


def on_this_page(heads):
    return ('<nav class="aside" aria-label="On this page"><h2>On this page</h2><ul>'
            + "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in heads) + "</ul></nav>")


def record(root, page, labels=True, wrap=True):
    m = re.search(r"<main>(.*)</main>", base_text(page), re.S).group(1)
    grab = lambda pattern: re.search(pattern, m, re.S).group(1)
    crumb = " / ".join(re.findall(r"<li[^>]*>(.*?)</li>", grab(r'<ol class="crumbs">(.*?)</ol>')))
    art = grab(r'<article class="prose">(.*)</article>')
    art = re.sub(r'<div class="callout">(.*?)</div>', r"<p>\1</p>", art, flags=re.S)
    art = re.sub(r'<div class="table-scroll">(.*?)</div>', r"\1", art, flags=re.S)

    def table(found):
        t = found.group(0)
        names = [re.sub(r"<[^>]+>", "", n) for n in re.findall(r"<th>(.*?)</th>", t, re.S)]
        wide = len(names) >= p4.LABELLED_FROM
        t = t.replace("<table>", '<table class="tbl tbl--data%s">' % (" tbl--labelled" if wide else ""))
        t = t.replace("<th>", '<th scope="col">')
        if wide:
            head, body = t.split("</thead>")

            def row(r):
                cells = iter(names)

                def cell(c):
                    value = '<span class="tbl__val">%s</span>' % c.group(1) if wrap else c.group(1)
                    return "<td%s>%s</td>" % (' data-label="%s"' % next(cells) if labels else "", value)
                return re.sub(r"<td>(.*?)</td>", cell, r.group(0), flags=re.S)
            t = head + "</thead>" + re.sub(r"<tr>.*?</tr>", row, body, flags=re.S)
        return t
    art = re.sub(r"<table>.*?</table>", table, art, flags=re.S)
    art = re.sub(r"<pre>(.*?)</pre>", r'<figure class="code"><pre tabindex="0">\1</pre></figure>', art, flags=re.S)
    seen, heads = {}, []

    def h2(found):
        slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", found.group(1)).lower()).strip("-") or "section"
        seen[slug] = seen.get(slug, 0) + 1
        slug += f"-{seen[slug]}" if seen[slug] > 1 else ""
        heads.append((slug, found.group(1)))
        return f'<h2 id="{slug}">{found.group(1)}</h2>'
    art = re.sub(r"<h2>(.*?)</h2>", h2, art, flags=re.S)
    art = art.replace("← ", "‹ ").replace(" →</a>", " ›</a>").replace("<em>", "<strong>").replace("</em>", "</strong>")
    rebuilt(root, page,
            '<main id="main"><div class="wrap grid head"><p class="head__meta">%s</p><h1 class="t-title">%s</h1>'
            '<p class="head__meta">%s</p></div><div class="wrap grid page">%s<article class="prose">%s</article>'
            "</div></main>" % (crumb, grab(r'<h1 class="page-title">(.*?)</h1>'),
                               grab(r'<p class="post-meta">(.*?)</p>'), on_this_page(heads), art))


def hiring(root):
    m = re.search(r"<main[^>]*>(.*)</main>", base_text("hiring.html"), re.S).group(1)
    grab = lambda pattern, where=m: re.search(pattern, where, re.S).group(1)
    plain = lambda h: re.sub(r' class="[^"]*"', "", re.sub(r'\s*<span[^>]*aria-hidden="true">[^<]*</span>', "",
                                                          re.sub(r"<br[^>]*>", " ", h)))
    out = ["<p>%s</p>" % plain(grab(r'<div class="hiring-actions">(.*?)</div>')).strip(),
           '<h2 id="positions">Open positions</h2>', "<p>%s</p>" % grab(r'<span class="hiring-section-note">(.*?)</span>')]
    for rid, role in re.findall(r'<article class="hiring-role" id="([^"]+)"[^>]*>(.*?)</article>', m, re.S):
        content = plain(grab(r'<div class="hiring-role-content">(.*)</div>', role)).strip()
        out += ['<h3 id="%s">%s</h3>' % (rid, plain(grab(r"<h3[^>]*>(.*?)</h3>", role))),
                "<p>%s</p>" % grab(r'<p class="hiring-location">(.*?)</p>', role),
                re.sub(r'(<a href="mailto:[^"]*">.*?</a>)$', r"<p>\1</p>", content, flags=re.S)]
    contact = grab(r'<section class="hiring-contact"[^>]*>(.*?)</section>')
    contact = re.sub(r'<p class="hiring-eyebrow">.*?</p>', "", contact, flags=re.S)
    out.append(plain(re.sub(r"<h2[^>]*>", "<h2 ID>", contact)).replace("<h2 ID>", '<h2 id="apply">'))
    title = plain(grab(r"<h1[^>]*>(.*?)</h1>")).replace("<em>", "").replace("</em>", "")
    rebuilt(root, "hiring.html",
            '<main id="main"><div class="wrap grid head"><h1 class="t-title">%s</h1><p class="head__lede t-lead">%s</p>'
            '<p class="head__meta">%s</p></div><div class="wrap grid page">%s<article class="prose">%s</article></div>'
            "</main>" % (title, grab(r'<p class="hiring-lede">(.*?)</p>'),
                         plain(grab(r'<div class="hiring-meta">(.*?)</div>')).strip(),
                         on_this_page([("positions", "Open positions"),
                                       ("apply", grab(r'<h2 id="apply-title">(.*?)</h2>'))]), "".join(out)))


def record_index(root):
    page = "docs/rfcs/index.html"
    m = re.search(r"<main>(.*)</main>", base_text(page), re.S).group(1)
    grab = lambda pattern: re.search(pattern, m, re.S).group(1)
    crumb = " / ".join(re.findall(r"<li[^>]*>(.*?)</li>", grab(r'<ol class="crumbs">(.*?)</ol>')))
    rows = "".join('<tr><td class="ref">%s</td><th scope="row">%s</th><td>%s</td></tr>' % item for item in re.findall(
        r'<li class="rfc-item"><span class="rfc-no">(.*?)</span><h2 class="rfc-item-title">(.*?)</h2>'
        r'<p class="rfc-item-summary">(.*?)</p></li>', m, re.S))
    rebuilt(root, page,
            '<main id="main"><div class="wrap grid head"><p class="head__meta">%s</p><h1 class="t-title">%s</h1>'
            '<p class="head__lede t-lead">%s</p></div><div class="wrap grid page"><div class="index">'
            '<table class="tbl tbl--read tbl--meas"><thead><tr><th scope="col">Record</th><th scope="col">Title</th>'
            '<th scope="col">What it decided</th></tr></thead><tbody>%s</tbody></table></div></div></main>'
            % (crumb, grab(r'<h1 class="page-title">(.*?)</h1>'), grab(r'<p class="page-lede">(.*?)</p>'), rows))


def not_found(root):
    m = re.search(r"<main[^>]*>(.*)</main>", base_text("404.html"), re.S).group(1)
    rebuilt(root, "404.html", '<main id="main"><div class="wrap grid head"><h1 class="t-title">Nothing routes here.</h1>'
            '<p class="head__lede t-lead">%s</p></div></main>' % re.search(r'<p class="hero-lede">(.*?)</p>', m, re.S).group(1))


# --- the generator and its sources as the base has them, for the generator's oracle --

def gen_repo(name, new):
    """BASE4's generator and docs/design, with BASE4's history behind them and nothing else.

    With `new`, the generator's two old links are the three new ones: the least
    a converted generator can be, and enough for the oracle to pass on its output.
    """
    repo = TMP / name
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    common = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--git-common-dir"],
                            capture_output=True, text=True).stdout.strip()
    objects = (REPO / common).resolve() / "objects"
    (repo / ".git/objects/info/alternates").write_text(str(objects) + "\n")
    packed = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", BASE4, "--",
                             "docs/design", p4.GENERATOR], capture_output=True)
    with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
        for member in tar.getmembers():
            if member.isfile():
                out = repo / member.name
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tar.extractfile(member).read())
    if new:
        g = repo / p4.GENERATOR
        text = g.read_text(encoding="utf-8")
        old = [m.group(0) for m in LINK.finditer(text) if p4.OLD_SHEET.search(m.group(0))]
        if len(old) != 2:
            refuse(f"a control cannot be built: the generator at {BASE4[:8]} links {len(old)} old sheets, not 2")
        g.write_text(text.replace(old[0], NEW3 + "\n", 1).replace(old[1], "", 1), encoding="utf-8")
    return repo


# --- a small repository, for the order of work -----------------------------------

def history(steps):
    """A repository whose first commit is the base's pages and sheets; then one commit a step."""
    repo = TMP / "repo"
    if repo.exists():
        shutil.rmtree(repo)
    pub = repo / "site/public"
    shutil.copytree(SRC, pub)
    (pub / "css").mkdir()
    for name in p4.OLD_FILES + p4.NEW_FILES:
        (pub / "css" / name).write_text(f"/* {name} */\n")
    (repo / "site/tools").mkdir(parents=True)
    (repo / p4.GENERATOR).write_text('HEAD = """<link rel="stylesheet" href="/css/style.css" />"""\n')
    g = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=c", "-c", "user.email=c@c",
                                   "-c", "commit.gpgsign=false", *a], capture_output=True, text=True)
    g("init", "-q")
    g("add", "-A")
    g("commit", "-qm", "base")
    base = g("rev-parse", "HEAD").stdout.strip()
    for step in steps:
        step(pub, repo)
        g("add", "-A")
        g("commit", "-qm", "step", "--allow-empty")
    return repo, base


PAGES = p4.pinned_pages()
WAVE1 = sorted(p for p, r in PAGES.items() if r["wave"] == 1)
WAVE2 = sorted(p for p, r in PAGES.items() if r["wave"] == 2)
do_wave1 = lambda pub, repo: [convert(pub, p) for p in WAVE1]
do_wave2 = lambda pub, repo: [convert(pub, p) for p in WAVE2]
fix_gen = lambda pub, repo: (repo / p4.GENERATOR).write_text('HEAD = """three sheets"""\n')
do_rest = lambda pub, repo: (do_wave2(pub, repo), fix_gen(pub, repo))
delete = lambda pub, repo: [(pub / "css" / n).unlink() for n in p4.OLD_FILES]


def order(name, want, steps, because=None, end=True, listed=None):
    """listed: None, or whether the tool's own digest is edited to agree with the list."""
    repo, base = history(steps)
    tool = TOOL
    if listed is not None:
        d = tool_copy()
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        (d / "phase4-after-deletion.txt").write_text(f"{head}\ta control\n")
        if listed:
            repin(d, "phase4-after-deletion.txt", "AFTER_SHA256")
        tool = d / "phase4_oracles.py"
    r = subprocess.run([sys.executable, "-I", str(tool), "order", "--repo", str(repo), "--base", base,
                        *(["--end"] if end else [])], capture_output=True, text=True)
    show(name, want, (r.returncode, r.stdout.strip().splitlines()), because)


# What each failing control must be seen to say. A control that exits non-zero
# without a line matching its entry is WRONG: it failed, and not for its reason.
BECAUSE = {
    "inventory c1": r"the pinned list is not what d4d1ee1e holds",
    "old-sheet c1": r"added: new/index\.html links an old sheet",
    "old-sheet c2": r"the pinned list is not what d4d1ee1e holds",
    "old-sheet c3": r"gone: 404\.html is neither converted nor present",
    "old-sheet c5": r"not converted: 404\.html links \[\]",
    "old-sheet c6": r"still on an old sheet: 404\.html",
    "old-sheet c7": r"still there: css/style\.css",
    "old-sheet c9": r"a sheet nobody named: css/docs\.css",
    "old-sheet c10": r"still on an old sheet: hiring\.html",
    "old-sheet c11": r"a page nobody named: docs/new/index\.html",
    "old-sheet c12": r"gone: blog/index\.html, a page of d4d1ee1e",
    "old-sheet c13": r"not on the three sheets: blog/index\.html",
    "words c1": r"CHANGED docs/cli/index\.html body",
    "words c2": r"CHANGED docs/cli/index\.html code",
    "words c3": r"CHANGED docs/cli/index\.html links",
    "words c4": r"CHANGED docs/rfcs/rfc-020-board-outline-dxf/index\.html title",
    "words c5": r"CHANGED docs/rfcs/rfc-020-board-outline-dxf/index\.html crumb",
    "words c6": r"CHANGED docs/editors/index\.html body",
    "words c7": r"CHANGED use-cases/openmicrokbd/index\.html facts",
    "words c9": r"CHANGED docs/getting-started/index\.html body",
    "words c11": r"CHANGED docs/errors/index\.html body",
    "skeleton base": r"skeleton: 46 pages read, 45 not their skeleton",
    "skeleton c3": r"nav\.aside has no documentation groups",
    "skeleton c4": r"1 h2 in the article have no id",
    "skeleton c5": r"On this page lists 5 links and the article has 6 h2",
    "skeleton c6": r"documentation group 2 'Reference' lists 4 links, wants these 5",
    "skeleton c7": r"aria-current is on \['/docs/cli/'\]",
    "skeleton c8": r"holds \['article\.prose', 'nav\.aside'\]",
    "skeleton c9": r"article holds <aside>",
    "skeleton c10": r"a table is table, wants table\.tbl",
    "skeleton c11": r"a pre is not in a figure\.code",
    "skeleton c12": r"the head has a crumb, and this kind's way up is the sidebar",
    "skeleton c13": r"documentation group 1 is headed 'Wrong documentation group', wants 'Start here'",
    "skeleton c14": r"documentation group 1 'Start here' lists 1 links, wants these 2",
    "markup base": r"markup: 46 pages read, 44 with old markup",
    "markup c2": r"class 'zz-styled-by-nothing' is selected by none",
    "markup c3": r"<em> 'italic'",
    "markup c4": r"arrow in <p>: 'File → Import'",
    "markup c6": r"style attribute on <p>",
    "markup c7": r"links \[.*'/css/docs\.css'\]",
    "markup c9": r"a character as an icon \(ban 13\)",
    "whole c5": r"class 'tbl--labelled' is selected by none",
    "whole c6": r"7 cells not naming their column",
    "whole c7": r"header\.mast has 5 links",
    "whole c8": r"7 cells whose value is not one span\.tbl__val",
    "anchors c1": r"href='#no-such-install-the-compiler' names an id that is not on",
    "anchors c2": r"href='/docs/nope/' is no page and no file",
    "anchors c3": r"href='/docs/errors/#no-such-id' names an id that is not on docs/errors",
    "anchors c4": r"href='\.\./errors/' is not from the root",
    "anchors c5": r"href='/missing\.html#absent' is no page and no file",
    "anchors c7": r"href='/downloads/missing\.pdf' is no page and no file",
    "anchors c8": r"src='/img/nope\.png' on <img> is no file",
    "gen base": r"gen: 34 generated pages; 0 from the checkout's sources, 0 from a pinned older source, 34 not reproduced",
    "gen c2": r"rfc-020-board-outline-dxf/index\.html: not what the generator writes",
    "gen c3": r"docs/spec/index\.html: is what the generator writes from today's source",
    "gen c4": r"the generator's own template links css/style\.css",
    "gen c5": r"rfc-002-pin-connection-obligation/index\.html: not what the generator writes",
    "order c3": r"no commit deletes the old sheets",
    "order c4": r"left the old sheets while 7 of the seven the docs index links were still on them",
    "order c5": r"the old sheets are not deleted last, alone and together\. It touches 5 paths",
    "order c6": r"deletes the sheets while 1 pages still link them",
    "order c7": r"the old sheets are not deleted last, alone and together\. It touches 3 paths",
    "order c8": r"1 files still name an old sheet: site/tools/gen_design_docs\.py",
    "order c9": r"docs/cli/index\.html is on an old sheet and was not at its parent",
    "order c10": r"changes the served tree after the deletion \(1 paths: site/public/index\.html\)",
    "order c12": r"the list of commits allowed after the deletion is not the one this tool was written with",
    "cases c1": r"phase4-cases\.txt is not what the pinned pages give",
    "scripts base": r"js/home\.js: no page loads it",
    "scripts c1": r"js/main\.js: no page loads it",
    "scripts c3": r"js/gone\.js: 1 pages load it and it is not there",
    # browser mode
    "requests base": r"to the four old sheets: [1-9]",
    "requests c2": r"requested /css/style\.css \(answered 200\)",
    "requests c3": r"requested /css/style\.css \(answered 200\)",
    "requests c5": r"requested /css/style\.css \(answered 404\)",
    "tables c2": r'<code> "passive" is laid out as block, .* a box of its own',
    "tables c3": r"a cell's text is clipped",
    "tables c5": r"the value does not show its column's name",
    "tables c6": r"the value is beside the one before it, not under it",
    "headings c3": r"what is painted at its own first line .* is div\.occluding-bar, not the heading",
    "headings c4": r"its top is .* px below the viewport's",
}


def close(manifest):
    """The closing line. What ran is compared with the committed manifest, entry for entry."""
    lines = "".join(f"{i}\t{w}\t{b}\n" for i, (w, b) in sorted(RAN.items()))
    if "--write" in sys.argv:
        manifest.write_text(lines, encoding="utf-8")
    kept = manifest.read_text(encoding="utf-8") if manifest.exists() else ""
    same = kept == lines
    if not same:
        ran, want = set(lines.splitlines()), set(kept.splitlines())
        for line in sorted(want - ran):
            print(f"FAIL in {manifest.name} and not run as written: {line.split(chr(9))[0]}")
        for line in sorted(ran - want):
            print(f"FAIL run and not in {manifest.name} as written: {line.split(chr(9))[0]}")
    print(f"controls: {TALLY['as wanted']} as wanted, {TALLY['WRONG']} wrong; {TALLY['shown failing']} shown failing "
          f"for the reason written, {TALLY['shown passing']} shown passing; "
          f"manifest sha256 {hashlib.sha256(lines.encode()).hexdigest()[:16]}")
    return 0 if not TALLY["WRONG"] and same and RAN else 1


def controls():
    CLI, CASE = "docs/cli/index.html", "use-cases/index.html"
    RFC = "docs/rfcs/rfc-020-board-outline-dxf/index.html"
    old_page = '<!doctype html><html><head><link rel="stylesheet" href="/css/style.css" /></head><body></body></html>'

    # inventory
    show("inventory base", "pass", run("inventory"))
    d = tool_copy()
    pin = d / "phase4-pages.txt"
    pin.write_text("".join(l for l in pin.read_text().splitlines(True) if not l.startswith("404.html")))
    repin(d, "phase4-pages.txt", "PAGES_SHA256")
    show("inventory c1 a page dropped from the pin, and the tool's digest edited to agree", "fail",
         run("inventory", tool=d / "phase4_oracles.py"))

    # old-sheet
    r = fresh(); show("old-sheet base", "pass", run("old-sheet", r))
    r = fresh(); (r / "new").mkdir(); (r / "new/index.html").write_text(old_page)
    show("old-sheet c1 a new page on an old sheet", "fail", run("old-sheet", r))
    d = tool_copy(); pin = d / "phase4-pages.txt"
    pin.write_text("".join(sorted(pin.read_text().splitlines(True) + ["new/index.html\tguide\t1\thand\n"])))
    repin(d, "phase4-pages.txt", "PAGES_SHA256")
    show("old-sheet c2 the page, a pin entry and the tool's digest together", "fail",
         run("old-sheet", r, d / "phase4_oracles.py"))
    r = fresh(); (r / "404.html").unlink()
    show("old-sheet c3 a page deleted, not converted", "fail", run("old-sheet", r))
    r = fresh(); convert(r, "404.html")
    show("old-sheet c4 a page honestly converted", "pass", run("old-sheet", r))
    r = fresh(); (r / "docs/new").mkdir(); shutil.copy(r / INDEX, r / "docs/new/index.html")
    show("old-sheet c11 a new page, on the three sheets, that nobody named", "fail", run("old-sheet", r))
    r = fresh(); (r / "blog/index.html").unlink()
    show("old-sheet c12 a page that was already converted, deleted", "fail", run("old-sheet", r))
    r = fresh(); p = r / "404.html"; p.write_text(LINK.sub("", p.read_text()))
    show("old-sheet c5 a page stripped of every sheet", "fail", run("old-sheet", r))
    css = TMP / "css"

    def sheets(names):
        if css.exists():
            shutil.rmtree(css)
        css.mkdir()
        for n in names:
            (css / n).write_text("/* */\n")
        return ("--css", str(css), "--end")

    r = fresh(); show("old-sheet c6 the end, asked of the base", "fail",
                      run("old-sheet", r, extra=sheets(p4.OLD_FILES + p4.NEW_FILES)))
    r = fresh(); [convert(r, p) for p in PAGES]
    show("old-sheet c7 the end: every page converted, the old sheets still there", "fail",
         run("old-sheet", r, extra=sheets(p4.OLD_FILES + p4.NEW_FILES)))
    show("old-sheet c8 the end: every page converted, three sheets", "pass",
         run("old-sheet", r, extra=sheets(p4.NEW_FILES)))
    show("old-sheet c9 the end: three sheets and one nobody named", "fail",
         run("old-sheet", r, extra=sheets(p4.NEW_FILES + ["docs.css"])))
    r = fresh(); [convert(r, p) for p in PAGES]; edit(r, "blog/index.html", "</head>", '<link rel="stylesheet" href="/css/blog.css" /></head>')
    show("old-sheet c13 the end: every page converted, and an older page given a fourth sheet", "fail",
         run("old-sheet", r, extra=sheets(p4.NEW_FILES)))
    r = fresh(); [convert(r, p) for p in PAGES if p != "hiring.html"]
    show("old-sheet c10 the end: 42 of 43 converted, three sheets", "fail",
         run("old-sheet", r, extra=sheets(p4.NEW_FILES)))

    # words
    r = fresh(); show("words base", "pass", run("words", r))
    r = fresh(); edit(r, CLI, "Writes no build artifacts.", "Writes no artifacts.")
    show("words c1 a table cell reworded", "fail", run("words", r))
    r = fresh(); edit(r, CLI, "<pre><code>cohdl check [PATH]", "<pre><code>cohdl  check [PATH]")
    show("words c2 a space added inside a code block", "fail", run("words", r))
    r = fresh(); sub(r, CLI, r'(<article.*?<a href=")([^"]+)"', lambda m: m.group(1) + m.group(2) + 'x"')
    show("words c3 a link in the text pointed elsewhere", "fail", run("words", r))
    r = fresh(); sub(r, RFC, r'<h1 class="page-title">RFC-020:', '<h1 class="page-title">RFC-020 —')
    show("words c4 a title repunctuated", "fail", run("words", r))
    r = fresh(); sub(r, RFC, r'<ol class="crumbs">.*?</ol>', "")
    show("words c5 a record's crumb dropped", "fail", run("words", r))
    r = fresh(); sub(r, "docs/editors/index.html", r'(<article[^>]*>.*?)<p>.*?</p>', lambda m: m.group(1))
    show("words c6 a paragraph removed", "fail", run("words", r))
    r = fresh(); sub(r, "use-cases/openmicrokbd/index.html", r'(<dd>)([^<]+)', lambda m: m.group(1) + m.group(2) + " or so")
    show("words c7 a fact in the margin changed", "fail", run("words", r))
    r = fresh()
    edit(r, CASE, '<p class="eyebrow">Case study</p>', "")
    edit(r, "404.html", "Nothing routes<br /><em>here</em>.", "Nothing routes here.")
    sub(r, CLI, r'<ol class="crumbs">.*?</ol>', "")
    sub(r, RFC, r'<ol class="crumbs">(.*?)</ol>',
        lambda m: '<p class="head__meta">' + " / ".join(re.findall(r"<li[^>]*>(.*?)</li>", m.group(1))) + "</p>")
    sub(r, RFC, r'<nav class="pager".*?</nav>', lambda m: m.group(0).replace("← ", "").replace(" →", ""))
    s = (r / RFC).read_text(); (r / RFC).write_text(s.replace("<em>", "<strong>").replace("</em>", "</strong>"))
    show("words c8 only what a conversion may do: a label above a heading gone, a guide's crumb gone, "
         "a record's crumb re-marked, em to strong, a pager without its arrows", "pass", run("words", r))

    r = fresh(); sub(r, START, r'(<article[^>]*>.*?)<p>.*?</p>',
                     lambda m: m.group(1) + "<p>The compiler does not check electrical connections.</p>")
    show("words c9 a paragraph of getting-started replaced with a false one", "fail", run("words", r))
    r = fresh(); whole_guide(r); errors_done(r)
    show("words c10 the two guides as the phase leaves them: the whole sidebar on both, the callout a heading "
         "and a paragraph", "pass", run("words", r))
    r = fresh(); errors_done(r); sub(r, ERRORS, r'(<article[^>]*>.*?<p>)', lambda m: m.group(1) + "Not ")
    show("words c11 the same, and one word added to docs/errors", "fail", run("words", r))

    # skeleton
    r = fresh(); show("skeleton base", "fail", run("skeleton", r))
    r = fresh([INDEX]); show("skeleton c1 the docs index alone", "pass", run("skeleton", r))
    r = whole_guide(); show("skeleton c2 a guide with the whole sidebar, alone", "pass", run("skeleton", r))
    r = fresh([START]); show("skeleton c3 the same guide with half of it", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<article.*?<h2) id="[^"]+"', lambda m: m.group(1))
    show("skeleton c4 a heading with no id", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'<li><a href="#[^"]+">[^<]*</a></li>', "")
    show("skeleton c5 a heading the sidebar does not list", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'<li><a href="/docs/cli/">[^<]*</a></li>', "")
    show("skeleton c6 a documentation link dropped", "fail", run("skeleton", r))
    r = whole_guide(); edit(r, START, ' aria-current="true"', ""); edit(r, START, 'href="/docs/cli/"', 'href="/docs/cli/" aria-current="true"')
    show("skeleton c7 the current page marked on another link", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<nav class="aside".*?</nav>)(\s*)(<article.*?</article>)', lambda m: m.group(3) + m.group(2) + m.group(1))
    show("skeleton c8 the sidebar after the article", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + "<aside>x</aside>")
    show("skeleton c9 an aside inside the article", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + "<table><tr><td>x</td></tr></table>")
    show("skeleton c10 a table with no class and no header", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + "<pre><code>x</code></pre>")
    show("skeleton c11 a pre outside a code figure", "fail", run("skeleton", r))
    r = whole_guide(); sub(r, START, r'(<h1 class="t-title">)', lambda m: '<p class="head__meta"><a href="/docs/">Docs</a></p>' + m.group(1))
    show("skeleton c12 a crumb on a guide", "fail", run("skeleton", r))

    r = whole_guide(); edit(r, START, "<h2>Start here</h2>", "<h2>Wrong documentation group</h2>")
    show("skeleton c13 a documentation group renamed", "fail", run("skeleton", r))
    r = whole_guide(); edit(r, START, '<li><a href="/docs/language/">The language</a></li>', "")
    sub(r, START, r'(<h2>Reference</h2>\s*<ul>)', lambda m: m.group(1) + '<li><a href="/docs/language/">The language</a></li>')
    show("skeleton c14 a link moved across a group's boundary, the nine still in order", "fail", run("skeleton", r))
    r = fresh([ERRORS]); errors_done(r)
    show("skeleton c15 docs/errors as the phase leaves it, alone", "pass", run("skeleton", r))

    # markup
    r = fresh(); show("markup base", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); show("markup c1 a converted guide alone", "pass", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p class="zz-styled-by-nothing">x</p>')
    show("markup c2 a class no sheet selects", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + "<p>an <em>italic</em> word</p>")
    show("markup c3 an em in the text", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + "<p>File → Import</p>")
    show("markup c4 an arrow in the text", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<meta name="description" content=")', lambda m: m.group(1) + "File → Import. ")
    show("markup c5 an arrow in a meta description", "pass", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p style="color:red">x</p>')
    show("markup c6 a style attribute", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); edit(r, START, "</head>", '<link rel="stylesheet" href="/css/docs.css" /></head>')
    show("markup c7 a fourth stylesheet", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))

    r = whole_guide(); sub(r, START, r'(<pre[^>]*><code>)', lambda m: m.group(1) + "a → b\n")
    show("markup c8 an arrow in a code block", "pass", run("markup", r, extra=("--css", str(TMP / "css3"))))
    r = whole_guide(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="/docs/">Docs <span aria-hidden="true">↗</span></a></p>')
    show("markup c9 a character as an icon, hidden from a screen reader", "fail", run("markup", r, extra=("--css", str(TMP / "css3"))))

    # whole pages: every static row of one page at once
    WHOLE = [RFC, "docs/rfcs/index.html", "hiring.html", "404.html"]
    FILES = ("--assets", str(FULL))
    r = fresh(); record(r, RFC); record_index(r); hiring(r); not_found(r)
    show("whole c1 a record, the record index, hiring and the 404 converted: the words", "pass", run("words", r))
    show("whole c2 the same four: every link lands", "pass", run("anchors", r, extra=FILES))
    only = TMP / "only"
    if only.exists():
        shutil.rmtree(only)
    for page in WHOLE:
        (only / page).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(r / page, only / page)
    show("whole c3 the same four: their skeletons", "pass", run("skeleton", only))
    show("whole c4 the same four: their markup, with tbl--labelled in site.css", "pass",
         run("markup", only, extra=("--css", str(TMP / "css3x"))))
    show("whole c5 the same four, and site.css as the base has it: a class with no rule", "fail",
         run("markup", only, extra=("--css", str(TMP / "css3"))))
    r = fresh([RFC]); record(r, RFC, labels=False)
    show("whole c6 the record's seven-column table without its labels", "fail", run("skeleton", r))
    r = fresh([RFC]); record(r, RFC); sub(r, RFC, r'(<header class="wrap mast.*?)<a href="/blog/">Blog</a>', lambda m: m.group(1))
    show("whole c7 the record with a link gone from the masthead", "fail", run("skeleton", r))

    r = fresh([RFC]); record(r, RFC, wrap=False)
    show("whole c8 the record's seven-column table, each value loose beside its label", "fail", run("skeleton", r))

    # anchors
    FILES = ("--assets", str(FULL))
    r = fresh(); show("anchors base", "pass", run("anchors", r, extra=FILES))
    r = fresh(); sub(r, START, r'(<nav class="aside".*?href="#)', lambda m: m.group(1) + "no-such-")
    show("anchors c1 a sidebar link to a heading that is not there", "fail", run("anchors", r, extra=FILES))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="/docs/nope/">x</a></p>')
    show("anchors c2 a link to a page that is not there", "fail", run("anchors", r, extra=FILES))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="/docs/errors/#no-such-id">x</a></p>')
    show("anchors c3 a link to a heading that is not on the other page", "fail", run("anchors", r, extra=FILES))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="../errors/">x</a></p>')
    show("anchors c4 a link that is not from the root", "fail", run("anchors", r, extra=FILES))

    add = lambda r, html: sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + html)
    r = fresh(); add(r, '<p><a href="/missing.html#absent">x</a></p>')
    show("anchors c5 a link to a heading on an .html page that is not there", "fail", run("anchors", r, extra=FILES))
    r = fresh(); add(r, '<p><a href="/blog/feed.xml">the feed</a> <a href="/hiring.html">hiring</a></p>')
    show("anchors c6 a link to a file that is there, and to a page by its file name", "pass", run("anchors", r, extra=FILES))
    r = fresh(); add(r, '<p><a href="/downloads/missing.pdf">x</a></p>')
    show("anchors c7 a link to a file that is not there", "fail", run("anchors", r, extra=FILES))
    r = fresh(); add(r, '<p><img src="/img/nope.png" alt="" /></p>')
    show("anchors c8 an image that is not there", "fail", run("anchors", r, extra=FILES))

    # gen
    generated = sorted(p for p, row in PAGES.items() if row["made"] == "generated")
    as_is, redone = gen_repo("gen-as-is", False), gen_repo("gen-redone", True)
    made = TMP / "made"
    for name, repo, older in (("old-now", as_is, None), ("old-then", as_is, p4.pinned_sources()),
                              ("new-now", redone, None), ("new-then", redone, p4.pinned_sources())):
        out, why = p4.generate(repo, made / name, older)
        if out is None:
            refuse(f"a control cannot be built: {why}")

    def written(prefix, pinned=True):
        root = fresh()
        for page in generated:
            which = "then" if pinned and page in p4.pinned_sources() else "now"
            shutil.copy(made / f"{prefix}-{which}" / page, root / page)
        return root

    r = fresh(); show("gen base", "fail", run("gen", r, repo=as_is))
    r = written("new")
    show("gen c1 a generator with the three sheets, and every page as it writes it, the six from their "
         "pinned source", "pass", run("gen", r, repo=redone))
    edit(r, RFC, "</h1>", " </h1>")
    show("gen c2 then one generated page edited by hand, by one space", "fail", run("gen", r, repo=redone))
    r = written("new", pinned=False)
    show("gen c3 every page regenerated from today's sources: six pages' words moved", "fail",
         run("gen", r, repo=redone))
    r = written("old")
    show("gen c4 every page as the generator writes it, and the generator still writes the old links", "fail",
         run("gen", r, repo=as_is))
    r = written("new"); (r / generated[3]).unlink()
    show("gen c5 a generated page missing", "fail", run("gen", r, repo=redone))

    # order
    order("order c1 the seven, then the rest, then the four sheets alone", "pass", [do_wave1, do_rest, delete])
    order("order c2 the same work so far, no deletion yet, not asked for the end", "pass", [do_wave1, do_rest], end=False)
    order("order c3 the same, asked for the end", "fail", [do_wave1, do_rest])
    order("order c4 a record converted before the seven", "fail",
          [lambda pub, repo: convert(pub, WAVE2[5]), do_wave1, do_rest, delete])
    order("order c5 the deletion also edits a page", "fail",
          [do_wave1, do_rest, lambda pub, repo: (delete(pub, repo), (pub / "index.html").write_text("x"))])
    order("order c6 the deletion while one page is still on the sheets", "fail",
          [do_wave1, lambda pub, repo: ([convert(pub, p) for p in WAVE2[1:]], fix_gen(pub, repo)), delete])
    order("order c7 three of the four sheets deleted", "fail",
          [do_wave1, do_rest, lambda pub, repo: [(pub / "css" / n).unlink() for n in p4.OLD_FILES[1:]]])
    order("order c8 the deletion while the generator still writes the old link", "fail", [do_wave1, do_wave2, delete])
    order("order c9 a converted page put back on an old sheet", "fail",
          [do_wave1, lambda pub, repo: shutil.copy(SRC / WAVE1[0], pub / WAVE1[0]), do_wave1, do_rest, delete])

    after = lambda pub, repo: (pub / "index.html").write_text((pub / "index.html").read_text() + "\n")
    order("order c10 a page edited after a clean deletion", "fail", [do_wave1, do_rest, delete, after])
    order("order c11 the same edit, its commit listed by the design and the tool's digest with it", "pass",
          [do_wave1, do_rest, delete, after], listed=True)
    order("order c12 the same edit, its commit written into the list and nothing else", "fail",
          [do_wave1, do_rest, delete, after], listed=False)

    # scripts
    JS = ("--js", str(FULL / "js"))
    r = fresh(); show("scripts base", "fail", run("scripts", r, extra=JS))
    r = fresh(); edit(r, INDEX, "</head>", '<!-- <script src="/js/home.js"></script> and /js/main.js --></head>')
    show("scripts c1 the two unloaded scripts named in a comment", "fail", run("scripts", r, extra=JS))
    r = fresh(); edit(r, INDEX, "</head>", '<script src="/js/home.js" defer></script><script src="/js/main.js" defer></script></head>')
    show("scripts c2 the two loaded by a script element", "pass", run("scripts", r, extra=JS))
    r = fresh(); edit(r, INDEX, "</head>", '<script src="/js/home.js"></script><script src="/js/main.js"></script><script src="/js/gone.js"></script></head>')
    show("scripts c3 a page loading a script that is not there", "fail", run("scripts", r, extra=JS))

    # cases
    show("cases base", "pass", run("cases"))
    d = tool_copy(); pin = d / "phase4-cases.txt"; pin.write_text("".join(pin.read_text().splitlines(True)[1:]))
    show("cases c1 one case dropped from the list", "fail", run("cases", tool=d / "phase4_oracles.py"))

    shutil.rmtree(TMP)
    return close(MANIFEST)



# The pages of the redesign, and the reviewed ones published since (p3.SINCE_POSTS).
PAGES_NOW = 58 + len(p4.p3.SINCE_POSTS)
PHASE4_END = "a8bae7cb274baa6ca6bbff23899af32ccfd3b170"

END_STATE = [
    (("inventory",), [r"inventory: 43 pages at d4d1ee1e \(sha256 4c922c0796a1b512\); 34 generated, 9 hand-written; .*"]),
    (("old-sheet", "--end"), [r"old-sheet: pinned 43 \(sha256 4c922c0796a1b512\), now 0, added 0, removed 43, of which converted 43",
                              rf"end: 0 pages on the old sheets; {PAGES_NOW} of {PAGES_NOW} pages on the three, in order; "
                              r"css holds 3 sheets: site\.css, system\.css, tokens\.css"]),
    (("words",), [r"words: 356 slots read, 356 pinned, 0 changed",
                  r"since: 1 of 1 slots with a reviewed link changed since the pin, each put back before its digest; 0 faults"]),
    (("skeleton",), [r"skeleton: 46 pages read, 0 not their skeleton"]),
    (("markup",), [r"markup: 46 pages read, 0 with old markup"]),
    (("anchors",), [rf"anchors: {PAGES_NOW} converted pages read, \d+ links, \d+ to a heading, 0 pages with a link that does not land"]),
    (("gen",), [r"gen: 34 generated pages; 28 from the checkout's sources, 6 from a pinned older source, 0 not reproduced"]),
    # The deletion and what followed it are Phase 4's history: read at its last commit, never at HEAD,
    # whose later work this row says nothing about.
    (("order", "--head", PHASE4_END, "--end"), [r"deletion [0-9a-f]{8}: 4 paths touched, all deletions of the four sheets: True; "
                          r"pages on them at its parent: 0; files naming them afterwards: 0",
                          r"order: \d+ commits read after d4d1ee1e; pages left the old sheets in \d+ of them; "
                          r"0 pages still on them; deletion: [0-9a-f]{8}; "
                          r"commits changing the served tree after it: (\d+), of which listed by the design: \1"]),
    (("scripts",), [r"scripts: 2 served, 2 loaded by a page, 0 by none"]),
    (("cases",), [r"cases: 141 cases, 47 addresses at 3 widths \(sha256 e90f0eae0f057dbd\)"]),
]


def end_state():
    print(f"mode: end. The oracles on this checkout ({REPO}), against the lines a finished Phase 4 prints.")
    good = 0
    for args, wanted in END_STATE:
        r = subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True)
        lines = [l.strip() for l in r.stdout.splitlines()]
        met = r.returncode == 0 and all(any(re.fullmatch(w, l) for l in lines) for w in wanted)
        good += met
        print(f"{'as required' if met else 'NOT YET    '}  {' '.join(args)}: exit {r.returncode}")
        if not met:
            for line in lines[-2:]:
                print(f"      found  {line[:190]}")
    print(f"end state: {good} of {len(END_STATE)} as required")
    return 0 if good == len(END_STATE) else 1


# --- browser mode: what only a rendered page can say --------------------------------

# A rule that reads a labelled table as lines and keeps each value one flow. It is
# a rule that satisfies E5, written so that the predicate is seen to pass on
# something; the implementation's rule is its own and is held to the predicate.
LABELS_FLOW = """
@media (max-width: 47rem) {
  .tbl--labelled, .tbl--labelled tbody, .tbl--labelled tbody tr { display: block; }
  .tbl--labelled thead { position: absolute; clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; }
  .tbl--labelled tbody tr { padding-block: var(--q); }
  .tbl--labelled tbody td { display: flex; align-items: flex-start; padding: 0; }
  .tbl--labelled tbody td::before { content: attr(data-label); flex: 0 0 6rem;
    font: var(--label-weight) var(--label-size) / var(--small-lh) var(--sans); }
  .tbl--labelled .tbl__val { flex: 1 1 0; min-width: 0; overflow-wrap: anywhere; }
}
"""
# .tbl--bom's rule under the new name and nothing more: the cell is the flex
# container, so every word group and every <code> in it is a flex item.
LABELS_LITERAL = LABELS_FLOW.replace("  .tbl--labelled .tbl__val { flex: 1 1 0; min-width: 0; overflow-wrap: anywhere; }\n",
                                     "  .tbl--labelled tbody td { overflow-wrap: anywhere; }\n")
NARROW = "\n@media (max-width: 47rem) { %s }\n"
# The gate's probe, as it wrote it.
MAKE = ("const s = document['create'+'Element']('link'); s.rel = 'stylesheet'; "
        "s.href = ['/c','ss/st','yle.c','ss'].join(''); document.head.append(s);")
RFC8 = "docs/rfcs/rfc-008-pattern-matching/index.html"


def node(*args):
    r = subprocess.run(["node", str(BROWSER), *[str(a) for a in args]], capture_output=True, text=True)
    if r.returncode == 2:
        refuse((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "node could not run")
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def whole_tree():
    """Everything the base serves: pages, sheets, fonts, scripts."""
    root = TMP / "tree"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(FULL, root)
    return root


def browser():
    global TMP, SRC, FULL
    TMP = Path(tempfile.mkdtemp(prefix="phase4-controls-"))
    SRC, FULL = TMP / "base", TMP / "full"
    pages_from_git(SRC)
    tree_from_git(FULL)
    print(f"mode: browser. The controls of {BROWSER_MANIFEST.name}, in Chrome, on copies of the tree {BASE4[:8]} "
          f"serves, read from git. This checkout's own pages are not read.")
    few = TMP / "cases.txt"
    few.write_text("".join(l for l in p4.CASES_PIN.read_text().splitlines(True)
                           if l.split("\t")[1] in ("/docs/", "/docs/cli/", "/hiring")))

    def census(root):
        return node("requests", "--root", root, "--cases", few)

    def probe(root, js):
        (root / "js/probe.js").write_text(js)
        edit(root, INDEX, "</head>", '<script src="/js/probe.js" defer></script></head>')
        return root

    def parent():
        root = whole_tree()
        for page in PAGES:
            convert(root, page)
        return root

    # requests: nine of the 141 cases, three addresses at three widths
    show("requests base the base's tree, whose pages link the old sheets", "fail", census(whole_tree()))
    show("requests c1 every page converted and the four sheets still served: the deletion's parent", "pass",
         census(parent()))
    show("requests c2 a script that builds the address of style.css when the page loads", "fail",
         census(probe(parent(), MAKE)))
    show("requests c3 the same script, run at the first scroll", "fail",
         census(probe(parent(), "addEventListener('scroll', () => { %s }, { once: true });" % MAKE)))
    show("requests c4 THE LIMIT: the same script, run at a double-click. The census never double-clicks, "
         "and says nothing", "pass",
         census(probe(parent(), "document.addEventListener('dblclick', () => { %s });" % MAKE)))
    root = probe(parent(), MAKE)
    for name in p4.OLD_FILES:
        (root / "css" / name).unlink()
    show("requests c5 the load-time script after the deletion: the request is a 404 and is still named", "fail",
         census(root))

    # tables: RFC-008, whose Compat value is a sentence with a piece of code in it
    def table(css, viewport="390x844", **how):
        root = whole_tree()
        record(root, RFC8, **how)
        with open(root / "css/site.css", "a", encoding="utf-8") as sheet:
            sheet.write(css)
        return node("tables", "--root", root, "--address", "/docs/rfcs/rfc-008-pattern-matching/", "--viewport", viewport)

    show("tables c1 labelled lines, each value one flow, at 390", "pass", table(LABELS_FLOW))
    show("tables c2 the BOM rule under the new name, values loose in the cell, at 390", "fail",
         table(LABELS_LITERAL, wrap=False))
    show("tables c3 the values kept on one line and the cell cut, at 390", "fail",
         table(LABELS_FLOW + NARROW % ".tbl--labelled .tbl__val { white-space: nowrap; overflow-wrap: normal; } "
                                      ".tbl--labelled tbody td { overflow: hidden; }"))
    show("tables c4 the same table above 47rem, an ordinary table", "pass", table(LABELS_FLOW, "1440x900"))
    show("tables c5 the cells without their labels, at 390", "fail", table(LABELS_FLOW, labels=False))
    show("tables c6 the seven values side by side, at 390", "fail",
         table(LABELS_FLOW + NARROW % ".tbl--labelled tbody tr { display: flex; }"))

    # headings: getting-started with the whole sidebar, six headings
    def landing(css="", bar=False, viewport="1440x900"):
        root = whole_tree()
        whole_guide(root)
        if bar:
            sub(root, START, r"(<body[^>]*>)", lambda m: m.group(1) + '<div class="occluding-bar"></div>')
        with open(root / "css/site.css", "a", encoding="utf-8") as sheet:
            sheet.write(css)
        return node("headings", "--root", root, "--address", "/docs/getting-started/", "--viewport", viewport)

    show("headings c1 the six links at 1440", "pass", landing())
    show("headings c2 the six links at 390", "pass", landing(viewport="390x844"))
    show("headings c3 no scroll padding, and a bar stuck to the top over the heading's line", "fail",
         landing("\nhtml { scroll-padding-top: 0; }\n.occluding-bar { position: sticky; top: 0; height: 9rem; "
                 "background: #000; z-index: 10; }\n", bar=True))
    show("headings c4 a scroll padding of twelve rem: the heading lands far down the screen", "fail",
         landing("\nhtml { scroll-padding-top: 12rem; }\n"))
    shutil.rmtree(TMP)
    return close(BROWSER_MANIFEST)


def base():
    global TMP, SRC, FULL
    TMP = Path(tempfile.mkdtemp(prefix="phase4-controls-"))
    SRC = TMP / "base"
    FULL = TMP / "full"
    pages_from_git(SRC)
    tree_from_git(FULL)
    sheets_from_git()
    count = sum(1 for _ in SRC.rglob("*.html"))
    print(f"mode: base. The controls of {MANIFEST.name}, on copies of the {count} pages {BASE4[:8]} holds, "
          f"read from git. This checkout's own pages are not read.")
    return controls()


def main(argv):
    if len(argv) < 2 or argv[1] not in ("base", "end", "browser"):
        print(__doc__)
        print("Say which: base, end or browser.")
        return 2
    return {"base": base, "end": end_state, "browser": browser}[argv[1]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
