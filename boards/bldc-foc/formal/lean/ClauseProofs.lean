import Generated.ClausesDrive

namespace Clauses.Drive
open CohdlVerify

set_option maxHeartbeats 3000000

-- Powered bench point, CAN dominant, PB1 released.
def sample : Obs :=
  ⟨fun n => match n with
    | "VIN" => 48
    | "LINK" => 47
    | "VDD" => 33 / 10
    | "VDRV" => 12
    | "rails::FB" => 6 / 5
    | _ => 0,
   fun ref pin => if ref == "U1" && pin == "VCC" then 1 / 20 else 0⟩

theorem consistent : Consistent := by
  refine ⟨sample, ?_⟩
  unfold Flat U1.dominant U2.released U4.reference U5.initial Board.operating
  decide +kernel

theorem «U2».«supply».proved : U2.supply.Proved := by
  intro _ _ v lo hi
  exact ⟨Rat.le_trans (by decide +kernel) lo, Rat.le_trans hi (by decide +kernel)⟩

theorem «U1».«fd».proved : U1.fd.Proved := fun _ _ => by
  unfold U1.fd
  decide +kernel

theorem «D1».«normal».proved : D1.normal.Proved := fun _ _ => by
  unfold D1.normal
  decide +kernel

theorem «D2».«blocking».proved : D2.blocking.Proved := fun _ _ => by
  unfold D2.blocking
  decide +kernel

theorem «D3».«standby».proved : D3.standby.Proved := fun _ _ => by
  unfold D3.standby
  decide +kernel

theorem «D4».«standby».proved : D4.standby.Proved := fun _ _ => by
  unfold D4.standby
  decide +kernel

theorem «D5».«standby».proved : D5.standby.Proved := fun _ _ => by
  unfold D5.standby
  decide +kernel

theorem «U5».«supply».proved : U5.supply.Proved := fun _ _ => by
  unfold U5.supply
  decide +kernel

theorem «U3».«spi».proved : U3.spi.Proved := fun _ _ => by
  unfold U3.spi
  decide +kernel

theorem «U4».«timing».proved : U4.timing.Proved := fun _ _ => by
  unfold U4.timing
  decide +kernel

theorem «U6».«input_range».proved : U6.input_range.Proved := fun _ _ => by
  unfold U6.input_range
  decide +kernel

theorem «U8».«input_range».proved : U8.input_range.Proved := fun _ _ => by
  unfold U8.input_range
  decide +kernel

theorem «U10».«input_range».proved : U10.input_range.Proved := fun _ _ => by
  unfold U10.input_range
  decide +kernel

theorem «U7».«drive».proved : U7.drive.Proved := fun _ _ => by
  unfold U7.drive
  decide +kernel

theorem «U9».«drive».proved : U9.drive.Proved := fun _ _ => by
  unfold U9.drive
  decide +kernel

theorem «U11».«drive».proved : U11.drive.Proved := fun _ _ => by
  unfold U11.drive
  decide +kernel

theorem «Q1».«stress».proved : Q1.stress.Proved := fun _ _ => by
  unfold Q1.stress
  decide +kernel

theorem «Q2».«stress».proved : Q2.stress.Proved := fun _ _ => by
  unfold Q2.stress
  decide +kernel

theorem «Q3».«stress».proved : Q3.stress.Proved := fun _ _ => by
  unfold Q3.stress
  decide +kernel

theorem «Q4».«stress».proved : Q4.stress.Proved := fun _ _ => by
  unfold Q4.stress
  decide +kernel

theorem «Q5».«stress».proved : Q5.stress.Proved := fun _ _ => by
  unfold Q5.stress
  decide +kernel

theorem «Q6».«stress».proved : Q6.stress.Proved := fun _ _ => by
  unfold Q6.stress
  decide +kernel

theorem «comm».«end_node».proved : comm.end_node.Proved := fun _ h => by
  unfold comm.end_node U1.fd D1.normal
  exact ⟨by decide +kernel, Rat.le_trans h (by decide +kernel)⟩

theorem «encoder».«angle».proved : encoder.angle.Proved := fun _ _ => by
  unfold encoder.angle U3.spi
  decide +kernel

theorem «u».«bridge».proved : u.bridge.Proved := fun _ _ => by
  unfold u.bridge U7.drive Q1.stress Q2.stress
  decide +kernel

theorem «v».«bridge».proved : v.bridge.Proved := fun _ _ => by
  unfold v.bridge U9.drive Q3.stress Q4.stress
  decide +kernel

theorem «w».«bridge».proved : w.bridge.Proved := fun _ _ => by
  unfold w.bridge U11.drive Q5.stress Q6.stress
  decide +kernel

theorem «u».«measurement».proved : u.measurement.Proved := fun _ _ => by
  unfold u.measurement U6.input_range
  refine ⟨by decide +kernel, ?_⟩
  intro phase lo hi
  constructor
  · refine Rat.le_trans ?_ (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right lo ?_))
    all_goals decide +kernel
  · refine Rat.le_trans (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right hi ?_)) ?_
    all_goals decide +kernel

theorem «v».«measurement».proved : v.measurement.Proved := fun _ _ => by
  unfold v.measurement U8.input_range
  refine ⟨by decide +kernel, ?_⟩
  intro phase lo hi
  constructor
  · refine Rat.le_trans ?_ (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right lo ?_))
    all_goals decide +kernel
  · refine Rat.le_trans (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right hi ?_)) ?_
    all_goals decide +kernel

theorem «w».«measurement».proved : w.measurement.Proved := fun _ _ => by
  unfold w.measurement U10.input_range
  refine ⟨by decide +kernel, ?_⟩
  intro phase lo hi
  constructor
  · refine Rat.le_trans ?_ (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right lo ?_))
    all_goals decide +kernel
  · refine Rat.le_trans (Rat.add_le_add_left.mpr (Rat.mul_le_mul_of_nonneg_right hi ?_)) ?_
    all_goals decide +kernel

theorem «u».«dissipation».proved : u.dissipation.Proved := fun _ _ => by
  unfold u.dissipation
  decide +kernel

theorem «v».«dissipation».proved : v.dissipation.Proved := fun _ _ => by
  unfold v.dissipation
  decide +kernel

theorem «w».«dissipation».proved : w.dissipation.Proved := fun _ _ => by
  unfold w.dissipation
  decide +kernel

theorem «rails».«gate».proved : rails.gate.Proved := by
  intro _ h
  refine ⟨⟨⟨h.1, ?_⟩, ?_⟩, ?_⟩
  · unfold U4.timing
    decide +kernel
  · refine Rat.le_trans ?_ (Rat.mul_le_mul_of_nonneg_right h.1.1 ?_)
    all_goals decide +kernel
  · refine Rat.le_trans (Rat.mul_le_mul_of_nonneg_right h.1.2 ?_) ?_
    all_goals decide +kernel

theorem «rails».«logic».proved : rails.logic.Proved := by
  intro o h
  exact ⟨U5.supply.proved o h, Rat.le_trans (by decide +kernel) h.2.1, Rat.le_trans h.2.2 (by decide +kernel)⟩

theorem «design».«R1_bus».proved : design.R1_bus.Proved := by
  intro _ _
  refine ⟨by decide +kernel, ?_⟩
  intro vin lo hi
  refine ⟨⟨⟨⟨Rat.le_sub_iff.mpr (Rat.le_trans ?_ lo), by decide +kernel⟩, ?_⟩, by decide +kernel⟩, by decide +kernel⟩
  · decide +kernel
  · exact Rat.not_le.mp fun h => absurd (Rat.le_trans h hi) (by decide +kernel)

theorem «design».«R2_continuous».proved : design.R2_continuous.Proved := fun _ _ => by
  intro link lo _
  constructor <;> refine Rat.le_trans ?_ (Rat.mul_le_mul_of_nonneg_right lo ?_)
  all_goals decide +kernel

theorem «design».«R3_peak».proved : design.R3_peak.Proved := fun _ _ => by
  intro link lo _
  constructor <;> refine Rat.le_trans ?_ (Rat.mul_le_mul_of_nonneg_right lo ?_)
  all_goals decide +kernel

theorem «design».«R4_bridge».proved : design.R4_bridge.Proved := by
  intro _ h
  obtain ⟨_, gates, a, b, c⟩ := h
  exact ⟨⟨⟨gates, a⟩, b⟩, c⟩

theorem «design».«R5_blanking».proved : design.R5_blanking.Proved := by
  intro o h
  refine ⟨⟨⟨?_, by decide +kernel⟩, by decide +kernel⟩, by decide +kernel⟩
  rw [Rat.sub_eq_add_neg]
  refine Rat.le_trans (Rat.mul_le_mul_of_nonneg_right
    (Rat.add_le_add_left.mpr (Rat.neg_le_neg h.1)) ?_) ?_
  all_goals decide +kernel

theorem «design».«R6_feedback».proved : design.R6_feedback.Proved := by
  intro _ h
  obtain ⟨_, a, b, c⟩ := h
  exact ⟨⟨a, b⟩, c⟩

theorem «design».«R7_position».proved : design.R7_position.Proved := fun _ h => h.2

theorem «design».«R8_can_fd».proved : design.R8_can_fd.Proved :=
  fun _ h => ⟨h.2, by decide +kernel⟩

theorem «design».«R9_supplies».proved : design.R9_supplies.Proved := by
  intro o h
  refine ⟨⟨⟨⟨⟨⟨h.2, U2.supply.proved o h.1⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩
  all_goals decide +kernel

theorem «design».«R10_protection».proved : design.R10_protection.Proved := by
  intro _ h
  obtain ⟨_, gates, a, b, c⟩ := h
  unfold design.R10_protection D2.blocking D3.standby D4.standby D5.standby
  exact ⟨⟨⟨⟨by decide +kernel, gates⟩, a⟩, b⟩, c⟩

theorem «design».«R11_thermal».proved : design.R11_thermal.Proved := by
  intro _ h
  obtain ⟨_, a, b, c⟩ := h
  refine ⟨⟨⟨⟨⟨⟨⟨a, b⟩, c⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩, ?_⟩
  all_goals decide +kernel

namespace seq.«startup»

theorem wiring_drive : wiring Generated.drive = true := by decide +kernel
theorem pulled : pullsOf Generated.drive = [Seq.low] := by decide +kernel

theorem certificate : ∀ i ∈ [reset_off, armed_powered], Seq.Holds (model [Seq.low]) [] i :=
  Seq.holds_of_reach _ _ _ (by decide +kernel)

theorem «reset_off».holds_drive : reset_off.Holds Generated.drive := by
  unfold reset_off.Holds
  rw [pulled]
  exact certificate _ (by decide)

theorem «armed_powered».holds_drive : armed_powered.Holds Generated.drive := by
  unfold armed_powered.Holds
  rw [pulled]
  exact certificate _ (by decide)

end seq.«startup»
end Clauses.Drive
