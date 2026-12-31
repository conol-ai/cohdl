import Generated.ClausesDrive

namespace Clauses.Drive
open CohdlVerify

set_option maxHeartbeats 3000000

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
