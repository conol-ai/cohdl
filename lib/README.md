# `lib/` — the libraries that ship with the compiler

Every bare-name child here is a package **family dir** (RFC-029): either a
package itself (`cohdl.toml` + `src/`) or a container of side-by-side
versions in arbitrarily-named subdirectories that each are one. Manufacturer
scopes use `lib/@scope/name/`. Nothing is path-privileged — `lib/std/`
resolves by exactly the rule `lib/passive/` does.

The [CERN comparison](../docs/library/cern-793/README.md) lists the 793
order codes added from the December 2026 review, their public CoHDL names
and the remaining release checks. Later registers cover
[62 more orders](../docs/library/cern-62/),
[93 TE Connectivity resistors](../docs/library/cern-te/),
[40 Littelfuse protection parts](../docs/library/cern-littelfuse/),
[eight Coilcraft reel options](../docs/library/cern-coilcraft/)
and [thirteen Bourns and Ohmite orders](../docs/library/cern-bourns-ohmite/).

A dependency name resolves through `<project>/deps/<name>`, then
`<lib>/<name>`, then the RFC-030 cache (`~/.cohdl/registry`). The compiler
finds this directory by walking up from its own executable (then the current
directory) for a `lib/` that offers at least one readable package.

`std` is deliberately core-traits-only. Devices, purchasable parts, pads, and
footprints live in focused packages:

| Package | Representative source path | Owns |
|---|---|---|
| `std` | unqualified prelude traits such as `IC` and `Connector` | universal component contracts only |
| `passive` | `passive::MLCC` | generated chip resistors, MLCCs, chip inductors, lands, and passive helper circuits |
| [`film-capacitor`](film-capacitor/README.md) | `film_capacitor::MKP4F044706F00KSSD` | WIMA, TDK and KEMET radial film capacitors and Vishay DC-link capacitors, two- and four-wire lands, Panasonic ECHU chips and seated body envelopes |
| [`electrolytic-capacitor`](electrolytic-capacitor/README.md) | `electrolytic_capacitor::C_MAL213666102E3` | Rubycon ZLJ and Vishay 136 RVI polarized radial capacitors, plated lands and seated can envelopes |
| `polymer-capacitor` | `polymer_capacitor::KemetT520`, `polymer_capacitor::KemetT521`, `polymer_capacitor::KemetT527` | polarized polymer tantalum capacitors, wraparound and facedown reflow lands |
| `resistor-network` | `resistor_network::RN_BOURNS_4816P_2_103LF` | Bourns 4816P and CAY16, Panasonic EXB38V and Vishay Foil Resistors SMN networks and lands |
| `trimmer` | `trimmer::RV_BOURNS_3314G_1_101E` | Bourns 3314G single-turn, Bourns 3006P, 3059Y, 3223W, 3224G/J/W/X, 3266P/W, 3296P/W/X/Y/Z and Vishay Sfernice TSM4YL multiturn trimmers, top- and side-adjust lands, and the `Trimmer` trait |
| `qfn` | `qfn::ESPRESSIF_QFN56_0P4_7B` | QFN, DFN, and SON lands; each part binding still requires package-specific qualification |
| `qfp` | `qfp::QFP50P900X900X160_48N` | audited QFP package land patterns, separated from manufacturer component libraries |
| `bga` | `bga::BGA64C50P8X8_500X500X60N` | audited BGA package land patterns with exact populated-ball maps |
| `csp` | `csp::KICAD_ST_WLCSP_49_DIE448` | attributed chip-scale package lands with exact populated-ball maps |
| `soic` | `soic::SOIC8P127X790X216N` | audited SOIC and TSSOP package land patterns |
| `sot` | `sot::TI_DRL0005A_4220753E`, `sot::TI_DBV0005A_R005_NSMD`, `sot::TI_DBV0006A_R005_NSMD`, `sot::TI_DBV0006A_R005_NSMD_REF110` (TI drawing frame), `sot::ON_318BQ`, `sot::ON_419A_02`, `sot::ON_419BL`, `sot::DI_SOT26_DS35095`, `sot::DI_SOT26_DS33458`, `sot::MCH_OT5_C04_2091A` (Microchip drawing frame), `sot::SOT3P190X290X130N`, `sot::SOT3P150X450X250N`, `sot::SOT3P130X200X125N`, `sot::SOT4P230X651X351N` | reusable SOT-5X3/SOT-23/SOT-89/SOT-323/SOT-223 land patterns for new parts (W4 assembler frame except TI DRL5, TI DBV5/6, Microchip OT, ON_* and DI_SOT26_*); the SOT-89 tab is pad 2, the SOT-223 tab is pad 4; `transistor::FP_JSCJ_SOT23` remains for existing users |
| `sod` | `sod::SOD3716X135N`, `sod::SOD2613X110N`, `sod::SODFL3818X120N`, `sod::SOD1608X70N` | reusable SOD-123/SOD-323/SOD-123FL/SOD-523 land patterns for new parts (W4); `diode::FP_D_SOD_123` remains for existing users, and `diode::FP_D_SOD_123W` (Nexperia CFP3) is a different body |
| `son` | `son::TI_NGD0006A_LDE06A`, `son::TI_DRV0006A` | SON / WSON lands shared by parts of more than one package; `qfn` keeps the SON lands it already owns |
| `dip` | `dip::DIP4P254X762X460N` | through-hole DIP land patterns; the 4-lead 300 mil land follows KiCad's generic DIP-4 footprint, since the part's sheet publishes a land only for its SMT gullwing ordering code |
| `do214` | `do214::DIOM5026X241N`, `do214::DIOM5336X265N`, `do214::DIOM7959X261N`, `do214::FP_DO221AC_SMAF` | reusable DO-214 (SMA/SMB/SMC) and SMAF land patterns for new parts (W4) |
| `connectors` | `connectors::headers::micro_fit_3::MOLEX_43045_0612` | DF40 board pairs, microSD and FFC/FPC sockets, spring contacts, PH headers, SSW sockets and other board connectors |
| `usb` | `usb::connectors::type_c::USB_C_HRO_TYPE_C_31_M_12` | USB connectors (power-only, vertical and horizontal Type-C, Micro-B) and controllers |
| `esd` | `esd::ESD_USBLC6`, `esd::ESD_USBLC6_2P6`, `esd::ESD_H5VL10B`, `esd::TVS_SMBJ6V0CA` | ESD protection devices and bidirectional TVS diodes |
| `diode` | `diode::TVS_LITTELFUSE_SMCJ28CA`, `diode::TVS_LITTELFUSE_1_5KE10A`, `diode::D_1N4148W`, `diode::SCHOTTKY_SS34`, `diode::TVS_VISHAY_SMBJ30A`, `diode::TVS_VISHAY_SMBJ30CA` | discrete diodes and the SMBJ TVS family, unidirectional and bidirectional as separate devices |
| `dac` | `dac::AD5330BRU`, `dac::AD5340BRU` | parallel voltage-output DACs on dedicated ADI RU lands in `soic` |
| `eeprom` | `eeprom::MCH24AA02E48T_I_OT`, `eeprom::MCH24AA16T_E_OT` | serial EEPROMs on `sot::MCH_OT5_C04_2091A` |
| `flash` | `flash::FLASH_W25Q32`, `flash::FLASH_W25Q128JVSIQ`, `flash::FLASH_W25Q128JVPIQ` | nonvolatile NOR flash memories |
| `ldo` | `ldo::LDO_AP2112K_1_8TRG1`, `ldo::LDO_LP2992ILD_5_0_NOPB`, `ldo::LDO_TPS73001DBVT`, `ldo::LDO_AP2112K_3V3`, `ldo::LDO_RT9193_15PB`, `ldo::LDO_LP5912_3V3`, `ldo::LDO_TLV75533PDRVR`, `ldo::ADP150AUJZ_3V3_R7`, `ldo::MIC5219_3V3YM5`, `ldo::LDO_LD3985M33R` | low-dropout regulators, including the TI LP5912 and TLV755P families on `son::TI_DRV0006A` |
| `led` | `led::LED_RED_0603` | discrete/addressable LEDs and their traits |
| `gate-driver` | `gate_driver::DRV_ZXGD3005E6TA`, `gate_driver::DRV_ZXGD3003E6TA`, `gate_driver::DRV_UCC27518AQDBVRQ1`, `gate_driver::DRV_UCC27519AQDBVRQ1`, `gate_driver::DRV_UCC27533DBVT`, `gate_driver::DRV_UCC27536DBVR`, `gate_driver::DRV_UCC27537DBVR` | MOSFET and IGBT gate drivers with split or single outputs |
| `mosfet` | `mosfet::FET_DMG1012T` | discrete MOSFETs |
| `fuse` | `fuse::FUSE_451_1A`, `fuse::FUSE_LITTELFUSE_015401_5DRT` | board-mount fuses, 154 holders with installed elements and the `Fuse` trait |
| `common-mode-choke` | `common_mode_choke::CMC_744220` | two-winding common-mode line filters (WE-SL2, pending source and model review) |
| `transistor` | `transistor::BJT_JSCJ_S8050_J3Y`, `transistor::FET_BSS138` | discrete bipolar transistors and the onsemi BSS138 small-signal MOSFET (on `sot::SOT3P190X290X130N`) |
| `osc` | `osc::XTAL_8M`, `osc::XTAL_40MHZ`, `osc::LFSPXO018036` | crystals and IQD CFPS-72 and CFPS-73 clock oscillators |
| `opto` | `opto::OPTO_SHARP_PC817X1NSZ1B` | photocouplers and their isolated input-output devices, one device per output type rather than per current transfer ratio band |
| `mic` | `mic::MIC_ICS43434` | microphones and the `Microphone` trait |
| `audio-amp` | `audio_amp::AMP_NS4168` | audio power amplifiers with verified land patterns |
| `adc` | `adc::ADS1281IPW` | analog-to-digital converters |
| `io-expander` | `io_expander::TCA6416APWR`, `io_expander::TCA9535PWR`, `io_expander::TCA9539PWR` | I2C and SMBus port expanders on the shared TI PW24 land |
| `clock-buffer` | `clock_buffer::CDCLVC1112PW` | clock distribution buffers |
| `jtag` | `jtag::SCANSTA112VS` | JTAG scan multiplexers for design maintenance |
| `lvds` | `lvds::SN65LVDS1D`, `lvds::SN65LVDS2D`, `lvds::SN65LVDS1DBVT`, `lvds::SN65LVDS2DBVR`, `lvds::DS90LV011ATMF_NOPB` | differential line drivers and receivers |
| `dcdc` | `dcdc::DCDC_JW5033S`, `dcdc::DCDC_LMR36520ADDAR`, `dcdc::TPS53126PW` | DC/DC regulators and controllers, TRACO Power and Murata modules, and TI power modules. See [assembly notes](dcdc/docs/README.md). |
| [`voltage-reference`](voltage-reference/README.md) | `voltage_reference::REF192FSZ` | precision voltage references, including ADI REF19x grades in narrow SOIC-8 |
| `analog-switch` | `analog_switch::SW_74V1G66STR`, `analog_switch::SN74AUC1G66DBVR` | bilateral analog switches |
| `current-sense` | `current_sense::INA193AMDBVREP`, `current_sense::SENSE_INA240A1D`, `current_sense::SENSE_INA194AIDBVT`, `current_sense::PMON_INA226AIDGST`, `current_sense::SENSE_LMP8645HVMKE_NOPB` | analog and I2C shunt monitors |
| `supervisor` | `supervisor::LTC1728ES5_3_3`, `supervisor::LTC1728ES5_2_5`, `supervisor::TPS3700DDCR` | triple supply supervisors and window detectors, including ADM6316BX46, TPS3702CX, TPS3808G, TPS3828-50 and LM3724 on five- and six-lead SOT lands |
| `timer` | `timer::TPL5010DDCT`, `timer::TPL5110DDCR` | wake timer with watchdog and active-low MOSFET gate timer on the shared supervisor DDC land |
| `op-amp` | `op_amp::OPA333AIDBVR`, `op_amp::OPA333AIDBVT`, `op_amp::PGA280AIPW` | operational and instrumentation amplifiers on verified land patterns |
| `logic` | `logic::SN74LVC1G240DBVT`, `logic::SN74LVC1G32DBVR`, `logic::SN74LVC1G32DRLR`, `logic::NC7SZ08P5X`, `logic::BUFFER_SN74AHCT1G125`, `logic::ADG3301BKSZ_REEL7` | logic gates, buffers and bidirectional translators |
| `temperature-sensor` | `temperature_sensor::AD7415ARTZ_0REEL7` | digital temperature sensors |
| `antenna` | `antenna::ANT_2450AT18B100E` | RF antennas with verified terminal lands and layout guidance |
| `misc` | `misc::TEST_POINT_ROUND_1MM`, `misc::MOUNTING_HOLE_M2_NPTH`, `misc::MOUNTING_HOLE_M2_PTH` | reusable PCB fabrication primitives with explicit electrical semantics |
| `cellular` | `cellular::CELL_AIR780E`, `cellular::CELL_AIR780EG` | 4G/LTE cellular module devices with verified 109-pin LGA land patterns |
| `esim` | `esim::ESIM_MFF2_TRUPHONE` | eUICC (eSIM) devices with datasheet-verified pin maps |
| `load-switch` | `load_switch::LOADSW_SGM2554`, `load_switch::LOADSW_TPS22918DBVR`, `load_switch::LOADSW_MT9700N`, `load_switch::LOADSW_TPS2553DBVR`, `load_switch::LOADSW_TPS2553DRVR` | power-distribution load switches with verified land patterns |
| `@ti/dcdc` | `ti_dcdc::controllers::multiphase::CTRL_TPS59650` | TI DC/DC controllers and the TI-specific land patterns they use (`ti_dcdc::TI_RSL_S_PVQFN_N48`) |
| `@ti/logic` | `ti_logic::LS_SN74LVC8T245PWR`, `ti_logic::LS_SN74LVCC3245ADW` | TI logic and dual-supply level translators |
| `@ti/power-switch` | `ti_power_switch::EFUSE_TPS259823ONRGET`, `ti_power_switch::EFUSE_TPS26630RGER`, `ti_power_switch::EFUSE_TPS26620DRCR` | TI protected power paths and eFuses (TPS25982, TPS2663x and TPS2662x families) with their TI land patterns |
| `@st/stm32` | `st_stm32::STM32F103C8Tx`, `st_stm32::MCU_STM32F103C8T6`, `st_stm32::MCU_STM32F072CBT6` | Generated ST-source-backed STM32 device catalog plus source-joined exact parts with attributed dependency-owned fabrication geometry |
| `@espressif/esp32` | `espressif_esp32::ESP32_C3`, `espressif_esp32::ESP32_C6_WROOM_1_N8`, `espressif_esp32::chips::s3::ESP32_S3R8` | Pinned-source generated ESP32-lineage SoCs and modules, exact MPN parts, and vendor module land patterns |
| `@contrib/imu` | `contrib_imu::IMU_BHI260AP`, `contrib_imu::IMU_LSM6DS3TR_C` | community-contributed IMU devices and audited public part bindings |
| `@contrib/charger` | `contrib_charger::CHARGER_SGM41562B` | community-contributed battery charger / power-path devices and parts |
| `@contrib/env` | `contrib_env::ENV_BME280` | community-contributed environmental sensor devices and parts |
| `@contrib/fuel-gauge` | `contrib_fuel_gauge::FGAUGE_CW2015CHBD` | community-contributed battery fuel-gauge devices and audited public part bindings |
| `@sifli/sf32` | `sifli_sf32::MCU_SF32LB52EUB6`, `sifli_sf32::MCU_SF32LB52GUC6` | SiFli SF32LB52X device and qualified EUB6/GUC6 package bindings |
| `@contrib/io-expander` | `contrib_io_expander::IOEXP_XL9555` | community-contributed I2C/SMBus I/O expander variants and a public TSSOP24 binding with an independently derived land pattern |
| `@gigadevice/gd32` | `gigadevice_gd32::MCU_GD32E230F8P6TR`, `gigadevice_gd32::MCU_GD32F303CBT6` | GigaDevice package-specific MCU models and exact TSSOP20/LQFP48 parts; source and land qualification in package docs |
| `@wch/ch32` | `wch_ch32::MCU_CH32V003F4P6`, `wch_ch32::MCU_CH32V203C8T6` | WCH RISC-V MCU models and exact TSSOP20/LQFP48 parts with nominal generic lands; assembly qualification documented |
| `@xinyuan/cw32` | `xinyuan_cw32::MCU_CW32L010F8P6` | Wuhan Xinyuan CW32L010 Cortex-M0+ model and exact TSSOP20 part on an attributed generic KiCad land; QFN20 and SOP16 variants deferred |
| `@raspberrypi/mcu` | `raspberrypi_mcu::RP2350A_QFN60` | Raspberry Pi microcontrollers |
| `@richtek/dcdc` | `richtek_dcdc::buck_boost::rt6150b::BUCKBOOST_RT6150B` | Richtek DC/DC converters |

SOD and DO-214 diode lands (SMAF included) share one numbering convention:
**the cathode (the band end) is pad 1, at -x**, and the anode is pad 2 at
+x, in CoHDL's board frame (+y down, top view, origin at the package centre),
with `polarity_marker cathode_pin 1 shape band` outboard of pad 1. It is the
convention of `diode::FP_D_SOD_123` and `diode::FP_D_SOD_123W`; every `sod`
and `do214` land follows it, and so does a new land for these outlines.
Bidirectional parts carry no band on the body but reuse the same land.

Scoped manifest names are quoted (`"@ti/dcdc"`, `"@raspberrypi/mcu"`); their
CoHDL package namespace is normalized (`ti_dcdc`, `raspberrypi_mcu`).
Focused footprint dependencies such as `qfn`, `qfp`, and `bga` travel through
the transitive package closure. A root design repeats one of those pins only
when it intentionally uses RFC-029's root-pin authority to choose its version.

Existing projects can use the
[std 0.3 migration table](../docs/std-0.3-migration.md) to replace former
std paths with their new package-qualified paths.

To add an official library: create `lib/<name>/` (or
`lib/@scope/<name>/`) with a `cohdl.toml` whose `[package] name` matches the
path and whose `[package] version` is an exact `X.Y.Z`, put its sources under
`src/`, and publish that package directory with `tools/publish_package.py`
(below). Projects pin it under `[dependencies]` like any other package. The
resolver needs no change.

Publish with the wrapper, not with bare `cohdl publish`:

```sh
(cd registry && npm ci)                    # once: the mesh converter
cohdl login                                # once: the publish token
python3 -I tools/publish_package.py lib/<name>
```

The wrapper runs `cohdl publish`. It then generates and uploads a mesh
for every 3D body the version ships (`registry/tools/gen-meshes.mjs
--upload`). Last, it verifies the result from outside the registry: each
body's STEP is hashed from the published tarball, and `/api/model-mesh`
must serve a GLB whose `X-Source-Sha256` and recorded source hash both
equal it. Lands with a written no-body reason, pending lands and lands
with no model expect no mesh and are not counted. The wrapper exits
non-zero and names every land left without its mesh. It never reads or
prints the token; `gen-meshes` reads it from `COHDL_TOKEN` or the
`cohdl login` credentials. **A publish is not finished until the wrapper
exits 0.** A body without a mesh shows "No mesh has been generated" and
looks like a bug, which is why this is not optional.

`python3 -I tools/publish_package.py --verify-only` publishes nothing and
audits the newest version of every package the registry lists. Add
`NAME[@X.Y.Z]` to check particular packages, or `--all-versions` to check
every version. If a check fails after the publish itself succeeded, rerun
`node registry/tools/gen-meshes.mjs --upload NAME@X.Y.Z`
and then verify. Never publish again to fix it: the version already exists,
and its tar must not change.

Two rules the layout enforces by being what it is: a package's version comes
only from its manifest (a directory name that spells a version is
convention), and a released version's content is immutable — changing it
under the same version is a hard `E1103` against every `cohdl.lock` that
pinned it.

Additional community-contributed packages:

| Package | Representative source path | Owns |
|---|---|---|
| `@contrib/haptic` | `contrib_haptic::HAPTIC_AW86224` | community-contributed haptic / vibration driver devices and parts |
| `@contrib/analog-switch` | `contrib_analog_switch::SW_RS2257XH` | community-contributed analog switch / multiplexer devices and parts |
| `@contrib/comparator` | `contrib_comparator::COMP_TLV9022DR`, `contrib_comparator::COMP_TLV9032DR`, `contrib_comparator::COMP_TLV3202AIDR` | community-contributed dual comparators with exact SOIC-8 parts and manufacturer land patterns |
| `@contrib/current-sense` | `contrib_current_sense::SENSE_INA240A3D` | community-contributed current-sense amplifiers with exact SOIC-8 parts and manufacturer land patterns |
| `@contrib/rs485` | `contrib_rs485::TRX_SN75176BDR` | community-contributed RS-485 and RS-422 bus transceivers with exact SOIC-8 parts and manufacturer land patterns |
| `@contrib/power-monitor` | `contrib_power_monitor::PMON_INA226AIDGSR`, `contrib_power_monitor::PMON_INA228AIDGSR` | community-contributed digital power monitors with exact VSSOP-10 parts and the manufacturer's own land pattern |
| `@contrib/led-driver` | `contrib_led_driver::LEDDRV_AW21009` | community-contributed LED driver devices and parts |
| `@contrib/keyscan` | `contrib_keyscan::KEYSCAN_TCA8418` | community-contributed keypad / keyboard scanner devices and parts |
| `@contrib/rtc` | `contrib_rtc::RTC_PCF85063AT` | community-contributed real-time clock devices and parts |
| `@contrib/gnss` | `contrib_gnss::GNSS_L76K`, `contrib_gnss::GNSS_MIA_M10Q` | community-contributed GNSS modules with public manufacturer-land-pattern bindings |
| `@contrib/ldo` | `contrib_ldo::LDO_ETA5060V330S8F`, `contrib_ldo::LDO_RT9080_33_ZQFN`, `contrib_ldo::LDO_XC6206P182MR` | community-contributed low-dropout regulators with exact-manufacturer and independently derived lands, respectively |
| `@contrib/usb-uart` | `contrib_usb_uart::CH343P` | community-contributed USB-to-UART device model; CH343P part binding quarantined |
| `@contrib/audio-amp` | `contrib_audio_amp::AMP_MAX98357A`, `contrib_audio_amp::AMP_NS4150B` | community-contributed audio amplifiers with public exact-manufacturer and independently derived lands, respectively |
| `@contrib/pmu` | `contrib_pmu::AXP2101` | community-contributed PMU device model; AXP2101 part binding quarantined |
| `@contrib/lora` | `contrib_lora::LORA_SX1262` | community-contributed LoRa transceiver devices and parts |
| `@contrib/nfc` | `contrib_nfc::NFC_ST25R3916` | community-contributed NFC reader/IC devices and parts |
| `@contrib/display` | `contrib_display::H0216F002AM` | community-contributed display module interface; part binding quarantined |
| `@contrib/display` (CO5300) | `contrib_display::CO5300` | AMOLED driver IC (COF, device-only) |
| `@contrib/display` (CST9220) | `contrib_display::CST9220` | capacitive touch IC (device-only) |
| `@contrib/esd` | `contrib_esd::ESD_GBLC05C`, `contrib_esd::ESD_ULC0511C` | community-contributed ESD protection / TVS devices and public parts |
| `@contrib/level-shifter` | `contrib_level_shifter::LS_RS0104` | community-contributed voltage translators; all four RS0104 order codes have public package-specific bindings |
| `@contrib/ir-emitter` | `contrib_ir_emitter::IR_VSMY14940` | community-contributed infrared emitting diode devices and parts |
| `@contrib/mic` | `contrib_mic::MMICT3902_00_012` | TDK/InvenSense T3902 PDM microphone with manufacturer annular land and segmented stencil |
| `@contrib/sd-card` | `contrib_sd_card::CONN_MICROSD` | community-contributed SD/MicroSD card connector devices and parts |

## Audited part-binding status

Here, *quarantined* has a precise meaning: the logical `pub device` remains
available, but there is deliberately no `pub part`, so a design cannot select
an orderable component or emit an unqualified footprint by accident.

The current audit promoted these bindings using manufacturer-recommended PCB
lands directly. This list describes the new work, not every already-qualified
part in `lib/`.

| Public part | Exact orderable identity | Land-pattern evidence |
|---|---|---|
| `contrib_imu::IMU_BHI260AP` | Bosch Sensortec `BHI260AP` | Bosch Figure 37, including its eight paired inner-ring copper chamfers and 50 um mask frame |
| `sifli_sf32::MCU_SF32LB52EUB6` | SiFli `SF32LB52EUB6` | SiFli Figure 5-2 package envelope plus the pinned official footprint generator, including segmented paste, repeated exposed-pad copper, and 16 thermal vias |
| `contrib_gnss::GNSS_L76K` | Quectel `L76K` | Quectel hardware-manual recommended 18-LCC land |
| `contrib_gnss::GNSS_MIA_M10Q` | u-blox `MIA-M10Q-00B` | u-blox integration-manual copper, mask, and paste dimensions |
| `contrib_ldo::LDO_RT9080_33_ZQFN` | Richtek `RT9080-33GQZ` | Richtek section 20.2 asymmetric ZQFN land, including four inner chamfers and the isolated SGND diamond |
| `contrib_rtc::RTC_PCF85063ATL` | NXP `PCF85063ATL/1,118` | NXP Figure 37 reflow footprint, including mask clearance and the isolated-paddle paste deposit |
| `contrib_audio_amp::AMP_MAX98357A` | Analog Devices `MAX98357AETE+` | Analog Devices land pattern 90-0031 rev C |
| `passive::IND_4U7_WPN201610U` | Sunlord `WPN201610U4R7MT` | Sunlord WPN-series recommended 2016 land |
| `osc::XTAL_48MHZ` | Hosonic `E1SB48E001G00E` | Hosonic E1SB recommended land; SiFli-certified 22 ohm maximum ESR selection |
| `fuse::FUSE_BOURNS_SF_0603F050_2` | Bourns `SF-0603F050-2` | Fast-acting chip fuse, 500 mA, 50 VDC |
| `passive::R_LVK25R005FER` | Ohmite `LVK25R005FER` | Four-terminal current shunt, 5 mΩ ±1%, 2 W at 70 °C |
| `passive::IND_BOURNS_SRR1260_221K` | Bourns `SRR1260-221K` | Shielded power inductor, 220 µH at 1 kHz |
| `passive::IND_BOURNS_SDR0302_4R7ML` | Bourns `SDR0302-4R7ML` | Unshielded power inductor, 4.7 µH at 100 kHz |
| `passive::IND_COILCRAFT_DO3316P_223MLD` | Coilcraft `DO3316P-223MLD` | Unshielded power inductor, 22 µH at 100 kHz, winding start on pad 1 |
| `passive::IND_COILCRAFT_0805CS_151XGLC` | Coilcraft `0805CS-151XGLC` | 0805CS recommended land, 150 nH at 100 MHz |
| `passive::IND_COILCRAFT_0805CS_470XGLC` | Coilcraft `0805CS-470XGLC` | 0805CS recommended land, 47 nH at 200 MHz |
| `passive::IND_COILCRAFT_0402DC_15NXGRW` | Coilcraft `0402DC-15NXGRW` | 0402DC recommended land, 15 nH at 250 MHz |
| `passive::IND_EPCOS_<MPN>` | [Four EPCOS B82498F codes](passive/docs/epcos_b82498f.evidence.md) | SIMID 0805-F recommended land, 47 nH, 150 nH, 330 nH and 2.2 µH |
| `passive::IND_VISHAY_IHLP2525CZER1R0M01` | [Vishay Dale IHLP-2525CZ-01](passive/docs/vishay_ihlp2525cz_01.evidence.md) | 1 µH, ER reel, typical minimum layout |
| `passive::IND_WE_TI_<MPN>` | [Wurth Elektronik 744772022 and 744772033](passive/docs/we_ti_8095.evidence.md) | 2.2 and 3.3 µH, radial 8095, check insertion fit |
| `passive::IND_BOURNS_CV201210_330K` | Bourns `CV201210-330K` | CV201210 recommended land, 33 µH |
| `passive::R_<MPN>` | [20 Panasonic and Vishay orders](passive/docs/README.md) | ERJ3EK, D/CRCW e3, WSL shunts and horizontal bulk CPF3 with [forming and thermal constraints](passive/docs/vishay_cpf3.evidence.md) |
| `passive::R_TT_W21_<code>JI`, `passive::R_TT_W21_<code>FI`, `passive::R_TT_W23_<code>JI` | [8 TT Welwyn orders](passive/docs/tt_w21_w23.evidence.md) | Commercial 3 W and 10.5 W at 25 °C, local horizontal forms requiring fit and cooling checks |
| `passive::R_TT_W22_<code>JI`, `passive::R_TT_W24_<code>JI` | [28 TT Welwyn orders](passive/docs/tt_w20.evidence.md) | Commercial 7 W and 14 W at 25 °C, local horizontal forms requiring fit and cooling checks |
| `passive::R_<MPN>` | [29 Vishay Draloric CRCW-HP e3 codes](passive/docs/vishay_crcwhp.evidence.md) | HP reflow lands for 0603, 0805, 1206 and 2512, including one 0805 link |
| `passive::R_<MPN>` | [11 Vishay CRCW2512 and 6 WSL2512 order codes](passive/docs/vishay_2512.evidence.md) | CRCW reflow and two resistance-dependent WSL lands |
| `passive::IND_2N0_COILCRAFT_0402DC` | Coilcraft `0402DC-2N0XJRW` | 0402DC manufacturer land; 2.0 nH high-Q supply/RF selection |
| `passive::IND_3N0_COILCRAFT_0402DC` | Coilcraft `0402DC-3N0XJRW` | 0402DC manufacturer land; 3.0 nH high-Q RF selection |
| `transistor::BJT_JSCJ_S8050_J3Y` | JSCJ `S8050 J3Y(RANGE:200-350)` | Exact B/E/C pinout and manufacturer SOT-23 land |
| `osc::XTAL_32K768` | Abracon `ABS07-32.768KHZ-9-T` | Abracon ABS07 recommended land |

The following are also public part bindings with exact manufacturer identity
and pin assignment, but their lands are independent nominal-density
derivations from complete component dimensions rather than manufacturer PCB
recommendations. A board fabricator and assembler must qualify these lands
for the intended copper, mask, stencil, placement, and reflow process.

| Public part | Derivation status and production caveat |
|---|---|
| `contrib_io_expander::IOEXP_XL9555` | TSSOP24 land derived from Xinluda's complete lead tolerances; 0.23 mm adjacent copper clearance |
| `contrib_ldo::LDO_XC6206P182MR` | SOT-23 land derived from Torex's component envelope; it is not a Torex-recommended PCB pattern |
| `contrib_audio_amp::AMP_NS4150B` | MSOP-8 land derived with stated IPC-7351 goals; requires support for its 0.20 mm minimum copper gap |
| `contrib_esd::ESD_ULC0511C` | DFN1006DN land derived with stated IPC-7351 goals; requires explicit fabrication approval for its 0.15 mm opposing-land gap |
| `contrib_level_shifter::LS_RS0104_QFN14` | QFN3.5x3.5-14L land independently derived from Run-IC package tolerances |
| `contrib_level_shifter::LS_RS0104_QFN12_2X2` | QFN2x2-12L land independently derived from Run-IC package tolerances |
| `contrib_level_shifter::LS_RS0104_QFN12_2X1P7` | QFN2x1.7-12L land independently derived from Run-IC package tolerances |
| `load_switch::LOADSW_MT9700N` | SOT-23-5 land is the nominal generic KiCad MO-178 land, not an Aerosemi recommendation; requires assembler qualification |

These devices remain quarantined:

| Device | Why no public part exists | Evidence needed to release it |
|---|---|---|
| `contrib_usb_uart::CH343P` | WCH publishes component dimensions, but not a PCB land/stencil pattern or a complete tolerance set suitable for a defensible derivation; the former inferred exposed pad was the wrong size. | Manufacturer land/paste data or complete package tolerances supporting an auditable derivation |
| `contrib_pmu::AXP2101` | The public data sheet gives only the QFN5x5 component outline, not the PCB copper and paste pattern. | Manufacturer land/stencil data or another authoritative package source |
| `contrib_lora::HPD16A` | The series sheet lacks both a frequency-specific orderable identity and a recommended PCB land. | Exact module order code plus its recommended host-board land |
| `contrib_lora::HPB16B3` | The official LilyGO schematic establishes the 12-pin order only; module geometry, land pattern, supply limits, and internal-radio specification are unpublished. It is not the 16-pin HPD16A. | Standalone module electrical/mechanical specification and recommended land |
| `contrib_display::H0216F002AM` | The module sheet ambiguously names two 31-contact connector codes and supplies no board-side land, anchors, mating orientation, or keep-out. | An official drawing that identifies the actual board-side mate and its recommended PCB land |
| `contrib_display::CO5300` | This is a chip-on-film display driver bonded inside the panel, not a PCB-mounted component. | None expected; board designs should instantiate a qualified display module instead |
| `contrib_display::CST9220` | Only the module-exposed touch interface is public; the bare-controller package data are NDA-only. | Public bare-device pinout, exact orderable identity, package drawing, and recommended land |
