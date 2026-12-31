# Molex sales drawing SD-43045-005, Micro-Fit (3.0) dual row vertical thru-hole header assembly, 02-24 circuits (Rev G1, EC UCP2016-4586, approved 2016-08-23 (PDF created 2021-06-23))

```json
{
  "schema": "pdf-digest/1",
  "class": "connector",
  "devices": [
    {
      "device": "connectors::MicroFit3_2Pin",
      "parts": [
        "connectors::MOLEX_43045_0212"
      ],
      "identities": [
        {
          "mfr": "Molex",
          "mpn": "43045-0212",
          "lcsc": null
        }
      ]
    },
    {
      "device": "connectors::MicroFit3_2x2",
      "parts": [
        "connectors::MOLEX_43045_0412"
      ],
      "identities": [
        {
          "mfr": "Molex",
          "mpn": "43045-0412",
          "lcsc": null
        }
      ]
    },
    {
      "device": "connectors::MicroFit3_2x3",
      "parts": [
        "connectors::MOLEX_43045_0612"
      ],
      "identities": [
        {
          "mfr": "Molex",
          "mpn": "43045-0612",
          "lcsc": null
        }
      ]
    }
  ],
  "source": {
    "title": "Molex sales drawing SD-43045-005, Micro-Fit (3.0) dual row vertical thru-hole header assembly, 02-24 circuits",
    "revision": "Rev G1, EC UCP2016-4586, approved 2016-08-23 (PDF created 2021-06-23)",
    "url": "https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450612_sd.pdf",
    "retrieved_from": null,
    "sha256": "549ffa2364c390fcb90f9df06ff1a8a4aac621818f54e6d2f86de5a91d6febba",
    "pages": 2,
    "evidence": "docs/molex-43045-0612-sales-drawing.pdf"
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

### connectors::MicroFit3_2Pin

The PDF has two pages, and page 2 renders pixel-for-pixel the same as page 1. Every citation below is PDF page 1. The drawing is a vector image with no text layer, so the agent read it from 300 dpi renders. The URL is the one in `lib/connectors/docs/README.md`. It is the drawing filed under 43045-0612, but its circuit table covers 02 to 24 circuits. No LCSC part number is mapped for this MPN.

### connectors::MicroFit3_2x2

The PDF has two pages, and page 2 renders pixel-for-pixel the same as page 1. Every citation below is PDF page 1. The drawing is a vector image with no text layer, so the agent read it from 300 dpi renders. The URL is the one in `lib/connectors/docs/README.md`. It is the drawing filed under 43045-0612, but its circuit table covers 02 to 24 circuits. No LCSC part number is mapped for this MPN.

### connectors::MicroFit3_2x3

The PDF has two pages, and page 2 renders pixel-for-pixel the same as page 1. Every citation below is PDF page 1. The drawing is a vector image with no text layer, so the agent read it from 300 dpi renders. The URL is the one in `lib/connectors/docs/README.md`. It is the drawing filed under 43045-0612, but its circuit table covers 02 to 24 circuits. No LCSC part number is mapped for this MPN.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

### connectors::MicroFit3_2Pin

- The PCB layout is the component-side view (p. 1, "PCB LAYOUT: COMPONENT SIDE"). Holes are Ø1.02 ± 0.05 mm, the same for contact and peg holes (TYP). Rows are 3.00 ± 0.10 mm apart. The peg holes sit 0.94 ± 0.05 mm beyond the row that holds the last circuit, C = 6.00 mm apart and centred on the contact column (p. 1).

- In that view, circuit 1 is in the lower row and the last circuit in the upper row, which is the row next to the pegs (p. 1).

- **Library check, done by the agent.** `FP_Molex_43045_0212` has pad 1 at (0, 0), pad 2 at (0, 3) and NPTH Ø1.02 at (±3, 3.94), in CoHDL's +y-down top-view frame. Rotating the component-side layout 180° gives exactly this: circuit 2 and the pegs at +y, pegs ±C/2 = ±3.00 mm, 3.00 + 0.94 = 3.94 mm. No reflection is involved (p. 1, PCB layout figure).

- The library's 1.50 mm copper ring is not on the drawing. The drawing gives only hole sizes (p. 1).

- Molex may ship the part with only one of the two polarization pegs (p. 1, note by the 3-D view). Drill both holes.

### connectors::MicroFit3_2x2

- The PCB layout is the component-side view (p. 1, "PCB LAYOUT: COMPONENT SIDE"). Holes are Ø1.02 ± 0.05 mm, the same for contact and peg holes (TYP). Rows are 3.00 ± 0.10 mm apart. The peg holes sit 0.94 ± 0.05 mm beyond the row that holds the last circuit, C = 9.00 mm apart and centred on the contact columns (p. 1).

- In that view, circuit 1 is at the lower right and circuit 2 to its left in the same row. The last circuit is at the upper left, in the row next to the pegs. Each row is numbered right to left, so circuit n + N/2 sits directly above circuit n (p. 1, PCB layout; the top view on the same page agrees).

- **Library check, done by the agent.** `FP_Molex_43045_0412` has pads 1 (0, 0), 2 (3, 0), 3 (0, 3) and 4 (3, 3), and NPTH Ø1.02 at (−3, 3.94) and (6, 3.94), in CoHDL's +y-down top-view frame. Rotating the component-side layout 180° gives exactly this. The pegs come out at the column centre ±C/2 = 1.5 ± 4.5 mm, and 3.00 + 0.94 = 3.94 mm. No reflection is involved (p. 1, PCB layout figure).

- The library's 1.50 mm copper ring is not on the drawing. The drawing gives only hole sizes (p. 1).

- Molex may ship the part with only one of the two polarization pegs (p. 1, note by the 3-D view). Drill both holes.

### connectors::MicroFit3_2x3

- The PCB layout is the component-side view (p. 1, "PCB LAYOUT: COMPONENT SIDE"). Holes are Ø1.02 ± 0.05 mm, the same for contact and peg holes (TYP). Rows are 3.00 ± 0.10 mm apart. The peg holes sit 0.94 ± 0.05 mm beyond the row that holds the last circuit, C = 12.00 mm apart and centred on the contact columns (p. 1).

- In that view, circuit 1 is at the lower right and circuit 2 to its left in the same row. The last circuit is at the upper left, in the row next to the pegs. Each row is numbered right to left, so circuit n + N/2 sits directly above circuit n (p. 1, PCB layout). The top view on the same page is drawn for 6 circuits and labels the same three positions.

- **Library check, done by the agent.** `FP_Molex_43045_0612` has pads 1–3 at x = 0, 3, 6 (y = 0) and pads 4–6 at x = 0, 3, 6 (y = 3), with NPTH Ø1.02 at (−3, 3.94) and (9, 3.94), in CoHDL's +y-down top-view frame. Rotating the component-side layout 180° gives exactly this. The pegs come out at the column centre ±C/2 = 3 ± 6 mm, and 3.00 + 0.94 = 3.94 mm. No reflection is involved (p. 1, PCB layout figure).

- The library's 1.50 mm copper ring is not on the drawing. The drawing gives only hole sizes (p. 1).

- Molex may ship the part with only one of the two polarization pegs (p. 1, note by the 3-D view). Drill both holes.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| 0.64 | mm | Tail section | Typ | 22 | p. 1 |
| 0.64 | mm | Tail section | Typ | 22 | p. 1 |
| 0.64 | mm | Tail section | Typ | 22 | p. 1 |
| 1.52 | µm | Finish A plating | Min | 22 | p. 1 |
| 1.52 | µm | Finish A plating | Min | 22 | p. 1 |
| 1.52 | µm | Finish A plating | Min | 22 | p. 1 |
| 1.57 | mm | Recommended PCB thickness | Typ | 22 | p. 1 |
| 1.57 | mm | Recommended PCB thickness | Typ | 22 | p. 1 |
| 1.57 | mm | Recommended PCB thickness | Typ | 22 | p. 1 |
| 3.00 | mm | Circuit pitch (row to row and column to column) | Typ | 22 | p. 1 |
| 3.00 | mm | Circuit pitch (row to row and column to column) | Typ | 22 | p. 1 |
| 3.00 | mm | Circuit pitch (row to row) | Typ | 22 | p. 1 |
| 3.00 | mm | Dimension B (04 circuits) | Typ | 22 | p. 1 |
| 3.18 | mm | Tail length below seating plane | Typ | 22 | p. 1 |
| 3.18 | mm | Tail length below seating plane | Typ | 22 | p. 1 |
| 3.18 | mm | Tail length below seating plane | Typ | 22 | p. 1 |
| 6.00 | mm | Dimension B (06 circuits) | Typ | 22 | p. 1 |
| 6.00 | mm | Dimension C (02 circuits) | Typ | 22 | p. 1 |
| 6.65 | mm | Dimension A (02 circuits) | Typ | 22 | p. 1 |
| 7.37 | mm | Housing depth | Typ | 22 | p. 1 |
| 7.37 | mm | Housing depth | Typ | 22 | p. 1 |
| 7.37 | mm | Housing depth | Typ | 22 | p. 1 |
| 9.00 | mm | Dimension C (04 circuits) | Typ | 22 | p. 1 |
| 9.65 | mm | Dimension A (04 circuits) | Typ | 22 | p. 1 |
| 9.91 | mm | Housing height above PCB | Typ | 22 | p. 1 |
| 9.91 | mm | Housing height above PCB | Typ | 22 | p. 1 |
| 9.91 | mm | Housing height above PCB | Typ | 22 | p. 1 |
| 12.00 | mm | Dimension C (06 circuits) | Typ | 22 | p. 1 |
| 12.65 | mm | Dimension A (06 circuits) | Typ | 22 | p. 1 |
| NA | — | Dimension B (02 circuits) | Typ | 22 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

### connectors::MicroFit3_2Pin

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None stated; the drawing defers electrical ratings to PS-43045 (note 3), which is not in the repository | — | — | p. 1 |

### connectors::MicroFit3_2x2

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None stated; the drawing defers electrical ratings to PS-43045 (note 3), which is not in the repository | — | — | p. 1 |

### connectors::MicroFit3_2x3

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None stated; the drawing defers electrical ratings to PS-43045 (note 3), which is not in the repository | — | — | p. 1 |

## 8. Pinout and pin description

### connectors::MicroFit3_2Pin

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | CIRCUIT 1 | Passive | Contact; the board assigns the signal | p. 1 |
| 2 | P2 | CIRCUIT 2 (LAST CIRCUIT) | Passive | Contact; the board assigns the signal | p. 1 |

### connectors::MicroFit3_2x2

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | CIRCUIT 1 | Passive | Contact, row away from the pegs; the board assigns the signal | p. 1 |
| 2 | P2 | CIRCUIT 2 | Passive | Contact, row away from the pegs | p. 1 |
| 3 | P3 | circuit 3 | Passive | Contact, peg-side row, next to circuit 1 | p. 1 |
| 4 | P4 | circuit 4 (LAST CIRCUIT) | Passive | Contact, peg-side row, next to circuit 2 | p. 1 |

Molex labels only CIRCUIT 1, CIRCUIT 2 and LAST CIRCUIT. Circuits 3 and 4 are placed by the agent from that pattern: the far row runs the same way as the near row, so the last circuit is next to circuit 2 (p. 1, PCB layout and top view).

### connectors::MicroFit3_2x3

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | P1 | CIRCUIT 1 | Passive | Contact, row away from the pegs; the board assigns the signal | p. 1 |
| 2 | P2 | CIRCUIT 2 | Passive | Contact, row away from the pegs | p. 1 |
| 3 | P3 | circuit 3 | Passive | Contact, row away from the pegs | p. 1 |
| 4 | P4 | circuit 4 | Passive | Contact, peg-side row, next to circuit 1 | p. 1 |
| 5 | P5 | circuit 5 | Passive | Contact, peg-side row, next to circuit 2 | p. 1 |
| 6 | P6 | circuit 6 (LAST CIRCUIT) | Passive | Contact, peg-side row, next to circuit 3 | p. 1 |

Molex labels only CIRCUIT 1, CIRCUIT 2 and LAST CIRCUIT. Circuits 3 to 5 are placed by the agent from that pattern: the far row runs the same way as the near row, so the last circuit is next to circuit 3 (p. 1, PCB layout and the 6-circuit top view).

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

### connectors::MicroFit3_2Pin

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| None stated on the sales drawing; see PS-43045 (not in the repository) | — | — | — | p. 1 |

### connectors::MicroFit3_2x2

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| None stated on the sales drawing; see PS-43045 (not in the repository) | — | — | — | p. 1 |

### connectors::MicroFit3_2x3

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| None stated on the sales drawing; see PS-43045 (not in the repository) | — | — | — | p. 1 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

### connectors::MicroFit3_2Pin

- Current rating, voltage rating, temperature range, mating cycles and derating. All of these are in PS-43045, which is not vendored. The figures in `lib/connectors/docs/README.md` ("8.5 A", "600 V", "−40 to +105 °C", "30 cycles") are not backed by a pinned source.

- Copper annulus. The library uses 1.50 mm; the drawing gives none.

- Whether the peg holes should be plated. The library uses NPTH; the drawing does not say.

- How the housing outline sits relative to the holes in plan view. The agent could not dimension it from the drawing, so the library courtyard's y extent (−2.97 to +6.81 mm) was not checked.

- Revision date. `lib/connectors/docs/README.md` gives "Rev G1, 2021-01-11", but that date does not appear on the drawing. The title block shows G1 with EC UCP2016-4586 dated 2015/12/10 and approval on 2016/08/23 (p. 1).

### connectors::MicroFit3_2x2

- Current rating, voltage rating, temperature range, mating cycles and derating. All of these are in PS-43045, which is not vendored. The figures in `lib/connectors/docs/README.md` ("8.5 A", "600 V", "−40 to +105 °C", "30 cycles") are not backed by a pinned source.

- Copper annulus. The library uses 1.50 mm; the drawing gives none.

- Whether the peg holes should be plated. The library uses NPTH; the drawing does not say.

- How the housing outline sits relative to the holes in plan view. The agent could not dimension it from the drawing, so the library courtyard's y extent (−2.97 to +6.81 mm) was not checked.

- Revision date. `lib/connectors/docs/README.md` gives "Rev G1, 2021-01-11", but that date does not appear on the drawing. The title block shows G1 with EC UCP2016-4586 dated 2015/12/10 and approval on 2016/08/23 (p. 1).

### connectors::MicroFit3_2x3

- Current rating, voltage rating, temperature range, mating cycles and derating. All of these are in PS-43045, which is not vendored. The figures in `lib/connectors/docs/README.md` ("8.5 A", "600 V", "−40 to +105 °C", "30 cycles") are not backed by a pinned source.

- Copper annulus. The library uses 1.50 mm; the drawing gives none.

- Whether the peg holes should be plated. The library uses NPTH; the drawing does not say.

- How the housing outline sits relative to the holes in plan view. The agent could not dimension it from the drawing, so the library courtyard's y extent (−2.97 to +6.81 mm) was not checked.

- Revision date. `lib/connectors/docs/README.md` gives "Rev G1, 2021-01-11", but that date does not appear on the drawing. The title block shows G1 with EC UCP2016-4586 dated 2015/12/10 and approval on 2016/08/23 (p. 1).

## 22. Usage notes

### connectors::MicroFit3_2Pin

43045-0212 is the 2-circuit, finish-A (reflowed matte tin) part of Molex's Micro-Fit (3.0) vertical through-hole header family (p. 1, finish table). The housing is glass-filled LCP, UL94V-0, black, with brass terminals (p. 1, note 1). It mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). The two circuits sit in one column on 3.00 mm, with two PCB polarization pegs (p. 1). **The sales drawing gives no current or voltage rating.** It refers to product specification PS-43045 (p. 1, note 3), which is not in the repository.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Circuit pitch (row to row) | — | 3.00 | — | mm | ±0.10, PCB layout | p. 1 |
| Dimension A (02 circuits) | — | 6.65 | — | mm | Housing width, top view | p. 1 |
| Dimension B (02 circuits) | — | NA | — | — | Single column | p. 1 |
| Dimension C (02 circuits) | — | 6.00 | — | mm | ±0.10, peg-hole span | p. 1 |
| Housing height above PCB | — | 9.91 | — | mm | Side view, .390 in | p. 1 |
| Housing depth | — | 7.37 | — | mm | Side view, .290 in; latch adds 1.40 mm | p. 1 |
| Tail section | — | 0.64 | — | mm | Square, .025 in, TYP | p. 1 |
| Tail length below seating plane | — | 3.18 | — | mm | .125 in, TYP | p. 1 |
| Recommended PCB thickness | — | 1.57 | — | mm | .062 in | p. 1 |
| Finish A plating | 1.52 | — | — | µm | Reflowed matte tin over 1.27 µm min nickel | p. 1, note 2 |

**Typical application.**

- Mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). The drawing names no specific receptacle or crimp terminal. The mating BOM in `lib/connectors/docs/README.md` comes from outside this source.

**Pitfalls.**

- The pegs mark the last-circuit side. A board that swaps pad 1 and pad 2 relative to the peg holes accepts the header only if it is turned round, and that swaps the circuits.

- Do not take a current rating from catalogues or memory into a design that cites this note. The pinned source has none (p. 1, note 3).

### connectors::MicroFit3_2x2

43045-0412 is the 4-circuit, finish-A (reflowed matte tin) part of Molex's Micro-Fit (3.0) vertical through-hole header family (p. 1, finish table). The housing is glass-filled LCP, UL94V-0, black, with brass terminals (p. 1, note 1). It mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). Its 4 circuits sit in two rows of 2 on a 3.00 mm grid, with two PCB polarization pegs (p. 1). **The sales drawing gives no current or voltage rating.** It refers to product specification PS-43045 (p. 1, note 3), which is not in the repository.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Circuit pitch (row to row and column to column) | — | 3.00 | — | mm | ±0.10, non-accumulating, PCB layout | p. 1 |
| Dimension A (04 circuits) | — | 9.65 | — | mm | Housing width, top view | p. 1 |
| Dimension B (04 circuits) | — | 3.00 | — | mm | ±0.10, span of the contact columns | p. 1 |
| Dimension C (04 circuits) | — | 9.00 | — | mm | ±0.10, peg-hole span | p. 1 |
| Housing height above PCB | — | 9.91 | — | mm | Side view, .390 in | p. 1 |
| Housing depth | — | 7.37 | — | mm | Side view, .290 in; latch adds 1.40 mm | p. 1 |
| Tail section | — | 0.64 | — | mm | Square, .025 in, TYP | p. 1 |
| Tail length below seating plane | — | 3.18 | — | mm | .125 in, TYP | p. 1 |
| Recommended PCB thickness | — | 1.57 | — | mm | .062 in | p. 1 |
| Finish A plating | 1.52 | — | — | µm | Reflowed matte tin over 1.27 µm min nickel | p. 1, note 2 |

**Typical application.**

- Mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). The drawing names no specific receptacle or crimp terminal. The mating BOM in `lib/connectors/docs/README.md` comes from outside this source.

**Pitfalls.**

- Molex numbers row-major, two rows of N/2 (1, 2 / 3, 4), not odd/even across the rows like a generic 2 × N header (p. 1). Do not substitute a generic 2 × 2 symbol or land.

- Do not take a current rating from catalogues or memory into a design that cites this note. The pinned source has none (p. 1, note 3).

### connectors::MicroFit3_2x3

43045-0612 is the 6-circuit, finish-A (reflowed matte tin) part of Molex's Micro-Fit (3.0) vertical through-hole header family (p. 1, finish table). The housing is glass-filled LCP, UL94V-0, black, with brass terminals (p. 1, note 1). It mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). Its 6 circuits sit in two rows of 3 on a 3.00 mm grid, with two PCB polarization pegs (p. 1). **The sales drawing gives no current or voltage rating.** It refers to product specification PS-43045 (p. 1, note 3), which is not in the repository.

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Circuit pitch (row to row and column to column) | — | 3.00 | — | mm | ±0.10, non-accumulating, PCB layout | p. 1 |
| Dimension A (06 circuits) | — | 12.65 | — | mm | Housing width, top view | p. 1 |
| Dimension B (06 circuits) | — | 6.00 | — | mm | ±0.10, span of the contact columns | p. 1 |
| Dimension C (06 circuits) | — | 12.00 | — | mm | ±0.10, peg-hole span | p. 1 |
| Housing height above PCB | — | 9.91 | — | mm | Side view, .390 in | p. 1 |
| Housing depth | — | 7.37 | — | mm | Side view, .290 in; latch adds 1.40 mm | p. 1 |
| Tail section | — | 0.64 | — | mm | Square, .025 in, TYP | p. 1 |
| Tail length below seating plane | — | 3.18 | — | mm | .125 in, TYP | p. 1 |
| Recommended PCB thickness | — | 1.57 | — | mm | .062 in | p. 1 |
| Finish A plating | 1.52 | — | — | µm | Reflowed matte tin over 1.27 µm min nickel | p. 1, note 2 |

**Typical application.**

- Mates with Micro-Fit (3.0) receptacle series 43025 (p. 1, note 5). The drawing names no specific receptacle or crimp terminal. The mating BOM in `lib/connectors/docs/README.md` comes from outside this source.

**Pitfalls.**

- Molex numbers row-major, two rows of N/2 (1, 2, 3 / 4, 5, 6), not odd/even across the rows like a generic 2 × N header (p. 1). Do not substitute a generic 2 × 3 symbol or land.

- Do not take a current rating from catalogues or memory into a design that cites this note. The pinned source has none (p. 1, note 3).
