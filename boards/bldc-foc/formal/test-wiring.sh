#!/usr/bin/env bash
# Negative control. Exercise the CoHDL -> Design path on a disposable project.
set -euo pipefail
cd "$(dirname "$0")"
board=$(cd .. && pwd)
compiler=${COHDL_BIN:-"$board/../../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/project"
cp -R ../{cohdl.toml,cohdl.lock,design.lock,docs,src} "$tmp/project/"
sed 's/cpu.PA8, u.H/cpu.PB13, u.H/;s/cpu.PB13, u.L/cpu.PA8, u.L/' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const swapped \
    --out "$tmp/Swapped.lean" --workdir "$tmp/work" --cohdl "$compiler" --label swapped
# Import the same contract as the production proof. Prove that it rejects the swap.
{
    echo 'import CohdlVerify.Contracts.Board'
    cat "$tmp/Swapped.lean"
    echo 'example : CohdlVerify.Board.control Generated.swapped = false := by decide +kernel'
} >"$tmp/Negative.lean"
python3 -I extract/gate.py tokens "$tmp/Negative.lean"
(cd lean && lake build CohdlVerify.Contracts.Board && lake env lean "$tmp/Negative.lean")
