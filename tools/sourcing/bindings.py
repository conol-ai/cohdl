"""Fail-closed supplier bindings for the offline library generators.

Both sourcing tables are optional during generation. Missing or malformed data
produces no binding; it never makes an otherwise valid catalog regeneration
fail. Entries participate only with an unambiguous effective footprint; an
alternate without an explicit footprint inherits its primary's footprint.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import Any

from .w3_rule import (RULE as W3_RULE, bias_supported as w3_bias_supported,
                      not_drawn_excess as w3_not_drawn_excess, required as w3_required,
                      sample_ok as w3_sample_ok, views_consistent as w3_views_consistent)


SCHEMA_VERSION = 1
SHA256 = re.compile(r"[0-9a-f]{64}")
ROTATIONS = {0, 90, 180, 270}
MAP_FIELDS = {"mfr", "mpn", "pn", "rule", "category", "snapshot_sha256", "date"}
FRAME_FIELDS = {
    "id", "package", "package_version", "footprint", "supplier", "pn",
    "mapping", "measured", "exception", "evidence", "evidence_ref",
}
CARRY_FIELDS = {"package", "footprint", "from_version", "to_version", "geometry_sha256"}
# `sampled` is optional: a row without it reads as `sampled: null`.
SAMPLED_FIELD = "sampled"
# `carried` is optional too: a row carried to a new land by the RFC-035 rule (a)
# (tools/sourcing/carry_rule.py) from a row that has its own evidence.
CARRIED_FIELD = "carried"
CARRY_RULE = "rfc035-carry-a"
# The passive 0.2.12 package tree (git tree object). Rows carried by rule (a) stand on 0.2.12 evidence whose
# W3 groups hash their land files; those lands are retired at 1.0.0, so a carried row's source is checked
# against the land it was measured on, read from this tree. It is reachable because
# tests/fixtures/rfc034/bottom-preview/deps/passive vendors it and CI clones with `fetch-depth: 0`; a shallow
# clone without that fixture cannot resolve it, and every check that needs it fails closed.
PASSIVE_0_2_12_TREE = "1836c232f973555a033d93b5706ad227941ca7a6"
PASSIVE_0_2_12 = ("passive", "0.2.12")
_TREE_BLOBS: dict[tuple[str, str], bytes | None] = {}


def _tree_blob(root: Path, tree: str, name: str) -> bytes | None:
    """NAME (a repository path under lib/passive/) as it is in TREE, or None."""
    rel = name[len("lib/passive/"):] if name.startswith("lib/passive/") else None
    if rel is None:
        return None
    key = (tree, rel)
    if key not in _TREE_BLOBS:
        done = subprocess.run(["git", "-C", str(root), "show", "%s:%s" % (tree, rel)], capture_output=True)
        _TREE_BLOBS[key] = done.stdout if done.returncode == 0 else None
    return _TREE_BLOBS[key]


def _rows(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = data["rows"]
        if data["schema_version"] != SCHEMA_VERSION or not isinstance(rows, list):
            return []
        return [row for row in rows if isinstance(row, dict)]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def _text(row: dict[str, Any], fields: set[str]) -> bool:
    return all(isinstance(row.get(field), str) and row[field] for field in fields)


def _date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _number(value: Any) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        number = Decimal(str(value))
        return number if number.is_finite() else None
    except InvalidOperation:
        return None


def _mapping(row: dict[str, Any]) -> tuple[Decimal, Decimal, int] | None:
    mapping = row.get("mapping")
    if not isinstance(mapping, dict) or set(mapping) != {"dx_mm", "dy_mm", "rotate_deg"}:
        return None
    dx, dy = _number(mapping["dx_mm"]), _number(mapping["dy_mm"])
    rotate = _number(mapping["rotate_deg"])
    if dx is None or dy is None or rotate is None or rotate != rotate.to_integral_value():
        return None
    if not 0 <= rotate < 360:
        return None
    rotate = int(rotate)
    nonzero = dx != 0 or dy != 0 or rotate != 0
    exception = row.get("exception")
    if nonzero != (isinstance(exception, str) and bool(exception.strip())):
        return None
    return dx, dy, rotate


def _inside(root: Path, record: Any) -> Path | None:
    """ROOT / RECORD when RECORD names an existing file inside ROOT."""
    if not isinstance(record, str) or not record:
        return None
    path = PurePosixPath(record)
    if path.is_absolute() or ".." in path.parts:
        return None
    try:
        resolved = (root / path).resolve()
        resolved.relative_to(root.resolve())
        return resolved if resolved.is_file() else None
    except (OSError, ValueError):
        return None


def _zero(row: dict[str, Any]) -> bool:
    mapping = _mapping(row)
    return mapping is not None and mapping == (0, 0, 0)


def _sampled(row: dict[str, Any], rows_by_id: dict[str, dict[str, Any]], root: Path, tree: str | None = None) -> bool:
    """A row inferred under the W3 rule: every check of the group record holds.
    ``w3_sample_ok`` includes that each sample was read by the rule's body method."""
    sampled = row[SAMPLED_FIELD]
    if not isinstance(sampled, dict) or set(sampled) != {"group", "record", "note"}:
        return False
    if not (isinstance(sampled["note"], str) and sampled["note"].strip()):
        return False
    path = _inside(root, sampled["record"])
    if path is None:
        return False
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["schema_version"] != SCHEMA_VERSION or record["rule"] != W3_RULE:
            return False
        groups = [g for g in record["groups"] if g["id"] == sampled["group"]]
        if len(groups) != 1:
            return False
        group = groups[0]
        if (group["status"] != "active" or group["package"] != W3_RULE["package"]
                or group["type"] not in W3_RULE["types"]
                or (group["package"], group["package_version"], group["footprint"])
                != (row["package"], row["package_version"], row["footprint"])):
            return False
        land = group["land"]
        def land_bytes(name: str) -> bytes | None:
            if tree is not None:
                return _tree_blob(root, tree, name)
            found = _inside(root, name)
            return found.read_bytes() if found is not None else None
        if not land or not all(
            (blob := land_bytes(name)) is not None and hashlib.sha256(blob).hexdigest() == digest
            for name, digest in land.items()
        ):
            return False
        members = set(group["members"])
        if len(members) != len(group["members"]) or not isinstance(group["not_drawn"], list):
            return False
        samples = group["samples"]
        sample_pns = {s["pn"] for s in samples}
        if (row["pn"] not in members or row["pn"] in sample_pns
                or (not W3_RULE["infer_zero_stock"] and row["pn"] in group["zero_stock"])
                or (not W3_RULE["infer_not_drawn"] and row["pn"] in group["not_drawn"])):
            return False
        if len(sample_pns) != len(samples) or len(samples) < w3_required(len(members)):
            return False
        # Every judged member of an active group is a sample or not drawn.
        if w3_not_drawn_excess(len(set(group["not_drawn"])),
                               len(sample_pns | set(group["not_drawn"])), len(members)):
            return False
        if not all(w3_bias_supported(sample) for sample in samples) or not w3_views_consistent(samples):
            return False
        for sample in samples:
            target = rows_by_id.get(sample["row"])
            if (sample["pn"] not in members or target is None or target is row
                    or target.get("evidence") is None or target.get("evidence_ref") is not None
                    or target.get(SAMPLED_FIELD) is not None or target["pn"] != sample["pn"]
                    or (target["package"], target["package_version"], target["footprint"])
                    != (row["package"], row["package_version"], row["footprint"])
                    or not _zero(target) or not _evidence(target, rows_by_id, root, tree)
                    or not w3_sample_ok(sample)):
                return False
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
    return _zero(row)


_CARRY_RECORDS: dict[Path, dict[str, dict[str, Any]] | None] = {}


def _carry_outcomes(path: Path) -> dict[str, dict[str, Any]] | None:
    """The carry record's outcomes by source row id, or None when it is not a record of the rule."""
    if path not in _CARRY_RECORDS:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            _CARRY_RECORDS[path] = ({o["row"]: o for o in data["rows"]}
                                    if data.get("rule") == CARRY_RULE else None)
        except (OSError, ValueError, KeyError, TypeError):
            _CARRY_RECORDS[path] = None
    return _CARRY_RECORDS[path]


def _carried(row: dict[str, Any], rows_by_id: dict[str, dict[str, Any]], root: Path) -> bool:
    """A row carried by RFC-035 rule (a): its source row stands on its own evidence, names the same
    package, supplier and part number with the same mapping, and the rule's record lists that source
    row as carried from the source's land onto exactly this row's land."""
    claim = row[CARRIED_FIELD]
    if not isinstance(claim, dict) or set(claim) != {"row", "rule", "record", "note"}:
        return False
    if claim["rule"] != CARRY_RULE or not (isinstance(claim["note"], str) and claim["note"].strip()):
        return False
    source = rows_by_id.get(claim["row"])
    path = _inside(root, claim["record"])
    if source is None or source is row or path is None or source.get(CARRIED_FIELD) is not None:
        return False
    if ((source["package"], source["supplier"], source["pn"]) != (row["package"], row["supplier"], row["pn"])
            or _mapping(source) != _mapping(row)
            or not _evidence(source, rows_by_id, root,
                             PASSIVE_0_2_12_TREE if (source["package"], source["package_version"]) == PASSIVE_0_2_12 else None)):
        return False
    outcome = (_carry_outcomes(path) or {}).get(source["id"])
    return (outcome is not None and outcome.get("outcome") == "carried"
            and outcome.get("old_land") == source["footprint"] and outcome.get("new_land") == row["footprint"])


def _evidence(row: dict[str, Any], rows_by_id: dict[str, dict[str, Any]], root: Path, tree: str | None = None) -> bool:
    evidence, reference = row.get("evidence"), row.get("evidence_ref")
    sampled, carried = row.get(SAMPLED_FIELD), row.get(CARRIED_FIELD)
    if [evidence, reference, sampled, carried].count(None) != 3:
        return False
    if carried is not None:
        return _carried(row, rows_by_id, root)
    if sampled is not None:
        return _sampled(row, rows_by_id, root, tree)
    if evidence is not None:
        if not isinstance(evidence, dict) or set(evidence) - {"note"} != {"method", "date", "record"}:
            return False
        if "note" in evidence and not (
            isinstance(evidence["note"], str) and evidence["note"].strip()
        ):
            return False
        if evidence["method"] not in {"preview", "product_page"} or not _date(evidence["date"]):
            return False
        return _inside(root, evidence["record"]) is not None
    if not isinstance(reference, dict) or set(reference) != {"row", "reason", "note"}:
        return False
    target = rows_by_id.get(reference["row"])
    return (
        target is not None
        and target is not row
        and target.get("evidence") is not None
        and target.get("evidence_ref") is None
        and target.get(SAMPLED_FIELD) is None
        and reference["reason"] in {"same_supplier_footprint", "same_preview_board"}
        and isinstance(reference["note"], str)
        and bool(reference["note"].strip())
        and _evidence(target, rows_by_id, root, tree)
    )


def package_metadata(manifest: Path) -> tuple[str, str] | None:
    try:
        package: dict[str, Any] | None = None
        found = False
        for raw_line in manifest.read_text(encoding="utf-8").splitlines():
            line = raw_line.split("#", 1)[0].strip()
            if line.startswith("["):
                if found:
                    break
                found = line == "[package]"
                package = {} if found else None
            elif package is not None and "=" in line:
                key, value = (part.strip() for part in line.split("=", 1))
                if key in {"name", "version"} and len(value) >= 2 and value[0] == value[-1] == '"':
                    package[key] = value[1:-1]
        if package is None or "name" not in package or "version" not in package:
            return None
        name, version = package.get("name"), package.get("version")
        return (name, version) if name and version else None
    except OSError:
        return None


def package_root(name: str) -> str:
    """The module root of a package name, as ``src/pipeline.rs`` derives it."""
    name = name[1:] if name.startswith("@") else name
    root = "".join(c if (c.isascii() and c.isalnum()) or c == "_" else "_" for c in name)
    return "_" + root if not root or root[0].isdigit() else root


def _number_text(value: Decimal) -> str:
    if value == 0:
        return "0"
    text = format(value.normalize(), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


class Bindings:
    """The validated subset of the two tables, indexed for generator lookup."""

    def __init__(self, root: Path):
        self._root = root
        self._manifests: dict[str, Path] | None = None
        self._by_identity: dict[tuple[str, str], list[str]] = {}
        map_rows = _rows(root / "tools" / "sourcing_data" / "lcsc_map.json")
        map_valid = True
        for row in map_rows:
            valid = (
                set(row) == MAP_FIELDS
                and _text(row, {"mfr", "mpn", "pn"})
                and row["rule"] in {"exact", "alias", "manual"}
                and row["category"] in {"basic", "preferred", "extended"}
                and isinstance(row["snapshot_sha256"], str)
                and SHA256.fullmatch(row["snapshot_sha256"]) is not None
                and _date(row["date"])
            )
            map_valid &= valid
            if valid:
                self._by_identity.setdefault((row["mfr"], row["mpn"]), []).append(row["pn"])
        if not map_valid:
            self._by_identity = {}

        # Carry-forward hops (tools/frame_carry.py): (package, footprint, to_version) ->
        # from_version, each a recorded proof that the land's canonical geometry is
        # byte-equal at both versions. A malformed or forked table carries nothing.
        self._carry: dict[tuple[str, str, str], str] = {}
        carry_valid = True
        for row in _rows(root / "tools" / "sourcing_data" / "frame_carry.json"):
            valid = (
                set(row) == CARRY_FIELDS
                and _text(row, CARRY_FIELDS)
                and SHA256.fullmatch(row["geometry_sha256"]) is not None
                and row["from_version"] != row["to_version"]
                and (row["package"], row["footprint"], row["to_version"]) not in self._carry
            )
            carry_valid &= valid
            if valid:
                self._carry[(row["package"], row["footprint"], row["to_version"])] = row["from_version"]
        if not carry_valid:
            self._carry = {}

        self._frames: dict[tuple[str, str, str, str], dict[str, Any]] = {}
        self._ambiguous: set[tuple[str, str, str, str]] = set()
        frame_rows = _rows(root / "tools" / "sourcing_data" / "jlc_frames.json")
        rows_by_id = {
            row["id"]: row for row in frame_rows if isinstance(row.get("id"), str) and row["id"]
        }
        if len(rows_by_id) != len(frame_rows):
            frame_rows = []
        for row in frame_rows:
            valid = (
                set(row) - {SAMPLED_FIELD, CARRIED_FIELD} == FRAME_FIELDS
                and _text(row, {"id", "package", "package_version", "footprint", "pn"})
                and row["supplier"] == "lcsc"
                and _mapping(row) is not None
                and _evidence(row, rows_by_id, root)
            )
            if not valid:
                continue
            key = (row["package"], row["package_version"], row["footprint"], row["pn"])
            if key in self._frames:
                self._ambiguous.add(key)
            else:
                self._frames[key] = row

    def _package_manifests(self) -> dict[str, Path]:
        """Map each library package's module root to its manifest, as
        ``pipeline::package_root`` spells it (``@espressif/esp32`` is
        ``espressif_esp32``, ``load-switch`` is ``load_switch``)."""
        if self._manifests is None:
            self._manifests = {}
            lib = self._root / "lib"
            for manifest in sorted([*lib.glob("*/cohdl.toml"), *lib.glob("@*/*/cohdl.toml")]):
                metadata = package_metadata(manifest)
                if metadata is not None:
                    self._manifests.setdefault(package_root(metadata[0]), manifest)
        return self._manifests

    def _measured(self, package: str, version: str, footprint: str, pn: str) -> dict[str, Any] | None:
        """The frame row measured at VERSION, or at the version a recorded chain of
        geometry-equal hops carries to VERSION; None when neither exists."""
        seen: set[str] = set()
        while version not in seen:
            seen.add(version)
            key = (package, version, footprint, pn)
            if key in self._ambiguous:
                return None
            if key in self._frames:
                return self._frames[key]
            previous = self._carry.get((package, footprint, version))
            if previous is None:
                return None
            version = previous
        return None

    def chain(self, package: str, version: str, footprint: str) -> list[str]:
        """The versions VERSION's evidence was carried through, newest first."""
        out = [version]
        while (previous := self._carry.get((package, footprint, out[-1]))) is not None and previous not in out:
            out.append(previous)
        return out

    def clause(self, manifest: Path, footprint: str, mfr: str, mpn: str) -> str:
        """Return one complete ``supplier lcsc`` clause, or an empty string.

        A footprint path whose first segment is a library package's module
        root is owned by that package; any other path (bare, or through a
        local module) is owned by ``manifest``'s own package.
        """
        segments = footprint.split("::")
        footprint = segments[-1]
        if not all(segment.isidentifier() for segment in segments):
            return ""
        if len(segments) > 1 and segments[0] in self._package_manifests():
            manifest = self._package_manifests()[segments[0]]
        metadata = package_metadata(manifest)
        if metadata is None:
            return ""
        pns = self._by_identity.get((mfr, mpn), [])
        if len(pns) != 1:
            return ""
        package, version = metadata
        row = self._measured(package, version, footprint, pns[0])
        if row is None:
            return ""
        mapping = _mapping(row)
        if mapping is None:
            return ""
        dx, dy, rotate = mapping
        clause = f'supplier lcsc "{pns[0]}"'
        if dx != 0 or dy != 0:
            clause += f" at ({_number_text(dx)}mm, {_number_text(dy)}mm)"
        if rotate != 0:
            clause += f" rotate {rotate}"
        return clause


def avl_entry(
    bindings: Bindings,
    manifest: Path,
    kind: str,
    mfr: str,
    mpn: str,
    footprint: str,
    effective_footprint: str | None = None,
) -> str:
    """Render one AVL entry exactly as ``cohdl fmt`` lays it out.

    Mirrors ``Formatter::wrapped`` in src/fmt.rs: one line when it fits in 100
    columns, otherwise members packed greedily, each continuation aligned under
    the first member (column 14 for ``primary``, 10 for ``alt``).
    """
    explicit_footprint = effective_footprint is None
    if effective_footprint is None:
        effective_footprint = footprint
    fields = [f'mfr: "{mfr}"', f'mpn: "{mpn}"']
    if explicit_footprint:
        fields.append(f"footprint: {footprint}")
    supplier = bindings.clause(manifest, effective_footprint, mfr, mpn)
    if supplier:
        fields.append(supplier)
    return "\n".join(wrapped(f"{kind} {{ ", fields, " }")) + "\n"


WIDTH = 100
INDENT = "    "


def wrapped(prefix: str, members: list[str], suffix: str) -> list[str]:
    """``Formatter::wrapped`` at indent level 1, returning indented lines."""
    oneline = prefix + ", ".join(members) + suffix
    if len(INDENT) + len(oneline) <= WIDTH or len(members) <= 1:
        return [INDENT + oneline]
    lines: list[str] = []
    line, first = prefix, True
    for index, member in enumerate(members):
        piece = member + ("," if index + 1 < len(members) else suffix)
        if not first and len(INDENT) + len(line) + 1 + len(piece) > WIDTH:
            lines.append(INDENT + line)
            line, first = " " * len(prefix), True
        line += piece if first else " " + piece
        first = False
    lines.append(INDENT + line)
    return lines
