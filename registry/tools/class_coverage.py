#!/usr/bin/env python3
"""Audit UI class names against tokens.css, system.css, and registry.css.

Scans registry/src/ui/*.{ts,tsx} for literal and composed CSS class names and
verifies every emitted class is either:
  1. selected by a non-empty rule in tokens.css, system.css, or registry.css, or
  2. explicitly registered in DOCUMENTED_HOOKS with a verified consumer in the
     repository (behavior or test hook).

Exit status is 0 when no unexplained unstyled class or empty rule exists, and
1 otherwise.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI_DIR = ROOT / "registry/src/ui"
SHEETS = [
    ROOT / "site/public/css/tokens.css",
    ROOT / "site/public/css/system.css",
    UI_DIR / "registry.css",
]

# Tightly scoped behavior/test hooks that carry no standalone CSS rule of their
# own. Each entry names its exact consumer path (relative to repo root) and the
# literal pattern checked inside that consumer so stale hooks cannot linger.
DOCUMENTED_HOOKS: dict[str, tuple[str, str, str]] = {
    "dim": (
        "test hook",
        "registry/tools/verify.mjs",
        ".dim .fig",
    ),
    "pkg-intro": (
        "behavior hook",
        "registry/src/ui/parts-table.tsx",
        ".pkg-intro",
    ),
    "parts-section": (
        "test hook",
        "registry/tools/verify.mjs",
        ".parts-section",
    ),
}

CLASS_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
CLASS_SEL_RE = re.compile(r"\.(-?[A-Za-z_][A-Za-z0-9_-]*)")


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def parse_css_classes(paths: list[pathlib.Path]) -> tuple[dict[str, set[str]], list[str]]:
    """Return ({class_name: {sheet_relpaths}}, [empty_rule_reports])."""
    by_class: dict[str, set[str]] = {}
    empty_rules: list[str] = []

    def walk(css: str, sheet_label: str) -> None:
        i = 0
        n = len(css)
        while i < n:
            while i < n and css[i].isspace():
                i += 1
            if i >= n:
                break
            start = i
            while i < n and css[i] not in "{;":
                i += 1
            if i >= n:
                break
            if css[i] == ";":
                i += 1
                continue
            header = css[start:i].strip()
            # Find matching closing brace.
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                j += 1
            body = css[i + 1 : j - 1]
            i = j
            if header.startswith("@"):
                if any(header.startswith(at) for at in ("@media", "@supports", "@layer", "@container")):
                    walk(body, sheet_label)
                continue
            if not body.strip():
                empty_rules.append(f"{sheet_label}: empty rule `{header}`")
                continue
            for m in CLASS_SEL_RE.finditer(header):
                by_class.setdefault(m.group(1), set()).add(sheet_label)

    for path in paths:
        rel = str(path.relative_to(ROOT))
        walk(strip_css_comments(path.read_text(encoding="utf-8")), rel)
    return by_class, empty_rules


def strip_ts_comments(text: str) -> str:
    """Replace JS/TS comments with spaces/newlines, preserving line numbers."""
    out: list[str] = []
    i = 0
    n = len(text)
    quote: str | None = None
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            out.append("  ")
            i += 2
            while i < n and not (text[i] == "*" and i + 1 < n and text[i + 1] == "/"):
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            if i < n:
                out.append("  ")
                i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def find_balanced(text: str, open_idx: int, open_ch: str, close_ch: str) -> int:
    depth = 0
    i = open_idx
    n = len(text)
    quote: str | None = None
    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            i += 1
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n - 1


def extract_classes_from_expr(expr: str) -> set[str]:
    """Extract static and composed class tokens from a JSX className={...} expr."""
    found: set[str] = set()

    def add_tokens(s: str) -> None:
        for tok in s.split():
            if CLASS_TOKEN_RE.match(tok):
                found.add(tok)

    def parse_template(tmpl: str) -> list[str]:
        """Expand simple template literals like `foo${c ? ' bar' : ''}`."""
        variants = [""]
        i = 0
        n = len(tmpl)
        while i < n:
            if tmpl[i] == "$" and i + 1 < n and tmpl[i + 1] == "{":
                end = find_balanced(tmpl, i + 1, "{", "}")
                inner = tmpl[i + 2 : end]
                lits = [m.group(2) for m in re.finditer(r"""(["'])([^"']*)\1""", inner)]
                # Only treat short class-like literals inside ${...}; include ""
                # so base prefix stays standalone too.
                choices = [""]
                for lit in lits:
                    # Skip comparison operands like `kind === "model"` or `t === "api"`.
                    if re.search(rf"""[=!]=\s*["']{re.escape(lit)}["']""", inner):
                        continue
                    if lit and all(CLASS_TOKEN_RE.match(t) or t.startswith("--") for t in lit.split()):
                        choices.append(lit)
                next_variants: list[str] = []
                for prefix in variants:
                    for ch in choices:
                        next_variants.append(prefix + ch)
                variants = next_variants[:64]
                i = end + 1
            else:
                j = tmpl.find("${", i)
                chunk = tmpl[i:] if j == -1 else tmpl[i:j]
                variants = [v + chunk for v in variants]
                i = n if j == -1 else j
        return variants

    # Expand template literals inside the expression.
    i = 0
    n = len(expr)
    while i < n:
        if expr[i] == "`":
            j = i + 1
            while j < n:
                if expr[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if expr[j] == "$" and j + 1 < n and expr[j + 1] == "{":
                    j = find_balanced(expr, j + 1, "{", "}") + 1
                    continue
                if expr[j] == "`":
                    break
                j += 1
            for expanded in parse_template(expr[i + 1 : j]):
                add_tokens(expanded)
            i = j + 1
            continue
        if expr[i] in ("'", '"'):
            q = expr[i]
            j = i + 1
            while j < n and expr[j] != q:
                if expr[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                j += 1
            lit = expr[i + 1 : j]
            before = expr[:i].rstrip()
            after = expr[j + 1 :].lstrip()
            is_cmp = before.endswith(("==", "!=", "===", "!==")) or after.startswith(("==", "!=", "===", "!=="))
            if not is_cmp:
                add_tokens(lit)
            i = j + 1
            continue
        i += 1
    return found


def scan_ui_classes(ui_dir: pathlib.Path) -> dict[str, list[str]]:
    """Return {class_name: ['file.tsx:line', ...]} across all UI TS/TSX files."""
    usages: dict[str, list[str]] = {}

    def record(cls: str, loc: str) -> None:
        if not CLASS_TOKEN_RE.match(cls):
            return
        locs = usages.setdefault(cls, [])
        if loc not in locs:
            locs.append(loc)

    for path in sorted(ui_dir.rglob("*")):
        if not path.is_file() or path.suffix not in {".ts", ".tsx"}:
            continue
        rel = str(path.relative_to(ROOT))
        raw = path.read_text(encoding="utf-8")
        text = strip_ts_comments(raw)

        def line_of(idx: int) -> int:
            return text.count("\n", 0, idx) + 1

        # 1. className="a b c"
        for m in re.finditer(r'\bclassName\s*=\s*"([^"]*)"', text):
            loc = f"{rel}:{line_of(m.start())}"
            for tok in m.group(1).split():
                record(tok, loc)

        # 2. className={...}
        for m in re.finditer(r"\bclassName\s*=\s*\{", text):
            end = find_balanced(text, m.end() - 1, "{", "}")
            expr = text[m.end() : end]
            loc = f"{rel}:{line_of(m.start())}"
            for tok in extract_classes_from_expr(expr):
                record(tok, loc)

        # 3. classList.add/remove/toggle/contains("...")
        for m in re.finditer(r'\.classList\.(?:add|remove|toggle|contains)\(\s*["\']([^"\']+)["\']', text):
            loc = f"{rel}:{line_of(m.start())}"
            record(m.group(1), loc)

        # 4. Known helper functions that return or accept class names directly:
        #    - bodyClass / pinClass return strings
        #    - vdim/hdim first arg ("dim--pitch", "dim--rows", "dim--len", "dim--wid")
        #    - PartsTable header tuples ["Label", "c-id"] / "c-src c-alts" / "c-fab"
        for m in re.finditer(r'\b(?:vdim|hdim)\(\s*["\']([^"\']+)["\']', text):
            loc = f"{rel}:{line_of(m.start())}"
            for tok in m.group(1).split():
                record(tok, loc)
        for m in re.finditer(r'\b(?:function|const)\s+(?:bodyClass|pinClass)\b', text):
            loc = f"{rel}:{line_of(m.start())}"
            # Inspect the helper body: either arrow expression to `;`/`\n` or `{ ... }`.
            rest = text[m.end() :]
            brace = re.match(r"[^=\n]*?\{", rest)
            if brace:
                body_end = find_balanced(text, m.end() + brace.end() - 1, "{", "}")
                body = text[m.end() + brace.end() : body_end]
            else:
                arrow = re.match(r"[^\n;]*=>([^\n;]+)", rest)
                if not arrow:
                    continue
                body = arrow.group(1)
            for lit in re.finditer(r'["\']([^"\']+)["\']', body):
                val = lit.group(1)
                if re.search(rf'===\s*["\']{re.escape(val)}["\']', body):
                    continue
                for tok in val.split():
                    record(tok, loc)
        for m in re.finditer(r'\["[^"]+",\s*"(c-[a-z0-9_ -]+)"\]', text):
            loc = f"{rel}:{line_of(m.start())}"
            for tok in m.group(1).split():
                record(tok, loc)

    return usages


def audit() -> tuple[list[str], dict[str, list[str]], dict[str, set[str]]]:
    css_classes, empty_rules = parse_css_classes(SHEETS)
    ui_classes = scan_ui_classes(UI_DIR)
    errors: list[str] = list(empty_rules)

    # Verify documented hooks still have live consumers and aren't already styled.
    for cls, (kind, consumer_rel, needle) in sorted(DOCUMENTED_HOOKS.items()):
        consumer = ROOT / consumer_rel
        if not consumer.is_file() or needle not in consumer.read_text(encoding="utf-8"):
            errors.append(f"stale hook `{cls}` ({kind}): `{needle}` not found in {consumer_rel}")
        if cls not in ui_classes:
            errors.append(f"stale hook `{cls}` ({kind}): no longer emitted by registry/src/ui")
        if cls in css_classes:
            errors.append(f"hook `{cls}` is now styled in {sorted(css_classes[cls])}; remove from DOCUMENTED_HOOKS")

    for cls, locs in sorted(ui_classes.items()):
        if cls in css_classes or cls in DOCUMENTED_HOOKS:
            continue
        errors.append(f"unstyled class `{cls}` at {', '.join(locs)}")

    return errors, ui_classes, css_classes


def main(argv: list[str]) -> int:
    report = "--report" in argv
    errors, ui_classes, css_classes = audit()
    styled = sorted(c for c in ui_classes if c in css_classes)
    hooks = sorted(c for c in ui_classes if c in DOCUMENTED_HOOKS)
    print(f"class_coverage: {len(ui_classes)} UI classes scanned; {len(styled)} styled, {len(hooks)} documented hooks, {len(errors)} errors")
    if report:
        for cls in styled:
            print(f"  STYLED  {cls:<24} -> {', '.join(sorted(css_classes[cls]))}")
        for cls in hooks:
            kind, consumer, _ = DOCUMENTED_HOOKS[cls]
            print(f"  HOOK    {cls:<24} -> {kind} ({consumer})")
    for err in errors:
        print(f"  ERROR   {err}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
