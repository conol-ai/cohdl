/-
Shared netlist model and physical queries for both board projects.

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

/-- Every pad of a logical pin must resolve to the same net. -/
def netOfPin? (ref pinName : Sym) : Option Sym :=
  match d.padsOf ref pinName with
  | pad :: rest => do
    let n ← d.netOf? ref pad
    guard (rest.all fun p => d.netOf? ref p == some n)
    return n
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

/-- Include every populated resistor touching both endpoints, even if its
    extra pads will later disqualify it. Never silently discard a parallel
    part to turn an ambiguous query into a unique answer. -/
def sharedResistors (a b : Sym) : List Sym :=
  let right := d.nodesOn b
  ((d.nodesOn a).filterMap fun n =>
    if right.any (·.ref == n.ref) && (d.part? n.ref).any (fun p => p.fitted && p.ohms?.isSome)
    then some n.ref else none).eraseDups

/-- The selected part has precisely two electrical ends. Every documented
    pad must be present and each logical pin must be entirely on one end.
    With no pin table a legacy part must have two connected pads. -/
def twoEnds (p : Part) (a b : Sym) : Bool :=
  let padsOn (n : Sym) := ((d.nodesOn n).filter (·.ref == p.refId)).map (·.pin)
  let left := padsOn a
  let right := padsOn b
  let pads := left ++ right
  let pinsOn (xs : List Sym) := (p.pins.filter fun pin => xs.contains pin.1).map (·.2)
  a != b && !left.isEmpty && !right.isEmpty &&
    pads.eraseDups.length == pads.length &&
    (if p.pins.isEmpty then pads.length == 2
     else p.pins.length == pads.length && pads.all (fun pad => p.pins.any (·.1 == pad)) &&
       (pinsOn left).all (fun pin => !(pinsOn right).contains pin)) &&
    d.nets.all fun n => n.nameId == a || n.nameId == b || !n.nodes.any (·.ref == p.refId)

def resistanceHop? (a b : Sym) : Option (Sym × Rat) := do
  guard (a != b)
  let [ref] := d.sharedResistors a b | none
  let part ← d.part? ref
  guard (d.twoEnds part a b)
  let value ← part.ohms?
  guard (0 ≤ value)
  return (ref, value)

/-- Include all fitted resistors touching the two nets, even a malformed
    parallel part. The scalar query below also requires complete terminals. -/
def resistorsBetween (a b : Sym) : List Part :=
  (d.sharedResistors a b).filterMap d.part?

def resistanceBetween? (a b : Sym) : Option Rat :=
  (d.resistanceHop? a b).map (·.2)

/-- Conservative one-hop exposure. A resistor with more than two nets
    exposes every neighbour but cannot establish a definite pull. -/
def resistorsFrom (a : Sym) : List (Part × Sym) :=
  (d.nodesOn a).map (·.ref) |>.eraseDups.flatMap fun ref =>
    match d.part? ref with
    | some p =>
      if p.fitted && p.ohms?.isSome then
        d.nets.filterMap fun n =>
          if n.nameId != a && n.nodes.any (·.ref == ref) then some (p, n.nameId) else none
      else []
    | none => []

/-- A malformed or incomplete neighbouring resistor cannot justify a pull. -/
def pullTargets? (a : Sym) : Option (List Sym) := do
  let edges := d.resistorsFrom a
  guard (edges.all fun (p, b) => d.twoEnds p a b)
  return edges.map (·.2)

/-- Sum fitted two-terminal capacitance between the specified nets. -/
def capacitanceTo (n gnd : Sym) : Rat :=
  ((d.nodesOn n).map (·.ref) |>.eraseDups.filterMap fun ref => do
    let p ← d.part? ref
    guard (p.fitted && d.twoEnds p n gnd)
    p.capF?).foldl (· + ·) 0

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
