# SSW-103-22-SM-D-VS — Samtec 2 × 3 vertical SMT socket strip, 2.54 mm pitch

```json
{
  "schema": "pdf-digest/1",
  "class": "connector",
  "device": "connectors::Socket_2x3",
  "parts": [
    "connectors::SOCKET_2X3_254_SMD"
  ],
  "identities": [
    {
      "mfr": "Samtec",
      "mpn": "SSW-103-22-SM-D-VS",
      "lcsc": "C7370854"
    }
  ],
  "source": {
    "title": "Samtec recommended P.C.B. layout for SSW-DVS",
    "revision": "Rev. A, one sheet (PDF created 2000-06-21)",
    "url": "https://suddendocs.samtec.com/prints/ssw-dvs.pdf",
    "retrieved_from": null,
    "sha256": "a8e837ed7fac38b784c95c2bcada75ed5d751a339400c7c85f204d258769d58c",
    "pages": 1,
    "evidence": "docs/samtec-ssw-double-row-smt-footprint.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

This document is not the main source of any part note. It holds what the notes on `connectors::Socket_2x3` took from it.

## 0. Page map

Not yet extracted.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended layout (p. 1):
  - lands 1.27 mm (.050) wide, on a 2.54 mm (.100) column pitch;
  - outer columns (positions − 1) × 2.54 = 5.08 mm apart;
  - rows 8.64 mm (.340) overall, with a 1.78 mm (.070) gap between the rows' inner edges;
  - so each land is (8.64 − 1.78) / 2 = 3.43 mm long, and the row centres are ±2.605 mm from the centreline.

- **Library land check.** `FP_Socket_2x3_254_SMD` uses 1.27 × 3.43 mm lands at x = −2.54, 0, +2.54 and y = ±2.605. This matches p. 1 exactly. The 7.87 mm tail span (`samtec-ssw-1xx-22-surface-mount-drawing.pdf` page 1) ends 0.385 mm inside the 8.64 mm land envelope on each side.

- The layout print `fp` itself does not number the lands (p. 1). Pin numbering comes only from `asm` Fig. 1.

- Courtyard 8.7 × 9.2 mm. It contains the 8.13 × 4.95 mm body and the 8.64 mm land span (`samtec-ssw-1xx-22-surface-mount-drawing.pdf` page 1; p. 1).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| 2.54 | mm | Column pitch | Typ | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

Not yet extracted.

## 8. Pinout and pin description

Not yet extracted.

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

Not yet extracted.

## 20. Thermal

Not yet extracted.

## 21. Gaps

Not yet extracted.

## 22. Usage notes

Its six SMT tails solder to six 1.27 mm wide lands in two rows (p. 1). The insulator is LCP, UL 94 V-0, black, and the terminals are phosphor bronze (`samtec-ssw-1xx-22-surface-mount-drawing.pdf` page 1). **Neither print gives a current or voltage rating.** The library binds it as a generic 2 × 3 female header with odd/even numbering; the source confirms that numbering.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Column pitch | — | 2.54 | — | mm | .100 in | p. 1 |

**Pitfalls.**

- The 2.54 mm in the footprint print is the column pitch, not the land length; the land is 3.43 mm long (p. 1). The library comment records an earlier misreading of this.
