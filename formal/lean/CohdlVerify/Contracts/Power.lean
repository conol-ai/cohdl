/-
Subdesign contract — the `Power` subdesign (charger + IO regulator + panel rails),
and the design queries the requirement theorems are written in.

A subdesign contract is the interface a parent design may rely on: which device
sits behind a port, how its configuration pins are strapped, and which resistor
programs it. It is checked against the *flattened* netlist (CoHDL strips the
subdesign container at assembly; RFC-032), so the same contract applies to the
released-PCB extractions, which have no hierarchy.
-/
import CohdlVerify.Contracts.BQ24073
import CohdlVerify.Contracts.RT6150B
import CohdlVerify.Contracts.TPS22918
import CohdlVerify.Contracts.SF32LB52x
import CohdlVerify.Contracts.Display
import CohdlVerify.Contracts.NS4150B

namespace CohdlVerify

/-! ### Net names the requirements talk about -/
def gnd : Sym := sym! "GND"
def io3v3 : Sym := sym! "IO_3V3"
def sysSupply : Sym := sym! "SYSTEM_SUPPLY"
/-- Nets that hold a determined level whenever the board is powered. -/
def rails : List Sym :=
  [sym! "GND", sym! "IO_3V3", sym! "SYSTEM_SUPPLY", sym! "CELL", sym! "MCU_LDO1", sym! "USB_VBUS"]

/-- First character (as a byte) of a `sym`-encoded identifier; kernel-cheap. -/
def symFirstChar (n : Nat) : Nat := go 64 n
where
  go : Nat → Nat → Nat
    | 0, n => n % 256
    | k + 1, n => if n < 65536 then n % 256 else go k (n / 256)

/-- Integrated circuits: designator `U…` (85 = 'U'). -/
def isIC (ref : Sym) : Bool := symFirstChar ref == 85
/-- Connectors: designator `J…` (74 = 'J'). -/
def isConn (ref : Sym) : Bool := symFirstChar ref == 74
/-- `PAnn` GPIO pin names (4-byte symbols whose first two bytes are "PA"). -/
def isGpioName (n : Sym) : Bool := n / 65536 == sym! "PA"

namespace BQ24073
/-- §8.1 Absolute Maximum Ratings: IN 28 V; BAT 5 V; OUT, EN1, EN2, CE, TS, ISET, PGOOD,
CHG, ILIM, TMR, TD 7 V. -/
def rating (pinName : Sym) : Option Rating :=
  if pinName == pinIN then some (.absMax 28)
  else if pinName == sym! "BAT" then some (.absMax 5)
  else some (.absMax 7)
end BQ24073

namespace Design
variable (d : Design)

/-- The contract-level rating of pad `pad` of part `ref`, dispatched on its MPN. -/
def ratingOf (ref pad : Sym) : Option Rating :=
  match d.part? ref with
  | none => none
  | some p =>
    let pn := d.pinName? ref pad
    if p.mpnId == BQ24073.mpn then pn.bind BQ24073.rating
    else if p.mpnId == RT6150B.mpn then pn.bind RT6150B.rating
    else if p.mpnId == TPS22918.mpn then TPS22918.rating pad
    else if p.mpnId == SF32LB52x.mpn then
      pn.bind fun n => SF32LB52x.rating n (isGpioName n)
    else if p.mpnId == Display.mpn then Display.rating pad
    else if p.mpnId == NS4150B.mpn then NS4150B.rating pad
    else none

/-- The unique fitted BQ24073. -/
def charger? : Option Sym :=
  match d.refsWithMpn BQ24073.mpn with
  | [u] => some u
  | _ => none

/-- R_ISET: the single fitted resistor from the charger's ISET net to GND. -/
def isetOhms? : Option Rat :=
  match d.charger? with
  | none => none
  | some u => match d.netOfPin? u BQ24073.pinISET with
    | none => none
    | some n => d.resistanceBetween? n gnd

/-- EN1 strapped to OUT (high when the charger runs) and EN2 to GND: USB500 mode
(Table 7-2), so the input current limit is I_INmax(USB500). -/
def usb500 : Bool :=
  match d.charger? with
  | none => false
  | some u =>
    (d.netOfPin? u BQ24073.pinOUT).isSome &&
    d.netOfPin? u BQ24073.pinEN1 == d.netOfPin? u BQ24073.pinOUT &&
    d.netOfPin? u BQ24073.pinEN2 == some gnd

/-- The RT6150B whose VOUT is IO_3V3. -/
def ioReg? : Option Sym :=
  (d.refsWithMpn RT6150B.mpn).find? fun u => d.netOfPin? u RT6150B.pinVOUT == some io3v3

/-- IO regulator feedback divider (R1 = IO_3V3→FB, R2 = FB→GND). -/
def ioDivider? : Option (Rat × Rat) :=
  match d.ioReg? with
  | none => none
  | some u => match d.netOfPin? u RT6150B.pinFB with
    | none => none
    | some fb => match d.resistanceBetween? io3v3 fb, d.resistanceBetween? fb gnd with
      | some r1, some r2 => some (r1, r2)
      | _, _ => none

/-- The IO regulator's EN is tied to its own VIN, which is SYSTEM_SUPPLY. -/
def ioEnOnSys : Bool :=
  match d.ioReg? with
  | none => false
  | some u => d.netOfPin? u RT6150B.pinEN == some sysSupply &&
              d.netOfPin? u RT6150B.pinVIN == some sysSupply

/-- How a net is held when nothing drives it. -/
inductive Pull where
  | down | up | both | none
  deriving DecidableEq, Repr

def pullOf (n : Sym) : Pull :=
  let others := (d.resistorsFrom n).map (·.2)
  let toGnd := others.contains gnd
  let toRail := others.any fun o => o != gnd && rails.contains o
  match toGnd, toRail with
  | true, false => .down
  | false, true => .up
  | true, true => .both
  | false, false => .none

/-- IC pads exposed to `rail`: on it, or on a net one fitted resistor away from it
(pull-ups, feedback dividers, 0 Ω links). -/
def exposedPads (rail : Sym) : List Node :=
  let direct := d.nodesOn rail
  let via := (d.resistorsFrom rail).flatMap fun (_, n) => d.nodesOn n
  (direct ++ via).filter fun x => isIC x.ref

end Design

/-- **Subdesign contract** for `Power`: what the parent design may assume about the
power block. Every field is a checkable property of the flattened netlist. -/
structure PowerContract (d : Design) : Prop where
  /-- exactly one fitted BQ24073 is the charger -/
  charger : d.charger?.isSome = true
  /-- its fast-charge current is programmed by one resistor in the datasheet's range -/
  iset : (match d.isetOhms? with
          | some r => decide (BQ24073.risetMin ≤ r) && decide (r ≤ BQ24073.risetMax)
          | none => false) = true
  /-- input strapped to USB500 -/
  usb500 : d.usb500 = true
  /-- the IO rail comes from an RT6150B with a resistive feedback divider -/
  ioDivider : d.ioDivider?.isSome = true
  /-- the IO regulator is enabled by SYSTEM_SUPPLY itself (no MCU control) -/
  ioEnable : d.ioEnOnSys = true

end CohdlVerify
