# Chip makers' QFN package outlines — evidence record

Source of the generated QFN bodies named below (RFC-035 library sweep), from `tools/model_data/pico_v3.json`. Figure 14, ESP32-PICO-V3 only. Values in mm are [min, nominal, max] unless scalar. This schema calls the table's c, D1 and E1 dimensions A3, D2 and E2 respectively. L1 is the inset of the outer ends. H and H1 define the diagonal truncation of the exposed pad.

## Documents

- Espressif: ESP32-PICO Series Datasheet v1.5; <https://documentation.espressif.com/esp32-pico_series_datasheet_en.pdf>, read and hashed, not vendored, SHA-256 `177eb1517274eea5056ce725951091ebe8e2bce1d8635f064081fdad1cec0918`. Read the table and all three rendered views. Pin 1 is at upper left in the top view.

## Facts used (mm, [min, typ, max]; null = not printed)

- `FP_ESP32_PICO_V3` (Espressif p. 56, Figure 14, ESP32-PICO-V3 Package): A [0.84, 0.94, 1.04], A1 [None, None, None], A3 c nominal, D [6.9, 7.0, 7.1], E [6.9, 7.0, 7.1], D2 [4.85, 4.95, 5.05], E2 [4.85, 4.95, 5.05], b [0.2, 0.25, 0.3], L [0.325, 0.4, 0.475], e 0.5. Pins 1..48, L1 = 0.075 nominal inset, b = 0.25 and L = 0.40. Pad 49 has nine PCB islands and sixteen vias under one exposed paddle with a 0.30 diagonal cut (H, H1) on the pin-1 corner. This is not the V3-02.
