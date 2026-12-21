/-
Device contract — Richtek RT6150B buck-boost (RT6150BGQW, adjustable).
Source: Richtek DS6150A/B-06, https://www.richtek.com/assets/product_file/RT6150A=RT6150B/DS6150AB-06.pdf
-/
import CohdlVerify.Contracts.Rating

namespace CohdlVerify.RT6150B

def mpn : Sym := sym! "RT6150BGQW"
def pinVOUT : Sym := sym! "VOUT"
def pinFB : Sym := sym! "FB"
def pinEN : Sym := sym! "EN"
def pinVIN : Sym := sym! "VIN"

/-- Electrical Characteristics: Feedback Voltage V_FB 0.495 / 0.5 / 0.505 V. -/
def vfbMin : Rat := 495 / 1000
def vfbTyp : Rat := 1 / 2
def vfbMax : Rat := 505 / 1000

/-- Application information: V_OUT = V_FB × (1 + R1 / R2), R1 = VOUT→FB, R2 = FB→GND. -/
def vout (vfb r1 r2 : Rat) : Rat := vfb * (1 + r1 / r2)

/-- Absolute Maximum Ratings: VOUT, VIN, EN, PS, VINA, FB −0.3 V … 6 V. Pin names are
those of the compiler's device declaration (`richtek_dcdc::…::RT6150B`). -/
def rating (pinName : Sym) : Option Rating :=
  if pinName == pinVOUT || pinName == pinVIN || pinName == pinEN || pinName == pinFB ||
     pinName == sym! "PS" then some (.absMax 6) else none

/-- An abstract regulator: its feedback reference. -/
structure Model where
  vfb : Rat

structure Datasheet (m : Model) : Prop where
  vfb : vfbMin ≤ m.vfb ∧ m.vfb ≤ vfbMax

end CohdlVerify.RT6150B
