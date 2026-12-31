import NetPaths
import SequenceCore

namespace CohdlVerify.Seq

/-- Names come from elaborated IR. A controller is identified by its chosen
instance and MPN. The net names have the same indices as the generated model. -/
inductive Binding where
  | net (name : Sym)
  | controller (ref mpn : Sym)

structure Wiring where
  items : List Binding
  drives : List Sym

/-- Independently reviewed board roles in settlement order. A supply and an
enable remain distinct pin checks even if they are on the same net. -/
inductive Role where
  | input (net : String)
  | either (net : String) (ic : Component) (a b out : Terminal)
  | switched (net : String) (ic : Component) (vin en : Terminal)
      (out : OutputPath) (sense : List Terminal)
  | controller (ic : Component) (power : List Terminal) (gpio : List (String × OutputPath))

namespace Wiring

def rail? (w : Wiring) (e : BExp) : Option Sym := do
  let .item i := e | none
  let .net n ← w.items[i]? | none
  return n

/-- Both boards use active-high enables. A drive value alone does not
establish a voltage level on the pin after release. -/
def enable? (w : Wiring) : BExp → Option Sym
  | .leq (.lvl i) (.lit v) | .leq (.lit v) (.lvl i) =>
    if v == high then w.drives[i]? else none
  | e => w.rail? e

def matchesRole (w : Wiring) (d : Design) : Binding → Item → Role → Bool
  | .net n, .input, .input name =>
    n == sym name && !(d.nodesOn n).isEmpty
  | .net n, .rail (.or a b), .either name ic p q out =>
    let r := sym ic.ref
    n == sym name && ic.fitted d && out.onNet d r n &&
      (w.rail? a).any (p.onNet d r) && (w.rail? b).any (q.onNet d r)
  | .net n, .soft supply enable, .switched name ic vin en out sense =>
    let r := sym ic.ref
    n == sym name && ic.fitted d && out.reaches d r n &&
      (w.rail? supply).any (vin.onNet d r) && (w.enable? enable).any (en.onNet d r) &&
      sense.all (·.onNet d r n)
  | .controller r mpn, .ctrl supply driven, .controller ic power gpio =>
    r == sym ic.ref && mpn == sym ic.mpn && ic.fitted d &&
      !power.isEmpty && (w.rail? supply).any (fun n => power.all (·.onNet d r n)) &&
      driven.length == gpio.length && (driven.zip gpio).all fun (i, name, path) =>
        w.drives[i]? == some (sym name) && path.reaches d r (sym name)
  | _, _, _ => false

/-- Unknown role/guard shapes, missing items and truncated pin lists all fail.
The coverage checks must precede zip, which otherwise drops the longer tail. -/
def check (w : Wiring) (d : Design) (m : Model) (roles : List Role) : Bool :=
  w.items.length == m.items.length && m.items.length == roles.length &&
  w.drives.length == m.nets &&
  (m.items.flatMap fun it => match it with | .ctrl _ ds => ds | _ => []) == List.range m.nets &&
  (w.items.zip (m.items.zip roles)).all fun (binding, it, role) =>
    w.matchesRole d binding it role

end Wiring
end CohdlVerify.Seq
