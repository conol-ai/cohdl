"""Bump library package versions and carry the change through every pin and lock.

Usage: python3 -I tools/bump_packages.py [--check] [PACKAGE=VERSION ...]

RFC-029 pins exact versions and content hashes, so changing one package's
content ripples: every manifest that pins it must name the new version, every
cohdl.lock that carries it must record its new hash, and a library package
whose manifest or lock changed has itself changed content, so it needs its own
new version (a patch bump here) and the ripple continues. This tool walks that
to a fixed point, in dependency order, for lib/ and examples/:

- PACKAGE=VERSION sets a package's [package] version (PACKAGE is its path
  below lib/, e.g. `qfn` or `@espressif/esp32`);
- every [dependencies] pin on a bumped package is rewritten;
- every library package whose manifest pin changed gets a patch bump (unless
  given its own version on the command line);
- every cohdl.lock entry is rewritten with the version and content hash of the
  package now in lib/ (the hash is `src/hash.rs::package_content_hash`,
  reproduced exactly and checked against the existing locks by `--check`).

`--check` changes nothing and fails if any lock entry's hash differs from the
package's content, i.e. it is the offline E1103 sweep for the whole tree.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "lib"


def content_hash(directory):
    """`sha256:` hex over every regular file (dotfiles skipped), sorted by
    `/`-joined relative path: path, NUL, decimal length, NUL, bytes."""
    files = []

    def walk(d):
        for entry in sorted(d.iterdir()):
            if entry.name.startswith("."):
                continue
            if entry.is_dir():
                walk(entry)
            elif entry.is_file():
                files.append((entry.relative_to(directory).as_posix(), entry))

    walk(directory)
    files.sort(key=lambda f: f[0])
    h = hashlib.sha256()
    for rel, path in files:
        data = path.read_bytes()
        h.update(rel.encode())
        h.update(b"\0")
        h.update(str(len(data)).encode())
        h.update(b"\0")
        h.update(data)
    return "sha256:" + h.hexdigest()


def packages():
    """{manifest name: directory} for every package under lib/."""
    out = {}
    for manifest in sorted(LIB.rglob("cohdl.toml")):
        if not (manifest.parent / "src").is_dir():
            continue
        m = re.search(r'^name\s*=\s*"([^"]+)"', manifest.read_text(encoding="utf-8"), re.M)
        out[m.group(1)] = manifest.parent
    return out


def version_of(directory):
    return re.search(r'^version\s*=\s*"([^"]+)"', (directory / "cohdl.toml").read_text(encoding="utf-8"), re.M).group(1)


def set_version(directory, version):
    path = directory / "cohdl.toml"
    text = path.read_text(encoding="utf-8")
    path.write_text(re.sub(r'^version\s*=\s*"[^"]+"', 'version = "%s"' % version, text, count=1, flags=re.M), encoding="utf-8")


def deps_of(directory):
    """{dependency name: pinned version} from a manifest's [dependencies]."""
    text = (directory / "cohdl.toml").read_text(encoding="utf-8")
    m = re.search(r"^\[dependencies\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        d = re.match(r'^\s*"?([^"=\s]+)"?\s*=\s*"([^"]+)"', line)
        if d:
            out[d.group(1)] = d.group(2)
    return out


def set_pin(directory, name, version):
    path = directory / "cohdl.toml"
    text = path.read_text(encoding="utf-8")
    key = re.escape(name)
    new = re.sub(r'^(\s*"?%s"?\s*=\s*)"[^"]+"' % key, lambda m: m.group(1) + '"%s"' % version, text, count=1, flags=re.M)
    if new != text:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def patch(version):
    a, b, c = (int(v) for v in version.split("."))
    return "%d.%d.%d" % (a, b, c + 1)


LOCK_ENTRY = re.compile(r'(\[\[package\]\]\s*\nname = "([^"]+)"\s*\nversion = )"([^"]+)"(\s*\nhash = )"([^"]+)"')


def rewrite_lock(directory, pkgs):
    path = directory / "cohdl.lock"
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")

    def sub(m):
        name = m.group(2)
        if name not in pkgs:
            return m.group(0)
        d = pkgs[name]
        return '%s"%s"%s"%s"' % (m.group(1), version_of(d), m.group(4), content_hash(d))

    new = LOCK_ENTRY.sub(sub, text)
    if new != text:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def order(pkgs):
    """Library packages, dependencies before dependents."""
    seen, out = set(), []

    def visit(name):
        if name in seen or name not in pkgs:
            return
        seen.add(name)
        for dep in deps_of(pkgs[name]):
            visit(dep)
        out.append(name)

    for name in sorted(pkgs):
        visit(name)
    return out


def check(pkgs):
    bad = []
    for directory in [pkgs[n] for n in sorted(pkgs)] + sorted(p for p in (ROOT / "examples").iterdir() if (p / "cohdl.toml").is_file()):
        lock = directory / "cohdl.lock"
        if not lock.is_file():
            continue
        for m in LOCK_ENTRY.finditer(lock.read_text(encoding="utf-8")):
            name, version, digest = m.group(2), m.group(3), m.group(5)
            if name in pkgs and (version_of(pkgs[name]) != version or content_hash(pkgs[name]) != digest):
                bad.append("%s: %s %s is not lib/'s %s %s" % (lock.relative_to(ROOT), name, version,
                                                                version_of(pkgs[name]), content_hash(pkgs[name])))
    return bad


def main():
    args = sys.argv[1:]
    pkgs = packages()
    by_path = {d.relative_to(LIB).as_posix(): n for n, d in pkgs.items()}
    if args == ["--check"]:
        bad = check(pkgs)
        for line in bad:
            print(line, file=sys.stderr)
        print("%d lock entr%s stale" % (len(bad), "y" if len(bad) == 1 else "ies"))
        return 1 if bad else 0
    explicit = {}
    for arg in args:
        path, version = arg.split("=", 1)
        # RFC-029 pins are exact X.Y.Z; anything else would be written into manifests and locks.
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            sys.exit("%s: %r is not an exact X.Y.Z version" % (path, version))
        explicit[by_path[path]] = version
    changed = {}
    for name, version in explicit.items():
        set_version(pkgs[name], version)
        changed[name] = version
    examples = sorted(p for p in (ROOT / "examples").iterdir() if (p / "cohdl.toml").is_file())
    while True:
        more = {}
        for name in order(pkgs):
            if name in changed:
                continue
            pins = deps_of(pkgs[name])
            if any(dep in changed and pins[dep] != changed[dep] for dep in pins):
                more[name] = explicit.get(name) or patch(version_of(pkgs[name]))
        if not more:
            break
        for name, version in more.items():
            set_version(pkgs[name], version)
            changed[name] = version
    for directory in [pkgs[n] for n in order(pkgs)] + examples:
        for dep, version in changed.items():
            if dep in deps_of(directory):
                set_pin(directory, dep, version)
    for name in order(pkgs):  # leaves first: a lock records its dependencies' final hashes
        rewrite_lock(pkgs[name], pkgs)
    for directory in examples:
        rewrite_lock(directory, pkgs)
    for name in sorted(changed):
        print("%s %s" % (pkgs[name].relative_to(LIB).as_posix(), changed[name]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
