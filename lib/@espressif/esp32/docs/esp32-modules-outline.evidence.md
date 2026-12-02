# Espressif module outlines — evidence record

Source of the generated module bodies in `../models/` named below (RFC-035 library sweep), from `tools/model_data/esp32_modules.json`. Module bodies from two manufacturer sources in one frame: the outline's position is the module rectangle on the fabrication layer of Espressif's own KiCad footprint for the module (kicad-libraries at d5b68fd), whose pads equal this land's (pad 1 checked); its size, the shield can's size and insets and the overall height are the module datasheet's Physical Dimensions drawing (an image, transcribed from the page rendered at 140 dpi; millimetres only). The outline rectangle must equal the datasheet's L x W. PDFs read and hashed, not vendored.

## Documents

- ESP32-MINI-1 & MINI-1U Datasheet v1.8: <https://www.espressif.com/sites/default/files/documentation/esp32-mini-1_datasheet_en.pdf>, served SHA-256 `a1a8d1c571ff339884d910035a193d1a6ca5c066cfec6fee0565064e51570292`.
- ESP32-PICO-MINI-02 & PICO-MINI-02U Datasheet v1.8: <https://www.espressif.com/sites/default/files/documentation/esp32-pico-mini-02_datasheet_en.pdf>, served SHA-256 `96087eb3e6c491a38c7ff3dee5206397fc9aa5795c46eaebeff24f7089d8f1b6`.
- ESP32-C6-MINI-1 & MINI-1U Datasheet v1.5: <https://www.espressif.com/sites/default/files/documentation/esp32-c6-mini-1_datasheet_en.pdf>, served SHA-256 `26691033f31cbebf623842c16624e61151b152533c13a850c091c8e858c510a2`.

## Lands

- `FP_ESP32_C6_MINI_1`: Figure 10-1 ESP32-C6-MINI-1 Physical Dimensions p. 41; outline [[-6.6, 6.6], [-8.3, 8.3]] (from `ESP32-C6-MINI-1`, SHA-256 `adbc103699e2b80dcbe9d583f379f12a85198d56bd4ff1e182d7e4965522e138`), L [13.0, 13.2, 13.399999999999999], W [16.400000000000002, 16.6, 16.8], H [2.25, 2.4, 2.55], substrate 0.8, shield 11.95 x 9.95 mm, 0.62 mm in from the right and bottom edges (top view).
- `FP_ESP32_MINI_1U`: Figure 12 ESP32-MINI-1U Physical Dimensions p. 41; outline [[-6.6, 6.6], [-6.75, 6.75]] (from `ESP32-MINI-1U`, SHA-256 `c77d49a3f1ad47ccab4f85b87de26657254c3c918e8f26c245988f8c21517056`), L [13.049999999999999, 13.2, 13.35], W [13.35, 13.5, 13.65], H [2.25, 2.4, 2.55], substrate 0.8, shield 12.25 x 12.55 mm, 0.48 mm in from the right and bottom edges (top view).
- `FP_ESP32_PICO_MINI_02`: Figure 11 ESP32-PICO-MINI-02 Physical Dimensions p. 42; outline [[-6.6, 6.6], [-11.0, 5.6]] (from `ESP32-PICO-MINI-02`, SHA-256 `b9e894877c59618b571e9e8ef77f4afe7fb50b2e207a4b6f56221635c109c136`), L [13.049999999999999, 13.2, 13.35], W [16.450000000000003, 16.6, 16.75], H [2.25, 2.4, 2.55], substrate 0.8, shield 11.95 x 9.95 mm, 0.62 mm in from the right and bottom edges (top view).
- `FP_ESP32_PICO_MINI_02U`: Figure 12 ESP32-PICO-MINI-02U Physical Dimensions p. 42; outline [[-6.6, 6.6], [-5.6, 5.6]] (from `ESP32-PICO-MINI-02U`, SHA-256 `61f524cc020dcb03cd919ecf1640496809b223a09192043e21ff7ef056564a8d`), L [13.049999999999999, 13.2, 13.35], W [11.049999999999999, 11.2, 11.35], H [2.25, 2.4, 2.55], substrate 0.8, shield 12.25 x 10.25 mm, 0.48 mm in from the right and bottom edges (top view).
