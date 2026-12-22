/-
CohdlVerify.ClauseSem — what the generated clause propositions are stated over.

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

The translation of each operator is the obvious one on `Rat` (exact rationals,
SI base units); `a in lo .. hi` is `lo ≤ a ∧ a ≤ hi`; `forall k in lo .. hi: P`
is `∀ k, lo ≤ k → k ≤ hi → P`, `exists` is `∃ k, lo ≤ k ∧ k ≤ hi ∧ P`.
-/
import CohdlVerify.Contracts.Power

namespace CohdlVerify

/-- Observables: `v net` = the voltage of a net (IR net name, so a subdesign port
and the outer net it is bound to are the same observable); `i ref pin` = the
current into a device pin (designator, pin name). -/
structure Obs where
  v : String → Rat
  i : String → String → Rat

namespace Design
variable (d : Design)

/-- `PIN.resistance`: the single fitted resistor between the pin's net and GND. -/
def pinResistance? (ref pin : Sym) : Option Rat :=
  match d.netOfPin? ref pin with
  | some n => d.resistanceBetween? n gnd
  | none => none

/-- `INST.resistance` (a spec field): the part's own value, in ohms. -/
def partOhms? (ref : Sym) : Option Rat := (d.part? ref).bind Part.ohms?

end Design

end CohdlVerify
