# Espressif chip QFN package drawings — evidence record

Source of the generated QFN bodies in `../models/` (RFC-035 library sweep), from `tools/model_data/espressif_qfn.json`. Values are [min, typ, max] in mm (null where the drawing prints a basic dimension only), transcribed from the Espressif chip datasheets' package drawings, which are images: each value was read from the drawing rendered at 150 dpi. The drawings print millimetres only, so no inch cross-check exists; each land is instead checked against its own copper (perimeter pad count, pitch e) and its name (body). The PDFs are read and hashed, not vendored.

## Documents

- ESP32 Series Datasheet v5.3: <https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf>, served SHA-256 `a7917e6b47528c9dcab06837a49d452e582751335797db879f1cf2d17cd29adf`.
- ESP32-C5 Series Datasheet v1.5: <https://www.espressif.com/sites/default/files/documentation/esp32-c5_datasheet_en.pdf>, served SHA-256 `e3cb7ad57b6fdf165ded30bdb75b4972c92fbe0a9159666eb553999032f1dc22`.
- ESP32-C6 Series Datasheet v1.6: <https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf>, served SHA-256 `c9bf7ece109859a93be2b4d780370478655a7830c0c171cea6670caf8ab3c339`.
- ESP32-H2 Series Datasheet v1.3: <https://www.espressif.com/sites/default/files/documentation/esp32-h2_datasheet_en.pdf>, served SHA-256 `c93da18527f397cdd2553c072a37f13bb8fba91950bd1cebc18a1be3361b8c9a`.
- ESP32-P4 Series Datasheet v0.7: <https://www.espressif.com/sites/default/files/documentation/esp32-p4_datasheet_en.pdf>, served SHA-256 `fb4f3e91cc2ac519ec08cdec3dac9cb62b546cf5402ead1c5b83595a21bb6bc6`.
- ESP8684 Series Datasheet v2.3: <https://www.espressif.com/sites/default/files/documentation/esp8684_datasheet_en.pdf>, served SHA-256 `5d5e6894fbcd9ab56e4b805369d1ffab53f3df3fae2863ba17b06963a57341f4`.
- ESP8685 Series Datasheet v1.7: <https://www.espressif.com/sites/default/files/documentation/esp8685_datasheet_en.pdf>, served SHA-256 `cba847d2447a845d2b149e04fcc45c209a97ab908cb32ec587a8566dbbf96655`.

## Facts used (mm, [min, typ, max]; null = basic dimension only)

- `ESPRESSIF_QFN104_0P35_10_E7P5_A` (ESP32-P4 Series Datasheet v0.7, Figure 6-1 QFN104 (10x10 mm) p. 93): A [0.8, 0.85, 0.9], A3 0.203 ref, D [None, 10.0, None], E [None, 10.0, None], D2 [7.4, 7.5, 7.6], E2 [7.4, 7.5, 7.6], b [0.13, 0.18, 0.23], L [0.3, 0.4, 0.5], e 0.35. The body size is printed as 10 BSC (a basic, exact dimension).
- `ESPRESSIF_QFN104_0P35_10_E7P5_B` (ESP32-P4 Series Datasheet v0.7, Figure 6-1 QFN104 (10x10 mm) p. 93): A [0.8, 0.85, 0.9], A3 0.203 ref, D [None, 10.0, None], E [None, 10.0, None], D2 [7.4, 7.5, 7.6], E2 [7.4, 7.5, 7.6], b [0.13, 0.18, 0.23], L [0.3, 0.4, 0.5], e 0.35. The body size is printed as 10 BSC (a basic, exact dimension).
- `ESPRESSIF_QFN24_0P5_4_E2P8` (ESP8684 Series Datasheet v2.3, Figure 8 QFN24 (4x4 mm) p. 53): A [0.8, 0.85, 0.9], A3 0.203 ref, D [None, 4.0, None], E [None, 4.0, None], D2 [2.7, 2.8, 2.9], E2 [2.7, 2.8, 2.9], b [0.2, 0.25, 0.3], L [0.2, 0.3, 0.4], e 0.5. The body size is printed as 4 BSC (a basic, exact dimension).
- `ESPRESSIF_QFN28_0P4_4` (ESP8685 Series Datasheet v1.7, Figure 7-1 QFN28 (4x4 mm) p. 59): A [0.8, 0.85, 0.9], A3 0.203 ref, D [None, 4.0, None], E [None, 4.0, None], D2 [2.6, 2.7, 2.8], E2 [2.6, 2.7, 2.8], b [0.15, 0.2, 0.25], L [0.25, 0.35, 0.45], e 0.4. The body size is printed as 4 BSC (a basic, exact dimension).
- `ESPRESSIF_QFN32_0P4_4_E2P8` (ESP32-H2 Series Datasheet v1.3, Figure 7-1 QFN32 (4x4 mm) p. 63): A [0.8, 0.85, 0.9], A3 0.203 ref, D [3.95, 4.0, 4.05], E [3.95, 4.0, 4.05], D2 [2.75, 2.8, 2.85], E2 [2.75, 2.8, 2.85], b [0.15, 0.2, 0.25], L [0.25, 0.3, 0.35], e 0.4.
- `ESPRESSIF_QFN40_0P4_5_E3P3` (ESP32-C6 Series Datasheet v1.6, Figure 7-1 QFN40 (5x5 mm) p. 77): A [0.8, 0.85, 0.9], A3 0.203 ref, D [4.95, 5.0, 5.05], E [4.95, 5.0, 5.05], D2 [3.25, 3.3, 3.35], E2 [3.25, 3.3, 3.35], b [0.15, 0.2, 0.25], L [0.35, 0.4, 0.45], e 0.4. The QFN40 drawing prints D/E, D2/E2, b and L as nominal +/- tolerance (5.000+/-0.050, 3.300+/-0.050, 0.200+/-0.050, 0.400+/-0.050) and A in its own MAX/NOM/MIN box.
- `ESPRESSIF_QFN48E_0P4_6` (ESP32 Series Datasheet v5.3, Figure 6-1 QFN48 (6x6 mm) p. 59): A [0.8, 0.85, 0.9], A3 0.203 ref, D [5.95, 6.0, 6.05], E [5.95, 6.0, 6.05], D2 [4.25, 4.3, 4.35], E2 [4.25, 4.3, 4.35], b [0.15, 0.2, 0.25], L [0.35, 0.4, 0.45], e 0.4.
- `ESPRESSIF_QFN48_0P4_6_E4P7` (ESP32-C5 Series Datasheet v1.5, Figure 7-1 QFN48 (6x6 mm) p. 88): A [0.8, 0.85, 0.9], A3 0.203 ref, D [5.95, 6.0, 6.05], E [5.95, 6.0, 6.05], D2 [4.65, 4.7, 4.75], E2 [4.65, 4.7, 4.75], b [0.15, 0.2, 0.25], L [0.3, 0.35, 0.4], e 0.4.
