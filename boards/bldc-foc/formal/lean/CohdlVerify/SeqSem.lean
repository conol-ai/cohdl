import SequenceWiring
import CohdlVerify.Pulls

namespace CohdlVerify.Seq

/-! ### Netlist bridges -/

/-- Released level of a net from its pull resistors (`Design.pullOf`, A4). -/
def pullCode : Design.Pull → Nat
  | .down => low
  | .up => high
  | .both => float
  | .none => float

end CohdlVerify.Seq
