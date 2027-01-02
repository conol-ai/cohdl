/-
ContractModel — what the generated clause propositions are stated over.

A clause in CoHDL source (`requires` / `ensures` / `theorem` / `quantity`) is
translated by formal/extract/extract.py (`clauses` front end) into a Lean
proposition over two kinds of terms:

  * netlist terms — values the board fixes (the resistance a pin sees to GND, a
    part's value). Each becomes a generated constant together with an `_eq`
    lemma that the kernel checks against the extracted `Design` with
    `decide +kernel`; the constant is only a name for that query's answer.
  * observables — values the board does not fix (a net's voltage, the current
    into a pin). They are fields of `Obs` and are universally quantified in every
    obligation; only clauses constrain them.

The translation uses exact `Rat` values in compiler units, including mm,
degrees Celsius and percentage points. `a in lo .. hi` is `lo ≤ a ∧ a ≤ hi`.
`forall k in lo .. hi: P` is `∀ k, lo ≤ k → k ≤ hi → P`, and `exists` is
`∃ k, lo ≤ k ∧ k ≤ hi ∧ P`.
-/
import ResistancePaths

namespace CohdlVerify

/-- Observables: `v net` = the voltage of a net (IR net name, so a subdesign port
and the outer net it is bound to are the same observable); `i ref pin` = the
total current into a logical device pin (designator, pin name), summed across
its pads. Current supplied by the device has negative sign. -/
structure Obs where
  v : String → Rat
  i : String → String → Rat

/-- Trusted compiler input from the selected IR instance, after variant and
parameter substitution. Percentages are expressed in percentage points. -/
structure SelectedSpec where
  refId : Sym
  mpnId : Sym
  fieldId : Sym
  unitId : Sym
  value : Rat

namespace Design
variable (d : Design)

def fittedPart (ref mpn : Sym) : Bool :=
  (d.part? ref).any fun p => p.fitted && p.mpnId == mpn

/-- Bind the compiler's spec to a single populated component in the
extracted design. Reject duplicates, a wrong MPN and a wrong dimension. -/
def specValue? (specs : List SelectedSpec) (ref field unitId : Sym) : Option Rat := do
  let [row] := specs.filter (fun r => r.refId == ref && r.fieldId == field) | none
  guard (row.unitId == unitId && d.fittedPart ref row.mpnId)
  -- Nominal C and L also have a typed value in the independent netlist.
  -- Voltage ratings and tolerances only have the selected IR entry.
  if field == sym! "capacitance" then
    let p ← d.part? ref
    guard (unitId == sym! "Capacitance" && p.capF? == some row.value)
  if field == sym! "inductance" then
    let p ← d.part? ref
    let some ⟨l, .henry⟩ := p.qty | none
    guard (unitId == sym! "Inductance" && l == row.value)
  if unitId == sym! "Tolerance" then
    guard (decide (0 ≤ row.value ∧ row.value < 100))
  return row.value

/-- The installed order code and tolerance belong to the unique resistor
    spanning these two terminals, even if another part has the same value. -/
def pathTolerance? (specs : List SelectedSpec) (terminals : List PathTerminal)
    (ref : Sym) : Option Rat := do
  guard (terminals.length == 2)
  let _ ← d.pathResistance? terminals (some [ref])
  d.specValue? specs ref (sym! "tolerance") (sym! "Tolerance")

/-- `PIN.resistance`: the single fitted resistor between the pin's net and GND. -/
def pinResistance? (ref pin : Sym) : Option Rat :=
  d.pathResistance? [.pin ref pin, .net (sym! "GND")]

/-- Screen a two-terminal capacitor against a board's differential voltage
budget for its actual pair of nets. The caller supplies the net-pair model.
Polarity, transients and effective capacitance need separate checks. -/
def capacitorRated (specs : List SelectedSpec) (budget : Sym → Sym → Option Rat)
    (ref : Sym) : Bool :=
  let check : Option Bool := do
    let a ← d.netOfPin? ref (sym! "A")
    let b ← d.netOfPin? ref (sym! "B")
    let required ← budget a b <|> budget b a
    let rated ← d.specValue? specs ref (sym! "voltage_rating") (sym! "Voltage")
    let nominal ← d.specValue? specs ref (sym! "capacitance") (sym! "Capacitance")
    return a != b && decide (0 < nominal ∧ 0 < required ∧ required ≤ rated)
  check.getD false

/-- `INST.resistance` is the part's own fitted value, in ohms. -/
def partOhms? (ref : Sym) : Option Rat := do
  let p ← d.part? ref
  guard p.fitted
  p.ohms?

end Design

end CohdlVerify
