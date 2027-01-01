#!/usr/bin/env python3
"""Controls for what the oracles let through since their pins were taken.

    npm run build --prefix site && python3 -I design/tools/phase4_since_controls.py

phase3_controls.py and phase4_controls.py hold the oracles to the pages the
pins were taken from. Since then one link was changed, one post published and
one link added to every footer, on purpose (SINCE_LINK, SINCE_POSTS and
SINCE_FOOT in phase3_oracles.py). Here the built site must pass with exactly
those three, each spoiled copy must fail for the reason written, and with
--historical the built site must fail for those three and nothing else. Nothing in the checkout is written.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import phase3_oracles as p3  # noqa: E402
import phase4_oracles as p4  # noqa: E402

DIST = HERE.parent.parent / "site" / "dist"
CASES, POST = "use-cases/index.html", "blog/cohdl-0-12-0/index.html"
OLD, NEW = p3.SINCE_LINK[CASES, "links"]
OTHER = 'href="/use-cases/openmicrokbd/"'


def edit(page, a, b):
    def spoil(root):
        path = root / page
        s = path.read_text(encoding="utf-8")
        if a not in s:
            raise SystemExit(f"REFUSED: a control cannot be built: {page} does not hold {a!r}")
        path.write_text(s.replace(a, b, 1), encoding="utf-8")
    return spoil


def foot(change, page="docs/cli/index.html"):
    """The page with `change` made to its masthead, its footer's own links and the invite."""
    def spoil(root):
        path = root / page
        s = path.read_text(encoding="utf-8")
        parts = re.fullmatch(r"(.*<footer.*?<nav[^>]*>\n)(.*\n)( *<a [^\n]*>Join on Discord</a>\n)( *</nav>.*)", s, re.S)
        if not parts:
            raise SystemExit(f"REFUSED: a control cannot be built: {page} has no invite last in its footer")
        path.write_text("".join(change(*parts.groups())), encoding="utf-8")
    return spoil


def add(page, like):
    def spoil(root):
        (root / page).parent.mkdir(parents=True)
        shutil.copy(root / like, root / page)
    return spoil


def remove(page):
    return lambda root: shutil.rmtree((root / page).parent)


W3, W4, SHEET = ("phase3", "words"), ("phase4", "words"), ("phase4", "old-sheet", "--end")
FRAME = ("phase4", "skeleton")
PAST = ("--historical",)
INVITE = rf"FAIL {re.escape(CASES)} links: wants {re.escape(NEW)} once and {re.escape(OLD)} not at all"
WHO = r"FAIL docs/cli/index\.html \(\w[\w-]*\): "
FEET = (r"footer\.foot has {} links; they are not the 6 of the docs index at d4d1ee1e and then 'Join on Discord' to "
        + re.escape(p3.SINCE_FOOT[1]) + ", in that order")
# Every page the skeleton reads, by the pins and not by what the built site holds: 43 and 3.
FRAMED = sorted([*p4.pinned_pages(), *p4.REFERENCE])
assert len(FRAMED) == len(set(FRAMED)) == 46
# name, oracle, how the copy is spoiled, None if it must pass, or every line it must fail with: each once, and no other
CONTROLS = [
    ("link base", W4, None, None),
    ("link c1 the invite put back to the old one", W4, edit(CASES, NEW, OLD), [INVITE + "; found 0 and 1"]),
    ("link c2 the invite changed to a third", W4, edit(CASES, NEW, NEW + "x"), [INVITE + "; found 0 and 0",
                                                                             rf"CHANGED {CASES} links: .*"]),
    ("link c3 another link of the page changed", W4, edit(CASES, OTHER, 'href="/use-cases/"'), [rf"CHANGED {CASES} links: .*"]),
    ("link c4 another link of the page made the invite", W4, edit(CASES, OTHER, f'href="{NEW}"'),
     [INVITE + "; found 2 and 0", rf"CHANGED {CASES} links: .*"]),
    ("link c5 a link added beside it", W4, edit(CASES, f'href="{NEW}"', f'href="/docs/">x</a> <a href="{NEW}"'),
     [rf"CHANGED {CASES} links: .*", rf"CHANGED {CASES} body: .*"]),
    ("link c6 the new invite on a page not named", W4, edit("docs/cli/index.html", 'href="/docs/packages/">Packages &amp; registry</a> covers',
                                                            f'href="{NEW}">Packages &amp; registry</a> covers'),
     [r"CHANGED docs/cli/index\.html links: .*"]),
    ("link c7 --historical: that slot, and no other", (*W4, *PAST), None, [rf"CHANGED {CASES} links: .*"]),
    ("post base", W3, None, None),
    ("post c1 a word of its text", W3, edit(POST, "say whether it is the same circuit", "tell whether it is the same circuit"),
     [rf"CHANGED {POST} lede: .*"]),
    ("post c2 a character of its code", W3, edit(POST, "schematic `47k`", "schematic `4k7`"), [rf"CHANGED {POST} code: .*"]),
    ("post c3 a link pointed elsewhere", W3, edit(POST, "docs/inventory.md", "docs/apidocs.md"), [rf"CHANGED {POST} links: .*"]),
    ("post c4 its date", W3, edit(POST, '"article:published_time" content="2026-12-31', '"article:published_time" content="2026-12-30'),
     [rf"CHANGED {POST} article:published_time: .*"]),
    ("post c5 taken away", W3, remove(POST), [rf"FAIL gone: {POST}, published at 4f39acf8"]),
    ("post c6 a post nobody named", W3, add("blog/cohdl-0-13-0/index.html", POST),
     [rf"CHANGED cohdl-0-13-0 {slot}: pinned 'nothing', .*" for slot in p3.POST_SLOTS]),
    ("post c7 --historical: that post, and no other", (*W3, *PAST), None,
     [rf"CHANGED cohdl-0-12-0 {slot}: pinned 'nothing', .*" for slot in p3.POST_SLOTS]),
    ("page base", SHEET, None, None),
    ("page c1 a post nobody named", SHEET, add("blog/cohdl-0-13-0/index.html", POST),
     [r"FAIL a page nobody named: blog/cohdl-0-13-0/index\.html .*"]),
    ("page c2 the named post taken away", SHEET, remove(POST), [rf"FAIL gone: {POST}, published at 4f39acf8"]),
    ("page c3 the named post as main had it, on the old sheets", SHEET, edit(POST, "/css/tokens.css", "/css/style.css"),
     [rf"FAIL added: {POST} .*", rf"FAIL still on an old sheet: {POST}"]),
    ("page c4 --historical: that post, and no other", (*SHEET, *PAST), None, [rf"FAIL a page nobody named: {POST} .*"]),
    ("foot base", FRAME, None, None),
    ("foot c1 the invite taken out of one footer", FRAME, foot(lambda a, own, d, z: (a, own, z)), [WHO + FEET.format(6)]),
    ("foot c2 the old invite", FRAME, foot(lambda a, own, d, z: (a, own, d.replace(NEW, OLD), z)), [WHO + FEET.format(7)]),
    ("foot c3 other words", FRAME, foot(lambda a, own, d, z: (a, own, d.replace(">Join on", ">Chat on"), z)), [WHO + FEET.format(7)]),
    ("foot c4 the invite twice", FRAME, foot(lambda a, own, d, z: (a, own, d, d, z)), [WHO + FEET.format(8)]),
    ("foot c5 the invite first, not last", FRAME, foot(lambda a, own, d, z: (a, d, own, z)), [WHO + FEET.format(7)]),
    ("foot c6 another link of the footer pointed elsewhere", FRAME,
     foot(lambda a, own, d, z: (a, own.replace('href="/blog/"', 'href="/docs/"'), d, z)), [WHO + FEET.format(7)]),
    ("foot c7 the invite in the masthead as well", FRAME, foot(lambda a, own, d, z: (a.replace("</header>", d + "</header>", 1), own, d, z)),
     [WHO + r"header\.mast has \d+ links; they are not the \d+ of the docs index at d4d1ee1e, in that order"]),
    ("foot c8 --historical: every footer, and nothing else", (*FRAME, *PAST), None,
     [rf"FAIL {re.escape(page)} \([\w-]+\): footer\.foot has 7 links; they are not the 6 of the docs index at d4d1ee1e, "
      r"in that order" for page in FRAMED]),
]


def control(row):
    name, (tool, *args), spoil, wanted = row
    with tempfile.TemporaryDirectory(prefix="since-controls-") as scratch:
        root = Path(scratch) / "dist"
        shutil.copytree(DIST, root)
        if spoil:
            spoil(root)
        ran = subprocess.run([sys.executable, "-I", str(HERE / f"{tool}_oracles.py"), *args, "--root", str(root)],
                             capture_output=True, text=True)
    said = [l for l in (ran.stdout + ran.stderr).splitlines() if re.match(r"FAIL|CHANGED|REFUSED|Traceback", l)]
    if wanted is None:
        good = ran.returncode == 0 and not said
    else:       # every line is one that was wanted, every one wanted is there, and none is there twice
        good = (ran.returncode == 1 and len(said) == len(wanted) and all(any(re.fullmatch(w, l) for w in wanted) for l in said)
                and all(any(re.fullmatch(w, l) for l in said) for w in wanted))
    return name, wanted, ran.returncode, good, said


def main():
    if not (DIST / "404.html").is_file():
        print(f"REFUSED: {DIST} is not a built site; run: npm run build --prefix site")
        return 2
    wrong = 0
    with ThreadPoolExecutor(4) as pool:
        for name, wanted, code, good, said in pool.map(control, CONTROLS):
            wrong += not good
            print(f"{name}: wants {'fail' if wanted else 'pass'}, exit {code} [{'as wanted' if good else 'WRONG'}]")
            for line in said if not good else said[:2]:
                print(f"      {line[:170]}")
    print(f"since controls: {len(CONTROLS) - wrong} as wanted, {wrong} wrong; "
          f"{sum(1 for c in CONTROLS if c[3])} must fail, {sum(1 for c in CONTROLS if not c[3])} must pass")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
