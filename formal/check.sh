#!/usr/bin/env bash
# formal/check.sh — one-shot: build the pinned compiler, extract, check, gate, report.
#
#   OWT_REPO   OpenWalkieTalkie checkout (read-only; default ~/openwalkietalkie,
#              cloned into formal/tmp/ if absent)
#   COHDL_BIN  a CoHDL 0.9.0 binary (default: built from this repo's v0.9.0 tag
#              in a git worktree under formal/tmp/)
#
# Exit status is non-zero if any step, gate or determinism check fails.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
TMP="$HERE/tmp"
LEAN="$HERE/lean"
GEN="$LEAN/Generated"
mkdir -p "$TMP" "$HERE/results"
export PATH="$HOME/.elan/bin:$HOME/.cargo/bin:$PATH"

step() { printf '\n== %s\n' "$*"; }

# --- inputs ---------------------------------------------------------------
OWT_REPO="${OWT_REPO:-$HOME/openwalkietalkie}"
if [ ! -d "$OWT_REPO/hardware" ]; then
  OWT_REPO="$TMP/openwalkietalkie"
  [ -d "$OWT_REPO" ] || git clone --quiet https://github.com/conol-ai/openwalkietalkie "$OWT_REPO"
fi
REVB_SRC="$OWT_REPO/hardware/rev-b/source/main"
R6="$OWT_REPO/hardware/rev-a/pcb-release-bodyv6.13-20260923-r6"

if [ -z "${COHDL_BIN:-}" ]; then
  step "building CoHDL v0.9.0 (worktree $TMP/cohdl-v0.9.0)"
  if [ ! -d "$TMP/cohdl-v0.9.0" ]; then
    git -C "$REPO" worktree add --detach "$TMP/cohdl-v0.9.0" v0.9.0 >/dev/null
  fi
  (cd "$TMP/cohdl-v0.9.0" && cargo build --release --quiet)
  COHDL_BIN="$TMP/cohdl-v0.9.0/target/release/cohdl"
fi

step "versions"
{
  echo "cohdl (rev B extraction): $("$COHDL_BIN" --version)"
  echo "lean: $(cd "$LEAN" && lean --version)"
  echo "python: $(python3 --version)"
  echo "openwalkietalkie: $(git -C "$OWT_REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
} | tee "$TMP/versions.txt"

# --- extraction, twice, byte-compared --------------------------------------
extract_all() {  # $1 = output dir, $2 = workdir
  local out="$1" work="$2"
  mkdir -p "$out"
  python3 -I "$HERE/extract/extract.py" cohdl --source "$REVB_SRC" --design OpenMicroDialRevB \
    --const revB --out "$out/RevB.lean" --cohdl "$COHDL_BIN" --workdir "$work/revb" \
    --label "rev-b/source/main, cohdl 0.9.0 build"
  python3 -I "$HERE/extract/extract.py" kicad --pcb "$R6/main/main-45deg.kicad_pcb" \
    --bom "$R6/main/assembly/bom.csv" --pins-from "$work/revb/out-docs.json" \
    --design "OpenMicroDial r6 (rev A, released PCB)" --const revA --out "$out/RevA.lean" \
    --label "rev-a r6 main-45deg.kicad_pcb + assembly/bom.csv"
  python3 -I "$HERE/extract/extract.py" kicad --pcb "$OWT_REPO/hardware/rev-b/main/main-revb.kicad_pcb" \
    --bom "$OWT_REPO/hardware/rev-b/main/assembly/bom.csv" --pins-from "$work/revb/out-docs.json" \
    --design "OpenMicroDial rev B (released PCB)" --const revBPcb --out "$out/RevBPcb.lean" \
    --label "rev-b main-revb.kicad_pcb + assembly/bom.csv"
  python3 -I "$HERE/extract/extract.py" firmware --board-rs "$OWT_REPO/src/board.rs" \
    --features hw-a --name fwHwA --out "$out/FwHwA.lean" --label "src/board.rs"
  python3 -I "$HERE/extract/extract.py" firmware --board-rs "$OWT_REPO/src/board.rs" \
    --features hw-a,hw-b --name fwHwB --out "$out/FwHwB.lean" --label "src/board.rs"
}

step "extract (run 1)"
rm -rf "$TMP/gen1" "$TMP/gen2"
extract_all "$TMP/gen1" "$TMP/work1"
step "extract (run 2)"
extract_all "$TMP/gen2" "$TMP/work2"
step "determinism: run 1 vs run 2"
diff -r "$TMP/gen1" "$TMP/gen2"
echo "byte-identical: $(ls "$TMP/gen1" | tr '\n' ' ')"
cp "$TMP/gen1"/*.lean "$GEN/"

# --- Lean -------------------------------------------------------------------
step "gate: forbidden tokens"
python3 -I "$HERE/extract/gate.py" tokens "$LEAN/CohdlVerify" "$LEAN/Generated" "$LEAN/Theorems.lean" \
  "$LEAN/CohdlVerify.lean" "$LEAN/Generated.lean"

step "lake build (kernel-checks every theorem)"
(cd "$LEAN" && lake build 2>&1 | tail -n 3)

step "gate: #print axioms whitelist"
python3 -I "$HERE/extract/gate.py" axioms-file "$TMP/Axioms.lean" "$LEAN/Theorems.lean"
(cd "$LEAN" && lake env lean "$TMP/Axioms.lean") > "$TMP/axioms.log" 2>&1
python3 -I "$HERE/extract/gate.py" axioms-check "$TMP/axioms.log" > "$TMP/axioms.md"
echo "all $(grep -c '^| `' "$TMP/axioms.md") theorems use only propext / Classical.choice / Quot.sound"

step "report"
python3 -I "$HERE/extract/report.py" "$TMP/axioms.log" "$HERE/results/report.md" "$TMP/versions.txt"
echo "OK"
