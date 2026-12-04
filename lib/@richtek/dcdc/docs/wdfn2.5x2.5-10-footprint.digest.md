# RT6150B-33GQW — fixed 3.3 V, 1 MHz buck-boost converter, WDFN-10L 2.5×2.5

```json
{
  "schema": "pdf-digest/1",
  "class": "dcdc",
  "device": "@richtek/dcdc::RT6150B",
  "parts": [
    "@richtek/dcdc::BUCKBOOST_RT6150B"
  ],
  "identities": [
    {
      "mfr": "Richtek",
      "mpn": "RT6150B-33GQW",
      "lcsc": "C3187669"
    }
  ],
  "source": {
    "title": "Footprints drawing V/W/U/XDFN2.5x2.5-10",
    "revision": "No revision printed; package README: PDF modified 2022-12-28",
    "url": "https://www.richtek.com/assets/podfiles/Footprint-%28V%29%28W%29%28U%29XDFN2.5x2.5-10-R-B.pdf",
    "retrieved_from": null,
    "sha256": "94f3723956f11dd35bacf2ae70226d2726e485cc37a163560ea2dc5688431a10",
    "pages": 1,
    "evidence": "docs/wdfn2.5x2.5-10-footprint.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft; converted to pdf-digest/1 by script on 2026-12-04, not re-read"
  },
  "status": "draft"
}
```

This document is not the main source of any part note. It holds what the notes on `@richtek/dcdc::RT6150B` took from it.

## 0. Page map

Not yet extracted.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended land (p. 1): pitch P = 0.50 mm, overall span A = 3.30 mm, inner gap B = 1.60 mm, pad length C = 0.85 mm, pad width D = 0.30 mm, exposed pad Sx = 2.00 mm (along the pin rows) by Sy = 1.20 mm, pad row length M = 2.30 mm, ±0.05 mm.

- Library `qfn::QFN10N50P250X250_1EP120X200` uses 0.85 × 0.30 mm pads at x = ±1.225 mm, y = 0, ±0.5, ±1.0 mm, and a 1.2 × 2.0 mm exposed pad. That is the p. 1 land rotated 90°, so the pin rows run vertically as on `rt6150a-rt6150b-datasheet.pdf` page 2; the exposed pad's 2.00 mm side runs along the rows as in p. 1.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

No values transcribed.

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

- **Pin 1 on the footprint drawing.** p. 1 shows no pin numbers or pin-1 mark. Pin 1 is located from the pin configuration (`rt6150a-rt6150b-datasheet.pdf` page 2) and the package's pin-1 options (`rt6150a-rt6150b-datasheet.pdf` page 12, `rt6150a-rt6150b-datasheet.pdf` page 13).

## 22. Usage notes

Not yet extracted.
