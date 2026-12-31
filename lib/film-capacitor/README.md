# Film capacitors

Version 0.1.0 is a local candidate. Use the exact order code, for example
`inst c: film_capacitor::MKP4F044706F00KSSD`. Both passive terminals
are required. A is pad 1 at negative X, B is pad 2 at positive X.
The dot identifies pad 1 on the PCB. The terminals are nonpolar. Four-wire versions add pads 3 to A and 4 to B.

## WIMA

| Series | Dielectric | Selection and limits |
|---|---|---|
| DC-LINK MKP 4 | Metallized polypropylene | [DCP4](docs/wima_dcp4.evidence.md), 800 V DC at 70 °C, 700 V DC at 85 °C, 510 V DC at 105 °C |
| MKP 4 | Metallized polypropylene | [MKP4](docs/wima_mkp4.evidence.md) up to +105 °C, 1.35%/K, AC table for f ≤ 400 Hz |
| MKS 2 | Metallized polyester | [MKS2](docs/wima_mks2.evidence.md) up to +125 °C (time limited), 1.25%/K, AC table for f ≤ 50 Hz |
| MKS 4 | Metallized polyester | [MKS4](docs/wima_mks4.evidence.md) up to +125 °C (time limited), 1.25%/K, AC table for f = 50 Hz |

**MKS 2 and MKS 4 allow at most 1,000 h total at +125 °C over the entire
operating life**, even with voltage derating (WIMA 2026, pp. 34 and 40).
Count every interval. For example, a 100 V MKS 4 drops to 50 V DC at
+125 °C. Even 40 V DC for 2,000 h at that temperature exceeds the time limit.

`voltage_rating` is the catalogue DC value before derating. D001 checks
only that value. For MKP 4, MKS 2 and MKS 4, apply the rate above to DC
from +85 °C and separately to AC RMS from +75 °C. With DC bias, respect
both the AC limit and 1.4 × Urms + UDC ≤ the applicable DC limit.
Check frequency, pulse loading, self-heating and insulation separately.
DC-LINK has its own temperature table and ripple current limits.
Two-second test voltages give no extra operating margin. Do not connect
these capacitors directly to the mains (p. 3). No mains safety class or
board working voltage is implied. The test placements are unrouted fixtures.

See [drawing sources and assembly limits](docs/README.md) before layout.
Box heights are nominal. Confirm actual envelope, finished holes, lead
preparation, solder fill and board clearances before production.

## TDK B325

Use for example `inst c: film_capacitor::B32529C6102J000`.
These 31 untaped MKT orders use seated maximum envelopes. Read the
[TDK tables and assembly limits](docs/tdk_b325.evidence.md) before use.
Apply both temperature and frequency limits. Above 85 °C through 125 °C,
multiply the DC and AC RMS (≤60 Hz) table values by (165 − Top)/80.
D001 checks only the unadjusted DC rating. Check pulses and soldering separately.

**B32526R0227A000 (220 µF, 63 V DC) cannot use 40 V RMS at 50/60 Hz.**
Its `ac_rms_table_rating` preserves the p. 17 entry. The sinusoidal limit
on p. 33 (KMK1225-4, ambient ≤55 °C) is lower at both frequencies,
even before temperature derating. Confirm operating limits with TDK.
Tolerance is −15%/+5%. The scalar tolerance bounds absolute error.

The 2 s DC test is not a working rating. The source is a private mirror
capture pending manufacturer confirmation. No purchase status is implied.

## WIMA pulse orders

| Series and order data | Operating °C | AC table footnote | Pulse slope at rated amplitude |
|---|---|---|---|
| [FKP 1](docs/wima_fkp1.evidence.md) | −55 to +105 | f ≤ 1000 Hz | p. 63, TA < 40 °C |
| [FKP 2](docs/wima_fkp2.evidence.md) | −55 to +100 | f ≤ 1000 Hz | p. 30 |
| [MKP 10](docs/wima_mkp10.evidence.md) | −55 to +105 | f ≤ 1000 Hz | p. 52, TA < 40 °C |
| [MKP 2](docs/wima_mkp2.evidence.md) | −55 to +100 | f ≤ 400 Hz | p. 37 |

Use `voltage_rating` for the catalogue DC rating. D001 sees only this
unadjusted DC value. Treat `ac_rms_table_rating` as a table entry.
**Check all limits together, including at 50/60 Hz.** For example,
`MKP1F031003G00MB00` lists 180 V RMS. Even at zero bias before derating,
the combined limit gives at most 250/1.4 ≈ 178.57 V RMS.

- Reduce DC by 1.35% of the table value per K above 85 °C and AC by
  1.35% per K above 75 °C. At 100 °C the factors are 0.7975 and 0.6625.
  Only FKP 1 and MKP 10 here reach 105 °C, at 0.73 and 0.595 respectively.
  Require both the adjusted AC limit and 1.4 × Urms + UDC ≤ adjusted Ur.
  Allow for internal heating when checking operating temperature.
- For sine waves check frequency, current and heating at the actual
  capacitance and pitch. The series plots are guides. The 15 K plots
  for FKP 1 and MKP 10 do not establish compliance with the stricter
  10 K self-heating limit in the stress calculation (p. 10). Verify rise
  and peak current separately. Ionisation can begin below the tabulated
  AC voltage (pp. 53, 57–59, 66–68).
- For pulses use pp. 3, 10–11. Check peak swing, frequency-dependent
  dielectric strength, slope, current and losses at the actual repetition
  rate. The slope test basis is 10,000 pulses at 1 Hz. Do not extend
  dV/dt to continuous hot operation, or use the 2 s test as a rating.
- Tolerance applies at shipment at 25 °C (p. 3). The series pages
  list operational life over 300,000 h. Failure rates are quoted at
  half Ur and 40 °C. Neither establishes lifetime at full stress or
  commercial availability (see also p. 9). No mains approval, isolation
  rating or PCB creepage qualification follows from these values.

For the taped MKP 10 require straight 10 mm leads after preparation.
See [incoming inspection and lead forming](docs/wima_mkp10.evidence.md).

## R60, B32653 and MKP1848C

| Series | Example | Selection and use |
|---|---|---|
| [KEMET R60](docs/kemet_r60.evidence.md) | `film_capacitor::R60DR52205040J` | PET. Check packaging and internal case codes independently. Derate DC and AC 1.25%/K over 85 °C. |
| [TDK B32653](docs/tdk_b32653.evidence.md) | `film_capacitor::B32653A2472J000` | High pulse polypropylene. Check both slope and k0, RMS versus frequency and temperature. Historical DigiKey copy, confirm revision with TDK. |
| [Vishay MKP1848C](docs/vishay_mkp1848c.evidence.md) | `film_capacitor::MKP1848C62550JP4` | Industrial DC link. Connect all wires. Respect continuous peak, 20% peak-to-peak ripple cap, thermal and clamping limits. |

D001 checks rated DC at 85 °C only. Read the linked tables for the
operating conditions. Verify actual creepage and clearance on the board.
No mains safety qualification or procurement status is implied.

The seated boxes for these series use maximum height. Check plan clearance
against the courtyards. The hole sizes are process proposals. In particular,
the four-wire Vishay holes exceed the page 12 drawing diameters to allow for
pitch variation. Verify insertion and solder fill before production.

## Panasonic ECHU(X)

Use the exact X5 code, for example `film_capacitor::ECHU1H102GX5`.
[1C](docs/panasonic-echu1c.evidence.md) covers five 16 V K1 orders and
[1H](docs/panasonic-echu1h.evidence.md) five 50 V J1 orders. These are
historical reference drawings for stacked metallized plastic film.
The polymer and current orderability are unconfirmed. D001 sees rated
DC only. Check operating margins, self-heating, attachment and solder
profile with the manufacturer. Qualify the proposed chip lands and
stencil before production. The models use nominal plans and maximum heights.

## TDK radial high pulse MKP

Use [B32652](docs/tdk_b32652.evidence.md) at 15 mm pitch or
[B32654](docs/tdk_b32654.evidence.md) at 27.5 mm pitch.
For example, `film_capacitor::B32652J1103J000` selects the 1600 V DC,
700 V RMS row. All seven orders specify untaped straight wires.

D001 checks only rated DC. Above 85 °C through 100 °C scale continuous
DC and AC RMS (≤1 kHz) by (165 − Top)/80. Check sine curves, dV/dt and
k0 separately. Confirm revision with TDK and qualify the proposed holes,
solder process and board insulation. Models use seated maxima without tails.
