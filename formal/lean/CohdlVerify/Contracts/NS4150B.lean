/-
Device contract — Nsiway NS4150B 3 W mono filterless class-D amplifier (MSOP-8/ESOP-8).
Source: NS4150B datasheet V1.1 (June 2022), https://micros.com.pl/mediaserver/ULNS4150b_NSIWAY_0001.pdf
Pinout: 1 CTRL, 6 VCC.
-/
import CohdlVerify.Contracts.Rating

namespace CohdlVerify.NS4150B

def mpn : Sym := sym! "NS4150B"
def padCTRL : Sym := sym! "1"
def padVCC : Sym := sym! "6"

/-- P_O, THD = 1 %, f = 1 kHz, VDD = 5 V, R_L = 4 Ω: 2.0 W. -/
def po1pct5V4ohm : Rat := 2
/-- "Efficiency up to 88 %" (features) / η = 90 % (table, 3.6 V, 0.6 W, 8 Ω).
The larger figure is used as an *upper* bound on η, which makes the derived supply
current a *lower* bound. -/
def etaMax : Rat := 9 / 10
/-- I_DD quiescent, VDD = 3.6 V, no load: 4.0 mA. -/
def iq : Rat := 4 / 1000

/-- MODEL ASSUMPTION: for a BTL stage near clipping, P_O scales with VDD²
(output swing ∝ supply). P_O(VDD) = 2.0 W × (VDD / 5 V)² into 4 Ω at 1 % THD. -/
def poAt (vdd : Rat) : Rat := po1pct5V4ohm * (vdd / 5) * (vdd / 5)

/-- MODEL ASSUMPTION: with a sine output, instantaneous load power is
P_O·(1 − cos 2ωt), peaking at 2·P_O; with η ≤ η_max the instantaneous supply current
peaks at ≥ 2·P_O / (η_max·VDD). Bulk-capacitor buffering is ignored (see README). -/
def iPeakLower (vdd : Rat) : Rat := 2 * poAt vdd / (etaMax * vdd)
/-- Average supply current lower bound P_O / (η_max·VDD). -/
def iAvgLower (vdd : Rat) : Rat := poAt vdd / (etaMax * vdd)

/-- Absolute maximum: supply 5.25 V. -/
def rating (pad : Sym) : Option Rating :=
  if pad == padVCC then some (.absMax (525 / 100)) else none

end CohdlVerify.NS4150B
