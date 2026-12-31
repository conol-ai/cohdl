"""Generated 3D bodies from makers' outline drawings (RFC-035 rung 4).

Usage: python3 -I tools/gen_connector_models.py [--check] [--cohdl target/debug/cohdl]

Each land in connector_drawings.json or chip_drawn.json lists solids in
the land's frame, derived from a vendored or hash-recorded drawing. For
USB-C the ledger gives the tails and a parametric shell and tongue.
Headers, flex connectors and card sockets use the same land frame. Check
pad numbers and centres against the ledger's reference coordinates. These
may be PCB land centres or part terminals, as explained in the derivation.
This comparison does not prove a match in pad size or shape. The guard then
measures the result against the drawing's own L x W x H (and its tolerance,
where the drawing prints one). Writes each package's models/<land>.step,
.step.md and .step.heights.json, the corresponding evidence in docs/
and the `model` clauses.
"""
import argparse
from datetime import date
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_models  # noqa: E402
import formed_packages  # noqa: E402
import gen_models  # noqa: E402
import mating_faces  # noqa: E402
import surface_packages  # noqa: E402
import usb_c_model  # noqa: E402

DATA = ROOT / "tools/model_data/connector_drawings.json"
PKG = ROOT / "lib/connectors"
EVIDENCE = PKG / "docs/connector-drawings.evidence.md"
# Bodies drawn the same way for other packages: each row names its package; the
# evidence record is that package's docs/drawn-outline.evidence.md.
DRAWN = ROOT / "tools/model_data/chip_drawn.json"


def check_pads(land, row, footprint):
    """Compare pad numbers and centres with the row's references at 0.001 mm resolution.

    A row may state `pad_tol` (mm) with a `pad_tol_why`: a land whose pads are deliberately
    extended past the package's terminals then matches within that distance, and the
    record says so. Without it the match is exact."""
    tol = row.get("pad_tol")
    if "pad_tol" in row:
        reason = row.get("pad_tol_why")
        if (type(tol) not in (int, float) or not math.isfinite(tol) or tol <= 0
                or not isinstance(reason, str) or not reason.strip()):
            raise SystemExit("%s: pad_tol requires a finite positive tolerance and a reason" % land)
        have = sorted((str(p["number"]), float(p["x"]), float(p["y"])) for p in footprint["pads"])
        want = sorted((str(n), x, y) for n, x, y in row["pads"])
        if len(have) != len(want) or any(a[0] != b[0] or abs(a[1] - b[1]) > tol + 1e-9 or abs(a[2] - b[2]) > tol + 1e-9
                                         for a, b in zip(have, want)):
            raise SystemExit("%s: the land's pads %s are not within %s mm of the drawing's pins %s" % (land, have, tol, want))
        return
    have = Counter((str(p["number"]), round(float(p["x"]), 3), round(float(p["y"]), 3)) for p in footprint["pads"])
    want = Counter((str(n), round(x, 3), round(y, 3)) for n, x, y in row["pads"])
    if have != want:
        raise SystemExit("%s: the land's pads %s are not the drawing's pins %s" % (land, sorted(have), sorted(want)))


def heights(land, row, entries):
    """Known heights apply only to the manufacturer's explicitly listed variants."""
    evidence = row.get("height_evidence")
    if row.get("panel_axis_mm") is not None:
        if evidence is not None:
            raise ValueError(f"{land}: the panel installation does not specify an MPN maximum")
        return [[*e, None, "height depends on the panel installation"] for e in entries]
    if evidence is None:
        return [[*e, None, "per-part height not extracted; the body is the drawing's"] for e in entries]
    limit = evidence["maximum"]
    if (type(limit) not in (int, float) or not math.isfinite(limit) or limit < row["body"][2]
            or not row["axes"][2].endswith(".." + (f"{limit:g}"))
            or not isinstance(evidence["source"], str) or not evidence["source"].strip()):
        raise ValueError(f"{land}: height needs a drawing maximum and source")
    expected = {(evidence["mfr"], mpn) for mpn in evidence["mpns"]}
    if not expected or {(mfr, mpn) for _, _, mfr, mpn in entries} != expected:
        raise ValueError(f"{land}: changed part list, review height evidence")
    return [[*e, limit, evidence["source"]] for e in entries]


def cad_measurement(row):
    """Cite the exact manufacturer file supplying dimensions. No CAD is copied."""
    if "measured_cad" not in row:
        return None
    source = row["measured_cad"]
    if (not isinstance(source, dict) or set(source) != {"url", "sha256", "retrieved"}
            or not all(isinstance(v, str) for v in source.values())
            or not re.fullmatch(r"https://[^<>\s]+", source["url"])
            or not re.fullmatch(r"[0-9a-f]{64}", source["sha256"])
            or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"])):
        raise ValueError("measured_cad requires an HTTPS URL, SHA-256 and retrieval date")
    date.fromisoformat(source["retrieved"])
    return "- CAD measurement: <{url}>, retrieved {retrieved}, SHA-256 `{sha256}`.".format(**source)


def record(land, row, doc, body_spec, data, n_rows, fq, evidence_name, source, previous=None):
    sha = hashlib.sha256(data).hexdigest()
    L, W, H = row["body"]
    check = ("- Checks: the land's pad numbers and centres match the reference coordinates "
             "in `tools/model_data/%s` at 0.001 mm resolution." % source)
    if row.get("pad_tol"):
        check = ("- Checks: the land's pads are within %s mm of the drawing's pin positions recorded in "
                 "`tools/model_data/%s`: %s." % (row["pad_tol"], source, row["pad_tol_why"]))
    elif previous:
        check = previous["checks"]
    measurement = cad_measurement(row)
    attribution = "from %s's own drawing." % doc["manufacturer"]
    licence = "- Generated by this package; MIT like the package's other MIT-licensed files. Nothing of a third party's model is used."
    if measurement:
        attribution = "from %s's drawing and dimensions measured from the manufacturer's model." % doc["manufacturer"]
        licence = "- MIT. Original primitives generated from measurements. No third-party model geometry is included."
    panel = row.get("panel_axis_mm")
    label = "Datasheet"
    if panel is not None:
        if (type(panel) not in (float, int) or not math.isfinite(panel)
                or W <= 0 or panel < W / 2 or abs(H - panel - W / 2) > check_models.EPS
                or any(k in row for k in ("height_evidence", "case_max", "edge_mount", "reverse_depth"))
                or row["axes"] != ["NOM %g" % v for v in row["body"]]):
            raise ValueError(f"{land}: invalid installed panel dimensions")
        label = "Installed"
        attribution = f"from {doc['manufacturer']}'s drawing and the named panel installation."
    lines = [
        "# %s.step — provenance" % land, "",
        "The 3D body bound to `%s` by its `model \"models/%s.step\"` clause." % (fq, land),
        "The bullets marked (checked) are read by `tools/check_models.py`; change them only with the file.", "",
        "## Source", "",
        "- Kind: generated by `tools/gen_connector_models.py` with `tools/gen_models.py` (%s) %s" % (gen_models.version(body_spec), attribution),
        ("- Drawing: %s, page %d, the copy vendored as `%s` (SHA-256 `%s`), read from the rendered page. Evidence `../docs/%s`." % (doc["revision"], row["page"], doc["vendored"], doc["sha256"], evidence_name)
         if doc.get("vendored") else
         "- Drawing: %s, page %d; <%s>; served SHA-256 `%s`; read and hashed, not vendored (fetch it and verify the SHA-256), read from the rendered page. Evidence `../docs/%s`." % (doc["revision"], row["page"], doc["url"], doc["sha256"], evidence_name)),
        check,
        *([measurement] if measurement else []),
        "- Manufacturer model: none redistributable (`docs/design/rfc-035-licences.md`).",
        "- sha256: %s" % sha,
        gen_models.spec_line(body_spec), "",
        "## Derivation", "",
    ] + ["- %s%s." % (d[0].upper(), d[1:].rstrip(".")) for d in row["derivation"]] + [
        "- Tolerance: %s" % doc["tolerance"], "",
        "## Licence", "",
        licence, "",
        "## Fit to the land (checked)", "",
        "- Body: %s." % row["text"],
        f"- {label} body (L x W x H): %g x %g x %g mm" % (L, W, H),
        *([f"- Panel installation: axis {panel:g} mm above PCB, diameter {W:g} mm."] if panel is not None else []),
    ]
    if row.get("edge_mount"):
        lines.append("- Mounting: board edge, cleared by board_fit outside")
    if "reverse_depth" in row:
        lines.append("- Mounting: reverse, through the land's window. Nominal projection below the lead plane: {:g} mm.".format(row["reverse_depth"]))
    # Every axis says what kind of statement the drawing makes about it: a toleranced
    # range (min..max), a reference dimension (REF n) or a bare nominal (NOM n).
    lines.append(f"- {label} range (L x W x H): %s mm" % " x ".join(row["axes"]))
    if row["axes"][2].startswith(".."):
        lines.append("- Height: %s." % check_models.MAX_ENVELOPE)
    refs = [a for a, v in zip("LWH", row["axes"]) if v.startswith("REF ")]
    if refs:
        lines.append("- Reference dimensions (%s): %s. The body is our construction, sized exactly at the reference value; "
                     "the drawing is the best available statement of the part, not a validated range."
                     % (", ".join(refs), check_models.REFERENCE))
    noms = [a for a, v in zip("LWH", row["axes"]) if v.startswith("NOM ")]
    if panel is not None:
        lines.append("- Installed nominals: check this assembly within 0.02 mm on each axis. "
                     "Confirm the panel position, terminal reach and clearances on the actual board.")
    elif noms:
        lines.append("- Bare nominals (%s): the drawing prints no tolerance, so the body must be within 0.02 mm of each." % ", ".join(noms))
    if "height_evidence" in row:
        limit = row["height_evidence"]["maximum"]
        if not row["axes"][2].startswith(".."):
            lines.append(f"- Height: {check_models.TOP_OF_RANGE}.")
        lines += [
            "- Deviation from nominal (L, W, H): +0.000, +0.000, %+.3f mm" % (limit - H),
            f"- Max part height on the land: {limit:g} mm",
            f"- Body represents parts up to: {limit:g} mm",
            f"- Entries without height evidence: 0 of {n_rows}",
            f"- Height evidence: `{land}.step.heights.json`, each MPN checked against the drawing.", ""]
    else:
        # A family table can define the case without validating an order code.
        # Leave the per-part heights unknown, even at a stated case maximum.
        limit = row.get("case_max", H)
        if "case_max" in row:
            if not math.isfinite(limit) or limit < H or not row["axes"][2].endswith(f"..{limit:g}"):
                raise ValueError(f"{land}: check the upper end of the case range")
            lines.append(f"- Height: {check_models.TOP_OF_RANGE}.")
        lines += [
            "- Deviation from nominal (L, W, H): +0.000, +0.000, %+.3f mm" % (limit - H),
            "- Max part height on the land: unknown",
            f"- Body represents parts up to: {limit:g} mm",
            f"- Entries without height evidence: {n_rows} of {n_rows}",
            f"- Height evidence: `{land}.step.heights.json`, one row per part entry; per-part heights are not extracted, so every row is unknown and counted.", ""]
    lines += ["## Review", "", "- Reviewed: TO BE FILLED.", ""]
    return "\n".join(lines)


def evidence(data, title="Connector drawings", source="connector_drawings.json", noun="connector bodies"):
    out = ["# %s — evidence record" % title, "",
           "Source of the generated %s in `../models/` named below (RFC-035 library sweep), from `tools/model_data/%s`. " % (noun, source)
           + data["_provenance"]["rule"], "", "## Documents", ""]
    for _, d in sorted(data["documents"].items()):
        out.append("- %s: %s; %s, SHA-256 `%s`. %s" % (d["manufacturer"], d["revision"],
                   ("vendored as `%s`" % d["vendored"]) if d.get("vendored") else ("<%s>, read and hashed, not vendored" % d["url"]), d["sha256"], d["tolerance"]))
    out += ["", "## Lands", ""]
    for land, r in sorted(data["lands"].items()):
        out.append("- `%s` (%s p. %d): L x W x H %s mm%s. %s" % (
            land, data["documents"][r["doc"]]["revision"].split(";")[0], r["page"], r["body"],
            " (%s)" % " x ".join(r["axes"]), " ".join(d.rstrip(".") + "." for d in r["derivation"])))
    return "\n".join(out) + "\n"


def build(pkg, data, lands, args, outputs, evidence_name, source):
    doc = check_models.docs(pkg, args.cohdl)
    # Regenerate the original text only for explicitly frozen releases.
    # A version bump picks up the correct ledger automatically.
    previous = data["_provenance"].get("previous_format")
    if previous and previous["versions"].get(doc["package"]["name"]) != doc["package"]["version"]:
        previous = None
    for land, row in sorted(lands.items()):
        item = next(i for i in doc["items"] if i.get("kind") == "footprint" and i["name"] == land)
        check_pads(land, row, item["footprint"])
        source_doc = data["documents"][row["doc"]]
        if ("height_evidence" in row and "vendored" in source_doc
                and hashlib.sha256((ROOT / source_doc["vendored"]).read_bytes()).hexdigest() != source_doc["sha256"]):
            raise ValueError(f"{land}: source drawing changed")
        if "reference_pdf" in row:
            path, digest = row["reference_pdf"]
            if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"{land}: supplementary reference drawing changed")
        if "formed" in row or "surface" in row:
            items = doc["items"] + [i for i in doc.get("foreign", []) if isinstance(i, dict)]
            pads = {i["fq"]: i["pad"] for i in items if i.get("kind") == "pad"}
            profile = formed_packages if "formed" in row else surface_packages
            solids = profile.body(land, row, item["footprint"], pads)
            body_spec = {"name": land, "solids": solids}
        elif "interface" in row:
            body_spec = {"name": land, "solids": mating_faces.body(row), "share_planes": True}
        else:
            solids = usb_c_model.body(row) if "usb_c" in row else row["solids"]
            body_spec = {"name": land, "solids": solids}
        blob = gen_models.generate(body_spec)
        entries = check_models.all_entries(pkg, item["fq"], args.cohdl, own_doc=doc)
        rows = sorted(heights(land, row, entries),
                      key=lambda r: (r[0], r[1] != "primary", r[3] or ""))
        base = pkg / "models" / (land + ".step")
        outputs[base] = blob
        outputs[base.with_name(base.name + ".md")] = record(land, row, data["documents"][row["doc"]], body_spec, blob, len(rows),
                                                            item["fq"],
                                                            evidence_name, source, previous).encode()
        head = json.dumps({"land": land})[:-1]
        outputs[base.with_name(base.name + ".heights.json")] = (head + ', "rows": [\n' + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows) + ("\n" if rows else "") + "]}\n").encode()
        src = next(p for p in sorted((pkg / "src").rglob("*.cohdl"))
                   if re.search(r"^(pub\s+)?footprint\s+%s\s*\{" % re.escape(land), p.read_text(encoding="utf-8"), re.M))
        text = outputs.get(src, src.read_bytes()).decode()
        m = re.search(r"^(pub\s+)?footprint\s+%s\s*\{.*?^\}" % re.escape(land), text, re.M | re.S)
        line = '    model "models/%s.step"' % land
        if line not in m.group(0):
            text = text[:m.start()] + m.group(0)[:-1].rstrip("\n") + "\n" + line + "\n}" + text[m.end():]
        outputs[src] = text.encode()
        print("%-24s %7d bytes, %d entries" % (land, len(blob), len(rows)))
    return previous or data["_provenance"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--cohdl", default=str(ROOT / "target/debug/cohdl"))
    args = ap.parse_args()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    outputs = {}
    build(PKG, data, data["lands"], args, outputs, EVIDENCE.name, DATA.name)
    outputs[EVIDENCE] = evidence(data).encode()
    if DRAWN.is_file():
        drawn = json.loads(DRAWN.read_text(encoding="utf-8"))
        groups = {}
        for land, row in drawn["lands"].items():
            groups.setdefault(row["package"], {})[land] = row
        for package, lands in sorted(groups.items()):
            pkg = ROOT / "lib" / package
            provenance = build(pkg, drawn, lands, args, outputs, "drawn-outline.evidence.md", DRAWN.name)
            used = {r["doc"] for r in lands.values()}
            outputs[pkg / "docs/drawn-outline.evidence.md"] = evidence(dict(drawn, _provenance=provenance, lands=lands, documents={k: v for k, v in drawn["documents"].items() if k in used}),
                                                                       "Package drawings", DRAWN.name, "bodies").encode()
    outputs = check_models.stamp_reviews(outputs)  # each record names its review batch
    stale = [p for p, b in outputs.items() if not p.is_file() or p.read_bytes() != b]
    if args.check:
        if stale:
            sys.exit("generated drawn bodies are stale:\n  " + "\n  ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(outputs[p])
    print("%s (%d files differ)" % ("checked" if args.check else "wrote", len(stale)))


if __name__ == "__main__":
    main()
