# Vishay Dale CPF3, bulk horizontal assembly

Document 31021, 26-May-2025, 4 PDF pages. Read the supplied
`inputs/phase3/doc/vsh-cpf.pdf` offline. The adjacent `.source.json`
records the Vishay URL in README.md and capture on 2026-12-24.
Local SHA-256
`039a2255ed7a2edf3c76f6c22699dd95ac7a990424577d8a7f3ee0671cb25b51`.
Private evidence under LIBRARY.md §2 condition 3. Redistribution rights
unconfirmed. No independent live retrieval or CAD.

Pages 1–2. After CPF3, read six value characters (R decimal ohms,
K decimal kilohms), F for ±1%, then the TCR letter and E14 for
lead-free bulk. At 1%, K (100 ppm/°C) covers 1 Ω through 150 kΩ.
E (25) and H (50) start at 8 Ω and extend to 150 kΩ. Thus 1R0000
is eligible for K and 8R0000 for E at their respective lower limits.
500 V limits continuous use. The 800 V dielectric test gives no extra
working margin.

## Page 2, straight leads and local forming proposal

Use the inch callouts times 25.4, retaining precision at maxima.
L = 0.555 ±0.041 in (14.097 ±1.0414 mm), coating span L1 ≤0.650 in
(16.51 mm), D = 0.180 ±0.015 in (4.572 ±0.381 mm),
wire d = 0.032 ±0.002 in (0.8128 ±0.0508 mm). Each bulk lead
is 1.50 ±0.125 in (38.10 ±3.175 mm) before forming or trimming.

`FP_VISHAY_CPF3_H3048` is a local 12 × 2.54 mm pitch choice.
Centre the coating and support each wire during off-board forming.
At ±15.24 there is 6.985 mm beyond the maximum half coating.
A proposed 90° bend of centreline radius 2.5 leaves 4.485 mm
straight before bending and ≥2.0682 mm inside radius. Trial axis
height 6 mm gives ≥3.5235 mm air beneath the centred body. For a
1.6 mm board and 2 mm tail the wire budget even from centre is
12.74 + π×2.5/2 + 3.5 + 1.6 + 2 < 24 mm versus 34.925 available.
Trim and inspect both tails. Request a 1.20 mm finished plated hole
(0.3364 diametral allowance at maximum wire) in a 2.40 mm round pad,
0.60 mm nominal ring. Confirm drill compensation, tolerances, fit,
solder fill and strain relief with the fabricator and assembler.

Reserve 38 × 16 mm locally, leaving 2.56 beyond pad ends and
over 5.52 each side of the body. Keep heat-sensitive neighbours
and opposite-face parts away. This mechanical courtyard cannot
guarantee cooling or creepage. Page 2 gives 50 K/W, so 3 W suggests
150 K rise. Page 3 measured in +25 °C still air with clips 12.70 mm
from the ends, unlike this installation. Derate above 70 °C toward
zero at 230 °C and measure PCB, joint and body temperatures under
load. Lift, bend and tail limits need process qualification before
fixing a seated STEP or enclosure clearance. No factory preform assumed.

## Order and rating audit

Top view, +y down, origin midway between interchangeable ends.
Local A/1 on the left and B/2 on the right, both passive and required.

Compute mV by integer square root of P70 in mW times nominal R in
mΩ, capped by the working voltage where specified. D001 compares
each annotated net to this limit. Verify actual differential voltage,
low-end tolerance, temperature and dissipated power separately.
The table decodes the order syntax and makes no stock claim.

| Order | Nominal | ±ppm/K | mW | mV |
|---|---|---:|---:|---:|
| `CPF310K000FKE14` | 10000ohm | 100 | 3000 | 173205 |
| `CPF315K000FKE14` | 15000ohm | 100 | 3000 | 212132 |
| `CPF31R0000FKE14` | 1ohm | 100 | 3000 | 1732 |
| `CPF320K000FKE14` | 20000ohm | 100 | 3000 | 244948 |
| `CPF328K000FKE14` | 28000ohm | 100 | 3000 | 289827 |
| `CPF36R8000FKE14` | 6800mohm | 100 | 3000 | 4516 |
| `CPF38R0000FEE14` | 8ohm | 25 | 3000 | 4898 |
| `CPF38R2000FHE14` | 8200mohm | 50 | 3000 | 4959 |
