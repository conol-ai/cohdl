/-
T7 — a small power-up / reset transition system, parameterised by facts that are
*computed from the netlist* (`factsOf`), so the same model is instantiated for
rev A and rev B and the difference between them is exactly the extracted facts.

State: the two sources (USB, cell), SYSTEM_SUPPLY, IO_3V3, whether the MCU runs,
the MCU's drive on three control nets (`none` = pad high-impedance), and the two
panel rails PANEL_4V (U8, enabled by PANEL_ENABLE) and PANEL_LOGIC (U10 load
switch from IO_3V3, enabled by PANEL_VCI_ENABLE).

Model assumptions (also listed in formal/README.md):
  A1  SYSTEM_SUPPLY is up iff USB or the cell is present (BQ24073 power path).
  A2  A rail collapses in the same step its supply or enable goes away; rails rise
      only by an explicit event (soft-start), and only if supply and enable are met.
  A3  When the MCU is not running (off, browned out, or in PMU shutdown) its GPIO pads
      are high-impedance: rev-b/README "the HPSYS pads power down with the core".
  A4  An undriven net sits at its pull level; a net with no pull, or pulled both ways,
      is `float` (undetermined).
  A5  Firmware may drive any control pin to any level at any time while running —
      unless a firmware contract is assumed explicitly (`fwOrdered`).
-/
import CohdlVerify.Contracts.Power

namespace CohdlVerify.PowerSeq

open Design (Pull)

/-- Netlist facts the model depends on. -/
structure Facts where
  /-- IO regulator EN and VIN on SYSTEM_SUPPLY -/
  ioEnOnSys : Bool
  /-- MCU VCC on SYSTEM_SUPPLY -/
  mcuOnSys : Bool
  /-- an RT6150B makes PANEL_4V and its EN is PANEL_ENABLE -/
  panelRegOk : Bool
  panelEnPull : Pull
  /-- a TPS22918 switches IO_3V3 onto PANEL_LOGIC, ON = PANEL_VCI_ENABLE -/
  vciSwitchOk : Bool
  vciEnPull : Pull
  touchRstPull : Pull
  deriving DecidableEq, Repr

def pANEL_ENABLE : Sym := sym! "PANEL_ENABLE"
def pANEL_VCI_ENABLE : Sym := sym! "PANEL_VCI_ENABLE"
def tOUCH_RESET : Sym := sym! "TOUCH_RESET"
def pANEL_4V : Sym := sym! "PANEL_4V"
def pANEL_LOGIC : Sym := sym! "PANEL_LOGIC"

/-- Extract the facts from a design. -/
def factsOf (d : Design) : Facts where
  ioEnOnSys := d.ioEnOnSys
  mcuOnSys := match d.refsWithMpn SF32LB52x.mpn with
    | [u] => d.netOfPin? u SF32LB52x.pinVCC == some sysSupply
    | _ => false
  panelRegOk := (d.refsWithMpn RT6150B.mpn).any fun u =>
    d.netOfPin? u RT6150B.pinVOUT == some pANEL_4V && d.netOfPin? u RT6150B.pinEN == some pANEL_ENABLE
  panelEnPull := d.pullOf pANEL_ENABLE
  vciSwitchOk := (d.refsWithMpn TPS22918.mpn).any fun u =>
    d.netOf? u TPS22918.padVIN == some io3v3 && d.netOf? u TPS22918.padON == some pANEL_VCI_ENABLE &&
    d.netOf? u TPS22918.padVOUT == some pANEL_LOGIC
  vciEnPull := d.pullOf pANEL_VCI_ENABLE
  touchRstPull := d.pullOf tOUCH_RESET

inductive Level where
  | low | high | float
  deriving DecidableEq, Repr

/-- A4: level of a control net from the MCU's drive and the net's pull. -/
def level (drv : Option Bool) (p : Pull) : Level :=
  match drv with
  | some true => .high
  | some false => .low
  | none => match p with
    | .down => .low
    | .up => .high
    | .both => .float
    | .none => .float

structure St where
  usb : Bool
  cell : Bool
  sys : Bool
  io : Bool
  mcu : Bool
  panelEnDrv : Option Bool
  vciEnDrv : Option Bool
  touchDrv : Option Bool
  panel4v : Bool
  panelLogic : Bool
  deriving DecidableEq, Repr

def St.off : St := ⟨false, false, false, false, false, none, none, none, false, false⟩

/-- A1–A4: what physics does after every event. -/
def settle (f : Facts) (s : St) : St :=
  let sys := s.usb || s.cell
  let mcu := s.mcu && sys && f.mcuOnSys
  let pe := if mcu then s.panelEnDrv else none
  let ve := if mcu then s.vciEnDrv else none
  let tr := if mcu then s.touchDrv else none
  let io := s.io && sys && f.ioEnOnSys
  { usb := s.usb, cell := s.cell, sys := sys, io := io, mcu := mcu,
    panelEnDrv := pe, vciEnDrv := ve, touchDrv := tr,
    panel4v := s.panel4v && sys && f.panelRegOk && level pe f.panelEnPull == .high,
    panelLogic := s.panelLogic && io && f.vciSwitchOk && level ve f.vciEnPull == .high }

inductive Event where
  | setUsb (b : Bool)
  | setCell (b : Bool)
  /-- IO regulator soft-start completes -/
  | ioRise
  | mcuBoot
  /-- firmware soft-off / PMU shutdown: pads go high-Z (A3) -/
  | mcuShutdown
  | drivePanelEn (v : Option Bool)
  | driveVciEn (v : Option Bool)
  | driveTouch (v : Option Bool)
  | panel4vRise
  | panelLogicRise
  deriving DecidableEq, Repr

def apply (f : Facts) (s : St) : Event → St
  | .setUsb b => settle f { s with usb := b }
  | .setCell b => settle f { s with cell := b }
  | .ioRise => settle f { s with io := true }
  | .mcuBoot => settle f { s with mcu := true }
  | .mcuShutdown => settle f { s with mcu := false, panelEnDrv := none, vciEnDrv := none, touchDrv := none }
  | .drivePanelEn v => settle f { s with panelEnDrv := v }
  | .driveVciEn v => settle f { s with vciEnDrv := v }
  | .driveTouch v => settle f { s with touchDrv := v }
  | .panel4vRise => settle f { s with panel4v := true }
  | .panelLogicRise => settle f { s with panelLogic := true }

/-- Firmware contract (A5 refined): PANEL_ENABLE is driven high only while PANEL_LOGIC
is up, and PANEL_VCI_ENABLE is not released or driven low while PANEL_ENABLE is driven
high. `src/board.rs` brings up "PA11 logic, then PA10 4V". -/
def allowed (fwOrdered : Bool) (s : St) : Event → Bool
  | .drivePanelEn (some true) => !fwOrdered || s.panelLogic
  | .driveVciEn v => !fwOrdered || v == some true || s.panelEnDrv != some true
  | _ => true

inductive Reachable (f : Facts) (fw : Bool) : St → Prop
  | init : Reachable f fw (settle f St.off)
  | step {s : St} (e : Event) : Reachable f fw s → allowed fw s e = true → Reachable f fw (apply f s e)

/-! ### Invariants -/

/-- The level on TOUCH_RESET in state `s`. -/
def touchLevel (f : Facts) (s : St) : Level := level s.touchDrv f.touchRstPull

structure Inv (f : Facts) (s : St) : Prop where
  /-- IO_3V3 only with SYSTEM_SUPPLY -/
  io_sys : s.io = true → s.sys = true
  /-- PANEL_LOGIC only with IO_3V3 (U10 is fed from IO_3V3) -/
  logic_io : s.panelLogic = true → s.io = true
  /-- PANEL_4V only while the MCU runs (PANEL_ENABLE pulled down) -/
  panel4v_mcu : s.panel4v = true → s.mcu = true
  /-- the MCU drives nothing unless it runs -/
  drv_mcu : s.touchDrv ≠ none → s.mcu = true
  /-- **TOUCH_RESET is held low whenever the MCU is not running** -/
  touch_low : s.mcu = false → touchLevel f s = .low
  /-- TOUCH_RESET is never undetermined -/
  touch_det : touchLevel f s ≠ .float

/-- Hypotheses on the facts under which the invariant holds. -/
structure Good (f : Facts) : Prop where
  panel : f.panelEnPull = .down
  touch : f.touchRstPull = .down

/-- Every settled state satisfies the invariant. -/
theorem settle_inv (f : Facts) (hf : Good f) (s : St) : Inv f (settle f s) := by
  obtain ⟨hp, ht⟩ := hf
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [settle]; intro h; simp_all
  · simp only [settle]; intro h; simp_all
  · simp only [settle, hp]
    cases hm : (s.mcu && (s.usb || s.cell) && f.mcuOnSys) <;> simp [level]
  · simp only [settle]
    cases hm : (s.mcu && (s.usb || s.cell) && f.mcuOnSys) <;> simp
  · simp only [settle, touchLevel, ht]
    cases hm : (s.mcu && (s.usb || s.cell) && f.mcuOnSys) <;> simp [level]
  · simp only [settle, touchLevel, ht]
    cases hm : (s.mcu && (s.usb || s.cell) && f.mcuOnSys) <;> simp [level]
    cases s.touchDrv with
    | none => simp
    | some b => cases b <;> simp

/-- Every reachable state is a settled state (the inductive invariant). -/
theorem reachable_settled {f : Facts} {fw : Bool} {s : St} (h : Reachable f fw s) :
    ∃ s', s = settle f s' := by
  cases h with
  | init => exact ⟨_, rfl⟩
  | step e _ _ => cases e <;> exact ⟨_, rfl⟩

/-- **T7 (generic)**: under `Good f`, the invariant holds in every reachable state. -/
theorem inv_reachable (f : Facts) (hf : Good f) (fw : Bool) (s : St) (h : Reachable f fw s) :
    Inv f s := by
  obtain ⟨s', rfl⟩ := reachable_settled h
  exact settle_inv f hf s'

/-! ### Sequencing: PANEL_4V relative to IO_3V3

The display spec's power on/off sequence (§9.2) is a figure that was not transcribed,
so this order is a *design-intent* requirement, not a cited one. The hardware alone
does not enforce it (`Theorems.T7_seq_hw_only_fails`); with the firmware contract
below it holds. -/

/-- What it means for a state to be physically settled, as non-looping implications. -/
structure Settled (f : Facts) (s : St) : Prop where
  mcu : s.mcu = true → (s.usb || s.cell) = true
  pe : s.mcu = false → s.panelEnDrv = none
  ve : s.mcu = false → s.vciEnDrv = none
  io : s.io = true → (s.usb || s.cell) = true ∧ f.ioEnOnSys = true
  pl : s.panelLogic = true → s.io = true ∧ f.vciSwitchOk = true ∧ level s.vciEnDrv f.vciEnPull = .high

theorem settle_settled (f : Facts) (s : St) : Settled f (settle f s) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp only [settle] <;>
    cases s.mcu <;> cases s.usb <;> cases s.cell <;> cases f.mcuOnSys <;> cases f.ioEnOnSys <;> simp_all

theorem reachable_settled' {f : Facts} {fw : Bool} {s : St} (h : Reachable f fw s) : Settled f s := by
  obtain ⟨s', rfl⟩ := reachable_settled h
  exact settle_settled f s'

/-- Inductive invariant: while the MCU drives PANEL_ENABLE high, PANEL_LOGIC is up. -/
theorem drive_needs_logic (f : Facts) (s : St) (h : Reachable f true s) :
    s.panelEnDrv = some true → s.panelLogic = true := by
  induction h with
  | init => simp [settle, St.off]
  | @step s e hr hal ih =>
    have hS := reachable_settled' hr
    obtain ⟨usb, cell, sys, io, mcu, pe, ve, tr, p4, pl⟩ := s
    obtain ⟨hmcu, hpe, hve, hio, hpl⟩ := hS
    simp only at hmcu hpe hve hio hpl ih
    cases e with
    | drivePanelEn v =>
      rcases v with _ | _ | _ <;> simp only [apply, settle, allowed] at hal ⊢ <;>
        cases mcu <;> cases usb <;> cases cell <;> cases f.mcuOnSys <;> simp_all
    | driveVciEn v =>
      rcases v with _ | _ | _ <;> simp only [apply, settle, allowed] at hal ⊢ <;>
        cases mcu <;> cases usb <;> cases cell <;> cases f.mcuOnSys <;> simp_all [level]
    | _ =>
      simp only [apply, settle, allowed] at hal ⊢ <;>
        cases mcu <;> cases usb <;> cases cell <;> cases f.mcuOnSys <;> simp_all <;>
        first
        | (rename_i v; cases v <;> simp_all [level])
        | (cases ve <;> simp_all [level])
        | (intro h; simp_all)
        | skip

/-- **T7 sequencing (with the firmware contract)**: PANEL_4V is never up without
PANEL_LOGIC, hence (Inv.logic_io) never without IO_3V3. -/
theorem panel4v_after_io (f : Facts) (hf : Good f) (s : St) (h : Reachable f true s) :
    s.panel4v = true → s.panelLogic = true ∧ s.io = true := by
  intro h4
  have hinv := inv_reachable f hf true s h
  obtain ⟨s', rfl⟩ := reachable_settled h
  have hpe : (settle f s').panelEnDrv = some true := by
    revert h4; simp only [settle, hf.panel]
    cases (if s'.mcu && (s'.usb || s'.cell) && f.mcuOnSys then s'.panelEnDrv else none) with
    | none => simp [level]
    | some b => cases b <;> simp [level]
  have hl := drive_needs_logic f _ h hpe
  exact ⟨hl, hinv.logic_io hl⟩

end CohdlVerify.PowerSeq
