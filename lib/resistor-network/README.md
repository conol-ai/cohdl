# Resistor networks

Version 0.1.0 provides the Bourns 4816P in two circuits and the
four-element CAY16, Panasonic EXB38V and Vishay Foil Resistors SMN. Pin
`resistor-network = "0.1.0"` in the manifest. For example, instantiate
`inst pulls: resistor_network::RN_BOURNS_4816P_2_103LF` and connect
`pulls.COM` and `pulls.R1` through `pulls.R15`. Mark unused pins `nc`
explicitly. Each network takes one RN designator.

| Device | Passive terminals | Internal resistance |
|---|---|---|
| Bourns 4816P circuit 1 | A1…A8 on 1…8, B1…B8 on 16…9 | Eight isolated Ai–Bi pairs |
| Bourns 4816P circuit 2 | R1…R15 on 1…15, COM on 16 | Fifteen Ri–COM branches |
| Bourns CAY16 | A1…A4 on 1…4, B1…B4 on 8…5 | Four isolated Ai–Bi pairs |
| `PanasonicEXB38V101JV` and other EXB38V orders | A1…A4 on 1…4, B1…B4 on 8…5 | Four isolated Ai–Bi pairs |
| `VishaySMN_V0204QT9R` and other SMN orders | A1…A4 on 1…4, B1…B4 on 8…5 | R1 on 1–8 and 4–5, R2 on 2–7 and 3–6 |

All terminals stay distinct in the netlist. The API encodes topology
in device and terminal names. CoHDL does not simulate the internal
resistors.

## Bourns branch limits and migration

Both Bourns families specify a 50 V ceiling (`element_voltage_limit`).
For a grounded branch at 70 °C the library derives `voltage_rating`
for D001 from nominal resistance and **one** resistor's power rating.
The tables give the floor of min(50 V, √(P × R)) in millivolts.
These are calculated checks. Bourns prints the ceiling and power
limits separately. For example, 5 V across 100 ohms gives 250 mW,
above both 4816P branch ratings even with the other branches idle.

D001 compares annotated net voltages individually. A floating 100 ohm
circuit 1 pair at 5 V and 4 V triggers D001 despite a 1 V drop.
Unannotated rails escape comparison. Check |ΔV|, ΔV²/R at minimum
resistance including tolerance and drift, the sum over all branches,
and both derating curves at operating temperature. For circuit 2 also
check the sum of return currents at COM. The power limits alone give
no common terminal current rating.

Use the unchanged `RN_BOURNS_*` orders. This unpublished revision
retires the free resistance and tolerance parameters so callers cannot
pair arbitrary values with a fixed voltage. Direct generic uses must
migrate. The original pin table names now denote fixed orders at the
lowest resistance here in each topology. `Bourns4816P_1` and
`Bourns4816P_2` each denote the corresponding 101LF (100 ohms, ±2%),
and `BournsCAY16` denotes 220J4LF (22 ohms, ±5%). Other names include
the order suffix. Custom implementations of `ResistorNetwork` must
supply `element_voltage_limit`. Refresh consumer locks for the changed
package content before rebuilding.

## EXB38V and SMN inventory

Prefix each MPN with `RN_`. For example, instantiate
`inst bridge: resistor_network::RN_Y1365V0204QT9R`. The 10 kohm
branches are A1–B1 and A4–B4. A2–B2 and A3–B3 are 500 ohms.
Each order fixes the resistances and working limits together. Use the
`RN_` names in place of earlier experimental generic declarations.

- [EXB38V orders](docs/panasonic-exb.evidence.md) use the convex
  `PANASONIC_EXB38V` land. `IsolatedChipArray` specifies 63 mW
  per element at 70 °C. Page 2 note 1 gives the lower of √(0.063 × R)
  and the 50 V ceiling (`element_voltage_limit`). The CERN record
  says 62 mW and concave contacts. Confirm stock, verify combined loading
  and qualify the locally derived lands before production.
- [SMN orders](docs/smn-4134.evidence.md) use `VFR_SMN_4134`.
  `MatchedResistorPairs` separates outer and inner resistance and
  absolute (Q, ±0.02%) and match (T, 0.01%) tolerances. The CERN 0.01%
  field agrees only with matching. At 70 °C observe 100 mW per branch
  and 400 mW total. Table 2 gives √(0.1 × R) volts per branch.
  Check tracking by ratio.
  Confirm absolute TCR and span tolerance before qualification.

Both families use nominal ohms at the 70 °C power rating and round
working voltages down to mV. D001 compares each annotated net with
one `voltage_rating` per instance. For SMN it uses the lower of
`outer_voltage_rating` and `inner_voltage_rating`. A higher-resistance
outer branch or a floating pair can therefore trigger a false alarm.
Unannotated nets escape this check. D001 computes neither the voltage
drop across a resistor nor branch or package power. Recheck each drop
at minimum resistance including tolerance and drift, derate for actual
operating conditions and check simultaneous loading.

## CAY16 inventory

The [six ordering codes and ratings](docs/bournscay.evidence.md) use
`BOURNS_CAY16`. For example, `resistor_network::RN_BOURNS_CAY16_220J4LF`
provides four isolated 22 ohm ±5% branches. F denotes ±1%, J denotes
±5%. Observe both 62.5 mW per branch and 250 mW total at 70 °C, with
a 50 V working ceiling. The dot marks local pad 1 at lower left.

## 4816P inventory

All parts use `BOURNS_4816P_SOM16`, ±2% elements and a 1.28 W
package rating at 70 °C. Prefix the MPN with `RN_BOURNS_`
and replace hyphens with underscores to obtain the part symbol. The
unsuffixed 220 ohm part needs a tin/lead compatible assembly process.
[Source and geometry](docs/bourns4800p.evidence.md).

| MPN | Circuit | Ohms per element | mW per element at 70 °C | Termination | Derived D001 (mV) |
|---|---|---:|---:|---|---:|
| `4816P-1-101LF` | 1 | 100 | 160 | LF | 4000 |
| `4816P-1-102LF` | 1 | 1000 | 160 | LF | 12649 |
| `4816P-1-103LF` | 1 | 10000 | 160 | LF | 40000 |
| `4816P-1-221` | 1 | 220 | 160 | Tin/lead | 5932 |
| `4816P-1-472LF` | 1 | 4700 | 160 | LF | 27422 |
| `4816P-2-101LF` | 2 | 100 | 80 | LF | 2828 |
| `4816P-2-102LF` | 2 | 1000 | 80 | LF | 8944 |
| `4816P-2-103LF` | 2 | 10000 | 80 | LF | 28284 |
| `4816P-2-104LF` | 2 | 100000 | 80 | LF | 50000 |
| `4816P-2-151LF` | 2 | 150 | 80 | LF | 3464 |
| `4816P-2-152LF` | 2 | 1500 | 80 | LF | 10954 |
| `4816P-2-153LF` | 2 | 15000 | 80 | LF | 34641 |
| `4816P-2-154LF` | 2 | 150000 | 80 | LF | 50000 |
| `4816P-2-221LF` | 2 | 220 | 80 | LF | 4195 |
| `4816P-2-222LF` | 2 | 2200 | 80 | LF | 13266 |
| `4816P-2-223LF` | 2 | 22000 | 80 | LF | 41952 |
| `4816P-2-224LF` | 2 | 220000 | 80 | LF | 50000 |
| `4816P-2-471LF` | 2 | 470 | 80 | LF | 6131 |
| `4816P-2-472LF` | 2 | 4700 | 80 | LF | 19390 |
| `4816P-2-473LF` | 2 | 47000 | 80 | LF | 50000 |
| `4816P-2-474LF` | 2 | 470000 | 80 | LF | 50000 |
