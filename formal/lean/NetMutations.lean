import CohdlVerify.Design

/- Test fixtures only. Change electrical membership without changing the
   independent device pin table, or unfit a part without removing its pads. -/
namespace CohdlVerify.Design

def swapPads (d : Design) (r a b : Sym) : Design :=
  { d with nets := d.nets.map fun net =>
      { net with nodes := net.nodes.map fun n =>
          if n.ref != r then n
          else if n.pin == a then ⟨r, b⟩
          else if n.pin == b then ⟨r, a⟩
          else n } }

def omitPad (d : Design) (r pad : Sym) : Design :=
  { d with nets := d.nets.map fun net =>
      { net with nodes := net.nodes.filter fun n => n.ref != r || n.pin != pad } }

def reconnectPad (d : Design) (r pad target : Sym) : Design :=
  let moved := d.omitPad r pad
  { moved with nets := moved.nets.map fun net =>
      if net.nameId == target then { net with nodes := ⟨r, pad⟩ :: net.nodes } else net }

def unfit (d : Design) (r : Sym) : Design :=
  { d with parts := d.parts.map fun p =>
      if p.refId == r then { p with fitted := false } else p }

end CohdlVerify.Design
