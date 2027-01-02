#!/usr/bin/env bash
# Recompile four real ordering codes in a disposable copy. The same source
# obligation must change verdict without changing any arithmetic proof.
set -euo pipefail
cd "$(dirname "$0")"
compiler=${COHDL_NEW:-"$PWD/../target/release/cohdl"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R poc/rev-b "$tmp/project"
(cd lean && lake build ClauseProofs ContractBounds)

# Reuse the observation only. Its consistency must be proved again against
# the new design. At 890 A·Ω all four candidates admit a 200 mA sample.
cat >"$tmp/Witness.lean" <<'LEAN'
namespace Clauses.Candidate
theorem flat_sample : Flat sample := by
  refine ⟨⟨890, by decide, by decide, ?_⟩, ?_⟩ <;>
    simp only [sample, U6.I_CHG_MAX, U6.R_ISET_MIN, U6.ts_bias, U7.reference, U8.reference,
      design.usb_vbus, design.regulated, power.io_divider] <;> decide +kernel
theorem consistent : Consistent := ⟨sample, flat_sample⟩
end Clauses.Candidate
LEAN

build_candidate() {
    local code=$1 work="$tmp/$1"
    python3 -I extract/extract.py cohdl --source "$tmp/project" --design OpenMicroDialRevB \
        --const candidate --out "$tmp/Design.lean" --workdir "$work" --cohdl "$compiler" --label "$code"
    python3 -I extract/extract.py clauses --contracts "$work/out/openmicrodial-rev-b-contracts.json" \
        --workdir "$work" --design OpenMicroDialRevB --const candidate --ns Candidate \
        --out "$tmp/Clauses.lean" --meta "$tmp/meta.json"
    python3 -I extract/extract.py checks --meta "$tmp/meta.json" --proofs "$tmp/Witness.lean" \
        --designs candidate --out "$tmp/Checks.lean"
    {
        echo 'import ClauseProofs'
        echo 'import ContractBounds'
        sed '/^import /d' "$tmp/Design.lean" "$tmp/Clauses.lean" "$tmp/Witness.lean" "$tmp/Checks.lean"
        echo 'open Clauses.Candidate ClauseCheck.Candidate'
    } >"$tmp/Check.lean"
}

check_charge() {
    local code=$1 ohms=$2 pack500=$3 pack450=$4
    sed -e "s/R_3K6_F_0402/R_${code}_F_0402/" -e '/^    ensures charge_rate_robust:/a\
    ensures charge_sample_limit: -charger.BAT.current <= 190mA
' poc/rev-b/src/power.cohdl >"$tmp/project/src/power.cohdl"
    build_candidate "$code"
    {
        echo "example : t.«path(U6.ISET,U6.VSS).resistance» = $ohms ∧ t.«R37.tolerance» = 1 := by decide +kernel"
        echo "example : U6.R_ISET_MIN = $ohms * 99 / 100 ∧ U6.R_ISET_MAX = $ohms * 101 / 100 := by decide +kernel"
        echo 'example : power.iset_from_r_iset.Proved := auto.power_iset_from_r_iset_proved'
        echo 'example : power.charge_current_bound.Proved := auto.power_charge_current_bound_proved'
        echo 'example : power.charge_rate_robust.Proved := auto.power_charge_rate_robust_proved'
        echo 'example : design.charge_rate_robust.Proved := auto.design_charge_rate_robust_proved'
        # A separate negative control reads the actual signed pin observable.
        echo 'example : sample.i "U6" "BAT" = -1/5 ∧ Flat sample ∧ ¬ power.charge_sample_limit sample := auto.power_charge_sample_limit_at_sample'
        echo 'example : power.charge_sample_limit.Refuted := auto.power_charge_sample_limit_refuted'
        echo '#check composed.power_charge_sample_limit_refuted'
        echo "example : power.charge_corner.$pack500 := auto.power_charge_corner_$(echo "$pack500" | tr A-Z a-z)"
        echo "example : power.charge_hw006.$pack450 := auto.power_charge_hw006_$(echo "$pack450" | tr A-Z a-z)"
    } >>"$tmp/Check.lean"
    python3 -I extract/gate.py tokens "$tmp/Check.lean"
    (cd lean && lake env lean "$tmp/Check.lean")
    echo "R37 = $ohms ohm, 1% corner at 250 mA $pack500, at 225 mA $pack450"
}

check_charge 3K9 3900 Refuted Refuted
check_charge 4K02 4020 Proved Refuted
check_charge 4K42 4420 Proved Proved

# The board's 200 mA observation still fits at 5%. A second point must
# satisfy the complete input model before it can refute the 275 mA bound.
sed 's/R_3K6_F_0402/R_3K6_J_0402/' poc/rev-b/src/power.cohdl >"$tmp/project/src/power.cohdl"
build_candidate 3K6_J
if grep -Eq '^theorem (auto\.power_charge_current_bound_proved|composed\.design_charge_current_limit_proved)' "$tmp/Checks.lean"; then
    echo "unexpected proof at 5% tolerance" >&2
    exit 1
fi
python3 -I - "$tmp/meta.json" <<'PY'
import json, sys
from pathlib import Path

rows = json.loads(Path(sys.argv[1]).read_text())["clauses"]
child, parent = "power.charge_current_bound", "design.charge_current_limit"
by_id = {r["id"]: r for r in rows}
origin = by_id[child]["auto"]["origin"]
assert origin["variation"]["original"] == "-1/5"
assert origin["variation"]["witnesses"]["U6.charge_current"]["value"] == "975"
assert origin["readings"] == [dict(ref="U6", pin="BAT", net="CELL", unit="Current", value="-65/228")]
assert by_id[parent]["auto"]["origin"] == dict(origin, clauses=[parent, child])
assert set(by_id[parent]["guards"]) == set(by_id[child]["guards"]) == {"power.usb_supply", "power.io_divider"}
PY
cat >>"$tmp/Check.lean" <<'LEAN'
example : t.«path(U6.ISET,U6.VSS).resistance» = 3600 ∧
    t.«path(U6.ISET,U6.VSS).tolerance» = 5 ∧ U6.R_ISET_MIN = 3420 ∧
    U6.R_ISET_MAX = 3780 ∧ U6.I_CHG_MAX 975 = 65/228 := by decide +kernel
example : power.charge_rate.Proved := auto.power_charge_rate_proved
example : power.charge_corner.Refuted := auto.power_charge_corner_refuted
example : power.charge_hw006.Refuted := auto.power_charge_hw006_refuted
example : power.charge_current_bound.Refuted := auto.power_charge_current_bound_refuted
example : design.charge_current_limit.Refuted := auto.design_charge_current_limit_refuted
example : auto.design_charge_current_limit_observation = auto.power_charge_current_bound_observation := rfl
example : auto.power_charge_current_bound_observation.i "U6" "BAT" = -65/228 ∧
    Flat auto.power_charge_current_bound_observation ∧
    ¬ power.charge_current_bound auto.power_charge_current_bound_observation :=
  ⟨auto.power_charge_current_bound_at_sample.1.1, auto.power_charge_current_bound_at_sample.2⟩
#check composed.power_charge_current_bound_refuted
#check composed.design_charge_current_limit_refuted

-- A different, explicitly checked 280 mA point does falsify the bound.
private def more : CohdlVerify.Obs :=
  { sample with i := fun r p => if r == "U6" && p == "BAT" then -7/25 else sample.i r p }
private theorem admissible : Flat more := by
  refine ⟨⟨975, by decide, by decide, ?_⟩, ?_⟩ <;>
    simp only [more, sample, U6.I_CHG_MAX, U6.R_ISET_MIN, U6.ts_bias, U7.reference,
      U8.reference, design.usb_vbus, design.regulated, power.io_divider] <;> decide +kernel
example : ∃ o, Flat o ∧ power.usb_supply o ∧ power.io_divider o ∧
    ¬ power.charge_current_bound o ∧ ¬ design.charge_current_limit o := by
  refine ⟨more, admissible, composed.power_usb_supply_proved more admissible,
          composed.power_io_divider_proved more admissible, ?_⟩
  unfold design.charge_current_limit power.charge_current_bound
  decide +kernel
LEAN
python3 -I extract/gate.py tokens "$tmp/Check.lean"
(cd lean && lake env lean "$tmp/Check.lean")
echo "R37 = 3600 ohm, 5% violates 275 mA at 65/228 A (generated) and 280 mA (independent)"

# 890 is inside the allowed parameter interval, but does not admit
# the same 65/228 A reading. Change only the existential witness in the
# generated Flat proof. The comparison and reading equations still hold.
sed '/^theorem auto\.power_charge_current_bound_at_sample /,/^  unfold /s/⟨(975 : Rat),/⟨(890 : Rat),/' \
    "$tmp/Check.lean" >"$tmp/BadParameter.lean"
line=$(grep -n '^  refine .*«charge_current».*⟨(890 : Rat),' "$tmp/BadParameter.lean" | cut -d: -f1)
if (cd lean && lake env lean "$tmp/BadParameter.lean") >"$tmp/errors" 2>&1; then
    echo "infeasible BAT current was accepted" >&2
    exit 1
fi
grep -Eq "BadParameter.lean:$line:[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors"; exit 1; }
test "$(grep -c ': error' "$tmp/errors")" = 1
echo "Verified rejection of the same reading with an infeasible K_ISET witness"
