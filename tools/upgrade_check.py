#!/usr/bin/env python3
"""Offline prototype for reviewing changes to CoHDL footprints and pin assignments."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
# Reuse only the generic KiCad S-expression reader. No supplier is selected.
from jlc_frame_board import board_sexpr, children  # noqa: E402
from upgrade_diff import ACTIONS, compare, declarations  # noqa: E402


def run(args, **kwargs):
    proc = subprocess.run(args, stderr=subprocess.PIPE, **kwargs)
    if proc.returncode:
        raise ValueError(proc.stderr.decode(errors="replace").strip() or f"{args[0]} failed")
    return proc.stdout


def unpack(source, paths, root):
    """Only read local objects. Never use a compiler or script from the revision under test."""
    if source.startswith("git:"):
        env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_LITERAL_PATHSPECS="1")
        commit = run(["git", "rev-parse", "--verify", "--end-of-options", source[4:] + "^{commit}"],
                     cwd=ROOT, env=env, stdout=subprocess.PIPE).decode().strip()
        with tempfile.TemporaryFile() as archive:
            run(["git", "archive", "--format=tar", commit, "--", *paths], cwd=ROOT, env=env, stdout=archive)
            archive.seek(0)
            with tarfile.open(fileobj=archive) as tree:
                for member in tree:
                    if not (member.isfile() or member.isdir()):
                        raise ValueError(f"unsupported archive entry {member.name}")
                    tree.extract(member, root, filter="data")
        return commit
    for rel in paths:
        src = Path(source)
        for part in Path(rel).parts:
            src = src / part
            if src.is_symlink():
                raise ValueError(f"links are not supported in snapshot {src}")
        if not src.is_dir():
            raise ValueError(f"{src} is not a directory (use git:REV for a commit)")
        if any(p.is_symlink() for p in src.rglob("*")):
            raise ValueError(f"links are not supported in snapshot {src}")
        shutil.copytree(src, root / rel)
    return "directory"


def project_facts(path):
    """Use only fresh compiler outputs. The KiCad netlist names the resolved land, including modules."""
    net, = (path / "out").glob("*.net")
    root = board_sexpr(net.read_text(encoding="utf-8"))
    components, = children(root, "components")
    nets, = children(root, "nets")
    facts, refs = {}, defaultdict(list)
    paths = tomllib.loads((path / "design.lock").read_text(encoding="utf-8"))["designators"]
    instances = {ref: name for name, ref in paths.items()}
    if len(instances) != len(paths):
        raise ValueError("ambiguous design.lock")

    def value(node, key):
        child, = children(node, key)
        return child[1]

    for comp in children(components, "comp"):
        ref, fq = value(comp, "ref"), value(comp, "footprint")
        if not fq:
            raise ValueError(f"{ref} has no resolved primary footprint")
        if ("instance", ref) in facts:
            raise ValueError(f"duplicate designator {ref}")
        fields = {value(f, "name"): f[2] for group in children(comp, "fields")
                  for f in children(group, "field") if value(f, "name") in ("MFR", "MPN")}
        facts["instance", ref] = {("instance", "primary"): {"footprint": fq, **fields}}
        refs[fq].append(ref)
    if set(instances) != {ref for _, ref in facts}:
        raise ValueError("netlist and design.lock disagree on designators")
    for node in children(nets, "net"):
        for end in children(node, "node"):
            ref, pin = value(end, "ref"), value(end, "pin")
            facts["instance", ref]["nets", pin] = value(node, "name")
    for layout in (path / "out").glob("*-layout.json"):
        doc = json.loads(layout.read_bytes())
        if doc["schema_version"] != 1:
            raise ValueError("unsupported placement schema")
        for place in doc["placements"]:
            ref = paths[place["instance"]]
            facts["instance", ref]["placement", ""] = {
                "at": place["at"], "rotate": place["rotate"], "side": place.get("side", "top")}
    for models in (path / "out").glob("*-models.json"):
        doc = json.loads(models.read_bytes())
        if doc["schema_version"] != 1:
            raise ValueError("unsupported models schema")
        for model in doc["models"]:
            facts["model", model["footprint"]] = {
                ("model", ""): {k: model[k] for k in ("sha256", "offset_mm", "rotate_deg")}}
    if not refs:
        raise ValueError("no components found in the built design")
    return facts, dict(refs), instances


def snapshot(source, args):
    """Compare isolated copies. Even 'docs' can write a lock on first resolution."""
    with tempfile.TemporaryDirectory(prefix="cohdl-upgrade-") as tmp:
        root = Path(tmp)
        paths = ["lib"] + ([args.project] if args.project else [])
        revision = unpack(source, paths, root)
        # Neither a project named cohdl nor one named .home may collide with
        # the trusted compiler or its empty cache. The binary finds lib/ above it.
        runtime = Path(tempfile.mkdtemp(prefix="runtime-", dir=root))
        exe = runtime / "cohdl"
        shutil.copy2(args.cohdl, exe)
        env = dict(os.environ, COHDL_HOME=str(runtime / "home"))
        env.pop("COHDL_STD", None)

        def compile_at(path, command):
            lock = path / "cohdl.lock"
            previous = lock.read_bytes() if lock.exists() else None
            result = run([str(exe), command, str(path)], cwd=root, env=env, stdout=subprocess.PIPE)
            if previous is not None and lock.read_bytes() != previous:
                raise ValueError(f"{path.relative_to(root)}/cohdl.lock is stale")
            return result

        def docs(path):
            return json.loads(compile_at(path, "docs"))

        packages = {}
        lib = root / "lib"
        # A second version under lib/name/version must not silently escape a
        # scan. The prototype supports one direct manifest per package family.
        for file in sorted(lib.rglob("cohdl.toml")):
            pkg = tomllib.loads(file.read_text(encoding="utf-8"))["package"]
            name = pkg["name"]
            if file.parent.relative_to(lib).as_posix() != name or name in packages:
                raise ValueError(f"expected one library package per family at lib/{name}")
            packages[name] = file.parent
        if not packages or "std" not in packages:
            raise ValueError("no lib/std in snapshot")
        if any((p / "deps").exists() for p in packages.values()):
            raise ValueError("package-local deps/ overrides are not supported")

        facts, refs, instances = {}, None, {}
        versions, owners = {}, {}

        def collect(doc):
            pkg = doc["package"]
            versions[pkg["name"]] = pkg["version"]
            for key, record in declarations(doc, refs):
                if key in facts:
                    raise ValueError(f"ambiguous declaration {key[1]}")
                facts[key] = record
                owners[key] = pkg["name"]

        if args.project:
            path = root / args.project
            if (path / "deps").exists():
                raise ValueError("project-local deps/ overrides are not supported")
            if (path / "out").exists():
                shutil.rmtree(path / "out")
            compile_at(path, "build")
            facts, refs, instances = project_facts(path)
            project = docs(path)
            collect(project)
            roots = {fq.split("::", 1)[0] for fq in refs}
            for dep in project["dependencies"]:
                versions[dep["name"]] = dep["version"]
                if dep["root"] in roots:
                    owner = docs(packages[dep["name"]])
                    if owner["package"]["version"] != dep["version"]:
                        raise ValueError(f"unexpected version for {dep['name']}")
                    collect(owner)
            for name in refs:
                if ("footprint", name) not in facts:
                    raise ValueError(f"no projected footprint for {name}")
        else:
            # A part in e.g. flash can use geometry from soic. Include the
            # resolved closure even if the selected package didn't change.
            pending = set(packages) if not args.package else set(args.package) & packages.keys()
            while pending:
                name = min(pending)
                pending.remove(name)
                doc = docs(packages[name])
                collect(doc)
                pending.update(d["name"] for d in doc["dependencies"] if d["name"] not in versions)

        return {"revision": revision, "versions": versions, "refs": refs, "instances": instances,
                "placements": {ref: facts["instance", ref]["placement", ""] for ref in instances
                               if ("placement", "") in facts["instance", ref]},
                "counts": dict(Counter(k for k, _ in facts))}, facts, owners


def report(args):
    old, before, owners1 = snapshot(args.before, args)
    new, after, owners2 = snapshot(args.after, args)
    for package in args.package or []:
        if package not in old["versions"] and package not in new["versions"]:
            raise ValueError(f"unknown package: {package}")
    changes = compare(before, after)
    for row in changes:
        key = (row["kind"], row["name"])
        if key in owners2 or key in owners1:
            row["package"] = owners2.get(key, owners1.get(key))
        if args.project and row["kind"] in ("footprint", "model"):
            row["refs_before"] = old["refs"].get(row["name"], [])
            row["refs_after"] = new["refs"].get(row["name"], [])
            # Numbers can move under a stable netlist. For each local centre,
            # show which net reaches it on both revisions of a designator.
            common = sorted(set(row["refs_before"]) & set(row["refs_after"]))
            for centre in row.get("renumbered_centres", []):
                for ref in common:
                    a = before["instance", ref].get(("nets", centre["before"]))
                    b = after["instance", ref].get(("nets", centre["after"]))
                    if a is not None or b is not None:
                        centre.setdefault("nets_by_ref", {})[ref] = {"before": a, "after": b}
    levels = Counter(row["level"] for row in changes)
    return {"schema_version": 1, "project": args.project, "packages": sorted(set(args.package or [])),
            "before": old, "after": new,
            "review": levels["review"], "info": levels["info"], "findings": changes,
            "actions": {a: ACTIONS[a] for a in sorted({a for row in changes for a in row["areas"]})}}


def short(value):
    if value is None:
        return "absent"
    if isinstance(value, list) and len(value) == 1:
        return short(value[0])
    if isinstance(value, list) and all(isinstance(x, dict) for x in value):
        return f"{len(value)} entries"
    if isinstance(value, dict):
        if "region" in value:
            return short(value["region"]) + " " + value["layers"]
        if "sha256" in value:
            return f'{value["sha256"][:12]} offset={value["offset_mm"]} rotation={value["rotate_deg"]}'
        if "at" in value:
            detail = ["(" + ", ".join(map(str, value["at"])) + ")"]
            if value.get("rotate"):
                detail.append(f'rotate {value["rotate"]}')
            for k in ("side", "shape", "layer"):
                if k in value:
                    detail.append(value[k])
            if "size" in value:
                detail.append("x".join(value["size"]))
            for k in ("mask_expansion", "paste", "drill", "corner_radius", "chamfer"):
                if value.get(k) is not None:
                    detail.append(k + "=" + short(value[k]))
            return " ".join(detail)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def summary(data):
    title = data["project"] or (", ".join(data["packages"]) + " and dependencies" if data["packages"] else "library")
    yield f"{title} | {data['review']} review, {data['info']} informational (mm, degrees)"
    yield " -> ".join(data[side]["revision"][:12] for side in ("before", "after"))
    for row in data["findings"]:
        pkg, name = row.get("package"), row["name"]
        release = ""
        if pkg:
            versions = [data[s]["versions"].get(pkg, "-") for s in ("before", "after")]
            release = f"{pkg} {versions[0]} -> {versions[1]}  "
        yield f"\n[{row['level']}] {release}{row['kind']} {name}"
        if "refs_before" in row:
            for ref in sorted(set(row["refs_before"] + row["refs_after"])):
                side = "after" if ref in row["refs_after"] else "before"
                place = data[side]["placements"].get(ref)
                yield f'  {ref} {data[side]["instances"][ref]}' + (f" {short(place)}" if place else "")
        for change in row.get("renumbered_centres", []):
            x, y = change["at"]
            yield (f'  Same local centre ({x}, {y}) on {change["layer"]}: '
                   f'pad {change["before"]} -> {change["after"]}')
            for ref, pair in change.get("nets_by_ref", {}).items():
                yield f'    {ref} net {pair["before"] or "(unconnected)"} -> {pair["after"] or "(unconnected)"}'
        for area in row["areas"]:
            deltas = [d for d in row["changes"] if d["area"] == area]
            ids = ", ".join(d["id"] for d in deltas if d["id"])
            yield f"  {area} {ids}  {ACTIONS[area]}"
            for d in deltas[:3]:
                a, b = short(d["before"]), short(d["after"])
                change = f"{a} -> {b}" if a != b else "details changed (see --json)"
                yield f'    {d["id"]} {change}'
            if len(deltas) > 3:
                yield f"    + {len(deltas)-3} more (see --json)"
    yield "\nFull deltas: --json. A clean comparison does not certify a routed board."


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before", help="tree containing lib/, or git:REV in the CoHDL repository")
    ap.add_argument("after", help="second tree, or git:REV")
    select = ap.add_mutually_exclusive_group()
    select.add_argument("--project", help="compare a freshly built design at this relative path in both trees")
    select.add_argument("--package", action="append", help="scan a package and its dependencies (repeatable)")
    ap.add_argument("--cohdl", type=Path, default=ROOT / "target/debug/cohdl")
    ap.add_argument("--json", action="store_true", help="emit complete machine-readable changes")
    ap.add_argument("--fail-on-review", action="store_true", help="exit 3 when a review is needed")
    args = ap.parse_args(argv)
    if args.project is not None:
        rel = Path(args.project)
        if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] in ("lib", ".git"):
            ap.error("--project must be a relative project directory outside lib/")
        args.project = rel.as_posix()
    try:
        data = report(args)
    except (OSError, ValueError, KeyError, IndexError, TypeError, tarfile.TarError) as exc:
        print(f"upgrade check incomplete: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
          if args.json else "\n".join(summary(data)))
    return 3 if args.fail_on_review and data["review"] else 0


if __name__ == "__main__":
    sys.exit(main())
