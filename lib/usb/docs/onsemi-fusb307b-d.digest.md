# FUSB307B (WQFN16) — USB Type-C port controller (TCPC) with USB PD 3.0, legacy

```json
{
  "schema": "pdf-digest/1",
  "class": "usb",
  "crystal": false,
  "device": "usb::FUSB307B_QFN16",
  "parts": [
    "usb::TCPC_FUSB307BMPX",
    "usb::TCPC_FUSB307BVMPX"
  ],
  "identities": [
    {
      "mfr": "onsemi",
      "mpn": "FUSB307BMPX",
      "lcsc": "C603073"
    },
    {
      "mfr": "onsemi",
      "mpn": "FUSB307BVMPX",
      "lcsc": "C603074"
    }
  ],
  "source": {
    "title": "FUSB307B USB Type-C Port Controller with USB-PD (FUSB307B/D)",
    "revision": "Rev. 7, May 2026 (document discontinued)",
    "url": "https://www.onsemi.com/pdf/datasheet/fusb307b-d.pdf",
    "retrieved_from": null,
    "sha256": "f8adcc3df9f5ae85627e69c51a8635d2179dc6ace67a8afca53e6a36a45bb6ca",
    "pages": 58,
    "evidence": "docs/onsemi-fusb307b-d.pdf"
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

Page numbers are 1-based PDF pages. In this document they equal the printed page numbers (the case outline is unnumbered PDF page 57). The URL is the one recorded in `lib/usb/docs/fusb307b-application.md`.

## 1. Pin and signal names

Not yet extracted.

## 2. PCB layout and keepout

- Case 510BS, WQFN16 3 × 3 mm, 0.5 mm pitch, 0.80 mm max height, exposed pad 1.65–1.75 mm square, terminals 0.18–0.30 mm wide and 0.30–0.40 mm long (p. 57).

- Recommended land: 0.30 × 0.57 mm lands at 0.50 mm pitch, 3.30 mm outer and 2.16 mm inner span, 1.75 × 1.75 mm centre land (p. 57). The library footprint uses these values (pad-row centres ±1.365 mm).

- The exposed pad is labelled GND in the pin diagrams (p. 1, p. 4); the datasheet gives no thermal-via, mask or paste guidance.

## 3. Supply current, run/active mode

Not yet extracted.

## 4. Land pattern and package dimensions

Not yet extracted.

## 5. Value index

| Value | Unit | Parameter | Which | Section | Page |
|---|---|---|---|---|---|
| −65 to +150 | °C | Storage temperature | Limit | 7 | p. 20 |
| −40 | °C | Ambient temperature, FUSB307BMPX | Min | 19 | p. 3, p. 20 |
| −40 | °C | Ambient temperature, FUSB307BVMPX (automotive) | Min | 19 | p. 3, p. 20 |
| −0.5 to 28.0 | V | VBUS | Limit | 7 | p. 20 |
| −0.5 to 6.0 | V | CC pins as host, device or DRP | Limit | 7 | p. 20 |
| −0.5 to 6.0 | V | VDD | Limit | 7 | p. 20 |
| 0 | V | I2C VOL | Min | 22 | p. 26 |
| 0 | kHz | I2C clock fSCL | Min | 22 | p. 27 |
| 0x50 | — | 7-bit I2C address, pin 4 low, pin 11 = SCL, pin 12 = SDA | Typ | 22 | p. 7 |
| 0x51 | — | 7-bit I2C address, pin 4 high, pin 11 = SCL, pin 12 = SDA | Typ | 22 | p. 7 |
| 0x52 | — | 7-bit I2C address, pin 4 low, pin 11 = SDA, pin 12 = SCL | Typ | 22 | p. 7 |
| 0x53 | — | 7-bit I2C address, pin 4 high, pin 11 = SDA, pin 12 = SCL | Typ | 22 | p. 5, p. 7 |
| 0.36 | V | I2C VOL | Max | 22 | p. 26 |
| 0.4 | V | GPIO/ORIENT, SRC/SNK VOL | Max | 22 | p. 26 |
| 0.4 | V | INT_N, DBG_N VOL | Max | 22 | p. 26 |
| 0.4 | Ω | VCONN switch RDSON RSW_CCx | Typ | 22 | p. 22 |
| 0.4 / — | V | GPIO/ORIENT VIL / VIH | Max | 22 | p. 26 |
| 0.4 / — | V | I2C VILI2C / VIHI2C | Max | 22 | p. 26 |
| 0.7 × VDD | V | GPIO/ORIENT, SRC/SNK VOH | Min | 22 | p. 26 |
| 0.8 | V | vSafe0V threshold | Max | 22 | p. 24 |
| 1 | kV | ESD CDM, all pins | Limit | 7 | p. 20 |
| 1.0 | Ω | VCONN switch RDSON RSW_CCx | Max | 22 | p. 22 |
| 1.8 | V | I2C pull-up supply VDDEXT (Note 15: between 1.71 V and VDD) | Min | 19 | p. 26 |
| 2.18 | V | Dead-battery pull-down voltage VUFPDB | Max | 22 | p. 22 |
| 2.4 | V | VCONN valid threshold | Typ | 22 | p. 8, p. 23 |
| 2.7 | V | VDDGOOD (switch from VBUS to VDD power) | Min | 18 | p. 25 |
| 2.7 | V | VCONN supply | Min | 19 | p. 20 |
| 2.8 | V | VDD (typ 3.3); 2.8 V is functional only, electrical specs need ≥ 3.0 V (Note 8) | Min | 19 | p. 20 |
| 3.0 | V | VDDGOOD (switch from VBUS to VDD power) | Max | 18 | p. 25 |
| 3.0 | V | LDO output VV3P3 | Min | 22 | p. 25 |
| 3.5 | V | VBUS_VAL threshold vVBUSthr | Min | 22 | p. 24 |
| 3.6 | V | I2C pull-up supply VDDEXT (Note 15: between 1.71 V and VDD) | Max | 19 | p. 26 |
| 3.6 | V | LDO output VV3P3 | Max | 22 | p. 25 |
| 4 | kΩ | Bleed discharge RBLEED | Min | 22 | p. 25 |
| 4 | µs | CC debounce tTCPCfilter | Min | 22 | p. 23 |
| 4 / 2 | kV | ESD HBM, connector pins (VBUS, CCx) / others | Limit | 7 | p. 20 |
| 4.0 | V | VBUS (typ 5.0) | Min | 19 | p. 20 |
| 4.0 | V | VBUS_VAL threshold vVBUSthr | Max | 22 | p. 24 |
| 4.6 | kΩ | Rd pull-down RDEVICE | Min | 22 | p. 22–23 |
| 5.1 | kΩ | Rd pull-down RDEVICE | Typ | 22 | p. 22–23 |
| 5.5 | V | VCONN supply | Max | 19 | p. 20 |
| 5.5 | V | VDD (typ 3.3); 2.8 V is functional only, electrical specs need ≥ 3.0 V (Note 8) | Max | 19 | p. 20 |
| 5.6 | kΩ | Rd pull-down RDEVICE | Max | 22 | p. 22–23 |
| 6 / 7 | µA | Standby current, unattached sink / DRP or source | Typ | 13 | p. 21 |
| 7 | kΩ | Bleed discharge RBLEED | Max | 22 | p. 25 |
| 10 | µA | Disable current IDISABLE | Max | 22 | p. 21 |
| 10 / 20 | µA | Standby current, unattached sink / DRP or source | Max | 13 | p. 21 |
| 21.5 | V | VBUS (typ 5.0) | Max | 19 | p. 20 |
| 25 | pF | CC receiver capacitance cReceiver | Typ | 22 | p. 21 |
| 25 / ±2 | mV / % | VBUS ADC LSB / accuracy | Typ | 22 | p. 24 |
| 30 | mA | LDO output current ILDO_MAX | Min | 11 | p. 25 |
| 33 | Ω | BMC zDriver | Min | 22 | p. 21 |
| 64 / 166 / 304 | µA | Rp current, default / 1.5 A / 3 A | Min | 22 | p. 22 |
| 75 | Ω | BMC zDriver | Max | 22 | p. 21 |
| 80 / 180 / 330 | µA | Rp current, default / 1.5 A / 3 A | Typ | 22 | p. 22 |
| +85 | °C | Ambient temperature, FUSB307BMPX | Max | 19 | p. 3, p. 20 |
| 96 / 194 / 356 | µA | Rp current, default / 1.5 A / 3 A | Max | 22 | p. 22 |
| 100 | ms | tCCDebounce | Min | 22 | p. 23 |
| +105 | °C | Ambient temperature, FUSB307BVMPX (automotive) | Max | 19 | p. 3, p. 20 |
| 126 | kΩ | zOPEN | Min | 22 | p. 23 |
| 145 / 10 | °C | VCONN switch thermal off / hysteresis | Typ | 20 | p. 25 |
| +150 | °C | Junction temperature | Limit | 7 | p. 20 |
| 150 | ms | tCCDebounce | Typ | 22 | p. 23 |
| 200 | ms | tCCDebounce | Max | 22 | p. 23 |
| +260 | °C | Lead temperature (soldering, 10 s) | Limit | 7 | p. 20 |
| 500 | µs | CC debounce tTCPCfilter | Max | 22 | p. 23 |
| 560 | mA | VCONN supply current | Max | 19 | p. 20 |
| 600 | mA | VCONN OCP limit | Min | 22 | p. 22, p. 52 |
| 800 | mA | VCONN OCP limit | Typ | 22 | p. 22, p. 52 |
| 1000 | kHz | I2C clock fSCL | Max | 22 | p. 27 |
| 1000 | mA | VCONN OCP limit | Max | 22 | p. 22, p. 52 |
| 1500 | ms | Watchdog THVWatchdog | Min | 22 | p. 17, p. 25 |
| 2000 | ms | Watchdog THVWatchdog | Max | 22 | p. 17, p. 25 |

## 6. Supply or power consumption, mode not stated by the source

Not yet extracted.

## 7. Absolute maximum ratings

| Parameter | Limit | Unit | Page |
|---|---|---|---|
| VDD | −0.5 to 6.0 | V | p. 20 |
| CC pins as host, device or DRP | −0.5 to 6.0 | V | p. 20 |
| VBUS | −0.5 to 28.0 | V | p. 20 |
| Storage temperature | −65 to +150 | °C | p. 20 |
| Junction temperature | +150 | °C | p. 20 |
| Lead temperature (soldering, 10 s) | +260 | °C | p. 20 |
| ESD HBM, connector pins (VBUS, CCx) / others | 4 / 2 | kV | p. 20 |
| ESD CDM, all pins | 1 | kV | p. 20 |

## 8. Pinout and pin description

Pin 1 is top-left in the top view on p. 1. The p. 4 "Top Through View" is the same device rotated 180°; the p. 4 bottom view is mirrored (p. 1, p. 4).

| Pad | Library pin | Datasheet name | Direction | Function | Page |
|---|---|---|---|---|---|
| 1 | CC1 | CC1 | I/O | Type-C configuration channel 1 | p. 1, p. 5 |
| 2 | VCONN | VCONN | Power switch input | Regulated input switched to the active CC pin as VCONN | p. 1, p. 5 |
| 3 | CC2 | CC2 | I/O | Type-C configuration channel 2 | p. 1, p. 5 |
| 4 | ORIENT_I2C_ADDR | ORIENT/I2C_ADDR | 3-state CMOS output (read at power-up) | I2C address select at power-up, then general-purpose/orientation output | p. 1, p. 5, p. 7 |
| 5 | LDO | LDO | LDO output | 3.3 V LDO output | p. 1, p. 5 |
| 6 | VBUS | VBUS | Power | VBUS attach/detach sense; LDO input in dead battery | p. 1, p. 5–6 |
| 7 | VDD | VDD | Power | Supply input | p. 1, p. 5 |
| 8 | DBG_N | DBG_N | Open-drain I/O | Debug accessory detection output | p. 1, p. 5 |
| 9 | GPIO2 | GPIO2 | 3-state CMOS I/O | GPIO 2; optional Fast Role Swap I/O | p. 1, p. 5, p. 53 |
| 10 | INT_N | INT_N | Open-drain output | Active-low interrupt | p. 1, p. 5 |
| 11 | SCL1_SDA2 | SCL1/SDA2 | Open-drain I/O | I2C SCL or SDA depending on address choice | p. 1, p. 5, p. 7 |
| 12 | SDA1_SCL2 | SDA1/SCL2 | Open-drain I/O | I2C SDA or SCL depending on address choice | p. 1, p. 5, p. 7 |
| 13 | SRC | SRC | CMOS output | External VBUS source switch enable, active high | p. 1, p. 5 |
| 14 | SNK | SNK | CMOS output | External VBUS sink switch enable, active high | p. 1, p. 5 |
| 15 | GND | GND | Ground | Ground | p. 1, p. 5 |
| 16 | GPIO1 | GPIO1 | 3-state CMOS I/O | GPIO 1 | p. 1, p. 5 |
| 17 | GND | GND (centre pad, unnumbered) | Ground | Labelled GND in the pin diagrams; pad 17 is the library's number | p. 1, p. 4 |

## 9. Diode/TVS reverse ratings

Not yet extracted.

## 10. Ordering codes and variant comparison

Not yet extracted.

## 11. Output current and inrush

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| LDO output current ILDO_MAX | 30 | | | mA | VDROP = 120 mV | p. 25 |

## 12. Strapping and boot mode

Not yet extracted.

## 13. Supply current, low-power modes

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| Standby current, unattached sink / DRP or source | | 6 / 7 | 10 / 20 | µA | | p. 21 |

## 14. Regulator output-voltage setting

Not yet extracted.

## 15. RF transmit

Not yet extracted.

## 16. Crystal and load capacitance

Not yet extracted.

## 17. Regulator external components

Not yet extracted.

## 18. Supply voltage

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VDDGOOD (switch from VBUS to VDD power) | 2.7 | | 3.0 | V | | p. 25 |

## 19. Recommended operating conditions

| Parameter | Min | Max | Unit | Page |
|---|---|---|---|---|
| VBUS (typ 5.0) | 4.0 | 21.5 | V | p. 20 |
| VDD (typ 3.3); 2.8 V is functional only, electrical specs need ≥ 3.0 V (Note 8) | 2.8 | 5.5 | V | p. 20 |
| VCONN supply | 2.7 | 5.5 | V | p. 20 |
| VCONN supply current | — | 560 | mA | p. 20 |
| Ambient temperature, FUSB307BMPX | −40 | +85 | °C | p. 3, p. 20 |
| Ambient temperature, FUSB307BVMPX (automotive) | −40 | +105 | °C | p. 3, p. 20 |
| I2C pull-up supply VDDEXT (Note 15: between 1.71 V and VDD) | 1.8 | 3.6 | V | p. 26 |

## 20. Thermal

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| VCONN switch thermal off / hysteresis | | 145 / 10 | | °C | | p. 25 |

## 21. Gaps

- **Lifecycle vs the library.** The library's `#[intent]` says "Legacy ... manufacturer document discontinued May 2026", and the package README calls the part "legacy". The source goes further: its watermark says "THIS DEVICE IS NOT AVAILABLE" (e.g. p. 3, p. 20). Both parts are still mapped to LCSC part numbers (C603073, C603074, in `lcsc_map.json`, not from the datasheet). Neither has a supplier binding. Whether stock exists is not established.

- **Library pin types vs Table 2.** `ORIENT_I2C_ADDR` is `bidirectional`; Table 2 calls it a "3-State CMOS Output" that "selects I2C Address on Power up" (p. 5), and p. 7 calls it "I2C_ADDR_GPO input". `INT_N` is `output`, `DBG_N` `bidirectional`, `SCL1_SDA2`/`SDA1_SCL2` `bidirectional`; the datasheet says these are open drain (p. 5). `VCONN` is `power_in` (datasheet: "Power Switch"), `LDO` `power_out`, `GND` `power_in`. None of these changes a pad.

- **`required` pins.** The library makes VCONN, LDO and ORIENT_I2C_ADDR required. The datasheet does not say whether VCONN may be left open in a port that never sources VCONN, or whether the LDO pin may be left unconnected (Figure 2 always fits 1 µF) (p. 3).

- **Exposed pad.** Table 2 has no row for the exposed pad; it is only drawn as "GND" in the pin diagrams (p. 1, p. 4, p. 5). That it must be soldered, and thermal resistance (θJA/θJC), MSL and via pattern, are not given.

- **Datasheet residue from sister parts.** Table 16 has "MUX_SEL" and "SRC_HV" pins (p. 26), STD_OUT_CFG controls "MUX_S0/MUX_S1 outputs" (p. 37), and flow charts mention "FUSB305" and SRC_HV (p. 9, p. 10, p. 13–14, p. 19); none of these pins exists on the 16-lead package (p. 1).

- **Internal contradictions.**
  - I2C pull-up range: 1.8–3.6 V in Table 16 vs "between 1.71 V and VDD" in Note 15 (p. 26).
  - I2C input thresholds: VILI2C 0.4 V and VIHI2C 1.2 V in Table 16 (p. 26) vs "VIL = 0.3VDD, VIH = 0.7VDD" in Figure 19 (p. 27).
  - Default VCONN current limit: "210.5 mA" when PWRCTRL.VCONN_PWR = 0 (p. 8) vs "Writing this bit has no function. Please use VCONN_OCP" (p. 39) and the 600–1000 mA OCP at reset (p. 22).
  - The orientation bit is PWRCTRL.ORIENT on p. 12 but TCPC_CTRL.ORIENT on pp. 8 and 38.
  - Rd threshold for "default" and "1.5 A" sourcing is the same 1.50–1.65 V (p. 23).

- **Pull-up values** for INT_N, DBG_N and I2C, and the pin 4 strap resistor value.

- **Power-on time** from VDD/VBUS valid to I2C ready.

- **Back-powering** through I2C or GPIO pins when VDD is off; Table 16 gives only an "Off Input Leakage" of ±5 µA at VDD = 0 for GPIO/ORIENT (p. 26).

## 22. Usage notes

The FUSB307B is an I2C-controlled USB Type-C Port Controller compliant with the USB-PD Interface Specification Rev 1.0 Ver 1.2 (TCPCI) and USB-PD Rev 3.0 Ver 1.1, with Type-C Rev 1.3 detection, a 3 W VCONN switch, a 10-bit VBUS ADC, SRC/SNK switch-control outputs, two GPIOs and four selectable I2C addresses (p. 1). A TCPM runs PD policy; the chip handles GoodCRC, retries and Hard Reset itself (p. 1, p. 12). Its internal LDO, fed from VBUS, can power the TCPM in dead battery (p. 6). The MPX part is rated −40 to 85 °C and the VMPX part, automotive, −40 to 105 °C (p. 3). Rev. 7 of the datasheet is "Document Discontinued" (14 May 2026) (p. 56) and its pages carry the watermark "DISCONTINUED — THIS DEVICE IS NOT AVAILABLE. PLEASE CONTACT YOUR onsemi REPRESENTATIVE FOR INFORMATION" (e.g. p. 3, p. 20). Do not choose it for new designs, nor as a passive CC monitor, because it presents Rd unpowered and auto-acknowledges messages (p. 5, p. 12).

**Other electrical characteristics.**

| Parameter | Min | Typ | Max | Unit | Conditions | Page |
|---|---|---|---|---|---|---|
| 7-bit I2C address, pin 4 low, pin 11 = SCL, pin 12 = SDA | | 0x50 | | — | bits 7:1 = 1010000 | p. 7 |
| 7-bit I2C address, pin 4 high, pin 11 = SCL, pin 12 = SDA | | 0x51 | | — | bits 7:1 = 1010001 | p. 7 |
| 7-bit I2C address, pin 4 low, pin 11 = SDA, pin 12 = SCL | | 0x52 | | — | bits 7:1 = 1010010 | p. 7 |
| 7-bit I2C address, pin 4 high, pin 11 = SDA, pin 12 = SCL | | 0x53 | | — | bits 7:1 = 1010011; pin 4 read at power-up via pull-up/pull-down | p. 5, p. 7 |
| I2C clock fSCL | 0 | | 1000 | kHz | Fast Mode Plus | p. 27 |
| I2C VILI2C / VIHI2C | | | 0.4 / — | V | VIH min 1.2 V; VDD 3.0–5.5 V | p. 26 |
| I2C VOL | 0 | | 0.36 | V | 2 mA sink | p. 26 |
| INT_N, DBG_N VOL | | | 0.4 | V | IOL = 4 mA | p. 26 |
| GPIO/ORIENT VIL / VIH | | | 0.4 / — | V | VIH min 1.2 V | p. 26 |
| GPIO/ORIENT, SRC/SNK VOH | 0.7 × VDD | | | V | IOH = −2 mA | p. 26 |
| GPIO/ORIENT, SRC/SNK VOL | | | 0.4 | V | IOL = 4 mA | p. 26 |
| Disable current IDISABLE | | | 10 | µA | ROLECTRL = 0x0F | p. 21 |
| Rp current, default / 1.5 A / 3 A | 64 / 166 / 304 | 80 / 180 / 330 | 96 / 194 / 356 | µA | | p. 22 |
| Rd pull-down RDEVICE | 4.6 | 5.1 | 5.6 | kΩ | min/max only when powered (Note 12) | p. 22–23 |
| Dead-battery pull-down voltage VUFPDB | | | 2.18 | V | all DFP pull-up loads | p. 22 |
| zOPEN | 126 | | | kΩ | ROLECTRL = 0x0F | p. 23 |
| VCONN switch RDSON RSW_CCx | | 0.4 | 1.0 | Ω | | p. 22 |
| VCONN OCP limit | 600 | 800 | 1000 | mA | VCONN_OCP = 0x0F (reset value) | p. 22, p. 52 |
| VCONN valid threshold | | 2.4 | | V | | p. 8, p. 23 |
| CC receiver capacitance cReceiver | | 25 | | pF | Note 11 | p. 21 |
| BMC zDriver | 33 | | 75 | Ω | 750 kHz, 220 pF load | p. 21 |
| VBUS ADC LSB / accuracy | | 25 / ±2 | | mV / % | ±5 % at 85–105 °C | p. 24 |
| VBUS_VAL threshold vVBUSthr | 3.5 | | 4.0 | V | VDD > VDDGOOD; VMPX max 4.05 V | p. 24 |
| vSafe0V threshold | | | 0.8 | V | | p. 24 |
| Bleed discharge RBLEED | 4 | | 7 | kΩ | VBUS 4.0–21.5 V | p. 25 |
| LDO output VV3P3 | 3.0 | | 3.6 | V | VDD < VDDGOOD, VBUS 4.0–21.5 V | p. 25 |
| CC debounce tTCPCfilter | 4 | | 500 | µs | | p. 23 |
| tCCDebounce | 100 | 150 | 200 | ms | | p. 23 |
| Watchdog THVWatchdog | 1500 | | 2000 | ms | when TCPC_CTRL.EN_WATCHDOG = 1 | p. 17, p. 25 |

**Typical application.**

- Figure 2: 1 µF on VDD, 10 µF on VCONN, 1 µF on LDO (which feeds the TCPM VDD), 220 pF from CC1 and from CC2 to GND, 1 µF 25 V on connector VBUS and 10 µF 25 V on the sink rail; SRC and SNK drive FPF2895 load switches (p. 3).

- Pin 4 takes a pull-up or pull-down resistor at power-up (Figure 2 shows a resistor to GND, and pin 4 also drives the FUSB340 mux select) (p. 3, p. 7). Pins 11/12 are routed to SCL/SDA according to Table 3 (p. 7).

- I2C pull-ups go to 1.8–3.6 V and, per Note 15, no higher than VDD (p. 26). INT_N and DBG_N are open drain (p. 5), so they need external pull-ups; the datasheet gives no resistor value, and Figure 2 draws none (p. 3).

- Reset defaults: ROLECTRL = 0x4A when powered normally (DRP = 1, CC1/CC2 = Rd) and 0x0A in dead battery (Rd/Rd) (p. 38). Toggling starts only on COMMAND.LOOK4CON (p. 5, p. 38). RXDETECT = 0x00, so nothing is received until the TCPM enables it (p. 10, p. 29). PWRCTRL = 0x60, EN_VCONN = 0 (p. 39). ALERTMSKL = 0xFF (p. 28). GPIOs reset to high-Z with input buffers disabled (p. 52–53). VCONN_OCP = 0x0F (800 mA range, maximum) (p. 52).

- INT_N asserts after power-up or SW_RES; the TCPM clears interrupts by writing 1 (p. 7).

- Dead battery: VBUS powers the LDO and the chip enables the sink path when attached to any source; once VDD exceeds VDDGOOD the LDO is bypassed (p. 6).

**Pitfalls.**

- Designing it in: the datasheet watermark says "THIS DEVICE IS NOT AVAILABLE" (e.g. p. 3, p. 20) and Rev. 7 is "Document Discontinued" (p. 56).

- Expecting a fixed address: four addresses depend on both the pin 4 level at power-up and which of pins 11/12 is SCL (p. 7). Hard-strapping pin 4 to a rail fights its later output role (p. 5).

- Pulling I2C up to VDD = 5 V: VDDEXT is limited to 1.8–3.6 V (p. 26).

- Treating the part as passive: Rd is presented unpowered (p. 5), ROLECTRL resets to Rd/Rd (p. 38), and once RXDETECT is enabled it auto-sends GoodCRC within tTransmit (p. 10, p. 12).

- Running VDD between 2.8 and 3.0 V: functional only; all electrical specs need ≥ 3.0 V (p. 20).

- Assuming 105 °C for FUSB307BMPX: only FUSB307BVMPX is rated to 105 °C (p. 3, p. 20).

- Exposing CC to VBUS: CC is rated 6.0 V absolute maximum (p. 20); there is no VCONN or I/O absolute-maximum row.

- Relying on OCP for the 560 mA VCONN rating: the reset OCP trips at 600–1000 mA (p. 20, p. 22); lower VCONN_OCP (p. 52).

- Loading the LDO beyond the TCPM: it is specified for ≥ 30 mA (p. 25).
