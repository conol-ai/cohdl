#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
board=$(cd .. && pwd)
compiler=${COHDL_BIN:-"$board/../../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p results lean/Generated
rm -f results/evidence.json
for i in a b; do
    work=$tmp/work-$i
    dest=$tmp/gen-$i
    mkdir "$dest"
    python3 -I extract/extract.py cohdl --source "$board" --design FocDrive --const drive \
        --out "$dest/Drive.lean" --workdir "$work" --cohdl "$compiler" --label bldc-foc
    python3 -I extract/extract.py clauses --contracts "$work/out/bldc-foc-contracts.json" \
        --workdir "$work" --design FocDrive --const drive --ns Drive \
        --out "$dest/ClausesDrive.lean" --meta "$dest/meta.json" --label bldc-foc
    cmp "$board/design.lock" "$work/design.lock"
    cmp "$board/cohdl.lock" "$work/cohdl.lock"
done
diff -r "$tmp/gen-a" "$tmp/gen-b"
diff -r "$tmp/work-a/out" "$tmp/work-b/out"
cp "$tmp/gen-a/"*.lean lean/Generated/
meta=$tmp/gen-a/meta.json
python3 -I extract/extract.py checks --meta "$meta" --proofs lean/ClauseProofs.lean \
    --sequence-proofs lean/SequenceProofs.lean lean/SequenceCheck.lean \
    --designs drive --out lean/ClauseCheck.lean
sources=(lean ../../../formal/lean/{ContractBounds,ContractModel,SequenceCore,Netlist,NetPaths,SequenceWiring,NetMutations,ResistancePaths}.lean)
python3 -I extract/gate.py tokens "${sources[@]}"
if [[ ${FORMAL_INCREMENTAL:-0} != 1 ]]; then (cd lean && lake clean); fi
(cd lean && lake build) || {
    echo "Full build failed. Checking value clauses separately." >&2
    python3 -I extract/gate.py clause-diagnostics "$meta" results/report.md "${sources[@]}" >&2
    exit 1
}
python3 -I extract/gate.py axioms-file "$tmp/Axioms.lean" "${sources[@]}"
(cd lean && lake env lean "$tmp/Axioms.lean") >"$tmp/axioms.log" 2>&1 || { cat "$tmp/axioms.log" >&2; exit 1; }
python3 -I extract/gate.py axioms-check "$tmp/axioms.log" "$tmp/Axioms.lean" >"$tmp/axioms.md" || {
    tail -n 15 "$tmp/axioms.md" >&2
    exit 1
}
python3 -I extract/report.py "$meta" "$tmp/axioms.log" "$tmp/Axioms.lean" \
    "$("$compiler" --version)" "$(cd lean && lean --version)" results/report.md
