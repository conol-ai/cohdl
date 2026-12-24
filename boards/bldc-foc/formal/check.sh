#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
board=$(cd .. && pwd)
compiler=${COHDL_BIN:-"$board/../../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p results lean/Generated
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
    --designs drive --out lean/ClauseCheck.lean
python3 -I extract/gate.py tokens lean
(
    cd lean
    if [[ ${FORMAL_INCREMENTAL:-0} != 1 ]]; then lake clean; fi
    lake build
)
python3 -I extract/gate.py axioms-file "$tmp/Axioms.lean" lean/Theorems.lean lean/ClauseCheck.lean lean/Generated/ClausesDrive.lean
(cd lean && lake env lean "$tmp/Axioms.lean") >"$tmp/axioms.log"
python3 -I extract/gate.py axioms-check "$tmp/axioms.log" >"$tmp/axioms.md"
python3 -I extract/report.py "$meta" "$tmp/axioms.md" "$tmp/Axioms.lean" \
    "$("$compiler" --version)" "$(cd lean && lean --version)" results/report.md
