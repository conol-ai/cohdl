import CohdlVerify.Design

/- Netlist evidence shared by both backends. The caller supplies reviewed
   manufacturer identities and pin numbers. The checker reads the actual
   population and nets from each Design, including PCB extractions. -/
namespace CohdlVerify

structure Component where
  ref : String
  mpn : String

def Component.fitted (c : Component) (d : Design) : Bool :=
  (d.part? (sym c.ref)).any fun p => p.fitted && p.mpnId == sym c.mpn && !c.mpn.isEmpty

/-- Use the physical number alone only for devices with no imported pin table.
Named pins must have exactly the reviewed pads, all connected to the target. -/
inductive Terminal where
  | pin (name pad : String)
  | multi (name : String) (pads : List String)
  | pad (number : String)

def Terminal.onNet (t : Terminal) (d : Design) (ref net : Sym) : Bool :=
  let atPad := fun p => d.netOf? ref (sym p) == some net
  match t with
  | .pad p => atPad p
  | .pin name p => d.padsOf ref (sym name) == [sym p] && atPad p
  | .multi name ps =>
    let actual := d.padsOf ref (sym name)
    !ps.isEmpty && actual.length == ps.length &&
      actual.all (fun p => ps.any (fun n => sym n == p)) &&
      ps.all fun p => actual.contains (sym p) && atPad p

/-- Electrically nonpolar two-terminal link. Direction is irrelevant.
Both terminals are required and a shorted link is never a path. -/
def Component.bridges (c : Component) (d : Design) (a b : Sym)
    (p : Sym := pad1) (q : Sym := pad2) : Bool :=
  a != b && p != q && c.fitted d &&
  (d.part? (sym c.ref)).any (fun part => d.twoEnds part a b) &&
  let x := d.netOf? (sym c.ref) p
  let y := d.netOf? (sym c.ref) q
  (x == some a && y == some b) || (x == some b && y == some a)

inductive OutputPath where
  | direct (pin : Terminal)
  | via (pin : Terminal) (mid : String) (link : Component)

def OutputPath.reaches (path : OutputPath) (d : Design) (ref net : Sym) : Bool :=
  match path with
  | .direct p => p.onNet d ref net
  | .via p n c => p.onNet d ref (sym n) && c.bridges d (sym n) net

end CohdlVerify
