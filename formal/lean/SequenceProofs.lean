import Generated.ClausesRevB
import Generated.RevA
import Generated.RevBPcb

namespace Clauses.RevB
open CohdlVerify

/-! ## sequence `power_up` -/

namespace seq.«power_up»

theorem pulls_revB : pullsOf Generated.revB = [Seq.low, Seq.low, Seq.low] := by decide +kernel
theorem pulls_revBPcb : pullsOf Generated.revBPcb = [Seq.low, Seq.low, Seq.low] := by decide +kernel
/-- Rev A has no pull on TOUCH_RESET (released level: float). -/
theorem pulls_revA : pullsOf Generated.revA = [Seq.low, Seq.low, Seq.float] := by decide +kernel

theorem wiring_revB : wiring Generated.revB = true := by decide +kernel
theorem wiring_revBPcb : wiring Generated.revBPcb = true := by decide +kernel
theorem wiring_revA : wiring Generated.revA = true := by decide +kernel

/-- The hardware-only invariants (no `under`). -/
def hw : List Seq.BExp :=
  [«io_needs_sys», «logic_needs_io», «panel4v_needs_mcu», «touch_drive_needs_mcu»,
   «touch_reset_low», «touch_reset_determined»]
def hwA : List Seq.BExp :=
  [«io_needs_sys», «logic_needs_io», «panel4v_needs_mcu», «touch_drive_needs_mcu»]
def fw : List Nat := [0, 1]

/-- One kernel-computed certificate per (pulls, assumption set). -/
theorem cert_hw_B : ∀ i ∈ hw, Seq.Holds (model [Seq.low, Seq.low, Seq.low]) [] i :=
  Seq.holds_of_reach _ _ _ (by decide +kernel)
theorem cert_fw_B : ∀ i ∈ [«panel4v_after_io»], Seq.Holds (model [Seq.low, Seq.low, Seq.low]) fw i :=
  Seq.holds_of_reach _ _ _ (by decide +kernel)
theorem cert_hw_A : ∀ i ∈ hwA, Seq.Holds (model [Seq.low, Seq.low, Seq.float]) [] i :=
  Seq.holds_of_reach _ _ _ (by decide +kernel)
theorem cert_fw_A : ∀ i ∈ [«panel4v_after_io»], Seq.Holds (model [Seq.low, Seq.low, Seq.float]) fw i :=
  Seq.holds_of_reach _ _ _ (by decide +kernel)

theorem «io_needs_sys».holds_revB : «io_needs_sys».Holds Generated.revB := by
  unfold «io_needs_sys».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «logic_needs_io».holds_revB : «logic_needs_io».Holds Generated.revB := by
  unfold «logic_needs_io».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «panel4v_needs_mcu».holds_revB : «panel4v_needs_mcu».Holds Generated.revB := by
  unfold «panel4v_needs_mcu».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «touch_drive_needs_mcu».holds_revB : «touch_drive_needs_mcu».Holds Generated.revB := by
  unfold «touch_drive_needs_mcu».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «touch_reset_low».holds_revB : «touch_reset_low».Holds Generated.revB := by
  unfold «touch_reset_low».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «touch_reset_determined».holds_revB : «touch_reset_determined».Holds Generated.revB := by
  unfold «touch_reset_determined».Holds; rw [pulls_revB]; exact cert_hw_B _ (by decide)

theorem «panel4v_after_io».holds_revB : «panel4v_after_io».Holds Generated.revB := by
  unfold «panel4v_after_io».Holds; rw [pulls_revB]; exact cert_fw_B _ (by decide)

theorem «io_needs_sys».holds_revBPcb : «io_needs_sys».Holds Generated.revBPcb := by
  unfold «io_needs_sys».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «logic_needs_io».holds_revBPcb : «logic_needs_io».Holds Generated.revBPcb := by
  unfold «logic_needs_io».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «panel4v_needs_mcu».holds_revBPcb : «panel4v_needs_mcu».Holds Generated.revBPcb := by
  unfold «panel4v_needs_mcu».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «touch_drive_needs_mcu».holds_revBPcb : «touch_drive_needs_mcu».Holds Generated.revBPcb := by
  unfold «touch_drive_needs_mcu».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «touch_reset_low».holds_revBPcb : «touch_reset_low».Holds Generated.revBPcb := by
  unfold «touch_reset_low».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «touch_reset_determined».holds_revBPcb : «touch_reset_determined».Holds Generated.revBPcb := by
  unfold «touch_reset_determined».Holds; rw [pulls_revBPcb]; exact cert_hw_B _ (by decide)

theorem «panel4v_after_io».holds_revBPcb : «panel4v_after_io».Holds Generated.revBPcb := by
  unfold «panel4v_after_io».Holds; rw [pulls_revBPcb]; exact cert_fw_B _ (by decide)

theorem «io_needs_sys».holds_revA : «io_needs_sys».Holds Generated.revA := by
  unfold «io_needs_sys».Holds; rw [pulls_revA]; exact cert_hw_A _ (by decide)

theorem «logic_needs_io».holds_revA : «logic_needs_io».Holds Generated.revA := by
  unfold «logic_needs_io».Holds; rw [pulls_revA]; exact cert_hw_A _ (by decide)

theorem «panel4v_needs_mcu».holds_revA : «panel4v_needs_mcu».Holds Generated.revA := by
  unfold «panel4v_needs_mcu».Holds; rw [pulls_revA]; exact cert_hw_A _ (by decide)

theorem «touch_drive_needs_mcu».holds_revA : «touch_drive_needs_mcu».Holds Generated.revA := by
  unfold «touch_drive_needs_mcu».Holds; rw [pulls_revA]; exact cert_hw_A _ (by decide)

theorem «panel4v_after_io».holds_revA : «panel4v_after_io».Holds Generated.revA := by
  unfold «panel4v_after_io».Holds; rw [pulls_revA]; exact cert_fw_A _ (by decide)

/-- Cell in, MCU boots and drives PANEL_ENABLE high before PANEL_LOGIC: PANEL_4V rises alone. -/
theorem «panel4v_after_logic_hw».fails_revB : ¬ «panel4v_after_logic_hw».Holds Generated.revB := by
  unfold «panel4v_after_logic_hw».Holds; rw [pulls_revB]
  exact Seq.refute_of_trace _ _ _ [.setIn i.«CELL» true, .boot i.«mcu», .drive n.«PANEL_ENABLE» Seq.high, .rise i.«PANEL_4V»] (by decide +kernel)

/-- Cell in, MCU boots and drives PANEL_ENABLE high before PANEL_LOGIC: PANEL_4V rises alone. -/
theorem «panel4v_after_logic_hw».fails_revBPcb : ¬ «panel4v_after_logic_hw».Holds Generated.revBPcb := by
  unfold «panel4v_after_logic_hw».Holds; rw [pulls_revBPcb]
  exact Seq.refute_of_trace _ _ _ [.setIn i.«CELL» true, .boot i.«mcu», .drive n.«PANEL_ENABLE» Seq.high, .rise i.«PANEL_4V»] (by decide +kernel)

/-- Cell in, MCU boots and drives PANEL_ENABLE high before PANEL_LOGIC: PANEL_4V rises alone. -/
theorem «panel4v_after_logic_hw».fails_revA : ¬ «panel4v_after_logic_hw».Holds Generated.revA := by
  unfold «panel4v_after_logic_hw».Holds; rw [pulls_revA]
  exact Seq.refute_of_trace _ _ _ [.setIn i.«CELL» true, .boot i.«mcu», .drive n.«PANEL_ENABLE» Seq.high, .rise i.«PANEL_4V»] (by decide +kernel)

/-- Rev A: cell in, IO_3V3 up, MCU not running — TOUCH_RESET has no pull and floats. -/
theorem «touch_reset_low».fails_revA : ¬ «touch_reset_low».Holds Generated.revA := by
  unfold «touch_reset_low».Holds; rw [pulls_revA]
  exact Seq.refute_of_trace _ _ _ [.setIn i.«CELL» true, .rise i.«IO_3V3»] (by decide +kernel)

/-- Rev A: cell in, IO_3V3 up, MCU not running — TOUCH_RESET has no pull and floats. -/
theorem «touch_reset_determined».fails_revA : ¬ «touch_reset_determined».Holds Generated.revA := by
  unfold «touch_reset_determined».Holds; rw [pulls_revA]
  exact Seq.refute_of_trace _ _ _ [.setIn i.«CELL» true, .rise i.«IO_3V3»] (by decide +kernel)

end seq.«power_up»
end Clauses.RevB
