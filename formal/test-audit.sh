#!/usr/bin/env bash
# Exercise the compiled gate independently of the quicker source token lint.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/lib"
cp lean/lean-toolchain "$tmp/lib/"
cat >"$tmp/lib/lakefile.toml" <<'TOML'
name = "audit-fixture"
[[lean_lib]]
name = "Example"
[[lean_lib]]
name = "ClauseCheck"
TOML
cat >"$tmp/lib/Example.lean" <<'LEAN'
namespace Outer
  namespace Inner
    @[simp] theorem prime' : (1 : Nat) + 1 = 2 := rfl
  end Inner
  private theorem hidden : True := by trivial
end Outer
LEAN

printf 'import Example\ndef ClauseCheck.Probe.evidenceInput : String := "%064d"\n' 1 >"$tmp/lib/ClauseCheck.lean"
build() { (cd "$tmp/lib" && lake build ClauseCheck); }
inventory() { python3 -I extract/gate.py axioms-file "$tmp/Axioms.lean" "$tmp/lib"; }
build
inventory
grep -Fxq "#print axioms Outer.Inner.prime'" "$tmp/Axioms.lean"
(cd "$tmp/lib" && lake env lean "$tmp/Axioms.lean") >"$tmp/log"
python3 -I extract/gate.py axioms-check "$tmp/log" "$tmp/Axioms.lean"

# Keep every theorem name unchanged, but pair the source with a different
# proof input after compilation. The imported constant must reject it.
cp "$tmp/lib/ClauseCheck.lean" "$tmp/compiled"
sed 's/01"$/02"/' "$tmp/compiled" >"$tmp/lib/ClauseCheck.lean"
inventory
line=$(grep -n '^example : ClauseCheck.Probe.evidenceInput = ".*02" := rfl' "$tmp/Axioms.lean" | cut -d: -f1)
if (cd "$tmp/lib" && lake env lean "$tmp/Axioms.lean") >"$tmp/errors" 2>&1; then
    echo "accepted stale compiled metadata" >&2
    exit 1
fi
grep -Eq "Axioms.lean:$line:[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors" >&2; exit 1; }
cp "$tmp/compiled" "$tmp/lib/ClauseCheck.lean"
echo "Verified rejection of a stale compiled proof input"

# Neither extra declaration is exported or used by prime'. Both must fail.
cp "$tmp/lib/Example.lean" "$tmp/good"
reject() {
    cp "$tmp/good" "$tmp/lib/Example.lean"
    echo "$1" >>"$tmp/lib/Example.lean"
    build
    if inventory >"$tmp/failed" 2>&1; then
        echo "audit incorrectly accepted $1" >&2
        exit 1
    fi
    grep -Fq "$2" "$tmp/failed" || { cat "$tmp/failed" >&2; exit 1; }
}
reject 'private theorem unfinished : True := by sorry' 'depends on sorryAx'
reject 'private axiom extra : True' 'axiom declaration'
echo "Verified nested and attributed declarations, a private proof hole and a private axiom"
