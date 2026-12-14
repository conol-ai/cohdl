# SIM-S-IO3-MFF2-2 — Truphone IoT eUICC (eSIM) in MFF2 / DFN-8, 5 × 6 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "esim::ESIM_MFF2",
  "parts": [
    "esim::ESIM_MFF2_TRUPHONE"
  ],
  "identities": [
    {
      "mfr": "Truphone",
      "mpn": "SIM-S-IO3-MFF2-2",
      "lcsc": "C5122390"
    }
  ],
  "source": {
    "title": "Truphone for Things SIM datasheet",
    "revision": "Dated Oct 27, 2020, 5 pages, no document number or revision",
    "url": "https://www.lcsc.com/datasheet/C5122390.pdf",
    "retrieved_from": null,
    "sha256": "3e8a48d3e17191ae87b8f25f60fa195fb43dbfd3bca97f01c5794cce181542b0",
    "pages": 5,
    "evidence": "docs/truphone-sim-s-io3-mff2-2.pdf"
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

Page numbers are 1-based PDF page indices. The printed footer number is one less on pp. 2–5 (PDF p. 5 is printed "4"); p. 1 has none.

**No manufacturer URL.** The URL is LCSC's mirror, from `lib/esim/docs/README.md`. Neither the README nor the PDF gives a Truphone document URL. The document is marked "Confidential" (p. 2).

**Library history: esim ≤0.1.x had the wrong pin map and footprint numbering; fixed in esim 0.2.0 (PR #87).** In 0.1.x the device's pin numbers disagreed with the source on every pad and no orientation of the part fitted the footprint, so the eUICC's I/O never reached the library's `IO` net. 0.2.0 declares the source's pin map and numbers the footprint as the source's top view. This note describes 0.2.0. A board built with esim 0.1.x does not work; see "Library history".

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- The source gives only the package size (5 × 6 × 1.27 mm, p. 2), the pinout (p. 5), and that the package is compatible with the MFF2 package of ETSI 102 671 release 12 (p. 5). It calls the package VFDFPN8 (p. 5) and DFN8 (MFF2) (p. 3).

- It gives no contact size, pitch, row spacing, land pattern, exposed pad or paste data. The 0.2.x library's 0.8 × 0.8 mm pads, 1.3 mm pitch and 3.2 mm column spacing come from elsewhere; esim 0.2.0 carried them over from 0.1.x unchanged and its README says so.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| −40 | °C | Temperature, MFF2 ("Extended Range MFF2") | Min | 19 | p. 3 |
| T=0, T=1 | — | Transmission protocols | Typ | 22 | p. 4 |
| Class C 1.8 V | V | Supply voltage | Min | 19 | p. 3 |
| 4 | — | Logical channels | Typ | 22 | p. 4 |
| 5 / 3 / 1.8 | V | Supply voltage classes | Typ | 18 | p. 3 |
| 5 × 6 × 1.27 | mm | Package dimensions | Typ | 22 | p. 2 |
| Class A 5 V | V | Supply voltage | Max | 19 | p. 3 |
| 8 | — | Clock division factors F/D | Min | 22 | p. 3 |
| 10 | — | Operator profiles | Max | 22 | p. 1 |
| 10 / 25 | years | NVM data retention (min) | Min | 22 | p. 3 |
| 100k / 500k | cycles | NVM endurance (min) | Min | 22 | p. 3 |
| +105 | °C | Temperature, MFF2 ("Extended Range MFF2") | Max | 19 | p. 3 |
| 372 | — | Clock division factors F/D | Max | 22 | p. 3 |
| 380 / 512 | KB | Flash available to customer | Typ | 22 | p. 3 |
| 1280 | KB | Total flash | Typ | 22 | p. 3 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| None given. The source has no absolute maximum ratings. | — | — | pp. 1–5 |

## 8. Pinout and pin description

The "Library pin" column is what `esim::ESIM_MFF2` (esim 0.3.0) declares for each pad number. The "Datasheet name" column is what Figure 1 (VFDFPN8 pinout, top view) and Table 1 assign to that pin number (p. 5).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | GND | GND | Ground | Ground supply | p. 5 |
| 2 | SWIO | SWIO | Input, pull-up | Not used | p. 5 |
| 3 | IO | I/O | Bidirectional | Data; pull-down, then pull-up after card activation | p. 5 |
| 4 | NC4 | NC | — | Not connected internally | p. 5 |
| 5 | NC5 | NC | — | Not connected internally | p. 5 |
| 6 | CLK | CLK | Input, pull-down | External clock | p. 5 |
| 7 | RST | RESET (active low) | Input, pull-down | External reset | p. 5 |
| 8 | VCC | VCC | Power | Power supply | p. 5 |
| 9 | EP | Absent from Figure 1 and Table 1 | — | No electrical function specified | p. 5 |

The citation for 9 describes only the absence of any assignment in this document. The local number and the instruction to isolate this metal belong to the library. See the [assembly references](README.md#geometry-repair-in-030) for the physical feature in the longer packaging edition.

Figure 1 numbers the contacts 1–4 down the left side and 5–8 up the right side, so pin 8 is opposite pin 1 and pin 5 opposite pin 4 (p. 5). `FP_ESIM_MFF2_5x6mm` in 0.3.0 follows that top view: pad 1 at the top left with the pin-1 dot, pads 1–4 down the left column, pads 5–8 up the right column. `SWIO`, `NC4`, `NC5` and the local `EP` are optional pins.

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

The source is a product sheet; it gives no electrical characteristics table with limits.

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Supply voltage classes | — | 5 / 3 / 1.8 | — | V | Class A / B / C, all formats | p. 3 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Temperature, MFF2 ("Extended Range MFF2") | −40 | +105 | °C | p. 3 |
| Supply voltage | Class C 1.8 V | Class A 5 V | V | p. 3 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

Open points between the library (esim 0.2.0) and the source:

- **Land pattern.** Contact size (0.8 × 0.8 mm), pitch (1.3 mm), column spacing (3.2 mm) and the absence of a centre pad are not in the source (pp. 1–5). Which body side (5 mm or 6 mm) the contact columns run along is not in the source either; 0.2.0 runs them along the 6 mm side. The package README documents the separate packaging reference used to replace this land in 0.3.0. This digest covers only the five-page document.

- **Figure 2's part name.** Figure 2 is titled "ST4SIM-200M PCB integration recommendations", an ST part name, not the Truphone SKU (p. 5). Its pin names match Figure 1.

Not stated by the source:

- Any absolute maximum rating, supply current, I/O levels, clock frequency range or ESD rating.

- The values of the capacitor (1) and pull-up (2) in Figure 2 (p. 5).

- A package drawing, land pattern, MSL or reflow profile.

- Which supply classes the MFF2 SKU supports in practice; the class list is given for "all formats" (p. 3).

## 22. Usage notes

The SIM-S-IO3-MFF2-2 is Truphone's IoT SIM in the soldered MFF2 form factor. It is 5 × 6 × 1.27 mm and built on an ST33G1M2 secure element (p. 2). It is an eUICC: remote SIM provisioning per GSMA M2M, a bootstrap profile, and up to 10 operator profiles (p. 1). It works with 2G, 3G, LTE, CDMA, NB-IoT and Cat-M networks (p. 1). It connects to a modem's SIM port over five contacts: VCC, GND, RESET, CLK and I/O (p. 5). It supports supply classes A (5 V), B (3 V) and C (1.8 V) (p. 3). This SKU has no low-power support; that is the SIM-S-IO3-MFF2-2-LP (p. 2).

**Other electrical characteristics.**

The source is a product sheet; it gives no electrical characteristics table with limits.

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Package dimensions | — | 5 × 6 × 1.27 | — | mm | MFF2 | p. 2 |
| Operator profiles | — | — | 10 | — | — | p. 1 |
| Logical channels | — | 4 | — | — | — | p. 4 |
| Clock division factors F/D | 8 | — | 372 | — | 372, 64, 32, 16, 8 supported | p. 3 |
| Total flash | — | 1280 | — | KB | ST33G1M2M | p. 3 |
| Flash available to customer | — | 380 / 512 | — | KB | Standard / extended | p. 3 |
| NVM endurance (min) | 100k / 500k | — | — | cycles | At 25 °C, standard / extended | p. 3 |
| NVM data retention (min) | 10 / 25 | — | — | years | At 25 °C, standard / extended | p. 3 |
| Transmission protocols | — | T=0, T=1 | — | — | — | p. 4 |

**Library history.**

esim ≤0.1.x declared `VCC: 1`, `RST: 2`, `CLK: 3`, `IO: 4`, `GND: 5`, `NC6: 6`, `NC7: 7`, `NC8: 8`, which matched no pad of the source's map. Its `FP_ESIM_MFF2_5x6mm` put pads 1–4 left to right in one row and pads 5–8 left to right in the other, so pad 5 was opposite pad 1, and no rotation or mirror of the source's top view gave that order (p. 5). In the closest placement (part pin 8 on pad 1) VCC, RST, CLK and GND reached the right part pins, but the library's `IO` (pad 4) reached a no-connect pin and the part's I/O sat on pad 7, which 0.1.x called `NC7`. In the other placement the eUICC got no supply and the modem's data line was shorted to its ground. Either way the SIM did not work.

Fixed in esim 0.2.0 (PR #87): the pin map in "Pins", counter-clockwise pad numbering, the land turned a quarter turn (columns along y, courtyard 5.6 × 6.6 mm), `#[doc]` pointing at the PDF, and the supply comment listing class A 5 V. A design on 0.1.x must update to 0.2.0, re-check its `place` rotation for the turned land, and regenerate the board.

**Typical application.**

- Figure 2 ("ST4SIM-200M PCB integration recommendations") wires GND, VCC, RST, CLK and I/O directly to the modem's SIM port, and leaves SWIO and both NC pins unconnected (p. 5).

- It shows a capacitor, marked (1), from VCC to GND at the eUICC, and a resistor, marked (2), from VCC to I/O (p. 5). The footnotes (1) and (2) are not on the page, and no values are given.

- SWIO is "Not used" and has an internal pull-up (p. 5). RESET and CLK have internal pull-downs (p. 5).

- The modem sets the supply class (A 5 V, B 3 V, C 1.8 V, p. 3).

**Pitfalls.**

- Use esim 0.2.0 or later. With esim ≤0.1.x the library pin names do not match the part; see "Library history".

- RESET is active low (overbar in Figure 1 and Table 1, p. 5). Its internal pull-down holds the card in reset if left open.

- The plain SKU has "Low Power Support: No" (p. 2). If the design relies on PSM/eDRX power saving at the SIM, check whether the -LP SKU is needed. The source lists "Power saving features (PSM, eDRX)" among its software features without saying which SKUs have them (p. 1, p. 4).

- The extended range −40 °C to +105 °C is stated for MFF2 (p. 3). The 4FF formats are −25 °C to +85 °C (p. 3).
