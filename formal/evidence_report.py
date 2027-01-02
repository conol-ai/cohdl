"""Machine-readable companion to the two existing board reports."""
from collections import Counter
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from automatic import Unsupported, violation, witness_values
from lean_audit import proof_input_digest
from proof_evidence import composed_key, prerequisites, sequence_verdict
from selected_parts import checked_json


def clause_row(c, pre, raw, verdict):
    key = c["id"]
    row = {k: c[k] for k in ("id", "kind", "span", "scope", "declaration", "text", "source",
                               "attachment", "external", "mpn", "references", "resistances",
                               "specs", "voltage_pins", "current_pins", "voltage_nets", "blocked", "reason") if c.get(k)}
    row["verdict"] = verdict
    if c["obligation"] == "proof":
        row["guards"] = prerequisites(c, counterexample=True)
        row["refutable"] = c["refutable"]
    row["deps"] = prerequisites(c)
    if c.get("domain"):
        row["domain_checks"] = [pre + c["check"] + "_domain"]
    for i in range(len(c.get("scoped_domains", []))):
        row.setdefault("domain_checks", []).append(pre + c["check"] + f"_domain_{i}")
    if raw in ("proved", "refuted"):
        suffix = "defined" if c["obligation"] == "defined" else raw
        row["local"] = pre + ("auto." if c.get("automatic") else "") + c["check"] + "_" + suffix
    if verdict in ("proved", "trusted", "refuted") and c["obligation"] != "defined":
        row["composed"] = pre + composed_key(c, verdict)
    if raw == "refuted" and c.get("automatic"):
        try:
            witness = violation(c["auto"]["tree"])
        except Unsupported:
            witness = None
        sampled = bool(c["auto"].get("at_sample"))
        if not witness or c["auto"]["observed"] != sampled:
            raise SystemExit(f"{key}: missing automatic refutation specialization")
        origin = c["auto"].get("origin")
        if (not origin or origin["clauses"][:1] != [key]
                or [b["value"] for b in origin["bindings"]] != witness_values(witness[1])):
            raise SystemExit(f"{key}: inconsistent counterexample origin")
        example = dict(witness=witness[1], witness_source=origin)
        if sampled:
            example["sample_proof"] = pre + "auto." + c["check"] + "_at_sample"
        if verdict == "refuted":
            row.update(example)
        elif sampled and row.get("blocked"):
            # This point violates the clause under Flat, but some of Flat's
            # own prerequisites or the local guards were not discharged.
            row["local_example"] = example
    if verdict == "unknown" and not row.get("blocked") and not row.get("reason"):
        row["reason"] = "no admitted proof or counterexample"
    return row


def evidence(meta, checked, raw, eff, designs):
    """Summarize audited evidence independently of the board acceptance policy."""
    pre = f"ClauseCheck.{meta['ns']}."
    if pre + "consistent" not in checked:
        raise SystemExit("missing consistency proof")
    clauses = [clause_row(c, pre, raw[c["id"]], eff[c["id"]]) for c in meta["clauses"]]
    quantities = [clause_row(c, pre, None, None) for c in meta.get("quantities", [])]
    sequences = []
    for seq in meta["sequences"]:
        for design in designs:
            wiring = pre + f"seq_{seq['name']}_wiring_{design}"
            for inv in seq["invariants"]:
                verdict, proof = sequence_verdict(checked, pre, seq, inv, design)
                row = dict(id=inv["lean"], design=design, span=inv["span"], text=inv["text"],
                           under=inv["under"], verdict=verdict)
                if wiring in checked:
                    row["wiring"] = wiring
                if verdict != "unknown":
                    row["proof"] = proof
                sequences.append(row)
    return dict(schema_version=1, contracts_schema_version=2, design=meta["design"],
                audited_theorems=len(checked), consistency=pre + "consistent",
                counts=dict(Counter(eff.values())), clauses=clauses, quantities=quantities,
                sequences=sequences, selected_specs=meta["selected_specs"],
                resistance_paths=meta["resistance_paths"])


def record_audit(data, meta, requests, checked, *, scope="board"):
    """Bind the report to this run's requests, compiled inventory and inputs."""
    text = Path(requests).read_text(encoding="utf-8")
    wanted = re.findall(r"^#print axioms (\S+)$", text, re.M)
    header = re.findall(r"^-- cohdl-audit (.+)$", text, re.M)
    if len(header) != 1 or not wanted or len(wanted) != len(set(wanted)) or Counter(wanted) != Counter(checked):
        raise SystemExit("incomplete axioms inventory")
    audit = checked_json(header[0], requests)
    if scope not in ("board", "clauses") or audit.get("scope") != scope:
        raise SystemExit(f"wrong audit scope, expected {scope}")
    if audit["public_theorems"] != len(wanted) or audit["theorem_declarations"] < len(wanted):
        raise SystemExit("inconsistent theorem counts")
    request = re.findall(r'^example : ClauseCheck\.(\w+)\.evidenceInput = "([0-9a-f]{64})" := rfl$', text, re.M)
    digest = proof_input_digest(meta)
    if request != [(meta["ns"], digest)]:
        raise SystemExit("proof input differs from the compiled ClauseCheck metadata")
    audit["proof_input_sha256"] = digest
    audit["contracts_sha256"] = meta["contracts_sha256"]
    data["audit"] = audit
    mode = "incremental" if audit["incremental"] else "clean"
    pin = "matches" if audit["matches_pin"] else "differs from"
    return [
        f"Lean {audit['lean_version']} {pin} the project pin `{audit['lean_toolchain']}`. "
        f"The {mode} Lake build covered {audit['modules']} modules and "
        f"{audit['theorem_declarations']} theorem declarations, including private and generated proofs.",
        "",
        f"Contracts SHA-256 `{audit['contracts_sha256']}`",
        "",
        f"Proof input SHA-256 `{audit['proof_input_sha256']}`",
        "",
        f"Lean source inventory SHA-256 `{audit['lean_sources_sha256']}`",
    ]


def publish(report, data, *, passed=False):
    """Replace the evidence as a unit. Only the board policy can mark a run green."""
    if passed and data.get("audit", {}).get("scope") != "board":
        raise SystemExit("only a full board audit can pass the board gate")
    path = Path(report).with_name("evidence.json")
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as out:
        json.dump(dict(data, board_gate_passed=passed), out, ensure_ascii=False, sort_keys=True, indent=2)
        out.write("\n")
    Path(out.name).replace(path)
