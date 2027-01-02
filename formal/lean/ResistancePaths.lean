import CohdlVerify.Design

/- A resistance query names an ordered, simple chain. Each hop is exactly
   one populated resistor. This is a path sum, not an equivalent impedance
   calculation for an arbitrary network. -/
namespace CohdlVerify

inductive PathTerminal where
  | pin (ref name : Sym)
  | net (name : Sym)

namespace Design
variable (d : Design)

def terminalNet? : PathTerminal → Option Sym
  | .pin ref name => do
    guard ((d.part? ref).any (·.fitted))
    d.netOfPin? ref name
  | .net name => do
    guard ((d.net? name).isSome)
    return name

private def seriesSum? (previous : Option Sym) (a : Sym) : List Sym → Option (List Sym × Rat)
  | [] => some ([], 0)
  | b :: rest => do
    let (ref, r) ← d.resistanceHop? a b
    if let some prev := previous then
      -- No taps at a series midpoint. A DNP branch carries no current.
      guard (prev != ref && (d.nodesOn a).all fun n =>
        n.ref == prev || n.ref == ref || (d.part? n.ref).any fun p => !p.fitted)
    guard (rest.all fun z => (d.sharedResistors a z).isEmpty)
    let (tail, total) ← seriesSum? (some ref) b rest
    return (ref :: tail, r + total)

/-- With an expected path, check designators in order as well as the sum.
    Two equal resistors can have different tolerances and power ratings. -/
def pathResistance? (terminals : List PathTerminal)
    (expected : Option (List Sym) := none) : Option Rat := do
  let nets ← terminals.mapM d.terminalNet?
  guard (nets.length ≥ 2 && nets.eraseDups.length == nets.length)
  let a :: rest := nets | none
  let (chain, total) ← d.seriesSum? none a rest
  if let some refs := expected then guard (chain == refs)
  return total

end Design
end CohdlVerify
