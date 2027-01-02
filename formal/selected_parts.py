"""Bind schema-2 device and part contracts to the selected physical instances."""
from fractions import Fraction
import json
import re


FEATURES = {"selected_specs", "selected_pads", "generic_specs", "part_contracts", "external_part_contracts",
            "supplier_selections", "resistance_paths", "resistance_path_specs"}


def checked_json(data, source):
    """Never let a second object field silently replace a selected part or proof."""
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise SystemExit(f"{source}: duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    def invalid(value):
        raise SystemExit(f"{source}: invalid JSON number {value}")

    try:
        return json.loads(data, object_pairs_hook=unique, parse_constant=invalid)
    except (ValueError, RecursionError) as exc:
        raise SystemExit(f"{source}: invalid JSON: {exc}") from exc


def decimal_value(value):
    """The compiler encodes exact decimal quantities as strings, including zero."""
    if not isinstance(value, str) or not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value):
        raise SystemExit(f"expected a decimal string, got {value!r}")
    return Fraction(value)


def check_declarations(doc, instances):
    """Every exported declaration must have a reachable owner and a known role."""
    owners = {
        "design": {doc["design"]},
        "device": {i["device"] for i in instances.values()},
        "part": {i["part"] for i in instances.values() if i.get("part")},
        "subdesign": {b["definition"] for b in doc["bindings"] if b["kind"] == "subdesign"},
    }
    seen = set()
    for d in doc["declarations"]:
        kind, path = d["kind"], d["path"]
        if kind not in owners or path not in owners[kind]:
            raise SystemExit(f"unbound or unsupported contract declaration {kind} {path}")
        if (kind, path) in seen:
            raise SystemExit(f"duplicate {kind} contract {path}")
        seen.add((kind, path))
        # An attached clause is checked in the device's scope. Its separate
        # owning part and MPN are checked against the selected instance.
        scope = ("device", d["device"]) if kind == "part" else (kind, path)
        for c in d["clauses"]:
            if c["kind"] not in {"requires", "ensures", "quantity", "theorem"}:
                raise SystemExit(f"{path}: unsupported clause kind {c['kind']}")
            if ("decl" in c or "decl_kind" in c) and (c.get("decl_kind"), c.get("decl")) != scope:
                raise SystemExit(f"{path}.{c['name']}: mismatched clause owner")


def check_features(doc, instances):
    """Accept old schema-2 input, but never silently drop a new obligation."""
    if type(doc.get("schema_version")) is not int or doc["schema_version"] != 2:
        raise SystemExit("clauses: contracts.json schema_version 2 required")
    declared = doc.get("required_features", [])
    if (not isinstance(declared, list) or not all(isinstance(f, str) for f in declared)
            or len(set(declared)) != len(declared)):
        raise SystemExit("invalid required_features manifest")
    required = set(declared)
    if unknown := required - FEATURES:
        raise SystemExit(f"unsupported contract features: {sorted(unknown)}")
    if "resistance_path_specs" in required and not {"resistance_paths", "selected_specs"} <= required:
        raise SystemExit("resistance_path_specs needs resistance_paths and selected_specs")
    check_declarations(doc, instances)
    parts = [d for d in doc["declarations"] if d["kind"] == "part"]
    external = any("contract_for" in d for d in parts)
    if external != ("external_part_contracts" in required):
        raise SystemExit("missing or inconsistent external_part_contracts manifest")
    if "required_features" in doc:
        if bool(parts) != ("part_contracts" in required):
            raise SystemExit("inconsistent part_contracts manifest")
        if "selected_specs" not in required or any(
                not isinstance(i.get("specs"), dict) for i in instances.values()):
            raise SystemExit("missing selected_specs table")
    if "generic_specs" not in required and any(
            "parameter" in spec for rec in instances.values() for spec in rec.get("specs", {}).values()):
        raise SystemExit("missing generic_specs manifest")
    suppliers = doc.get("supplier_selections", [])
    if (not isinstance(suppliers, list)
            or ("supplier_selections" in doc) != ("supplier_selections" in required)
            or ("supplier_selections" in required and not suppliers)):
        raise SystemExit("inconsistent supplier_selections manifest")
    used = set()
    for selection in suppliers:
        supplier = selection.get("supplier")
        if not supplier or supplier in used:
            raise SystemExit("missing or duplicate supplier selection")
        used.add(supplier)
        expected = {path for path, rec in instances.items() if rec.get("part")}
        for row in selection["instances"]:
            path = row["path"]
            if path not in expected:
                raise SystemExit(f"{supplier}: ambiguous supplier instance {path}")
            expected.remove(path)
            ref = instances[path]
            if (row["entry"] != "primary" or not ref.get("mpn")
                    or any(ref.get(k) != row.get(k) for k in ("part", "designator", "mpn", "mfr"))):
                raise SystemExit(f"{supplier}: {path} is not the reviewed primary selection "
                                 f"({row['entry']}, {row.get('mpn', 'unselected')})")
        if expected:
            raise SystemExit(f"{supplier}: missing supplier instances {sorted(expected)}")


def check_pads(doc, design, instances):
    """Reconcile selected variant pin tables with physical .net nodes.

    The old docs format can omit directly used foreign devices. Add pin
    tables for contract owners and pin references, including path terminals.
    Leave unrelated historical devices alone for the board/PCB comparison.
    """
    present = "selected_pads" in doc.get("required_features", ())
    if not present:
        if any("pin_pads" in rec for rec in instances.values()):
            raise SystemExit("missing selected_pads manifest")
        return
    nodes = {}
    for net, pads in design.nets.items():
        for ref, pad in pads:
            by_pad = nodes.setdefault(ref, {})
            if pad in by_pad:
                raise SystemExit(f"{ref}.{pad}: pad connected to more than one net")
            by_pad[pad] = net
    covered = {i["path"] for i in doc["instances"]}
    def pin_targets(value):
        if isinstance(value, dict):
            if value.get("kind") == "pin" and "decl" in value:
                yield value["decl"]
            for child in value.values():
                yield from pin_targets(child)
        elif isinstance(value, list):
            for child in value:
                yield from pin_targets(child)

    referenced = set(pin_targets(doc["declarations"]))
    refs = set()
    for path, rec in instances.items():
        ref = rec["designator"]
        refs.add(ref)
        part = design.parts.get(ref)
        if (not part or rec["device"].split("::")[-1] != part["device"]
                or (rec["mpn"] or "") != part["mpn"]):
            raise SystemExit(f"{path}: selected device or MPN disagrees with the netlist")
        table = rec.get("pin_pads")
        if not isinstance(table, dict) or rec["pins"].keys() - table.keys():
            raise SystemExit(f"{path}: missing selected pin table")
        pins, expected = {}, {}
        for pin, pads in table.items():
            if not isinstance(pads, list) or not pads:
                raise SystemExit(f"{path}.{pin}: empty or malformed pad list")
            for pad in pads:
                if not isinstance(pad, str) or not pad or pad in pins:
                    raise SystemExit(f"{path}.{pin}: invalid or ambiguous pad {pad}")
                pins[pad] = pin
                if pin in rec["pins"]:
                    expected[pad] = rec["pins"][pin]
        if expected != nodes.get(ref, {}):
            raise SystemExit(f"{path} ({ref}): selected pin connections disagree with the netlist")
        if path in covered or rec["device"] in referenced:
            if not rec.get("variant") and part["pins"] and pins != part["pins"]:
                raise SystemExit(f"{path}: selected pin table disagrees with the device documentation")
            part["pins"] = pins
    if refs != design.parts.keys():
        raise SystemExit("selected pad inventory differs from the netlist")


def index_bindings(bindings):
    """A source name and a fitted designator must each identify one IR path."""
    nodes, instances, refs = {}, {}, set()
    for binding in bindings:
        node = binding["node"]
        if node in nodes:
            raise SystemExit(f"duplicate contract scope {node}")
        nodes[node] = binding
        for local, rec in binding["instances"].items():
            path = f"{node}::{local}"
            if rec["path"] != path or path in instances:
                raise SystemExit(f"mismatched instance path {path}")
            ref = rec.get("designator")
            if ref:
                if ref in refs:
                    raise SystemExit(f"ambiguous designator {ref}")
                refs.add(ref)
            instances[path] = dict(rec, owner=node)
    return nodes, instances


def fitted_mpn(rec, parts):
    ref = rec["designator"]
    p = parts.get(ref)
    if not p or not p["fitted"]:
        raise SystemExit(f"contract device {ref} is absent or DNP")
    mpn = rec.get("mpn")
    if not mpn or mpn != p["mpn"]:
        raise SystemExit(f"{ref}: missing or mismatched selected MPN")
    return mpn


def device_scopes(doc, instances, parts):
    devices, attachments = {}, {}
    for d in doc["declarations"]:
        if d["kind"] == "device":
            devices[d["path"]] = d
        elif d["kind"] == "part":
            if "contract_for" in d:
                guard = d["contract_for"]
                names = guard.get("clauses", [])
                if (not names or len(names) != len(set(names))
                        or not set(names) <= {c["name"] for c in d["clauses"]}
                        or not guard.get("mpn") or guard["mpn"] != d["mpn"]):
                    raise SystemExit(f"{d['path']}: mismatched external contract MPN or clause list")
            attachments[d["path"]] = d

    # Preserve declaration order for the existing device-only proofs.
    grouped = {path: [] for path in devices}
    seen = set()
    for rec in sorted(doc["instances"], key=lambda r: r["path"]):
        path = rec["path"]
        full = instances.get(path)
        if (not full or path in seen or not rec.get("designator")
                or any(full.get(k) != rec.get(k) for k in ("device", "part", "designator"))):
            raise SystemExit(f"ambiguous or mismatched contract instance {path}")
        seen.add(path)
        ref = full["designator"]
        if ref not in parts or not parts[ref]["fitted"]:
            raise SystemExit(f"contract device {ref} is absent or DNP")
        device = rec["device"]
        base = devices.get(device)
        attachment = attachments.get(rec.get("part"))
        if not (base or attachment):
            raise SystemExit(f"no contract declaration for {path}")
        clauses = list(base["clauses"]) if base else []
        if attachment:
            if attachment["device"] != device or fitted_mpn(full, parts) != attachment["mpn"]:
                raise SystemExit(f"{ref}: wrong device or MPN for {attachment['path']}")
            external = attachment.get("contract_for", {}).get("clauses", ())
            clauses.extend(dict(c, attachment=attachment["path"], external=c["name"] in external)
                           for c in attachment["clauses"])
        decl = dict(kind="device", path=device, clauses=clauses)
        grouped.setdefault(device, []).append(dict(
            kind="device", decl=decl, lean=ref, rec=full,
            node=full["owner"], label=f"{path} ({ref})"))
    for path, rec in instances.items():
        if path not in seen and (rec["device"] in devices or rec.get("part") in attachments):
            raise SystemExit(f"missing contract instance {path}")
    return [sc for group in grouped.values() for sc in group]


def selected_value(rec, parts, field, unit):
    ref = rec["designator"]
    mpn = fitted_mpn(rec, parts)
    spec = rec.get("specs", {}).get(field)
    if not spec or spec["unit"] != unit:
        raise SystemExit(f"{ref}.{field}: missing selected spec or wrong unit, expected {unit}")
    value = decimal_value(spec["value"])
    if unit == "Tolerance" and not 0 <= value < 100:
        raise SystemExit(f"{ref}.{field}: relative tolerance must be in [0%, 100%)")
    return mpn, value


def emit_selected(rows, attachments, design, quote, rat):
    def sym(text):
        return f"(sym! {quote(text)})"

    for i, (ref, mpn) in enumerate(sorted(attachments)):
        yield f"theorem attached_part_{i} : {design}.fittedPart {sym(ref)} {sym(mpn)} = true := by decide +kernel"
    if rows:
        yield "-- Trusted selected specification values from the compiler IR."
        yield "def selectedSpecs : List SelectedSpec := ["
        data = [f"  ⟨{sym(ref)}, {sym(mpn)}, {sym(field)}, {sym(unit)}, {rat(value)}⟩"
                for (ref, field), (mpn, unit, value) in sorted(rows.items())]
        yield ",\n".join(data) + "]"


def selected_meta(rows):
    return {f"{ref}.{field}": dict(mpn=mpn, unit=unit, value=str(value))
            for (ref, field), (mpn, unit, value) in sorted(rows.items())}


def current_report(meta, reviewed):
    """Board policy assigns each logical pin current to its reviewed net."""
    rows = {c["id"]: c for c in meta["clauses"]}
    lines = ["## Pin currents", "",
             "Positive current enters the device. Each current is the sum across the logical pin's pads.",
             "All pads must reach the same reviewed net on the fitted component.",
             "", "| Clause | Pin | Net |", "|---|---|---|"]
    for key, (pin, net) in reviewed.items():
        if rows.get(key, {}).get("current_pins") != {pin: net}:
            raise SystemExit(f"{key}: missing or changed current path for {pin} on {net}")
        lines.append(f"| {key} | {pin} | {net} |")
    return lines


def path_report(meta, checked, reviewed, *, graded=()):
    """Connect each checked physical chain to the part names used in budgets."""
    paths = meta.get("resistance_paths", {})
    if not paths:
        raise SystemExit("missing resistance paths")
    lines = ["## Resistance paths", "",
             "The kernel checks each ordered list of fitted resistors and its nominal sum. "
             "Each segment has exactly one resistor. Intermediate nodes permit no additional fitted loads.",
             "", "| Terminals | Physical nets | Fitted parts | Ω | Selected tolerance checked on path |",
             "|---|---|---|---|---|"]
    seen, grades = set(), set()
    for name, data in sorted(paths.items()):
        if f"Clauses.{meta['ns']}.t.«{name}».eq" not in checked:
            raise SystemExit("missing path audit " + name)
        terminals = name.removeprefix("path(").removesuffix(").resistance")
        refs = " ".join(data["refs"])
        if terminals in reviewed and reviewed[terminals] != refs:
            raise SystemExit(f"{terminals}: wrong fitted path {refs}")
        seen.add(terminals)
        nets = " → ".join(data["nets"])
        tolerance = "—"
        if spec := data.get("tolerance_spec"):
            entry = meta["selected_specs"].get(spec, {})
            key = name.removesuffix(".resistance") + ".tolerance"
            if (spec != refs + ".tolerance" or entry.get("unit") != "Tolerance"
                    or f"Clauses.{meta['ns']}.t.«{key}».eq" not in checked):
                raise SystemExit(f"{terminals}: missing or inconsistent path grade")
            tolerance = f"`{spec}` = {entry['value']}%"
            grades.add(terminals)
        lines.append(f"| `{terminals}` | {nets} | {refs} | {data['ohms']} | {tolerance} |")
    if missing := set(graded) - grades:
        raise SystemExit(f"missing reviewed resistance grades: {sorted(missing)}")
    if missing := reviewed.keys() - seen:
        raise SystemExit(f"missing reviewed resistance paths: {sorted(missing)}")
    return lines


def selection_report(meta, checked, divider):
    prefix = f"Clauses.{meta['ns']}."
    specs = meta["selected_specs"]
    missing = {f"{ref}.tolerance" for ref in divider} - specs.keys()
    if missing:
        raise SystemExit(f"missing divider specifications: {sorted(missing)}")
    lines = ["## Selected parts", "",
             "Specification values are trusted compiler inputs. Lean checks the fitted MPN, "
             "field, unit and lookup result against the exported table. The netlist also supplies "
             "nominal resistance, capacitance and inductance. Tolerances are in percent.",
             "", "| field | fitted MPN | unit | value |", "|---|---|---|---|"]
    for name, spec in sorted(specs.items()):
        if prefix + f"t.«{name}».eq" not in checked:
            raise SystemExit("missing selected specification audit " + name)
        lines.append(f"| `{name}` | `{spec['mpn']}` | {spec['unit']} | {spec['value']} |")
    attached = [c for c in meta["clauses"] if c.get("attachment")]
    if attached:
        lines += ["", "| clause | part | fitted MPN | attachment |", "|---|---|---|---|"]
        for c in attached:
            kind = "contract for" if c["external"] else "part body"
            lines.append(f"| `{c['id']}` | `{c['attachment']}` | `{c['mpn']}` | {kind} |")
        refs = {c["id"].split(".")[0] for c in attached}
        for i in range(len(refs)):
            if prefix + f"attached_part_{i}" not in checked:
                raise SystemExit("missing part attachment audit")
    return lines
