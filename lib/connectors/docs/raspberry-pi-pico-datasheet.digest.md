# CON_PICO_3W — Raspberry Pi Pico three-pad SWD debug feature (J2), 2.54 mm pitch

```json
{
  "schema": "pdf-digest/1",
  "class": "connector",
  "device": "connectors::Header_1x3",
  "parts": [
    "connectors::HEADER_SWD_3W"
  ],
  "identities": [
    {
      "mfr": "Raspberry Pi",
      "mpn": "CON_PICO_3W",
      "lcsc": null
    }
  ],
  "source": {
    "title": "Raspberry Pi Pico Datasheet",
    "revision": "Release 21, build date 03/07/2026 (03 July 2026), build version d4e0f1799616",
    "url": "https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf",
    "retrieved_from": null,
    "sha256": "757ff485227493b9fcc0c2c96c4dea9de020e1d8b2b11e2aa4f9ee8b25aa89eb",
    "pages": 31,
    "evidence": "docs/raspberry-pi-pico-datasheet.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

## 0. Page map

Not yet extracted.

**Page numbers are PDF pages.** The printed page number is one less, because the colophon is printed page 1 on PDF page 2. For example, Figure 3 is on PDF p. 7, printed "6". The URL is the one in `lib/connectors/docs/README.md` and was not fetched again.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- **Pad order, checked on p. 8, Figure 4** (top view, USB at the top, pin 1 at the upper left). D1, D2 and D3 run left to right along the lower edge. `FP_Pico_Castellated_3` has pads 1, 2, 3 at x = −2.54, 0, +2.54. That is the same order when the board edge is towards +y in CoHDL's +y-down top-view frame. Three pads in a row have no handedness of their own, so the order is right as long as the footprint is not mirrored.

- Figure 3 (p. 7) draws the SWD pads as oblong pads with a hole and a half-circle at the board edge. The agent reads the 1.6 mm dimension as running from the lower edge to the SWD hole centres. The figure does not dimension the SWD pitch, hole diameter or pad size. From the drawing scale the pitch measures about 2.5 mm, which is a measurement, not a dimension.

- Figure 5 (p. 10) gives the carrier-board SMT land for mounting a Pico: three SWD lands, 6.68 mm across their outer edges, the middle one square. This is a land for a carrier under a Pico, not the Pico's own pads.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| −20 | °C | Pico board operating temperature (including self-heating) | Min | 19 | p. 11 |
| 1.6 | mm | SWD pad hole centres from the board's lower edge | Typ | 22 | p. 7 |
| 2.54 | mm | Main 40-pin grid (not the SWD pads) | Typ | 22 | p. 7 |
| 5.7 | mm | Middle SWD pad offset from the left mounting hole | Typ | 22 | p. 7 |
| 6.68 | mm | SWD land outer span on the carrier (SMT module footprint) | Typ | 22 | p. 10 |
| 60 | kΩ | SWDIO / SWCLK internal pull-up (RP2040) | Typ | 22 | p. 24 |
| +85 | °C | Pico board operating temperature (including self-heating) | Max | 19 | p. 11 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None stated for the SWD pads | — | — | p. 24 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | D1 (J2 pin 1) | Passive | SWCLK | p. 26 |
| 2 | P2 | D2 (J2 pin 2) | Passive | GND | p. 26 |
| 3 | P3 | D3 (J2 pin 3) | Passive | SWDIO | p. 26 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

Not yet extracted.

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Pico board operating temperature (including self-heating) | −20 | +85 | °C | p. 11 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **Hole diameter and copper of the SWD pads.** The library uses Ø1.0 mm drill and Ø1.7 mm copper, and its comment says "the datasheet mechanical drawing specifies Ø1mm holes". The Ø1 callouts in Figure 3 point to the 40 edge pins (p. 7); the SWD pads are not dimensioned. The library's values come from Raspberry Pi's design-file ZIP, which is not in the repository.

- **SWD pad pitch.** 2.54 mm is not dimensioned in the datasheet. The library and README take it from the design files.

- **Castellation.** The library models a plain plated through-hole. Figure 3 shows an oblong pad with a hole and an edge half-circle (p. 7). The datasheet does not say whether the SWD pads are castellated through the edge.

- **README error.** `lib/connectors/docs/README.md` gives the D1/D2/D3 mapping as SWCLK/SWDIO/GND. The schematic (p. 26) has SWCLK/GND/SWDIO.

- Current or voltage ratings for the pads.

## 22. Usage notes

This is not an orderable connector. CON_PICO_3W is the value of J2 ("DEBUG") in the Raspberry Pi Pico Rev3 schematic (p. 26, Figure 19). It is the three-pad Serial Wire Debug port on the board's lower edge (p. 24). The library uses it so that a Pico-style board (`examples/rpi-pico2`) carries the same debug pads. Contact 1 (D1) is SWCLK, 2 (D2) GND and 3 (D3) SWDIO (p. 26). The device itself names them only P1–P3. The datasheet gives no electrical rating for the pads. The RP2040 has internal pull-ups of nominally 60 kΩ on SWDIO and SWCLK (p. 24).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| SWDIO / SWCLK internal pull-up (RP2040) | — | 60 | — | kΩ | Nominal | p. 24 |
| SWD pad hole centres from the board's lower edge | — | 1.6 | — | mm | Agent's reading of Figure 3; see below | p. 7 |
| Middle SWD pad offset from the left mounting hole | — | 5.7 | — | mm | Mounting hole 4.8 mm from the left edge, so the middle pad is on the 21 mm board's centreline | p. 7 |
| SWD land outer span on the carrier (SMT module footprint) | — | 6.68 | — | mm | Figure 5, outer edge of D1 land to outer edge of D3 land | p. 10 |
| Main 40-pin grid (not the SWD pads) | — | 2.54 | — | mm | 1 mm holes | p. 7 |

**Typical application.**

- Wire P1 to SWCLK, P2 to GND and P3 to SWDIO (p. 26, Figure 19). `examples/rpi-pico2/src/main.cohdl` does this: `SWCLK_H` to `swd.P1`, GND to `swd.P2`, `SWDIO_H` to `swd.P3`.

- No external pull-ups are needed for the RP2040 SWD pins; they have internal ~60 kΩ pull-ups (p. 24).

**Pitfalls.**

- The schematic's order is SWCLK, GND, SWDIO (p. 26). Do not use the order in `lib/connectors/docs/README.md`, which says the schematic maps D1/D2/D3 to "SWCLK/SWDIO/GND". The README is wrong; the example board follows the schematic.

- This is a board feature, not a purchasable part (p. 26). A BOM line for CON_PICO_3W has nothing to buy.
