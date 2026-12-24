import CohdlVerify.Design
namespace CohdlVerify
def gnd : Sym := sym! "GND"

def symFirstChar (n : Nat) : Nat := go 64 n
where
  go : Nat → Nat → Nat
    | 0, n => n % 256
    | k + 1, n => if n < 65536 then n % 256 else go k (n / 256)

/-- Integrated circuits: designator `U…` (85 = 'U'). -/
def isIC (ref : Sym) : Bool := symFirstChar ref == 85

namespace Design
variable (d : Design)
inductive Pull where
  | down | up | both | none
  deriving DecidableEq, Repr

def pullOf (rails : List Sym) (n : Sym) : Pull :=
  let others := (d.resistorsFrom n).map (·.2)
  let toGnd := others.contains gnd
  let toRail := others.any fun o => o != gnd && rails.contains o
  match toGnd, toRail with
  | true, false => .down
  | false, true => .up
  | true, true => .both
  | false, false => .none
end Design
end CohdlVerify
