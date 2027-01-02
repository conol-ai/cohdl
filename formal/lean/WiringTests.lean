import Generated.ClausesRevB
import Generated.RevA
import Generated.RevBPcb
import NetMutations

namespace WiringTests
open CohdlVerify Generated Clauses.RevB.seq.power_up

-- The same MCU still touches both nets after a swap. The reviewed GPIO
-- assignment and enable polarity must still be checked.
theorem swapped_gpio :
    wiring (revB.swapPads (sym! "U5") (sym! "34") (sym! "35")) = false := by decide +kernel

theorem missing_vin_pad :
    wiring (revBPcb.omitPad (sym! "U7") (sym! "8")) = false := by decide +kernel

theorem missing_battery_pad :
    wiring (revA.omitPad (sym! "U6") (sym! "3")) = false := by decide +kernel

theorem swapped_supply_enable :
    wiring (revB.swapPads (sym! "U10") (sym! "1") (sym! "3")) = false := by decide +kernel

theorem unpopulated_converter :
    wiring (revBPcb.unfit (sym! "U8")) = false := by decide +kernel

-- Keep all pin assignments but reverse the meaning of the enable guard.
def wrongPolarity : Seq.Model :=
  let m := model (pullsOf revB)
  { m with items := m.items.set 5 (.soft (.item 2) (.leq (.lvl 0) (.lit Seq.low))) }

theorem wrong_polarity : Seq.powerWiring revB wrongPolarity bindings = false := by decide +kernel

theorem missing_role :
    bindings.check revB (model []) (Seq.powerRoles.drop 1) = false := by decide +kernel

end WiringTests
