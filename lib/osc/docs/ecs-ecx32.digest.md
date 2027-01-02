# ECS-80-10-33-CGN-TR3 — 8 MHz, 10 pF ECX-32 SMD crystal, 3.2 × 2.5 mm, 4 pads

```json
{
  "schema": "pdf-digest/1",
  "class": "crystal/osc",
  "device": "osc::Crystal8MHz",
  "parts": [
    "osc::XTAL_ECX32_8MHZ"
  ],
  "identities": [
    {
      "mfr": "ECS",
      "mpn": "ECS-80-10-33-CGN-TR3",
      "lcsc": null
    }
  ],
  "source": {
    "title": "ECX-32 SMD Crystal",
    "revision": "Rev.2021",
    "url": "https://www.ecsxtal.com/store/pdf/ecx-32.pdf",
    "retrieved_from": "https://www.ecsxtal.com/products/crystals/surface-mount-crystals/ecs-80-10-33-cgn-tr3/",
    "sha256": "7f56a768dd3d45948b254a36510ee2158a57ecbdf1b3cdcaaff2c6d49b0e6ee3",
    "pages": 2,
    "evidence": "docs/ecs-ecx32.pdf"
  },
  "extracted": {
    "date": "2027-01-02",
    "extractor": "Claude, from the rendered pages; draft"
  },
  "status": "draft"
}
```

## 0. Page map

| Page | Contents |
|---|---|
| 1 | Electrical characteristics; package outline; pad connections; suggested land pattern; part numbering guide |
| 2 | Pocket tape dimensions; solder profile; developed frequencies table |

Page numbers are 1-based PDF page indices. The two-page PDF prints no page numbers. `lcsc_map.json` has no row for this MPN.

## 1. Pin and signal names

The Pad Connections table (p. 1) names pad 1 `In/Out`, pad 2 `Gnd`, pad 3 `Out/In`, and pad 4 `Gnd`. The crystal is symmetrical and pads 1 and 3 are interchangeable; the chamfer on the bottom can be on pad 4 or pad 1 and has no electrical significance (p. 1).

## 2. PCB layout and keepout

- The suggested land pattern (p. 1, Figure 2) has four 1.3 x 1.1 mm pads with a 1.0 mm horizontal inner gap and a 0.7 mm vertical inner gap; the centre pitch is 2.3 x 1.8 mm. `FP_ECS_ECX32_3225` matches: pads at x = ±1.15 mm, y = ±0.9 mm.

- The package body is 3.2 ±0.1 x 2.5 ±0.1 mm and the maximum height is 0.8 mm (p. 1, outline drawing).

- Figure 2 is not drawn to scale; its printed dimension callouts are the dimensions. The callouts were read from p. 1 rendered at 600 dpi.

- The sheet gives no land-pattern tolerances, solder-mask or paste guidance, and no keepout or guard-ring advice (p. 1).

- The package drawing notes that the bottom chamfer may be on pad 4 or pad 1 and has no electrical significance (p. 1). Do not use the chamfer to orient the part; a 180-degree rotation swaps 1 with 3 and 2 with 4 and is electrically harmless, while a 90-degree rotation puts the crystal electrodes on the ground pads.

- `FP_ECS_ECX32_3225` uses a 4.1 x 3.4 mm courtyard around the land (p. 1 gives the land and body dimensions; the courtyard is a library construction).

## 3. Supply current, run/active mode

The part is a passive crystal; the datasheet specifies no supply current or active-mode current (p. 1).

## 4. Land pattern and package dimensions

| Parameter | Value | Unit | Page |
|---|---|---|---|
| Body length | 3.2 ±0.1 | mm | p. 1 |
| Body width | 2.5 ±0.1 | mm | p. 1 |
| Maximum height | 0.8 | mm | p. 1 |
| Land pad width | 1.3 | mm | p. 1 |
| Land pad height | 1.1 | mm | p. 1 |
| Horizontal inner gap | 1.0 | mm | p. 1 |
| Vertical inner gap | 0.7 | mm | p. 1 |
| Horizontal centre pitch | 2.3 | mm | p. 1 |
| Vertical centre pitch | 1.8 | mm | p. 1 |

The suggested-land drawing is not to scale; these are the printed callouts read from p. 1 rendered at 600 dpi.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| -55 | °C | Storage temperature | Min | 19 | p. 1 |
| -55 to +125 | °C | Storage temperature | Limit | 7 | p. 1 |
| -40 | °C | Operating temperature (exact MPN option N) | Min | 19 | p. 1 |
| -20 | °C | Operating temperature (family) | Min | 19 | p. 1 |
| 0.7 | mm | Vertical inner gap | Value | 4 | p. 1 |
| 0.8 | mm | Maximum height | Value | 4 | p. 1 |
| 1.0 | mm | Horizontal inner gap | Value | 4 | p. 1 |
| 1.1 | mm | Land pad height | Value | 4 | p. 1 |
| 1.3 | mm | Land pad width | Value | 4 | p. 1 |
| 1.8 | mm | Vertical centre pitch | Value | 4 | p. 1 |
| 2.3 | mm | Horizontal centre pitch | Value | 4 | p. 1 |
| 2.5 ±0.1 | mm | Body width | Value | 4 | p. 1 |
| 3.2 ±0.1 | mm | Body length | Value | 4 | p. 1 |
| 4 | pF | Load capacitance (family) | Min | 16 | p. 1 |
| 5 | pF | Shunt capacitance C0 | Max | 16 | p. 1 |
| ±5 | ppm | Aging, first year | Max | 16 | p. 1 |
| 8.000 | MHz | Frequency range (family) | Min | 16 | p. 1 |
| 8.000 | MHz | Nominal frequency (exact MPN) | Typ | 16 | p. 1, p. 2 |
| 8.000 | MHz | Frequency | Min | 19 | p. 1 |
| 10 | pF | Load capacitance (exact MPN) | Typ | 16 | p. 1 |
| ±10 | ppm | Frequency tolerance at +25 °C (exact MPN) | Max | 16 | p. 1 |
| 20 | pF | Load capacitance (family) | Max | 16 | p. 1 |
| ±30 | ppm | Frequency stability (exact MPN) | Max | 16 | p. 1 |
| ±50 | ppm | Frequency stability (family) | Max | 16 | p. 1 |
| ±50 | ppm | Frequency tolerance at +25 °C (family) | Max | 16 | p. 1 |
| 54.000 | MHz | Frequency range (family) | Max | 16 | p. 1 |
| 54.000 | MHz | Frequency | Max | 19 | p. 1 |
| +70 | °C | Operating temperature (family) | Max | 19 | p. 1 |
| +85 | °C | Operating temperature (exact MPN option N) | Max | 19 | p. 1 |
| 100 | µW | Drive level | Max | 16 | p. 1 |
| 100 | µW | Drive level | Max | 19 | p. 1 |
| +125 | °C | Storage temperature | Max | 19 | p. 1 |
| +260 maximum for 10 s maximum, 2 cycles maximum | °C | Peak solder temperature | Limit | 7 | p. 2 |
| 400 | Ω | ESR (family) | Max | 16 | p. 1 |
| Fundamental | — | Mode of oscillation | Typ | 16 | p. 1 |

## 6. Supply or power consumption, mode not stated by the source

The part is a passive crystal; the datasheet gives no power-consumption figures (p. 1).

## 7. Absolute maximum ratings

The datasheet has no absolute maximum ratings table. The rows below are its storage range and solder-profile limit.

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| Storage temperature | -55 to +125 | °C | p. 1 |
| Peak solder temperature | +260 maximum for 10 s maximum, 2 cycles maximum | °C | p. 2 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | XIN | In/Out | passive | Crystal electrode; top view lower left | p. 1 |
| 2 | GND | Gnd | passive | Case ground; top view lower right | p. 1 |
| 3 | XOUT | Out/In | passive | Crystal electrode; top view upper right | p. 1 |
| 4 | GND | Gnd | passive | Case ground; top view upper left | p. 1 |

The top view (p. 1) numbers the pads 1 lower left, 2 lower right, 3 upper right, and 4 upper left. The bottom view is its mirror image. The Pad Connections table says pads 1 and 3 are interchangeable and the crystal is symmetrical (p. 1); XIN and XOUT are library names.

## 9. Diode/TVS reverse ratings

Not applicable: the part is a crystal, not a diode or TVS (p. 1).

## 10. Ordering codes and variant comparison

The part-numbering guide (p. 1) uses `ECS-200-20-33-TR` as its example and defines the fields below.

| Field | Printed code or option | Meaning | Page |
|---|---|---|---|
| Frequency abbreviation | 80; 200 = 20.000 MHz; see P/N Guide | 80 is listed as 8.000 MHz in the developed-frequencies table | p. 1, p. 2 |
| Load capacitance | 20 = 20 pF; S = Series | `10` = 10 pF | p. 1 |
| Package | 33 = ECX-32 | 3.2 x 2.5 mm ECX-32 package | p. 1 |
| Tolerance | Blank = Std; A = ±25 ppm; J = ±20 ppm; R = ±15 ppm; C = ±10 ppm | C = ±10 ppm | p. 1 |
| Stability | Blank = Std; D = ±100 ppm; E = ±50 ppm; G = ±30 ppm; H = ±25 ppm; T = ±20 ppm; W = ±15 ppm; K = ±10 ppm | G = ±30 ppm | p. 1 |
| Temperature range | Blank = Std; L = -10 to +70 °C; M = -20 to +70 °C; Y = -30 to +85 °C; N = -40 to +85 °C; P = -40 to +105 °C; S = -40 to +125 °C; U = -55 to +125 °C | N = -40 to +85 °C | p. 1 |
| Packaging | TR = 1K; TR3 = 3K Qty/Reel | TR3 = 3k pieces per reel | p. 1 |

Footnotes: `* Specify available options in P/N.` and `† Contact ECS for availability over extended temp range.` The dagger applies to stability options T, W, and K (p. 1). Decoding `ECS-80-10-33-CGN-TR3` therefore gives 8.000 MHz, 10 pF, ECX-32 package, ±10 ppm tolerance, ±30 ppm stability, -40 to +85 °C, and 3k pieces per reel (p. 1). ECS's product page for the exact MPN, retrieved 2027-01-02, lists the same values and 400 Ω maximum ESR.

## 11. Output current and inrush

Not applicable: the part is a crystal, not a power-output device (p. 1).

## 12. Strapping and boot mode

Not applicable: the part is a crystal and has no strapping or boot modes (p. 1).

## 13. Supply current, low-power modes

Not applicable: the part is a passive crystal and the datasheet specifies no supply current (p. 1).

## 14. Regulator output-voltage setting

Not applicable: the part is a crystal, not a regulator (p. 1).

## 15. RF transmit

Not applicable: the part is a crystal; the datasheet describes no RF transmit function (p. 1).

## 16. Crystal and load capacitance

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Mode of oscillation | — | Fundamental | — | — | — | p. 1 |
| Frequency range (family) | 8.000 | — | 54.000 | MHz | Fundamental | p. 1 |
| Nominal frequency (exact MPN) | — | 8.000 | — | MHz | Frequency abbreviation 80 | p. 1, p. 2 |
| Load capacitance (family) | 4 | — | 20 | pF | Specify in P/N; Series also listed | p. 1 |
| Load capacitance (exact MPN) | — | 10 | — | pF | Load-capacitance field 10 | p. 1 |
| Frequency tolerance at +25 °C (family) | — | — | ±50 | ppm | Standard option | p. 1 |
| Frequency tolerance at +25 °C (exact MPN) | — | — | ±10 | ppm | Tolerance option C | p. 1 |
| Frequency stability (family) | — | — | ±50 | ppm | -20 to +70 °C | p. 1 |
| Frequency stability (exact MPN) | — | — | ±30 | ppm | Stability option G | p. 1 |
| ESR (family) | — | — | 400 | Ω | 8.000 to 9.999 MHz; 100 Ω at 10.000 to 15.999 MHz and lower above that | p. 1 |
| Shunt capacitance C0 | — | — | 5 | pF | — | p. 1 |
| Drive level | — | — | 100 | µW | — | p. 1 |
| Aging, first year | — | — | ±5 | ppm | +25 °C ±3 °C | p. 1 |

## 17. Regulator external components

Not applicable: the part is a crystal, not a regulator (p. 1).

## 18. Supply voltage

The part is a passive crystal; the datasheet specifies no supply voltage or supply-current requirements (p. 1).

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| Operating temperature (family) | -20 | +70 | °C | p. 1 |
| Operating temperature (exact MPN option N) | -40 | +85 | °C | p. 1 |
| Storage temperature | -55 | +125 | °C | p. 1 |
| Drive level | — | 100 | µW | p. 1 |
| Frequency | 8.000 | 54.000 | MHz | p. 1 |

## 20. Thermal

Not applicable: the datasheet gives no junction-temperature or thermal-resistance data; it states MSL 1 and a peak solder temperature of +260 °C maximum for 10 s maximum, 2 cycles maximum (p. 2).

## 21. Gaps

- The family sheet does not print the exact MPN `ECS-80-10-33-CGN-TR3`. The decoding above follows the p. 1 part-numbering guide; ECS's product page for the exact MPN confirms the same tolerance, stability, load capacitance, temperature range, and ESR (retrieved 2027-01-02). The exact page is a web page, not a pinned document.
- The family sheet prints tolerance and stability in its electrical table as ±50 ppm maximum under the standard conditions; the exact MPN's ±10 ppm tolerance and ±30 ppm stability come from the ordering-code options C and G (p. 1). The sheet marks them `Specify available options in P/N`.
- The suggested-land drawing (p. 1, Figure 2) is not drawn to scale. The dimensions used are the printed callouts; no land-pattern tolerance is printed.
- The sheet gives no load-capacitor values, board stray capacitance, drive-level resistor, or oscillator transconductance and gain-margin guidance.
- The sheet gives no absolute maximum ratings table and no thermal-resistance data; the storage range and solder-profile limit are recorded in section 7 (p. 1, p. 2).
- `lcsc_map.json` has no row for this MPN and the part has no `supplier lcsc` binding.
- Only the exact demanded 8.000 MHz, 10 pF, ±10 ppm, ±30 ppm, -40 to +85 °C, TR3 configuration is added; the other ECX-32 frequency and option combinations are not separately listed.

## 22. Usage notes

The ECX-32 is ECS's 3.2 x 2.5 x 0.8 mm four-pad SMD crystal family; the sheet describes it as a compact crystal for LoRaWAN, wireless, and high-density applications (p. 1). The library part `XTAL_ECX32_8MHZ` is the 8.000 MHz, 10 pF configuration on `FP_ECS_ECX32_3225`. Connect pads 1 and 3 to the oscillator input and output and pads 2 and 4 to ground; pads 1 and 3 are interchangeable (p. 1). The maximum ESR at 8.000 to 9.999 MHz is 400 Ω (p. 1), so check it against the oscillator's gain margin before selecting this part.

**Typical application.**

- Pierce oscillator: pads 1 and 3 to the MCU's oscillator pins, each with a load capacitor to ground; pads 2 and 4 to ground.
- The sheet gives only the load-capacitance class (10 pF for this MPN) and no load-capacitor values or board stray capacitance; derive the external capacitors from the MCU's oscillator documentation.
- Keep the drive level at or below 100 µW (p. 1).

**Pitfalls.**

- The family's standard operating-temperature and stability figures are -20 to +70 °C and ±50 ppm (p. 1). This exact MPN selects N (-40 to +85 °C) and G (±30 ppm) from the ordering guide (p. 1); do not assume those limits for other ECX-32 ordering codes.
- The bottom chamfer can be on pad 1 or pad 4 and has no electrical significance (p. 1); do not use it to establish orientation.
- The suggested-land figure is not to scale; use the printed 1.3 x 1.1 mm pad and 1.0/0.7 mm gap callouts (p. 1).
