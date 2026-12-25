#!/usr/bin/env bash
# Each edit alone must invalidate the indicated proposition at the same point.
set -euo pipefail
cd "$(dirname "$0")"
board=$(cd .. && pwd)
compiler=${COHDL_BIN:-"$board/../../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/project"
cp -R ../{cohdl.toml,cohdl.lock,design.lock,docs,src} "$tmp/project/"
(cd lean && lake build ClauseProofs)
check_limit() {
    local name=$1 before=$2 after=$3 goal=$4
    sed "s/quantity $name: $before/quantity $name: $after/" \
        ../src/main.cohdl >"$tmp/project/src/main.cohdl"
    local work="$tmp/$name-$goal"
    python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const drive \
        --out "$tmp/Drive.lean" --workdir "$work" --cohdl "$compiler" --label bldc-foc
    cmp "$tmp/Drive.lean" lean/Generated/Drive.lean
    python3 -I extract/extract.py clauses --contracts "$work/out/bldc-foc-contracts.json" \
        --workdir "$work" --design FocDrive --const drive --ns Changed \
        --out "$tmp/Changed.lean" --meta "$tmp/meta.json" --label "$name"
    {
        echo 'import ClauseProofs'
        cat "$tmp/Changed.lean"
        echo 'open Clauses.Changed'
        echo 'set_option maxHeartbeats 3000000'
        echo "example : ¬ $goal Clauses.Drive.sample := by"
        echo "  unfold $goal"
        # Project the particular failed conjunct, so another failing
        # conjunct cannot make the test pass.
        case "$name:$goal" in
            leakage:design.R10_protection) echo '  exact fun h => absurd h.1.1.1.1.1.1.1.1.2 (by decide +kernel)' ;;
            ringing:*) echo '  exact fun h => absurd h.1.1.1.1.1.1.1.1.1.1.1.2 (by decide +kernel)' ;;
            ambient:*|sink_rise:*) echo '  exact fun h => absurd h.1.1.1.2 (by decide +kernel)' ;;
            *) echo '  decide +kernel' ;;
        esac
    } >"$tmp/Test.lean"
    python3 -I extract/gate.py tokens "$tmp/Test.lean"
    (cd lean && lake env lean "$tmp/Test.lean")
    echo "Verified rejection of $name change by $goal"
}
check_limit bus_max 'Voltage = 70V' 'Voltage = 72V' D3.standby
check_limit node_max 'Voltage = 95V' 'Voltage = 96V' Q1.stress
check_limit gate_drop 'Voltage = 1.5V' 'Voltage = 1.6V' U7.drive
check_limit leakage 'Current = 1uA' 'Current = 500nA' D3.standby
check_limit leakage 'Current = 1uA' 'Current = 3uA' design.R10_protection
check_limit tvs_ambient 'Temperature = 85C' 'Temperature = 86C' D4.standby
check_limit ringing 'Voltage = 5V' 'Voltage = 11V' design.R10_protection
check_limit ambient 'Temperature = 60C' 'Temperature = 80C' design.R11_thermal
# A 0.35 K/W sink would pass with D2 alone, but fails with the bridge on it.
check_limit sink_rise 'Temperature = 0.24C' 'Temperature = 0.35C' design.R11_thermal
