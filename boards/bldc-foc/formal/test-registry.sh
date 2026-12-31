#!/usr/bin/env bash
# Replace the entire local MCU declaration with the shipped, locked catalog part.
# Run after check.sh. Never write to the board sources or the dependency tree.
set -euo pipefail
cd "$(dirname "$0")"
board=$(cd .. && pwd)
compiler=${COHDL_BIN:-"$board/../../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
project="$tmp/project"
mkdir "$project"
cp -R ../{cohdl.toml,cohdl.lock,design.lock,docs,src} "$project/"
sed '/^\[dependencies\]$/a\
"@st/stm32" = "0.3.1"
' ../cohdl.toml >"$project/cohdl.toml"
sed 's/inst cpu: FitCpu/inst cpu: st_stm32::MCU_STM32G431CBT6/' \
    ../src/main.cohdl >"$project/src/main.cohdl"
# Reuse the exact citations and clauses, with no pins, footprint or local part.
awk '
  /^#\[doc\(/ && !seen { seen = 1; next }
  /^pub device Cpu / {
      cpu = 1
      print "contract for st_stm32::MCU_STM32G431CBT6 mpn \"STM32G431CBT6\" {"
      next
  }
  cpu && /^    #\[source/ { copy = 1 }
  cpu && /^}/ { print; cpu = 0; skip = 1; next }
  skip && /^pub part FitCpu:/ { part = 1 }
  skip && part && /^}/ { skip = 0; next }
  !skip && (!cpu || copy) { print }
' ../src/devices.cohdl >"$project/src/devices.cohdl"
python3 -I extract/extract.py cohdl --source "$project" --design FocDrive --const drive \
    --out "$tmp/Drive.lean" --workdir "$tmp/work" --cohdl "$compiler" --label bldc-foc
cmp ../design.lock "$tmp/work/design.lock"
# Only U2's two device labels change. Compare all pads, nets, MPNs and values.
sed 's/"STM32G431CBTx"/"Cpu"/g' "$tmp/Drive.lean" | cmp - lean/Generated/Drive.lean
python3 -I extract/extract.py clauses --contracts "$tmp/work/out/bldc-foc-contracts.json" \
    --workdir "$tmp/work" --design FocDrive --const drive --ns Drive \
    --out "$tmp/Clauses.lean" --meta "$tmp/meta.json" --label bldc-foc
python3 -I - "$tmp/meta.json" <<'PY'
import json, sys
from pathlib import Path
cs = json.loads(Path(sys.argv[1]).read_text())["clauses"]
attached = {c["id"] for c in cs if c.get("external") and c["mpn"] == "STM32G431CBT6"
            and c["attachment"] == "st_stm32::MCU_STM32G431CBT6"}
if attached != {"U2.supply", "U2.released"}:
    raise SystemExit(f"incorrect catalog instance scope: {attached}")
PY
python3 -I extract/extract.py checks --meta "$tmp/meta.json" --proofs lean/ClauseProofs.lean \
    --sequence-proofs lean/SequenceProofs.lean "$tmp/SequenceCheck.lean" \
    --designs drive --out "$tmp/Checks.lean"
# These proofs must elaborate against the catalog build, never imported
# definitions for the original MCU. Only model and arithmetic imports remain.
{
    echo 'import ContractBounds'
    grep '^import ' "$tmp/Clauses.lean" | grep -v '^import Generated\.'
    sed '/^import /d' "$tmp/Drive.lean" "$tmp/Clauses.lean" lean/ClauseProofs.lean \
        "$tmp/Checks.lean" lean/SequenceProofs.lean "$tmp/SequenceCheck.lean" lean/PowerPath.lean
    echo 'example : CohdlVerify.Board.control Generated.drive = true := by decide +kernel'
    echo '#print axioms PowerPath.logic_path'
    echo '#print axioms PowerPath.consumers'
    echo '#print axioms ClauseCheck.Drive.composed.U2_supply_proved'
    echo '#print axioms ClauseCheck.Drive.composed.U2_released_trusted'
} >"$tmp/Catalog.lean"
python3 -I extract/gate.py tokens "$tmp/Catalog.lean"
(cd lean && lake env lean "$tmp/Catalog.lean") >"$tmp/log" 2>&1 || { cat "$tmp/log"; exit 1; }
python3 -I extract/gate.py axioms-check "$tmp/log" "$tmp/Catalog.lean" >"$tmp/axioms"
# The published TR alternate must not inherit the primary contract.
sed 's/mpn "STM32G431CBT6"/mpn "STM32G431CBT6TR"/' "$project/src/devices.cohdl" >"$tmp/stale"
mv "$tmp/stale" "$project/src/devices.cohdl"
if "$compiler" check "$project" >"$tmp/stale.log" 2>&1; then
    echo "stale MPN was accepted" >&2
    exit 1
fi
grep -Fq 'the contract MPN must match the primary MPN' "$tmp/stale.log"
echo "Verified catalog MCU, original pin map, power proofs and rejection of the alternate MPN"
