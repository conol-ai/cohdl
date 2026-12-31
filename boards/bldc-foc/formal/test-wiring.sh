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

# Keep all expected connections. Add a pull-up *behind* the 470 Ω
# series resistor, invisible to the direct ARM pull query.
sed 's/inst arm_pull:/inst extra_pull: passive::R_470R_F_0603\
    inst arm_pull:/;s/net VDD: /net VDD: extra_pull.A, /;s/net ARM_CMD: /net ARM_CMD: extra_pull.B, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const extra \
    --out "$tmp/Extra.lean" --workdir "$tmp/extra" --cohdl "$compiler" --label extra
{
    echo 'import Generated.ClausesDrive'
    cat "$tmp/Extra.lean"
    cat <<'LEAN'
open CohdlVerify Generated Clauses.Drive
set_option maxHeartbeats 3000000
example : extra.resistanceBetween? (sym! "VDD") (sym! "ARM_CMD") = some 470 := by decide +kernel
example : seq.startup.pullsOf extra = [Seq.low] := by decide +kernel
example : Board.armNodes extra = false := by decide +kernel
example : seq.startup.wiring extra = false := by decide +kernel
LEAN
} >"$tmp/ExtraCheck.lean"
python3 -I extract/gate.py tokens "$tmp/ExtraCheck.lean"
(cd lean && lake build Generated.ClausesDrive && lake env lean "$tmp/ExtraCheck.lean")

# Keep the limits and regulator model. Check the source requirements on
# the changed design, independently of the physical acceptance map.
check_miswire() {
    local label=$1 work="$tmp/$1"
    python3 -I extract/extract.py cohdl --source "$tmp/project" --design FocDrive --const wrong \
        --out "$tmp/Wrong.lean" --workdir "$work" --cohdl "$compiler" --label "$label"
    python3 -I extract/extract.py clauses --contracts "$work/out/bldc-foc-contracts.json" \
        --workdir "$work" --design FocDrive --const wrong --ns Wrong \
        --out "$tmp/WrongClauses.lean" --meta "$tmp/wrong.json"
    if [[ $label == cpu_on_12v ]]; then
        # Reuse the bench point only after rechecking Flat on the rewired board.
        cat >"$tmp/Witness.lean" <<'LEAN'
namespace Clauses.Wrong
theorem flat_sample : Flat sample := Clauses.Drive.flat_sample
theorem consistent : Consistent := Clauses.Drive.consistent
end Clauses.Wrong
LEAN
        python3 -I extract/extract.py checks --meta "$tmp/wrong.json" --proofs "$tmp/Witness.lean" \
            --designs wrong --out "$tmp/Checks.lean"
    fi
    {
        echo 'import ContractBounds'
        echo 'import ClauseProofs'
        cat "$tmp/Wrong.lean"
        sed '/^import /d' "$tmp/WrongClauses.lean"
        if [[ $label == cpu_on_12v ]]; then
            sed '/^import /d' "$tmp/Witness.lean" "$tmp/Checks.lean"
        fi
        echo 'open CohdlVerify Generated Clauses.Wrong'
        cat
    } >"$tmp/WrongCheck.lean"
    python3 -I extract/gate.py tokens "$tmp/WrongCheck.lean"
    (cd lean && lake env lean "$tmp/WrongCheck.lean")
    echo "Verified rejection of $label"
}
(cd lean && lake build ClauseProofs ContractBounds)
sed 's/rails.VDD, cpu.VDD, /rails.VDD, /;s/net VDRV: /net VDRV: cpu.VDD, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire cpu_on_12v <<'LEAN'
example : wrong.netOfPin? (sym! "U2") (sym! "VDD") = some (sym! "VDRV") := by decide +kernel
example : sample.v "VDRV" = 12 ∧ Flat sample ∧ ¬ U2.supply sample :=
  ClauseCheck.Wrong.auto.U2_supply_at_sample
example : design.R9_supplies.Refuted := ClauseCheck.Wrong.auto.design_R9_supplies_refuted
example : rails.logic Clauses.Drive.sample := by
  unfold rails.logic rails.gate rails.divider_parts U4.reference U4.timing U4.installed U5.supply U5.installed
  decide +kernel
LEAN
python3 -I - "$tmp/wrong.json" "$tmp/Checks.lean" <<'PY'
import json, sys
from pathlib import Path
meta = json.loads(Path(sys.argv[1]).read_text())
for clause in ("U2.supply", "design.R9_supplies"):
    plan = next(c["auto"] for c in meta["clauses"] if c["id"] == clause)
    assert plan["origin"]["readings"] == [dict(unit="Voltage", value="12", pins=["U2.VDD"], net="VDRV")]
    assert plan["origin"]["clauses"][-1] == "U2.supply"
# U2.released requires the failing supply. Flat cannot be admitted globally.
assert "theorem composed.U2_supply_refuted" not in Path(sys.argv[2]).read_text()
PY

sed 's/rails.VDRV, u.VDRV, /rails.VDRV, /;s/net VDD: /net VDD: u.VDRV, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire phase_u_on_3v3 <<'LEAN'
example : wrong.netOfPin? (sym! "U7") (sym! "VDD") = some (sym! "VDD") := by decide +kernel
example : rails.gate Clauses.Drive.sample ∧ ¬ u.powered Clauses.Drive.sample ∧
    ¬ U7.drive Clauses.Drive.sample ∧ U9.drive Clauses.Drive.sample ∧ U11.drive Clauses.Drive.sample := by
  unfold rails.gate rails.divider_parts U4.reference U4.timing U4.installed u.powered U7.drive U9.drive U11.drive
    U7.supply U9.supply U11.supply
  decide +kernel
LEAN

# Change exactly one port and preserve the remaining logic rail consumers.
sed 's/encoder.VDD, u.VDD, /encoder.VDD, /;s/net VDRV: /net VDRV: u.VDD, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire amplifier_u_on_12v <<'LEAN'
example : wrong.netOfPin? (sym! "U6") (sym! "VS") = some (sym! "VDRV") := by decide +kernel
example : ¬ u.logic_powered Clauses.Drive.sample ∧ ¬ U6.supply Clauses.Drive.sample ∧
    U8.supply Clauses.Drive.sample ∧ U10.supply Clauses.Drive.sample := by
  unfold u.logic_powered U6.supply U8.supply U10.supply
  decide +kernel
LEAN

sed 's/encoder.VDD, u.VDD, /u.VDD, /;s/net VDRV: /net VDRV: encoder.VDD, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire encoder_on_12v <<'LEAN'
example : wrong.netOfPin? (sym! "U3") (sym! "VCC") = some (sym! "VDRV") := by decide +kernel
example : ¬ encoder.powered Clauses.Drive.sample ∧ ¬ U3.supply Clauses.Drive.sample ∧
    U3.spi Clauses.Drive.sample := by
  unfold encoder.powered U3.supply U3.spi
  decide +kernel
LEAN

cp ../src/main.cohdl "$tmp/project/src/"
sed 's/phy.VCC, phy.VIO, /phy.VCC, /;s/phy.GND, /phy.GND, phy.VIO, /' \
    ../src/interfaces.cohdl >"$tmp/project/src/interfaces.cohdl"
check_miswire can_vio_grounded <<'LEAN'
example : wrong.netOfPin? (sym! "U1") (sym! "VCC") = some (sym! "VDD") ∧
    wrong.netOfPin? (sym! "U1") (sym! "VIO") = some (sym! "GND") := by decide +kernel
example : comm.powered Clauses.Drive.sample ∧ U1.fd Clauses.Drive.sample ∧
    ¬ U1.supply Clauses.Drive.sample ∧ ¬ comm.end_node Clauses.Drive.sample := by
  unfold comm.powered comm.end_node U1.fd U1.supply D1.normal
  decide +kernel
LEAN
cp ../src/interfaces.cohdl "$tmp/project/src/"

# The nominal resistance is unchanged in both cases. Check the failed
# query in Lean and the loss of the explicit consumer in the source report.
check_unavailable() {
    python3 -I - "$tmp/wrong.json" "$@" <<'PY'
import json, sys
path, failed, consumer, reason = sys.argv[1:]
with open(path, encoding="utf-8") as f:
    rows = {c["id"]: c for c in json.load(f)["clauses"]}
for key, why in ((failed, reason), (consumer, failed)):
    row = rows[key]
    if row["obligation"] != "untranslatable" or "auto" in row or why not in row["reason"]:
        raise SystemExit(f"{key}: expected unavailable path, got {row}")
print(f"Verified {failed} blocks {consumer}")
PY
}
sed 's/hall.VCC, pull_cs.A, /hall.VCC, /;s/hall.GND, /hall.GND, pull_cs.A, /' \
    ../src/interfaces.cohdl >"$tmp/project/src/interfaces.cohdl"
check_miswire cs_pulled_to_ground <<'LEAN'
example : wrong.pathResistance? [.pin (sym! "U3") (sym! "CS"), .net (sym! "VDD")]
    (some [sym! "R5"]) = none := by decide +kernel
example : wrong.pathResistance? [.pin (sym! "U3") (sym! "CS"), .net (sym! "GND")]
    (some [sym! "R5"]) = some 10000 := by decide +kernel
LEAN
check_unavailable encoder.angle design.R7_position "expected one fitted resistor"
cp ../src/interfaces.cohdl "$tmp/project/src/"
sed 's/foot.A, mon_c.A, /foot.A, /;s/net DIV: /net DIV: mon_c.A, /' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire loaded_midpoint <<'LEAN'
example : wrong.pathResistance? [.net (sym! "LINK"), .net (sym! "DIV"), .net (sym! "MON")]
    (some [sym! "R3", sym! "R4"]) = none := by decide +kernel
LEAN
check_unavailable design.monitor_path design.R10_protection "loaded series midpoint DIV"
cp ../src/main.cohdl "$tmp/project/src/"

# A different MLCC in the same package still has 10 µF and 10% tolerance.
# Re-attach the exact same project requirement to the new ordering code.
sed 's/passive::C_10u_25V_X5R_0805/LowRated/g;s/CC0805KRX5R8BB106/TEST-10V/g' \
    ../src/devices.cohdl >"$tmp/project/src/devices.cohdl"
cat >>"$tmp/project/src/devices.cohdl" <<'COHDL'

pub part LowRated: passive::MLCC<10uF, 10V, 10%>[C0805] {
    primary { mfr: "Test fixture", mpn: "TEST-10V", footprint: passive::CHIP_0805 }
}
COHDL
sed 's/passive::C_10u_25V_X5R_0805/LowRated/' \
    ../src/supplies.cohdl >"$tmp/project/src/supplies.cohdl"
check_miswire underrated_input_cap <<'LEAN'
example : t.«C17.voltage_rating» = 10 ∧ t.«C17.capacitance» = 1 / 100000 := by decide +kernel
example : ¬ design.R9_supplies Clauses.Drive.sample := by
  have low : ¬ C17.grade Clauses.Drive.sample := by unfold C17.grade; decide +kernel
  simp [design.R9_supplies, rails.capacitors, low]
LEAN

# The baseline uses the choke device labels in the value column. Exercise
# henry-valued netlist reads separately without changing those outputs.
sed '/^pub device L68 {/a\
    spec { inductance: 6.8uH }
/^pub device L22 {/a\
    spec { inductance: 2.2uH }
' ../src/devices.cohdl >"$tmp/project/src/devices.cohdl"
sed '/^    ensures capacitors:/a\
    ensures chokes: l1.inductance == 68uH && l2.inductance == 2.2uH
' ../src/supplies.cohdl >"$tmp/project/src/supplies.cohdl"
check_miswire small_inductor <<'LEAN'
example : t.«L1.inductance» = 68 / 10000000 ∧ t.«L2.inductance» = 22 / 10000000 := by decide +kernel
example : ¬ rails.chokes Clauses.Drive.sample := by unfold rails.chokes; decide +kernel
LEAN
cp ../src/supplies.cohdl "$tmp/project/src/"

# The same fitted resistance with a looser specification invalidates the
# gain budget even though the common-mode limit alone would still hold.
sed 's/tolerance: 1%/tolerance: 5%/;s/WSLP39211L000FEA/TEST-SHUNT-5/' \
    ../src/devices.cohdl >"$tmp/project/src/devices.cohdl"
check_miswire wide_shunt <<'LEAN'
example : t.«R20.tolerance» = 5 ∧ t.«R20.resistance» = 1 / 1000 := by decide +kernel
example : ¬ u.shunt_budget Clauses.Drive.sample ∧ ¬ v.shunt_budget Clauses.Drive.sample ∧
    ¬ w.shunt_budget Clauses.Drive.sample := by
  unfold u.shunt_budget v.shunt_budget w.shunt_budget
  decide +kernel
LEAN
cp ../src/devices.cohdl "$tmp/project/src/"

# Both ARM resistances still match at nominal value. A pair of 5% catalog
# parts invalidates the 0.32 V drop budget under the same three EN loads.
sed 's/inst arm_pull: passive::R_10K_F_0603/inst arm_pull: passive::R_10K_J_0603/;s/inst limit_arm: passive::R_470R_F_0603/inst limit_arm: passive::R_470R_J_0603/' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
check_miswire wide_arm <<'LEAN'
example : t.«R1.tolerance» = 5 ∧ t.«R36.tolerance» = 5 := by decide +kernel
example : design.arm_path Clauses.Drive.sample ∧ ¬ design.arm_drive Clauses.Drive.sample := by
  unfold design.arm_path design.arm_drive
  decide +kernel
LEAN

# Both upper sections are checked, even though their nominal values match.
sed 's/inst grade_b: passive::R_33K2_F_0805/inst grade_b: WideGrade/' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
cat >>"$tmp/project/src/main.cohdl" <<'COHDL'

pub part WideGrade: passive::ChipResistor<33.2kohm, 5%>[R0805] {
    primary { mfr: "Test fixture", mpn: "TEST-33K2-5", footprint: passive::CHIP_0805 }
}
COHDL
check_miswire wide_middle <<'LEAN'
example : t.«R33.tolerance» = 1 ∧ t.«R34.tolerance» = 5 ∧ t.«R35.tolerance» = 1 := by decide +kernel
example : ¬ design.grading_parts Clauses.Drive.sample ∧ design.grading_high Clauses.Drive.sample := by
  unfold design.grading_parts design.grading_high
  decide +kernel
LEAN

sed 's/inst foot: passive::R_10K_F_0603/inst foot: WideMonitor/' \
    ../src/main.cohdl >"$tmp/project/src/main.cohdl"
cat >>"$tmp/project/src/main.cohdl" <<'COHDL'

pub part WideMonitor: passive::ChipResistor<10kohm, 20%>[R0603] {
    primary { mfr: "Test fixture", mpn: "TEST-10K-20", footprint: passive::CHIP_0603 }
}
COHDL
check_miswire wide_monitor <<'LEAN'
example : t.«R7.tolerance» = 20 ∧ t.«R7.resistance» = 10000 := by decide +kernel
example : ¬ design.monitor_headroom Clauses.Drive.sample := by
  unfold design.monitor_headroom
  decide +kernel
LEAN

# Keep the topology and nominal resistance. Only widen the upper arm's
# tolerance, using a fixture MPN so the production catalog stays untouched.
cp ../src/main.cohdl "$tmp/project/src/"
sed 's/inst top: passive::R_453K_F_0603/inst top: WideFeedback/' \
    ../src/supplies.cohdl >"$tmp/project/src/supplies.cohdl"
cat >>"$tmp/project/src/supplies.cohdl" <<'COHDL'

pub part WideFeedback: passive::ChipResistor<453kohm, 5%>[R0603] {
    primary { mfr: "Test fixture", mpn: "TEST-453K-5", footprint: passive::CHIP_0603 }
}
COHDL
check_miswire wide_divider <<'LEAN'
example : t.«R12.tolerance» = 5 ∧ t.«R8.tolerance» = 1 := by decide +kernel
def wide : Obs := { Clauses.Drive.sample with
  v := fun n => if n == "VDRV" then 1275 / 100 else
    if n == "rails::FB" then 1218 / 1000 else Clauses.Drive.sample.v n }
example : design.regulated wide ∧ U4.reference wide ∧ ¬ rails.gate wide := by
  unfold design.regulated rails.feedback_path rails.gate rails.divider_parts U4.reference U4.timing U4.installed
  decide +kernel
LEAN
