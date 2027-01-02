#!/usr/bin/env python3
"""The built site against the bytes it was published with. Needs full history; stdlib only:

    python3 -I site/tools/check_bytes.py [parity|final|release|footer|posts|syntax] [DIR]

The reference is site/public at a8bae7cb, the last commit whose pages were
files, and a short list of reviewed changes to it. DIR (default: site/dist)
must hold those files and no others, each byte for byte.

parity   the two Discord invites of fee142b1. The migration was held to this.
final    and the five package links that opened the registry's JSON.
release  and what pull request 211 published while the pages were moving: the
         0.12.0 post. The feed and the sitemap must be the very files that
         commit served. The blog index must be the reference with one row
         added and its count raised. The post is a new page with no bytes to
         be held to; phase3_oracles.py words holds its text, code, links and
         head to the page published.
footer   and the Discord invite the owner put back in the footer: one link,
         last in the footer's nav, on every page and in no other file. It is
         looked for on the new post too.
posts    and the post layout of 1 January 2027: four places of css/site.css,
         written out below. No page and no other file.
syntax   and the syntax colour of 2 January 2027: spans the build adds inside
         <pre>, and nothing else. A sample the reference marks by hand must be
         its very bytes. Any other must be the reference once the spans of
         SPAN are taken out, and how many gained them is SAMPLES, no more and
         no fewer. This is the default.

This proves one change, the move to a build. A page published after 0.12.0 is
outside it, and is not a reason to edit it.
"""
import io
import re
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PIN = "a8bae7cb274baa6ca6bbff23899af32ccfd3b170"
RELEASE = "4f39acf89fec84fa5330fe03d952ad6c60efb674"
INVITE = ("https://discord.gg/x7DXPvK66", "https://discord.gg/cyXs4rytY9")
INVITED = ["blog/ai-native-programming-language-for-hardware/index.html", "use-cases/index.html"]
PACKAGES = "https://registry.cohdl.org/packages/", "https://registry.cohdl.org/package/"
LINKED = {"blog/cohdl-0-6-0/index.html": ["@st/stm32", "@espressif/esp32", "@sifli/sf32"],
          "blog/cohdl-0-7-0/index.html": ["can", "motor-driver"]}
POST = "blog/cohdl-0-12-0/index.html"
ABOUT = ("cohdl check-schematic tells you whether a KiCad schematic is the same circuit as a CoHDL design, and "
         "lists what to fix. cohdl inventory prints the resolved design as JSON.")
ROW = f"""            <tr>
              <td class="when"><time datetime="2026-12-31">31 December 2026</time></td>
              <th scope="row"><a href="/blog/cohdl-0-12-0/">CoHDL 0.12.0: Checking KiCad Schematics</a></th>
              <td>{ABOUT}</td>
              <td class="tag ref">release</td>
            </tr>
"""


NAV_END = """        </nav>
      </div>
      <div class="wrap">
        <small class="t-small">Set in"""
DISCORD = ('          <a href="https://discord.gg/cyXs4rytY9" target="_blank" rel="noopener noreferrer" '
           'aria-label="Join on Discord (opens in a new tab)">Join on Discord</a>\n')

# What the post layout changed in css/site.css: each place once, as it was and as it is.
LAYOUT = [
          ("""/* At 1024 the prototype's 4/span 9 article occupied the metadata columns,
   sending the margin to a second grid row after the entire post. */
@media (max-width: 68rem) {
  .page--post > .prose { grid-column: 4 / span 6; }
}
""",
           """/* A post has no sidebar, so its article starts at the first column, under the
   title; the space left over is on the right (phase-three.md section 7). Nine
   columns stop short of the facts at every width that has them. */
.page--post > .prose { grid-column: 1 / span 9; }
"""),
          ("""   that is up to 11px over, into a gutter that is never under 20.
   Not on a post: its facts hold columns 11-12 and stay there. */
.page:not(.page--post) > .prose > .code {
""",
           """   that is up to 11px over, into a gutter that is never under 20.
   A post's article starts at column 1, so there the same nine columns end
   clear of its facts, at 11 (at 10 below 68rem). */
.page > .prose > .code {
"""),
          ("""@media (max-width: 47rem) {
  .page:not(.page--post) > .prose > .code {
    width: auto;
    max-width: none;
  }
}
""",
           """@media (max-width: 47rem) {
  .page > .prose > .code {
    width: auto;
    max-width: none;
  }
}

/* A picture in a post takes the same nine columns; its caption keeps its own
   measure. A mark or an upright picture keeps its size. */
@media (min-width: 47.0625rem) {
  .page--post > .prose > .fig--body,
  .page--post > .prose > .fig--board {
    width: calc((min(100vw - 2 * var(--gutter), var(--wrap)) - 11 * var(--gap)) * 0.75 + 8 * var(--gap));
  }
}

/* A line longer than its block scrolls, and says so. Where scrollbars overlay
   the page and hide, a cut line looked like the end of it. The bar is one
   quarter line, so the block keeps the grid. Other browsers keep their own. */
@supports selector(::-webkit-scrollbar) {
  .page .code pre {
    scrollbar-color: auto;
    scrollbar-width: auto;
  }
  .page .code pre::-webkit-scrollbar {
    height: var(--q);
  }
  .page .code pre::-webkit-scrollbar-track {
    margin-inline: 1.5rem;
  }
  .page .code pre::-webkit-scrollbar-thumb {
    background: var(--scrollbar);
  }
}
"""),
          ("""  .page:not(.page--post) > .prose > .tbl--labelled:has(""",
           """  .page > .prose > .tbl--labelled:has(""")]

SPAN = re.compile(rb'<span class="(?:k|t|u|s|c|e|p|sec)">|</span>')
BY_HAND = re.compile(rb'<span class="[ktusce]">')
PRE = re.compile(rb"(<pre\b[^>]*><code>)(.*?)(?=</code></pre>)", re.S)
# The samples of the pages held to the reference: marked by hand, coloured by the build, and plain.
SAMPLES = {"by hand": 39, "coloured": 129, "plain": 9}


def uncoloured(data, reference, seen):
    """The page as it was before the build coloured it, and its samples counted into `seen`."""
    references = [m.group(2) for m in PRE.finditer(reference)]
    if len(PRE.findall(data)) != len(references):
        return data

    def sample(match, at=iter(references)):
        was, now = next(at), match.group(2)
        if BY_HAND.search(was):
            seen["by hand"] += 1
            return match.group()
        seen["coloured" if BY_HAND.search(now) or b'class="sec"' in now else "plain"] += 1
        return match.group(1) + (was if SPAN.sub(b"", now) == SPAN.sub(b"", was) else now)
    return PRE.sub(sample, data)


def git(*args):
    ran = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True)
    if ran.returncode != 0:
        sys.exit(f"REFUSED: git {' '.join(args)}: {ran.stderr.decode().strip()} (a shallow clone?)")
    return ran.stdout


def replace(files, name, old, new):
    old, new = old.encode(), new.encode()
    if files[name].count(old) != 1:
        sys.exit(f"REFUSED: the reference's {name} holds {old[:80]!r} {files[name].count(old)} times, not once")
    files[name] = files[name].replace(old, new)


def expected(mode):
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", PIN, "site/public"))) as tar:
        files = {m.name[len("site/public/"):]: tar.extractfile(m).read() for m in tar if m.isfile()}
    assert len(files) == 86
    for name in INVITED:
        replace(files, name, *(f'href="{url}"' for url in INVITE))
    if mode == "parity":
        return files
    for name, packages in LINKED.items():
        for package in packages:
            replace(files, name, *(f'href="{at}{package}"' for at in PACKAGES))
    if mode == "final":
        return files
    for name in ("blog/feed.xml", "sitemap.xml"):
        files[name] = git("show", f"{RELEASE}:site/public/{name}")
    replace(files, "blog/index.html", "Ten posts since August 2026.", "Eleven posts since August 2026.")
    replace(files, "blog/index.html", "          <tbody>\n", "          <tbody>\n" + ROW)
    files[POST] = None
    if mode == "release":
        return files
    for name in files:
        if name.endswith(".html") and name != POST:
            replace(files, name, NAV_END, DISCORD + NAV_END)
    if mode == "footer":
        return files
    for was, now in LAYOUT:
        replace(files, "css/site.css", was, now)
    return files


def main(argv):
    mode = argv[1] if len(argv) > 1 else "syntax"
    if mode not in ("parity", "final", "release", "footer", "posts", "syntax") or len(argv) > 3:
        print(__doc__)
        return 2
    root = Path(argv[2]) if len(argv) > 2 else REPO / "site/dist"
    if root.is_symlink() or not (root / "404.html").is_file():
        print(f"REFUSED: {root} is not a built site; run: npm run build --prefix site")
        return 2
    want, faults, have = expected(mode), [], {}
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            faults.append(f"{name}: a symbolic link")
        elif path.is_file():
            have[name] = path.read_bytes()
    if mode == "syntax":
        seen = dict.fromkeys(SAMPLES, 0)
        for name in have.keys() & want.keys():
            if name.endswith(".html") and want[name] is not None:
                have[name] = uncoloured(have[name], want[name], seen)
        said = ", ".join(f"{n} {kind}" for kind, n in seen.items())
        print(f"samples: {said}")
        if seen != SAMPLES:
            faults.append(f"samples: {said}, and not {', '.join(f'{n} {kind}' for kind, n in SAMPLES.items())}")
    faults += [f"{name}: missing" for name in sorted(want.keys() - have.keys())]
    faults += [f"{name}: not in the reference" for name in sorted(have.keys() - want.keys())]
    faults += [f"{name}: differs" for name in sorted(have.keys() & want.keys())
               if want[name] is not None and have[name] != want[name]]
    if mode in ("footer", "posts", "syntax") and have.get(POST, b"").count((DISCORD + NAV_END).encode()) != 1:
        faults.append(f"{POST}: the Discord invite is not last in its footer, once")
    for fault in faults:
        print(f"FAIL {fault}")
    new = [name for name, data in want.items() if data is None]
    same = sum(want[name] is not None and have.get(name) == want[name] for name in want)
    print(f"{mode}: {len(have)} files, {len(want)} wanted, {same} byte for byte"
          + (f", new: {', '.join(new)}" if new else "") + f"; {len(faults)} faults")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
