/-
Device contract — SiFli SF32LB525UC6 (SF32LB52x family).
Source: DS5201-SF32LB52x-EN V2.5, `hardware/rev-a/mechanical-source/datasheets/sf32lb52x-a3.pdf`
in the OpenWalkieTalkie repository.
-/
import CohdlVerify.Contracts.Rating

namespace CohdlVerify.SF32LB52x

def mpn : Sym := sym! "SF32LB525UC6"
def pinVCC : Sym := sym! "VCC"

/-- ASSUMPTION (not in the datasheet): the GPIO bank supply `VIO` is 3.3 V. The datasheet
writes V_IN ≤ VIO + 0.3 without stating VIO for the PA bank; the design's source annotates
the MCU's LDO rail `MCU_LDO1 [3.3V]`. -/
def vio : Rat := 33 / 10

/-- Table 4-2 Absolute Max. Ratings: V_IN (input voltage) 0 … VIO + 0.3 V. -/
def gpioAbsMax : Rat := vio + 3 / 10

/-- Table 4-4: CoreMark at 192 MHz draws 7360 µA at 3.8 V — the largest processor figure
in the datasheet (used as the MCU's share of the T5 load). -/
def iCoreMark192 : Rat := 7360 / 1000000

/-- Ratings by pin name: every `PAnn` GPIO. -/
def rating (pinName : Sym) (isGpio : Bool) : Option Rating :=
  if isGpio then some (.absMax gpioAbsMax)
  else if pinName == pinVCC then some (.absMax (47 / 10))  -- Table 4-2: VCC 4.7 V
  else none

end CohdlVerify.SF32LB52x
