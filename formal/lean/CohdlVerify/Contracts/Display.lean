/-
Device contract — 2.16" AMOLED module H0216F002AMT003A (CO5300 + CST9220 touch), on the
31-pin connector whose part MPN is `8.03A5.031250` (DIANWEI). Source: module specification
`hardware/rev-a/mechanical-source/display/H0216F002AMT003A_V2_specification.pdf` (pin table §4,
Absolute Maximum Ratings §6, DC characteristics §7).
-/
import CohdlVerify.Contracts.Rating

namespace CohdlVerify.Display

def mpn : Sym := sym! "8.03A5.031250"
def padTP_INT : Sym := sym! "2"
def padTP_RST : Sym := sym! "3"
def padTP_SDA : Sym := sym! "4"
def padTP_SCL : Sym := sym! "5"
/-- Pin 6 "TP 3.3 — Touch panel Power output" (§4). -/
def padTP_VCC : Sym := sym! "6"
def padIOVCC : Sym := sym! "8"

/-- §6: IOVDD −0.3 … +4.6 V. -/
def iovddAbsMax : Rat := 46 / 10
/-- §7: IOVDD recommended 1.65 … 3.3 V (and §4 "VDDIO = 1.8 V ~ 3.3 V"). -/
def iovddOpMax : Rat := 33 / 10

/-- §6: input voltage Vi ≤ IOVDD + 0.3 V for logic inputs; pin 6 is an output. -/
def rating (pad : Sym) : Option Rating :=
  if pad == padIOVCC then some (.absMax iovddAbsMax)
  else if pad == padTP_INT || pad == padTP_RST || pad == padTP_SDA || pad == padTP_SCL then
    some (.relSupply (3 / 10))
  else if pad == padTP_VCC then some .supplyOutput
  else none

end CohdlVerify.Display
