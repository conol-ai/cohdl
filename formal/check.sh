#!/usr/bin/env bash
# formal/check.sh — one-shot: build the pinned compiler and this repo's compiler,
# extract, translate the source clauses, check, gate, report.
#
#   OWT_REPO   OpenWalkieTalkie checkout (read-only; default ~/openwalkietalkie,
#              cloned into formal/tmp/ if absent)
#   COHDL_BIN  a CoHDL 0.9.0 binary (default: built from this repo's v0.9.0 tag
#              in a git worktree under formal/tmp/)
#   FORMAL_INCREMENTAL=1  reuse formal/lean/.lake (default: clean build, so the
#              timing and the "every theorem kernel-checked" claim cover a cold run)
#   COHDL_NEW  a compiler with contract clauses (default: this repo, cargo build
#              --release); it builds the clause-carrying copy formal/poc/rev-b
#
# Exit status is non-zero if any step, gate or determinism check fails.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
TMP="$HERE/tmp"
LEAN="$HERE/lean"
GEN="$LEAN/Generated"
mkdir -p "$TMP" "$HERE/results" "$GEN"
rm -f "$HERE/results/evidence.json"
export PATH="$HOME/.elan/bin:$HOME/.cargo/bin:$PATH"

step() { printf '\n== %s\n' "$*"; }
T0=$SECONDS
TIMINGS="$TMP/timings.txt"
: > "$TIMINGS"
lap() { local now=$SECONDS; printf '%-44s %4ds\n' "$1" $((now - LAP)) >> "$TIMINGS"; LAP=$now; }
LAP=$SECONDS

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

if [ -z "${COHDL_NEW:-}" ]; then
  step "building this repo's compiler (clause front end)"
  (cd "$REPO" && cargo build --release --quiet)
  COHDL_NEW="$REPO/target/release/cohdl"
fi
REVB_COPY="$HERE/poc/rev-b"
lap "build compilers"

step "versions"
{
  echo "cohdl (rev B extraction): $("$COHDL_BIN" --version)"
  echo "cohdl (clauses, formal/poc/rev-b): $("$COHDL_NEW" --version)"
  echo "formal worktree: $(git -C "$REPO" describe --always --dirty --abbrev=8)"
  echo "lean: $(cd "$LEAN" && lean --version)"
  echo "lean-toolchain pin: $(cat "$LEAN/lean-toolchain")"
  echo "FORMAL_INCREMENTAL=${FORMAL_INCREMENTAL:-0} (1 reuses previously checked Lake artifacts)"
  echo "python: $(python3 --version)"
  echo "openwalkietalkie: $(git -C "$OWT_REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
} | tee "$TMP/versions.txt"

# --- extraction, twice, byte-compared --------------------------------------
extract_all() {  # $1 = output dir, $2 = workdir
  local out="$1" work="$2"
  mkdir -p "$out"
  # Only the runner owns these scratch copies. The standalone extractor
  # refuses to replace arbitrary user-provided working directories.
  rm -rf "$work/revb" "$work/revbcopy"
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
  # The clause-carrying copy, built by this repo's compiler; its design must be
  # the original's (checked below), its contracts.json feeds the clause backend.
  python3 -I "$HERE/extract/extract.py" cohdl --source "$REVB_COPY" --design OpenMicroDialRevB \
    --const revB --out "$work/RevBCopy.lean" --cohdl "$COHDL_NEW" --workdir "$work/revbcopy" \
    --label "formal/poc/rev-b"
  python3 -I "$HERE/extract/extract.py" clauses \
    --contracts "$work/revbcopy/out/openmicrodial-rev-b-contracts.json" --workdir "$work/revbcopy" \
    --design OpenMicroDialRevB --const revB --ns RevB --out "$out/ClausesRevB.lean" \
    --meta "$out/clauses-revb.json" --label "formal/poc/rev-b (cohdl clauses → contracts.json)"
}

step "extract (run 1)"
rm -rf "$TMP/gen1" "$TMP/gen2"
extract_all "$TMP/gen1" "$TMP/work1"
step "extract (run 2)"
extract_all "$TMP/gen2" "$TMP/work2"
step "determinism: run 1 vs run 2"
diff -r "$TMP/gen1" "$TMP/gen2"
echo "byte-identical: $(ls "$TMP/gen1" | tr '\n' ' ')"
lap "extract x2 + clause translation"

step "gate: the clause copy is the same design as rev-b/source/main"
diff <(grep -v -e '^-- source' -e 'source :=' "$TMP/work1/RevBCopy.lean") \
     <(grep -v -e '^-- source' -e 'source :=' "$TMP/gen1/RevB.lean")
echo "formal/poc/rev-b (new compiler) and rev-b/source/main (0.9.0) extract to the same Design"
cp "$TMP/gen1"/*.lean "$GEN/"
cp "$TMP/gen1/clauses-revb.json" "$TMP/clauses-revb.json"
python3 -I "$HERE/extract/extract.py" checks --meta "$TMP/clauses-revb.json" \
  --sequence-proofs "$LEAN/SequenceProofs.lean" "$LEAN/SequenceCheck.lean" \
  --proofs "$LEAN/ClauseProofs.lean" --designs revB,revBPcb,revA --out "$LEAN/ClauseCheck.lean"

# --- Lean -------------------------------------------------------------------
step "gate: forbidden tokens"
python3 -I "$HERE/extract/gate.py" tokens "$LEAN"

step "lake build (kernel-checks every theorem)"
[ "${FORMAL_INCREMENTAL:-0}" = 1 ] || rm -rf "$LEAN/.lake/build"
# Keep the large round-1 netlist reductions and sequence certificates out
# of memory at the same time. The default build reuses the checked target.
(cd "$LEAN" && lake build Theorems && lake build) > "$TMP/build.log" 2>&1 || {
  cat "$TMP/build.log" >&2
  echo "Full build failed. Checking value clauses separately." >&2
  python3 -I "$HERE/extract/gate.py" clause-diagnostics "$TMP/clauses-revb.json" \
    "$HERE/results/report.md" "$LEAN" >&2
  exit 1
}
tail -n 5 "$TMP/build.log"
lap "lake build (kernel checks)"

step "gate: #print axioms whitelist"
python3 -I "$HERE/extract/gate.py" axioms-file "$TMP/Axioms.lean" "$LEAN"
(cd "$LEAN" && lake env lean "$TMP/Axioms.lean") > "$TMP/axioms.log" 2>&1 || {
  cat "$TMP/axioms.log" >&2
  exit 1
}
python3 -I "$HERE/extract/gate.py" axioms-check "$TMP/axioms.log" "$TMP/Axioms.lean" > "$TMP/axioms.md" || {
  tail -n 15 "$TMP/axioms.md" >&2
  exit 1
}
echo "all $(grep -c '^| `' "$TMP/axioms.md") theorems use only propext / Classical.choice / Quot.sound"

lap "axioms gate"
printf '%-44s %4ds\n' "total (this run)" $((SECONDS - T0)) >> "$TIMINGS"

step "report"
python3 -I "$HERE/extract/report.py" "$TMP/axioms.log" "$HERE/results/report.md" "$TMP/versions.txt" \
  "$TMP/clauses-revb.json" "$TIMINGS" "$TMP/Axioms.lean"
echo "OK"
