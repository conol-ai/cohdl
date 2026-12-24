#!/usr/bin/env python3
"""Proof-hygiene gates for formal/lean (standard library only).

  gate.py tokens DIR...        fail if a forbidden token appears in Lean *code*
                               (comments and string literals are stripped first)
  gate.py axioms-file OUT FILE.lean...
                               write a Lean file that `#print axioms` every theorem
  gate.py axioms-check LOG     fail unless every theorem depends only on the
                               whitelisted axioms; prints a Markdown table
"""
import os
import re
import sys

FORBIDDEN = ["sorry", "admit", "axiom", "native_decide", "implemented_by", "extern",
             "unsafe", "debug.skipKernelTC", "Lean.ofReduceBool", "opaque"]
WHITELIST = {"propext", "Classical.choice", "Quot.sound"}


def strip_lean(src: str) -> str:
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        if depth == 0 and src.startswith("--", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif src.startswith("/-", i):
            depth += 1
            i += 2
        elif depth and src.startswith("-/", i):
            depth -= 1
            i += 2
        elif depth:
            i += 1
        elif src[i] == '"':
            j = i + 1
            while src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append('""')
            i = j + 1
        else:
            out.append(src[i])
            i += 1
    return "".join(out)


def tokens(dirs):
    bad = []
    paths = []
    for d in dirs:
        if os.path.isfile(d):
            paths.append(d)
            continue
        if not os.path.isdir(d):
            sys.exit(f"token gate: no such file or directory: {d}")
        for root, _, files in os.walk(d):
            if ".lake" in root:
                continue
            paths += [os.path.join(root, f) for f in sorted(files) if f.endswith(".lean")]
    for p in paths:
        code = strip_lean(open(p, encoding="utf-8").read())
        for tok in FORBIDDEN:
            if re.search(r"(?<![\w.])" + re.escape(tok) + r"(?![\w])", code):
                bad.append(f"{p}: forbidden token `{tok}`")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print(f"token gate: OK ({len(paths)} files; no sorry/admit/axiom/native_decide/… in Lean code)")


def theorem_names(path):
    code = strip_lean(open(path, encoding="utf-8").read())
    ns = re.search(r"^namespace\s+(\S+)", code, re.M).group(1)
    return [f"{ns}.{m}" for m in re.findall(r"^theorem\s+(\S+)", code, re.M)]


def axioms_file(out, *files):
    names = [n for t in files for n in theorem_names(t)]
    with open(out, "w") as f:
        for t in files:
            mod = os.path.splitext(os.path.relpath(t, "lean"))[0].replace(os.sep, ".")
            f.write(f"import {mod}\n")
        for n in names:
            f.write(f"#print axioms {n}\n")
    print(f"wrote {out} ({len(names)} theorems)")


def axioms_check(log):
    text = open(log, encoding="utf-8").read()
    rows, bad = [], []
    for m in re.finditer(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text):
        name, ax = m.group(1), m.group(2)
        axs = [a.strip() for a in ax.split(",")] if ax else []
        extra = [a for a in axs if a not in WHITELIST]
        if extra:
            bad.append(f"{name}: {extra}")
        rows.append((name, ", ".join(axs) if axs else "(none)"))
    if not rows or "error" in text:
        print(text)
        sys.exit("axioms gate: no output / errors")
    print("| theorem | axioms |\n|---|---|")
    for n, a in rows:
        print(f"| `{n}` | {a} |")
    if bad:
        print("\nNON-WHITELISTED AXIOMS:\n" + "\n".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tokens":
        tokens(sys.argv[2:])
    elif cmd == "axioms-file":
        axioms_file(sys.argv[2], *sys.argv[3:])
    elif cmd == "axioms-check":
        axioms_check(sys.argv[2])
    else:
        sys.exit(__doc__)
