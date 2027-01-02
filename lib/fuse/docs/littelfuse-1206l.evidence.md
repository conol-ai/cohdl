# Littelfuse 1206L resettable PPTCs

## Source and order identity

Littelfuse, [PolySwitch Resettable PPTC Datasheet, 1206L Series, Surface Mount](https://www.littelfuse.com/assetdocs/resettable-ptcs-1206l-datasheet?assetguid=2b6a1515-d4ee-4c83-8bd4-152b4901b8f5),
GD 02/26/24, five pages. Retrieval date 2027-01-02. The manufacturer
reference was checked separately. The [PDF mirror](https://static.chipdip.ru/lib/544/DOC053544626.pdf)
used for text extraction and visual review carries an Arrow.com footer.
The Littelfuse name, series and revision agree with the manufacturer
record on pp. 1–5. The following identity applies only to the mirror.

- PDF size 485,584 bytes, SHA-256
  `eb86adcfd0e198637502741e31214d87a806d4d5a61bf50f59c2ff69ad1291f1`.
- Poppler `pdftotext -layout` SHA-256
  `5cba897031f0379f2af9bf1421f57bcbdc4cf7531787f93ed9112cdc96ec5261`.
  Line numbers include blank lines. Rendered pages confirm column spans,
  the two separate footnote columns on p. 1 and dimension arrows on p. 4.

Only derived facts are included. The source copy is restricted to review
and excluded from redistribution. No vendor artwork or CAD is bundled.

Each short code occurs twice in the CERN Fuses table under
`FUSR_LITTELFUSE_` plus the code. Those rows establish the short codes
only. Page 4, Packaging Options (lines 373, 379, 385), gives the complete
orders. Page 3 (lines 277–293) explains the voltage and packaging fields.
Page 5 (lines 411–427) confirms the tape groups. R denotes tape and reel,
W means 3,000 and Y means 4,000. These are standard orders without TH or
-A. The DigiKey links corroborate exact order strings only.

| CERN short code | Littelfuse order | CoHDL part | Mark | Units per reel |
|---|---|---|---|---:|
| 1206L005/60 | [1206L005/60WR](https://www.digikey.com/en/products/detail/littelfuse-inc/1206L005-60WR/6234810) | `LF_1206L005_60WR` | f6 | 3,000 |
| 1206L020/30 | [1206L020/30YR](https://www.digikey.com/en/products/detail/littelfuse-inc/1206L020-30YR/14320018) | `LF_1206L020_30YR` | C3 | 4,000 |
| 1206L035/30 | [1206L035/30WR](https://www.digikey.com/en/products/detail/littelfuse-inc/1206L035-30WR/6346987) | `LF_1206L035_30WR` | J3 | 3,000 |

## Electrical limits and application review

Page 1, Electrical Characteristics (lines 35–41, 47, 53, 65–71),
defines hold as the maximum current carried without tripping and trip
as the minimum current that causes tripping, both in 20 °C still air.
Each part has one primary and its own device named by prefixing `DEV_`
to the part name. Each implements `TwoTerminal` and `ResettablePptc`
(designator F). The one-shot `Fuse` trait and `current_rating` do not apply.

| Order | hold_current | trip_current | voltage_rating (Vmax DC) | Imax at Vmax | Maximum trip time at test current |
|---|---:|---:|---:|---:|---|
| 1206L005/60WR | 50 mA | 150 mA | 60 V | 10 A | 1.50 s at 0.25 A |
| 1206L020/30YR | 200 mA | 420 mA | 30 V | 100 A | 0.10 s at 8 A |
| 1206L035/30WR | 350 mA | 750 mA | 30 V | 100 A | 0.10 s at 8 A |

Vmax and Imax form a DC fault withstand pair. The sheet gives no
separate continuous overvoltage allowance, AC rating or guarantee of
open-circuit isolation. The 20 s in the right column of the p. 1 notes
belongs to the 260 °C reflow condition for the resistance measurement.
It gives no permissible fault duration. Typical tripped dissipation is
0.6 W for each device in 20 °C still air.

D001 can compare an annotated net voltage with Vmax. Check prospective
fault current, voltage across the tripped device, inductive overshoot
and sustained overvoltage separately. Exceeding limits risks damage,
arcing and flame. Provide independent overvoltage protection where
needed. Do not rely on a specific trip outcome between hold and trip,
or apply the test times at the trip threshold. Verify actual current,
trip time, residual current and recovery in the intended circuit over
its full thermal range.

Page 2 (lines 87–92, 98, 104, 116, 202–204) gives these **reference
hold currents in mA** by ambient temperature. The 20 °C column agrees
with p. 1. The table gives no corresponding trip thresholds at other
temperatures. The average curves are guidance only.

| Order | −40 °C | −20 °C | 0 °C | 20 °C | 40 °C | 50 °C | 60 °C | 70 °C | 85 °C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1206L005/60WR | 76 | 68 | 60 | 50 | 43 | 39 | 34 | 30 | 23 |
| 1206L020/30YR | 280 | 250 | 230 | 200 | 170 | 150 | 140 | 120 | 90 |
| 1206L035/30WR | 500 | 450 | 400 | 350 | 300 | 270 | 240 | 210 | 150 |

Page 3 (lines 251–256) specifies −40 to +85 °C operation and a maximum
tripped surface temperature of 125 °C. Page 5 (lines 470–483) limits
use to occasional faults. Avoid repeated faults, prolonged trips,
incompatible solvents and silicone oil contamination. Confirm thermal
margins with Littelfuse and test the assembled board.

## End terminations and reflow land

Page 4, Dimensions (lines 310–357), gives the following metric limits.
A, B, D and E span the table. C varies with the exact electrical row.

| Order | C thickness (mm) | Maximum A × B × C (mm) |
|---|---|---|
| 1206L005/60WR | 0.65–1.25 | 3.40 × 1.80 × 1.25 |
| 1206L020/30YR | 0.50–1.00 | 3.40 × 1.80 × 1.00 |
| 1206L035/30WR | 0.50–1.00 | 3.40 × 1.80 × 1.00 |

A spans 3.00–3.40 mm and B spans 1.50–1.80 mm. The bottom view shows
an end band D of 0.25–0.75 mm and end recess depth E of 0.05–0.45 mm.
The recess interrupts the band. These independent limits cannot establish
a minimum continuous wetted area. The terminals are matte-tin plated
copper (p. 3). The two ends are unnumbered and nonpolar. By convention,
required passive A goes to left pad 1 and required passive B to right
pad 2. The drawing's example body mark carries no polarity information.

The p. 4 Pad Layout labels two equal rectangles. For
`fuse::FP_LITTELFUSE_1206L_REFLOW` use the mounting-side view centred
between lands, +x right and +y down. The dimensions below use the printed
millimetres. The layout gives no separate land tolerances.

- Land size is 1.00 along x by 1.80 along y. The horizontal 1.80 spans
  the inner edges. Pitch = 1.80 + 1.00 = 2.80 and outer span = 3.80 mm.
  Centres are (−1.40, 0) and (+1.40, 0) mm with zero rotation.
- Copper covers 0.90 ≤ |x| ≤ 1.90 and |y| ≤ 0.90 mm. A centred body
  leaves 0.20–0.40 mm beyond each end and 0–0.15 mm on each side.
  The inner end-band edge away from the recess lies at A/2 − D,
  bounded by 0.75–1.45 mm. Up to 0.15 mm of band can extend into the
  gap. Check joint coverage, especially at maximum width and placement
  offset. The 1206 size alone does not establish land compatibility.
- The centred 4.40 × 2.60 mm courtyard leaves 0.30 mm beyond copper
  along x and 0.40 mm along y. It contains the maximum static body.
  Two 0.12 mm silk lines run from x = −0.80 to +0.80 at y = ±1.20 mm.
  Vertical clearance to copper and the maximum body is at least
  1.20 − 0.06 − 0.90 = 0.24 mm. The reference is at (0, −2.30) mm.
  Courtyard and silk are library choices.

Page 3 (lines 221–245) gives the lead-free reflow profile, including
a 260 °C peak with +0/−5 °C tolerance. Review paste, mask, solder
fillets and process margins with the assembler. No separate copper
keepout or quantified expansion clearance is drawn. Allow for expansion
in the tripped state and avoid rigid confinement or potting (p. 5).
Review adjacent copper, components and enclosure clearance on the actual
board. No 3D model or application qualification is included.
