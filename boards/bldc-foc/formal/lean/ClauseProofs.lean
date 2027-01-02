import Generated.ClausesDrive

namespace Clauses.Drive
open CohdlVerify

set_option maxHeartbeats 3000000

-- Powered bench point, CAN dominant, PB1 released.
theorem flat_sample : Flat sample := by
  unfold Flat U1.dominant U2.released U4.reference U5.initial design.regulated rails.feedback_path
  decide +kernel

theorem consistent : Consistent := by
  refine ⟨sample, flat_sample, ?_⟩
  unfold Board.operating
  decide +kernel

end Clauses.Drive
