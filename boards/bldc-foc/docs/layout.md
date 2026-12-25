# FocDrive Rev B | Layout review

Open [bldc-foc.kicad_pro](../pcb/bldc-foc.kicad_pro) and its
[filled board](../pcb/bldc-foc.kicad_pcb) together in KiCad 10. Keep
[the custom rule](../pcb/bldc-foc.kicad_dru) alongside them. The board
under `out/` is the placement export and will be overwritten on build.

**Prototype only.** All 69 nets are connected. Fabrication depends on
selective heavy copper at F1, mechanical fit checks and a review of spacing,
losses and switching loops. [R1–R11](spec.md) describe operating assumptions.
The Lean checks stop at the schematic and the specified arithmetic models.

## Mechanical envelope

Dimensions are in mm in KiCad coordinates with +y down. The closed
[outline](foc.dxf) runs from (10,10) to (134,92). Rev B is **124 × 82 mm**,
10,168 mm², a 67.7% area reduction from Rev A. The long edge fits the
seven TO-220s while the three 31 mm cells give the post, shunt, driver
and sensing circuit their own local space. The extra depth accommodates
the four electrolytics, the buck inductors and an accessible test edge.

* Stand all seven TO-220s with tabs facing north. The row of centre
  leads is 3.5 mm in from the edge at y=13.5. From west to east the
  mounting datums are D2 at x=25, Q2/Q1 at 37/54, Q4/Q3 at 68/85 and
  Q6/Q5 at 99/116. The closest centres are 12 mm apart. Use an external
  frame and individual insulated spring clamps. Verify lead forming,
  tab registration, preload, insulation, fastener clearances and access
  to the phase posts on a mechanical sample.
* Reserve a **160 × 120 × 75 mm** custom forced-air assembly including
  fans, centred on the north edge with x=−8…152, y=−110…10. This allows
  18 mm overhang per end. The combined nominal plan is 160 × 202 before
  ducts, clamps, cable bends and tolerances. Do not carry its mass on
  the board. Direct fresh air toward the D2 end and check site gradients.
* Six 3.4 mm NPTHs take M3 hardware. Centres are (15.5,15.5),
  (128.5,15.5), (128,86), (62,86), (39,86), (16,86). Each retains a 9 × 9
  exclusion around the bore. Only the boundary feature's two fence
  rectangles changed in the footprint library. They span x=37.5…40.5
  at y=53…65 and 78…82. The lower fence meets the mounting exclusion.
  The opening feeds U4 at (46,73). The northern LINK distribution
  crosses above the fence. Ground is shared throughout.
* Verify [Würth 74650074](https://www.we-online.com/components/products/datasheet/74650074.pdf)
  post installation, ring lug size, tool access and torque at the phase
  terminals between packages. Allow for the Ø16 × 40
  [Panasonic electrolytics](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/series/83482/model/85293)
  and check availability or qualify a substitute. The KiCad models and
  courtyards are incomplete. A nominal Ø16 body check gives only
  about 0.27 mm from C2 to the nearest R33 land and 0.38 mm from
  C3…C5 to adjacent bypass lands. Verify body tolerances, placement
  accuracy and rework access. DRC cannot confirm assembly fit.

## Floor plan and access

| Area | Assembly and connections |
|---|---|
| West | J8 positive and J4 return from the external precharge circuit. F1 and D2 feed LINK. D3…D5 and the grading network sit beside C2. J2/J3 take the external brake chopper. |
| North | Three cells at 31 mm pitch. J5/J6/J7 are U/V/W. Each cell has a local bulk capacitor, ceramic bypass, 2EDL23N06PJ, gate network, shunt and INA181. Short sense branches pick off the shunt lands. Check for common copper error under load. |
| Centre | LM5164 at (46,73) and TPS62162 at (73,74) with their inductors and feedback networks. MCU at (94,66) with PWM facing the bridge, crystal to the south. Some bypass and reset parts sit on the rear. J9 at (81,85) is the SWD socket. TP1/2/3 expose VDRV, ARM and GOOD. |
| East | J1 at (125,61), vertical CAN FD connector, D1, termination and U1. Pin 1 H, pin 2 L, pins 3/4 return. |
| South | U3 is the on-board Hall encoder at (109,78). Centre the magnet on its sensing axis and verify the air gap. TP4…TP10 at y=88 form a 2.54 mm pitch pogo interface, left to right GND, 3V3, SCK, MISO, MOSI, CS, IRQ. Use a high-impedance fixture. There is no cabled encoder or second SPI master. |

## Shared cooler acceptance

**Design assumption to qualify on the installed cooler:** at inlet air
≤60 °C the hottest of the seven mounting sites must rise by ≤0.24 K per
watt of combined D2 and bridge loss. Apply the temperature limit at the
worst site, including spreading from the concentrated diode load. The
envelope is a space allocation. It supplies no evidence of thermal performance.

The [R11 calculation](spec.md#r11--shared-forced-air-cooler) uses
0.60 K/W case to site and 1.0 K/W junction to case for the full D2 loss
or 0.4 K/W for the hottest switch. At 92.3352 W total, D2 permits less
than (90 − 1.60 × 36.3) / 92.3352 ≈ 0.34570 K/W. A FET permits less
than (90 − 1.00 × 19.8368) / 92.3352 ≈ 0.75987 K/W. The D2 limit governs.

| Load | Bridge + D2 | Hottest site | D2 junction | FET junction |
|---|---:|---:|---:|---:|
| Continuous | 28.53 + 16.50 W | 70.81 °C | 97.21 °C | 77.77 °C |
| Peak, steady-state screen | 56.04 + 36.30 W | 82.16 °C | 140.24 °C | 102.00 °C |

Require independent fan power, upstream loss-of-flow and overtemperature
shutdown, and a sensor at D2. RT1 under the centre cell cannot verify
D2 temperature. Test with simultaneous heat loads and maximum inlet
temperature before relying on the 150 °C junction target.

## Stack and current paths

The nominal 1.60 mm stack uses six 70 µm copper layers, FR4 gaps of
0.16/0.25/0.34/0.25/0.16 mm and nominal 10 µm masks. Confirm pressed
thickness, dielectric data and plating with the fabricator.

| Layer | Function |
|---|---|
| F.Cu, B.Cu | Paired VIN, FUSED, phase and low-side source pours, switch and bypass lands, local escapes and signal routing |
| In1.Cu, In4.Cu | GND reference and current return pours, interrupted by holes, keepouts and antipads |
| In2.Cu | Northern LINK spine and west feed, 12 V VDRV region |
| In3.Cu | Parallel LINK feed, 3.3 V VDD region |

**Fabrication hold at F1.** [Littelfuse 881 p.3](https://m.littelfuse.com/~/media/electronics/datasheets/fuses/littelfuse_fuse_881_datasheet.pdf.pdf#page=3)
calls for at least 210 µm copper at the fuse. Specify a selective heavy copper
process on both top fuse lands and their feeds, including the transition to
the two rows of ten vias per end. A note on Cmts.User flags this. KiCad's
uniform layer thickness cannot encode the local buildup. Do not order the
default uniform stack. Confirm flatness, etch and paste geometry, land
dimensions, copper transition, solderability and fuse derating with the
vendor. Rework the input if that process is unavailable.

### Resistance screen

Use 23 nΩ·m as a hot-copper design assumption and 25 µm minimum via wall
as a fabrication target. For a rectangular section, R in mΩ is
0.023 × length in mm / area in mm². P = I²R. The 35 A comparison exceeds
the 33 A peak DC budget. Phase amplitude reaches 48 A. R10's 35 A surge
has a separate time profile. Figures below use constant current through
idealized sections to expose sensitivity to width.

| Section | Assumed effective section | R | Loss |
|---|---|---:|---:|
| Entry, 25 mm | 10 mm per face × 2 × 0.07 mm | 0.41 mΩ | 0.50 W at 35 A |
| LINK, 75 mm from D2 to far leg | Gross widths 14.4 + 11.4 mm × 0.07 mm | 0.96 mΩ | 0.21 W at 15 A, 1.17 W at 35 A |
| Phase, 20 mm | 6 mm per face × 2 × 0.07 mm | 0.55 mΩ | 0.27 W at 22 A, 1.26 W at 48 A |
| Eight 0.45 mm via barrels, 1.6 mm long | 8 × π × 0.45 × 0.025 mm² | 0.13 mΩ | 0.30 W at 48 A |

The cathode has a two-column bank of eight link vias, with the anodes
feeding around the bank on both faces. Each shunt has eight stitches
on each side of the resistor. The posts and TO-220 leads also join layers.
The narrow gate, sense and feedback tracks carry branch currents.

These estimates omit current crowding, unequal sharing, pad and hole
constrictions, the return path and solder joints. Phase post holes and
via fields perforate both LINK layers. Check the two D2 anode necks
beside the mounting exclusion and cathode bank, the link spine, bridge
terminals and shunt exits with a field solver or resistance coupons
and thermal imaging.
Measure drop and temperature at continuous load and during the one-second
peak with 60 °C inlet air. Copper ampacity and R11 cooling remain unqualified.

## Copper spacing and creepage review

The previous [specification](spec.md) deferred creepage qualification.
R10 limits the positive link and bridge node budget to 95 V including
overshoot. Spacing uses the peak **between conductors**. A high-side gate
can reach 95 + 12.7 = 107.7 V to logic ground. A charged 70 V link with
−70 V at the input puts 140 V across D2. Do not reverse a charged drive
or combine reversal with surge.

Use IPC-2221B table 6-1 B2, uncoated external conductors through 3050 m,
as reproduced in [TI's Analog Engineer's Pocket Reference, p.56](https://www.ucg.ac.me/skladiste/blog_12766/objava_11357/fajlovi/Analog%20Engineer%E2%80%99s%20Pocket%20Reference.pdf#page=56).
The 31–50, 51–100 and 101–150 V rows all require 0.60 mm. Apply that
floor to all six copper layers and to each HV net against **every different
net**, even where two conductors normally move together. No mask credit.
The 3 mm all-layer fences remain in place. They exceed this floor locally,
with the buck opening and northern crossing governed by the same net rules.

| KiCad nets | Voltage screen or reason | Clearance |
|---|---|---:|
| VIN, FUSED, LINK | 70 V DC, protected link budget 95 V, D2 reversal case above | HV 0.60 mm |
| PH_U, PH_V, PH_W | Commutating nodes and driver VS, up to 95 V | HV 0.60 mm |
| Each of u, v, w with suffix ::BOOST, ::HO, ::GH | Floating supply, driver output and MOSFET gate, up to 107.7 V | HV 0.60 mm |
| rails::SW12, rails::BST | First buck switch and floating bias. Screen to 100.5 V using 95 V + 5.5 V absolute differential ceiling from [LM5164 §6.1](https://www.ti.com/lit/ds/symlink/lm5164.pdf). | HV 0.60 mm |
| STACK_H, STACK_L | Lower two clamp sums 49.5 V and 9.5 V under the mixed R10 conditions. Include both nodes conservatively. | HV 0.60 mm |
| DIV | Intermediate node of the 180 kΩ + 180 kΩ + 10 kΩ monitor, about 48.8 V at 95 V nominal ratios | HV 0.60 mm |
| VDRV, ::LO, ::GL, ::KELVIN and remaining control, sense, ground and communications nets | Ground-referenced 12.7 V gate rail and low-side signals, 3.3 V logic, CAN installation limit 12 V. The ripple injection node is RC filtered near VDRV. Verify transients in hardware. | Default 0.20 mm between LV nets |
| D3 internal pad pairs only | LINK cathode pads 4–6 to STACK_H exposed pad 7 in the TI DRV0006A pattern | 0.25 mm exception |

**This is a board copper screen with one explicit exception.** D3 does
not achieve the B2 target inside the footprint. The exception does not cover
traces, vias, pours or other packages. The assembled board needs a separate
termination and creepage review. For example, A6 in the same table calls
for 0.80 mm at 101–150 V. D2's PCB lands are 0.64 mm apart. Confirm
package metal, solder fillets, contamination, altitude, CTI and applicable
equipment insulation requirements. No isolation or IPC compliance claim.

### Changes required by the spacing check

* Before Rev B, the original UCC27282 VSON lands had 0.26 mm pin gaps and 0.275 mm
  to the ground paddle. The [SOIC version](https://www.ti.com/lit/ds/symlink/ucc27282.pdf#page=3) lacks the enable pin. U7/U9/U11
  now use Infineon 2EDL23N06PJ with 1.27 mm pitch and 0.60 mm land
  width, leaving 0.67 mm. The 1 nF bootstrap bypasses moved to 0603 for
  0.85 mm gaps. The layout routes the shared fault/enable line
  via R36 and connects each PGND to its own shunt source side. See
  [R5 and the driver notes](spec.md) for the 750 ns timer setting,
  interlock and refresh checks. Do not use the old timing configuration.
* D3 retains its standard pattern. D5 uses TI's separately orderable
  TVS3300DRVRG4 (same package and marking, [ordering table p.16](https://www.ti.com/lit/ds/symlink/tvs3300.pdf#page=16)).
  D4 and D5 use a custom exposed copper land 0.6 × 1.6 mm, recessed
  0.4 mm on the cathode side, leaving 0.65 mm. This retains 60% of
  the original EP land area. The package metal spacing is unchanged.
  Require manufacturer and assembler review of solder coverage, wetting,
  surge performance and thermal transfer before manufacture.
* U4's exposed land is 2.55 × 3.4 mm, giving 0.65 mm to the pin lands.
  Review heat transfer and stencil coverage. C13 moved 0.25 mm north.
  Two 0.6/0.3 mm link vias now clear its ground land. Keep the
  heavy-copper hold at F1 described above.
* [spacing.py](../pcb/spacing.py) checks all 20 HV assignments against
  the project. The pad check requires an explicit class review of every
  net, including the 49 LV nets. The router uses separate obstacle distances for HV and
  ordinary copper, including vias and same-net reuse. The negative
  control injects a 0.50 mm trace gap to GND on each of the 20 nets
  in a temporary board. KiCad rejected all 20 specific trace pairs.
  Removing the custom rule and refilling in a second test yields exactly
  three 0.25 mm violations, all between D3 pads 4, 5, 6 and pad 7.
  The control checks KiCad 10.0.9 English pad descriptions.

## Checks and regeneration

From the board directory with KiCad CLI and matching Python bindings installed,

```sh
../../target/release/cohdl build . --emit kicad_pcb
python3 pcb/check.py
python3 pcb/test_spacing.py
```

The [check](../pcb/check.py) compares all 139 footprint references, positions,
angles, sides and physical pad maps with the export. It also checks the
outline and all 26 keepouts across six copper layers. KiCad CLI 10.0.9 with
`--refill-zones --all-track-errors --severity-all` reported **0 errors, 0 warnings, 0
unconnected items**. The board has 741 track segments, 324 vias and 54
copper zones. There are no DRC exclusions. The minimum track width is
0.20 mm. KiCad's default ignored checks include missing courtyards.
Check gate ringing, Kelvin accuracy, ADC noise, SPI timing, CAN signal
integrity and EMI on hardware. The signal routes have no impedance or
length-matching guarantee.

[route.py](../pcb/route.py) builds the pours and escapes, then compiles
[grid.cpp](../pcb/grid.cpp) with g++ for two-surface grid routing. This
is specific to this revision's placement and references. **Regeneration
overwrites the routed file.** Run on a disposable copy, preserve the
project and custom rules and review the result. KiCad assigns new UUIDs.

```sh
python3 pcb/route.py
kicad-cli pcb drc --refill-zones --save-board --severity-all --all-track-errors -o /tmp/foc-drc.txt pcb/bldc-foc.kicad_pcb
python3 pcb/check.py
python3 pcb/test_spacing.py
```
