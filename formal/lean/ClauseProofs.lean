/-
ClauseProofs — hand-written Lean proofs of the obligations generated from the
CoHDL source clauses of the rev-b copy (`formal/poc/rev-b`).

The *statements* (`….Proved`, `….Refuted`, `….Defined`, `….Holds d`) live in the
generated `Generated/ClausesRevB.lean`; nothing here restates them. The generated
`ClauseCheck.lean` re-ascribes every theorem below to its generated statement, and
`formal/extract/report.py` derives each clause's verdict from which of those
ascriptions the kernel accepted. A clause with no theorem here is `unknown`.
-/
import Generated.ClausesRevB
import Generated.RevA
import Generated.RevBPcb

namespace Clauses.RevB
open CohdlVerify

private theorem div_mono_num {a b r : Rat} (h : a ≤ b) (hr : 0 < r) : a / r ≤ b / r := by
  rw [Rat.div_def, Rat.div_def]
  exact Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt (Rat.inv_pos.mpr hr))

/-! ## Value clauses -/

/-- A scenario every trusted clause admits: USB at 5 V, 75 µA into every pin
(inside the TS bias band, and below the smallest charge current). -/
def o₀ : Obs := ⟨fun _ => 5, fun _ _ => 75 / 1000000⟩

theorem flat_o₀ : Flat o₀ := by
  refine ⟨⟨797, by decide, by decide, ?_⟩, ?_, ?_⟩ <;>
    simp only [o₀, «U6».«I_CHG», «U6».«ts_bias», «design».«usb_vbus»] <;> decide +kernel

theorem consistent : Consistent := ⟨o₀, flat_o₀⟩

theorem «U6».«I_CHG».defined : «U6».«I_CHG».Defined := by
  unfold «U6».«I_CHG».Defined; decide +kernel

theorem «U6».«iset_range».proved : «U6».«iset_range».Proved := fun _ _ => by
  unfold «U6».«iset_range»; decide +kernel

/-- Discharged at the use site: the Power port VBUS *is* the design net USB_VBUS
(bindings), so the design's environment assumption is exactly the obligation. -/
theorem «power».«usb_supply».proved : «power».«usb_supply».Proved := fun _ h => h

theorem «power».«iset_from_r_iset».proved : «power».«iset_from_r_iset».Proved := fun _ _ => by
  unfold «power».«iset_from_r_iset»; decide +kernel

theorem «power».«charger_iset_range».proved : «power».«charger_iset_range».Proved := fun _ _ => by
  unfold «power».«charger_iset_range» «U6».«iset_range»; decide +kernel

theorem «power».«charge_rate».proved : «power».«charge_rate».Proved := fun _ _ => by
  unfold «power».«charge_rate» «U6».«I_CHG»; decide +kernel

/-- T1r: a K_ISET = 975 A·Ω part (admitted by the datasheet clause) charges at
975 / 3600 A ≈ 270.8 mA > 250 mA — in a scenario that satisfies every trusted clause. -/
theorem «power».«charge_rate_robust».refuted : «power».«charge_rate_robust».Refuted :=
  ⟨o₀, flat_o₀, fun h => absurd (h 975 (by decide) (by decide)) (by
    unfold «U6».«I_CHG»; decide +kernel)⟩

/-- From the datasheet clause: BAT.current ≤ K / R for some K ≤ 975, and
975 / 3600 A ≈ 270.8 mA ≤ 275 mA. -/
theorem «power».«charge_current_bound».proved : «power».«charge_current_bound».Proved := by
  intro o h
  obtain ⟨_, ⟨k, _, hk, hi⟩, _⟩ := h
  unfold «power».«charge_current_bound»
  unfold «U6».«I_CHG» at hi
  have h1 : k / t.«U6.ISET.resistance» ≤ 975 / t.«U6.ISET.resistance» :=
    div_mono_num hk (by decide +kernel)
  exact Rat.le_trans hi (Rat.le_trans h1 (by decide +kernel))

theorem «design».«charge_current_0_5C».proved : «design».«charge_current_0_5C».Proved :=
  fun _ h => h.2

theorem «design».«charge_current_limit».proved : «design».«charge_current_limit».Proved :=
  fun _ h => h.2

theorem «design».«charge_rate_robust».refuted : «design».«charge_rate_robust».Refuted :=
  ⟨o₀, flat_o₀, fun h => absurd (h 975 (by decide) (by decide)) (by
    unfold «U6».«I_CHG»; decide +kernel)⟩

-- `design.io_3v3_abs_max` has no theorem: no clause in source constrains
-- IO_3V3.voltage (the regulator's output is a hand-written Lean contract in
-- round 1, not a source clause), so it is neither provable nor refutable here.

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
