import SequenceWiring
import CohdlVerify.Contracts.Power

namespace CohdlVerify.Seq

/-! ### Netlist bridges -/

/-- Released level of a net from its pull resistors (`Design.pullOf`, A4). -/
def pullCode : Design.Pull → Nat
  | .down => low
  | .up => high
  | .both => float
  | .none => float

/-- Power path shared by both PCB revisions. U10 has no imported logical pin
table. TPS22918 DBV §6 maps VIN, ON and VOUT to pads 1, 3 and 6 respectively.
The active-high GPIO assignments are reviewed independently of the netlist. -/
def powerRoles : List Role := [
  .input "USB_VBUS",
  .input "CELL",
  .either "SYSTEM_SUPPLY" ⟨"U6", "BQ24073RGTR"⟩ (.pin "IN" "13")
    (.multi "BAT" ["2", "3"]) (.multi "OUT" ["10", "11"]),
  .switched "IO_3V3" ⟨"U7", "RT6150BGQW"⟩ (.multi "VIN" ["5", "8"])
    (.pin "EN" "6") (.direct (.pin "VOUT" "1")) [],
  .controller ⟨"U5", "SF32LB525UC6"⟩ [.pin "VCC" "24"]
    [("PANEL_ENABLE", .direct (.pin "PA10" "35")),
     ("PANEL_VCI_ENABLE", .direct (.pin "PA11" "34")),
     ("TOUCH_RESET", .direct (.pin "PA44" "56"))],
  .switched "PANEL_4V" ⟨"U8", "RT6150BGQW"⟩ (.multi "VIN" ["5", "8"])
    (.pin "EN" "6") (.direct (.pin "VOUT" "1")) [],
  .switched "PANEL_LOGIC" ⟨"U10", "TPS22918DBVR"⟩ (.pad "1") (.pad "3") (.direct (.pad "6")) []
]

def powerWiring (d : Design) (m : Model) (w : Wiring) : Bool :=
  w.check d m powerRoles

end CohdlVerify.Seq
