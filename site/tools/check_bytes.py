#!/usr/bin/env python3
"""The built site against the bytes it was published with. Needs full history; stdlib only:

    python3 -I site/tools/check_bytes.py [parity|final|release|footer] [DIR]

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
         looked for on the new post too. This is the default.

This proves one change, the move to a build. A page published after 0.12.0 is
outside it, and is not a reason to edit it.
"""
import io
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
    return files


def main(argv):
    mode = argv[1] if len(argv) > 1 else "footer"
    if mode not in ("parity", "final", "release", "footer") or len(argv) > 3:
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
    faults += [f"{name}: missing" for name in sorted(want.keys() - have.keys())]
    faults += [f"{name}: not in the reference" for name in sorted(have.keys() - want.keys())]
    faults += [f"{name}: differs" for name in sorted(have.keys() & want.keys())
               if want[name] is not None and have[name] != want[name]]
    if mode == "footer" and have.get(POST, b"").count((DISCORD + NAV_END).encode()) != 1:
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
