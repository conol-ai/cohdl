# RFC-035 3D-body review log

One entry per review batch (`tools/model_data/review_batches.json`). A batch is signed by a person who rendered its board (`python3 -I tools/gen_review_board.py docs/design/rfc-035-review/<id>.json OUT_DIR`), looked at every body seated on its land in the renders, and then filled the four lines below. Each record's `- Reviewed:` line names its entry, and `tools/check_models.py --release` fails while that entry is unsigned. `tools/review_batches.py` writes this file and keeps whatever a person filled in; it never fills a line itself.

## ball-bga-1

- Batch: ST ball-grid packages (BGA, WLCSP) generated from ST's tables (21 lands)
- Board spec: `docs/design/rfc-035-review/ball-bga-1.json`
- Lands: `bga/BGA100C50P12X12_700X700X60N`, `bga/BGA64C50P8X8_500X500X60N`, `bga/KICAD_LFBGA_100_10X10MM_LAYOUT10X10_P0_8MM`, `bga/KICAD_LFBGA_144_10X10MM_LAYOUT12X12_P0_8MM`, `bga/KICAD_ST_TFBGA_169_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_ST_TFBGA_225_13X13MM_LAYOUT15X15_P0_8MM`, `bga/KICAD_ST_UFBGA_121_6X6MM_LAYOUT11X11_P0_5MM`, `bga/KICAD_ST_UFBGA_129_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_ST_UFBGA_59_5X5MM_LAYOUT8X8_P0_5MM`, `bga/KICAD_ST_UFBGA_81_5X5MM_LAYOUT9X9_P0_5MM`, `bga/KICAD_TFBGA_100_8X8MM_LAYOUT10X10_P0_8MM`, `bga/KICAD_TFBGA_216_13X13MM_LAYOUT15X15_P0_8MM`, `bga/KICAD_TFBGA_265_14X14MM_LAYOUT17X17_P0_8MM`, `bga/KICAD_TFBGA_64_5X5MM_LAYOUT8X8_P0_5MM`, `bga/KICAD_UFBGA_100_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_132_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_144_10X10MM_LAYOUT12X12_P0_8MM`, `bga/KICAD_UFBGA_144_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_169_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_UFBGA_201_10X10MM_LAYOUT15X15_P0_65MM`, `bga/KICAD_UFBGA_64_5X5MM_LAYOUT8X8_P0_5MM`
- What the signature covers: for the 21 ball- or land-grid lands here (`bga/BGA100C50P12X12_700X700X60N`, `bga/BGA64C50P8X8_500X500X60N`, `bga/KICAD_LFBGA_100_10X10MM_LAYOUT10X10_P0_8MM`, `bga/KICAD_LFBGA_144_10X10MM_LAYOUT12X12_P0_8MM`, `bga/KICAD_ST_TFBGA_169_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_ST_TFBGA_225_13X13MM_LAYOUT15X15_P0_8MM`, `bga/KICAD_ST_UFBGA_121_6X6MM_LAYOUT11X11_P0_5MM`, `bga/KICAD_ST_UFBGA_129_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_ST_UFBGA_59_5X5MM_LAYOUT8X8_P0_5MM`, `bga/KICAD_ST_UFBGA_81_5X5MM_LAYOUT9X9_P0_5MM`, `bga/KICAD_TFBGA_100_8X8MM_LAYOUT10X10_P0_8MM`, `bga/KICAD_TFBGA_216_13X13MM_LAYOUT15X15_P0_8MM`, `bga/KICAD_TFBGA_265_14X14MM_LAYOUT17X17_P0_8MM`, `bga/KICAD_TFBGA_64_5X5MM_LAYOUT8X8_P0_5MM`, `bga/KICAD_UFBGA_100_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_132_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_144_10X10MM_LAYOUT12X12_P0_8MM`, `bga/KICAD_UFBGA_144_7X7MM_LAYOUT12X12_P0_5MM`, `bga/KICAD_UFBGA_169_7X7MM_LAYOUT13X13_P0_5MM`, `bga/KICAD_UFBGA_201_10X10MM_LAYOUT15X15_P0_65MM`, `bga/KICAD_UFBGA_64_5X5MM_LAYOUT8X8_P0_5MM`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 0, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## ball-csp-1

- Batch: ST ball-grid packages (BGA, WLCSP) generated from ST's tables (61 lands)
- Board spec: `docs/design/rfc-035-review/ball-csp-1.json`
- Lands: `csp/KICAD_ST_WLCSP_100_4_437X4_456MM_LAYOUT10X10_P0_4MM`, `csp/KICAD_ST_WLCSP_100_4_4X4_38MM_LAYOUT10X10_P0_4MM_OFFCENTER`, `csp/KICAD_ST_WLCSP_100_DIE422`, `csp/KICAD_ST_WLCSP_100_DIE446`, `csp/KICAD_ST_WLCSP_100_DIE452`, `csp/KICAD_ST_WLCSP_100_DIE461`, `csp/KICAD_ST_WLCSP_101_3_86X3_79MM_LAYOUT11X19_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_115_3_73X4_15MM_LAYOUT11X21_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_115_4_63X4_15MM_LAYOUT21X11_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_12_1_7X1_42MM_LAYOUT4X6_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_132_4_57X4_37MM_LAYOUT12X11_P0_35MM`, `csp/KICAD_ST_WLCSP_143_DIE419`, `csp/KICAD_ST_WLCSP_143_DIE449`, `csp/KICAD_ST_WLCSP_144_DIE470`, `csp/KICAD_ST_WLCSP_150_5_38X5_47MM_LAYOUT13X23_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_168_DIE434`, `csp/KICAD_ST_WLCSP_180_DIE451`, `csp/KICAD_ST_WLCSP_18_1_86X2_14MM_LAYOUT7X5_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_208_5_38X5_47MM_LAYOUT26X16_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_208_5_8X5_6MM_LAYOUT26X16_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_25_2_33X2_24MM_LAYOUT5X5_P0_4MM`, `csp/KICAD_ST_WLCSP_25_2_3X2_48MM_LAYOUT5X5_P0_4MM`, `csp/KICAD_ST_WLCSP_25_DIE425`, `csp/KICAD_ST_WLCSP_25_DIE444`, `csp/KICAD_ST_WLCSP_25_DIE457`, `csp/KICAD_ST_WLCSP_27_2_34X2_55MM_LAYOUT9X6_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_36_2_58X3_07MM_LAYOUT6X6_P0_4MM`, `csp/KICAD_ST_WLCSP_36_DIE440`, `csp/KICAD_ST_WLCSP_36_DIE445`, `csp/KICAD_ST_WLCSP_41_2_98X2_76MM_LAYOUT13X7_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_42_2_93X2_82MM_LAYOUT12X7_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_49_3_15X3_13MM_LAYOUT7X7_P0_4MM`, `csp/KICAD_ST_WLCSP_49_3_3X3_38MM_LAYOUT7X7_P0_4MM_OFFCENTER`, `csp/KICAD_ST_WLCSP_49_DIE423`, `csp/KICAD_ST_WLCSP_49_DIE431`, `csp/KICAD_ST_WLCSP_49_DIE433`, `csp/KICAD_ST_WLCSP_49_DIE435`, `csp/KICAD_ST_WLCSP_49_DIE438`, `csp/KICAD_ST_WLCSP_49_DIE439`, `csp/KICAD_ST_WLCSP_49_DIE447`, `csp/KICAD_ST_WLCSP_49_DIE448`, `csp/KICAD_ST_WLCSP_52_3_09X3_15MM_LAYOUT13X8_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_63_DIE427`, `csp/KICAD_ST_WLCSP_64_3_56X3_52MM_LAYOUT8X8_P0_4MM`, `csp/KICAD_ST_WLCSP_64_DIE414`, `csp/KICAD_ST_WLCSP_64_DIE435`, `csp/KICAD_ST_WLCSP_64_DIE441`, `csp/KICAD_ST_WLCSP_64_DIE442`, `csp/KICAD_ST_WLCSP_64_DIE462`, `csp/KICAD_ST_WLCSP_66_DIE411`, `csp/KICAD_ST_WLCSP_66_DIE432`, `csp/KICAD_ST_WLCSP_72_3_38X3_38MM_LAYOUT16X9_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_72_DIE415`, `csp/KICAD_ST_WLCSP_81_4_02X4_27MM_LAYOUT9X9_P0_4MM`, `csp/KICAD_ST_WLCSP_81_4_36X4_07MM_LAYOUT9X9_P0_4MM`, `csp/KICAD_ST_WLCSP_81_DIE415`, `csp/KICAD_ST_WLCSP_81_DIE421`, `csp/KICAD_ST_WLCSP_81_DIE463`, `csp/KICAD_ST_WLCSP_90_4_2X3_95MM_LAYOUT18X10_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_90_DIE413`, `csp/KICAD_ST_WLCSP_99_4_42X3_77MM_LAYOUT11X9_P0_35MM`
- What the signature covers: for the 61 ball- or land-grid lands here (`csp/KICAD_ST_WLCSP_100_4_437X4_456MM_LAYOUT10X10_P0_4MM`, `csp/KICAD_ST_WLCSP_100_4_4X4_38MM_LAYOUT10X10_P0_4MM_OFFCENTER`, `csp/KICAD_ST_WLCSP_100_DIE422`, `csp/KICAD_ST_WLCSP_100_DIE446`, `csp/KICAD_ST_WLCSP_100_DIE452`, `csp/KICAD_ST_WLCSP_100_DIE461`, `csp/KICAD_ST_WLCSP_101_3_86X3_79MM_LAYOUT11X19_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_115_3_73X4_15MM_LAYOUT11X21_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_115_4_63X4_15MM_LAYOUT21X11_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_12_1_7X1_42MM_LAYOUT4X6_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_132_4_57X4_37MM_LAYOUT12X11_P0_35MM`, `csp/KICAD_ST_WLCSP_143_DIE419`, `csp/KICAD_ST_WLCSP_143_DIE449`, `csp/KICAD_ST_WLCSP_144_DIE470`, `csp/KICAD_ST_WLCSP_150_5_38X5_47MM_LAYOUT13X23_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_168_DIE434`, `csp/KICAD_ST_WLCSP_180_DIE451`, `csp/KICAD_ST_WLCSP_18_1_86X2_14MM_LAYOUT7X5_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_208_5_38X5_47MM_LAYOUT26X16_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_208_5_8X5_6MM_LAYOUT26X16_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_25_2_33X2_24MM_LAYOUT5X5_P0_4MM`, `csp/KICAD_ST_WLCSP_25_2_3X2_48MM_LAYOUT5X5_P0_4MM`, `csp/KICAD_ST_WLCSP_25_DIE425`, `csp/KICAD_ST_WLCSP_25_DIE444`, `csp/KICAD_ST_WLCSP_25_DIE457`, `csp/KICAD_ST_WLCSP_27_2_34X2_55MM_LAYOUT9X6_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_36_2_58X3_07MM_LAYOUT6X6_P0_4MM`, `csp/KICAD_ST_WLCSP_36_DIE440`, `csp/KICAD_ST_WLCSP_36_DIE445`, `csp/KICAD_ST_WLCSP_41_2_98X2_76MM_LAYOUT13X7_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_42_2_93X2_82MM_LAYOUT12X7_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_49_3_15X3_13MM_LAYOUT7X7_P0_4MM`, `csp/KICAD_ST_WLCSP_49_3_3X3_38MM_LAYOUT7X7_P0_4MM_OFFCENTER`, `csp/KICAD_ST_WLCSP_49_DIE423`, `csp/KICAD_ST_WLCSP_49_DIE431`, `csp/KICAD_ST_WLCSP_49_DIE433`, `csp/KICAD_ST_WLCSP_49_DIE435`, `csp/KICAD_ST_WLCSP_49_DIE438`, `csp/KICAD_ST_WLCSP_49_DIE439`, `csp/KICAD_ST_WLCSP_49_DIE447`, `csp/KICAD_ST_WLCSP_49_DIE448`, `csp/KICAD_ST_WLCSP_52_3_09X3_15MM_LAYOUT13X8_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_63_DIE427`, `csp/KICAD_ST_WLCSP_64_3_56X3_52MM_LAYOUT8X8_P0_4MM`, `csp/KICAD_ST_WLCSP_64_DIE414`, `csp/KICAD_ST_WLCSP_64_DIE435`, `csp/KICAD_ST_WLCSP_64_DIE441`, `csp/KICAD_ST_WLCSP_64_DIE442`, `csp/KICAD_ST_WLCSP_64_DIE462`, `csp/KICAD_ST_WLCSP_66_DIE411`, `csp/KICAD_ST_WLCSP_66_DIE432`, `csp/KICAD_ST_WLCSP_72_3_38X3_38MM_LAYOUT16X9_P0_35MM_STAGGER`, `csp/KICAD_ST_WLCSP_72_DIE415`, `csp/KICAD_ST_WLCSP_81_4_02X4_27MM_LAYOUT9X9_P0_4MM`, `csp/KICAD_ST_WLCSP_81_4_36X4_07MM_LAYOUT9X9_P0_4MM`, `csp/KICAD_ST_WLCSP_81_DIE415`, `csp/KICAD_ST_WLCSP_81_DIE421`, `csp/KICAD_ST_WLCSP_81_DIE463`, `csp/KICAD_ST_WLCSP_90_4_2X3_95MM_LAYOUT18X10_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_90_DIE413`, `csp/KICAD_ST_WLCSP_99_4_42X3_77MM_LAYOUT11X9_P0_35MM`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 0, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## chip-ball-1

- Batch: chip-scale ball and terminal grids from makers' outlines (6 lands)
- Board spec: `docs/design/rfc-035-review/chip-ball-1.json`
- Lands: `@contrib/charger/BGA9C50P3X3_152X152X60N`, `@contrib/haptic/BGA9C50P3X3_145X145X50N`, `@contrib/haptic/QFN9N40P137X137`, `dcdc/BGA6C35P2X3_75X110X44N`, `usb/BGA96C50P11X11_600X600X100N`, `usb/DSBGA9_YFP0009_C01`
- What the signature covers: for the 5 ball- or land-grid lands here (`@contrib/charger/BGA9C50P3X3_152X152X60N`, `@contrib/haptic/BGA9C50P3X3_145X145X50N`, `dcdc/BGA6C35P2X3_75X110X44N`, `usb/BGA96C50P11X11_600X600X100N`, `usb/DSBGA9_YFP0009_C01`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 1, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-1

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (25 lands)
- Board spec: `docs/design/rfc-035-review/connector-1.json`
- Lands: `@contrib/env/FP_Bosch_BME280_LGA8_2_5x2_5mm`, `@contrib/esd/QFN2N65P60X100`, `@contrib/gnss/FP_Quectel_L76K_18LCC_101x97mm`, `@contrib/gnss/FP_Ublox_MIA_M10Q_MLGA53_45x45mm`, `@contrib/imu/LGA44P40_360X410`, `connectors/FP_BAT_2P_2P5`, `connectors/FP_IPEX_MHF4`, `connectors/FP_MAG_4P`, `connectors/FP_Molex_43045_0212`, `connectors/FP_Molex_43045_0412`, `connectors/FP_Molex_43045_0612`, `connectors/FP_Socket_2x3_254_SMD`, `connectors/FP_XFCN_PZ127V_4P`, `diode/FP_D_SOD_123W`, `fuse/FP_LITTELFUSE_NANO2`, `led/FP_LED_0603_1608Metric`, `led/FP_LED_0603_1608Metric_WURTH`, `mic/FP_InvenSense_ICS_43434_6_3_5x2_65mm`, `osc/FP_Crystal_3225`, `osc/FP_Crystal_SMD_2016_4Pin_E1SB`, `osc/FP_Crystal_SMD_3215_2Pin_ABS07`, `passive/FP_AOTA_B201610S3R3`, `passive/FP_L_0806_2016Metric`, `passive/FP_L_LQH2MCN_2016Metric`, `passive/FP_L_WPN201610U_2016Metric`
- What the signature covers: for the 3 ball- or land-grid lands here (`@contrib/env/FP_Bosch_BME280_LGA8_2_5x2_5mm`, `@contrib/gnss/FP_Ublox_MIA_M10Q_MLGA53_45x45mm`, `@contrib/imu/LGA44P40_360X410`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 22, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## esp32-1

- Batch: Espressif modules measured from Espressif's own models, then generated (26 lands)
- Board spec: `docs/design/rfc-035-review/esp32-1.json`
- Lands: `@espressif/esp32/FP_ESP32_C3_MINI_1`, `@espressif/esp32/FP_ESP32_C3_MINI_1U`, `@espressif/esp32/FP_ESP32_C3_WROOM_02`, `@espressif/esp32/FP_ESP32_C3_WROOM_02U`, `@espressif/esp32/FP_ESP32_C5_WROOM_1`, `@espressif/esp32/FP_ESP32_C5_WROOM_1U`, `@espressif/esp32/FP_ESP32_C6_MINI_1U`, `@espressif/esp32/FP_ESP32_C6_WROOM_1`, `@espressif/esp32/FP_ESP32_C6_WROOM_1U`, `@espressif/esp32/FP_ESP32_H2_MINI_1`, `@espressif/esp32/FP_ESP32_H2_MINI_1U`, `@espressif/esp32/FP_ESP32_MINI_1`, `@espressif/esp32/FP_ESP32_S2_MINI_1`, `@espressif/esp32/FP_ESP32_S2_MINI_1U`, `@espressif/esp32/FP_ESP32_S2_SOLO`, `@espressif/esp32/FP_ESP32_S2_SOLO_2U`, `@espressif/esp32/FP_ESP32_S2_WROOM`, `@espressif/esp32/FP_ESP32_S2_WROVER`, `@espressif/esp32/FP_ESP32_S31_WROOM_3`, `@espressif/esp32/FP_ESP32_S3_MINI_1`, `@espressif/esp32/FP_ESP32_S3_MINI_1U`, `@espressif/esp32/FP_ESP32_S3_WROOM_1U`, `@espressif/esp32/FP_ESP32_WROOM_32UE`, `@espressif/esp32/FP_ESP32_WROVER_E`, `@espressif/esp32/FP_ESP8684_WROOM_02C`, `@espressif/esp32/FP_ESP8684_WROOM_02UC`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## header-1

- Batch: pin headers generated from Wurth drawings (2 lands)
- Board spec: `docs/design/rfc-035-review/header-1.json`
- Lands: `connectors/FP_Wurth_PHD_1x06_254`, `connectors/FP_Wurth_PHD_1x20_254`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## leaded-1

- Batch: leaded SO / SOT bodies generated from outline tables (23 lands)
- Board spec: `docs/design/rfc-035-review/leaded-1.json`
- Lands: `@contrib/analog-switch/FP_TI_DGS0010A`, `@contrib/analog-switch/SOT6P65X210X125N`, `@contrib/analog-switch/SOT6P95X290X160N`, `@contrib/io-expander/SOP24P65X640X120N`, `@contrib/rtc/SOIC8P127X600X175N`, `@contrib/rtc/SOP8P65X490X110N`, `audio-amp/FP_NS4168_ESOP8`, `dcdc/FP_JW5033S_SOT236`, `dcdc/TI_DDA0008B`, `esd/FP_SOT_23_6`, `ldo/SOT5P95X290X160N`, `load-switch/FP_TI_DBV0006A`, `logic/SOT5P95X300X145N`, `motor-driver/FP_TI_DRV8231A_DDA`, `sod/SODFL3818X120N`, `soic/KICAD_SOIC_8_3_9X4_9MM_P1_27MM`, `soic/KICAD_TSSOP_14_4_4X5MM_P0_65MM`, `soic/KICAD_TSSOP_20_4_4X6_5MM_P0_65MM`, `soic/SOP14P65X640X120N`, `soic/TI_D0008A_4214825C`, `soic/TSSOP24P65_TI_PW0024A`, `sot/SOT3P190X290X130N`, `transistor/FP_JSCJ_SOT23`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## module-1

- Batch: Espressif modules generated from datasheet drawings (4 lands)
- Board spec: `docs/design/rfc-035-review/module-1.json`
- Lands: `@espressif/esp32/FP_ESP32_C6_MINI_1`, `@espressif/esp32/FP_ESP32_MINI_1U`, `@espressif/esp32/FP_ESP32_PICO_MINI_02`, `@espressif/esp32/FP_ESP32_PICO_MINI_02U`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## qfn-1

- Batch: QFN / DFN / SON bodies generated from chip makers' outlines (32 lands)
- Board spec: `docs/design/rfc-035-review/qfn-1.json`
- Lands: `@contrib/analog-switch/FP_TI_RUT0012A`, `@contrib/audio-amp/QFN16N50P300X300_1EP123X123`, `@contrib/fuel-gauge/FP_CellWise_TDFN8_2X3`, `@contrib/keyscan/QFN24N50P400X400_1EP245X245`, `@contrib/ldo/FP_Richtek_ZQFN4L_1X1`, `@contrib/led-driver/QFN20N40P300X300_1EP170X170`, `@contrib/level-shifter/QFN12N40P200X170`, `@contrib/level-shifter/QFN12N40P200X200_1EP120X120`, `@contrib/level-shifter/QFN14N50P350X350_1EP200X150`, `@contrib/lora/QFN24N50P400X400_1EP270X270`, `@contrib/nfc/QFN32N50P500X500_1EP345X345`, `@contrib/rtc/FP_NXP_DFN2626_10_SOT1197_1`, `@sifli/sf32/FP_SiFli_SF32LB52X_QFN68L_7X7`, `@ti/dcdc/TI_RSL_S_PVQFN_N48`, `@ti/power-switch/TI_RGE0024H`, `@ti/power-switch/TI_RGE0024M`, `flash/FP_W25Q32RV_XSON8_2X3`, `qfn/ESPRESSIF_QFN104_0P35_10_E7P5_A`, `qfn/ESPRESSIF_QFN104_0P35_10_E7P5_B`, `qfn/ESPRESSIF_QFN24_0P5_4_E2P8`, `qfn/ESPRESSIF_QFN28_0P4_4`, `qfn/ESPRESSIF_QFN32_0P4_4_E2P8`, `qfn/ESPRESSIF_QFN40_0P4_5_E3P3`, `qfn/ESPRESSIF_QFN48E_0P4_6`, `qfn/ESPRESSIF_QFN48_0P4_6_E4P7`, `qfn/QFN10N50P250X250_1EP120X200`, `qfn/QFN60N40P700X700_1EP340X340`, `son/TI_DRV0006A`, `usb/HX2QFN16_SOT1883_1`, `usb/QFN14N50P250X250_1EP145X145`, `usb/ST_QFN24_EP_4X4`, `usb/WQFN16_510BS`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## qfp-1

- Batch: ST LQFP bodies generated from ST's tables (13 lands)
- Board spec: `docs/design/rfc-035-review/qfp-1.json`
- Lands: `qfp/KICAD_LQFP_100_14X14MM_P0_5MM`, `qfp/KICAD_LQFP_128_14X14MM_P0_4MM`, `qfp/KICAD_LQFP_144_20X20MM_P0_5MM`, `qfp/KICAD_LQFP_176_24X24MM_P0_5MM`, `qfp/KICAD_LQFP_208_28X28MM_P0_5MM`, `qfp/KICAD_LQFP_32_7X7MM_P0_8MM`, `qfp/KICAD_LQFP_48_7X7MM_P0_5MM`, `qfp/KICAD_LQFP_64_10X10MM_P0_5MM`, `qfp/KICAD_LQFP_80_12X12MM_P0_5MM`, `qfp/KICAD_LQFP_80_14X14MM_P0_65MM`, `qfp/QFP50P1200X1200X160_64N`, `qfp/QFP50P1600X1600X160_100N`, `qfp/QFP50P900X900X160_48N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## passive-kicad-1

- Batch: passive chip lands carrying KiCad files (hand-written records) (14 lands)
- Board spec: `docs/design/rfc-035-review/passive-kicad-1.json`
- Lands: `passive/CAPC_0201`, `passive/CAPC_0201_BC`, `passive/CAPC_0402`, `passive/CAPC_0603`, `passive/CAPC_0805`, `passive/CAPC_1206`, `passive/RESC_0201`, `passive/RESC_0402`, `passive/RESC_0603`, `passive/RESC_0805`, `passive/RESC_1206`, `passive/RESC_1210`, `passive/RESC_2010`, `passive/RESC_2512`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## vendor-kicad-1

- Batch: KiCad library files vendored where the datasheet range validates them (16 lands)
- Board spec: `docs/design/rfc-035-review/vendor-kicad-1.json`
- Lands: `@contrib/esd/FP_SOD323_2P5X1P25mm`, `@contrib/ldo/SOT5P95X290X160N`, `@ti/power-switch/TI_DRC0010J`, `antenna/FP_ANT_2450AT18B100E`, `diode/FP_D_SOD_123`, `do214/DIOM5026X241N`, `do214/DIOM5336X265N`, `do214/DIOM7959X261N`, `flash/FP_W25Q128JV_WSON8_6X5`, `qfn/ESPRESSIF_QFN32_0P5_5`, `qfn/ESPRESSIF_QFN32_0P5_5_E3P7X3P2`, `qfn/ESPRESSIF_QFN56_0P4_7B`, `sod/SOD1608X70N`, `sod/SOD2613X110N`, `sod/SOD3716X135N`, `soic/SOIC8P127X790X216N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-2

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (7 lands)
- Board spec: `docs/design/rfc-035-review/connector-2.json`
- Lands: `connectors/FP_HIROSE_UFL_R_SMT_1`, `connectors/FP_JAE_SF72S006`, `connectors/FP_LAILAN_FPC_CX01_31P0_3_GW`, `connectors/FP_LAILAN_PZ127_4P`, `switches/FP_XUNPU_TS_1088R`, `usb/FP_USB_C_GCT_USB4105`, `usb/FP_USB_C_Receptacle_HRO_TYPE_C_31_M_12`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## leaded-2

- Batch: leaded SO / SOT bodies generated from outline tables (2 lands)
- Board spec: `docs/design/rfc-035-review/leaded-2.json`
- Lands: `ldo/SOT5P95X290X145N`, `load-switch/FP_SGM2554_SOT235`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-3

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (7 lands)
- Board spec: `docs/design/rfc-035-review/connector-3.json`
- Lands: `@contrib/imu/LGA14P50_300X250X86N`, `esd/FP_Hongjiacheng_DFN1006_2L`, `esd/FP_X1SON_DPY_2`, `led/FP_NATIONSTAR_NCD0402R1`, `led/FP_XINGLIGHT_XL_1005UBC`, `passive/FP_COILCRAFT_0402DC`, `passive/FP_PANASONIC_OSCON_C6`
- What the signature covers: for the 1 ball- or land-grid lands here (`@contrib/imu/LGA14P50_300X250X86N`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 6, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## leaded-3

- Batch: leaded SO / SOT bodies generated from outline tables (2 lands)
- Board spec: `docs/design/rfc-035-review/leaded-3.json`
- Lands: `@contrib/ldo/FP_Microne_ME6211_SOT23_5`, `load-switch/FP_Aerosemi_SOT23_5`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-4

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-4.json`
- Lands: `connectors/FP_FPC10_0P5`, `connectors/FP_FPC24_0P5`, `connectors/FP_HIROSE_FH12_26S_0P5SH`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-5

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-5.json`
- Lands: `passive/FP_Murata_BLM15PD_1005Metric`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-6

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-6.json`
- Lands: `@contrib/ldo/FP_ETA_SOT89_5`, `@contrib/ldo/SOT3P190X290X160N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-7

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-7.json`
- Lands: `esim/FP_ESIM_MFF2_5x6mm`, `mic/FP_TDK_ICS40300`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-8

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-8.json`
- Lands: `@contrib/charger/FP_TI_DLH0010A`, `esd/FP_X2SON_DMY_3`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-9

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-9.json`
- Lands: `cellular/FP_Luat_AIR780E_LGA109_177x158mm`, `cellular/FP_T520_D`
- What the signature covers: for the 1 ball- or land-grid lands here (`cellular/FP_Luat_AIR780E_LGA109_177x158mm`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 1, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-10

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-10.json`
- Lands: `@contrib/mic/FP_TDK_T3902`, `@contrib/sd-card/FP_MicroSD_Wurth_693070010811`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## esp32-2

- Batch: Espressif modules measured from Espressif's own models, then generated (2 lands)
- Board spec: `docs/design/rfc-035-review/esp32-2.json`
- Lands: `@espressif/esp32/FP_ESP32_C5_MINI_1`, `@espressif/esp32/FP_ESP32_S3_WROOM_1`
- What the signature covers: for the 1 ball- or land-grid lands here (`@espressif/esp32/FP_ESP32_C5_MINI_1`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 1, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## module-2

- Batch: Espressif modules generated from datasheet drawings (2 lands)
- Board spec: `docs/design/rfc-035-review/module-2.json`
- Lands: `@espressif/esp32/FP_ESP32_WROOM_32E`, `@espressif/esp32/FP_ESP8685_WROOM_06`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## qfn-2

- Batch: QFN / DFN / SON bodies generated from chip makers' outlines (1 lands)
- Board spec: `docs/design/rfc-035-review/qfn-2.json`
- Lands: `@espressif/esp32/FP_ESP32_PICO_V3`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## ball-bga-2

- Batch: ST ball-grid packages (BGA, WLCSP) generated from ST's tables (1 lands)
- Board spec: `docs/design/rfc-035-review/ball-bga-2.json`
- Lands: `bga/KICAD_ST_UFBGA_73_5X5MM_LAYOUT9X9_P0_5MM`
- What the signature covers: for the 1 ball- or land-grid lands here (`bga/KICAD_ST_UFBGA_73_5X5MM_LAYOUT9X9_P0_5MM`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 0, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## ball-csp-2

- Batch: ST ball-grid packages (BGA, WLCSP) generated from ST's tables (9 lands)
- Board spec: `docs/design/rfc-035-review/ball-csp-2.json`
- Lands: `csp/KICAD_ST_WLCSP_104_DIE437`, `csp/KICAD_ST_WLCSP_156_4_96X4_64MM_LAYOUT13X12_P0_35MM`, `csp/KICAD_ST_WLCSP_20_1_94X2_4MM_LAYOUT4X5_P0_4MM`, `csp/KICAD_ST_WLCSP_36_DIE417`, `csp/KICAD_ST_WLCSP_36_DIE458`, `csp/KICAD_ST_WLCSP_56_3_38X3_38MM_LAYOUT14X8_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_64_DIE427`, `csp/KICAD_ST_WLCSP_64_DIE436`, `csp/KICAD_ST_WLCSP_80_3_5X3_27MM_LAYOUT10X16_P0_35MM_STAGGER_OFFCENTER`
- What the signature covers: for the 9 ball- or land-grid lands here (`csp/KICAD_ST_WLCSP_104_DIE437`, `csp/KICAD_ST_WLCSP_156_4_96X4_64MM_LAYOUT13X12_P0_35MM`, `csp/KICAD_ST_WLCSP_20_1_94X2_4MM_LAYOUT4X5_P0_4MM`, `csp/KICAD_ST_WLCSP_36_DIE417`, `csp/KICAD_ST_WLCSP_36_DIE458`, `csp/KICAD_ST_WLCSP_56_3_38X3_38MM_LAYOUT14X8_P0_4MM_STAGGER`, `csp/KICAD_ST_WLCSP_64_DIE427`, `csp/KICAD_ST_WLCSP_64_DIE436`, `csp/KICAD_ST_WLCSP_80_3_5X3_27MM_LAYOUT10X16_P0_35MM_STAGGER_OFFCENTER`), only that the body sits flat and centred over its land - their terminals are under the body and no rendered view shows them; terminal-on-pad is proven by the generator and `tools/check_models.py`. For the other 0, that the body is seated on its land.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-11

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (4 lands)
- Board spec: `docs/design/rfc-035-review/connector-11.json`
- Lands: `@contrib/audio-amp/SOP8P65X490X110N`, `mosfet/SOT3P100X160X80N`, `switches/FP_CK_PTS636SM25`, `switches/FP_MAX16054_THIN_SOT23_6`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-12

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-12.json`
- Lands: `@contrib/imu/WLP4C40P2X2_82X82X40N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-13

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-13.json`
- Lands: `led/FP_LED_SK6812MINI_E`, `osc/FP_Crystal_SMD_3225_4Pin_3_2x2_5mm`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## leaded-4

- Batch: leaded SO / SOT bodies generated from outline tables (2 lands)
- Board spec: `docs/design/rfc-035-review/leaded-4.json`
- Lands: `@contrib/power-monitor/FP_TI_DGS0010A`, `opto/SOP4P254X700X200N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## models-1

- Batch: gen_models (3 lands)
- Board spec: `docs/design/rfc-035-review/models-1.json`
- Lands: `dip/DIP4P254X762X460N`, `ntc/FP_Murata_NCP15_1005`, `ntc/FP_Vishay_NTCS0402`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## models-2

- Batch: gen_models (2 lands)
- Board spec: `docs/design/rfc-035-review/models-2.json`
- Lands: `dcdc/FP_TI_DBV0006A`, `dcdc/FP_TI_DDC0006A`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-14

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (4 lands)
- Board spec: `docs/design/rfc-035-review/connector-14.json`
- Lands: `connectors/FP_MICROSD_ATTEND_112A_TAAR_R03`, `usb/FP_USB_C_GCT_USB4120`, `usb/FP_USB_C_GCT_USB4135`, `usb/FP_USB_C_UJC_H_G_SMT_2_P6`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-15

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-15.json`
- Lands: `connectors/FP_SAMTEC_ZF5S_20_01_T_WT`, `connectors/FP_SAMTEC_ZF5S_40_01_T_WT`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-16

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-16.json`
- Lands: `connectors/FP_SAMTEC_ZF5S_10_01_T_WT`, `connectors/FP_SAMTEC_ZF5S_50_01_T_WT`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-17

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-17.json`
- Lands: `connectors/FP_SAMTEC_SEI_120_02_G_S_AT`, `connectors/FP_SAMTEC_SEI_125_02_G_S_AB`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-18

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-18.json`
- Lands: `connectors/FP_JST_B3B_PH_SM4_TB`, `connectors/FP_SAMTEC_SSW_107_01_L_S`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-19

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (4 lands)
- Board spec: `docs/design/rfc-035-review/connector-19.json`
- Lands: `connectors/FP_HIROSE_DF40C_2P0_40DS_0P4V`, `connectors/FP_HIROSE_DF40C_40DP_0P4V`, `connectors/FP_HIROSE_DF40C_40DS_0P4V`, `connectors/FP_HIROSE_DF40HC_4P0_40DS_0P4V`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-20

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-20.json`
- Lands: `connectors/FP_HIROSE_DF40C_60DP_0P4V`, `connectors/FP_HIROSE_DF40HC_3P0_80DS_0P4V`, `connectors/FP_HIROSE_DF40HC_4P0_60DS_0P4V`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-21

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-21.json`
- Lands: `connectors/FP_HIROSE_DF40C_2P0_70DS_0P4V`, `connectors/FP_HIROSE_DF40C_70DP_0P4V`, `connectors/FP_HIROSE_DF40HC_3P0_70DS_0P4V`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## leaded-5

- Batch: leaded SO / SOT bodies generated from outline tables (2 lands)
- Board spec: `docs/design/rfc-035-review/leaded-5.json`
- Lands: `ldo/SOT5P95X280X100N`, `logic/SOT6P65X210X110N`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-22

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-22.json`
- Lands: `connectors/FP_HIROSE_BM28B0P6_40DP_2_0P35V`, `connectors/FP_HIROSE_BM28B0P6_40DS_2_0P35V`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-23

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (7 lands)
- Board spec: `docs/design/rfc-035-review/connector-23.json`
- Lands: `connectors/FP_ERNI_SMC_064317`, `connectors/FP_ERNI_SMC_064318`, `connectors/FP_ERNI_SMC_064321`, `connectors/FP_ERNI_SMC_124044`, `connectors/FP_ERNI_SMC_154805`, `connectors/FP_ERNI_SMC_204763`, `connectors/FP_ERNI_SMC_354071`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-24

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (5 lands)
- Board spec: `docs/design/rfc-035-review/connector-24.json`
- Lands: `connectors/FP_HIROSE_FH26W_31S_0P3SHW`, `connectors/FP_HIROSE_FH34SRJ_40S_0P5SH`, `connectors/FP_HIROSE_FH43B_71S_0P2SHW`, `connectors/FP_HIROSE_FH48_40S_0P5SV`, `connectors/FP_HIROSE_FH58M_7S_0P25SHW`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-25

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (4 lands)
- Board spec: `docs/design/rfc-035-review/connector-25.json`
- Lands: `connectors/FP_PANASONIC_AXE560127`, `connectors/FP_PANASONIC_AXE660124`, `connectors/FP_PANASONIC_AYF333335`, `connectors/FP_PANASONIC_AYF534035`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-26

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-26.json`
- Lands: `connectors/FP_MOLEX_79109_1006`, `connectors/FP_MOLEX_79109_1009`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-27

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-27.json`
- Lands: `connectors/FP_MOLEX_52030_0629`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-28

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-28.json`
- Lands: `connectors/FP_MOLEX_5047540700`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-29

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (4 lands)
- Board spec: `docs/design/rfc-035-review/connector-29.json`
- Lands: `connectors/FP_MOLEX_2004850410`, `connectors/FP_MOLEX_2004850430`, `connectors/FP_MOLEX_2004850440`, `connectors/FP_MOLEX_2004850450`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-30

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-30.json`
- Lands: `connectors/FP_MOLEX_2004850680`, `connectors/FP_MOLEX_2004850710`, `connectors/FP_MOLEX_2004850780`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-31

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-31.json`
- Lands: `connectors/FP_MOLEX_505110_4091`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-32

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-32.json`
- Lands: `connectors/FP_ERNI_SMC_244836`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-33

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-33.json`
- Lands: `connectors/FP_MOLEX_78788_2014`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-34

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-34.json`
- Lands: `connectors/FP_MOLEX_52610_0871`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-35

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-35.json`
- Lands: `connectors/FP_TE_2_84953_0`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-36

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-36.json`
- Lands: `connectors/FP_MOLEX_52806_0910`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-37

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-37.json`
- Lands: `connectors/FP_HRS_DM3BT_DSF_PEJS`, `connectors/FP_HRS_DM3CS_SF`, `connectors/FP_MOLEX_502570_0893`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-38

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-38.json`
- Lands: `connectors/FP_TE_1761987_7`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-39

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-39.json`
- Lands: `connectors/FP_MILL_MAX_816_22_012_10_004101`, `connectors/FP_MILL_MAX_821_22_008_10_002101`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-40

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-40.json`
- Lands: `connectors/FP_GCT_DCJ200_10_A_K1_K`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-41

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-41.json`
- Lands: `connectors/FP_SWITCHCRAFT_L712RAS`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-42

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-42.json`
- Lands: `usb/FP_USB_C_MOLEX_216989_0001`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-43

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-43.json`
- Lands: `usb/FP_USB_C_MOLEX_1054500101`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-44

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-44.json`
- Lands: `usb/FP_USB_C_MOLEX_2012670005`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-45

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-45.json`
- Lands: `connectors/FP_WE_691709710308`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-46

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-46.json`
- Lands: `usb/FP_USB_C_AFCI_10132328_10011LF`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-47

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-47.json`
- Lands: `usb/FP_USB_C_WE_632723`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-48

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (3 lands)
- Board spec: `docs/design/rfc-035-review/connector-48.json`
- Lands: `connectors/FP_ERNI_SMC_254415`, `connectors/FP_ERNI_SMC_254587`, `connectors/FP_ERNI_SMC_254588`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-49

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-49.json`
- Lands: `connectors/FP_ERNI_SMC_154763`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-50

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-50.json`
- Lands: `connectors/FP_HIROSE_FH29DJ_80S_0P2SHW`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-51

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-51.json`
- Lands: `connectors/FP_STEWART_SS65100_038F`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-52

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-52.json`
- Lands: `connectors/FP_TE_2_1445091_3`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-53

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-53.json`
- Lands: `usb/FP_USB_C_AMPHENOL_MUSBRM5C1M0`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-54

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (2 lands)
- Board spec: `docs/design/rfc-035-review/connector-54.json`
- Lands: `connectors/FP_MOLEX_2203630800`, `connectors/FP_MOLEX_2203631200`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-55

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-55.json`
- Lands: `usb/FP_USB_C_KYCON_KUSBX_SL_CS1N14_B`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-56

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-56.json`
- Lands: `connectors/FP_MOLEX_47309_2651`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-57

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-57.json`
- Lands: `usb/FP_USB_C_TE_2479774_1`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-58

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-58.json`
- Lands: `usb/FP_USB_C_AFCI_10133476_10001LF`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-59

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-59.json`
- Lands: `usb/FP_USB_C_AMPHENOL_MUSBRM1C1M0`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-60

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-60.json`
- Lands: `usb/FP_USB_C_MOLEX_1054550101`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-61

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-61.json`
- Lands: `usb/FP_USB_C_SAME_SKY_UJ31_CH_3_MSMT_TR_67`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-62

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-62.json`
- Lands: `usb/FP_USB_C_AMPHENOL_12402076E512A`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-63

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-63.json`
- Lands: `connectors/FP_LEMO_ECP_2S_306_CLV_H15`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-64

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-64.json`
- Lands: `usb/FP_USB_C_TE_2345986_1`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-65

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-65.json`
- Lands: `led/FP_EVERLIGHT_17_21SURC`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED

## connector-66

- Batch: bodies drawn from makers' outline drawings (connectors, crystals, sensors, two-terminal parts) (1 lands)
- Board spec: `docs/design/rfc-035-review/connector-66.json`
- Lands: `osc/FP_ECS_ECX32_3225`
- What the signature covers: that each body is seated on its land, as the close views show.
- Head reviewed: TO BE FILLED
- Board images reviewed: TO BE FILLED
- Date: TO BE FILLED
- Signed: TO BE FILLED
