#!/usr/bin/env python3
"""Phase 3 oracles: the posts, the old sheet's page list, the sweep's cases.

These are the definitions DESIGN-CHECKLIST.md rows A2, A4, A8, A9, L4 and R8
cite. They read files and print; they change nothing unless --write is given,
which only the design's author uses. Standard library only:

    python3 -I design/tools/phase3_oracles.py words     [--root DIR] [--historical] [--write]
    python3 -I design/tools/phase3_oracles.py skeleton  [--root DIR]
    python3 -I design/tools/phase3_oracles.py markup    [--root DIR]
    python3 -I design/tools/phase3_oracles.py old-sheet [--root DIR] [--repo DIR] [--phase-end]
    python3 -I design/tools/phase3_oracles.py cases       [--write]
    python3 -I design/tools/phase3_oracles.py old-classes [--write]

DIR is a built site (default: this checkout's site/dist, which `npm run build
--prefix site` writes; the pages were in site/public until the site had a
build). What a commit holds is still read at its own path.
--historical reads the pins and nothing else, as Phase 3 left them. Without it
the reviewed changes since, SINCE_POSTS and SINCE_LINK below, are required too:
each is named there with its source, and nothing else is let through. Every
command exits 0 only if its claim holds, and names each thing that does not.
"""
import hashlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
BASE3 = "2077ae128b7207bec88540760d5782f688c4f1b9"
WORDS_PIN = HERE / "phase3-post-words.txt"
OLD_PIN = HERE / "phase3-old-sheet-base3.txt"
# sha256 of OLD_PIN's bytes. DESIGN-CHECKLIST.md row A9 prints the same value;
# the list itself is reproducible from the BASE3 commit (see old_sheet()).
OLD_PIN_SHA256 = "36791e4d91b3b8fb12b1f9b1af351434b0a60059b08c823386d8dd5968846df6"

# What has been published since the pins, on purpose. The pins are never
# rewritten for it: a page here is held to the commit that published it, and a
# link here to its one place. phase4_oracles.py reads the same three.
#
# page of the built site -> (the commit that published it, its path there)
SINCE_POSTS = {
    "blog/cohdl-0-12-0/index.html":
        ("4f39acf89fec84fa5330fe03d952ad6c60efb674", "site/public/blog/cohdl-0-12-0/index.html"),       # pull request 211
}
# (page, slot) of phase4-words.txt -> (the address pinned, the address now): fee142b1.
SINCE_LINK = {
    ("use-cases/index.html", "links"): ("https://discord.gg/x7DXPvK66", "https://discord.gg/cyXs4rytY9"),
}
# (text, address) of the one link added to every footer, after the docs index's own: the
# owner's direction of 1 January 2027. phase4_oracles.py skeleton wants it last, once.
SINCE_FOOT = ("Join on Discord", "https://discord.gg/cyXs4rytY9")

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}
# Elements that end a run of text: a word on one side is not joined to a word
# on the other. Inline elements (a, code, strong, em, span, b, time) are not
# here, so changing <em> to <strong>, or dropping it, changes no text.
BLOCK = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "pre",
         "figure", "figcaption", "blockquote", "div", "dl", "dt", "dd",
         "table", "tr", "td", "th", "section", "article", "aside", "br"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for kid in self.kids:
            if isinstance(kid, Node):
                yield kid
                yield from kid.walk()

    def find(self, tag, cls=None):
        return [n for n in self.walk() if n.tag == tag and (cls is None or cls in n.classes)]

    def one(self, tag, cls=None):
        found = self.find(tag, cls)
        return found[0] if found else None

    def label(self):
        return ".".join([self.tag] + sorted(self.classes))


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", [], None)
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.at)
        self.at.kids.append(node)
        if tag not in VOID:
            self.at = node

    def handle_startendtag(self, tag, attrs):
        self.at.kids.append(Node(tag, attrs, self.at))

    def handle_endtag(self, tag):
        probe = self.at
        while probe is not self.root and probe.tag != tag:
            probe = probe.parent
        if probe is not self.root:
            self.at = probe.parent

    def handle_data(self, data):
        self.at.kids.append(data)


def parse(path):
    builder = Builder()
    builder.feed(path.read_text(encoding="utf-8"))
    return builder.root


def text(node, skip=lambda n: False, exact=False):
    """A node's text. Unless exact: blocks separate words, white space is
    collapsed, and U+2192 is read as U+203A (the one glyph substitution the
    conversion is allowed, DESIGN.md 3.2 rule 5)."""
    out = []

    def visit(n):
        for kid in n.kids:
            if isinstance(kid, str):
                out.append(kid)
            elif not skip(kid) and kid.tag not in ("script", "style"):
                if not exact and kid.tag in BLOCK:
                    out.append(" ")
                visit(kid)
                if not exact and kid.tag in BLOCK:
                    out.append(" ")

    visit(node)
    joined = "".join(out)
    if exact:
        return joined
    return re.sub(r"\s+", " ", joined.replace("→", "›")).strip()


def posts(root):
    return sorted(p for p in (root / "blog").glob("*/index.html"))


def is_bar(n):
    return bool({"code-caption", "code__bar"} & set(n.classes))


def slots(path):
    """The places a post's words live, in the old skeleton or the new one."""
    doc = parse(path)
    article = doc.one("article")
    h1 = doc.one("h1")
    lede = doc.one("p", "page-lede") or doc.one("p", "head__lede")
    out = {"title": text(h1) if h1 else None, "lede": text(lede) if lede else None}
    if article is None:
        return out
    # Not prose: code (its own slot, exact), a code figure's bar (its own
    # slot), and a pager, which is chrome the template replaces with the crumb.
    out["prose"] = text(article, skip=lambda n: n.tag in ("pre", "nav") or is_bar(n))
    out["code"] = "\x00".join(text(pre, exact=True) for pre in article.find("pre"))
    bars = [n for n in article.walk() if is_bar(n)]
    out["bars"] = "\x00".join(text(bar) for bar in bars)
    out["images"] = "\x00".join(
        f"{img.attrs.get('src', '')}|{img.attrs.get('alt', '')}" for img in article.find("img"))
    old_meta = doc.one("p", "post-meta")
    new_meta = doc.one("dl", "postmeta")
    if old_meta is not None:
        first = next((k for k in old_meta.kids if isinstance(k, str) and k.strip()), "")
        out["author"] = re.sub(r"\s+", " ", first).strip()
        stamp = old_meta.one("time")
        out["published"] = stamp.attrs.get("datetime") if stamp else None
    elif new_meta is not None:
        facts = meta_facts(new_meta)
        out["author"] = facts.get("Author")
        out["published"] = iso(facts.get("Published", ""))
    return out


def meta_facts(dl):
    terms = [n for n in dl.kids if isinstance(n, Node)]
    return {text(terms[i]): text(terms[i + 1]) for i in range(0, len(terms) - 1, 2)}


def iso(written):
    match = re.fullmatch(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", written)
    if not match or match.group(2) not in MONTHS:
        return None
    return f"{match.group(3)}-{MONTHS.index(match.group(2)) + 1:02d}-{int(match.group(1)):02d}"


def digest(value):
    return "absent" if value is None else hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


POST_SLOTS = ("title", "lede", "prose", "code", "bars", "images", "author", "published")


def post_facts(path):
    """What a post published since the pins is compared on: the pinned slots,
    and three that a conversion could lose: links, headings, the head's facts."""
    found, doc = slots(path), parse(path)
    out = {slot: found.get(slot) for slot in POST_SLOTS}
    article = doc.one("article")
    if article is not None:
        out["links"] = "\n".join(f"{a.attrs.get('href')} {text(a)}" for a in article.find("a"))
        out["headings"] = "\n".join(text(h) for h in article.find("h2"))
        out["items"] = "\n".join(text(li) for li in article.find("li"))
    for meta in doc.find("meta"):
        name = meta.attrs.get("property") or meta.attrs.get("name") or ""
        if name == "description" or name.startswith(("og:", "article:")):
            out[name] = meta.attrs.get("content")
    out["canonical"] = next((n.attrs.get("href") for n in doc.find("link") if n.attrs.get("rel") == "canonical"), None)
    return out


def since_posts(root, repo):
    """Every page of SINCE_POSTS against the commit that published it. -> how many faults"""
    bad = compared = 0
    for page, (rev, source) in SINCE_POSTS.items():
        shown = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{source}"], capture_output=True)
        if shown.returncode != 0:
            bad += 1
            print(f"FAIL {rev}:{source} cannot be read: {shown.stderr.decode().strip()}")
            continue
        if not (root / page).is_file():
            bad += 1
            print(f"FAIL gone: {page}, published at {rev[:8]}")
            continue
        with tempfile.TemporaryDirectory(prefix="since-post-") as scratch:
            (Path(scratch) / "index.html").write_bytes(shown.stdout)
            want = post_facts(Path(scratch) / "index.html")
        have = post_facts(root / page)
        compared += len(want)
        for fact in sorted(set(want) | set(have)):
            if want.get(fact) != have.get(fact):
                bad += 1
                print(f"CHANGED {page} {fact}: published {digest(want.get(fact))}, found {digest(have.get(fact))}")
    print(f"since: {len(SINCE_POSTS)} posts published since the pins, {compared} facts compared with "
          f"the commits that published them, {bad} faults")
    return bad


def words(root, write, historical=True, repo=REPO):
    """A4. Every prose slot of every post, as a digest of its canonical text.
    cohdl-0-11-0's title is left out: its capitals are the owner's question."""
    lines = []
    for path in posts(root):
        slug = path.parent.name
        if not historical and f"blog/{slug}/index.html" in SINCE_POSTS:
            continue
        found = slots(path)
        for slot in POST_SLOTS:
            if slug == "cohdl-0-11-0" and slot == "title":
                continue
            value = found.get(slot)
            size = 0 if value is None else len(value)
            lines.append(f"{slug}\t{slot}\t{digest(value)}\t{size}")
    printed = "\n".join(lines) + "\n"
    if write:
        WORDS_PIN.write_text(printed, encoding="utf-8")
        print(f"wrote {WORDS_PIN.relative_to(REPO)}: {len(lines)} slots")
        return 0
    pinned = WORDS_PIN.read_text(encoding="utf-8").splitlines()
    want = {tuple(line.split("\t")[:2]): line for line in pinned}
    have = {tuple(line.split("\t")[:2]): line for line in lines}
    bad = 0
    for key in sorted(set(want) | set(have)):
        if want.get(key) != have.get(key):
            bad += 1
            print(f"CHANGED {key[0]} {key[1]}: pinned {want.get(key, 'nothing')!r}, found {have.get(key, 'nothing')!r}")
    print(f"words: {len(have)} slots read, {len(want)} pinned, {bad} changed")
    if not historical:
        bad += since_posts(root, repo)
    return 1 if bad or not have else 0


# --- A2: the skeleton --------------------------------------------------------

INLINE = {"a", "span", "code", "b", "strong", "time", "br", "wbr", "small"}
BODY = ["header.mast.wrap", "main", "footer.foot"]  # after the skip link, checked apart
MAIN = [
    ("div.grid.head.wrap", ["p.head__meta", "h1.t-title", "p.head__lede.t-lead"]),
    ("div.grid.page.page--post.wrap", ["article.prose", "dl.postmeta"]),
]
ARTICLE_MAY_HOLD = {"p", "h2", "h3", "ul", "ol", "li", "figure", "figcaption", "pre",
                    "code", "blockquote", "img", "a", "strong", "b", "span", "time", "div"}
FACTS = ["Published", "Author", "Release", "RFC", "New codes"]


def blocks(node):
    return [k for k in node.kids if isinstance(k, Node) and k.tag not in INLINE and k.tag != "script"]


def skeleton_faults(path):
    doc, faults = parse(path), []
    body = doc.one("body")
    if body is None:
        return ["no body"]
    first = next((k for k in body.kids if isinstance(k, Node)), None)
    if first is None or first.label() != "a.skip":
        faults.append("the first element of body is not a.skip")
    got = [n.label() for n in blocks(body)]
    if got != BODY:
        faults.append(f"body holds {got}, wants {BODY}")
    main = doc.one("main")
    if main is None:
        return faults + ["no main"]
    outer = blocks(main)
    if [n.label() for n in outer] != [name for name, _ in MAIN]:
        faults.append(f"main holds {[n.label() for n in outer]}, wants {[name for name, _ in MAIN]}")
    else:
        for node, (name, want) in zip(outer, MAIN):
            got = [n.label() for n in blocks(node)]
            if got != want:
                faults.append(f"{name} holds {got}, wants {want}")
    for article in doc.find("article"):
        for inner in article.walk():
            if inner.tag not in ARTICLE_MAY_HOLD:
                faults.append(f"article holds <{inner.tag}>")
            elif inner.tag == "div" and inner.classes != ["code__bar"]:
                faults.append(f"article holds {inner.label()}")
    dl = doc.one("dl", "postmeta")
    if dl is not None:
        terms = [n for n in dl.kids if isinstance(n, Node)]
        if [n.tag for n in terms] != ["dt", "dd"] * (len(terms) // 2) or len(terms) % 2:
            faults.append("postmeta is not dt, dd pairs")
        else:
            names = [text(n) for n in terms[0::2]]
            facts = dict(zip(names, (text(n) for n in terms[1::2])))
            if names[:2] != ["Published", "Author"]:
                faults.append(f"postmeta begins {names[:2]}, wants ['Published', 'Author']")
            if any(n not in FACTS for n in names) or names != [n for n in FACTS if n in names]:
                faults.append(f"postmeta facts {names} are not a subsequence of {FACTS}")
            if "Published" in facts and iso(facts["Published"]) is None:
                faults.append(f"Published reads {facts['Published']!r}, wants 'D Month YYYY'")
            release = re.fullmatch(r"cohdl-(\d+)-(\d+)-(\d+)", path.parent.name)
            want = "v" + ".".join(release.groups()) if release else None
            if facts.get("Release") != want:
                faults.append(f"Release reads {facts.get('Release')!r}, wants {want!r}")
    return faults


def skeleton(root):
    bad, seen = 0, 0
    for path in posts(root):
        seen += 1
        faults = skeleton_faults(path)
        bad += bool(faults)
        for fault in faults:
            print(f"FAIL {path.parent.name}: {fault}")
    print(f"skeleton: {seen} posts read, {bad} not the template")
    return 1 if bad or not seen else 0


# --- A8: nothing of the old page in the markup --------------------------------

OLD_CLASSES = {"c-kw", "c-ty", "c-unit", "c-str", "c-cm", "c-at", "callout", "callout-title",
               "page-title", "page-lede", "page-head", "post-meta", "crumbs", "code-figure",
               "code-caption", "code-file", "code-hint", "shell", "masthead"}


def markup_faults(path):
    doc, faults = parse(path), []
    for node in doc.walk():
        if "style" in node.attrs:
            faults.append(f"style attribute on <{node.tag}>")
    body = doc.one("body")
    if body is None:
        return faults + ["no body"]
    for node in body.walk():
        if node.tag in ("em", "i"):
            faults.append(f"<{node.tag}> {text(node)[:40]!r}")
        old = OLD_CLASSES & set(node.classes)
        if old:
            faults.append(f"old class {sorted(old)} on <{node.tag}>")
        if node.tag in ("script", "style"):
            continue
        for kid in node.kids:
            if isinstance(kid, str) and "→" in kid:
                near = re.sub(r"\s+", " ", kid).strip()[:50]
                faults.append(f"arrow in <{node.tag}>: {near!r}")
    return faults


def markup(root):
    bad, seen = 0, 0
    for path in posts(root):
        seen += 1
        faults = markup_faults(path)
        bad += bool(faults)
        for fault in faults:
            print(f"FAIL {path.parent.name}: {fault}")
    print(f"markup: {seen} posts read, {bad} with old markup")
    return 1 if bad or not seen else 0


# --- A9: the old sheet's pages can only become fewer ---------------------------

OLD_SHEET = re.compile(r"css/(style|prose|home|hiring)\.css")
NEW_SHEETS = ["/css/tokens.css", "/css/system.css", "/css/site.css"]


def links_old(source):
    return bool(OLD_SHEET.search(source))


def old_sheet(root, repo, phase_end=False):
    pin_bytes = OLD_PIN.read_bytes()
    pinned = pin_bytes.decode("utf-8").split("\n")[:-1]
    found_sha = hashlib.sha256(pin_bytes).hexdigest()
    bad = 0
    if found_sha != OLD_PIN_SHA256:
        bad += 1
        print(f"FAIL the pinned list is not the one this tool was written with: {found_sha}")
    shown = subprocess.run(
        ["git", "-C", str(repo), "grep", "-lE", OLD_SHEET.pattern, BASE3, "--", "site/public"],
        capture_output=True, text=True)
    at_base = sorted(line.split(":", 1)[1][len("site/public/"):]
                     for line in shown.stdout.splitlines() if line.endswith(".html"))
    if at_base != pinned:
        bad += 1
        print(f"FAIL the pinned list is not what {BASE3[:8]} holds ({len(at_base)} pages there)")
    current = sorted(str(p.relative_to(root)) for p in root.rglob("*.html")
                     if links_old(p.read_text(encoding="utf-8")))
    added = [p for p in current if p not in pinned]
    removed = [p for p in pinned if p not in current]
    for page in added:
        bad += 1
        print(f"FAIL added: {page} links the old sheet and did not at {BASE3[:8]}")
    converted = 0
    for page in removed:
        path = root / page
        if not path.exists():
            bad += 1
            print(f"FAIL gone: {page} is neither converted nor present")
            continue
        sheets = [n.attrs.get("href") for n in parse(path).find("link")
                  if "stylesheet" in (n.attrs.get("rel") or "").split()]
        if sheets == NEW_SHEETS:
            converted += 1
        else:
            bad += 1
            print(f"FAIL not converted: {page} links {sheets}")
    print(f"old-sheet: pinned {len(pinned)} (sha256 {found_sha[:16]}), now {len(current)}, "
          f"added {len(added)}, removed {len(removed)}, of which converted {converted}")
    for page in removed:
        print(f"  removed {page}")
    if phase_end:
        # What Phase 3 converts is named by the pin, not by whoever converts it:
        # the nine posts, and nothing else until section 10's last question is answered.
        due = [p for p in pinned if p.startswith("blog/")]
        for page in due:
            if page not in removed:
                bad += 1
                print(f"FAIL not done: {page} still links the old sheet")
        for page in removed:
            if page not in due:
                bad += 1
                print(f"FAIL not this phase's: {page} left the old sheet and is not one of the {len(due)} posts")
        print(f"phase end: {len(due)} posts due, {len([p for p in due if p in removed])} left the old sheet, "
              f"{len([p for p in removed if p not in due])} others left it")
    return 1 if bad or not pinned else 0


# --- L4: the sweep's cases, by name --------------------------------------------

CASES_PIN = HERE / "phase3-cases.txt"
SPEC = HERE.parent / "phase-three.md"
WIDTHS = ["1440x900", "1024x768", "390x844"]
PATTERN = {"account": "/account", "docs": "/docs", "request": "/request", "admin": "/admin",
           "admin-requests": "/admin/requests", "not-found": "(not found)",
           "route-error": "(route error)", "index": "/", "search": "/packages",
           "package": "/package/$"}


def cases(write):
    """Every case the sweep must report, one per line: pattern, state, width.
    The states are the first cells of the tables in phase-three.md headed
    "State | What shows | Known by", and of no other table."""
    states, inside = [], False
    for line in SPEC.read_text(encoding="utf-8").splitlines():
        if line == "| State | What shows | Known by |":
            inside = True
        elif inside and not line.startswith("|"):
            inside = False
        elif inside:
            named = re.match(r"\| `([a-z-]+(?:/[a-z-]+)?)` \|", line)
            if named:
                states.append(named.group(1))
    lines, bad = [], 0
    for state in states:
        prefix = state.split("/")[0]
        if prefix not in PATTERN:
            bad += 1
            print(f"FAIL {state}: no route pattern for the prefix {prefix!r}")
            continue
        lines += [f"{PATTERN[prefix]}\t{state}\t{width}" for width in WIDTHS]
    if len(set(states)) != len(states):
        bad += 1
        print("FAIL a state is named twice")
    printed = "\n".join(lines) + "\n"
    if write:
        CASES_PIN.write_text(printed, encoding="utf-8")
    elif CASES_PIN.read_text(encoding="utf-8") != printed:
        bad += 1
        print("FAIL phase3-cases.txt is not what the tables in phase-three.md name")
    patterns = sorted({line.split("\t")[0] for line in lines})
    print(f"cases: {len(states)} states, {len(lines)} cases, {len(patterns)} route identities: {patterns}")
    return 1 if bad or not lines else 0


# --- R8: the class names only the old sheet styles ------------------------------

OLD_CLASSES_PIN = HERE / "phase3-old-classes.txt"


def selector_classes(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    found = set()
    for selector in re.findall(r"([^{}]+)\{", css):
        if selector.strip().startswith("@") and not selector.strip().startswith("@scope"):
            continue
        found |= set(re.findall(r"\.(-?[_a-zA-Z][\w-]*)", selector))
    return found


def old_classes(write, repo):
    """Every class name a selector of styles.css or lands.css uses at BASE3."""
    names = set()
    for sheet in ("styles.css", "lands.css"):
        shown = subprocess.run(["git", "-C", str(repo), "show", f"{BASE3}:registry/src/ui/{sheet}"],
                               capture_output=True, text=True)
        names |= selector_classes(shown.stdout)
    printed = "\n".join(sorted(names)) + "\n"
    if write:
        OLD_CLASSES_PIN.write_text(printed, encoding="utf-8")
    bad = OLD_CLASSES_PIN.read_text(encoding="utf-8") != printed
    if bad:
        print(f"FAIL phase3-old-classes.txt is not what {BASE3[:8]} holds")
    print(f"old-classes: {len(names)} names at {BASE3[:8]}")
    return 1 if bad or not names else 0


def main(argv):
    commands = ("words", "skeleton", "markup", "old-sheet", "cases", "old-classes")
    if len(argv) < 2 or argv[1] not in commands:
        print(__doc__)
        return 2
    root = REPO / "site" / "dist"
    if "--root" in argv:
        root = Path(argv[argv.index("--root") + 1]).resolve()
    if argv[1] in ("words", "skeleton", "markup", "old-sheet") and not any(root.rglob("*.html")):
        print(f"REFUSED: {root} holds no page; build it first: npm run build --prefix site")
        return 2
    repo = Path(argv[argv.index("--repo") + 1]).resolve() if "--repo" in argv else REPO
    if argv[1] == "words":
        return words(root, "--write" in argv, "--historical" in argv or "--write" in argv, repo)
    if argv[1] == "skeleton":
        return skeleton(root)
    if argv[1] == "markup":
        return markup(root)
    if argv[1] == "cases":
        return cases("--write" in argv)
    if argv[1] == "old-classes":
        return old_classes("--write" in argv, repo)
    return old_sheet(root, repo, "--phase-end" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
