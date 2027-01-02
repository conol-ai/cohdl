import ClauseCheck

namespace Feedback
open CohdlVerify Clauses.RevB Generated
open ClauseCheck.RevB.auto

-- R42 has the same grade as R37 but is on the feedback divider.
-- Neither the order of the two terminals nor the grade identifies a part.
private def isetPins : List PathTerminal :=
  [.pin (sym! "U6") (sym! "ISET"), .pin (sym! "U6") (sym! "VSS")]

set_option maxHeartbeats 3000000 in
theorem programming_path :
    revB.pathTolerance? selectedSpecs isetPins (sym! "R37") = some 1 ∧
    revB.pathTolerance? selectedSpecs isetPins.reverse (sym! "R37") = some 1 ∧
    revB.specValue? selectedSpecs (sym! "R42") (sym! "tolerance") (sym! "Tolerance") = some 1 ∧
    revB.pathTolerance? selectedSpecs isetPins (sym! "R42") = none ∧
    U6.R_ISET_MIN = 3564 ∧ U6.R_ISET_MAX = 3636 ∧ U6.I_CHG_MAX 975 = 325/1188 := by
  decide +kernel

-- Independently reject a 300 mA sourcing observation at both levels.
private def excessive : Obs := { sample with i := fun r p =>
  if r == "U6" && p == "BAT" then -3 / 10 else sample.i r p }

theorem charge_limit_exceeded : ¬ power.charge_current_bound excessive := by
  unfold power.charge_current_bound
  decide +kernel

theorem device_limit_exceeded : ¬ U6.charge_current excessive :=
  fun h => charge_limit_exceeded (power_charge_current_bound_proved excessive h)

-- Keep the conditional board result independent of the powered sample.
theorem io_from_feedback (o : Obs) (mode : design.regulated o) (fb : U7.reference o) :
    o.v "IO_3V3" ≤ 18 / 5 :=
  (design_io_3v3_abs_max_proved o ⟨mode,
    power_io_upper_proved o ⟨power_io_divider_proved o mode, fb⟩⟩).2

-- Check that the exact resistors used in the source relation are on the
-- reviewed nets, including their orientation in the divider.
set_option maxHeartbeats 3000000 in
theorem divider_parts :
    (revB.resistorsBetween (sym! "IO_3V3") (sym! "power::IO_FB")).map (·.refId) = [sym! "R42"] ∧
    (revB.resistorsBetween (sym! "power::IO_FB") (sym! "GND")).map (·.refId) = [sym! "R43"] := by
  decide +kernel

-- Freeze the two assumptions independently of the generated declarations.
-- In particular a direct assumption of the target limit must fail this check.
theorem divider_model (o : Obs) : design.regulated o ↔
    o.v "power::IO_FB" * (1 + 1000000 * (100 - 1) / (180000 * (100 + 1))) ≤ o.v "IO_3V3" ∧
    o.v "IO_3V3" ≤ o.v "power::IO_FB" * (1 + 1000000 * (100 + 1) / (180000 * (100 - 1))) :=
  Iff.rfl

theorem reference_model (o : Obs) : U7.reference o ↔
    99 / 200 ≤ o.v "power::IO_FB" ∧ o.v "power::IO_FB" ≤ 101 / 200 := Iff.rfl

-- At nominal feedback the generated point changes only the output.
-- The same point meets the absolute limit and exceeds the operating limit.
theorem generated_corner :
    let o := design_io_3v3_recommended_observation
    Flat o ∧ o.v "power::IO_FB" = 1 / 2 ∧ o.v "IO_3V3" = 5941 / 1782 ∧
    design.io_3v3_abs_max o ∧ ¬ design.io_3v3_recommended o := by
  have witness := design_io_3v3_recommended_at_sample
  refine ⟨witness.2.1, by decide +kernel, witness.1.1, ?_, witness.2.2⟩
  unfold design.io_3v3_abs_max power.io_upper power.io_parts U7.reference
  decide +kernel

-- A permitted observation can exceed the recommended 3.3 V limit.
private def high : Obs :=
  ⟨fun n => match n with
    | "power::IO_FB" => 101 / 200
    | "power::PANEL_FB" => 1 / 2
    | "IO_3V3" => 84 / 25
    | _ => 5,
   fun _ pin => if pin == "TS" then -75 / 1000000 else -1 / 5⟩

theorem above_recommended :
    Flat high ∧ high.v "power::IO_FB" = 101 / 200 ∧ high.v "IO_3V3" = 84 / 25 ∧
    design.io_3v3_abs_max high ∧ ¬ (high.v "IO_3V3" ≤ 33 / 10) := by
  constructor
  · refine ⟨⟨797, by decide, by decide, ?_⟩, ?_⟩ <;>
      simp only [high, U6.I_CHG_MAX, U6.R_ISET_MIN, U6.ts_bias, U7.reference, U8.reference,
        design.usb_vbus, design.regulated, power.io_divider] <;> decide +kernel
  · unfold design.io_3v3_abs_max power.io_upper power.io_parts U7.reference
    decide +kernel

end Feedback
