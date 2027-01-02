"""Source hygiene, optional hand-proof hints and the compiled Lean inventory."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

WHITELIST = {"propext", "Classical.choice", "Quot.sound"}


def proof_input_digest(meta):
    """Bind the compiled ascriptions to the exact, pre-verdict translation."""
    return sha256(json.dumps(meta, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def proof_input_check(text):
    inputs = re.findall(r'^def (ClauseCheck\.[A-Za-z_][A-Za-z_0-9]*\.evidenceInput) : String := "([0-9a-f]{64})"$',
                        text, re.M)
    if len(inputs) != 1:
        sys.exit("axioms gate: missing or ambiguous proof input")
    name, digest = inputs[0]
    return f'example : {name} = "{digest}" := rfl\n'


def strip_lean(src: str) -> str:
    """Preserve token boundaries, line breaks and quoted identifiers."""
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        if not depth and src.startswith("--", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif src.startswith("/-", i):
            out.append(" ")
            depth += 1
            i += 2
        elif depth and src.startswith("-/", i):
            depth -= 1
            i += 2
        elif depth:
            if src[i] == "\n":
                out.append("\n")
            i += 1
        elif src[i] == "«":
            j = src.find("»", i + 1)
            if j < 0:
                sys.exit("token gate: unterminated Lean identifier")
            out.append(src[i:j + 1])
            i = j + 1
        elif src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            if j >= n:
                sys.exit("token gate: unterminated Lean string")
            out.append('""')
            i = j + 1
        else:
            out.append(src[i])
            i += 1
    if depth:
        sys.exit("token gate: unterminated Lean comment")
    return "".join(out)


def hand_proofs(src, prefix):
    """Hints for the pre-build ascriptions only. Lean must resolve every hint."""
    stack, have = [], set()
    for line in strip_lean(src).splitlines():
        line = line.lstrip()
        ns = re.match(r"namespace\s+(\S+)", line)
        if ns:
            stack.append(ns[1])
        elif re.match(r"(?:noncomputable\s+)?section\b", line):
            stack.append("")
        elif re.match(r"end(?:\s|$)", line) and stack:
            stack.pop()
        else:
            m = re.match(r"(?:@\[[^\]]*\]\s*)*(?:theorem|lemma)\s+([^\s:]+)", line)
            if m:
                name = ".".join([ns for ns in stack if ns] + [m[1]])
                if name.startswith(prefix + "."):
                    have.add(name[len(prefix) + 1:])
    return have


def checked_axioms(log, requests):
    """Read the raw Lean output for both the gate and the board reports.

    Identifiers may include apostrophes. Axiom lists may wrap across
    several lines. Keep one table row per theorem and check the full list.
    """
    text = Path(log).read_text(encoding="utf-8")
    raw = re.findall(r"^'(\S+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$",
                     text, re.M)
    if not raw or re.search(r"\berror(?:\(|:)", text):
        sys.exit("axioms gate: no output / errors\n" + text[-2000:])
    expected = re.findall(r"^#print axioms (\S+)$", Path(requests).read_text(encoding="utf-8"), re.M)
    if len(expected) != len(set(expected)) or Counter(expected) != Counter(name for name, _ in raw):
        sys.exit("axioms gate: audit log does not match requested theorems")
    rows = []
    for name, ax in raw:
        names = [a.strip() for a in ax.split(",")] if ax else []
        if extra := sorted(set(names) - WHITELIST):
            sys.exit(f"axioms gate: {name} depends on non-whitelisted axioms {extra}")
        rows.append((name, ", ".join(names) or "(none)"))
    return rows


def axioms_table(rows):
    lines = ["| theorem | axioms |", "|---|---|"]
    lines.extend(f"| `{name}` | {ax} |" for name, ax in rows)
    return "\n".join(lines)


def inventory(root, sources, out, *, clauses_only=False):
    """Audit all theorem declarations, including private and generated helpers.

    Use the elaborated environment. An explicit source location selects which
    public theorems to also show via #print axioms in the human-readable table.
    """
    modules = {}
    proof_input = ""
    for path in sources:
        # Shared libraries live directly in the sibling Lake project's source root.
        rel = path.relative_to(root) if path.is_relative_to(root) else Path(path.name)
        module = ".".join(rel.with_suffix("").parts)
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*", module):
            sys.exit(f"axioms gate: unsupported module path {rel}")
        if module in modules:
            sys.exit(f"axioms gate: ambiguous module {module}")
        source = path.read_bytes()
        modules[module] = sha256(source).hexdigest()
        if module == "ClauseCheck":
            proof_input = proof_input_check(source.decode("utf-8"))
    if not modules:
        sys.exit("axioms gate: empty or ambiguous module list")
    # A failed board build may have old oleans for unrelated theorems.
    # The diagnostic path imports just the new ClauseCheck and audits
    # the project modules Lean actually loaded through that import.
    if clauses_only and "ClauseCheck" not in modules:
        sys.exit("axioms gate: missing ClauseCheck")
    imports = "".join(f"import {name}\n" for name in (["ClauseCheck"] if clauses_only else sorted(modules)))

    def ticks(names):
        return ", ".join("`" + name for name in names)

    code = """import Lean
%s
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let allowed := #[%s]
  let mut total := 0
  for m in [%s] do
    let some idx := env.getModuleIdx? m | %s
    IO.println s!"MODULE {m}"
    for ci in env.header.moduleData[idx.toNat]!.constants do
      if ci.isAxiom then throwError "axiom declaration {ci.name} in {m}"
      if ci.isTheorem then
        for ax in (← collectAxioms ci.name) do
          unless allowed.contains ax do throwError "{ci.name} depends on {ax}"
        total := total + 1
        if !ci.name.isInternal && (← findDeclarationRanges? ci.name).isSome then
          IO.println s!"AUDIT {ci.name}"
  IO.println s!"TOTAL {total}"
  IO.println s!"VERSION {Lean.versionString}"
""" % (imports, ticks(sorted(WHITELIST)), ticks(sorted(modules)),
       "continue" if clauses_only else 'throwError "missing module {m}"')
    out.write_text(code, encoding="utf-8")
    p = subprocess.run(["lake", "env", "lean", str(out.resolve())], cwd=root,
                       capture_output=True, text=True)
    if p.returncode:
        sys.exit("axioms gate: Lean inventory failed\n" + p.stdout + p.stderr)
    names = sorted(line[6:] for line in p.stdout.splitlines() if line.startswith("AUDIT "))
    loaded = re.findall(r"^MODULE (\S+)$", p.stdout, re.M)
    if (len(loaded) != len(set(loaded)) or not set(loaded) <= modules.keys()
            or (clauses_only and "ClauseCheck" not in loaded)
            or (not clauses_only and set(loaded) != modules.keys())):
        sys.exit("axioms gate: incomplete module inventory")
    audited = {name: modules[name] for name in loaded}
    digest = sha256(json.dumps(audited, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    totals = re.findall(r"^TOTAL ([0-9]+)$", p.stdout, re.M)
    versions = re.findall(r"^VERSION (\S+)$", p.stdout, re.M)
    if (len(totals) != 1 or len(versions) != 1 or not names or len(names) > int(totals[0])
            or len(names) != len(set(names)) or any(not re.fullmatch(r"[^\s|`]+", n) for n in names)):
        sys.exit("axioms gate: invalid Lean inventory")
    pin = (root / "lean-toolchain").read_text(encoding="utf-8").strip()
    summary = dict(lean_version=versions[0], lean_toolchain=pin,
                   matches_pin=pin == "leanprover/lean4:v" + versions[0],
                   incremental=os.environ.get("FORMAL_INCREMENTAL") == "1",
                   scope="clauses" if clauses_only else "board",
                   modules=len(audited), lean_sources_sha256=digest,
                   theorem_declarations=int(totals[0]), public_theorems=len(names))
    header = "-- cohdl-audit " + json.dumps(summary, sort_keys=True) + "\n"
    out.write_text(header + imports + proof_input + "".join(f"#print axioms {name}\n" for name in names),
                   encoding="utf-8")
    print(f"checked {totals[0]} theorem declarations in {len(audited)} modules, "
          f"wrote {out} ({len(names)} public theorems with source locations)")
