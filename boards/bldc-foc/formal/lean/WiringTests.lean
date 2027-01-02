import Generated.ClausesDrive
import NetMutations

namespace WiringTests
open CohdlVerify Generated Clauses.Drive.seq.startup

-- Reverse all reviewed nonpolar elements on the switched paths. Even the
-- exact ARM node check must tolerate either orientation of R1 and R36.
def reversed : Design :=
  [sym! "L1", sym! "L2", sym! "R36", sym! "R1", sym! "C1", sym! "C10", sym! "C17"].foldl
    (fun d r => d.swapPads r pad1 pad2) drive

theorem nonpolar : wiring reversed = true := by decide +kernel
theorem reversed_supplies : Board.supplies reversed = true := by decide +kernel

private def screened (d : Design) (ref : Sym) : Bool :=
  d.capacitorRated Clauses.Drive.selectedSpecs
    (Board.capacitorBudget Clauses.Drive.design.logic_max Clauses.Drive.design.gate_max
      Clauses.Drive.design.node_max) ref

theorem nonpolar_bypass : screened reversed (sym! "C17") = true := by decide +kernel
theorem polar_link : Board.input (drive.swapPads (sym! "C2") pad1 pad2) = false := by decide +kernel

-- C6 is a 10 V logic bypass. The MPN and nominal capacitance are unchanged.
theorem bypass_on_gate_rail :
    let wrong := drive.reconnectPad (sym! "C6") pad1 (sym! "VDRV")
    screened drive (sym! "C6") = true ∧ screened wrong (sym! "C6") = false := by decide +kernel

theorem unreviewed_bypass :
    screened (drive.reconnectPad (sym! "C6") pad1 (sym! "SCK")) (sym! "C6") = false := by decide +kernel

theorem floating_bypass :
    screened (drive.omitPad (sym! "C6") pad2) (sym! "C6") = false := by decide +kernel
theorem reversed_control : Board.control reversed = true := by decide +kernel

theorem missing_enable :
    wiring (drive.omitPad (sym! "U4") (sym! "3")) = false := by decide +kernel

theorem missing_vdd_pad :
    wiring (drive.omitPad (sym! "U2") (sym! "48")) = false := by decide +kernel

theorem missing_switch :
    wiring (drive.omitPad (sym! "U5") (sym! "7")) = false := by decide +kernel

theorem missing_sense :
    wiring (drive.omitPad (sym! "U5") (sym! "6")) = false := by decide +kernel

theorem missing_inductor : wiring (drive.unfit (sym! "L1")) = false := by decide +kernel
theorem missing_limiter : wiring (drive.unfit (sym! "R36")) = false := by decide +kernel

theorem wrong_controller :
    let wrong := Seq.Binding.controller (sym! "U3") (sym! "TMAG5170A1QDGKR")
    let w := { bindings with items := bindings.items.set 3 wrong }
    Board.startupWiring drive (model [Seq.low]) w = false := by decide +kernel

private def monitor : List PathTerminal :=
  [.net (sym! "LINK"), .net (sym! "DIV"), .net (sym! "MON")]

theorem series_reversed :
    ((drive.swapPads (sym! "R3") pad1 pad2).swapPads (sym! "R4") pad1 pad2).pathResistance?
      monitor = some 360000 := by decide +kernel

theorem series_missing :
    (drive.unfit (sym! "R4")).pathResistance? monitor = none := by decide +kernel

theorem series_wrong_order :
    drive.pathResistance? monitor (some [sym! "R4", sym! "R3"]) = none := by decide +kernel

theorem series_duplicate :
    drive.pathResistance? [.net (sym! "MON"), .net (sym! "DIV"), .net (sym! "MON")] =
      none := by decide +kernel

private def testResistor (pads : List (Sym × Sym)) : Part :=
  ⟨"RX", sym! "RX", "1mohm", some ⟨1/1000, .ohm⟩, "TEST", sym! "TEST", "test", true, pads⟩

private def extraBranch (a b : Sym) : Design :=
  { drive with
    parts := testResistor [] :: drive.parts
    nets := drive.nets.map fun n =>
      if n.nameId == a then { n with nodes := ⟨sym! "RX", pad1⟩ :: n.nodes }
      else if n.nameId == b then { n with nodes := ⟨sym! "RX", pad2⟩ :: n.nodes }
      else n }

theorem series_midpoint_load :
    (extraBranch (sym! "DIV") (sym! "GND")).pathResistance? monitor = none := by decide +kernel

theorem series_parallel :
    (extraBranch (sym! "LINK") (sym! "DIV")).pathResistance? monitor = none := by decide +kernel

theorem series_bypass :
    (extraBranch (sym! "LINK") (sym! "MON")).pathResistance? monitor = none := by decide +kernel

theorem series_unfitted_load :
    ((extraBranch (sym! "DIV") (sym! "GND")).unfit (sym! "RX")).pathResistance? monitor =
      some 360000 := by decide +kernel

private def kelvin : Design :=
  ⟨"Kelvin", "fixture",
    [testResistor [(sym! "A", sym! "P"), (sym! "B", sym! "P"),
                    (sym! "C", sym! "N"), (sym! "D", sym! "N")]],
    [⟨"HIGH", sym! "HIGH", [⟨sym! "RX", sym! "A"⟩, ⟨sym! "RX", sym! "B"⟩]⟩,
     ⟨"AGND", sym! "AGND", [⟨sym! "RX", sym! "C"⟩, ⟨sym! "RX", sym! "D"⟩]⟩]⟩

theorem kelvin_non_numeric :
    kelvin.pathResistance? [.pin (sym! "RX") (sym! "P"), .net (sym! "AGND")] =
      some (1 / 1000) := by decide +kernel

theorem kelvin_open :
    (kelvin.omitPad (sym! "RX") (sym! "D")).pathResistance?
      [.net (sym! "HIGH"), .net (sym! "AGND")] = none := by decide +kernel

-- Four pads are present on exactly two nets, but each logical pin is
-- split across both. Even a net-only query must reject this fixture.
private def splitKelvin := kelvin.swapPads (sym! "RX") (sym! "B") (sym! "D")

theorem kelvin_split :
    splitKelvin.pathResistance? [.net (sym! "HIGH"), .net (sym! "AGND")] = none ∧
    splitKelvin.resistanceBetween? (sym! "HIGH") (sym! "AGND") = none ∧
    splitKelvin.pullTargets? (sym! "HIGH") = none := by decide +kernel

theorem bridge_requires_complete_terminals :
    let link := Component.mk "RX" "TEST"
    link.bridges kelvin (sym! "HIGH") (sym! "AGND") (sym! "A") (sym! "C") = true ∧
    link.bridges splitKelvin (sym! "HIGH") (sym! "AGND") (sym! "A") (sym! "C") = false :=
  by decide +kernel

private def grounded : Design :=
  { kelvin with nets := kelvin.nets.map fun n =>
      if n.nameId == sym! "AGND" then { n with name := "GND", nameId := sym! "GND" } else n }

theorem kelvin_legacy_query :
    grounded.pinResistance? (sym! "RX") (sym! "P") = some (1 / 1000) ∧
    grounded.resistanceBetween? (sym! "GND") (sym! "HIGH") = some (1 / 1000) ∧
    grounded.pullTargets? (sym! "HIGH") = some [sym! "GND"] ∧
    kelvin.pinResistance? (sym! "RX") (sym! "P") = none ∧
    (grounded.omitPad (sym! "RX") (sym! "D")).pinResistance? (sym! "RX") (sym! "P") = none :=
  by decide +kernel

private def capacitor (value : Rat) : SelectedSpec :=
  ⟨sym! "C17", sym! "CC0805KRX5R8BB106", sym! "capacitance", sym! "Capacitance", value⟩

theorem changed_nominal :
    drive.specValue? [capacitor (22 / 1000000)] (sym! "C17") (sym! "capacitance")
      (sym! "Capacitance") = none := by decide +kernel

theorem duplicate_value :
    drive.specValue? [capacitor (1 / 100000), capacitor (1 / 100000)] (sym! "C17")
      (sym! "capacitance") (sym! "Capacitance") = none := by decide +kernel

theorem zero_lower_corner :
    drive.specValue? [⟨sym! "C17", sym! "CC0805KRX5R8BB106", sym! "tolerance",
      sym! "Tolerance", 100⟩] (sym! "C17") (sym! "tolerance") (sym! "Tolerance") =
      none := by decide +kernel

end WiringTests
