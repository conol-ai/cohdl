# GBLC05C-LF-T7 — single-line bidirectional low-capacitance TVS array, 5 V stand-off, SOD-323

```json
{
  "schema": "pdf-digest/1",
  "class": "esd",
  "device": "@contrib/esd::GBLC05C",
  "parts": [
    "@contrib/esd::ESD_GBLC05C"
  ],
  "identities": [
    {
      "mfr": "ProTek",
      "mpn": "GBLC05C-LF-T7",
      "lcsc": "C85355"
    }
  ],
  "source": {
    "title": "GBLC03 - GBLC24C Ultra Low Capacitance TVS Array",
    "revision": "05126.R22, 6/19",
    "url": "https://www.protekdevices.com",
    "retrieved_from": null,
    "sha256": "dbeb3a585f49a0b376d9ebf243c0caa6123dfe8c46f380995146252986c7ff97",
    "pages": 8,
    "evidence": "docs/gblc05c.pdf"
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

Page numbers are physical PDF pages; they equal the printed "Page N" (1–8). The recorded URL is only the ProTek home page, which the PDF prints as `www.protekdevices.com` (p. 8). The package README calls the PDF a "manufacturer-supplied copy" and gives no document link, so no document URL is recorded.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended SOD-323 pad layout (p. 6): overall span A 2.87–3.12 mm, pad width B 0.66–0.91 mm, pad height C 0.66–0.91 mm.

- Library `FP_SOD323_2P5X1P25mm`: 0.80 × 0.80 mm pads at x = ±1.10 mm, so the overall span is 3.00 mm. Both values are inside the ranges on p. 6.

- Package outline (p. 6): body A 1.60–1.90 mm long, B 1.15–1.45 mm wide; lead-tip span C 2.39–2.70 mm; lead width E 0.25–0.40 mm; height D 0.80–1.10 mm.

- Place it close to the connector; the source gives no layout advice beyond the land.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Operating temperature TA | Min | 19 | p. 2 |
| -55 to 150 | °C | Storage temperature TSTG | Limit | 7 | p. 2 |
| 3 | pF | Capacitance C | Typ | 9 | p. 2 |
| 5 | µA | Leakage current ID | Max | 9 | p. 2 |
| 5.0 | V | Rated stand-off voltage VWM | Typ | 9 | p. 2 |
| 5.0 | V | Working voltage (stand-off VWM, either polarity for the bidirectional part) | Max | 19 | p. 2 |
| 5C | — | Marking code | Typ | 22 | p. 2 |
| 6.0 | V | Breakdown voltage V(BR) | Min | 9 | p. 2 |
| 9.8 | V | Clamping voltage VC | Max | 9 | p. 2 |
| ±15 air / ±8 contact | kV | IEC 61000-4-2 (Features) | Max | 22 | p. 1 |
| ±20 | kV | ISO 10605 ESD | Max | 22 | p. 1 |
| 40 | A | IEC 61000-4-4 EFT | Max | 22 | p. 1 |
| 150 | °C | Operating temperature TA | Max | 19 | p. 2 |
| 350 | W | Peak pulse power PPP (tp = 8/20 µs) | Limit | 7 | p. 2 |
| 3000 | pcs | Reel quantity | Typ | 22 | p. 7 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Peak pulse power PPP (tp = 8/20 µs) | 350 | W | p. 2 |
| Storage temperature TSTG | -55 to 150 | °C | p. 2 |

The Mechanical Characteristics list gives "Solder Reflow Temperature: Pure-Tin - Sn, 100: 260-270°C" (p. 1). It does not say whether that is a peak limit or a process window, so it is not listed as a rating here.

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | A | 1 | passive | One terminal of the bidirectional array; line or ground | p. 1 |
| 2 | B | 2 | passive | Other terminal; ground or line | p. 1 |

The bidirectional pin configuration (p. 1) is symmetric, so either pad may go to the line. The source prints a polarity band only on unidirectional parts (p. 7), so a GBLC05C body carries no pin-1 mark.

## 9. Diode/TVS reverse ratings

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Rated stand-off voltage VWM | — | 5.0 | — | V | GBLC05C row, per line, 25 °C | p. 2 |
| Breakdown voltage V(BR) | 6.0 | — | — | V | @ 1 mA, 25 °C | p. 2 |
| Clamping voltage VC | — | — | 9.8 | V | @ IP = 1 A (8/20 µs, Fig. 2) | p. 2 |
| Leakage current ID | — | — | 5 | µA | @ VWM, 25 °C | p. 2 |
| Capacitance C | — | 3 | — | pF | @ 0 V, 1 MHz | p. 2 |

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

The source has no recommended-operating-conditions table. The operating temperature below is printed in "Maximum ratings".

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature TA | -55 | 150 | °C | p. 2 |
| Working voltage (stand-off VWM, either polarity for the bidirectional part) | — | 5.0 | V | p. 2 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- **Contact-discharge level:** the Features list says IEC 61000-4-2 contact ±8 kV and also "handles 20 kV contact & 25 kV air" (p. 1). Neither is in the ratings table on p. 2.

- **Peak pulse current:** no IPP rating. VC is given only at 1 A (p. 2). PPP = 350 W is the only surge rating (p. 2).

- **Maximum capacitance and capacitance at the working voltage:** not given (p. 2, p. 4).

- **Library "TwoTerminal" pin names:** the library names the pins `A` and `B` with comments "I/O line" and "I/O line / ground reference". The source numbers them 1 and 2 only (p. 1); that is consistent, not a conflict.

- **Ordering code:** the library MPN `GBLC05C-LF-T7` follows the ordering scheme (base + `-LF` + `-T7`, p. 7). The source does not print that full string.

- **Document URL:** none; see the note under Identity.

## 22. Usage notes

GBLC05C is the 5 V, bidirectional member of ProTek's GBLC03–GBLC24C family: one TVS array in a SOD-323 package that protects one power or I/O line (p. 1, p. 2). The "C" suffix means bidirectional (p. 2). It is rated 350 W peak pulse power at 8/20 µs, with 3 pF typical capacitance at 0 V and 9.8 V maximum clamping at 1 A (p. 1, p. 2). Choose it for a single line that idles between about −5 V and +5 V and needs IEC 61000-4-2 protection. For USB 2.0 high-speed pairs a lower-capacitance part may be needed: the source gives only a typical 3 pF and no maximum (p. 2).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Marking code | — | 5C | — | — | GBLC05C | p. 2 |
| IEC 61000-4-2 (Features) | — | — | ±15 air / ±8 contact | kV | "Exceeds Level 4: handles 20 kV contact & 25 kV air" | p. 1 |
| IEC 61000-4-4 EFT | — | — | 40 | A | 5/50 ns | p. 1 |
| ISO 10605 ESD | — | — | ±20 | kV | contact, 330 pF / 2 kΩ | p. 1 |
| Reel quantity | — | 3000 | — | pcs | suffix -T7, 7" reel, 8 mm tape | p. 7 |

**Typical application.**

- Connect one pad to the protected line and the other to ground. The source shows no application circuit; it lists Ethernet 10/100/1000 Base-T, smart phones, handheld wireless and USB interfaces (p. 1).

- No external parts are asked for.

**Pitfalls.**

- Do not order the unidirectional GBLC05: it has the same SOD-323 package and marking "5" instead of "5C" (p. 2), and its clamp is asymmetric (p. 1, p. 5).

- Capacitance is typical only (3 pF at 0 V) and falls with bias (Fig. 3, p. 4). There is no maximum to budget against.

- Leakage rises with junction temperature (Fig. 4, typical, p. 4); the 5 µA limit is at 25 °C only (p. 2).
