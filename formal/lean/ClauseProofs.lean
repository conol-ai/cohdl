/-
Hand-written consistency proof for the Rev B
source contracts. ClauseCheck re-ascribes the witnesses and generates the
arithmetic evidence under the hypotheses of each obligation. The board
report consumes the kernel audit of those local and composed statements.
-/
import Generated.ClausesRevB

namespace Clauses.RevB
open CohdlVerify

/-! ## Value clauses -/

/-- USB at 5 V. Current sourced by U6 is negative in the pin convention. -/
theorem flat_sample : Flat sample := by
  refine ⟨⟨797, by decide, by decide, ?_⟩, ?_⟩ <;>
    simp only [sample, U6.I_CHG_MAX, U6.R_ISET_MIN, U6.ts_bias, U7.reference, U8.reference,
      design.usb_vbus, design.regulated, power.io_divider] <;> decide +kernel

theorem consistent : Consistent := ⟨sample, flat_sample⟩

end Clauses.RevB
