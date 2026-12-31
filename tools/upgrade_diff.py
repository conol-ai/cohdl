"""Compare the compiler's resolved package projections. No source parsing or I/O."""

import json
from collections import defaultdict


def ordered(rows):
    # Compare multisets. One pin can have a thermal pad, vias and paste islands.
    return sorted(rows, key=lambda row: json.dumps(row, sort_keys=True))


def footprint(body, pads):
    """(area, identifier) -> facts. Preserve correlation between position and overrides."""
    if body["placeholder"]:
        return {("placeholder", ""): True}
    facts = defaultdict(list)
    for placed in body["pads"]:
        pad = pads.get(placed["pad"])
        if pad is None:
            raise ValueError(f"unresolved pad {placed['pad']}")
        if pad.get("shape") == "polygon" and not pad.get("vertices"):
            raise ValueError(f"missing polygon vertices for {placed['pad']}")
        n = placed["number"]
        pose = {"at": [placed["x"], placed["y"]], "rotate": placed.get("rotate", 0)}
        copper = {k: v for k, v in pad.items() if k not in ("drill", "paste", "mask_expansion")}
        facts["copper", n].append({**pose, **copper})
        if "drill" in pad:
            facts["drill", n].append({**pose, "drill": pad["drill"], "plating": pad["plating"]})
        # The default openings follow copper. KiCad's independent paste
        # shapes follow placement but do not inherit the pad size. See
        # src/emit/kicad_mod.rs::pad_plans. Keep exact decimal strings.
        facts["mask", n].append({**pose, **copper, "mask_expansion": pad.get("mask_expansion")})
        if "paste" not in pad and pad["plating"] == "smd":
            facts["paste", n].append({**pose, **copper, "paste": "follow_copper"})
        elif pad.get("paste", "none") != "none":
            facts["paste", n].append({**pose, "layer": pad["layer"], "paste": pad["paste"]})
    for hole in body.get("mount_holes", []):
        facts["mount_hole", hole["number"]].append(hole)
        # A mechanical hole and an electrical pad may use the same number.
        facts["mask", "hole " + hole["number"]].append({**hole, "layer": "both"})
    for key in ("courtyard", "window"):
        if key in body:
            facts[key, ""].append(body[key])
    for number in body.get("plated_elbows", []):
        facts["drill", number].append({"operation": "plated_elbow"})
    if body.get("board_fit"):
        facts["board_fit", ""] = body["board_fit"]
    if body.get("keepouts"):
        facts["keepout", ""] = body["keepouts"]
    return {k: ordered(v) for k, v in facts.items()}


def pins(device):
    return {("pins", f"{block.get('variant', '*')}.{pin['name']}"):
            {**pin, "numbers": sorted(pin["numbers"])}
            for block in device["pins"] for pin in block["pins"]}


def binding(part):
    """A part can switch lands without either land definition changing."""
    primary = part["primary"].get("footprint")
    facts = {("binding", "primary"): {"device": part["device"],
                                      "variant": part.get("variant"), "footprint": primary}}
    # Keep the identity attached to an alternate's override. Ordering and
    # supplier bindings are procurement concerns outside this comparison.
    overrides = []
    for entry in part.get("alts", []):
        target = entry.get("footprint", primary)
        if target != primary:
            fields = {f["name"]: f["value"] for f in entry["fields"]}
            overrides.append({"mfr": fields.get("mfr"), "mpn": fields.get("mpn"), "footprint": target})
    if overrides:
        facts["binding", "alternates"] = ordered(overrides)
    return facts


def declarations(doc, used=None):
    """Key by kind and fully qualified symbol, never by file or short name."""
    if doc["schema_version"] not in (1, 2):
        raise ValueError(f"unsupported cohdl docs schema {doc['schema_version']}")
    pads = {i["fq"]: i["pad"] for i in doc["items"] + doc.get("foreign", []) if i["kind"] == "pad"}
    for item in doc["items"]:
        kind, name = item["kind"], item["fq"]
        if used is not None and (kind != "footprint" or name not in used):
            continue
        if kind == "footprint":
            facts = footprint(item[kind], pads)
        elif kind == "device":
            facts = pins(item[kind])
        elif kind == "part":
            facts = binding(item[kind])
        else:
            continue
        yield (kind, name), facts


ACTIONS = {
    "removed": "Check consumers of the declaration leaving this scope.",
    "added": "Declaration entered this scope. No previous geometry to compare.",
    "placeholder": "Check whether this footprint now has usable geometry.",
    "binding": "Verify the selected part, device variant and land before reusing the layout.",
    "pins": "Trace each logical signal to its numbered pads and check the existing nets.",
    "copper": "Review pad positions, routing and openings following the copper. Regenerate fabrication files.",
    "drill": "Check plated holes, slots and annular rings against the drill file.",
    "mount_hole": "Verify mechanical or acoustic holes, plating and board alignment.",
    "mask": "Check mask openings and webs against the chosen process.",
    "paste": "Check stencil openings and paste coverage with the assembler.",
    "board_fit": "Check the finished board thickness, connector registration and outline.",
    "window": "Recheck the board cutout and the assembly side.",
    "courtyard": "Recheck neighbouring parts and enclosure clearance.",
    "keepout": "Recheck tracks, vias, pads, pours and components on all affected layers.",
    "instance": "Check the fitted component and its footprint for this designator.",
    "nets": "Trace the pad-to-net assignment on the existing board.",
    "placement": "Check the instance location, rotation and board side before reusing routed copper.",
    "model": "Inspect the body and enclosure fit. File hashes alone do not prove a geometry change.",
}


def renumbered_centres(old, new):
    """Only report an unambiguous observation at one exact pad centre, never a proposed pin map."""
    def index(facts):
        centres = defaultdict(set)
        for (area, n), pads in facts.items():
            if area == "copper":
                for pad in pads:
                    centres[pad["layer"], *pad["at"]].add(n)
        return centres

    a, b = index(old), index(new)
    changes = []
    for key in sorted(a.keys() & b.keys()):
        if len(a[key]) == len(b[key]) == 1 and a[key] != b[key]:
            layer, x, y = key
            changes.append({"at": [x, y], "layer": layer,
                            "before": next(iter(a[key])), "after": next(iter(b[key]))})
    return changes


def openings(facts, area):
    return ordered(v for (a, _), values in facts.items() if a == area for v in values)


def compare(before, after):
    """One result per changed symbol, with all differences retained for JSON consumers."""
    results = []
    for key in sorted(before.keys() | after.keys()):
        kind, name = key
        if kind not in ("instance", "model") and (key not in before or key not in after):
            area = "added" if key in after else "removed"
            changes = [{"area": area, "id": "", "before": key in before, "after": key in after}]
        else:
            old, new = before.get(key, {}), after.get(key, {})
            if old == new:
                continue
            changes = [{"area": area, "id": ident, "before": old.get((area, ident)),
                        "after": new.get((area, ident))}
                       for area, ident in sorted(old.keys() | new.keys())
                       if old.get((area, ident)) != new.get((area, ident))]
            # The stencil, mask and drill do not carry electrical numbers.
            # Swapping two pin numbers alone moves no apertures.
            for area in ("mask", "paste", "drill"):
                if any(d["area"] == area for d in changes) and openings(old, area) == openings(new, area):
                    changes = [d for d in changes if d["area"] != area]
        if changes:
            areas = sorted({row["area"] for row in changes})
            results.append({"kind": kind, "name": name, "areas": areas, "changes": changes,
                            "level": "info" if set(areas) <= {"added", "model"} else "review"})
            if "copper" in areas:
                results[-1]["renumbered_centres"] = renumbered_centres(before[key], after[key])
    return results
