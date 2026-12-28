# RP2350B, RP2354A and RP2354B integration notes

Page numbers are physical PDF pages of the package copies listed in
[README.md](README.md). RP2350 Datasheet build d126e9e-clean, Table 1
(p. 14), identifies the products below. Hardware design with RP2350,
Release 3, pp. 4-5 and 12, independently describes the population options.

| Product | Body | Bank 0 | ADC inputs | Flash in package | Ground paddle |
|---|---|---|---|---|---|
| RP2350B | QFN-80, 10 mm square | GPIO0-47 | GPIO40-47 | none | 81 |
| RP2354A | QFN-60, 7 mm square | GPIO0-29 | GPIO26-29 | 2 MB | 61 |
| RP2354B | QFN-80, 10 mm square | GPIO0-47 | GPIO40-47 | 2 MB | 81 |

Use the product names as printed. No separate logistics code, packing
suffix, availability, temperature grade or die stepping is asserted.
Section 14.4 (p. 1332) separates package letters from revision and die
markings. Do not use the TBD thermal data in Tables 1423-1424 or assume a
QFN-80 moisture classification (pp. 1329-1334).

## Pin audit and board obligations

Figures 148-149 (p. 1335) and Tables 1426-1432 (pp. 1336-1339) give the
top views, pin types and supplies. Section 14.3 extends each package map
to its flash option. In Table 1432 the QFN-60 IOVDD list duplicates
QSPI_IOVDD 54 and omits 1. Figures 2 and 148 place IOVDD at 1 and
QSPI_IOVDD at 54. On QFN-80, the stray GPIO11 text near 15 in the
pinout is resolved by Tables 1427 and 1432 (GPIO11 at 9, IOVDD at 15).
The exposed metal is the ground connection. Solder it to ground and tie
VREG_PGND externally to ground too. The paddle numbers are library
assignments following the last perimeter pin.

ADC aliases count from zero in each row above. These pads have digital
IOVDD and analogue ADC_AVDD functions. Do not extend the fault tolerance
of the other Bank 0 pins to the ADC inputs (Table 1426). RUN is active
low. The new symbols require an explicit connection to reset circuitry
or IOVDD despite its pull-up (pp. 17, 498, 1338). SWD and the crystal
interface use IOVDD. BOOTSEL needs a crystal or a driven XIN clock
(default 12 MHz, pp. 17, 375-376). With driven XIN leave XOUT open.
USB data pads can be multiplexed. For USB use 27 ohm series resistors
on both lines (pp. 17, 22-23, 1338-1339).

## Memory interface

Bank 1 exposes six digital IOs (Tables 5 and 1428). QMI normally drives
SCLK and SS (CS0n). SS also selects BOOTSEL when sampled low at reset.
On RP2350B wire external memory for flash XIP. Without a memory bus,
e.g. for OTP boot or SWD control, Bank 1 can instead serve GPIO or the
listed alternate functions. The optional connections describe external
routing, not an assurance of bootability.

On RP2354A and RP2354B all six lines also reach the stacked W25Q16JVWI
die, even when left unrouted. Keep stubs short and account for flash
current in decoupling. Do not treat the bus as six free GPIOs or connect
a second memory to SS. Use Bank 0 QMI CS1n (GPIO0, 8, 19 or, on B only,
47, Table 3 pp. 19-21) with shared clock and data. At BOOTSEL, SD1 high
selects UART on SD2 TX and SD3 RX. With SS low keep SCLK quiet to keep
flash data high impedance. External programming requires holding RUN low.
The flash hardware reset input is inaccessible. Its 133 MHz clock limit
alone does not qualify system timing (section 14.3, pp. 1331-1332).

## Power domains

Table 1441 (pp. 1344-1345) gives these supply specifications in volts.
An instance-wide voltage_rating cannot check them. Check every net
separately, including when USB, ADC or external memory is unused.

| Supply | Min | Typical | Max |
|---|---:|---:|---:|
| IOVDD | 1.62 | 1.8 or 3.3 | 3.63 |
| QSPI_IOVDD on RP2350B | 1.62 | 1.8 or 3.3 | 3.63 |
| QSPI_IOVDD on RP2354A and RP2354B | 2.97 | 3.3 | 3.63 |
| DVDD | 1.05 | 1.1 | 1.16 |
| VREG_VIN | 2.7 | 3.3 | 5.5 |
| VREG_AVDD | 3.135 | 3.3 | 3.63 |
| USB_OTP_VDD | 3.135 | 3.3 | 3.63 |
| ADC_AVDD | 1.62 | 3.3 | 3.63 |

**RP2354A and RP2354B require 3.3 V QSPI_IOVDD** per the note on
p. 1345. With an additional GPIO-selected flash or PSRAM, IOVDD must
also be 3.3 V. Section 14.3 (p. 1332) separately specifies 2.7 to 3.6 V
for the flash supply. These limits differ from Table 1441 at both ends.
Design for nominal 3.3 V. Pending manufacturer clarification, rely on
neither discrepant interval and do not infer a new rating by intersection.

For low voltage IO check VOLTAGE_SELECT for the corresponding bank
(pp. 442, 1345). DVDD short transients should stay within +/-100 mV.
ADC performance degrades below 2.97 V. Power VREG_VIN and VREG_AVDD up
together (p. 444). In buck mode LX needs an external inductor and FB
senses filtered output. Connect DVDD externally. With external 1.1 V
core power, follow Figure 21 (pp. 452-453), keep both regulator supplies,
ground FB, omit the inductor and disable the regulator in software.
Follow section 6.3.8 for layout, especially LX copper relief.

## Land and process audit

Top view, origin at package centre, right and down positive. Starting at
upper left, count down the left, right along the bottom, up the right
and left along the top. Dimensions below are in mm.

* Figure 144 (p. 1329) matches the existing QFN-60 land. Spans 7.75 and
  6.00 give row radius 3.4375 and length 0.875. Fifteen 0.20 wide
  lands at 0.40 pitch span 5.80. The courtyard is 8.25 square.
* Figure 146 (p. 1331) is specific to the reduced-paddle Raspberry Pi
  QFN-80. Spans 10.573 and 9.013 give (10.573 + 9.013)/4 = 4.8965
  row radius and (10.573 - 9.013)/2 = 0.78 length. Twenty 0.22 wide
  lands at 0.40 pitch span 7.82 with 0.18 gaps. Library choices are
  rectangular corners (no radius dimension), an 11.2 square courtyard
  with 0.3135 copper margin, a dot by pad 1 and reference above the body.
  Figure 145 (p. 1330) sizes the generated body, including 0.20 nominal
  terminal width. The model uses the 0.90 maximum height with no transform.
* Both figures specify a single 3.40 square centre land. The output has
  full paste and no holes. Review paste windowing, voiding, solder mask
  webs, ground vias and assembly rules with the fabricator before release.
  Neither a stencil nor a via pattern is qualified here.

### Fabrication review required

With every signal labelled separately, KiCad 10.0.6's default 0.20 mm
clearance flags each 0.18 mm QFN-80 neighbour gap. The shared QFN-60
also has 0.10 mm offsets in both axes between adjacent row ends, giving
a diagonal gap of about 0.1414 mm at each corner. Its reference text
at y = -4.2 mm can clip the mask. Confirm process capability and check
reference placement on the actual board. These lands are unsuitable
for a process requiring 0.20 mm minimum copper clearance.
