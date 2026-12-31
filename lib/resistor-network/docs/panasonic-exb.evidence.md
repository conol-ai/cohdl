# Panasonic Industry EXB38V

[Source and checksum](README.md#four-isolated-elements). Private cache
`inputs/phase3/doc/panasonic-exb.pdf`, 723239 bytes, 8 pages. Its
`.source.json` receipt (SHA-256
`b5dbb62cf0c8585b69f8eb71ac1f0caf8c2a663f31d82fbe858f991674ec1923`)
records the manufacturer's URL as final at 2026-12-24T13:35:25Z.
No independent fetch or redistribution permission.

## Ordering and use

Pages 1–4 dated 2020-03-13. Page 1 gives 38 (four 0603 elements,
convex), V (isolated), two digits times a power of ten in ohms,
J (±5%) and V (punched tape, 4 mm pitch, 5000 pieces).
Page 2 includes all five values in the 1 ohm to 1 Mohm E24 range.
The exact order strings come from the inventory. No stock claim.

| CERN | MPN | Ohms per branch | Nominal working limit at 70 °C, V rounded down to mV |
|---|---|---:|---:|
| R10950 | EXB38V101JV | 10 × 10 | 2.509 |
| R10951 | EXB38V103JV | 10 × 1000 | 25.099 |
| R10952 | EXB38V104JV | 10 × 10000 | 50 |
| R10953 | EXB38V105JV | 10 × 100000 | 50 |
| R10954 | EXB38V560JV | 56 × 1 | 1.878 |

CERN records concave contacts and 62 mW for these MPNs. Verify inventory
before substitution. The convex 38V row on page 2 specifies 63 mW
per element at 70 °C, derated linearly above 70 to zero at 125 °C
(category −55 to 125 °C). No distinct EXB38V package limit is stated.
The 0.25 W note belongs to 2HV. Verify simultaneous loading thermally.
Page 2 note 1 gives the lower of 50 V (`element_voltage_limit`) and
sqrt(P × R). Each `voltage_rating` above uses 0.063 W and nominal ohms.
D001 compares annotated net voltages against that limit. For example,
2.509 V across 95 ohms (100 ohms at −5%, before drift) dissipates
66.26 mW despite passing D001. Check actual differential voltage, minimum
resistance, drift, temperature derating and combined load separately.
Overload test only, pp. 2 and 4, lower of 100 V
and 2.5 times rated voltage for 5 s. These values are all at least
10 ohms, hence ±200 ppm/K (+25 to +125 °C test). No tracking or
ratio tolerance specified. Resistance test at 20 °C.

## Local land design in mm

Page 2 shows 1 through 4 left to right below 8 through 5. Each Ai
connects through its resistor to Bi directly opposite (i to 9−i).
Use this orientation viewed from the component side with +y down.
The lower left silk dot identifies pad 1 locally. Page 3 gives
L 3.20 ±0.20, W 1.60 ±0.15, T 0.50 ±0.10, reference pitch 0.80,
end A1 0.65 ±0.15, inner A2 0.45 ±0.15, B 0.30 ±0.20 and
underside G 0.35 ±0.20. See the [body](../models/PANASONIC_EXB38V.step.md).

Page 1 points elsewhere for recommended lands. The following are local
process choices. Centre the columns at ±0.5 and ±1.5 pitches. Keep the
inner width at nominal A2. Limit end width to 0.55 to leave 0.30
copper clearance to its neighbour. Nominal end contacts at |x| =
0.95…1.60 overlap the land from 0.95 to 1.475. Centre 1.00 long
pads on nominal |y| = W/2, covering 0.30…1.30 and hence the
nominal underside band 0.45…0.80, with 0.50 toe beyond the edge.
At W maximum and G minimum the contact still spans 0.725…0.875
with the array centred. The pitch is reference only.

Rectangular SMD, no holes, full paste, mask relief 0.05 per edge
(minimum web 0.20), courtyard 4.2 × 3.4 (minimum margin 0.40
to maximum body and copper). Reference y = −2.5. Qualify offsets,
bridging, paste volume, land and thermal performance with the assembler.
Page 7 requires matching the taped face and assembly evaluation.
No feeder orientation or validated solder profile is implied.
