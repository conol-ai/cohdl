# voltage-reference 0.1.0

Analog Devices REF19x series references in 8-lead narrow SOIC (R-8).
Use CoHDL 0.11.0 or later with the local candidate packages. Pin
`voltage-reference = "0.1.0"` in the consumer's dependencies.
The source namespace is `voltage_reference`.

| Part | Nominal output | Initial error at 25 °C | Max TC, −40 to +85 °C |
|---|---:|---:|---:|
| `REF191ES` | 2.048 V | ±2 mV | 5 ppm/°C |
| `REF192FSZ` | 2.500 V | ±5 mV | 10 ppm/°C |
| `REF195FSZ` | 5.000 V | ±5 mV | 10 ppm/°C |
| `REF196GSZ` | 3.300 V | ±10 mV | 25 ppm/°C |
| `REF198FSZ` | 4.096 V | ±5 mV | 10 ppm/°C |

Read the [no-load test conditions and headroom limits](docs/adi-ref19x.evidence.md)
before choosing the supply. D001 checks a 15 V ceiling. It cannot check
dropout, solder shift, sleep state, decoupling or the resulting accuracy.

## Connection example

Inside a design with a 1 µF output capacitor `c` and separate input bypassing,

```cohdl
inst ref1: voltage_reference::REF192FSZ
net VIN [5V]: ref1.VS, ref1.SLEEP
net GND [gnd]: ref1.GND, c.B
net VREF: ref1.OUTPUT, c.A
nc: ref1.TP1, ref1.TP5, ref1.NC7, ref1.NC8
```

Leave 1, 5, 7 and 8 individually open on every board. Pull SLEEP low
to disable the output. Tie it to VS for continuous operation.
The shared `soic::KICAD_SOIC_8_3_9X4_9MM_P1_27MM` land places pin 1
at lower left at zero rotation. Review the pin marker before assembly.

Review candidate only. No alternates or supplier mappings.
[Source and release limits](docs/README.md) include the REF193GS hold,
document review and the limits of the shared SOIC model.
