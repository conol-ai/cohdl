# SN74AHCT1G125DBVR — single bus buffer, 3-state output, active-low OE, TTL inputs, SOT-23-5

```json
{
  "schema": "pdf-digest/1",
  "class": "other",
  "device": "logic::SN74AHCT1G125",
  "parts": [
    "logic::BUFFER_SN74AHCT1G125"
  ],
  "identities": [
    {
      "mfr": "Texas Instruments",
      "mpn": "SN74AHCT1G125DBVR",
      "lcsc": "C7484"
    }
  ],
  "source": {
    "title": "SN74AHCT1G125 Single Bus Buffer Gate With 3-State Output",
    "revision": "SCLS378P, revised March 2024; package option addendum dated 8-Nov-2025; DBV0005A drawing 4214839/K 08/2024",
    "url": "https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf",
    "retrieved_from": null,
    "sha256": "dbaf49b3af33690fc7f7356afe387e7815a56b8bb73fe1e88bf794f4fb8e0d2f",
    "pages": 26,
    "evidence": "docs/sn74ahct1g125.pdf"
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

Page numbers are 1-based PDF page indices. They equal TI's printed page numbers on pp. 1–12. The addendum and mechanical pages (pp. 13–26) are unnumbered.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- DBV land (p. 24, drawing 4214839/K): five 1.1 mm × 0.6 mm pads, 0.95 mm pitch, 1.9 mm between pads 4 and 5, and 2.6 mm between row centres. Non-solder-mask-defined pads are preferred, with 0.07 mm max mask clearance. `SOT5P95X300X145N` matches these values.

- DBV body (p. 23): 2.75–3.05 mm long, 1.45–1.75 mm wide, 2.6–3.0 mm across the leads, 1.45 mm max height.

- Note 5 on p. 23: the small body feature it marks (a "support pin") may differ or may not be present. The land pattern has no pad for it (p. 24).

- The source states no thermal-pad or copper requirement. RθJA is 278 °C/W (p. 5).

## 3. Supply current, run/active mode

The 1 ns minimum propagation delays are specified in the -40 °C to 85 °C and -40 °C to 125 °C columns only (p. 6).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Supply current ICC | — | — | 10 | µA | VI = VCC or GND, IO = 0, VCC = 5.5 V, -40 °C to 125 °C (1 µA at 25 °C) | p. 5 |

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -65 to 150 | °C | Storage temperature | Limit | 7 | p. 4 |
| -40 | °C | Operating free-air temperature TA | Min | 19 | p. 4 |
| -20 | mA | Input clamp current IIK (VI < 0) | Limit | 7 | p. 4 |
| -8 | mA | High-level output current IOH | Max | 19 | p. 4 |
| -0.5 to 7 | V | Input voltage VI | Limit | 7 | p. 4 |
| -0.5 to 7 | V | Supply voltage VCC | Limit | 7 | p. 4 |
| -0.5 to VCC + 0.5 | V | Output voltage VO | Limit | 7 | p. 4 |
| 0 | V | Input voltage VI | Min | 19 | p. 4 |
| 0 | V | Output voltage VO | Min | 19 | p. 4 |
| 0.1 | V | VOL | Max | 22 | p. 5 |
| 0.36 | V | VOL | Max | 22 | p. 5 |
| 0.44 | V | VOL | Max | 22 | p. 5 |
| 0.8 | V | Low-level input voltage VIL | Max | 19 | p. 4 |
| 1 | ns | tPHZ, tPLZ (OE to Y) | Min | 22 | p. 6 |
| 1 | ns | tPHZ, tPLZ (OE to Y) | Min | 22 | p. 6 |
| 1 | ns | tPLH, tPHL (A to Y) | Min | 22 | p. 6 |
| 1 | ns | tPLH, tPHL (A to Y) | Min | 22 | p. 6 |
| 1 | ns | tPZH, tPZL (OE to Y) | Min | 22 | p. 6 |
| 1 | ns | tPZH, tPZL (OE to Y) | Min | 22 | p. 6 |
| ±1 | µA | Input leakage II | Max | 22 | p. 5 |
| 1.5 | mA | Supply-current change ΔICC per TTL-level input | Max | 22 | p. 5 |
| 2 | V | High-level input voltage VIH | Min | 19 | p. 4 |
| ±2.5 | µA | Off-state output current IOZ | Max | 13 | p. 5 |
| 3.6 | ns | tPZH, tPZL (OE to Y) | Typ | 22 | p. 6 |
| 3.8 | V | VOH | Min | 22 | p. 5 |
| 3.8 | ns | tPLH, tPHL (A to Y) | Typ | 22 | p. 6 |
| 3.94 | V | VOH | Min | 22 | p. 5 |
| 4 | pF | Input capacitance Ci | Typ | 17 | p. 5 |
| 4.4 | V | VOH | Min | 22 | p. 5 |
| 4.5 | V | Supply voltage VCC | Min | 19 | p. 4 |
| 4.5 | V | VOH | Typ | 22 | p. 5 |
| 4.6 | ns | tPHZ, tPLZ (OE to Y) | Typ | 22 | p. 6 |
| 5.1 | ns | tPZH, tPZL (OE to Y) | Typ | 22 | p. 6 |
| 5.3 | ns | tPLH, tPHL (A to Y) | Typ | 22 | p. 6 |
| 5.5 | V | Input voltage VI | Max | 19 | p. 4 |
| 5.5 | V | Supply voltage VCC | Max | 19 | p. 4 |
| 6.1 | ns | tPHZ, tPLZ (OE to Y) | Typ | 22 | p. 6 |
| 6.5 | ns | tPZH, tPZL (OE to Y) | Max | 22 | p. 6 |
| 7 | ns | tPLH, tPHL (A to Y) | Max | 22 | p. 6 |
| 8 | mA | Low-level output current IOL | Max | 19 | p. 4 |
| 8.5 | ns | tPHZ, tPLZ (OE to Y) | Max | 22 | p. 6 |
| 9 | ns | tPZH, tPZL (OE to Y) | Max | 22 | p. 6 |
| 9.5 | ns | tPLH, tPHL (A to Y) | Max | 22 | p. 6 |
| 10 | µA | Supply current ICC | Max | 3 | p. 5 |
| 10 | pF | Input capacitance Ci | Max | 17 | p. 5 |
| 10 | pF | Output capacitance Co | Typ | 17 | p. 5 |
| 11 | ns | tPHZ, tPLZ (OE to Y) | Max | 22 | p. 6 |
| 14 | pF | Power dissipation capacitance Cpd | Typ | 20 | p. 6 |
| 20 | ns/V | Input transition rise or fall rate Δt/Δv | Max | 19 | p. 4 |
| ±20 | mA | Output clamp current IOK (VO < 0 or VO > VCC) | Limit | 7 | p. 4 |
| ±25 | mA | Continuous output current IO (VO = 0 to VCC) | Limit | 7 | p. 4 |
| ±50 | mA | Continuous current through VCC or GND | Limit | 7 | p. 4 |
| 125 | °C | Operating free-air temperature TA | Max | 19 | p. 4 |
| 150 | °C | Junction temperature | Limit | 7 | p. 4 |
| 278 | °C/W | RθJA, DBV | Typ | 20 | p. 5 |
| ±1000 | V | ESD, HBM (JS-001, all pins) | Limit | 7 | p. 4 |
| ±1500 | V | ESD, CDM (JESD22-C101, all pins) | Limit | 7 | p. 4 |
| VCC | V | Output voltage VO | Max | 19 | p. 4 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Supply voltage VCC | -0.5 to 7 | V | p. 4 |
| Input voltage VI | -0.5 to 7 | V | p. 4 |
| Output voltage VO | -0.5 to VCC + 0.5 | V | p. 4 |
| Input clamp current IIK (VI < 0) | -20 | mA | p. 4 |
| Output clamp current IOK (VO < 0 or VO > VCC) | ±20 | mA | p. 4 |
| Continuous output current IO (VO = 0 to VCC) | ±25 | mA | p. 4 |
| Continuous current through VCC or GND | ±50 | mA | p. 4 |
| Storage temperature | -65 to 150 | °C | p. 4 |
| Junction temperature | 150 | °C | p. 4 |
| ESD, HBM (JS-001, all pins) | ±1000 | V | p. 4 |
| ESD, CDM (JESD22-C101, all pins) | ±1500 | V | p. 4 |

The input and output voltage ratings may be exceeded if the input and output current ratings are observed (p. 4, note 2).

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | OE_N | OE (overbar, active low) | Input | Output enable: low passes A to Y, high puts Y in Z | p. 3, p. 8 |
| 2 | A | A | Input | Data input | p. 3 |
| 3 | GND | GND | Ground | Ground | p. 3 |
| 4 | Y | Y | Output (3-state) | Data output | p. 3, p. 8 |
| 5 | VCC | VCC | Power | Supply | p. 3 |

DBV top view: pads 1–3 down the left side, pad 4 lower right, pad 5 upper right (p. 3). The library footprint matches this.

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

The 1 ns minimum propagation delays are specified in the -40 °C to 85 °C and -40 °C to 125 °C columns only (p. 6).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Off-state output current IOZ | — | — | ±2.5 | µA | VO = VCC or GND, VCC = 5.5 V, -40 °C to 125 °C (±0.25 µA at 25 °C) | p. 5 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

The 1 ns minimum propagation delays are specified in the -40 °C to 85 °C and -40 °C to 125 °C columns only (p. 6).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Input capacitance Ci | — | 4 | 10 | pF | VI = VCC or GND, VCC = 5 V | p. 5 |
| Output capacitance Co | — | 10 | — | pF | VO = VCC or GND, VCC = 5 V | p. 5 |

## 18. Supply voltage

Not yet extracted.

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Supply voltage VCC | 4.5 | 5.5 | V | p. 4 |
| High-level input voltage VIH | 2 | — | V | p. 4 |
| Low-level input voltage VIL | — | 0.8 | V | p. 4 |
| Input voltage VI | 0 | 5.5 | V | p. 4 |
| Output voltage VO | 0 | VCC | V | p. 4 |
| High-level output current IOH | — | -8 | mA | p. 4 |
| Low-level output current IOL | — | 8 | mA | p. 4 |
| Input transition rise or fall rate Δt/Δv | — | 20 | ns/V | p. 4 |
| Operating free-air temperature TA | -40 | 125 | °C | p. 4 |

## 20. Thermal

The 1 ns minimum propagation delays are specified in the -40 °C to 85 °C and -40 °C to 125 °C columns only (p. 6).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Power dissipation capacitance Cpd | — | 14 | — | pF | No load, f = 1 MHz, VCC = 5 V, TA = 25 °C | p. 6 |
| RθJA, DBV | — | 278 | — | °C/W | Thermal metric (single value) | p. 5 |

## 21. Gaps

The library's pins, pin 1 location, land, footprint and comments agree with the source. Minor points:

- The library types Y as `output`. The source calls it a 3-state output (p. 8). An ERC that treats `output` as always driving may flag a shared bus that is legitimate when OE_N is high.

- `docs/README.md` records the source as "Rev. P (March 2024)". The pinned PDF also carries a package option addendum dated 8-Nov-2025 (p. 13). The same Rev. P datasheet may therefore be republished with a different addendum and a different SHA-256.

- The addendum lists the SN74AHCT1G125DBVR lead finish as "Call TI | Sn", with markings 37QH, 3BEF, B253, B25G, B25J, B25L and B25S (p. 13). Which marking a given reel carries is not established.

Not stated by the source:

- Input hysteresis.

- Behaviour with VCC below 4.5 V, including power-up with inputs high before VCC, apart from the OE pull-up advice (p. 8).

- Output drive or timing at loads other than CL = 15 pF and 50 pF.

- The board behind the RθJA value (p. 5).

## 22. Usage notes

The SN74AHCT1G125 is a single non-inverting buffer with a 3-state output. Y follows A while OE is low, and Y is high-impedance while OE is high (p. 1, p. 8). It runs from 4.5 V to 5.5 V. Its TTL-level inputs (VIH 2 V, VIL 0.8 V) accept 3.3 V logic, so it is a 3.3 V to 5 V up-translator (p. 4, p. 9). The output drives ±8 mA (p. 4). Do not use it on a 3.3 V supply: VCC below 4.5 V is outside the recommended range (p. 4). Do not use it as a down-translator or where the output is pulled above VCC (p. 9).

**Other electrical characteristics.**

The 1 ns minimum propagation delays are specified in the -40 °C to 85 °C and -40 °C to 125 °C columns only (p. 6).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VOH | 4.4 | 4.5 | — | V | VCC = 4.5 V, IOH = -50 µA, TA = 25 °C (min 4.4 V also -40 °C to 125 °C) | p. 5 |
| VOH | 3.94 | — | — | V | VCC = 4.5 V, IOH = -8 mA, TA = 25 °C | p. 5 |
| VOH | 3.8 | — | — | V | VCC = 4.5 V, IOH = -8 mA, -40 °C to 125 °C | p. 5 |
| VOL | — | — | 0.1 | V | VCC = 4.5 V, IOL = 50 µA, all temperature columns | p. 5 |
| VOL | — | — | 0.36 | V | VCC = 4.5 V, IOL = 8 mA, TA = 25 °C | p. 5 |
| VOL | — | — | 0.44 | V | VCC = 4.5 V, IOL = 8 mA, -40 °C to 125 °C | p. 5 |
| Input leakage II | — | — | ±1 | µA | VI = 5.5 V or GND, VCC = 0 V to 5.5 V, -40 °C to 125 °C (±0.1 µA at 25 °C) | p. 5 |
| Supply-current change ΔICC per TTL-level input | — | — | 1.5 | mA | One input at 3.4 V, other at VCC or GND, VCC = 5.5 V, -40 °C to 125 °C (1.35 mA at 25 °C) | p. 5 |
| tPLH, tPHL (A to Y) | 1 | 3.8 | 7 | ns | CL = 15 pF, VCC = 5 V ± 0.5 V; typ at 25 °C, max over -40 °C to 125 °C (5.5 ns at 25 °C, 6.5 ns to 85 °C) | p. 6 |
| tPLH, tPHL (A to Y) | 1 | 5.3 | 9.5 | ns | CL = 50 pF; max over -40 °C to 125 °C (7.5 ns at 25 °C, 8.5 ns to 85 °C) | p. 6 |
| tPZH, tPZL (OE to Y) | 1 | 3.6 | 6.5 | ns | CL = 15 pF; max over -40 °C to 125 °C | p. 6 |
| tPHZ, tPLZ (OE to Y) | 1 | 4.6 | 8.5 | ns | CL = 15 pF; max over -40 °C to 125 °C | p. 6 |
| tPZH, tPZL (OE to Y) | 1 | 5.1 | 9 | ns | CL = 50 pF; max over -40 °C to 125 °C | p. 6 |
| tPHZ, tPLZ (OE to Y) | 1 | 6.1 | 11 | ns | CL = 50 pF; max over -40 °C to 125 °C | p. 6 |

**Typical application.**

- Function: OE = L, A = H gives Y = H; OE = L, A = L gives Y = L; OE = H gives Y = Z (p. 8).

- Bypass VCC with 0.1 µF placed as close to the power pin as possible (p. 10).

- To keep Y high-impedance during power-up and power-down, tie OE to VCC through a pull-up resistor. Its minimum value is set by the current-sinking capability of the driver (p. 8).

- Hold unused inputs at VCC or GND. Do not leave A or OE floating (p. 4 note 1, p. 10).

- 3.3 V to 5 V translation: drive A from 3.3 V logic and power VCC from 5 V (p. 9, p. 10 Figure 8-2). Each input held at a TTL level such as 3.4 V adds up to 1.5 mA of supply current (ΔICC, p. 5).

- Keep load current at or below 25 mA per output and 50 mA total, and do not pull the output above VCC (p. 9).

**Pitfalls.**

- OE is active low (p. 3, p. 8). Tie OE_N to GND for an always-on buffer, not to VCC.

- On a 3.3 V supply the part is outside its recommended range (4.5 V min, p. 4). For 3.3 V-only systems this is the wrong part.

- The output is 3-state, so a floating OE_N leaves the output state undefined (p. 4 note 1).

- TTL-level inputs held at 3.3 V increase ICC by up to 1.5 mA each (p. 5). Budget this in low-power designs.

- The DBVT (250-piece reel) ordering code is Obsolete; DBVR is Active (p. 13). The library uses DBVR.
