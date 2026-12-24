/-
CohdlVerify.Design — the data model the extractor targets.

A `Design` is a flat, post-expansion netlist: parts (designator, value string,
exact parsed value, MPN, device name, population) and nets (name, (ref, pad)
nodes). It deliberately mirrors what `cohdl build` emits in the KiCad `.net` /
BOM, plus the device pin tables from `cohdl docs`, and nothing more: every fact
a theorem uses about a board comes from here; every fact about how a part
*behaves* comes from a contract in `CohdlVerify.Contracts`.

All queries are computable (`Bool`/`Option`), so requirements over a concrete
generated design are closed by kernel evaluation (`decide +kernel`).
-/

import CohdlVerify.Sym

namespace CohdlVerify

/-- `sym! "TOUCH_RESET"` elaborates to the numeral `sym "TOUCH_RESET"`, so kernel
proofs compare literals only. `symOk` below re-checks the macro inside the kernel. -/
syntax "sym!" str : term
macro_rules
  | `(sym! $s) => pure (Lean.Syntax.mkNumLit (toString (sym s.getString)))

/-- Physical unit of a parsed value string. -/
inductive Unit where
  | ohm | farad | henry | volt | none
  deriving DecidableEq, Repr

/-- An exact quantity, e.g. `3.6kohm` = ⟨3600, .ohm⟩, `4.7uF` = ⟨47/10000000, .farad⟩. -/
structure Qty where
  mag : Rat
  unit : Unit
  deriving DecidableEq

structure Part where
  ref : String
  refId : Sym
  /-- The value string exactly as the netlist/BOM carries it. -/
  value : String
  /-- `value` parsed to an exact rational (`none` for non-numeric values). -/
  qty : Option Qty
  mpn : String
  mpnId : Sym
  /-- CoHDL device name (KiCad front end: resolved through the MPN). -/
  device : String
  /-- `false` = DNP (do-not-populate). DNP parts never count electrically. -/
  fitted : Bool
  /-- Device pin table: (pad number, pin name) Syms, from the compiler's device declaration. -/
  pins : List (Sym × Sym)

structure Node where
  ref : Sym
  pin : Sym
  deriving DecidableEq

structure Net where
  name : String
  nameId : Sym
  nodes : List Node

structure Design where
  name : String
  source : String
  parts : List Part
  nets : List Net

/-- (firmware role, MCU pin name) Sym pairs, e.g. `(sym "speaker", sym "PA01")`. -/
abbrev FirmwarePins := List (Sym × Sym)

/-- A symbol table is honest when every number is the `sym` of its string. -/
def symOk (t : List (String × Nat)) : Bool := t.all fun (s, n) => sym s == n

/-- Pads "1" and "2" of a two-terminal part. -/
def pad1 : Sym := sym! "1"
def pad2 : Sym := sym! "2"

namespace Design

variable (d : Design)

def part? (ref : Sym) : Option Part := d.parts.find? (·.refId == ref)

def net? (name : Sym) : Option Net := d.nets.find? (·.nameId == name)

/-- The net a (ref, pad) node sits on. -/
def netOf? (ref pad : Sym) : Option Sym :=
  (d.nets.find? fun n => n.nodes.any fun x => x.ref == ref && x.pin == pad).map (·.nameId)

/-- Pads of `ref` that carry pin `pinName` (from the device pin table). -/
def padsOf (ref pinName : Sym) : List Sym :=
  match d.part? ref with
  | some p => (p.pins.filter (·.2 == pinName)).map (·.1)
  | none => []

/-- The net of a named pin (first pad). -/
def netOfPin? (ref pinName : Sym) : Option Sym :=
  match d.padsOf ref pinName with
  | pad :: _ => d.netOf? ref pad
  | [] => none

/-- Name of the pin on pad `pad` of `ref`. -/
def pinName? (ref pad : Sym) : Option Sym :=
  match d.part? ref with
  | some p => (p.pins.find? (·.1 == pad)).map (·.2)
  | none => none

/-- Designators of fitted parts with a given MPN. -/
def refsWithMpn (mpn : Sym) : List Sym :=
  (d.parts.filter fun p => p.fitted && p.mpnId == mpn).map (·.refId)

/-- Nodes on a net (empty if the net does not exist). -/
def nodesOn (name : Sym) : List Node :=
  match d.net? name with
  | some n => n.nodes
  | none => []

end Design

/-- Resistance of a part, if its value parses to ohms. -/
def Part.ohms? (p : Part) : Option Rat :=
  match p.qty with
  | some ⟨r, .ohm⟩ => some r
  | _ => none

def Part.capF? (p : Part) : Option Rat :=
  match p.qty with
  | some ⟨c, .farad⟩ => some c
  | _ => none

namespace Design
variable (d : Design)

/-- Fitted two-terminal resistors (designator `R…`, pads 1/2) between nets `a` and `b`. -/
def resistorsBetween (a b : Sym) : List Part :=
  d.parts.filter fun p =>
    p.fitted && p.ohms?.isSome &&
    ((d.netOf? p.refId pad1 == some a && d.netOf? p.refId pad2 == some b) ||
     (d.netOf? p.refId pad1 == some b && d.netOf? p.refId pad2 == some a))

/-- The single resistance between `a` and `b` (only if exactly one fitted resistor). -/
def resistanceBetween? (a b : Sym) : Option Rat :=
  match d.resistorsBetween a b with
  | [p] => p.ohms?
  | _ => none

/-- Fitted resistors with one pad on `a`, together with the net of the other pad. -/
def resistorsFrom (a : Sym) : List (Part × Sym) :=
  d.parts.filterMap fun p =>
    if p.fitted && p.ohms?.isSome then
      match d.netOf? p.refId pad1, d.netOf? p.refId pad2 with
      | some x, some y => if x == a then some (p, y) else if y == a then some (p, x) else none
      | _, _ => none
    else none

/-- Sum of fitted capacitance on a net (two-terminal `C…` parts, one pad on `n`, other on GND). -/
def capacitanceTo (n gnd : Sym) : Rat :=
  (d.parts.filterMap fun p =>
    if p.fitted && p.capF?.isSome &&
       ((d.netOf? p.refId pad1 == some n && d.netOf? p.refId pad2 == some gnd) ||
        (d.netOf? p.refId pad2 == some n && d.netOf? p.refId pad1 == some gnd))
    then p.capF? else none).foldl (· + ·) 0

/-- MCU pin name a net reaches on part `mcu`, if any (first such pad). -/
def mcuPinOfNet? (mcu net : Sym) : Option Sym :=
  match (d.nodesOn net).find? (·.ref == mcu) with
  | some n => d.pinName? mcu n.pin
  | none => none

/-- The net an MCU pin name sits on. -/
def netOfMcuPin? (mcu pinName : Sym) : Option Sym := d.netOfPin? mcu pinName

end Design

/-! ## Generic sanity predicates (Boolean, kernel-decidable) -/

/-- Every net has at least one node. -/
def Design.netsNonEmpty (d : Design) : Bool := d.nets.all fun n => !n.nodes.isEmpty

/-- Designators are unique. -/
def Design.refsUnique (d : Design) : Bool :=
  let refs := d.parts.map (·.refId)
  refs.all fun r => (refs.filter (· == r)).length == 1

/-- Net names are unique. -/
def Design.netNamesUnique (d : Design) : Bool :=
  let ns := d.nets.map (·.nameId)
  ns.all fun r => (ns.filter (· == r)).length == 1

/-- Every node names a part of the design. -/
def Design.nodesResolve (d : Design) : Bool :=
  d.nets.all fun n => n.nodes.all fun x => d.parts.any (·.refId == x.ref)

/-- No (ref, pad) sits on two nets. -/
def Design.padsSingleNet (d : Design) : Bool :=
  let all := d.nets.flatMap fun n => n.nodes
  all.all fun x => (all.filter (· == x)).length == 1

end CohdlVerify
