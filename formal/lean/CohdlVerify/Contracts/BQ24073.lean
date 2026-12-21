/-
Device contract — TI BQ24073RGTR, standalone 1-cell charger with power path.

Every constant cites TI SLUS810N (Sept 2008, rev. Oct 2021), the public
datasheet at https://www.ti.com/lit/ds/symlink/bq24073.pdf. The datasheet is
the trust boundary: the kernel checks that the board meets the contract, not
that silicon meets the datasheet.
-/
import CohdlVerify.Design

namespace CohdlVerify.BQ24073

def mpn : Sym := sym! "BQ24073RGTR"

/-! ### Pinout (Table 7-1, RGT package, '72/'73 column) -/
def padTS   : Sym := sym! "1"
def padCHG  : Sym := sym! "9"
def padISET : Sym := sym! "16"
def pinTS   : Sym := sym! "TS"
def pinISET : Sym := sym! "ISET"
def pinEN1  : Sym := sym! "EN1"
def pinEN2  : Sym := sym! "EN2"
def pinOUT  : Sym := sym! "OUT"
def pinIN   : Sym := sym! "IN"
def pinCHG  : Sym := sym! "CHG"

/-! ### Electrical characteristics (§8.5) — SI units (A, V, Ω) -/

/-- K_ISET fast-charge current factor, A·Ω: min 797 / typ 890 / max 975. -/
def kisetMin : Rat := 797
def kisetTyp : Rat := 890
def kisetMax : Rat := 975
/-- R_ISET recommended range, Ω (§8.3: 590 … 8900). -/
def risetMin : Rat := 590
def risetMax : Rat := 8900
/-- I_INmax, USB500 mode (EN1 = HI, EN2 = LO): 450 / 475 / 500 mA. -/
def iinUsb500Min : Rat := 450 / 1000
def iinUsb500Max : Rat := 500 / 1000
/-- V_O(REG), OUT regulation (BQ24073): 4.3 / 4.4 / 4.5 V. -/
def voRegMin : Rat := 43 / 10
def voRegTyp : Rat := 44 / 10
/-- I_NTC, TS bias current: 72 / 75 / 78 µA. -/
def intcMin : Rat := 72 / 1000000
def intcMax : Rat := 78 / 1000000
/-- V_HOT trip (TS falling, charging): 270 / 300 / 330 mV. Charging needs V_TS above it. -/
def vhotMax : Rat := 330 / 1000
/-- V_COLD trip (TS rising, charging): 2000 / 2100 / 2200 mV. Charging needs V_TS below it. -/
def vcoldMin : Rat := 2
/-- Pin TS (Table 7-1): "monitors a 10kΩ NTC thermistor"; table note: trip points
are set for a Vishay Type-2 curve NTC with R25 = 10 kΩ. -/
def ntcR25Intended : Rat := 10000

/-- An abstract BQ24073: what it does, as functions of its environment. -/
structure Model where
  /-- fast-charge current (A) as a function of R_ISET (Ω) -/
  ichg : Rat → Rat
  /-- input current limit in USB500 mode (A) -/
  iinUsb500 : Rat
  /-- TS bias current (A) -/
  intc : Rat

/-- **The contract**: the datasheet's guaranteed min/max envelope (§8.5). -/
structure Datasheet (m : Model) : Prop where
  ichg_law : ∀ r, risetMin ≤ r → r ≤ risetMax → kisetMin / r ≤ m.ichg r ∧ m.ichg r ≤ kisetMax / r
  iin : iinUsb500Min ≤ m.iinUsb500 ∧ m.iinUsb500 ≤ iinUsb500Max
  intc : intcMin ≤ m.intc ∧ m.intc ≤ intcMax

/-- The typical device the README's arithmetic ("890 / R_ISET") describes. -/
def typical : Model := ⟨fun r => kisetTyp / r, 475 / 1000, 75 / 1000000⟩
/-- A device at the top of every tolerance band — still inside the datasheet. -/
def worstHigh : Model := ⟨fun r => kisetMax / r, iinUsb500Max, intcMax⟩

private theorem div_mono_num {a b r : Rat} (h : a ≤ b) (hr : 0 < r) : a / r ≤ b / r := by
  rw [Rat.div_def, Rat.div_def]
  exact Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt (Rat.inv_pos.mpr hr))

theorem typical_ok : Datasheet typical where
  ichg_law := fun r h1 _ => by
    have hr : (0 : Rat) < r := Std.lt_of_lt_of_le (by decide +kernel) h1
    exact ⟨div_mono_num (by decide +kernel) hr, div_mono_num (by decide +kernel) hr⟩
  iin := by decide +kernel
  intc := by decide +kernel

theorem worstHigh_ok : Datasheet worstHigh where
  ichg_law := fun r h1 _ => by
    have hr : (0 : Rat) < r := Std.lt_of_lt_of_le (by decide +kernel) h1
    exact ⟨div_mono_num (by decide +kernel) hr, Rat.le_refl⟩
  iin := by decide +kernel
  intc := by decide +kernel

end CohdlVerify.BQ24073
