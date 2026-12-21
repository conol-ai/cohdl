/-
Device contract — TI TPS22918 load switch (DBV, SOT-23-6).
Source: TI SLVSCI2 (https://www.ti.com/lit/ds/symlink/tps22918.pdf).
The compiler's dependency device for this part is not in the `cohdl docs` foreign
section, so this contract is keyed by pad number (pinout §6: 1 VIN, 2 GND, 3 ON,
4 CT, 5 QOD, 6 VOUT).
-/
import CohdlVerify.Contracts.Rating

namespace CohdlVerify.TPS22918

def mpn : Sym := sym! "TPS22918DBVR"
def padVIN : Sym := sym! "1"
def padON : Sym := sym! "3"
def padVOUT : Sym := sym! "6"

/-- §6.1 Absolute Maximum Ratings: VIN, VOUT, VON −0.3 … 6 V. -/
def rating (pad : Sym) : Option Rating :=
  if pad == padVIN || pad == padON || pad == padVOUT then some (.absMax 6) else none

end CohdlVerify.TPS22918
