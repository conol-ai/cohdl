"""Publish a package and its 3D-body meshes, then prove from outside that every body has one.

Usage:
  python3 -I tools/publish_package.py [--registry URL] [--cohdl PATH] PACKAGE_DIR
  python3 -I tools/publish_package.py --verify-only [--registry URL] [--all-versions] [NAME[@X.Y.Z] ...]

A publish is not finished until every body it ships has a mesh. The registry's
3D viewer draws a body from a precomputed GLB (registry/tools/gen-meshes.mjs),
and a body without one shows "No mesh has been generated" and looks like a bug,
which is why this is not optional. So this tool runs, in order:

1. `cohdl publish PACKAGE_DIR` (its own output, its own exit code; if it fails,
   nothing else runs);
2. `node registry/tools/gen-meshes.mjs --upload NAME@VERSION` (needs
   `npm ci` in registry/ once; it reads the publish token itself, from
   COHDL_TOKEN or the `cohdl login` credentials file. This tool never reads,
   holds or prints a token);
3. the outside verification below, whatever step 2 returned, so a failed
   conversion is named by land rather than by stack trace;
4. the API-docs check: the registry's own `/api/packages/{name}` row for
   this version must say `api_docs: true`. `cohdl publish` builds and uploads
   the API docs best-effort after the tar is up, and when that compile fails
   (a `--cohdl` binary that cannot resolve the package's own pins is enough)
   it prints `api docs: skipped` and still exits 0, so without this check a
   version ships with no API page under a green wrapper. Nothing in
   `cohdl publish` or here skips the docs on purpose, so the check always
   applies. It is not part of `--verify-only`: versions published before API
   docs existed have none, and auditing must not start failing them.

Verification, per package version, from published bytes only:
- the land list is the registry's `/api/models` (its reading of the tar);
- the tarball itself is downloaded from `/packages/{name}/{ver}.tar`; each
  body's STEP is taken from it at the offset `/api/models` names, after
  checking the tar header there names that path, and hashed HERE;
- `/api/model-mesh` must answer 200, with `X-Source-Sha256` AND the GLB's own
  `asset.extras.source_sha256` both equal to that hash.
A body failing any of that is a failure. A land with a written no-body reason,
a pending land, or a land with nothing (state `none`) expects no mesh and is
never counted as one.

`--verify-only` publishes nothing and uploads nothing: it audits the newest
version of every package the registry lists (or the NAME[@VER] given; every
version with `--all-versions`). Exit 0 when every body has its own mesh, 1
when any does not (each named), 2 on a usage or registry error.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN_MESHES = ROOT / "registry/tools/gen-meshes.mjs"
DEFAULT_REGISTRY = "https://registry.cohdl.org"
USER_AGENT = "cohdl-publish-package/1 (+https://github.com/conol-ai/cohdl)"
TIERS = ("official", "brand", "contrib")


class RegistryError(Exception):
    pass


class Http:
    """The registry over HTTP. Tests substitute an object with the same three methods."""

    def __init__(self, registry: str):
        self.registry = registry.rstrip("/")

    def _get(self, path: str):
        req = urllib.request.Request(self.registry + path, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
        except urllib.error.HTTPError as e:
            return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()
        except urllib.error.URLError as e:
            raise RegistryError(f"{self.registry}{path}: {e.reason}") from None

    def json(self, path: str):
        status, _, body = self._get(path)
        if status != 200:
            raise RegistryError(f"{path}: HTTP {status}")
        return json.loads(body)

    def bytes(self, path: str) -> bytes:
        status, _, body = self._get(path)
        if status != 200:
            raise RegistryError(f"{path}: HTTP {status}")
        return body

    def mesh(self, path: str):
        """(status, headers, body) — a 404 is an answer here, not an error."""
        return self._get(path)


def q(**params) -> str:
    return urllib.parse.urlencode(params)


def quote_name(name: str) -> str:
    return urllib.parse.quote(name, safe="")


def tar_entry_name(header: bytes) -> str:
    name = header[0:100].split(b"\0", 1)[0].decode()
    prefix = header[345:500].split(b"\0", 1)[0].decode()
    return f"{prefix}/{name}" if prefix else name


def glb_source_sha256(glb: bytes):
    """The `asset.extras.source_sha256` a GLB records about itself, or None."""
    if len(glb) < 20 or glb[0:4] != b"glTF":
        return None
    (length,) = struct.unpack("<I", glb[12:16])
    if glb[16:20] != b"JSON":
        return None
    try:
        doc = json.loads(glb[20:20 + length])
    except ValueError:
        return None
    sha = (doc.get("asset") or {}).get("extras", {}).get("source_sha256")
    return sha if isinstance(sha, str) else None


def audit_version(client, name: str, version: str):
    """(bodies, with_mesh, failures, other_states) for one published version.

    failures: ["LAND: reason", ...]; other_states: {"no-body": n, ...} — lands
    that expect no mesh and are not counted against the version."""
    models = client.json(f"/api/models?{q(pkg=name, version=version)}")
    tar = None
    bodies = 0
    with_mesh = 0
    failures = []
    other = {}
    for land in models.get("lands", []):
        state = land.get("state")
        label = land.get("name", "?")
        if state != "model":
            other[state] = other.get(state, 0) + 1
            continue
        bodies += 1
        path = land.get("path", "")
        if not land.get("viewable"):
            failures.append(f"{label}: body `{path}` is not STEP, so no mesh can be generated")
            continue
        blob = land.get("blob")
        if not blob:
            failures.append(f"{label}: the archive contains no `{path}`")
            continue
        if tar is None:
            tar = client.bytes(f"/packages/{quote_name(name)}/{version}.tar")
        off, size = blob["offset"], blob["size"]
        if off < 512 or off + size > len(tar) or tar_entry_name(tar[off - 512:off]) != path:
            failures.append(f"{label}: the tarball has no `{path}` at offset {off}")
            continue
        sha = hashlib.sha256(tar[off:off + size]).hexdigest()
        status, headers, body = client.mesh(
            f"/api/model-mesh?{q(pkg=name, version=version, path=path, offset=off)}")
        if status == 404:
            failures.append(f"{label}: no mesh for its STEP (sha256 {sha})")
            continue
        if status != 200:
            failures.append(f"{label}: mesh request answered HTTP {status}")
            continue
        served = headers.get("x-source-sha256")
        recorded = glb_source_sha256(body)
        if served != sha or recorded != sha:
            failures.append(f"{label}: the mesh served belongs to STEP {recorded or served or 'unknown'}, "
                            f"not to this body's {sha}")
            continue
        with_mesh += 1
    return bodies, with_mesh, failures, other


def registry_versions(client, specs, all_versions: bool):
    """[(name, version)] for NAME[@VER] specs, or the whole registry when none."""
    names = []
    if specs:
        out = []
        for spec in specs:
            name, _, pinned = spec.rpartition("@") if re.search(r"@\d", spec) else (spec, "", "")
            if pinned:
                out.append((name, pinned))
            else:
                names.append(spec)
        if not names:
            return out
    else:
        out = []
        for tier in TIERS:
            page = client.json(f"/api/search?{q(q='', tier=tier)}")
            if page.get("truncated"):
                raise RegistryError(f"the registry lists more `{tier}` packages than one page; "
                                    "name them explicitly")
            names += [r["name"] for r in page.get("results", [])]
    for name in sorted(set(names)):
        versions = [v["version"] for v in client.json(f"/api/packages/{quote_name(name)}").get("versions", [])]
        out += [(name, v) for v in (versions if all_versions else versions[:1])]
    return out


def verify(client, targets, out=sys.stdout) -> int:
    total_bodies = total_meshes = 0
    others = {}
    failed = []
    for name, version in targets:
        bodies, meshes, failures, other = audit_version(client, name, version)
        total_bodies += bodies
        total_meshes += meshes
        for k, v in other.items():
            others[k] = others.get(k, 0) + v
        for f in failures:
            failed.append(f"{name}@{version} {f}")
    print(f"{len(targets)} package version(s); {total_bodies} bodies; {total_meshes} with a mesh keyed to "
          f"their STEP; {len(failed)} without", file=out)
    if others:
        # Scope, stated so this count is never read as tools/check_models.py's: these are the
        # states the published bytes declare. `pending` is a land the version's own
        # docs/RELEASE-STATUS.md names as pending (tools/models_pending.txt is not shipped), so a
        # pending land in a package with no such document is counted under `none`.
        print("lands expecting no mesh, as these published versions declare them (pending = named in "
              "the version's own docs/RELEASE-STATUS.md; not counted): "
              + ", ".join(f"{k} {v}" for k, v in sorted(others.items())), file=out)
    for f in failed:
        print(f"FAIL {f}", file=out)
    return 1 if failed else 0


def api_docs_problem(client, name: str, version: str):
    """None when the registry reports API docs for name@version, else why it does not.

    Reads `/api/packages/{name}` — the per-version rows there carry `api_docs`.
    `/packages/{name}/{ver}` has no such key (its `docs` lists the bundled
    reference documents, a different thing), so a check against it could
    never fire. A row without the key, or no row at all, is a failure with its
    own reason, never a pass: absence is "unconfirmed", not "present"."""
    try:
        detail = client.json(f"/api/packages/{quote_name(name)}")
    except RegistryError as e:
        return f"could not read the registry's version rows ({e}), so the API docs are unconfirmed"
    row = next((v for v in detail.get("versions", []) if v.get("version") == version), None)
    if row is None:
        return f"`/api/packages/{name}` lists no {version} row, so the API docs are unconfirmed"
    if "api_docs" not in row:
        return f"the {version} row in `/api/packages/{name}` carries no `api_docs` field, so the API docs are unconfirmed"
    if row["api_docs"] is not True:
        return f"the registry reports `api_docs: {json.dumps(row['api_docs'])}`, so the version has no API page"
    return None


def manifest_identity(package_dir: Path):
    text = (package_dir / "cohdl.toml").read_text(encoding="utf-8")
    pkg = re.search(r"^\[package\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    body = pkg.group(1) if pkg else ""
    name = re.search(r'^name\s*=\s*"([^"]+)"', body, re.M)
    version = re.search(r'^version\s*=\s*"([^"]+)"', body, re.M)
    if not (name and version):
        raise RegistryError(f"{package_dir}/cohdl.toml has no [package] name and version")
    return name.group(1), version.group(1)


def publish(package_dir: Path, registry: str, cohdl: str, client, run=subprocess.call, out=sys.stdout) -> int:
    name, version = manifest_identity(package_dir)
    env = {**os.environ, "COHDL_REGISTRY": registry}
    print(f"== cohdl publish {package_dir}", file=out, flush=True)
    rc = run([cohdl, "publish", str(package_dir)], env=env)
    if rc != 0:
        print(f"cohdl publish failed (exit {rc}); no meshes generated", file=out)
        return rc
    print(f"== meshes for {name}@{version}", file=out, flush=True)
    gen_rc = run(["node", str(GEN_MESHES), "--registry", registry, "--upload", f"{name}@{version}"], env=env)
    if gen_rc != 0:
        print(f"gen-meshes failed (exit {gen_rc}); verifying to name the lands it left without a mesh",
              file=out)
    print(f"== verifying {name}@{version} from outside", file=out, flush=True)
    rc = verify(client, [(name, version)], out=out)
    print(f"== API docs for {name}@{version} from outside", file=out, flush=True)
    problem = api_docs_problem(client, name, version)
    if problem:
        print(f"FAIL {name}@{version} has no confirmed API docs: {problem}. `cohdl publish` skips them "
              f"without failing when it cannot compile the package. Run `cohdl docs {package_dir} --publish` "
              f"with a cohdl built in the tree being published, so it resolves this package's own "
              f"[dependencies] pins; the published tar does not change. If that command fails too, the "
              f"failure is in the package, not in the binary: {name}@{version} is immutable and already "
              f"out, so the fix ships as a new patch version with the compile fixed.", file=out)
    else:
        print(f"{name}@{version}: API docs present", file=out)
    return rc or (1 if gen_rc else 0) or (1 if problem else 0)


def main(argv=None, client=None, run=subprocess.call, out=sys.stdout) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--registry", default=os.environ.get("COHDL_REGISTRY", DEFAULT_REGISTRY))
    parser.add_argument("--cohdl", default="cohdl", help="the cohdl binary (default: `cohdl` on PATH)")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--all-versions", action="store_true", help="with --verify-only: every version, not the newest")
    parser.add_argument("targets", nargs="*", help="PACKAGE_DIR to publish, or NAME[@VER] with --verify-only")
    args = parser.parse_args(argv)
    client = client or Http(args.registry)
    try:
        if args.verify_only:
            return verify(client, registry_versions(client, args.targets, args.all_versions), out=out)
        if len(args.targets) != 1:
            parser.error("publish takes exactly one PACKAGE_DIR")
        return publish(Path(args.targets[0]), args.registry, args.cohdl, client, run=run, out=out)
    except RegistryError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
