# Hirose FH12 Series, 0.5 mm and 1 mm pitch FPC/FFC connectors (catalogue) (Nov. 1, 2016 (page 1 also shows 2013.11), 20 pages)

```json
{
  "schema": "pdf-digest/1",
  "class": "connector",
  "devices": [
    {
      "device": "connectors::DEBUG_CONN_10P",
      "parts": [
        "connectors::CONN_DEBUG_10P"
      ],
      "identities": [
        {
          "mfr": "Hirose Electric",
          "mpn": "FH12-10S-0.5SH(55)",
          "lcsc": "C506791"
        }
      ]
    },
    {
      "device": "connectors::FPC24_0P5",
      "parts": [
        "connectors::CONN_FPC24_0P5"
      ],
      "identities": [
        {
          "mfr": "Hirose Electric",
          "mpn": "FH12-24S-0.5SH(55)",
          "lcsc": "C202112"
        }
      ]
    },
    {
      "device": "connectors::FPC26_0P5_HIROSE_FH12",
      "parts": [
        "connectors::CON_HIROSE_FH12_26S_0P5SH_55"
      ],
      "identities": [
        {
          "mfr": "Hirose Electric",
          "mpn": "FH12-26S-0.5SH(55)",
          "lcsc": "C202113"
        }
      ]
    }
  ],
  "source": {
    "title": "Hirose FH12 Series, 0.5 mm and 1 mm pitch FPC/FFC connectors (catalogue)",
    "revision": "Nov. 1, 2016 (page 1 also shows 2013.11), 20 pages",
    "url": "https://www.hirose.com/product/p/CL0586-0576-2-55",
    "retrieved_from": null,
    "sha256": "9f056f58ff000739633cc3cb7697ba185967083dcf1429b7ab10783b3f55bac5",
    "pages": 20,
    "evidence": "docs/fh12-series.evidence.md"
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

### connectors::DEBUG_CONN_10P

Page numbers are PDF pages; in this catalogue they equal the printed page numbers. **The URL is flagged.** The repository records no official URL for this PDF or for this part. The URL above is the Hirose product page for the 26-contact sibling, from `hirose-fh12-26s-0.5sh.evidence.md`. It stands in only so that the source has an https link.

### connectors::FPC24_0P5

Page numbers are PDF pages; in this catalogue they equal the printed page numbers. **The URL is flagged.** The repository records no official URL for the PDF itself. `lib/connectors/docs/README-board.md` gives only "https://www.hirose.com (via LCSC C202112)". The URL above is the Hirose product page recorded in `hirose-fh12-26s-0.5sh.evidence.md`, which is for the 26-contact sibling, not a document link.

### connectors::FPC26_0P5_HIROSE_FH12

Page numbers are PDF pages; in this catalogue they equal the printed page numbers. The URL is the Hirose product page for this part, recorded in `lib/connectors/docs/hirose-fh12-26s-0.5sh.evidence.md`. It is a product page, not a link to the PDF, and was not fetched again. **Flag: the repository records no official URL for the PDF itself.**

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

### connectors::DEBUG_CONN_10P

- Recommended land (p. 11, "0.5mm Pitch" land figure; the same table serves bottom and top contact):
  - contact lands 0.3 ± 0.03 × 1.3 ± 0.1 mm on 0.5 ± 0.05 mm pitch, A = 4.5 ± 0.05 mm centre to centre;
  - hold-down lands 2.2 ± 0.1 mm high, B = 10.1 ± 0.1 mm outer and C = 6.5 ± 0.1 mm inner span;
  - 1.5 ± 0.1 mm between the hold-down and contact land edges;
  - metal mask 0.25 mm wide, 0.15 mm thick.

- **Library land check.** `FP_FPC10_0P5` gives contacts 0.3 × 1.3 mm at x = 0.5 · (n − 5.5), y = −1.85. Hold-downs are 1.8 × 2.2 mm at x = ±4.15, y = +1.40. From p. 11: hold-down width (B − C) / 2 = 1.8, centre ±(B + C) / 4 = ±4.15, row separation 0.65 + 1.5 + 1.1 = 3.25 = 1.40 + 1.85. All match.

- **Contact-1 end, checked on p. 4, top view of the 0.5 mm bottom-contact drawing.** The tails exit at the top of the view and the actuator is at the bottom. A ▽ "polarizing mark indicator" is at the left front corner, and a "Number of Contacts indicator" is at the right. The library puts the contact row at −y (top of the view in CoHDL's +y-down frame) and pad 1 at −x, the ▽ end. That is the same view with no rotation or reflection, **if** the ▽ marks contact 1. The catalogue does not say that it does; see below.

- Recommended reflow profile: peak 250 °C (p. 16).

### connectors::FPC24_0P5

- Recommended land (p. 11, "0.5mm Pitch" land figure; the same table serves bottom and top contact):
  - contact lands 0.3 ± 0.03 × 1.3 ± 0.1 mm on 0.5 ± 0.05 mm pitch, A = 11.5 ± 0.05 mm centre to centre;
  - hold-down lands 2.2 ± 0.1 mm high, B = 17.1 ± 0.1 mm outer and C = 13.5 ± 0.1 mm inner span;
  - 1.5 ± 0.1 mm between the hold-down and contact land edges;
  - metal mask 0.25 mm wide, 0.15 mm thick.

- **Library land check.** `FP_FPC24_0P5` gives contacts 0.3 × 1.3 mm at x = 0.5 · (n − 12.5), y = −1.85. Hold-downs are 1.8 × 2.2 mm at x = ±7.65, y = +1.40. From p. 11: hold-down width (B − C) / 2 = 1.8, centre ±(B + C) / 4 = ±7.65, row separation 0.65 + 1.5 + 1.1 = 3.25 = 1.40 + 1.85. All match.

- **Contact-1 end, checked on p. 4, top view of the 0.5 mm bottom-contact drawing.** The tails exit at the top of the view and the actuator is at the bottom. A ▽ "polarizing mark indicator" is at the left front corner, and a "Number of Contacts indicator" is at the right. The library puts the contact row at −y (top of the view in CoHDL's +y-down frame) and pad 1 at −x, the ▽ end. That is the same view with no rotation or reflection, **if** the ▽ marks contact 1. The catalogue does not say that it does; see below.

- Recommended reflow profile: peak 250 °C (p. 16).

### connectors::FPC26_0P5_HIROSE_FH12

- Recommended land (p. 11, "0.5mm Pitch" land figure; the same table serves bottom and top contact):
  - contact lands 0.3 ± 0.03 × 1.3 ± 0.1 mm on 0.5 ± 0.05 mm pitch, A = 12.5 ± 0.05 mm centre to centre;
  - hold-down lands 2.2 ± 0.1 mm high, B = 18.1 ± 0.1 mm outer and C = 14.5 ± 0.1 mm inner span;
  - 1.5 ± 0.1 mm between the hold-down and contact land edges;
  - metal mask 0.25 mm wide, 0.15 mm thick.

- **Library land check.** `FP_HIROSE_FH12_26S_0P5SH` gives contacts 0.3 × 1.3 mm at x = 0.5 · (n − 13.5), y = −1.85. Hold-downs are 1.8 × 2.2 mm at x = ±8.15, y = +1.40. From p. 11: hold-down width (B − C) / 2 = 1.8, centre ±(B + C) / 4 = ±8.15, row separation 0.65 + 1.5 + 1.1 = 3.25 = 1.40 + 1.85. All match.

- **Contact-1 end, checked on p. 4, top view of the 0.5 mm bottom-contact drawing.** The tails exit at the top of the view and the actuator is at the bottom. A ▽ "polarizing mark indicator" is at the left front corner, and a "Number of Contacts indicator" is at the right. The library puts the contact row at −y (top of the view in CoHDL's +y-down frame) and pad 1 at −x, the ▽ end. That is the same view with no rotation or reflection, **if** the ▽ marks contact 1. The catalogue does not say that it does; see below.

- Recommended reflow profile: peak 250 °C (p. 16).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| −40 | °C | Operating temperature (includes temperature rise from current) | Min | 19 | p. 2 |
| −40 | °C | Operating temperature (includes temperature rise from current) | Min | 19 | p. 2 |
| −40 | °C | Operating temperature (includes temperature rise from current) | Min | 19 | p. 2 |
| −10 to +50 | °C | Storage temperature, long-term storage before mounting (note 3) | Limit | 7 | p. 2 |
| −10 to +50 | °C | Storage temperature, long-term storage before mounting (note 3) | Limit | 7 | p. 2 |
| −10 to +50 | °C | Storage temperature, long-term storage before mounting (note 3) | Limit | 7 | p. 2 |
| 0.25 | mm | FPC/FFC thickness | Min | 22 | p. 2, p. 11 |
| 0.25 | mm | FPC/FFC thickness | Min | 22 | p. 2, p. 11 |
| 0.25 | mm | FPC/FFC thickness | Min | 22 | p. 2, p. 11 |
| 0.3 | mm | FPC/FFC thickness | Typ | 22 | p. 2, p. 11 |
| 0.3 | mm | FPC/FFC thickness | Typ | 22 | p. 2, p. 11 |
| 0.3 | mm | FPC/FFC thickness | Typ | 22 | p. 2, p. 11 |
| 0.35 | mm | FPC/FFC thickness | Max | 22 | p. 2, p. 11 |
| 0.35 | mm | FPC/FFC thickness | Max | 22 | p. 2, p. 11 |
| 0.35 | mm | FPC/FFC thickness | Max | 22 | p. 2, p. 11 |
| 0.5 | A DC | Current rating | Max | 22 | p. 2 |
| 0.5 | A DC | Current rating | Max | 22 | p. 2 |
| 0.5 | A DC | Current rating | Max | 22 | p. 2 |
| 0.5 | mm | Pitch | Typ | 22 | p. 4 |
| 0.5 | mm | Pitch | Typ | 22 | p. 4 |
| 0.5 | mm | Pitch | Typ | 22 | p. 4 |
| 2 | mm | Height | Typ | 22 | p. 4 |
| 2 | mm | Height | Typ | 22 | p. 4 |
| 2 | mm | Height | Typ | 22 | p. 4 |
| 4.5 | mm | Dimension A (10 contacts) | Typ | 22 | p. 4 |
| 4.6 / 5.6 | mm | Depth | Typ | 22 | p. 4 |
| 4.6 / 5.6 | mm | Depth | Typ | 22 | p. 4 |
| 4.6 / 5.6 | mm | Depth | Typ | 22 | p. 4 |
| 5.5 | mm | FPC/FFC width B (10 contacts) | Typ | 22 | p. 11 |
| 8.1 / 9.1 / 5.57 | mm | Dimension B / C / D (10 contacts) | Typ | 22 | p. 4 |
| 11.5 | mm | Dimension A (24 contacts) | Typ | 22 | p. 4 |
| 12.5 | mm | Dimension A (26 contacts) | Typ | 22 | p. 4 |
| 12.5 | mm | FPC/FFC width B (24 contacts) | Typ | 22 | p. 11 |
| 13.5 | mm | FPC/FFC width B (26 contacts) | Typ | 22 | p. 11 |
| 15.1 / 16.1 / 12.57 | mm | Dimension B / C / D (24 contacts) | Typ | 22 | p. 4 |
| 16.1 / 17.1 / 13.57 | mm | Dimension B / C / D (26 contacts) | Typ | 22 | p. 4 |
| 20 | cycles | Durability | Min | 22 | p. 2 |
| 20 | cycles | Durability | Min | 22 | p. 2 |
| 20 | cycles | Durability | Min | 22 | p. 2 |
| 50 | mΩ | Contact resistance | Max | 22 | p. 2 |
| 50 | mΩ | Contact resistance | Max | 22 | p. 2 |
| 50 | mΩ | Contact resistance | Max | 22 | p. 2 |
| 50 | V AC | Voltage rating | Max | 22 | p. 2 |
| 50 | V AC | Voltage rating | Max | 22 | p. 2 |
| 50 | V AC | Voltage rating | Max | 22 | p. 2 |
| +85 | °C | Operating temperature (includes temperature rise from current) | Max | 19 | p. 2 |
| +85 | °C | Operating temperature (includes temperature rise from current) | Max | 19 | p. 2 |
| +85 | °C | Operating temperature (includes temperature rise from current) | Max | 19 | p. 2 |
| 90 | % RH | Operating humidity (no condensation) | Max | 19 | p. 2 |
| 90 | % RH | Operating humidity (no condensation) | Max | 19 | p. 2 |
| 90 | % RH | Operating humidity (no condensation) | Max | 19 | p. 2 |
| 150 | V AC | Withstanding voltage | Min | 22 | p. 2 |
| 150 | V AC | Withstanding voltage | Min | 22 | p. 2 |
| 150 | V AC | Withstanding voltage | Min | 22 | p. 2 |
| 250 | °C | Reflow peak in Hirose's test profile | Limit | 7 | p. 16 |
| 250 | °C | Reflow peak in Hirose's test profile | Limit | 7 | p. 16 |
| 250 | °C | Reflow peak in Hirose's test profile | Limit | 7 | p. 16 |
| 350 ± 10 °C for 5 s | — | Resistance to soldering heat, manual soldering (test condition) | Limit | 7 | p. 2 |
| 350 ± 10 °C for 5 s | — | Resistance to soldering heat, manual soldering (test condition) | Limit | 7 | p. 2 |
| 350 ± 10 °C for 5 s | — | Resistance to soldering heat, manual soldering (test condition) | Limit | 7 | p. 2 |
| 500 | MΩ | Insulation resistance | Min | 22 | p. 2 |
| 500 | MΩ | Insulation resistance | Min | 22 | p. 2 |
| 500 | MΩ | Insulation resistance | Min | 22 | p. 2 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

### connectors::DEBUG_CONN_10P

The catalogue has no absolute-maximum table. The rows below are test and storage conditions, not damage thresholds.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Resistance to soldering heat, manual soldering (test condition) | 350 ± 10 °C for 5 s | — | p. 2 |
| Reflow peak in Hirose's test profile | 250 | °C | p. 16 |
| Storage temperature, long-term storage before mounting (note 3) | −10 to +50 | °C | p. 2 |

### connectors::FPC24_0P5

The catalogue has no absolute-maximum table. The rows below are test and storage conditions, not damage thresholds.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Resistance to soldering heat, manual soldering (test condition) | 350 ± 10 °C for 5 s | — | p. 2 |
| Reflow peak in Hirose's test profile | 250 | °C | p. 16 |
| Storage temperature, long-term storage before mounting (note 3) | −10 to +50 | °C | p. 2 |

### connectors::FPC26_0P5_HIROSE_FH12

The catalogue has no absolute-maximum table. The rows below are test and storage conditions, not damage thresholds.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Resistance to soldering heat, manual soldering (test condition) | 350 ± 10 °C for 5 s | — | p. 2 |
| Reflow peak in Hirose's test profile | 250 | °C | p. 16 |
| Storage temperature, long-term storage before mounting (note 3) | −10 to +50 | °C | p. 2 |

## 8. Pinout and pin description

### connectors::DEBUG_CONN_10P

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | SWDIO | contact 1 | Bidirectional | Library: SWD data / JTAG TMS | p. 4 |
| 2 | SWCLK | contact 2 | Bidirectional | Library: SWD clock / JTAG TCK | p. 4 |
| 3 | UART_TX | contact 3 | Bidirectional | Library: SF32 DBG_UART TX | p. 4 |
| 4 | UART_RX | contact 4 | Bidirectional | Library: SF32 DBG_UART RX | p. 4 |
| 5 | BOOT | contact 5 | Input | Library: ESP32-S3 GPIO0 strap | p. 4 |
| 6 | NRST | contact 6 | Bidirectional | Library: ESP32-S3 EN | p. 4 |
| 7 | VCC | contact 7 | Power out | Library: 3.3 V reference for the probe | p. 4 |
| 8 | GND | contact 8 | Power in | Library: ground | p. 4 |
| 9 | GND2 | contact 9 | Power in | Library: ground | p. 4 |
| 10 | GND3 | contact 10 | Power in | Library: ground | p. 4 |
| MP | MP | metal fittings (hold-downs) | Passive | Two tin-plated brass hold-down lands; mechanical | p. 2, p. 11 |

### connectors::FPC24_0P5

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | contact 1 | Bidirectional | FPC conductor 1; the board assigns the signal | p. 4 |
| 2 | P2 | contact 2 | Bidirectional | FPC conductor | p. 4 |
| 3 | P3 | contact 3 | Bidirectional | FPC conductor | p. 4 |
| 4 | P4 | contact 4 | Bidirectional | FPC conductor | p. 4 |
| 5 | P5 | contact 5 | Bidirectional | FPC conductor | p. 4 |
| 6 | P6 | contact 6 | Bidirectional | FPC conductor | p. 4 |
| 7 | P7 | contact 7 | Bidirectional | FPC conductor | p. 4 |
| 8 | P8 | contact 8 | Bidirectional | FPC conductor | p. 4 |
| 9 | P9 | contact 9 | Bidirectional | FPC conductor | p. 4 |
| 10 | P10 | contact 10 | Bidirectional | FPC conductor | p. 4 |
| 11 | P11 | contact 11 | Bidirectional | FPC conductor | p. 4 |
| 12 | P12 | contact 12 | Bidirectional | FPC conductor | p. 4 |
| 13 | P13 | contact 13 | Bidirectional | FPC conductor | p. 4 |
| 14 | P14 | contact 14 | Bidirectional | FPC conductor | p. 4 |
| 15 | P15 | contact 15 | Bidirectional | FPC conductor | p. 4 |
| 16 | P16 | contact 16 | Bidirectional | FPC conductor | p. 4 |
| 17 | P17 | contact 17 | Bidirectional | FPC conductor | p. 4 |
| 18 | P18 | contact 18 | Bidirectional | FPC conductor | p. 4 |
| 19 | P19 | contact 19 | Bidirectional | FPC conductor | p. 4 |
| 20 | P20 | contact 20 | Bidirectional | FPC conductor | p. 4 |
| 21 | P21 | contact 21 | Bidirectional | FPC conductor | p. 4 |
| 22 | P22 | contact 22 | Bidirectional | FPC conductor | p. 4 |
| 23 | P23 | contact 23 | Bidirectional | FPC conductor | p. 4 |
| 24 | P24 | contact 24 | Bidirectional | FPC conductor 24 | p. 4 |
| MP | MP | metal fittings (hold-downs) | Passive | Two tin-plated brass hold-down lands; mechanical | p. 2, p. 11 |

### connectors::FPC26_0P5_HIROSE_FH12

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | contact 1 | Bidirectional | FPC conductor 1; the board assigns the signal | p. 4 |
| 2 | P2 | contact 2 | Bidirectional | FPC conductor | p. 4 |
| 3 | P3 | contact 3 | Bidirectional | FPC conductor | p. 4 |
| 4 | P4 | contact 4 | Bidirectional | FPC conductor | p. 4 |
| 5 | P5 | contact 5 | Bidirectional | FPC conductor | p. 4 |
| 6 | P6 | contact 6 | Bidirectional | FPC conductor | p. 4 |
| 7 | P7 | contact 7 | Bidirectional | FPC conductor | p. 4 |
| 8 | P8 | contact 8 | Bidirectional | FPC conductor | p. 4 |
| 9 | P9 | contact 9 | Bidirectional | FPC conductor | p. 4 |
| 10 | P10 | contact 10 | Bidirectional | FPC conductor | p. 4 |
| 11 | P11 | contact 11 | Bidirectional | FPC conductor | p. 4 |
| 12 | P12 | contact 12 | Bidirectional | FPC conductor | p. 4 |
| 13 | P13 | contact 13 | Bidirectional | FPC conductor | p. 4 |
| 14 | P14 | contact 14 | Bidirectional | FPC conductor | p. 4 |
| 15 | P15 | contact 15 | Bidirectional | FPC conductor | p. 4 |
| 16 | P16 | contact 16 | Bidirectional | FPC conductor | p. 4 |
| 17 | P17 | contact 17 | Bidirectional | FPC conductor | p. 4 |
| 18 | P18 | contact 18 | Bidirectional | FPC conductor | p. 4 |
| 19 | P19 | contact 19 | Bidirectional | FPC conductor | p. 4 |
| 20 | P20 | contact 20 | Bidirectional | FPC conductor | p. 4 |
| 21 | P21 | contact 21 | Bidirectional | FPC conductor | p. 4 |
| 22 | P22 | contact 22 | Bidirectional | FPC conductor | p. 4 |
| 23 | P23 | contact 23 | Bidirectional | FPC conductor | p. 4 |
| 24 | P24 | contact 24 | Bidirectional | FPC conductor | p. 4 |
| 25 | P25 | contact 25 | Bidirectional | FPC conductor | p. 4 |
| 26 | P26 | contact 26 | Bidirectional | FPC conductor 26 | p. 4 |
| MP | MP | metal fittings (hold-downs) | Passive | Two tin-plated brass hold-down lands; mechanical | p. 2, p. 11 |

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

### connectors::DEBUG_CONN_10P

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (includes temperature rise from current) | −40 | +85 | °C | p. 2 |
| Operating humidity (no condensation) | — | 90 | % RH | p. 2 |

### connectors::FPC24_0P5

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (includes temperature rise from current) | −40 | +85 | °C | p. 2 |
| Operating humidity (no condensation) | — | 90 | % RH | p. 2 |

### connectors::FPC26_0P5_HIROSE_FH12

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (includes temperature rise from current) | −40 | +85 | °C | p. 2 |
| Operating humidity (no condensation) | — | 90 | % RH | p. 2 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

### connectors::DEBUG_CONN_10P

- **Which end is contact 1.** The catalogue's 0.5 mm bottom-contact drawing marks a ▽ "polarizing mark indicator" at one end (p. 4) but never says that it is contact 1. The only "No.1 contact" labels in the catalogue are on the vertical-mount land figures (p. 11). The library's pad 1 at the ▽ end agrees with the drawing's view, but the source does not confirm it. Check it against Hirose's per-part drawing before release.

- Whether the hold-downs may be tied to ground or another net.

- Per-contact derating with ambient temperature.

- An official URL for this PDF; see the note under Identity.

### connectors::FPC24_0P5

- **Which end is contact 1.** The catalogue's 0.5 mm bottom-contact drawing marks a ▽ "polarizing mark indicator" at one end (p. 4) but never says that it is contact 1. The only "No.1 contact" labels in the catalogue are on the vertical-mount land figures (p. 11). The library's pad 1 at the ▽ end agrees with the drawing's view, but the source does not confirm it. Check it against Hirose's per-part drawing before release.

- Whether the hold-downs may be tied to ground or another net.

- Per-contact derating with ambient temperature.

- An official URL for this PDF; see the note under Identity.

### connectors::FPC26_0P5_HIROSE_FH12

- **Which end is contact 1.** The catalogue's 0.5 mm bottom-contact drawing marks a ▽ "polarizing mark indicator" at one end (p. 4) but never says that it is contact 1. The only "No.1 contact" labels in the catalogue are on the vertical-mount land figures (p. 11). The library's pad 1 at the ▽ end agrees with the drawing's view, but the source does not confirm it. Check it against Hirose's per-part drawing before release.

- Whether the hold-downs may be tied to ground or another net.

- Per-contact derating with ambient temperature.

- An official URL for this PDF; see the note under Identity.

## 22. Usage notes

### connectors::DEBUG_CONN_10P

FH12-10S-0.5SH(55) is a 10-contact, 0.5 mm pitch, bottom-contact FPC/FFC connector. It mounts SMT horizontally, has a rotating one-touch ZIF actuator, and in the (55) version is gold plated (pp. 1–4). The FPC goes in with its exposed conductors **facing down** (p. 17). The connector is 2 mm high (p. 4, note 5). It is rated 0.5 A DC per contact, 70 % of that when every contact carries current, and 50 V AC (p. 2). It takes a 0.3 ± 0.05 mm gold-plated FPC/FFC end (p. 2). Do not use it with a top-contact flex, or for supply currents above the per-contact rating. The library uses it as a 10-way debug port (SWD, UART, boot, reset and power). The pin functions come from the library, not from Hirose.

**Other electrical characteristics.**

Materials (p. 2): insulator polyamide (beige) or PPS (dark brown), UL94V-0; contacts phosphor bronze, gold plated; metal fittings brass, tin plated. Plating code (55) = gold plated (p. 2).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Current rating | — | — | 0.5 | A DC | Per contact; use 70 % when all contacts carry current (note 1) | p. 2 |
| Voltage rating | — | — | 50 | V AC | — | p. 2 |
| Insulation resistance | 500 | — | — | MΩ | 100 V DC | p. 2 |
| Withstanding voltage | 150 | — | — | V AC | 1 minute, no flashover or breakdown | p. 2 |
| Contact resistance | — | — | 50 | mΩ | 1 mA | p. 2 |
| Durability | 20 | — | — | cycles | Insertion/withdrawal, contact resistance ≤ 50 mΩ after | p. 2 |
| Pitch | — | 0.5 | — | mm | — | p. 4 |
| Dimension A (10 contacts) | — | 4.5 | — | mm | Contact 1 to contact 10 centres | p. 4 |
| Dimension B / C / D (10 contacts) | — | 8.1 / 9.1 / 5.57 | — | mm | B body width, C overall incl. fittings (top view); D front-view span | p. 4 |
| Height | — | 2 | — | mm | Standard actuator | p. 4 |
| Depth | — | 4.6 / 5.6 | — | mm | Body / with actuator, side view | p. 4 |
| FPC/FFC thickness | 0.25 | 0.3 | 0.35 | mm | Gold-plated contact end | p. 2, p. 11 |
| FPC/FFC width B (10 contacts) | — | 5.5 | — | mm | ±0.07 | p. 11 |

**Typical application.**

- Insert the FPC/FFC fully and parallel to the board, conductors **facing down**, then rotate the actuator closed (p. 17). Do not load the FPC while locking (p. 18).

- Flex end (p. 11):
  - conductors 0.35 ± 0.03 mm wide (FPC) or 0.3 ± 0.03 mm (FFC), on 0.5 ± 0.05 mm pitch;
  - A = 4.5 mm between the outer conductors, B = 5.5 ± 0.07 mm overall width;
  - exposed length 3.5 mm min, stiffener region 4.5 mm min;
  - stiffener thickness 0.188 mm min, so that C = 0.3 ± 0.05 mm.

- The FH12 bottom-contact and top-contact (FH12A) versions take the flex with its conductive surface on opposite sides (p. 3, series configuration; pp. 17, 19). If a flex designed for one is used in the other, its conductors either face away from the contacts or, once turned over, land in reverse order. Which flex conductor meets contact 1 is the agent's inference from this; the catalogue does not draw it.

**Pitfalls.**

- The device fixes a board-specific debug pinout: contact 1 SWDIO, 2 SWCLK, 3/4 UART, 5 BOOT, 6 NRST, 7 VCC, 8–10 GND (`lib/connectors/src/fpc/fpc.cohdl`). Hirose assigns no functions (p. 4). The probe adapter's flex must match it, including the conductors-down orientation, or contact 1 lands on contact 10.

- VCC is one contact rated 0.5 A, derated to 70 % with all contacts loaded (p. 2). It is a reference for the probe, not a supply path.

- Bottom contact: conductors face down (p. 17). The top-contact FH12A version needs them up (p. 19). Getting this wrong mirrors every signal.

- Derate to 70 % of 0.5 A when every contact carries current (p. 2, note 1). Use several contacts for a supply.

- Durability is only 20 insertion cycles (p. 2).

- The hold-downs are tin-plated brass fittings (p. 2). The catalogue gives them no electrical function; the library's `MP` pin is optional and passive.

### connectors::FPC24_0P5

FH12-24S-0.5SH(55) is a 24-contact, 0.5 mm pitch, bottom-contact FPC/FFC connector. It mounts SMT horizontally, has a rotating one-touch ZIF actuator, and in the (55) version is gold plated (pp. 1–4). The FPC goes in with its exposed conductors **facing down** (p. 17). The connector is 2 mm high (p. 4, note 5). It is rated 0.5 A DC per contact, 70 % of that when every contact carries current, and 50 V AC (p. 2). It takes a 0.3 ± 0.05 mm gold-plated FPC/FFC end (p. 2). Do not use it with a top-contact flex, or for supply currents above the per-contact rating.

**Other electrical characteristics.**

Materials (p. 2): insulator polyamide (beige) or PPS (dark brown), UL94V-0; contacts phosphor bronze, gold plated; metal fittings brass, tin plated. Plating code (55) = gold plated (p. 2).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Current rating | — | — | 0.5 | A DC | Per contact; use 70 % when all contacts carry current (note 1) | p. 2 |
| Voltage rating | — | — | 50 | V AC | — | p. 2 |
| Insulation resistance | 500 | — | — | MΩ | 100 V DC | p. 2 |
| Withstanding voltage | 150 | — | — | V AC | 1 minute, no flashover or breakdown | p. 2 |
| Contact resistance | — | — | 50 | mΩ | 1 mA | p. 2 |
| Durability | 20 | — | — | cycles | Insertion/withdrawal, contact resistance ≤ 50 mΩ after | p. 2 |
| Pitch | — | 0.5 | — | mm | — | p. 4 |
| Dimension A (24 contacts) | — | 11.5 | — | mm | Contact 1 to contact 24 centres | p. 4 |
| Dimension B / C / D (24 contacts) | — | 15.1 / 16.1 / 12.57 | — | mm | B body width, C overall incl. fittings (top view); D front-view span | p. 4 |
| Height | — | 2 | — | mm | Standard actuator | p. 4 |
| Depth | — | 4.6 / 5.6 | — | mm | Body / with actuator, side view | p. 4 |
| FPC/FFC thickness | 0.25 | 0.3 | 0.35 | mm | Gold-plated contact end | p. 2, p. 11 |
| FPC/FFC width B (24 contacts) | — | 12.5 | — | mm | ±0.07 | p. 11 |

**Typical application.**

- Insert the FPC/FFC fully and parallel to the board, conductors **facing down**, then rotate the actuator closed (p. 17). Do not load the FPC while locking (p. 18).

- Flex end (p. 11):
  - conductors 0.35 ± 0.03 mm wide (FPC) or 0.3 ± 0.03 mm (FFC), on 0.5 ± 0.05 mm pitch;
  - A = 11.5 mm between the outer conductors, B = 12.5 ± 0.07 mm overall width;
  - exposed length 3.5 mm min, stiffener region 4.5 mm min;
  - stiffener thickness 0.188 mm min, so that C = 0.3 ± 0.05 mm.

- The FH12 bottom-contact and top-contact (FH12A) versions take the flex with its conductive surface on opposite sides (p. 3, series configuration; pp. 17, 19). If a flex designed for one is used in the other, its conductors either face away from the contacts or, once turned over, land in reverse order. Which flex conductor meets contact 1 is the agent's inference from this; the catalogue does not draw it.

**Pitfalls.**

- Bottom contact: conductors face down (p. 17). The top-contact FH12A version needs them up (p. 19). Getting this wrong mirrors every signal.

- Derate to 70 % of 0.5 A when every contact carries current (p. 2, note 1). Use several contacts for a supply.

- Durability is only 20 insertion cycles (p. 2).

- The hold-downs are tin-plated brass fittings (p. 2). The catalogue gives them no electrical function; the library's `MP` pin is optional and passive.

### connectors::FPC26_0P5_HIROSE_FH12

FH12-26S-0.5SH(55) is a 26-contact, 0.5 mm pitch, bottom-contact FPC/FFC connector. It mounts SMT horizontally, has a rotating one-touch ZIF actuator, and in the (55) version is gold plated (pp. 1–4). The FPC goes in with its exposed conductors **facing down** (p. 17). The connector is 2 mm high (p. 4, note 5). It is rated 0.5 A DC per contact, 70 % of that when every contact carries current, and 50 V AC (p. 2). It takes a 0.3 ± 0.05 mm gold-plated FPC/FFC end (p. 2). Do not use it with a top-contact flex, or for supply currents above the per-contact rating. The library has no example board for it; `hirose-fh12-26s-0.5sh.evidence.md` leaves the flex orientation to the board that uses it.

**Other electrical characteristics.**

Materials (p. 2): insulator polyamide (beige) or PPS (dark brown), UL94V-0; contacts phosphor bronze, gold plated; metal fittings brass, tin plated. Plating code (55) = gold plated (p. 2).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Current rating | — | — | 0.5 | A DC | Per contact; use 70 % when all contacts carry current (note 1) | p. 2 |
| Voltage rating | — | — | 50 | V AC | — | p. 2 |
| Insulation resistance | 500 | — | — | MΩ | 100 V DC | p. 2 |
| Withstanding voltage | 150 | — | — | V AC | 1 minute, no flashover or breakdown | p. 2 |
| Contact resistance | — | — | 50 | mΩ | 1 mA | p. 2 |
| Durability | 20 | — | — | cycles | Insertion/withdrawal, contact resistance ≤ 50 mΩ after | p. 2 |
| Pitch | — | 0.5 | — | mm | — | p. 4 |
| Dimension A (26 contacts) | — | 12.5 | — | mm | Contact 1 to contact 26 centres | p. 4 |
| Dimension B / C / D (26 contacts) | — | 16.1 / 17.1 / 13.57 | — | mm | B body width, C overall incl. fittings (top view); D front-view span | p. 4 |
| Height | — | 2 | — | mm | Standard actuator | p. 4 |
| Depth | — | 4.6 / 5.6 | — | mm | Body / with actuator, side view | p. 4 |
| FPC/FFC thickness | 0.25 | 0.3 | 0.35 | mm | Gold-plated contact end | p. 2, p. 11 |
| FPC/FFC width B (26 contacts) | — | 13.5 | — | mm | ±0.07 | p. 11 |

**Typical application.**

- Insert the FPC/FFC fully and parallel to the board, conductors **facing down**, then rotate the actuator closed (p. 17). Do not load the FPC while locking (p. 18).

- Flex end (p. 11):
  - conductors 0.35 ± 0.03 mm wide (FPC) or 0.3 ± 0.03 mm (FFC), on 0.5 ± 0.05 mm pitch;
  - A = 12.5 mm between the outer conductors, B = 13.5 ± 0.07 mm overall width;
  - exposed length 3.5 mm min, stiffener region 4.5 mm min;
  - stiffener thickness 0.188 mm min, so that C = 0.3 ± 0.05 mm.

- The FH12 bottom-contact and top-contact (FH12A) versions take the flex with its conductive surface on opposite sides (p. 3, series configuration; pp. 17, 19). If a flex designed for one is used in the other, its conductors either face away from the contacts or, once turned over, land in reverse order. Which flex conductor meets contact 1 is the agent's inference from this; the catalogue does not draw it.

**Pitfalls.**

- Bottom contact: conductors face down (p. 17). The top-contact FH12A version needs them up (p. 19). Getting this wrong mirrors every signal.

- Derate to 70 % of 0.5 A when every contact carries current (p. 2, note 1). Use several contacts for a supply.

- Durability is only 20 insertion cycles (p. 2).

- The hold-downs are tin-plated brass fittings (p. 2). The catalogue gives them no electrical function; the library's `MP` pin is optional and passive.
