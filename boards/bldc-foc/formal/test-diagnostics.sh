#!/usr/bin/env bash
# Exercise the real failed-board gate without replacing the reviewed design.
set -euo pipefail
cd "$(dirname "$0")"
repo=$(cd ../../.. && pwd)
compiler=${COHDL_BIN:-"$repo/target/release/cohdl"}
[[ $compiler = /* ]] || compiler="$PWD/$compiler"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
board="$tmp/boards/bldc-foc"
check="$board/formal"
mkdir -p "$check/results" "$tmp"/formal/{extract,lean}
cp "$repo"/formal/*.py "$tmp/formal/"
cp "$repo/formal/extract/gate.py" "$tmp/formal/extract/"
cp "$repo"/formal/lean/*.lean "$tmp/formal/lean/"
cp -R ../{cohdl.toml,cohdl.lock,design.lock,docs,src} "$board/"
# Include previously checked Lake artifacts if present. None of the old
# board theorems should participate in the diagnostic audit.
cp -R check.sh extract lean "$check/"
sed 's/rails.VDD, cpu.VDD, /rails.VDD, /;s/net VDRV: /net VDRV: cpu.VDD, /' \
    ../src/main.cohdl >"$board/src/main.cohdl"

reject_board() {
    if COHDL_BIN="$compiler" FORMAL_INCREMENTAL=1 bash "$check/check.sh" >"$tmp/log" 2>&1; then
        echo "a failed verification returned success" >&2
        exit 1
    fi
    grep -Fq "$1" "$tmp/log" || { tail -n 45 "$tmp/log" >&2; exit 1; }
}
evidence="$check/results/evidence.json"
echo '{"board_gate_passed":true}' >"$evidence"
reject_board 'U2.VDD on VDRV = 12 V'
python3 -I - "$evidence" <<'PY'
import json, sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
assert data["board_gate_passed"] is False
assert data["audit"]["scope"] == "clauses" and data["audit"]["incremental"] is True
assert data["sequences"] == [] and data["counts"]["unknown"] >= 3
rows = {c["id"]: c for c in data["clauses"]}
assert rows["rails.logic"]["verdict"] == "proved"
assert "U2.supply" in rows["U2.released"]["blocked"]
for key in ("U2.supply", "design.R9_supplies"):
    row = rows[key]
    assert row["verdict"] == "unknown" and "U2.released" in row["blocked"]
    assert "composed" not in row and "witness" not in row
    example = row["local_example"]
    assert example["sample_proof"].endswith("_at_sample")
    assert example["witness"]["lhs"] == "12" and example["witness"]["rhs"] == "18/5"
    source = example["witness_source"]
    assert source["readings"] == [dict(unit="Voltage", net="VDRV", pins=["U2.VDD"], value="12")]
    assert source["clauses"][-1] == "U2.supply" and source["span"]["file"] == "src/devices.cohdl"
PY
echo "Verified scoped diagnostics from the failed CPU wiring build"

# Break the independent value proof as well. A previous diagnosis must
# never be reused when the new input has no checked evidence.
printf '\nexample : False := by decide +kernel\n' >>"$check/lean/ClauseProofs.lean"
reject_board 'no clause diagnostics: value proofs did not build'
test ! -e "$evidence"
echo "Verified removal of stale evidence after a failed value proof"
