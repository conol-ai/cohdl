# FocDrive • single-axis BLDC controller

Schematic and static verification target. Power refers to three-phase **electrical**
output. No motor, gear efficiency or shaft torque is specified. Nominal bus 48 V.
Design point for the peak is a one-second burst from thermal equilibrium at
continuous load, followed by cooldown. Duration is a qualification target.

```
18–70 V → fuse → series rectifier → DC link ┬→ 3 × half bridge → U V W
                                  ↕ dump  └→ LM5164 → 12 V → TPS62162 → 3V3
       TIM1 six PWM + ARM → 3 × UCC27282 → six gates
STM32G431 ← ADC ← three INA181 + low-side shunts, link divider, heatsink NTC
          ↔ SPI1 ↔ TMAG5170 above diametric magnet
          ↔ FDCAN1 ↔ TCAN3413 + ESD + 120 Ω ↔ end of trunk
```

## Requirements and calculation model

Each R number names a CoHDL theorem. Numeric models use exact SI rationals.
Companion Lean checks bind functional roles to actual fitted MPNs and pads.
Figures marked **budget** are engineering inputs to validate on hardware.

| ID | Acceptance test |
|---|---|
| R1 | 18…70 V input, 48 V nominal. Allow 1.5 V total series loss, giving ≥16.5 V link. Stay within the buck application range and below 100 V static switch limits. |
| R2 | Deliver 200 W continuous at ≤22 A phase amplitude and ≤15 A input under the model below. |
| R3 | Deliver 450 W peak at ≤48 A amplitude and ≤33 A input under that model. |
| R4 | One U/V/W bridge, three complementary TIM1 pairs, 12 V gate rail. Both divider corners within 11.5…12.7 V and driver supply limits. |
| R5 | 20 kHz PWM, 500 ns commanded blanking. Retain ≥450 ns after driver skew. All three enables share a 10 kΩ pull-down and stay low with controller stopped (sequence). |
| R6 | Three bidirectional shunt channels. At ±48 A keep signal inside 0.1…3.05 V with the error budget below. |
| R7 | Full-turn magnetic rotor angle on SPI1 at 5 MHz with interrupt, CS pulled up. Check supply compatibility and clock ceiling. |
| R8 | CAN FD end node, 500 kbit/s arbitration and 2 Mbit/s data. Check physical interface, rail, termination and transceiver speed grade. |
| R9 | 3.3 V supply initial accuracy inside 3.15…3.45 V. Both buck loads below 1 A and MCU supply compatible. |
| R10 | Series reverse blocking, supplemental fuse and link TVS. Link monitor <3.05 V at 70 V including 1% divider error. PGOOD and temperature diagnostics reach MCU. |
| R11 | Thermal screen at peak. Shunt loss below rated power, junction estimate below 150 °C at 90 °C case under the stated loss budgets. |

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

**Sensing and heat.** Kelvin route each 1 mΩ shunt. PA4 buffered DAC1 sets a
1.65 V nominal reference. Budget 1.55…1.75 V including reference and additive
errors, 21 V/V effective gain ceiling including shunt spread vs nominal 20.
Peak excursion ≤1.008 V. A 1% high shunt at 48 A continuously dissipates
2.328 W. Check a conservative 6 mΩ hot MOSFET envelope (25 °C maximum
2.7 mΩ at 10 V), 10 W additional loss per FET and 1.1 V rectifier drop
at 33 A total with equal sharing. Use an isolated heatsink and monitor the
hottest case with the NTC. Require case ≤90 °C, validate sharing, interface
resistance, transient SOA, cooling and shutdown calibration experimentally.

**Auxiliaries.** Allocate 100 mA MCU, 100 mA CAN, 20 mA sensor, 30 mA
analog and 50 mA reserve (300 mA total). At 12 V allocate 200 mA to logic
conversion, 50 mA to quiescent loads and 200 nC per FET per cycle (118 nC
typical at 10 V). Total 274 mA. Allocations are ceilings to measure, not
datasheet maxima. LM5164 uses the 12 V example with 453 kΩ / 49.9 kΩ
feedback, ±1% and 1.181…1.218 V falling reference. The ideal divider model
excludes ripple injection and bias. TPS62162 initial accuracy excludes line,
load, layout and transient effects. Require the specified rail windows at load.

## Selected parts and primary evidence

| Function | MPN and package | Basis |
|---|---|---|
| Controller | STM32G431CBT6 LQFP48 | [ST DS12589 rev 6](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf) tables 12,13,17. 1.71…3.6 V, TIM1 PA8/9/10 + PB13/14/15, FDCAN1 PA11 RX and PA12 TX, SPI1 PA5/6/7, PA0…3 ADC, PA4 DAC. Local contract-bearing pin table follows @st/stm32 0.3.1 and reuses its qfp land. |
| Gate ×3 | UCC27282DRCR VSON10 | [TI SNVSAQ5B](https://www.ti.com/lit/ds/symlink/ucc27282.pdf) table 5-1, §§6.3,6.5,6.6,7.3.3. 5.5…16 V, HS to 100 V, 7 ns matching, integrated bootstrap diode, interlock without inserted dead time. |
| Bridge ×6 | CSD19536KCS TO-220 | [TI SLPS485C](https://www.ti.com/lit/ds/symlink/csd19536kcs.pdf) pp.1–3. 100 V, ±20 V gate, charge, resistance and 0.4 K/W junction-case limit. |
| Sense ×3 | INA181A1IDBVR SOT23-6 | [TI SBOS793H](https://www.ti.com/lit/ds/symlink/ina181.pdf) p.1, table 5-1, §§6.3,7.3.5. 20 V/V, −0.2…26 V common mode, 2.7…5.5 V supply. |
| Shunt ×3 | WSLP39211L000FEA 3921 | [Vishay 30176](https://www.vishay.com/docs/30176/wslp3921-wslp5931.pdf) pp.1–2, [order code](https://www.digikey.com/en/products/detail/vishay-dale/WSLP39211L000FEA/5215891). 1 mΩ ±1%, 9 W subject to terminal temperature. |
| Encoder | TMAG5170A1QDGKR VSSOP8 | [TI SBASAF4](https://www.ti.com/lit/ds/symlink/tmag5170.pdf) p.1, table 5-1, §6.3 and SPI timing. XY CORDIC 360°, 10 MHz SPI, 2.3…5.5 V. Calibrate eccentricity, field and latency before commutation. |
| Bus | TCAN3413DR SOIC8 and ESD2CANFD24DBZRQ1 SOT23 | [TI SLLSFS8A](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) p.1, table 4-1, §5.4. 3…3.6 V, 5 Mbit/s EMC rating. [TI ESD](https://www.ti.com/lit/ds/symlink/esd2canfd24-q1.pdf) p.1 and table 4-1, 24 V working. Common ground, no isolation. |
| Gate buck | LM5164DDAR PowerPAD SOIC8 | [TI SNVSAU4D](https://www.ti.com/lit/ds/symlink/lm5164.pdf) §§5.3,5.5, fig.7-1, table 7-1. 15…100 V application, 1 A, MSS1246T-683MLB 68 µH, 2 × 2.2 µF/100 V and 2 × 22 µF/25 V. |
| Logic buck | TPS62162DSGR WSON8 | [TI SLVSAM2E](https://www.ti.com/lit/ds/symlink/tps62162.pdf) §§7.3,7.5,9.2 and fig.35. 3…17 V, 1 A fixed 3.3 V, −3.5/+4% envelope, XFL3012-222MEC 2.2 µH. |
| Reverse | STPS60150CT TO-220AB | [ST tables 1–3](https://www.st.com/resource/en/datasheet/stps60150c.pdf) 150 V, dual 30 A, 0.7 K/W total. |
| Protection | 0881060UR SMD and SMCJ70A DO-214AB | [Littelfuse 881 pp.1,3](https://www.littelfuse.com/assetdocs/littelfuse-fuse-881-datasheet?assetguid=e4e02328-e60e-4fe4-a777-ed217fb41bea) 60 A 115 VDC, ≥6 oz copper at fuse. [TVS](https://www.digikey.com/en/products/detail/littelfuse-inc/SMCJ70A/762422) 70 V stand-off, **113 V at 13.3 A**. |
| Terminals | Würth 74650074 M4 THR | [drawing p.1](https://www.we-online.com/components/products/datasheet/74650074.pdf) 50 A at 20 °C. Verify hot derating by RMS current. |
| Link and temperature | Panasonic EEU-FC2A471 radial, TDK NTCG163JF103HT1 0603 | [FC](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEU-FC2A471/285737) 470 µF 100 V, [NTC](https://www.digikey.com/en/products/detail/tdk-corporation/NTCG163JF103HT1/5285707) 10 kΩ at 25 °C. |

## Integration limits

Use externally precharged, current-limited power, coordinated branch protection,
and a brake chopper on the **link** terminals. The diode blocks regeneration
into the supply. Keep link and switch transients below 90 V by installation
design and measurement. The TVS alone cannot guarantee this. Do not reverse
a live charged system. Discharge and verify before servicing. Fuse clearing,
short circuits, capacitor ripple current, magnet placement, creepage, actual
dead time at the gates, EMC and industrial qualification require physical
design and test. This is a prototype, unsafe to release for fabrication as-is.

## Implementation evidence and review notes

* ST DS12589 table 54 (CMOS load ≤8 mA on the chosen pins, VDD ≥2.7 V)
  bounds the PWM outputs by 0.4 V low and VDD − 0.4 V high. Compare
  with TI SNVSAQ5B §6.5, at its test conditions, 2.4 V rising maximum
  and 0.9 V falling minimum for HI/LI, 2 V enable and 0.7 V disable.
  R5 checks the PB1 leakage contribution at nominal pull resistance, separately
  from the discrete state model. Check turn-off with actual gate resistors
  and Miller coupling. Interlock alone supplies no blanking.
* UCC27282 §8.2 eqs. 2–3 motivate 2.2 µF bootstrap and 22 µF local
  bypass with 1 nF HF parallels. Budget 200 nC gate, 0.4 mA HB and
  50 µA leakage (§6.5), plus up to 1.27 mA through the 10 kΩ bleed.
  A 50 µs cycle costs about 286 nC at these budgets. A 0.5 V droop
  target needs ≥572 nF **effective**. Test bias derating, diode loss and
  refresh time, including startup. The 25 V bypass is just below twice
  the 12.7 V design ceiling, so check effective capacitance at temperature.
* [Coilcraft 540-2](https://www.coilcraft.com/getmedia/dec41de3-f4b7-4c07-b144-cc21921ccfd5/mss1246t.pdf)
  and [747-1/2](https://www.coilcraft.com/getmedia/f76a3c9b-4fff-4397-8028-ef8e043eb200/xfl3012.pdf)
  give the inductor patterns and electrical rows. L1 uses the B reel suffix
  from TI table 7-1. Coilcraft now prefers C. Verify sourcing, especially
  [TMK325B7226KMHT](https://www.digikey.com/en/products/detail/taiyo-yuden/TMK325B7226KMHT/5400883).
* [Littelfuse SMCJ table](https://www.littelfuse.com/~/media/electronics/datasheets/tvs_diodes/littelfuse_tvs_diode_smcj_datasheet.pdf.pdf)
  gives 1 µA reverse leakage at stand-off. At 70 V there is no allowance
  for additional supply tolerance. PGOOD reports gate supply regulation,
  not bridge overcurrent. The CAN circuit expects a second 120 Ω terminator
  on the cable. TI SLLSFS8A §5.8 gives 3 V maximum differential under
  normal 50…65 Ω bus load, approximately 75 mW per nominal terminator.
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
  drawing and sample before layout. The central 4.5 mm clearance hole
  under each M4 post is a mechanical choice. Verify drill, stack-up and
  terminal torque with the fabricator. No production geometry sign-off.
