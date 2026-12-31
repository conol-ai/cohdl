# Bosch Sensortec BME280 — humidity, pressure and temperature sensor, I²C / SPI, 8-pad metal-lid LGA 2.5 × 2.5 mm

```json
{
  "schema": "pdf-digest/1",
  "class": "sensor",
  "device": "@contrib/env::BME280",
  "parts": [
    "@contrib/env::ENV_BME280"
  ],
  "identities": [
    {
      "mfr": "Bosch Sensortec",
      "mpn": "BME280",
      "lcsc": "C92489"
    }
  ],
  "source": {
    "title": "BME280 – Data sheet, Combined humidity and pressure sensor",
    "revision": "BST-BME280-DS001-24, revision 1.24, February 2024",
    "url": "https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf",
    "retrieved_from": null,
    "sha256": "a2ccdb449fec94380742fe8eec851a11d9bd4142252d332b34682b4deecd7d89",
    "pages": 60,
    "evidence": "docs/bst-bme280-ds001.pdf"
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

Page numbers are 1-based PDF page indices. They equal Bosch's printed "N | 60". The cover and document history give revision 1.24 of February 2024 (p. 1, p. 59); the page footers still say "BST-BME280-DS001-23 Revision_1.23_012022". The URL is the one in `lib/@contrib/env/docs/README.md`; it names document `ds002`, not the shipped `DS001` (see "Not established").

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Recommended land (Figure 21, p. 43), top view: 0.50 × 0.35 mm lands, 0.65 mm pitch, 0.325 mm from the horizontal centreline to the inner lands, 0.775 mm from the vertical centreline to the land inner edge, so land centres are ±1.025 mm and ±0.325 / ±0.975 mm. The library footprint uses exactly these values. It matches.

- Package (Figure 20, p. 42): 2.50 × 2.50 mm body, 0.93 ± 0.07 mm tall; 0.350 × 0.350 mm terminals, 0.65 mm pitch, 1.95 mm between rows; vent hole Ø 0.30 mm.

- Lands may be solder-mask defined or non-solder-mask defined; Figure 21 gives the exposed metal (p. 43).

- Keep ≥ 0.1 mm clearance above the metal lid, vent the housing to ambient for pressure, keep liquids and strong light off the sensor, and do not use vapour-phase soldering (p. 48).

- Solder height after reflow ≥ 50 µm; reflow peak up to 260 °C; MSL 1 (p. 45).

- After reflow, humidity readings need reconditioning, for example ≥ 5 days at ~25 °C and > 40 %RH (p. 46).

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| −45 to +85 | °C | Storage temperature, ≤ 65 % RH | Limit | 7 | p. 13 |
| −40 | °C | Operating temperature, operational | Min | 19 | p. 10, p. 11 |
| −0.5 | hPa | Pressure solder drift | Min | 22 | p. 11 |
| −0.3 to 4.25 | V | VDD and VDDIO | Limit | 7 | p. 13 |
| −0.3 to VDDIO + 0.3 | V | Any interface pin | Limit | 7 | p. 13 |
| 0 | °C | Operating temperature, full accuracy | Min | 19 | p. 10, p. 11 |
| 0 | %RH | Relative humidity (non-condensing) | Min | 19 | p. 9 |
| 0 | MHz | SPI clock | Min | 22 | p. 37 |
| 0 to 20 000 | hPa | Pressure | Limit | 7 | p. 13 |
| 0x76 / 0x77 | — | I²C address | Typ | 22 | p. 32 |
| 0.1 | µA | Sleep current IDDSL | Typ | 13 | p. 8 |
| ±0.12 | hPa | Pressure relative accuracy | Typ | 22 | p. 11 |
| 0.2 | µA | Standby current IDDSB | Typ | 13 | p. 8 |
| 0.3 | µA | Sleep current IDDSL | Max | 13 | p. 8 |
| 0.5 | µA | Standby current IDDSB | Max | 13 | p. 8 |
| ±0.5 | °C | Temperature accuracy | Typ | 22 | p. 12 |
| 1 | s | Humidity response time τ63 | Typ | 22 | p. 9 |
| ±1.0 | hPa | Pressure absolute accuracy | Typ | 22 | p. 11 |
| 1.2 | V | VDDIO (typ 1.8 V) | Min | 19 | p. 8 |
| 1.71 | V | VDD (ripple ≤ 50 mVpp, typ 1.8 V) | Min | 19 | p. 8 |
| +2.0 | hPa | Pressure solder drift | Max | 22 | p. 11 |
| 2 | ms | Start-up time to first communication | Max | 22 | p. 8 |
| ±2 | kV | ESD, HBM, any pin | Limit | 7 | p. 13 |
| ±3 | %RH | Humidity accuracy | Typ | 22 | p. 9 |
| 3.6 | V | VDD (ripple ≤ 50 mVpp, typ 1.8 V) | Max | 19 | p. 8 |
| 3.6 | V | VDDIO (typ 1.8 V) | Max | 19 | p. 8 |
| 3.6 | µA | Current, humidity + pressure + temperature | Typ | 22 | p. 2 |
| 10 | MHz | SPI clock | Max | 22 | p. 37 |
| 20 / — | %VDDIO | Input low / high level | Max | 22 | p. 35 |
| +65 | °C | Operating temperature, full accuracy | Max | 19 | p. 10, p. 11 |
| 70 | kΩ | Internal CSB pull-up to VDDIO | Min | 18 | p. 35 |
| +85 | °C | Operating temperature, operational | Max | 19 | p. 10, p. 11 |
| 100 | %RH | Relative humidity (non-condensing) | Max | 19 | p. 9 |
| 120 | kΩ | Internal CSB pull-up to VDDIO | Typ | 18 | p. 35 |
| 190 | kΩ | Internal CSB pull-up to VDDIO | Max | 18 | p. 35 |
| ±200 | V | ESD, machine model | Limit | 7 | p. 13 |
| 300 | hPa | Pressure operating range, full accuracy | Min | 22 | p. 10 |
| 400 | pF | I²C bus load capacitance | Max | 16 | p. 35 |
| ±500 | V | ESD, CDM | Limit | 7 | p. 13 |
| 714 | µA | Current during pressure measurement IDDP | Typ | 22 | p. 8 |
| 1100 | hPa | Pressure operating range, full accuracy | Max | 22 | p. 10 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| VDD and VDDIO | −0.3 to 4.25 | V | p. 13 |
| Any interface pin | −0.3 to VDDIO + 0.3 | V | p. 13 |
| Storage temperature, ≤ 65 % RH | −45 to +85 | °C | p. 13 |
| Pressure | 0 to 20 000 | hPa | p. 13 |
| ESD, HBM, any pin | ±2 | kV | p. 13 |
| ESD, CDM | ±500 | V | p. 13 |
| ESD, machine model | ±200 | V | p. 13 |

## 8. Pinout and pin description

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | GND | GND | supply | Ground | p. 38 |
| 2 | CSB | CSB | in | Chip select; tie to VDDIO for I²C | p. 38 |
| 3 | SDI | SDI | in/out | SPI SDI; SPI 3-wire SDI/SDO; I²C SDA | p. 38 |
| 4 | SCK | SCK | in | SPI SCK / I²C SCL | p. 38 |
| 5 | SDO | SDO | in/out | SPI SDO; I²C address LSB (GND = 0x76); DNC in SPI 3-wire | p. 38 |
| 6 | VDDIO | VDDIO | supply | Digital / interface supply | p. 38 |
| 7 | GND | GND | supply | Ground | p. 38 |
| 8 | VDD | VDD | supply | Analog supply | p. 38 |

Top view: pad 1 at the upper right, pads 1–4 down the right side, pads 5–8 up the left side, pad 8 at the upper left; numbering is clockwise in top view (Figure 16 and its note, p. 38). Checked pad by pad against the rendered Figure 16, Table 35 and the top-view land pattern Figure 21 (p. 43). `FP_Bosch_BME280_LGA8_2_5x2_5mm` puts pad 1 at (+1.025, −0.975) mm and runs clockwise to pad 8 at (−1.025, −0.975) mm, as the figures do. The package drawing (Figure 20, p. 42) shows the same package turned 90°, and its pin-1 corner and clockwise top-view order agree.

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

Not yet extracted.

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

Full supply range unless stated (p. 8).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Sleep current IDDSL | — | 0.1 | 0.3 | µA | — | p. 8 |
| Standby current IDDSB | — | 0.2 | 0.5 | µA | Normal-mode inactive period | p. 8 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Full supply range unless stated (p. 8).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| I²C bus load capacitance | — | — | 400 | pF | SDI and SCK | p. 35 |

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

Full supply range unless stated (p. 8).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Internal CSB pull-up to VDDIO | 70 | 120 | 190 | kΩ | — | p. 35 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VDD (ripple ≤ 50 mVpp, typ 1.8 V) | 1.71 | 3.6 | V | p. 8 |
| VDDIO (typ 1.8 V) | 1.2 | 3.6 | V | p. 8 |
| Operating temperature, operational | −40 | +85 | °C | p. 10, p. 11 |
| Operating temperature, full accuracy | 0 | +65 | °C | p. 10, p. 11 |
| Relative humidity (non-condensing) | 0 | 100 | %RH | p. 9 |

## 20. Thermal

Not yet extracted.

## 21. Gaps

The library pin numbers, names, clockwise order and land pattern agree with the data sheet (Figure 16 and Table 35, p. 38; Figure 21, p. 43). Gaps and disagreements:

- **Source URL and document number:** the README's URL ends in `bst-bme280-ds002.pdf`, but the shipped PDF is BST-BME280-DS001-24 (p. 1). Nothing in the repository ties that URL to this file.

- **Revision in the library comment:** `bme280.cohdl` says "BST-BME280-DS001-23 rev 1.23, January 2022". The shipped PDF is revision 1.24, February 2024 (p. 1, p. 59), whose only change is "Remove condensation" in chapter 2 (p. 59). Its page footers still read 1.23.

- **MPN:** the library MPN is the product name `BME280`; the data sheet gives sales part number 0 273 141 185 (p. 1) and no other ordering code.

- **Pin types:** Table 35 types SDO "In/Out" and CSB "In" (p. 38); the library marks CSB and SDO `required`, which matches the I²C and 4-wire SPI connection diagrams but not 3-wire SPI, where SDO is DNC (p. 38).

- **Courtyard:** the 3 × 3 mm courtyard is the library's own (its comment says so); the data sheet gives none.

- **Not given:** thermal resistance and a maximum operating humidity-temperature envelope beyond Figure 1 (p. 10).

## 22. Usage notes

The BME280 measures relative humidity, barometric pressure and temperature in a 2.5 × 2.5 × 0.93 mm metal-lid LGA with a vent hole (p. 2). It runs from VDD 1.71–3.6 V with a separate VDDIO of 1.2–3.6 V for the interface (p. 8). It talks I²C (up to 3.4 MHz) at address 0x76 or 0x77, or 3- or 4-wire SPI (up to 10 MHz); CSB selects the interface at power-up (p. 2, p. 32). Current is 3.6 µA at 1 Hz with all three measurements and 0.1 µA in sleep (p. 2). Pressure is ±1.0 hPa absolute over 0–65 °C (p. 11) and humidity ±3 %RH (p. 9). Its pins are numbered clockwise in top view, unlike most packages (p. 38).

**Other electrical characteristics.**

Full supply range unless stated (p. 8).

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Current, humidity + pressure + temperature | — | 3.6 | — | µA | 1 Hz | p. 2 |
| Current during pressure measurement IDDP | — | 714 | — | µA | Max value at −40 °C | p. 8 |
| Start-up time to first communication | — | — | 2 | ms | VDD > 1.58 V and VDDIO > 0.65 V | p. 8 |
| Humidity accuracy | — | ±3 | — | %RH | 20–80 %RH, 25 °C | p. 9 |
| Humidity response time τ63 | — | 1 | — | s | 25 °C | p. 9 |
| Pressure operating range, full accuracy | 300 | — | 1100 | hPa | — | p. 10 |
| Pressure absolute accuracy | — | ±1.0 | — | hPa | 300–1100 hPa, 0–65 °C | p. 11 |
| Pressure relative accuracy | — | ±0.12 | — | hPa | 700–900 hPa, 25–40 °C | p. 11 |
| Pressure solder drift | −0.5 | — | +2.0 | hPa | Minimum solder height 50 µm | p. 11 |
| Temperature accuracy | — | ±0.5 | — | °C | 0–65 °C | p. 12 |
| Input low / high level | — | — | 20 / — | %VDDIO | VIL max / VIH min 80 % | p. 35 |
| SPI clock | 0 | — | 10 | MHz | — | p. 37 |
| I²C address | — | 0x76 / 0x77 | — | — | SDO to GND / VDDIO | p. 32 |

**Typical application.**

- I²C (Figure 17, p. 39): CSB tied directly to VDDIO (required); SDO to GND for 0x76 or VDDIO for 0x77; pull-ups R1, R2 on SDA and SCL, typically 4.7 kΩ; C1 and C2 100 nF on VDD and VDDIO.

- SPI 4-wire and 3-wire: Figures 18 and 19 (pp. 40–41), 100 nF on each supply; in 3-wire mode SDO is DNC (p. 38).

- SPI modes '00' and '11' are supported (p. 32).

- Interface selection: CSB high at power-on selects I²C; pulling CSB low once selects SPI and disables I²C until the next power-on reset (p. 32). If CSB comes from an MCU pin, that pin must already be at VDDIO during power-on reset (p. 32).

- Power-up: no restriction on slope or order of VDD and VDDIO (p. 14). Reset by cycling VDD or by soft reset; cycling VDDIO does not reset (p. 14).

**Pitfalls.**

- Do not hold any interface pin high while VDDIO is off; the ESD diodes conduct and can damage the part (p. 14).

- SDO must not float in I²C mode; the address is then undefined (p. 33).

- A CSB low pulse after power-up (for example from a shared SPI bus) locks the part into SPI until the next power cycle (p. 32).

- SDI and SCL are not pure open-drain; both have ESD diodes to VDDIO and GND, and the part does not stretch the clock (p. 32).

- Pin numbering is clockwise in top view (p. 38); a generic counter-clockwise LGA-8 land would swap pins.

- Pressure readings shift with temperature by ±1.5 Pa/K (p. 11) and the sensor is light-sensitive (p. 48).
