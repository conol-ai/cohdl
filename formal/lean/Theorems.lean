/-
Requirement theorems for OpenWalkieTalkie rev A (r6 released PCB) and rev B
(CoHDL 0.9.0 build of rev-b/source/main; cross-checked on the released rev B PCB).

Convention: a requirement is a `def Tn … : Prop`. For each board either the
requirement is proved, or its negation is proved — so a failing requirement is a
kernel-checked counterexample, not the absence of a proof. `*_witness` theorems pin
the concrete numbers the report quotes.

Proof method: `decide +kernel` (kernel evaluation of the computable query; it adds
no axiom beyond Lean's standard three, which `Rat` itself uses), plus ordinary
tactic proofs for the contract-quantified and transition-system statements.
No `sorry`, no `axiom`, no `native_decide` — `check.sh` enforces this.
-/
-- Round 1 is independent of the source-clause and sequence backends.
import CohdlVerify.PowerSeq
import CohdlVerify.Contracts.Cell
import Generated.RevA
import Generated.RevB
import Generated.RevBPcb
import Generated.FwHwA
import Generated.FwHwB

-- Avoid retaining multiple large netlist reductions concurrently.
set_option Elab.async false

namespace Theorems
open CohdlVerify Generated

/-! ## 0. Trust links between the generated numbers and their strings -/

theorem symbols_revA : symOk revASymbols = true := by decide +kernel
theorem symbols_revB : symOk revBSymbols = true := by decide +kernel
theorem symbols_revBPcb : symOk revBPcbSymbols = true := by decide +kernel
theorem symbols_fwHwA : symOk fwHwASymbols = true := by decide +kernel
theorem symbols_fwHwB : symOk fwHwBSymbols = true := by decide +kernel
/-- The `sym!` macro agrees with the kernel's `sym`. -/
theorem sym_macro_ok : sym! "TOUCH_RESET" = sym "TOUCH_RESET" ∧ sym! "PA01" = sym "PA01" := by
  decide +kernel

/-! ## S. Generic sanity -/

/-- Every net has a node; designators and net names are unique; every node names a
part; no pad sits on two nets. -/
abbrev Sane (d : Design) : Prop :=
  d.netsNonEmpty = true ∧ d.refsUnique = true ∧ d.netNamesUnique = true ∧
  d.nodesResolve = true ∧ d.padsSingleNet = true

theorem S_revA : Sane revA := by decide +kernel
theorem S_revB : Sane revB := by decide +kernel
theorem S_revBPcb : Sane revBPcb := by decide +kernel

/-- The `Power` subdesign contract holds on all three extractions. -/
theorem Power_revA : PowerContract revA :=
  ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel⟩
theorem Power_revB : PowerContract revB :=
  ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel⟩
theorem Power_revBPcb : PowerContract revBPcb :=
  ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel⟩

/-! ## T1. Charge current ≤ 0.5 C -/

/-- **T1** (the requirement as written: the README's typical-device arithmetic
I_CHG = 890 / R_ISET): the typical BQ24073 charges the pack at ≤ 0.5 C. -/
abbrev T1 (d : Design) (p : Cell.Pack) : Prop :=
  (match d.isetOhms? with
   | some r => decide (BQ24073.typical.ichg r ≤ Cell.halfC p)
   | none => false) = true

theorem T1_revB : T1 revB Cell.revBPack := by decide +kernel
theorem T1_revBPcb : T1 revBPcb Cell.revBPack := by decide +kernel
theorem T1_revA_fails : ¬ T1 revA Cell.revAPack := by decide +kernel

/-- Rev A counterexample: R37 = 2.55 kΩ, I_CHG = 890 / 2550 A ≈ 349.02 mA > 250 mA. -/
theorem T1_revA_witness :
    revA.isetOhms? = some 2550 ∧ BQ24073.typical.ichg 2550 = 89 / 255 ∧
    ¬ ((89 / 255 : Rat) ≤ 1 / 4) := by decide +kernel
/-- Rev B: R37 = 3.6 kΩ, I_CHG = 890 / 3600 A ≈ 247.22 mA ≤ 250 mA. -/
theorem T1_revB_witness :
    revB.isetOhms? = some 3600 ∧ BQ24073.typical.ichg 3600 = 89 / 360 := by decide +kernel

/-- **T1-robust**: for *every* device the datasheet admits (K_ISET 797…975 A·Ω), the
charge current is ≤ 0.5 C. Quantifies over the contract, not the typical value. -/
def T1robust (d : Design) (p : Cell.Pack) : Prop :=
  ∀ m, BQ24073.Datasheet m → ∀ r, d.isetOhms? = some r → m.ichg r ≤ Cell.halfC p

/-- Rev B fails the robust form: a K_ISET = 975 part (inside the datasheet) charges at
975 / 3600 A ≈ 270.8 mA. -/
theorem T1robust_revB_fails : ¬ T1robust revB Cell.revBPack := by
  intro h
  have := h BQ24073.worstHigh BQ24073.worstHigh_ok 3600 (by decide +kernel)
  exact absurd this (by decide +kernel)

theorem T1robust_revA_fails : ¬ T1robust revA Cell.revAPack := by
  intro h
  have := h BQ24073.worstHigh BQ24073.worstHigh_ok 2550 (by decide +kernel)
  exact absurd this (by decide +kernel)

/-- The contract is enough to *prove* the robust form whenever K_ISET,max / R ≤ 0.5 C;
e.g. R_ISET = 3.9 kΩ would satisfy it (975 / 3900 = 250 mA). -/
theorem T1robust_of_bound (d : Design) (p : Cell.Pack) (r : Rat) (hr : d.isetOhms? = some r)
    (h1 : BQ24073.risetMin ≤ r) (h2 : r ≤ BQ24073.risetMax)
    (hb : BQ24073.kisetMax / r ≤ Cell.halfC p) : T1robust d p := by
  intro m hm r' hr'
  rw [hr] at hr'; cases hr'
  exact Rat.le_trans (hm.ichg_law r h1 h2).2 hb

/-- Sensitivity: with the 450 mAh capacity in docs/hardware-design-constraints.md
HW-006, rev B fails even the typical form (247.2 mA > 225 mA). -/
theorem T1_revB_hw006_fails : ¬ T1 revB Cell.hw006Pack := by decide +kernel

/-! ## T2. Control inputs never float -/

/-- Nets that drive a reset/enable input of another device from an MCU GPIO. -/
def controlNets : List Sym :=
  [sym! "TOUCH_RESET", sym! "PANEL_RESET", sym! "PANEL_ENABLE", sym! "PANEL_VCI_ENABLE",
   sym! "AMP_ENABLE", sym! "MIC_POWER_ENABLE", sym! "RESET_ACTIVE_HIGH"]

/-- **T2**: every control net exists and has a fitted pull resistor to GND or a rail. -/
abbrev T2 (d : Design) : Prop :=
  (controlNets.all fun n => (d.net? n).isSome && d.pullOf n != .none) = true

theorem T2_revB : T2 revB := by decide +kernel
theorem T2_revBPcb : T2 revBPcb := by decide +kernel
theorem T2_revA_fails : ¬ T2 revA := by decide +kernel

/-- Rev A counterexample: TOUCH_RESET = {U3.3 (TP_RST), U5.56 (PA44)}, no resistor. -/
theorem T2_revA_witness :
    revA.pullOf (sym! "TOUCH_RESET") = .none ∧
    revA.nodesOn (sym! "TOUCH_RESET") = [⟨sym! "U3", sym! "3"⟩, ⟨sym! "U5", sym! "56"⟩] ∧
    revA.pinName? (sym! "U5") (sym! "56") = some (sym! "PA44") := by decide +kernel
/-- Rev B: R45 (100 kΩ) from TOUCH_RESET to GND. -/
theorem T2_revB_witness :
    revB.pullOf (sym! "TOUCH_RESET") = .down ∧
    (revB.resistorsBetween (sym! "TOUCH_RESET") gnd).map (·.refId) = [sym! "R45"] := by
  decide +kernel

/-! ## T3. IO_3V3 within the abs-max of every IC pad it reaches -/

/-- ASSUMPTION: resistor tolerance ±1 %; R42/R43 are Yageo RC0402**F**R parts
(Yageo RC series: F = ±1 %). `T3_divider_parts` pins the MPNs. -/
def resTol : Rat := 1 / 100

def ioVoutTyp (d : Design) : Option Rat :=
  d.ioDivider?.map fun (r1, r2) => RT6150B.vout RT6150B.vfbTyp r1 r2

/-- Worst-case-high IO_3V3: V_FB,max and the divider at its tolerance corners. -/
def ioVoutMax (d : Design) : Option Rat :=
  d.ioDivider?.map fun (r1, r2) => RT6150B.vfbMax * (1 + r1 * (1 + resTol) / (r2 * (1 - resTol)))

/-- Every IC pad exposed to IO_3V3 has a contract rating, and `v` is within it. -/
def withinRatings (d : Design) (v : Rat) : Bool :=
  (d.exposedPads io3v3).all fun x =>
    match d.ratingOf x.ref x.pin with
    | some (.absMax m) => decide (v ≤ m)
    | some (.relSupply _) => true
    | some .supplyOutput => true
    | none => false

/-- **T3**: the worst-case IO_3V3 is inside every exposed pad's absolute maximum. -/
abbrev T3 (d : Design) : Prop :=
  (match ioVoutMax d with
   | some v => withinRatings d v
   | none => false) = true

theorem T3_revB : T3 revB := by decide +kernel
theorem T3_revBPcb : T3 revBPcb := by decide +kernel
theorem T3_revA : T3 revA := by decide +kernel

/-- Numbers: divider 1 MΩ / 180 kΩ; typical 0.5 × (1 + 1000/180) = 59/18 V ≈ 3.278 V;
worst case 0.505 × (1 + 1.01 M / 178.2 k) ≈ 3.367 V; tightest exposed rating: SF32 GPIO
(VIO + 0.3 = 3.6 V, VIO assumed 3.3 V). -/
theorem T3_witness :
    revB.ioDivider? = some (1000000, 180000) ∧ revA.ioDivider? = some (1000000, 180000) ∧
    ioVoutTyp revB = some (59 / 18) ∧ ioVoutMax revB = some (600041 / 178200) ∧
    (600041 / 178200 : Rat) ≤ SF32LB52x.gpioAbsMax := by decide +kernel

theorem T3_divider_parts :
    (revB.part? (sym! "R42")).map (·.mpnId) = some (sym! "RC0402FR-071ML") ∧
    (revB.part? (sym! "R43")).map (·.mpnId) = some (sym! "RC0402FR-07180KL") ∧
    (revA.part? (sym! "R42")).map (·.mpnId) = some (sym! "RC0402FR-071ML") ∧
    (revA.part? (sym! "R43")).map (·.mpnId) = some (sym! "RC0402FR-07180KL") := by decide +kernel

/-- **T3-op** (stricter, not requested): the display's IOVDD stays within its
*recommended* maximum (3.3 V, spec §7). Typical passes; worst case does not. -/
abbrev T3op (d : Design) (worst : Bool) : Prop :=
  (match (if worst then ioVoutMax d else ioVoutTyp d) with
   | some v => decide (v ≤ Display.iovddOpMax)
   | none => false) = true

theorem T3op_typ_revB : T3op revB false := by decide +kernel
theorem T3op_typ_revA : T3op revA false := by decide +kernel
theorem T3op_worst_revB_fails : ¬ T3op revB true := by decide +kernel
theorem T3op_worst_revA_fails : ¬ T3op revA true := by decide +kernel

/-! ## T4. Battery interface carries a 10 k NTC to the charger's TS -/

def tsNet? (d : Design) : Option Sym :=
  match d.charger? with
  | some u => d.netOfPin? u BQ24073.pinTS
  | none => none

/-- Connectors with a pad on the charger's BAT net (the battery interface). -/
def battConns (d : Design) : List Sym :=
  match d.charger? with
  | none => []
  | some u => match d.netOfPin? u (sym! "BAT") with
    | none => []
    | some bat => ((d.nodesOn bat).filter fun x => isConn x.ref).map (·.ref)

/-- Structural half: the TS net is not a rail, reaches a pad of the *battery*
connector, and carries nothing fitted besides the charger and connectors. -/
def T4struct (d : Design) : Bool :=
  match d.charger?, tsNet? d with
  | some u, some n =>
    !(rails.contains n) &&
    (d.nodesOn n).any (fun x => (battConns d).contains x.ref) &&
    (d.nodesOn n).all fun x =>
      x.ref == u || isConn x.ref || ((d.part? x.ref).map (·.fitted) == some false)
  | _, _ => false

/-- Electrical half: at 25 °C the pack's NTC puts V_TS = I_NTC × R25 inside the
charge window (V_HOT,max, V_COLD,min) for every I_NTC in 72…78 µA. -/
def T4ntc (p : Cell.Pack) : Bool :=
  match p.ntcR25 with
  | some r => decide (BQ24073.vhotMax < BQ24073.intcMin * r) && decide (BQ24073.intcMax * r < BQ24073.vcoldMin)
  | none => false

/-- **T4** -/
abbrev T4 (d : Design) (p : Cell.Pack) : Prop := T4struct d = true ∧ T4ntc p = true

theorem T4_revB : T4 revB Cell.revBPack := by decide +kernel
theorem T4_revBPcb : T4 revBPcb Cell.revBPack := by decide +kernel
theorem T4_revA_fails : ¬ T4 revA Cell.revAPack := by decide +kernel

/-- Rev A fails both halves: TS reaches J4 (two NTC wire pads), not the battery
connector J3 (whose pin 2 is GND); and a 100 kΩ NTC gives V_TS ≥ 7.2 V ≫ V_COLD. -/
theorem T4_revA_witness :
    tsNet? revA = some (sym! "power::CELL_TEMPERATURE") ∧
    revA.nodesOn (sym! "power::CELL_TEMPERATURE") = [⟨sym! "J4", sym! "1"⟩, ⟨sym! "U6", sym! "1"⟩] ∧
    battConns revA = [sym! "J3"] ∧ revA.netOf? (sym! "J3") (sym! "2") = some gnd ∧
    T4struct revA = false ∧ T4ntc Cell.revAPack = false ∧
    BQ24073.intcMin * 100000 = 36 / 5 := by decide +kernel
/-- Rev B: TS = {J3.2, R44 (DNP), U6.1}; 10 kΩ gives V_TS = 0.72 … 0.78 V. -/
theorem T4_revB_witness :
    revB.nodesOn (sym! "power::CELL_TEMPERATURE") =
      [⟨sym! "J3", sym! "2"⟩, ⟨sym! "R44", sym! "1"⟩, ⟨sym! "U6", sym! "1"⟩] ∧
    (revB.part? (sym! "R44")).map (·.fitted) = some false ∧
    BQ24073.intcMin * 10000 = 18 / 25 ∧ BQ24073.intcMax * 10000 = 39 / 50 := by decide +kernel

/-! ## T5. No undervoltage at full load without the cell -/

inductive Source where | usbOnly | usbAndCell | cellOnly deriving DecidableEq, Repr
inductive Spk where | idle | maxVolume deriving DecidableEq, Repr
structure Mode where
  src : Source
  spk : Spk
  deriving DecidableEq, Repr

def modes : List Mode :=
  [⟨.usbOnly, .idle⟩, ⟨.usbOnly, .maxVolume⟩, ⟨.usbAndCell, .idle⟩, ⟨.usbAndCell, .maxVolume⟩,
   ⟨.cellOnly, .idle⟩, ⟨.cellOnly, .maxVolume⟩]

/-- The amplifier's VCC and the MCU's VCC are on SYSTEM_SUPPLY (netlist facts). -/
def ampOnSys (d : Design) : Bool :=
  (d.refsWithMpn NS4150B.mpn).any fun u => d.netOf? u NS4150B.padVCC == some sysSupply
def mcuOnSys (d : Design) : Bool :=
  (d.refsWithMpn SF32LB52x.mpn).any fun u => d.netOfPin? u SF32LB52x.pinVCC == some sysSupply

/-- SYSTEM_SUPPLY voltage used for the lower bound: V_O(REG),min = 4.3 V on USB; on the
cell alone, the NS4150B's minimum operating supply 3.0 V (the bound grows with V, so the
smallest admissible V gives a valid lower bound). -/
def vsysLow : Source → Rat
  | .cellOnly => 3
  | _ => BQ24073.voRegMin

/-- A *lower bound* on the peak SYSTEM_SUPPLY current in a mode (A). Only loads with a
datasheet figure are counted (MCU at its largest processor figure, amplifier quiescent
and signal current); the display, flash and radio are counted as 0. -/
def demandLower (d : Design) (m : Mode) : Rat :=
  (if mcuOnSys d then SF32LB52x.iCoreMark192 else 0) +
  (if ampOnSys d then NS4150B.iq + (if m.spk == .maxVolume then NS4150B.iPeakLower (vsysLow m.src) else 0)
   else 0)

/-- A power environment: the true demand and the true available supply per mode. -/
structure Env where
  demand : Mode → Rat
  supply : Mode → Rat

/-- What the contracts say about any real environment of the design. -/
structure Consistent (d : Design) (e : Env) : Prop where
  demand_ge : ∀ m, demandLower d m ≤ e.demand m
  /-- USB only, USB500 strap: the charger passes at most I_INmax,USB500 = 500 mA. -/
  usb_le : d.usb500 = true → e.supply ⟨.usbOnly, .maxVolume⟩ ≤ BQ24073.iinUsb500Max

/-- **T5**: in every mode, SYSTEM_SUPPLY can deliver what the load draws. -/
def T5 (e : Env) : Prop := ∀ m ∈ modes, e.demand m ≤ e.supply m

/-- Generic refutation: any USB500 design with the amplifier on SYSTEM_SUPPLY fails T5. -/
theorem T5_fails_of (d : Design) (hu : d.usb500 = true) (ha : ampOnSys d = true) :
    ∀ e, Consistent d e → ¬ T5 e := by
  intro e hc hT
  have h1 := hc.demand_ge ⟨.usbOnly, .maxVolume⟩
  have h2 := hc.usb_le hu
  have h3 := hT ⟨.usbOnly, .maxVolume⟩ (by decide)
  have hlow : BQ24073.iinUsb500Max < demandLower d ⟨.usbOnly, .maxVolume⟩ := by
    unfold demandLower; rw [ha]
    cases mcuOnSys d <;> decide +kernel
  exact absurd (Rat.le_trans h1 (Rat.le_trans h3 h2)) (Rat.not_le.mpr hlow)

theorem T5_revA_fails : ∀ e, Consistent revA e → ¬ T5 e :=
  T5_fails_of revA (by decide +kernel) (by decide +kernel)
theorem T5_revB_fails : ∀ e, Consistent revB e → ¬ T5 e :=
  T5_fails_of revB (by decide +kernel) (by decide +kernel)

/-- Counterexample numbers (mode USB only, maximum volume): demand ≥ 0.7758 A
(MCU 7.36 mA + amp I_q 4 mA + amp peak 2·P_O/(η·V) = 0.7644 A, with
P_O = 2.0 W·(4.3/5)² = 1.4792 W, η ≤ 0.9) against ≤ 0.5 A from USB500. -/
theorem T5_witness :
    demandLower revB ⟨.usbOnly, .maxVolume⟩ = 43639 / 56250 ∧
    demandLower revA ⟨.usbOnly, .maxVolume⟩ = 43639 / 56250 ∧
    BQ24073.iinUsb500Max = 1 / 2 := by decide +kernel

/-- Honesty check: the refutation needs the *peak* model. The average-current lower
bound (P_O/(η·V) + I_q + MCU ≈ 0.394 A) is below even I_INmax,min = 450 mA, so with
the documented loads alone the *average* budget is not violated. -/
theorem T5_average_not_refuted :
    SF32LB52x.iCoreMark192 + NS4150B.iq + NS4150B.iAvgLower BQ24073.voRegMin < BQ24073.iinUsb500Min := by
  decide +kernel

/-! ## T6. Board pin map = firmware pin map -/

/-- A firmware role and the board net(s) it must land on. `required = false`: the
firmware may leave the signal alone (CAL is only parked). This table is the human
glue between `src/board.rs` roles and net names (a trusted spec, see README). -/
structure Binding where
  role : Sym
  nets : List Sym
  required : Bool

def bindings : List Binding :=
  [ ⟨sym! "speaker", [sym! "AMP_ENABLE"], true⟩,
    ⟨sym! "charge_status", [sym! "CHG_STATUS", sym! "power::CHG_STATUS"], true⟩,
    ⟨sym! "forget", [sym! "CAL"], false⟩,
    ⟨sym! "touch_reset", [sym! "TOUCH_RESET"], true⟩,
    ⟨sym! "touch_interrupt", [sym! "TOUCH_IRQ"], true⟩,
    ⟨sym! "bus#0", [sym! "I2C_SCL"], true⟩,
    ⟨sym! "bus#1", [sym! "I2C_SDA"], true⟩,
    ⟨sym! "inputs.ptt", [sym! "PTT"], true⟩,
    ⟨sym! "inputs.enter", [sym! "ENTER"], true⟩,
    ⟨sym! "inputs.cancel", [sym! "ESC"], true⟩,
    ⟨sym! "inputs.shift", [sym! "SHIFT"], true⟩,
    ⟨sym! "inputs.left", [sym! "MACRO_LEFT"], true⟩,
    ⟨sym! "inputs.right", [sym! "MACRO_RIGHT"], true⟩,
    ⟨sym! "inputs.enc_a", [sym! "ENC_A"], true⟩,
    ⟨sym! "inputs.enc_b", [sym! "ENC_B"], true⟩,
    ⟨sym! "mic#0", [sym! "MIC_POWER_ENABLE"], true⟩,
    ⟨sym! "mic#1", [sym! "MIC_PDM_CLK"], true⟩,
    ⟨sym! "mic#2", [sym! "MIC_PDM_DATA"], true⟩,
    ⟨sym! "usb.dp", [sym! "USB_MCU_P"], true⟩,
    ⟨sym! "usb.dm", [sym! "USB_MCU_N"], true⟩,
    ⟨sym! "rails.logic", [sym! "PANEL_VCI_ENABLE"], true⟩,
    ⟨sym! "rails.power", [sym! "PANEL_ENABLE"], true⟩,
    ⟨sym! "reset", [sym! "PANEL_RESET"], true⟩,
    ⟨sym! "log#0", [sym! "DEBUG_RX_SWDIO"], true⟩,
    ⟨sym! "log#1", [sym! "DEBUG_TX_SWCLK"], true⟩,
    ⟨sym! "lcdc#0", [sym! "PANEL_TE"], true⟩,
    ⟨sym! "lcdc#1", [sym! "PANEL_CS"], true⟩,
    ⟨sym! "lcdc#2", [sym! "PANEL_CLK"], true⟩,
    ⟨sym! "lcdc#3", [sym! "PANEL_D0"], true⟩,
    ⟨sym! "lcdc#4", [sym! "PANEL_D1"], true⟩,
    ⟨sym! "lcdc#5", [sym! "PANEL_D2"], true⟩,
    ⟨sym! "lcdc#6", [sym! "PANEL_D3"], true⟩ ]

def fwPin? (fw : FirmwarePins) (role : Sym) : Option Sym := (fw.find? (·.1 == role)).map (·.2)

def mcu? (d : Design) : Option Sym :=
  match d.refsWithMpn SF32LB52x.mpn with
  | [u] => some u
  | _ => none

/-- The MCU pin the board puts a binding's net on. -/
def boardPin? (d : Design) (nets : List Sym) : Option Sym :=
  match mcu? d with
  | none => none
  | some u => nets.findSome? fun n => d.mcuPinOfNet? u n

def bindOk (d : Design) (fw : FirmwarePins) (b : Binding) : Bool :=
  match fwPin? fw b.role, boardPin? d b.nets with
  | some a, some c => a == c
  | some _, none => false
  | none, some _ => !b.required
  | none, none => true

/-- **T6**: every binding agrees, and the firmware claims no pin outside the table. -/
abbrev T6 (d : Design) (fw : FirmwarePins) : Prop :=
  ((bindings.all (bindOk d fw)) && (fw.all fun (r, _) => bindings.any (·.role == r))) = true

theorem T6_revB_hwB : T6 revB fwHwB := by decide +kernel
theorem T6_revBPcb_hwB : T6 revBPcb fwHwB := by decide +kernel
theorem T6_revA_hwA : T6 revA fwHwA := by decide +kernel
theorem T6_revA_hwB_fails : ¬ T6 revA fwHwB := by decide +kernel
theorem T6_revB_hwA_fails : ¬ T6 revB fwHwA := by decide +kernel

/-- The rev B pins the requirement names: AMP_ENABLE→PA01 (pin 50), CAL→PA00 (pin 51),
CHG_STATUS→PA33 (pin 67). -/
theorem T6_revB_witness :
    revB.netOf? (sym! "U5") (sym! "50") = some (sym! "AMP_ENABLE") ∧
    revB.pinName? (sym! "U5") (sym! "50") = some (sym! "PA01") ∧
    revB.netOf? (sym! "U5") (sym! "51") = some (sym! "CAL") ∧
    revB.pinName? (sym! "U5") (sym! "51") = some (sym! "PA00") ∧
    revB.netOf? (sym! "U5") (sym! "67") = some (sym! "CHG_STATUS") ∧
    revB.pinName? (sym! "U5") (sym! "67") = some (sym! "PA33") ∧
    fwPin? fwHwB (sym! "speaker") = some (sym! "PA01") ∧
    fwPin? fwHwB (sym! "forget") = some (sym! "PA00") ∧
    fwPin? fwHwB (sym! "charge_status") = some (sym! "PA33") := by decide +kernel

/-- Cross-pairing counterexamples: the hw-b image on rev A drives PA01 as AMP_ENABLE,
but rev A's AMP_ENABLE is PA20 and its CAL pad is on PA01; the hw-a image on rev B drives
PA20 (unconnected there) and never reads CHG_STATUS (PA33). -/
theorem T6_cross_witness :
    boardPin? revA [sym! "AMP_ENABLE"] = some (sym! "PA20") ∧
    boardPin? revA [sym! "CAL"] = some (sym! "PA01") ∧
    fwPin? fwHwA (sym! "speaker") = some (sym! "PA20") ∧
    boardPin? revB [sym! "CHG_STATUS", sym! "power::CHG_STATUS"] = some (sym! "PA33") ∧
    fwPin? fwHwA (sym! "charge_status") = none := by decide +kernel

/-! ## T7. Power-up / reset sequencing invariant -/

open PowerSeq in
theorem T7_facts_revB :
    factsOf revB = ⟨true, true, true, .down, true, .down, .down⟩ := by decide +kernel
open PowerSeq in
theorem T7_facts_revBPcb :
    factsOf revBPcb = ⟨true, true, true, .down, true, .down, .down⟩ := by decide +kernel
open PowerSeq in
theorem T7_facts_revA :
    factsOf revA = ⟨true, true, true, .down, true, .down, .none⟩ := by decide +kernel

/-- **T7** (rev B): in every reachable state — any order of plugging USB/cell, booting,
shutting down and arbitrary firmware drive — IO_3V3 implies SYSTEM_SUPPLY, PANEL_LOGIC
implies IO_3V3, PANEL_4V implies a running MCU, and TOUCH_RESET is low whenever the MCU
is not running, and never floats. -/
theorem T7_revB : ∀ fw s, PowerSeq.Reachable (PowerSeq.factsOf revB) fw s →
    PowerSeq.Inv (PowerSeq.factsOf revB) s := by
  intro fw s h
  exact PowerSeq.inv_reachable _ ⟨by decide +kernel, by decide +kernel⟩ fw s h

/-- **T7 fails on rev A**: plug in the cell and let the IO regulator start — the MCU is
not running and TOUCH_RESET floats while the touch controller is powered. -/
theorem T7_revA_fails : ¬ ∀ fw s, PowerSeq.Reachable (PowerSeq.factsOf revA) fw s →
    PowerSeq.Inv (PowerSeq.factsOf revA) s := by
  intro h
  let f := PowerSeq.factsOf revA
  have r0 : PowerSeq.Reachable f false (PowerSeq.settle f PowerSeq.St.off) := .init
  have r1 := PowerSeq.Reachable.step (.setCell true) r0 rfl
  have r2 := PowerSeq.Reachable.step .ioRise r1 rfl
  have hinv := h false _ r2
  exact hinv.touch_det (by decide +kernel)

/-- Witness state of the rev A trace: cell in, SYSTEM_SUPPLY and IO_3V3 up, MCU off,
TOUCH_RESET floating. -/
theorem T7_revA_witness :
    let f := PowerSeq.factsOf revA
    let s := PowerSeq.apply f (PowerSeq.apply f (PowerSeq.settle f PowerSeq.St.off) (.setCell true)) .ioRise
    s.sys = true ∧ s.io = true ∧ s.mcu = false ∧ PowerSeq.touchLevel f s = .float := by
  decide +kernel

/-- **T7-seq** (rev B, with the firmware contract `fwOrdered`): PANEL_4V is never up
before PANEL_LOGIC and IO_3V3. -/
theorem T7_seq_revB_fw : ∀ s, PowerSeq.Reachable (PowerSeq.factsOf revB) true s →
    s.panel4v = true → s.panelLogic = true ∧ s.io = true := by
  intro s h
  exact PowerSeq.panel4v_after_io _ ⟨by decide +kernel, by decide +kernel⟩ s h

/-- …but the hardware alone does not order them: without the firmware contract, the MCU
can boot and raise PANEL_ENABLE before the IO regulator's soft-start completes. -/
theorem T7_seq_hw_only_fails : ¬ ∀ s, PowerSeq.Reachable (PowerSeq.factsOf revB) false s →
    s.panel4v = true → s.io = true := by
  intro h
  let f := PowerSeq.factsOf revB
  have r0 : PowerSeq.Reachable f false (PowerSeq.settle f PowerSeq.St.off) := .init
  have r1 := PowerSeq.Reachable.step (.setCell true) r0 rfl
  have r2 := PowerSeq.Reachable.step .mcuBoot r1 rfl
  have r3 := PowerSeq.Reachable.step (.drivePanelEn (some true)) r2 rfl
  have r4 := PowerSeq.Reachable.step .panel4vRise r3 rfl
  exact absurd (h _ r4 (by decide +kernel)) (by decide +kernel)

/-! ## T8 (observation, not requested). No supply output tied to another supply -/

/-- **T8**: no pad rated `supplyOutput` is on a net another IC drives as a supply
(here: one fitted resistor/0 Ω away from IO_3V3). -/
abbrev T8 (d : Design) : Prop :=
  ((d.exposedPads io3v3).all fun x =>
    match d.ratingOf x.ref x.pin with
    | some .supplyOutput => false
    | _ => true) = true

theorem T8_revA : T8 revA := by decide +kernel
/-- Rev B ties display pin 6 — "TP 3.3, Touch panel Power output" in the module spec §4 —
to IO_3V3 through R48 (0 Ω). rev-b/README change #7 intends the touch IC to run from
IO_3V3; whether the module tolerates its output being back-driven is not in the spec. -/
theorem T8_revB_fails : ¬ T8 revB := by decide +kernel
theorem T8_revB_witness :
    revB.nodesOn (sym! "TP_VCC") = [⟨sym! "R48", sym! "2"⟩, ⟨sym! "U3", sym! "6"⟩] ∧
    revB.netOf? (sym! "R48") (sym! "1") = some io3v3 ∧
    revB.pinName? (sym! "U3") (sym! "6") = some (sym! "TP_VCC") := by decide +kernel

end Theorems
