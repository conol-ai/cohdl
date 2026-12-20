# Hirose FH29DJ-80S-0.2SHW(99)

[EDC-355229-99-00 revision 1, 2021-04-08](https://xonstorage.z8.web.core.windows.net/pdf/hirose_fh29dj80s02shw99_apr22_xonlink.pdf) (7 pages, SHA-256 `1cc24e6a931f7f1c7003f5298bc61b77bca86a9f2c152cc75af4fffb75007417`).

[Hirose FH29 series, June 2024 imprint](https://atta.szlcsc.com/upload/public/pdf/source/20240705/0434EA89216089D6DFDF889D043E8324.pdf) (11 pages, SHA-256 `0aa21dbfe2d37c620b8177694c11d66ec216d1e629a6172dc26d1ea4461f9f4b`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

## Orientation and copper

Use sheet 4 of EDC-355229-99-00, row **CL580-0341-0-99**.
Sheet 1 assigns Contact No.1 at upper left and Contact No.2
at lower left in the mounting pattern. With flex entry from +Y,
the odd numbers are at the back. Sheet 6 calls for the exposed
conductors facing down. The FH29 series catalogue pp. 2–4 also
gives the 40 V rating and the 80-contact dimensions. The
0.20 pitch is on the cable, 0.40 per row on the PCB.

Set the origin midway between the outer ends of the copper. Use
the 4.95 total span. Each row has 40 lands, X = −7.80 to +7.80.
The two reinforcing feet are centered 16.815 apart. They are
mechanical. No electrical function is assumed.

## Stencil step before fabrication

The pattern in sheet 1 is a mounting example, with nominal
0.12 stencil thickness. The sizes below are expressed in mm.
The land definitions implement these local offsets by trimming the
negative-Y edge of the even and clip apertures. The copper centres stay
fixed. Confirm the foil and assembly process before fabrication.

| Row | Land | Land Y | Paste | Paste Y | Applied Y offset |
|---|---|---:|---|---:|---:|
| Odd | 0.22 × 0.85 | −2.050 | 0.20 × 0.85 | −2.050 | 0 |
| Even | 0.22 × 1.25 | +1.850 | 0.20 × 0.85 | +2.050 | +0.200 |
| Clip | 0.35 × 0.95 | +1.655 | 0.25 × 0.70 | +1.780 | +0.125 |

The even apertures and contacts share an outer edge at +2.475.
The clip stencil and land both stop 0.345 behind that edge.
Verify all 82 apertures after rotation or flipping. The land pattern
alone does not encode the movement of the actuator.

## Manufacturer and source references

- `FH29DJ-80S-0.2SHW(99)` [Hirose Electric](https://www.hirose.com/en/product/p/CL0580-0341-0-99)
- `FH29DJ-80S-0.2SHW(99)` [drawing p. 1](https://xonstorage.z8.web.core.windows.net/pdf/hirose_fh29dj80s02shw99_apr22_xonlink.pdf) SHA-256 `1cc24e6a931f7f1c7003f5298bc61b77bca86a9f2c152cc75af4fffb75007417`
