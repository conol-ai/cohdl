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
(cd lean && lake build ClauseProofs ContractBounds)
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
        case "$goal" in
            U7.drive) echo '  unfold U7.supply' ;;
        esac
        echo '  decide +kernel'
    } >"$tmp/Test.lean"
    python3 -I extract/gate.py tokens "$tmp/Test.lean"
    (cd lean && lake env lean "$tmp/Test.lean")
    echo "Verified rejection of $name change by $goal"
}
check_limit bus_max 'Voltage = 70V' 'Voltage = 72V' D3.standby
check_limit node_max 'Voltage = 95V' 'Voltage = 96V' Q1.stress
check_limit gate_drop 'Voltage = 1.5V' 'Voltage = 1.6V' U7.drive
check_limit leakage 'Current = 1uA' 'Current = 500nA' D3.standby
check_limit leakage 'Current = 1uA' 'Current = 3uA' design.grading_high
check_limit tvs_ambient 'Temperature = 85C' 'Temperature = 86C' D4.standby
check_limit ringing 'Voltage = 5V' 'Voltage = 11V' design.clamp_headroom
check_limit ambient 'Temperature = 60C' 'Temperature = 80C' design.diode_junction
check_limit ambient 'Temperature = 60C' 'Temperature = 110C' design.fet_junction
# A 0.35 K/W sink would pass with D2 alone, but fails with the bridge on it.
check_limit sink_rise 'Temperature = 0.24C' 'Temperature = 0.35C' design.diode_junction

# Each goal alone reduces to True under total division or an empty
# quantifier. The separate domain checks must both fail at their own lines.
sed '/^    theorem R1_bus:/i\
    theorem zero_divisor: bus_nom / (bus_max - bus_max) == 0\
    theorem reversed: forall v in bus_max .. bus_min: false
' ../src/main.cohdl >"$tmp/project/src/main.cohdl"
python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const drive \
    --out "$tmp/Drive.lean" --workdir "$tmp/domains" --cohdl "$compiler" --label bldc-foc
cmp "$tmp/Drive.lean" lean/Generated/Drive.lean
python3 -I extract/extract.py clauses --contracts "$tmp/domains/out/bldc-foc-contracts.json" \
    --workdir "$tmp/domains" --design FocDrive --const drive --ns Drive \
    --out "$tmp/Domains.lean" --meta "$tmp/domains.json"
# The two new guards only use the original board's unchanged quantities.
# An empty proof file exercises the automatic checks without manual overrides.
: >"$tmp/Empty.lean"
python3 -I extract/extract.py checks --meta "$tmp/domains.json" --proofs "$tmp/Empty.lean" \
    --designs drive --out "$tmp/DomainChecks.lean"
python3 -I extract/gate.py tokens "$tmp/DomainChecks.lean"
if (cd lean && lake env lean "$tmp/DomainChecks.lean") >"$tmp/errors" 2>&1; then
    echo "invalid arithmetic domains were accepted" >&2
    exit 1
fi
for name in zero_divisor reversed; do
    line=$(grep -n "^theorem design_${name}_domain " "$tmp/DomainChecks.lean" | cut -d: -f1)
    grep -Eq "DomainChecks.lean:$line:[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors"; exit 1; }
    echo "Verified rejection of $name by its domain proof"
done
test "$(grep -c ': error' "$tmp/errors")" = 2

# Exercise both signs, nested binders, observed and varying denominators,
# strict endpoints and a singleton. Enclosure overlap alone is inconclusive.
# The forward reference and the parameter named o check that both quantities
# use the same observation as the caller. Only U2.supply can guard scaled.
sed '/^pub device Cpu {/a\
    quantity scaled(o: Voltage): Voltage = (o / sensed) * 1V\
    quantity sensed: Voltage = VDD.voltage\
    requires pin_ratio: scaled(1V) <= 1V && 1V / sensed <= 1
' ../src/devices.cohdl >"$tmp/project/src/devices.cohdl"
sed '/^    theorem R1_bus:/i\
    theorem falling: forall x in bus_min .. bus_max: (bus_max - x) / (0 - 2) in -26V .. 0V\
    theorem reflected: forall x in bus_min .. bus_max: 2 * (-x) in -140V .. -36V\
    theorem singleton: forall x in bus_nom .. bus_nom: x <= bus_nom\
    theorem low_bad: forall x in bus_min .. bus_max: x < 71V && x > 18V\
    theorem high_bad: bus_min < bus_max && (forall x in bus_min .. bus_max: x < 70V)\
    theorem closed_bad: bus_max < bus_nom\
    theorem nonlinear: forall x in bus_min .. bus_max: x * x >= bus_min * bus_min\
    theorem correlated: forall x in bus_min .. bus_max: x - x <= 0V\
    theorem positive_ratio: forall x in bus_min .. bus_max: bus_nom / x <= 3\
    theorem negative_ratio: forall x in -bus_max .. -bus_min: bus_nom / x in -3 .. 0\
    theorem signed_product: forall x in -bus_min .. bus_min: forall y in bus_min .. bus_max: x * y in -bus_min * bus_max .. bus_min * bus_max\
    theorem two_binders: forall x in bus_min .. bus_max: forall y in bus_min .. bus_max: x / y <= 4\
    theorem nested_bad: forall x in bus_min .. bus_max: forall y in bus_min .. bus_max: x / y <= 3\
    theorem observed_ratio: bus_nom / LINK.voltage <= 4\
    theorem observed_bad: forall x in 46V .. 48V: LINK.voltage <= x\
    theorem only_at_sample: LINK.voltage <= 47V\
    theorem missed_link: LINK.voltage != 49V\
    theorem overlap: forall x in bus_min .. bus_max: x + 1V - x <= 1V\
    theorem linear_eq: forall x in bus_min .. bus_max: 2 * x / 2 == x\
    theorem linear_fall: forall x in bus_min .. bus_max: -(x * 2) + x < 1V - x\
    theorem linear_ne: forall x in bus_min .. bus_max: x + 1V != x\
    theorem repeated_net: LINK.voltage + 1V > LINK.voltage\
    theorem interior: forall x in -bus_min .. bus_min: x * x > 0V * 0V\
    theorem midpoint: forall x in 1V .. 2V: x != 1.5V\
    theorem missed: forall x in -bus_min .. bus_min: (x - 1V) * (x - 1V) > 0V * 0V\
    theorem imprecise: forall x in -bus_min .. bus_min: x * (x - 1V) >= -1V * 1V
' ../src/main.cohdl >"$tmp/project/src/main.cohdl"
python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const drive \
    --out "$tmp/Drive.lean" --workdir "$tmp/probe" --cohdl "$compiler" --label bldc-foc
cmp "$tmp/Drive.lean" lean/Generated/Drive.lean
python3 -I extract/extract.py clauses --contracts "$tmp/probe/out/bldc-foc-contracts.json" \
    --workdir "$tmp/probe" --design FocDrive --const drive --ns Probe \
    --out "$tmp/Probe.lean" --meta "$tmp/probe.json"
cat >"$tmp/Witness.lean" <<'LEAN'
namespace Clauses.Probe
theorem flat_sample : Flat sample := Clauses.Drive.flat_sample
theorem consistent : Consistent := Clauses.Drive.consistent
end Clauses.Probe
LEAN
python3 -I extract/extract.py checks --meta "$tmp/probe.json" --proofs "$tmp/Witness.lean" \
    --designs drive --out "$tmp/Checks.lean"
if grep -Eq '^theorem auto\.design_(missed|imprecise|missed_link)_' "$tmp/Checks.lean"; then
    echo "unsupported arithmetic received automatic evidence" >&2
    exit 1
fi
{
    echo 'import ContractBounds'
    echo 'import ClauseProofs'
    sed '/^import /d' "$tmp/Probe.lean"
    cat "$tmp/Witness.lean"
    sed '/^import /d' "$tmp/Checks.lean"
    echo 'example : Clauses.Probe.U2.pin_ratio.Proved := ClauseCheck.Probe.auto.U2_pin_ratio_proved'
    echo 'example : ∀ o : CohdlVerify.Obs, Clauses.Probe.U2.supply o → Clauses.Probe.U2.sensed o ≠ 0 := ClauseCheck.Probe.U2_scaled_domain_0'
    for goal in falling reflected singleton nonlinear correlated positive_ratio negative_ratio signed_product two_binders observed_ratio \
        overlap linear_eq linear_fall linear_ne repeated_net; do
        echo "example : Clauses.Probe.design.$goal.Proved := ClauseCheck.Probe.auto.design_${goal}_proved"
    done
    for goal in low_bad high_bad closed_bad nested_bad interior midpoint observed_bad only_at_sample; do
        echo "example : Clauses.Probe.design.$goal.Refuted := ClauseCheck.Probe.auto.design_${goal}_refuted"
    done
    echo '#check ClauseCheck.Probe.composed.design_observed_bad_refuted'
    echo '#check ClauseCheck.Probe.composed.design_only_at_sample_refuted'
    echo 'example : ClauseCheck.Probe.auto.design_only_at_sample_observation.v "LINK" = 70 := by decide +kernel'
} >"$tmp/ProbeCheck.lean"
python3 -I extract/gate.py tokens "$tmp/ProbeCheck.lean"
(cd lean && lake env lean "$tmp/ProbeCheck.lean")
echo "Verified automatic arithmetic: 16 proofs, 8 counterexamples, 3 inconclusive"

# A 48 V reading still violates the same requirement at 46 V, but the
# consistency proof and the counterexample must refer to the same point.
sed '/^    (sample.v "LINK"/s/sample.v "LINK" = (47 : Rat)/sample.v "LINK" = (48 : Rat)/' \
    "$tmp/ProbeCheck.lean" >"$tmp/BadReading.lean"
line=$(grep -n 'sample.v "LINK" = (48 : Rat)' "$tmp/BadReading.lean" | cut -d: -f1)
if (cd lean && lake env lean "$tmp/BadReading.lean") >"$tmp/errors" 2>&1; then
    echo "wrong observation was accepted" >&2
    exit 1
fi
grep -Eq "BadReading.lean:$((line + 1)):[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors"; exit 1; }
test "$(grep -c ': error' "$tmp/errors")" = 1
echo "Verified rejection of a misreported pin or net reading"

# A wrong endpoint still lies inside the domain. Only the falsification
# itself should fail when a proposer substitutes 19 V for the 18 V witness.
sed '/^  exact fun bad =>.*bad (18 : Rat)/s/(18 : Rat)/(19 : Rat)/' "$tmp/ProbeCheck.lean" >"$tmp/BadWitness.lean"
line=$(grep -n '^  exact fun bad =>.*(19 : Rat)' "$tmp/BadWitness.lean" | cut -d: -f1)
if (cd lean && lake env lean "$tmp/BadWitness.lean") >"$tmp/errors" 2>&1; then
    echo "incorrect counterexample was accepted" >&2
    exit 1
fi
grep -Eq "BadWitness.lean:$line:[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors"; exit 1; }
test "$(grep -c ': error' "$tmp/errors")" = 1
echo "Verified rejection of an incorrect endpoint witness"

# Reporting 69 < 48 instead of 70 < 48 still gives a false comparison.
# Only the separate equality to the actual operand catches the substitution.
sed 's/refute bad (70 : Rat) (48 : Rat)/refute bad (69 : Rat) (48 : Rat)/' \
    "$tmp/ProbeCheck.lean" >"$tmp/BadOperand.lean"
line=$(grep -n 'refute bad (69 : Rat)' "$tmp/BadOperand.lean" | cut -d: -f1)
if (cd lean && lake env lean "$tmp/BadOperand.lean") >"$tmp/errors" 2>&1; then
    echo "incorrect reported operand was accepted" >&2
    exit 1
fi
grep -Eq "BadOperand.lean:$line:[0-9]+: error" "$tmp/errors" || { cat "$tmp/errors"; exit 1; }
test "$(grep -c ': error' "$tmp/errors")" = 1
echo "Verified rejection of a misreported counterexample operand"

# Both endpoints are nonzero. Division is still undefined inside this range.
sed 's/forall x in bus_min \.\. bus_max: bus_nom \/ x/forall x in -bus_min .. bus_max: bus_nom \/ x/' \
    "$tmp/project/src/main.cohdl" >"$tmp/crossing.cohdl"
cp "$tmp/crossing.cohdl" "$tmp/project/src/main.cohdl"
python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const drive \
    --out "$tmp/Drive.lean" --workdir "$tmp/crossing" --cohdl "$compiler" --label bldc-foc
python3 -I extract/extract.py clauses --contracts "$tmp/crossing/out/bldc-foc-contracts.json" \
    --workdir "$tmp/crossing" --design FocDrive --const drive --ns Probe \
    --out "$tmp/Crossing.lean" --meta "$tmp/crossing.json"
if python3 -I extract/extract.py checks --meta "$tmp/crossing.json" --proofs "$tmp/Witness.lean" \
    --designs drive --out "$tmp/Checks.lean" >"$tmp/errors" 2>&1; then
    echo "zero-crossing divisor was accepted" >&2
    exit 1
fi
grep -q 'design.positive_ratio: cannot establish scoped arithmetic domain' "$tmp/errors"
echo "Verified rejection of a zero-crossing denominator"
