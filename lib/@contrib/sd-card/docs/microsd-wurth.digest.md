# Würth 693070010811 — WR-CRD microSD card connector, push-pull, SMT, 8 contacts

```json
{
  "schema": "pdf-digest/1",
  "class": "connector",
  "device": "@contrib/sd-card::MICROSD_SOCKET",
  "parts": [
    "@contrib/sd-card::CONN_MICROSD"
  ],
  "identities": [
    {
      "mfr": "Wurth Elektronik",
      "mpn": "693070010811",
      "lcsc": null
    }
  ],
  "source": {
    "title": "ConCARD WR-CRD MicroSD Card Connector SMT, order code 693070010811",
    "revision": "Revision 001.000, 2025-03-05",
    "url": "https://www.we-online.com",
    "retrieved_from": null,
    "sha256": "e6226d72366353e84da353df89b196cb5b6e9bd164d19e0a56b4290694a3a27d",
    "pages": 8,
    "evidence": "docs/microsd-wurth.pdf"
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

Page numbers are physical PDF pages; they equal the printed "PAGE N/8". The recorded URL is only the Würth Elektronik home page, which the package README and the PDF title block give; no document link is recorded. `lcsc_map.json` has no row for this MPN.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

Recommended land pattern (p. 1, general tolerance ±0.05 mm):

- Signal lands 0.8 × 1.5 mm on a 1.1 mm pitch; 7.7 mm between the centres of lands 8 and 1.

- Shell lands 3.1 × 1.5 mm, 6.06 mm apart centre to centre, symmetric about the signal row's centre.

- 9.25 mm from the signal-row centre line to the shell-land centre line.

- The shell lands reach 0.35 mm beyond the body outline.

Library `FP_MicroSD_Wurth_693070010811` matches every one of those values: signal lands at x = ±0.55, ±1.65, ±2.75, ±3.85 mm, y = 0; shell lands 3.1 × 1.5 mm at (±3.03, −9.25) mm.

Orientation check: the land drawing is a top view. Its body outline is narrower at the shell end and steps out (chamfer) on the pin-1 side, which matches the 3D view and the lower outline drawing on the same page (p. 1). The upper outline drawing on p. 1 is the mirror image of the land drawing (contacts 8…1 still read left to right but the shell tabs are at the other end), so it appears to be a view from below (the source labels none of the views); do not lay out from it.

Package (p. 1): 11.9 ± 0.1 mm long overall (upper drawing), 10.86 mm wide at the shell end and 12.16 mm wide overall (lower drawing); contact solder tails 0.35 mm wide; height dimensions 1.8, 1.95 and 2 mm are drawn on the side views without saying which surface each refers to.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -25 | °C | Operating temperature | Min | 19 | p. 3 |
| 0.5 | A | Current per contact | Max | 19 | p. 3 |
| 0.5 | A | Rated current IR | Typ | 22 | p. 3 |
| 1.1 | mm | Contact pitch | Typ | 22 | p. 1 |
| 10,000 | mating cycles | Durability | Typ | 22 | p. 3 |
| 20–30 | s | Time within 5 °C of peak | Limit | 7 | p. 6 |
| 40 | mΩ | Contact resistance R | Typ | 22 | p. 3 |
| 50 | V (DC) | Working voltage | Max | 19 | p. 3 |
| 50 | V (DC) | Working voltage | Typ | 22 | p. 3 |
| +85 | °C | Operating temperature | Max | 19 | p. 3 |
| 245–260 (Tc table) | °C | Peak package body temperature Tp, Pb-free, by package volume and thickness | Limit | 7 | p. 6 |
| 500 | V (AC) | Withstanding voltage | Typ | 22 | p. 3 |
| 1000 | MΩ | Insulation resistance RISO | Typ | 22 | p. 3 |
| 1500 | pcs | Reel quantity | Typ | 22 | p. 4 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

The source has no absolute-maximum table. The reflow limits below are from the classification profile (J-STD-020E).

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Peak package body temperature Tp, Pb-free, by package volume and thickness | 245–260 (Tc table) | °C | p. 6 |
| Time within 5 °C of peak | 20–30 | s | p. 6 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | DAT2 | DAT2 | bidirectional | Data line 2 | p. 3 |
| 2 | DAT3 | CD/DAT3 | bidirectional | Card detection / data line 3 (SPI CS) | p. 3 |
| 3 | CMD | CMD | bidirectional | Command / answer | p. 3 |
| 4 | VDD | Vdd | power | Card power supply | p. 3 |
| 5 | CLK | CLK | input (card) | Clock | p. 3 |
| 6 | GND | Vss 2 | ground | Ground | p. 3 |
| 7 | DAT0 | DAT0 | bidirectional | Data line 0 | p. 3 |
| 8 | DAT1 | DAT1 | bidirectional | Data line 1 | p. 3 |
| G1 | SHIELD1 | (shell land, unnumbered) | mechanical | Shell solder tab; electrical role not stated | p. 1 |
| G2 | SHIELD2 | (shell land, unnumbered) | mechanical | Shell solder tab; electrical role not stated | p. 1 |

Recommended land (p. 1): the eight signal lands are numbered 8, 7, …, 1 from left to right, with the two shell lands on the far side of the body (above the signal row in the drawing). The library footprint `FP_MicroSD_Wurth_693070010811` has the same arrangement in its +y-down frame: pad 8 at x = −3.85 mm, pad 1 at x = +3.85 mm, shell lands at y = −9.25 mm.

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
| Operating temperature | -25 | +85 | °C | p. 3 |
| Working voltage | — | 50 | V (DC) | p. 3 |
| Current per contact | — | 0.5 | A | p. 3 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **Push-push vs push-pull:** the library header comment says "push-push card connector". The source says "Push-Pull MicroSD" (p. 1) and "Type: Push & Pull" (p. 3).

- **Shell lands as ground:** the library declares `SHIELD1` and `SHIELD2` as required pins and comments "Shell / mechanical solder tabs (GND, not signal)". The source lists only contacts 1–8 (p. 3) and draws the shell lands without a function (p. 1). It does not say the shell is grounded or electrically connected.

- **Courtyard:** the library courtyard is 12.7 × 12.5 mm centred at (0, −4.625) mm, so it spans x = ±6.35 mm and y = −10.875 to +1.625 mm. Scaled from the land drawing (not dimensioned), the body outline reaches about +6.7 mm on the pin-1 side and about +2.2 mm below the signal-row centre line, so the body appears to overhang the courtyard by roughly 0.4 mm and 0.6 mm there. The source does not dimension the body position relative to the lands.

- **Library comment "Pinout per MicroSD spec"**: the pin names agree with the source (p. 3); the SD specification itself is not a source here.

- **Electrical maximums:** the 40 mΩ contact resistance and 1000 MΩ insulation resistance carry no min/max (p. 3).

- **Card insertion force, retention and the meaning of "Polarity 8"** (p. 1) are not explained.

## 22. Usage notes

693070010811 is a surface-mount microSD (TransFlash) receptacle with 8 contacts and two shell solder tabs, rated 0.5 A per contact and 10,000 mating cycles (p. 1, p. 3). The source calls it "Push-Pull MicroSD" and "Type: Push & Pull" (p. 1, p. 3): the card is pushed in and pulled out by hand, with no push-push ejector. It has **no card-detect or write-protect switch**; the only card-detect means is CD/DAT3 on contact 2 (p. 3). Choose it for a compact, low-cost slot where the card is reachable by fingers.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Rated current IR | — | 0.5 | — | A | per contact (stated without qualifier) | p. 3 |
| Working voltage | — | 50 | — | V (DC) | | p. 3 |
| Withstanding voltage | — | 500 | — | V (AC) | | p. 3 |
| Contact resistance R | — | 40 | — | mΩ | footnote "1) Pin"; min/max not stated | p. 3 |
| Insulation resistance RISO | — | 1000 | — | MΩ | min/max not stated | p. 3 |
| Durability | — | 10,000 | — | mating cycles | | p. 3 |
| Contact pitch | — | 1.1 | — | mm | ±0.03 | p. 1 |
| Reel quantity | — | 1500 | — | pcs | 24 mm tape | p. 4 |

**Typical application.**

- The source gives no application circuit. It names the contacts only (p. 3); pull-ups, series resistors and supply switching are set by the SD specification and the host, not by this source.

- Card detect: the only card-detect function in the source is on CD/DAT3 (contact 2, p. 3). There is no mechanical detect or write-protect switch to wire.

**Pitfalls.**

- It is a **push-pull** socket, not push-push (p. 1, p. 3): leave finger room at the card slot.

- Do not expect a card-detect switch: pull CD/DAT3 per the SD specification if you need detection (p. 3).

- Washing agents and brushes may damage the contacts (p. 7).

- Würth recommends not storing the parts longer than 12 months before use (p. 7).
