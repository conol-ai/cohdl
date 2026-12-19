# OPA333 single amplifier in DBV

The [TI OPA333 and OPA2333 data sheet](https://www.ti.com/lit/ds/symlink/opa333.pdf) covers
`OPA333AIDBVR` and `OPA333AIDBVT`. Read on 2026-12-16, SHA-256
`cd5571f3446fd2e784d2e88d4a646bf021a529a48bdf8147eb281f34cca5b5e3`. The main document is SBOS351E, revised December
2015. The package addendum is dated 2026-11-29. The important notice
on PDF page 49 restricts reproduction. The PDF stays with TI under
LIBRARY.md section 2 condition 1.

## Ordering and pins

PDF page 26 lists both exact codes, marked OAXQ. R selects a reel
of 3000 units and T a reel of 250. Only the single-channel OPA333 DBV
is covered. The SC70 DCK device and the dual OPA2333 have different maps.

| CoHDL pin | DBV contact | TI label on p. 3 | Role |
|---|---:|---|---|
| OUT | 1 | OUT | driven analogue output |
| VNEG | 2 | V− | lower supply |
| INP | 3 | +IN | noninverting input |
| INN | 4 | −IN | inverting input |
| VPOS | 5 | V+ | upper supply |

Section 6.3 on p. 5 gives a 1.8 to 5.5 V **total supply span** and
a specified temperature range of -40 to +125 °C. The absolute maximum
supply in section 6.1 is 7 V. The device stores the recommended upper
limit. A per-net check cannot calculate the difference between split
rails. Check that span separately. Sections 9 and 10 on pp. 22–23
recommend local 0.1 µF bypassing. The device declaration does not
validate feedback stability, load, input limits or achievable output swing.

## Existing DBV land

Rendered pages 33–35 show DBV0005A, drawing 4214839/K (August 2024).
This is the same drawing as the one used by `logic::SOT5P95X300X145N`.
Pin 1 is top left, pins 2 and 3 run down that side, pins 4 and 5
run up the right side. Five 1.10 × 0.60 mm lands have centres at
x = ±1.30 mm and y = -0.95, 0 and +0.95 mm, omitting the centre right.
The generic land uses rectangular corners in place of the example
R0.05. Page 35 illustrates a 0.125 mm stencil. Verify stencil and mask
with the assembly process. The package height is at most 1.45 mm.
No separate copy of the land or the STEP file is required.
