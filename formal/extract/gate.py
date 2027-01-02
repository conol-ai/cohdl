#!/usr/bin/env python3
"""Proof-hygiene gates for formal/lean (standard library only).

  gate.py tokens DIR...        fail if a forbidden token appears in Lean *code*
                               (comments and string literals are stripped first)
  gate.py axioms-file OUT LAKE_ROOT [SHARED.lean...]
                               check the compiled modules, then request public theorem details
  gate.py axioms-check LOG REQUESTS  fail unless every requested theorem depends only on the
                               whitelisted axioms; prints a Markdown table
  gate.py clause-diagnostics META REPORT LAKE_ROOT [SHARED.lean...]
                               after board build failure, audit the independent value clauses
"""
from pathlib import Path
import os
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lean_audit import axioms_table, checked_axioms, inventory, strip_lean

FORBIDDEN = ["sorry", "admit", "axiom", "native_decide", "implemented_by", "extern",
             "unsafe", "debug.skipKernelTC", "ofReduceBool", "sorryAx", "opaque"]


def sources(dirs):
    paths = []
    for name in dirs:
        d = Path(name)
        if d.is_file():
            paths.append(d.resolve())
        elif d.is_dir():
            for root, subdirs, files in os.walk(d):
                subdirs[:] = sorted(s for s in subdirs if s != ".lake")
                paths.extend((Path(root) / f).resolve() for f in sorted(files) if f.endswith(".lean"))
        else:
            sys.exit(f"token gate: no such file or directory: {d}")
    if not paths:
        sys.exit("token gate: no Lean sources")
    return paths


def tokens(dirs):
    bad = []
    paths = sources(dirs)
    for p in paths:
        code = strip_lean(p.read_text(encoding="utf-8"))
        for tok in FORBIDDEN:
            if re.search(r"(?<!\w)" + re.escape(tok) + r"(?![\w])", code):
                bad.append(f"{p}: forbidden token `{tok}`")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print(f"token gate: OK ({len(paths)} files; no sorry/admit/axiom/native_decide/… in Lean code)")


def axioms_check(log, requests, *, table=True):
    rows = checked_axioms(log, requests)
    if table:
        print(axioms_table(rows))
    return [name for name, _ in rows]


def clause_diagnostics(metafile, report, dirs):
    """Recover only independently checked evidence. The parent gate still fails."""
    from evidence_report import evidence, publish, record_audit
    from proof_evidence import clause_verdicts
    from selected_parts import checked_json

    root = Path(dirs[0]).resolve()
    meta = checked_json(Path(metafile).read_bytes(), metafile)
    tokens(dirs)
    if subprocess.run(["lake", "build", "ClauseCheck"], cwd=root).returncode:
        sys.exit("no clause diagnostics: value proofs did not build")
    with TemporaryDirectory() as tmp:
        requests, log = Path(tmp) / "Axioms.lean", Path(tmp) / "axioms.log"
        inventory(root, sources(dirs), requests, clauses_only=True)
        with log.open("w", encoding="utf-8") as output:
            result = subprocess.run(["lake", "env", "lean", str(requests)], cwd=root,
                                    stdout=output, stderr=subprocess.STDOUT)
        if result.returncode:
            sys.exit("no clause diagnostics: " + log.read_text(encoding="utf-8")[-2000:])
        names = axioms_check(log, requests, table=False)
        data = {}
        record_audit(data, meta, requests, names, scope="clauses")
    checked = set(names)
    raw, eff = clause_verdicts(meta, checked)
    data.update(evidence(meta, checked, raw, eff, ()))
    publish(report, data)
    path = Path(report).with_name("evidence.json")
    print(f"Board build failed. Value clauses only, no sequence results. See {path}", file=sys.stderr)
    for row in data["clauses"]:
        if row["verdict"] != "refuted" and "local_example" not in row:
            continue
        example = row.get("local_example", row)
        origin = example.get("witness_source", {})
        span = origin.get("span", row["span"])
        prefix = f"{span['file']}:{span['line']}: {row['id']} ({row['verdict']})"
        details = []
        for r in origin.get("readings", []):
            if r["unit"] == "Voltage":
                pins = ", ".join(r["pins"])
                details.append(f"{pins + ' on ' if pins else ''}{r['net']} = {r['value']} V")
            else:
                details.append(f"{r['ref']}.{r['pin']} = {r['value']} A")
        if row.get("blocked"):
            details.append("blocked by " + ", ".join(row["blocked"]))
        print(" ".join([prefix, *details]), file=sys.stderr)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tokens":
        tokens(sys.argv[2:])
    elif cmd == "axioms-file":
        inventory(Path(sys.argv[3]).resolve(), sources(sys.argv[3:]), Path(sys.argv[2]))
    elif cmd == "axioms-check":
        axioms_check(sys.argv[2], sys.argv[3])
    elif cmd == "clause-diagnostics":
        clause_diagnostics(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        sys.exit(__doc__)
