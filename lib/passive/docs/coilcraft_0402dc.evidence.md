# Coilcraft 0402DC evidence record

- Library coverage: `0402DC-2N0XJRW` and `0402DC-3N0XJRW` on `FP_COILCRAFT_0402DC` (p. 2), and `0402DC-15NXGRW` on `FP_COILCRAFT_0402DC_15NXGRW` (p. 3).
- Manufacturer datasheet: <https://www.coilcraft.com/pdfs/0402dc.pdf>.
- Document identity: Coilcraft Document 1153, 0402DC Series (1005), revised 2023-11-09.
- Datasheet SHA-256: `a61dfff73ba0e33a63a83459cd443709c438faadd488e11cfcaac0ffdf3bd682`.
- Ordering-code facts: `J` is ±5% tolerance, `R` is the RoHS matte-tin termination, and `W` is the 7-inch machine-ready reel.
- `0402DC-2N0XJRW`: 2.0 nH measured at 250 MHz; typical Q 60 / 93 / 127 at 900 MHz / 1.7 GHz / 2.4 GHz; typical SRF 15.60 GHz; maximum DCR 35 mΩ; Irms 2.0 A at 25 °C, 1.3 A at 85 °C and 1.1 A at 125 °C.
- `0402DC-3N0XJRW`: 3.0 nH measured at 250 MHz; typical Q 61 / 92 / 142 at 900 MHz / 1.7 GHz / 2.4 GHz; typical SRF 15.78 GHz; maximum DCR 37 mΩ; Irms 2.1 A at 25 °C, 1.3 A at 85 °C and 1.1 A at 125 °C.
- Page 1 gives maximum body dimensions A=1.11 mm, B=0.66 mm and C=0.65 mm. The terminal face shows D=0.47 mm across the end and E=0.15 mm along the body. The side view shows approximately 0.18 mm of wraparound at each end. The STEP models use E to colour the ends of the maximum envelope. These full-section blocks are illustrative only. Use the drawing for terminal dimensions.
- Geometry used: the manufacturer land drawing specifies F=0.36 mm, G=0.61 mm and H=0.66 mm, producing two 0.36 × 0.66 mm pads centred at x=±0.485 mm.
- Qualification boundary: these are engineered selections. Power-integrity and temperature-rise testing remain required for series supply use; assembled-board VNA tuning remains required for RF matching use and may result in a changed value or DNP.

The third-party PDF is not redistributed by this repository. Download it from the manufacturer URL and verify the recorded SHA-256 before auditing the model.

## 0402DC-15NXGRW

Supplied `inputs/doc/coil-0402dc.pdf`, four pages, matches the SHA-256
above and the adjacent `.pdf.source.json` record for
[Document 1153](https://www.coilcraft.com/getmedia/b3553702-9a56-4386-b513-fcddf8709240/0402dc.pdf)
dated 2026-12-24T14:17:45.571515Z. Project intake 2026-12-26 UTC.
No live verification. Private reading only, redistribution rights
unestablished and LIBRARY.md §2 condition 3 applies.

Page 3, 15NX_R_ row and notes. G selects ±2%, R is fixed, W selects
2000 per 7-inch machine-ready reel. Ceramic core and matte tin on p. 1.
15 nH at 250 MHz, typical Q 70/100/110 at 900 MHz/1.7 GHz/2.4 GHz,
typical SRF 6.20 GHz, DCR max 115 milliohms. Irms at 25 °C gives a
40 °C rise at 1200 mA. The 85 and 125 °C values are 1050 and 620 mA.
Do not assume 1 A at 125 °C. Review temperature rise and RF performance.

Page 1, top view with upper land turned left, +y down. Nonpolar A/1 left
and B/2 right. F × H pads and gap G give the existing centres ±(F + G)/2.
Both lands have normal mask and paste, no holes and no pin-1 mark.
For 15NXGRW the library adds 0.25 mm per edge to the 1.33 × 0.66 mm
copper span, giving a 1.83 × 1.16 mm courtyard. The earlier land retains
its [1.61 × 1.16 mm courtyard](RELEASE-STATUS.md).
