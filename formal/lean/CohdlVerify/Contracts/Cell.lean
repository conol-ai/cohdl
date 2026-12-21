/-
Off-board contracts: the battery pack (cell + its NTC) and the speaker. These are
parts the netlist cannot see; each figure cites the document that states it.
-/
import CohdlVerify.Design

namespace CohdlVerify.Cell

/-- A battery pack as the charger sees it. -/
structure Pack where
  /-- nominal capacity, A·h -/
  capacityAh : Rat
  /-- NTC resistance at 25 °C, Ω (`none`: no NTC wired) -/
  ntcR25 : Option Rat

/-- Rev B pack. Capacity 500 mAh: rev-b/README.md change #8 ("Charge the 500 mAh cell at
0.5 C"). NTC: change #6 "The cell needs a 10k 103AT (B ≈ 3435) NTC". -/
def revBPack : Pack := ⟨1 / 2, some 10000⟩

/-- Rev A pack. NTC: the r6 source wires an off-board Murata NXFT15WF104FA2B050 through the
J4 wire pads (r6 `source/main/src/power.cohdl`, `ntc_harness`); Murata NXFT15 datasheet
(`mechanical-source/datasheets/murata-nxft15.pdf`): NXFT15WF104 = 100 kΩ ±1 % at 25 °C,
B = 4250 K. rev-a/README.md: "It needs a 10k battery NTC instead of the 100k one."
Capacity: the same 500 mAh cell as rev B. -/
def revAPack : Pack := ⟨1 / 2, some 100000⟩

/-- Sensitivity: docs/hardware-design-constraints.md HW-006 records the cell as
**450 mAh** ("450 mAh capacity … User confirmed nominal voltage/capacity"). -/
def hw006Pack : Pack := ⟨45 / 100, some 10000⟩

/-- The 0.5 C requirement, in A. -/
def halfC (p : Pack) : Rat := p.capacityAh / 2

end CohdlVerify.Cell

namespace CohdlVerify.Speaker

/-- Speaker load: rev B `source/main/src/audio.cohdl` placement hint, "4ohm 3W mono BTL
speaker". Not in the netlist (it is off-board, on connector J1). -/
def rLoad : Rat := 4

end CohdlVerify.Speaker
