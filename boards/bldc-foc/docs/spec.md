# FocDrive • single-axis BLDC controller

Schematic and static verification target with a [routed prototype](layout.md). Power refers to three-phase **electrical**
output. No motor, gear efficiency or shaft torque is specified. Nominal bus 48 V.
Design point for the peak is a one-second burst from thermal equilibrium at
continuous load, followed by cooldown. Duration is a qualification target.

```
18–70 V → fuse → series rectifier → DC link ┬→ 3 × half bridge → U V W
                                  ↕ dump  └→ LM5164 → 12 V → TPS62162 → 3V3
       TIM1 six PWM + ARM → 3 × 2EDL23N06PJ → six gates
STM32G431 ← ADC ← three INA181 + low-side shunts, link divider, heatsink NTC
          ↔ SPI1 ↔ TMAG5170 above diametric magnet
          ↔ FDCAN1 ↔ TCAN3413 + ESD + 120 Ω ↔ end of trunk
```

## Requirements and calculation model

Each R number names a CoHDL theorem. Numeric models use exact rational values.
Companion Lean checks bind functional roles to actual fitted MPNs and pads.
The [trusted inputs](../formal/results/report.md#trusted-inputs) include
device ratings, characterization data and application-example values.
Lean checks pin voltages for both buck converters, the three gate drivers,
the MCU, all three current amplifiers, the encoder and the CAN transceiver
under the operating assumptions below. Other rating checks compare
design limits with these transcriptions. Figures marked **budget** are
engineering inputs to validate on hardware.

The capacitor grade checks cover C1–C51. The separate wiring screen uses
the differential budget for each physical pair of nets. LINK to GND uses
95 V. VDRV to GND, bootstrap pairs and the two ripple network pairs use
12.7 V. The logic, crystal, reset and signal nets to GND use 3.45 V.
These are screening assumptions. Verify actual peak differential voltages,
polarity, bias derating, ripple current and effective capacitance in the
application. The four polarized link capacitors have an explicit pad-order check.

| ID | Acceptance test |
|---|---|
| R1 | 18…70 V input, 48 V nominal. Allow 1.5 V total series loss, giving ≥16.5 V link. Stay within the buck application range and below 100 V static switch limits. |
| R2 | Deliver 200 W continuous at ≤22 A phase amplitude and ≤15 A input under the model below. |
| R3 | Deliver 450 W peak at ≤48 A amplitude and ≤33 A input under that model. |
| R4 | One U/V/W bridge, three complementary TIM1 pairs, 12 V gate rail. Both divider corners within 11.5…12.7 V and driver supply limits. |
| R5 | 20 kHz PWM, 750 ns commanded blanking. Retain ≥450 ns after driver skew. All three enables share a 10 kΩ pull-down and stay low with controller stopped (sequence). |
| R6 | Three bidirectional shunt channels. At ±48 A keep signal inside 0.1…3.05 V with the error budget below. |
| R7 | Full-turn magnetic rotor angle on SPI1 at 5 MHz with interrupt, CS pulled up. Check supply compatibility and clock ceiling. |
| R8 | CAN FD end node, 500 kbit/s arbitration and 2 Mbit/s data. Check physical interface, rail, termination and transceiver speed grade. |
| R9 | 3.3 V supply initial accuracy inside 3.15…3.45 V. Both buck loads below 1 A and MCU supply compatible. |
| R10 | Series reverse blocking, supplemental fuse and graded link clamps. Check DC grading at 70 V through 85 °C local ambient. Screen a selected positive 35 A 8/20 µs pulse using the mixed-condition clamp sum and a 5 V overshoot budget, retaining ≥5 V to 100 V ratings. Link monitor <3.05 V even at 95 V including 1% divider error. PGOOD and temperature diagnostics reach MCU. |
| R11 | Thermal screen at peak. Shunt loss below rated power, junction estimates below 150 °C with 60 °C inlet and shared site-to-inlet resistance ≤0.24 K/W. |

**Power model.** Balanced sinusoidal currents, usable phase voltage amplitude
0.85 × Vlink / √3 (SVPWM with a 15% reserve for sampling and bootstrap
refresh), motor displacement factor ≥0.9. These are operating conditions,
excluding stall and field weakening. P = 1.5 Vphase Ipk PF, so a conservative
coefficient is 0.866 × 0.85 × 0.9 times Vlink × Ipk. At 16.5 V the required
amplitudes are 18.30 and 41.17 A (12.94 and 29.11 A RMS approximately).
Separate DC calculation budgets 85% link-to-motor efficiency including
auxiliaries, giving ≤14.27 and ≤32.09 A. Current limits and minimum voltage
are tested together. This is capability at the specified operating point,
not power available at every speed. Sample in valid low-side windows, reconstruct
the third phase by KCL and inhibit PWM on stale samples, overcurrent, undervoltage,
overtemperature, invalid angle or lost communications. Use the internal comparator
to timer-break path for fast faults where configured. Firmware remains to be written.

**Sensing.** Kelvin route each 1 mΩ shunt. PA4 buffered DAC1 sets a
1.65 V nominal reference. Budget 1.55…1.75 V including reference and additive
errors, 21 V/V effective gain ceiling including shunt spread vs nominal 20.
Peak excursion ≤1.008 V. A 1% high shunt at 48 A continuously dissipates
2.328 W. R6 checks both that the actual shunt sets the input resistance
and that the reference and gain budgets leave ADC headroom.

**Auxiliaries.** Allocate 100 mA MCU, 100 mA CAN, 20 mA sensor, 30 mA
analog and 50 mA reserve (300 mA total). At 12 V allocate 200 mA to logic
conversion, 50 mA to quiescent loads and 200 nC per FET per cycle (118 nC
typical at 10 V). Total 274 mA. Allocations are ceilings to measure, not
datasheet maxima. LM5164 uses the 12 V example with 453 kΩ / 49.9 kΩ
feedback, ±1% and 1.181…1.218 V falling reference. In settled operation,
`design.regulated` assumes LINK is in its operating range and VDRV is
between the two feedback divider corners. The model excludes ripple
injection and bias. The kernel derives the 11.5…12.7 V window from
that relation and the reference range. It checks U5 VIN and the three
driver VDD pins on this net. TPS62162 initial accuracy excludes line,
load, layout and transient effects. Require the specified rail windows at load.

## R10 • voltage coordination

**DC grading.** D3 and D5 are TVS3300DRVR and TVS3300DRVRG4. D4 is a TVS0500DRVR. Connect
them in series from LINK to GND in that order. Each exposed pad returns to
its own anode. R33/R34/R35 are 33.2 kΩ, 33.2 kΩ and 4.99 kΩ in parallel
with the corresponding sections. Stand-off totals 71 V. Use 70 V including
tolerance and regeneration. A sum alone cannot guarantee local stand-off.

For a section with nominal resistance R and other sections totalling S,
R10 bounds its DC voltage by
`70 × 1.01R / (1.01R + 0.99S) + 1 µA × 1.01R`.
The first term maximizes passive division. The second covers the rise in
series current when the other sections leak and this one does not. The
increment in series current is a resistance-weighted average of individual
leakages. This assumes 0…1 µA per section and ±1% **installed** resistance,
including drift. Screen components and verify sharing over temperature.
The TI electrical characteristics tables (§7.6, p.6) give these **maximum**
reverse leakages at each device’s stand-off voltage.

| Device | 27 °C | 85 °C | 105 °C |
|---|---:|---:|---:|
| [TVS3300](https://www.ti.com/lit/ds/symlink/tvs3300.pdf#page=6) at 33 V | 150 nA | 600 nA | no maximum listed |
| [TVS0500](https://www.ti.com/lit/ds/symlink/tvs0500.pdf#page=6) at 5 V | 5.5 nA | 220 nA | 755 nA |

Use the larger 85 °C maximum **for the whole string** when estimating
the effect of leakage mismatch. The other sections can raise the voltage
of the least leaky section. The installed 1 µA budget includes 400 nA
above that 600 nA for leakage paths and uncertainty. Each `standby` clause
checks that the budget covers its device’s 85 °C maximum and that the
local ambient ceiling is ≤85 °C. The data points do not guarantee the
full installed envelope across intermediate bias, temperature or contamination.
Verify the 0…1 µA range and the ±1% total resistance limits on hardware.
No hot extrapolation above 85 °C is used.

| Section at 70 V | Bound with 600 nA | R10 bound with 1 µA | Allocation | Stand-off | Headroom above allocation |
|---|---:|---:|---:|---:|---:|
| D3 or D5 | 32.923 V | 32.936 V | 32.970 V (47.1%) | 33 V | 30 mV |
| D4 | 4.988 V | 4.990 V | 4.998 V (7.14%) | 5 V | 2 mV |

Voltage bounds are rounded up to the next mV. R10 checks the stronger
1 µA case with exact rationals and fitted resistance values. The resulting
headroom to stand-off exceeds 64 mV and 10 mV respectively before rounding
to the design allocations. Keep the grading network, with no additional
bus tolerance above 70 V. A section leakage budget of 3 µA would raise
the high-section bound to 33.003 V and fail this screen.

**Pulse envelope.** The design selects a single positive 35 A IEC 61000-4-5
8/20 µs pulse through the string because both §7.6 tables specify a maximum
at that current. This is a qualification target. Site-specific surge
exposure and upstream impedance still need assessment. The **89.5 V**
sum combines two TVS3300 maxima of 40 V each at 27 °C with zero initial
bias and one TVS0500 maximum of 9.5 V at 125 °C prebiased to 5 V.
The separate **5 V overshoot allowance** is an engineering assumption
for routing inductance, commutation and local reference
excursion. R10 compares 94.5 V to a 95 V node budget. The six VDS and
LM5164 VIN checks compare that budget plus 5 V margin with 100 V. The three driver VS limits are
600 V. VB is checked against 620 V absolute. See the [spacing table](layout.md)
for the PCB limits on these nets. The link electrolytics and input ceramics are 100 V.
R3/R4 now use 180 kΩ each over R7 at 10 kΩ. At 95 V the high measurement
corner is 2.619 V rounded up, below 3.05 V. This is a divider screen,
independent of ADC behavior when unpowered.

The pulse sum is **conditional**. Neither datasheet guarantees the assembled
string at hot, powered conditions. Require those ceilings at actual bias and temperature, including
the transient sharing during ramp and recovery. Measure each section,
LINK, VDS and HS at the pins. Reject excess overshoot and qualify negative
HS, bootstrap limits and gate ringing separately. No 10/1000 µs, repetitive
surge, negative surge or system immunity claim follows from this calculation.
The chopper handles sustained regeneration.

## R11 • shared forced-air cooler

**Custom mechanical requirement, subject to qualification.** Clamp D2 and
Q1…Q6 to one external spreader across the north edge. Allow 160 × 120 × 75 mm
including fans, with overhang and separate duct space as shown in the
[mechanical envelope](layout.md). Use separate regulated fan power.
Spring clamp each TO-220 through an insulating interface such as the
[Fischer WSC 220 sleeve](https://asset.conrad.com/media10/add/160267/c1/-/gl/003314901DS00/fiche-technique-3314901-fischer-elektronik-isolierschlauch-1-pcs.pdf)
(p.1, 0.4 K/W). Electrically isolate every tab and fastener. Qualify at
most **0.60 K/W case to site per package** including contacts. The cooler,
fan supply, clamps and interlocks are external to the PCB BOM.

Require **≤0.24 K/W from the hottest mounting site to inlet air** at
40…60 °C inlet for both load distributions below. This is a design assumption
for the custom assembly. Measure the maximum site rise divided by total
simultaneous D2 and bridge heat, including local spreading, inlet gradients
and airflow restriction. The screen uses steady-state resistance even for
peak power. Require airflow and overtemperature interlocks upstream. Measure
the D2 site separately because the board NTC is near the middle bridge.

* **Reverse diode.** Retain passive blocking even with the logic unpowered.
  ST tables 1–3 specify 150 V reverse, 30 A per die and 60 A per package
  under the stated half-duty tests. A charged link and reversed input at
  the two DC extrema impose 140 V. Reverse connection during surge is
  excluded. At 25 °C the pulsed VF maxima are 0.94 V at 30 A and 1.05 V
  at 60 A per die (380 µs). The 1.1 V installed ceiling is a qualification
  target. Use symmetric anode copper and measure current sharing and RMS
  ripple. Keep each die within its limits. ST's conduction estimate after
  table 3 gives 2 × (0.6 × 16.5 + 0.0053 × 16.5²) = 22.69 W at 33 A
  equally split DC. Size for **36.3 W** at peak and 16.5 W continuous
  instead. At peak this costs 8.1% of rated output and consumes 1.1 V of
  the 1.5 V series budget. The 85% link efficiency excludes this loss.
  Table 2 gives 1.0 K/W per die, 0.4 K/W coupling and 0.7 K/W combined.
  Bounding the hottest rise by 1.0 times **all** package loss covers
  unequal sharing.
* **Bridge.** TI SLPS485C §4.1 gives 2.7 mΩ maximum at 10 V gate drive,
  100 A and 25 °C. Figure 4-8 shows about 1.9× typical near 150 °C.
  Qualify 2.25× (6.075 mΩ) including spread, with ≥10 V enhanced VGS
  after ≤1.5 V of bootstrap and gate drops. Section 4.1 gives typical 8 ns rise,
  5 ns fall and 548 nC Qrr at the specified test points. The board uses
  4.7 Ω gate resistors. Budget 100 ns combined overlap, 700 nC recovery
  and 1.5 W residual per switch for output charge, dead-time conduction
  and other losses. Verify by double-pulse testing and calorimetry.
  At 20 kHz and 48 A, `70 × (48 × 100 ns / 2 + 700 nC) × 20 kHz + 1.5`
  gives 5.84 W per switch. Single-device loss is bounded by
  `Ipk² Rhot + Psw` = 19.8368 W. Balanced three-phase conduction
  uses the sum of squared sinusoidal currents, giving
  `1.5 Ipk² Rhot + 6 Psw` = 56.0352 W for the sink.
  TI §4.2 gives 0.4 K/W junction to case and 62 K/W junction to ambient.

### Combined load and limiting site

Let S = Pbridge + PD2 in watts. Each case sees the full shared rise
S × θsite plus its own interface rise. At peak, the allowable mounting-site
resistances for a junction strictly below 150 °C at a 60 °C inlet are

* D2 requires θsite < (90 − 36.3 × (0.60 + 1.0)) / 92.3352 ≈ 0.34570 K/W.
* The hottest FET requires θsite < (90 − 19.8368 × (0.60 + 0.4)) / 92.3352
  ≈ 0.75987 K/W.

D2 sets the limit. At the specified 0.24 K/W the following are calculated
upper screens for the stated loss assumptions.

| Quantity | Continuous | Peak |
|---|---:|---:|
| DC input / phase amplitude | 15 / 22 A | 33 / 48 A |
| Six FETs combined | 28.53045 W | 56.0352 W |
| Hottest FET, included above | 6.9603 W | 19.8368 W |
| D2 | 16.5 W | 36.3 W |
| S | 45.03045 W | 92.3352 W |
| Hottest site, 60 + 0.24 S | 70.81 °C | 82.16 °C |
| D2 case / junction | 80.71 / 97.21 °C | 103.94 / **140.24 °C** |
| Hottest FET case / junction | 74.98 / 77.77 °C | 94.06 / **102.00 °C** |

The 9.76 °C peak D2 headroom is conditional. For example, substituting
0.35 K/W gives 150.40 °C at D2 and must fail R11. The CoHDL quantities
use a temperature rise at one watt for each thermal coefficient. Lean
checks the peak with both heat sources and the ordering of currents.
Continuous values are engineering calculations using the same equations.

Qualify clamp pressure, fan operating range and loss of flow, thermal
coupling, transient SOA, shunt terminal temperature, board heating, ripple
current and shutdown thresholds before release. These calculations cannot
validate a heatsink installation or the one-second peak duration.

## Selected parts and primary evidence

| Function | MPN and package | Basis |
|---|---|---|
| Controller | STM32G431CBT6 LQFP48 | [ST DS12589 rev 6](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf) tables 12,13,17. 1.71…3.6 V, TIM1 PA8/9/10 + PB13/14/15, FDCAN1 PA11 RX and PA12 TX, SPI1 PA5/6/7, PA0…3 ADC, PA4 DAC. Local contract-bearing pin table follows @st/stm32 0.3.1 and reuses its qfp land. |
| Gate ×3 | 2EDL23N06PJXUMA1 PG-DSO-14 | [Infineon 2EDL23 family v2.9](https://www.infineon.com/assets/row/public/documents/24/49/infineon-2edl23-final-rev2.9-datasheet-en.pdf) tables 1–6, §§3.6–3.9 and fig.25. MOSFET variant, VDD and VBS 10…17.5 V, VS/VB absolute 600/620 V, integral bootstrap, active-high enable with open-drain fault output. |
| Bridge ×6 | CSD19536KCS TO-220 | [TI SLPS485C](https://www.ti.com/lit/ds/symlink/csd19536kcs.pdf) pp.1–3. 100 V, ±20 V gate, charge, resistance and 0.4 K/W junction-case limit. |
| Sense ×3 | INA181A1IDBVR SOT23-6 | [TI SBOS793H](https://www.ti.com/lit/ds/symlink/ina181.pdf) p.1, table 5-1, §§6.3,7.3.5. 20 V/V, −0.2…26 V common mode, 2.7…5.5 V supply. |
| Shunt ×3 | WSLP39211L000FEA 3921 | [Vishay 30176](https://www.vishay.com/docs/30176/wslp3921-wslp5931.pdf) pp.1–2, [order code](https://www.digikey.com/en/products/detail/vishay-dale/WSLP39211L000FEA/5215891). 1 mΩ ±1%, 9 W subject to terminal temperature. |
| Encoder | TMAG5170A1QDGKR VSSOP8 | [TI SBASAF4](https://www.ti.com/lit/ds/symlink/tmag5170.pdf) p.1, table 5-1, §6.3 and SPI timing. XY CORDIC 360°, 10 MHz SPI, 2.3…5.5 V. Calibrate eccentricity, field and latency before commutation. |
| Bus | TCAN3413DR SOIC8 and ESD2CANFD24DBZRQ1 SOT23 | [TI SLLSFS8A](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) p.1, table 4-1, §5.4. 3…3.6 V, 5 Mbit/s EMC rating. [TI ESD](https://www.ti.com/lit/ds/symlink/esd2canfd24-q1.pdf) p.1 and table 4-1, 24 V working. Common ground, no isolation. |
| Gate buck | LM5164DDAR PowerPAD SOIC8 | [TI SNVSAU4D](https://www.ti.com/lit/ds/symlink/lm5164.pdf) §§5.3,5.5, fig.7-1, table 7-1. 15…100 V application, 1 A, MSS1246T-683MLB 68 µH, 2 × 2.2 µF/100 V and 2 × 22 µF/25 V. |
| Logic buck | TPS62162DSGR WSON8 | [TI SLVSAM2E](https://www.ti.com/lit/ds/symlink/tps62162.pdf) §§7.3,7.5,9.2 and fig.35. 3…17 V, 1 A fixed 3.3 V, −3.5/+4% envelope, XFL3012-222MEC 2.2 µH. |
| Reverse | STPS60150CT TO-220AB | [ST tables 1–3](https://www.st.com/resource/en/datasheet/stps60150c.pdf) 150 V, dual 30 A, 0.7 K/W total. |
| Protection | 0881060UR SMD | [Littelfuse 881 pp.1,3](https://www.littelfuse.com/assetdocs/littelfuse-fuse-881-datasheet?assetguid=e4e02328-e60e-4fe4-a777-ed217fb41bea) 60 A 115 VDC, ≥6 oz copper at fuse. |
| Link clamps | TVS3300DRVR, TVS3300DRVRG4 and TVS0500DRVR WSON6 | [TI SLVSDO2C](https://www.ti.com/lit/ds/symlink/tvs3300.pdf) and [TI SLVSED2C](https://www.ti.com/lit/ds/symlink/tvs0500.pdf) §§6, 7.4, 7.6 and DRV0006A example layout with [custom D4/D5 copper](layout.md). Stand-off 33/5 V and 35 A clamps 40/9.5 V under the conditions above. |
| Terminals | Würth 74650074 M4 THR | [drawing p.1](https://www.we-online.com/components/products/datasheet/74650074.pdf) 50 A at 20 °C. Verify hot derating by RMS current. |
| Link and temperature | Panasonic EEU-FC2A471 radial, TDK NTCG163JF103HT1 0603 | [FC](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEU-FC2A471/285737) 470 µF 100 V, [NTC](https://www.digikey.com/en/products/detail/tdk-corporation/NTCG163JF103HT1/5285707) 10 kΩ at 25 °C. |

## Integration limits

**Precharge is external at J8/J4.** A cabinet controller must manage
source current and isolation. The four 470 µF capacitors alone store
½ × 1.88 mF × 70² = 4.606 J nominal. With ARM held low, start the fans,
verify polarity and discharged state, then ramp the current-limited source.
For example, a 100 V/s ramp takes 0.7 s to 70 V and draws 188 mA into
the nominal bulk alone. Allow for actual capacitance, buck startup and
control loads. Monitor link tracking, abort on timeout or excessive
inrush and close any bypass only after verifying the remaining voltage
difference meets the contactor and source inrush limits. Enable torque
only after rail, cooling and brake checks. No hot plugging.

**Brake chopper is external at J2/J3.** The series diode prevents power
return. Required dump energy depends on motor inertia, speed and duty,
which are unspecified. Install an independent voltage-triggered switch
and resistor sized to absorb the worst stop including failure of the
controller. Maintain ≤70 V on LINK including response overshoot. Reserve
headroom below 70 V for regeneration by reducing the supply set point.
Inhibit regenerative operation without this headroom and a working dump.
The 70 V endpoint covers motoring only. Provide external branch protection,
discharge and verification before service. Never reverse a charged system.
Fault clearing, ripple, magnet placement, creepage, actual dead time, EMC
and industrial qualification require physical design and testing.
This prototype is unsafe to release for fabrication as-is.

## Implementation evidence and review notes

* ST DS12589 table 54 (CMOS load ≤8 mA on the chosen pins, VDD ≥2.7 V)
  bounds the PWM outputs by 0.4 V low and VDD − 0.4 V high. Compare
  with Infineon table 5 at its test conditions, 2.4 V rising maximum
  and 0.7 V falling minimum for HIN, LIN and EN. PB1 commands all three
  EN-/FLT pins through R36 (470 Ω ±1%). R1 (10 kΩ) and C1 remain at ARM.
  With three 100 µA high-input loads and 3.45 V / 9.9 kΩ, R36 drops at most
  0.308 V under this load model. Use 0.32 V in the driver clauses, leaving
  2.43 V high at minimum logic supply. A hard fault clamp draws at most
  3.45 V / 465.3 Ω = 7.42 mA. At 70 Ω fault on-resistance the simple divider
  gives at most 0.452 V. R4 and R5 use the selected R1 and R36 tolerances
  for the high-level drop. R5 checks the two fault cases and compares
  the DC dissipation against each resistor's nominal power rating. With
  both parts widened to 5%, the modeled drop reaches 0.3273 V and the
  0.32 V budget fails. These are bench targets. Verify derating, loading and fault release
  over temperature, including transient GPIO contention and startup.
  Read the actual line at TP2. A high PB1 readback alone cannot detect
  downstream faults. Require independent overcurrent shutdown and latched
  restart inhibit. The shared fault output can auto-clear. PGND returns to
  the low-side source and GND to logic ground. A 48 mV nominal shunt
  signal is well below table 5's 0.4 V minimum trip threshold.
* Set 750 ns blanking at 20 kHz. Table 6 gives MOSFET turn-off up to
  440 ns and turn-on down to 210 ns. R5 retains 520 ns by subtraction at
  these test conditions. Measure at actual VDD, temperature, load and
  gate resistance. Require at least 0.3 µs input pulses (table 3) and
  enforce sufficient bootstrap refresh. For a released PB1, 150 nA into
  the nominal 10 kΩ pull raises ARM by 1.5 mV. At +1%, the same leakage
  gives 1.515 mV. The Lean witness `PowerPath.release_corner` verifies that
  the nominal bound fails at that corner. R5 separately checks the rise
  against 0.7 V. This models PB1 leakage alone. Include the other loads,
  C1, bias and power transitions in qualification. The Boolean sequence
  model has no voltages or delays.
* Use 2.2 µF bootstrap and 22 µF local bypass with 1 nF HF parallels.
  Budget 200 nC gate, 0.4 mA floating supply and 50 µA leakage (design
  allowances, compare 300 µA IQBS and 12.5 µA ILVS in table 5), plus
  up to 1.27 mA through the 10 kΩ bleed. The integrated diode's 1.2 V
  maximum at 0.3 mA does not bound its drop during refresh. The combined
  1.5 V loss budget is tight. Verify VBS and actual VGS at minimum rail,
  full switching load and worst duty before relying on the R11 screen.
  A 50 µs cycle costs about 286 nC at these budgets. A 0.5 V droop
  target needs ≥572 nF **effective**. Test bias derating, diode loss and
  refresh time, including startup. The 25 V bypass is just below twice
  the 12.7 V design ceiling, so check effective capacitance at temperature.
* [Coilcraft 540-2](https://www.coilcraft.com/getmedia/dec41de3-f4b7-4c07-b144-cc21921ccfd5/mss1246t.pdf)
  and [747-1/2](https://www.coilcraft.com/getmedia/f76a3c9b-4fff-4397-8028-ef8e043eb200/xfl3012.pdf)
  give the inductor patterns and electrical rows. L1 uses the B reel suffix
  from TI table 7-1. Coilcraft now prefers C. Verify sourcing, especially
  [TMK325B7226KMHT](https://www.digikey.com/en/products/detail/taiyo-yuden/TMK325B7226KMHT/5400883).
* PGOOD reports gate supply regulation. The board needs a separate
  bridge overcurrent response. D1 is screened for an installation
  with at most 12 V magnitude on either bus wire to local ground.
  Validate transceiver common mode independently. The CAN circuit expects a second
  120 Ω terminator on the cable. TI SLLSFS8A §5.8 gives 3 V maximum
  differential under normal 50…65 Ω bus load, approximately 75 mW per
  nominal terminator. The dominant 50 Ω test-point ICC maximum of 60 mA
  fits the CAN allocation. Check other modes and the complete load separately.
* The [Abracon drawing](../../../lib/osc/docs/abracon-abm8-272-t3.pdf)
  p.2 specifies 12 MHz, CL 10 pF. Two 15 pF capacitors assume 2.5 pF
  parasitic load. Remaining resistor, filter and decoupling selections are
  design choices, with nominal values, tolerances, voltage and size per the
  pinned [Yageo parts](../../../lib/passive/src/) and its
  [sources](../../../lib/passive/docs/README.md). Verify oscillator startup and
  margins across PVT, ADC settling and the DAC reference load.
* The direct PDF requests for Würth and Littelfuse 881 returned HTTP 403.
  Their linked manufacturer documents were readable through web search.
  The first Vishay PDF path returned 404. The corrected 30176 link above
  provided the pad table. The 881 drawing transcription was ambiguous.
  F1 assumes 3 × 10 mm lands with an 8 mm gap. Check against the actual
  drawing and sample before fabrication. The central 4.5 mm clearance hole
  under each M4 post is a mechanical choice. Verify drill, stack-up and
  terminal torque with the fabricator. No production geometry sign-off.
