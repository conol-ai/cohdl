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
    "title": "Samtec SSW-1XX-22-XXX-X-VS-XX-X-X-XX, .100 [2.54] surface mount assembly (marketing print)",
    "revision": "Revision BC, 4 sheets",
    "url": "https://suddendocs.samtec.com/prints/ssw-1xx-22-xxx-x-vs-xx-x-x-xx-mkt.pdf",
    "retrieved_from": null,
    "sha256": "b058e14102bd07ea190bdc2904126003354b68f092e492c4fe77b4545dc83061",
    "pages": 4,
    "evidence": "docs/samtec-ssw-1xx-22-surface-mount-drawing.pdf"
  },
  "extracted": {
    "date": "2026-11-07",
    "extractor": "Claude, as a part-note/1 draft, converted to pdf-digest/1 on 2026-12-04. Codex re-read the height chain on sheet 1 on 2026-12-13."
  },
  "status": "draft"
}
```

## 0. Page map

Not yet extracted.

Page numbers are PDF pages, which equal the drawing sheet numbers (`asm` sheet 1 of 4 is PDF page 1). The footprint drawing `fp` has no text layer; the agent read it from a rendered image. The URLs are the ones in `lib/connectors/docs/README.md` and were not fetched again.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- **Library land check.** `FP_Socket_2x3_254_SMD` uses 1.27 × 3.43 mm lands at x = −2.54, 0, +2.54 and y = ±2.605. This matches `samtec-ssw-double-row-smt-footprint.pdf` page 1 exactly. The 7.87 mm tail span (p. 1) ends 0.385 mm inside the 8.64 mm land envelope on each side.

- **Numbering and view, checked on p. 1, Fig. 1, "-D: DOUBLE ROW" top view.** The view looks into the contact openings. 01 is at the lower right and 02 directly above it; 03 is left of 01 and 04 left of 02. Odd positions are in one row and even in the other, and numbers increase right to left. `FP_Socket_2x3_254_SMD` has pad 1 at (−2.54, −2.605), with 3 and 5 along +x in the same row and 2/4/6 opposite. That is the Fig. 1 top view rotated 180° in CoHDL's +y-down top-view frame, with no reflection. The library comment says the same.

- Courtyard 8.7 × 9.2 mm. It contains the 8.13 × 4.95 mm body and the 8.64 mm land span (p. 1; `samtec-ssw-double-row-smt-footprint.pdf` page 1).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| 0.10 | mm | Coplanarity | Max | 22 | p. 1 |
| 0.79 × 0.41 | mm | Tail section | Typ | 22 | p. 1 |
| 1.27 | mm | Insulator standoff, double row | Typ | 22 | p. 1 |
| 1.5 | lbf | Minimum contact push-out force | Min | 22 | p. 1 |
| 4.95 | mm | Body width, double row | Typ | 22 | p. 1 |
| 7.87 | mm | Tail span across both rows | Typ | 22 | p. 1 |
| 8.13 | mm | Body length | Typ | 22 | p. 1 |
| 8.51 | mm | Insulator height, double row | Typ | 22 | p. 1 |
| 9.78 | mm | Height above PCB, double row | Typ | 22 | p. 1 |
| 30 | µ" Au | Contact plating (-SM) | Min | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None stated on either print | — | — | p. 1 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | 01 | Passive | Odd row, end position | p. 1 |
| 2 | P2 | 02 | Passive | Even row, opposite 01 | p. 1 |
| 3 | P3 | 03 | Passive | Odd row, next to 01 | p. 1 |
| 4 | P4 | 04 | Passive | Even row, opposite 03 | p. 1 |
| 5 | P5 | 05 | Passive | Odd row, far end | p. 1 |
| 6 | P6 | 06 | Passive | Even row, opposite 05 | p. 1 |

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
| None stated on either print | — | — | — | p. 1 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

- Current rating, voltage rating, operating temperature, mating cycles and mating-post size. Neither print gives them.

- Solder-paste and mask openings, and a reflow profile.

- A pin-1 marking on the body. Note 11 ties the "polarized corner" to the PPP-12 pick-and-place pad, which this MPN does not have (p. 1).

- Whether `fp` Rev. A (2000) is still Samtec's current recommended layout for the Rev BC assembly. The prints do not cross-reference each other.

## 22. Usage notes

SSW-103-22-SM-D-VS is a Samtec SSW socket strip in the 0.100 in (2.54 mm) family (p. 1). Its part number decodes as:

- `103`: 3 positions per row;

- `-22`: lead style;

- `-SM`: selective plating, 30 µ" Au over 50 µ" Ni on the contacts, matte tin on the tails;

- `-D`: double row;

- `-VS`: vertical surface mount.

Its six SMT tails solder to six 1.27 mm wide lands in two rows (`samtec-ssw-double-row-smt-footprint.pdf` page 1). The insulator is LCP, UL 94 V-0, black, and the terminals are phosphor bronze (p. 1). **Neither print gives a current or voltage rating.** The library binds it as a generic 2 × 3 female header with odd/even numbering; the source confirms that numbering.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Body length | — | 8.13 | — | mm | (positions × .10) + .02 in = .32 in for 3 positions; the print's own mm rounding (× 2.5 + 0.5) gives 8.0 | p. 1 |
| Body width, double row | — | 4.95 | — | mm | REF | p. 1 |
| Insulator height, double row | — | 8.51 | — | mm | .335 in REF to bottom of insulator | p. 1 |
| Insulator standoff, double row | — | 1.27 | — | mm | .05 in at bend radius, note 9 | p. 1 |
| Height above PCB, double row | — | 9.78 | — | mm | Derived from .335 + .05 in, uses a REF dimension | p. 1 |
| Tail span across both rows | — | 7.87 | — | mm | .31 in, after shearing (note 7) | p. 1 |
| Tail section | — | 0.79 × 0.41 | — | mm | REF, TYP | p. 1 |
| Coplanarity | — | — | 0.10 | mm | .004 in, control-plan critical | p. 1 |
| Minimum contact push-out force | 1.5 | — | — | lbf | Note 10 | p. 1 |
| Contact plating (-SM) | 30 | — | — | µ" Au | Over 50 µ" Ni min, on the contact; matte tin tail | p. 1 |

**Typical application.**

- A board-to-board or module socket. The board assigns the six contacts. The prints name no mating header.

- `-SM` plating keeps gold on the contact area and tin on the tails for reflow (p. 1).

**Pitfalls.**

- The numbering is odd/even across the rows (01/02 opposite each other), not row-major like the Molex Micro-Fit headers in this package (p. 1).

- Pick-and-place pads (-P) and polarization (-K, -N) are options that this MPN does not include (p. 1). Plan for a vacuum nozzle that fits the bare socket, or a manual place.
