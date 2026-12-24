# FocDrive Rev A | Layout review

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
[outline](foc.dxf) runs from (10,10) to (220,160). The **210 × 150** panel
reserves the west edge for the 150 mm diode cooler, the first 51 mm of width
for the DC input and 150 mm of the north edge for the bridge cooler.
The southeast corner leaves room to align the magnet without placing it
under the high-current loops. Connector cables and fans need additional space.

* The two [Fischer LAM 6 150 12 assemblies](https://www.tme.eu/Document/d5917be9b979f5b5c0ae269f8abd8098/LAM6%20150%2012V%20ME.PDF)
  have nominal 60 × 60 × 150 envelopes. Reserve x=61…211, y=−50…10
  for Q1…Q6 and x=−50…10, y=10…160 for D2. The combined nominal plan
  spans 270 × 210 before ducts, clamps, cable bends or tolerances. Support
  both on an external frame. Keep the two inlet paths independent.
* Stand the six TO-220s at y=13.5, tabs north. D2 stands at x=13.5,
  tab west. These 3.5 mm offsets are lead-row datums. Qualify lead forming,
  compression, insulating sleeves, clamp clearance and the exact frame
  offset on a mechanical sample. Every tab needs electrical isolation.
  RT1 sits below the centre cell. Verify its thermal lag. Provide independent
  airflow and temperature interlocks for both coolers per R11.
* Six 3.4 mm NPTHs take M3 hardware. Centres are (18,18), (62,18),
  (214,16), (212,152), (60,152), (18,152). Each has a 9 × 9 copper
  exclusion around the bore. The other two rule areas reserve x=58.5…61.5
  at y=54…74 and 90…147, leaving the buck entry open. The link also
  crosses north of this fence. Ground is shared throughout.
* Verify [Würth 74650074](https://www.we-online.com/components/products/datasheet/74650074.pdf)
  post installation, ring lug size, tool access and torque at the phase
  terminals between packages. Allow for the Ø16 × 40
  [Panasonic electrolytics](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/series/83482/model/85293)
  and check availability or qualify a substitute. The KiCad models and
  courtyards are incomplete. DRC cannot confirm assembly fit.

## Floor plan and access

| Area | Assembly and connections |
|---|---|
| West | J8 positive and J4 return from the external precharge circuit. F1 and D2 feed LINK. D3…D5 and the grading network sit beside C2. J2/J3 take the external brake chopper. |
| North | Three cells at 48 mm pitch. J5/J6/J7 are U/V/W. Each cell has a local bulk capacitor, ceramic bypass, 2EDL23N06PJ, gate network, shunt and INA181. Short sense branches pick off the shunt lands. Check for common copper error under load. |
| Centre | LM5164 and TPS62162 with their inductors and feedback networks. MCU PWM faces the bridge, crystal to the south. Some bypass and reset parts sit on the rear. J9 is the SWD socket. TP1/2/3 expose VDRV, ARM and GOOD. |
| East | J1 vertical CAN FD connector, D1, termination and U1. Pin 1 H, pin 2 L, pins 3/4 return. |
| South | U3 is the on-board Hall encoder at (168,140). Centre the magnet on its sensing axis and verify the air gap. TP4…TP10 at y=153 form a 2.54 mm pitch pogo interface, left to right GND, 3V3, SCK, MISO, MOSI, CS, IRQ. Use a high-impedance fixture. There is no cabled encoder or second SPI master. |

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
| LINK, 175 mm | Gross widths 14.4 + 9.4 mm × 0.07 mm | 2.42 mΩ | 0.54 W at 15 A, 2.96 W at 35 A |
| Phase, 20 mm | 6 mm per face × 2 × 0.07 mm | 0.55 mΩ | 0.27 W at 22 A, 1.26 W at 48 A |
| Eight 0.45 mm via barrels, 1.6 mm long | 8 × π × 0.45 × 0.025 mm² | 0.13 mΩ | 0.30 W at 48 A |

The cathode has eight nearby link vias. Each shunt has eight stitches on
each side of the resistor. The posts and TO-220 leads also join layers.
The narrow gate, sense and feedback tracks carry branch currents.

These estimates omit current crowding, unequal sharing, pad and hole
constrictions, the return path and solder joints. In particular the mount
at (62,18) reduces the combined LINK width there to about 8.3 mm before
other voids. Check the D2 lead exits, bridge terminals, shunt necks and
that mount with a field solver or resistance coupons and thermal imaging.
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

* The original UCC27282 VSON lands had 0.26 mm pin gaps and 0.275 mm
  to the ground paddle. The [SOIC version](https://www.ti.com/lit/ds/symlink/ucc27282.pdf#page=3) lacks the enable pin. U7/U9/U11
  now use Infineon 2EDL23N06PJ with 1.27 mm pitch and 0.60 mm land
  width, leaving 0.67 mm. The 1 nF bootstrap bypasses moved to 0603 for
  0.85 mm gaps. The revised layout routes the shared fault/enable line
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
angles, sides and physical pad maps with the export. KiCad CLI 10.0.9 with
`--refill-zones --all-track-errors --severity-all` reported **0 errors, 0 warnings, 0
unconnected items**. The board has 721 track segments, 339 vias and 58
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
