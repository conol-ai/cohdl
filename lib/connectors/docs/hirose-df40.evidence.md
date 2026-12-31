# Hirose DF40 unshielded vertical connectors

## Order table and sources checked on 2026-12-17

[Hirose DF40 catalogue, Apr. 2023](https://datasheet.lcsc.com/datasheet/pdf/921b1428ea169f9ff27dd706eb12463c.pdf?productCode=C3648227) (25 pages, SHA-256 `56312ec270b930c1ffc89c455f91e029785c5ed35d16cee923a7f78cb1618759`).

The edition is printed on p. 1. Use the printed catalogue pages below.
The distributor hosts the manufacturer's document. See the source
manifest for the retrieval exception. The PDF stays out under
LIBRARY.md section 2, condition 3. For later revisions see the
[manufacturer's catalogue](https://www.hirose.com/en/product/series/DF40/documents?path=%2Fapi%2Fv1%2Fseries%2FDF40%2Fdocuments%2Fproduct_series_catalog%2Fcontent%3Flang%3DEN).

| Order code | Hirose product | Page | Mated spacing set by receptacle |
|---|---|---:|---|
| `DF40C-40DS-0.4V(51)` | [CL0684-4008-7-51](https://www.hirose.com/en/product/p/CL0684-4008-7-51) | 8 | 1.5 mm |
| `DF40C(2.0)-40DS-0.4V(51)` | [CL0684-4042-5-51](https://www.hirose.com/en/product/p/CL0684-4042-5-51) | 9 | 2.0 mm |
| `DF40C(2.0)-70DS-0.4V(51)` | [CL0684-4147-3-51](https://www.hirose.com/en/product/p/CL0684-4147-3-51) | 9 | 2.0 mm |
| `DF40HC(3.0)-70DS-0.4V(51)` | [CL0684-4138-2-51](https://www.hirose.com/en/product/p/CL0684-4138-2-51) | 10 | 3.0 mm |
| `DF40HC(3.0)-80DS-0.4V(51)` | [CL0684-4180-9-51](https://www.hirose.com/en/product/p/CL0684-4180-9-51) | 10 | 3.0 mm |
| `DF40HC(4.0)-40DS-0.4V(51)` | [CL0684-4111-6-51](https://www.hirose.com/en/product/p/CL0684-4111-6-51) | 11 | 4.0 mm |
| `DF40HC(4.0)-60DS-0.4V(51)` | [CL0684-4133-9-51](https://www.hirose.com/en/product/p/CL0684-4133-9-51) | 11 | 4.0 mm |
| `DF40C-40DP-0.4V(51)` | [CL0684-4013-7-51](https://www.hirose.com/en/product/p/CL0684-4013-7-51) | 14 | plug |
| `DF40C-60DP-0.4V(51)` | [CL0684-4003-3-51](https://www.hirose.com/en/product/p/CL0684-4003-3-51) | 14 | plug |
| `DF40C-70DP-0.4V(51)` | [CL0684-4015-2-51](https://www.hirose.com/en/product/p/CL0684-4015-2-51) | 14 | plug |

Page 5 rates the series at 0.3 A, 30 V AC/DC and −35 to +85 °C.
The Jan. 2025 catalogue, p. 5, and the ten part listings dated
2026-10-01 give 50 V AC/DC. The newer catalogue still lists the
same base order codes, dimensions A and B and contact counts on
pp. 8–11 and 14. A design can source earlier stock under those codes.
The common operating limit used here is therefore 30 V. Verify the
actual revision before using the higher rating. Check temperature
rise, signal integrity and board insulation separately.

## Board convention and contact order

These connectors have no polarization key. Use the component view
with +X right and +Y down. In a row of N/2 signals, the first and last
centres span B = 0.40 × (N/2 − 1) mm. Number the left column 1 and 2,
then proceed in pairs to the right. P1 is at negative Y on the DP plug
and positive Y on the DS receptacle. The odd rows face each other
when the boards are flipped about X. The two land patterns have
different row separations. Align connector centres, verify the pin 1
marks and prevent reversed assembly mechanically.

One DP plug works with the DS variants of the same count in this
table. There is no 80-way plug in this addition. Each DS spacing has
a distinct footprint and unmated model. The letters HC and the stack
height are significant. For boards held apart by a fixed structure,
ETAD-H1015-00 rev 2 p. 7 specifies a working interval from the nominal
spacing to 0.25 mm above it, excluding solder thickness. The ±0.15 mm
stack tolerance is a separate dimension.

## Copper and insulation

- DS, pp. 8–11. Use 0.20 × 0.70 mm exposed signal lands. The inner
  gap is 2.38 mm and the outer span is 3.78 mm, giving Y = ±1.54 mm.
  The hatched regions extend inward from each heel at |Y| = 1.19 mm.
  The gap between opposing protected strips is at most 1.50 mm for
  1.5 and 2.0 mm stacks and 0.92 mm for 3.0 and 4.0 mm stacks.
  For a conservative layout, escape outwards and keep unrelated
  copper and vias out of the entire area between rows on this face.
  The land only defines the exposed rectangles. The courtyard cannot
  enforce this routing restriction.
- DP, p. 14. Use 0.23 × 0.66 mm signal lands with 2.05 mm inner gap
  and 3.37 mm outer span, giving Y = ±1.355 mm. The four 0.35 × 0.66 mm
  fittings sit 0.475 mm beyond the end columns. Leave MP1 through
  MP4 floating, including on power and ground (note 3). They are
  individually named optional passive pins. The compiler does not
  enforce the absence of a connection.
- Signal gaps are 0.20 mm on DS and 0.17 mm on DP. DP fittings have
  0.185 mm to the adjacent signal. A board with a 0.20 mm minimum
  will flag these DP pads. Confirm the chosen process, mask expansion,
  registration and solder mask web. Keep unrelated rules intact.

## Paste decision

Page 21 gives a 0.12 mm stencil and an 80% opening target.
Hirose's [DF40 Series Guideline ETAD-H1015-00](https://www.hirose.com/en/product/p/CL0684-4013-7-51/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0684-4013-7-51%2Fdocuments%2Fitems%2F816bedd5-7297-490b-bf24-1a85d401899d%2Fcontent%3Flang%3DEN)
rev 2 (2026-12-02) gives the PCB pattern on p. 8 and the stencil on
p. 10. The 40-way example shows rounded
apertures and recommends 0.0135 mm³ per DS signal and 0.0121 mm³ per
DP signal. This is a live manufacturer reference. The catalogue
checksum above identifies only the Apr. 2023 catalogue.

CoHDL uses centred rectangular apertures. The following are library
choices for stencil review. Nominal volumes assume a 0.12 mm foil
and full transfer.

| Land | Opening (mm) | Area fraction | Nominal volume (mm³) |
|---|---|---:|---:|
| DS signal | 0.20 × 0.56 | 80% | 0.013440 |
| DP signal | 0.21 × 0.48 | 66.4% | 0.012096 |
| DP fitting | 0.30 × 0.616 | 80% | 0.022176 |

An 80% rectangle on the DP signal would give 0.014573 mm³ before
transfer losses. For signals the guideline's per-pad amount takes
priority here. The fittings use the catalogue area fraction. The
rectangle shapes and lengths are approximations. Review the rounded
stencil drawing, actual foil thickness, paste release and fitting
deposits with the assembler before use.

## Unmated STEP

In mm, the nominal length is B + 3.00 for DS and B + 1.92 for DP.
Terminal spans are 3.38 and 2.97 respectively. The upper height
includes 0.15 mm tolerance on the unmated part. In the 4 mm case
use the common drawing on p. 10 and the table on p. 11. The guide
rails and contact bends illustrate the socket and plug. For engaged
clearance use the manufacturer's mated view and the actual stack
height. Do not add the unmated model heights.
