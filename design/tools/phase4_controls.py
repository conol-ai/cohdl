#!/usr/bin/env python3
"""Controls for phase4_oracles.py, and the end state it must report.

    python3 -I design/tools/phase4_controls.py base
    python3 -I design/tools/phase4_controls.py end

base  Each oracle is shown to fail when its claim is false and to pass when it
      is true, on disposable copies of the pages BASE4 holds. The pages come
      out of git, never from the checkout, so this mode gives the same answer
      on a finished tree: what it tests is this checkout's copy of the oracle.
      The generator, its sources and the three sheets come out of git at BASE4
      as well; nothing a control reads is the checkout's but the oracle itself.
      Three of the controls are whole pages converted here (a record, hiring,
      the 404): they show that the rows can all hold of one page at once.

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
TALLY = {"as wanted": 0, "WRONG": 0}
TMP = SRC = None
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
    for name, more in (("css3", ""), ("css3x", "\n.tbl--labelled { }\n")):
        d = TMP / name
        d.mkdir()
        for sheet in p4.NEW_FILES:
            shown = subprocess.run(["git", "-C", str(REPO), "show", f"{BASE4}:site/public/css/{sheet}"],
                                   capture_output=True, text=True)
            if shown.returncode != 0:
                refuse(f"{BASE4[:8]}:site/public/css/{sheet} cannot be read")
            (d / sheet).write_text(shown.stdout + (more if sheet == "site.css" else ""), encoding="utf-8")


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
    r = subprocess.run(args + ["--repo", str(repo or REPO), *extra], capture_output=True, text=True)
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


def show(name, want, got):
    code, lines = got
    verdict = "as wanted" if (code == 0) == (want == "pass") else "WRONG"
    TALLY[verdict] += 1
    print(f"{name}: wants {want}, exit {code} [{verdict}]")
    for line in lines[-2:]:
        print("     ", line[:170])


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


def whole_guide():
    """getting-started alone, given the documentation groups docs/errors has."""
    root = fresh([START])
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


def record(root, page, labels=True):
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
        if wide and labels:
            head, body = t.split("</thead>")

            def row(r):
                cells = iter(names)
                return re.sub(r"<td>", lambda _: '<td data-label="%s">' % next(cells), r.group(0))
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


def order(name, want, steps, end=True):
    repo, base = history(steps)
    r = subprocess.run([sys.executable, "-I", str(TOOL), "order", "--repo", str(repo), "--base", base,
                        *(["--end"] if end else [])], capture_output=True, text=True)
    show(name, want, (r.returncode, r.stdout.strip().splitlines()))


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
    r = fresh(); record(r, RFC); record_index(r); hiring(r); not_found(r)
    show("whole c1 a record, the record index, hiring and the 404 converted: the words", "pass", run("words", r))
    show("whole c2 the same four: every link lands", "pass", run("anchors", r))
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

    # anchors
    r = fresh(); show("anchors base", "pass", run("anchors", r))
    r = fresh(); sub(r, START, r'(<nav class="aside".*?href="#)', lambda m: m.group(1) + "no-such-")
    show("anchors c1 a sidebar link to a heading that is not there", "fail", run("anchors", r))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="/docs/nope/">x</a></p>')
    show("anchors c2 a link to a page that is not there", "fail", run("anchors", r))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="/docs/errors/#no-such-id">x</a></p>')
    show("anchors c3 a link to a heading that is not on the other page", "fail", run("anchors", r))
    r = fresh(); sub(r, START, r'(<article[^>]*>)', lambda m: m.group(1) + '<p><a href="../errors/">x</a></p>')
    show("anchors c4 a link that is not from the root", "fail", run("anchors", r))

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

    # cases
    show("cases base", "pass", run("cases"))
    d = tool_copy(); pin = d / "phase4-cases.txt"; pin.write_text("".join(pin.read_text().splitlines(True)[1:]))
    show("cases c1 one case dropped from the list", "fail", run("cases", tool=d / "phase4_oracles.py"))

    shutil.rmtree(TMP)
    total = TALLY["as wanted"] + TALLY["WRONG"]
    print(f"controls: {TALLY['as wanted']} as wanted, {TALLY['WRONG']} wrong")
    return 0 if not TALLY["WRONG"] and total == CONTROLS else 1


CONTROLS = 77

END_STATE = [
    (("inventory",), [r"inventory: 43 pages at d4d1ee1e \(sha256 4c922c0796a1b512\); 34 generated, 9 hand-written; .*"]),
    (("old-sheet", "--end"), [r"old-sheet: pinned 43 \(sha256 4c922c0796a1b512\), now 0, added 0, removed 43, of which converted 43",
                              r"end: 0 pages on the old sheets; 58 of 58 pages on the three, in order; "
                              r"css holds 3 sheets: site\.css, system\.css, tokens\.css"]),
    (("words",), [r"words: 335 slots read, 335 pinned, 0 changed"]),
    (("skeleton",), [r"skeleton: 46 pages read, 0 not their skeleton"]),
    (("markup",), [r"markup: 46 pages read, 0 with old markup"]),
    (("anchors",), [r"anchors: 58 converted pages read, \d+ links, \d+ to a heading, 0 pages with a link that does not land"]),
    (("gen",), [r"gen: 34 generated pages; 28 from the checkout's sources, 6 from a pinned older source, 0 not reproduced"]),
    (("order", "--end"), [r"deletion [0-9a-f]{8}: 4 paths touched, all deletions of the four sheets: True; "
                          r"pages on them at its parent: 0; files naming them afterwards: 0",
                          r"order: \d+ commits read after d4d1ee1e; pages left the old sheets in \d+ of them; "
                          r"0 pages still on them; deletion: [0-9a-f]{8}"]),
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


def base():
    global TMP, SRC
    TMP = Path(tempfile.mkdtemp(prefix="phase4-controls-"))
    SRC = TMP / "base"
    pages_from_git(SRC)
    sheets_from_git()
    count = sum(1 for _ in SRC.rglob("*.html"))
    print(f"mode: base. The {CONTROLS} controls, on copies of the {count} pages {BASE4[:8]} holds, read from git. "
          f"This checkout's own pages are not read.")
    return controls()


def main(argv):
    if len(argv) < 2 or argv[1] not in ("base", "end"):
        print(__doc__)
        print("Say which: base or end.")
        return 2
    return base() if argv[1] == "base" else end_state()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
