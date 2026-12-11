# `@xinyuan/cw32`

Wuhan Xinyuan Semiconductor's CW32L010 series of ARM Cortex-M0+ microcontrollers:
device models pinned by package, and exact parts.

| Device | Package | Part |
|---|---|---|
| `CW32L010F8_TSSOP20` | TSSOP20, 0.65 mm pitch | `MCU_CW32L010F8P6` |

The series also ships as `CW32L010F8U6` (QFN20, 3 × 3 mm, 0.4 mm pitch) and
`CW32L010Y8M6` (SOP16). Their pinouts are the other two columns of the
datasheet's pin table (Table 5-2), but neither is modelled here yet: the
library has no land for a 20-pin 3 × 3 mm QFN without an exposed pad (its only
QFN20 is `qfn::QFN20N40P300X300_1EP170X170`, whose thermal pad this part does
not have) and none for a 16-pin 1.27 mm SOIC. See
[CW32L010 integration](cw32l010.md) for that and for the pinout.

```toml
[dependencies]
"@xinyuan/cw32" = "0.1.0"
std = "0.3.0"
```

The land comes from the shared `soic` package and is KiCad's generic
TSSOP-20 land; the datasheet gives no recommended land pattern. Pins,
numbering and nominal dimensions are checked against the vendor drawing;
assembly-process and tolerance-stack qualification remain the user's review.
The datasheet is not retained in this package: it is 3.4 MB against a package
of a few kilobytes, so `tools/datasheet_ship.py` keeps it out under condition 4
of Rule B. [Sources](sources.md) records where it came from, its version and
its SHA-256. The digest Rule A asks for is not written yet; until it is, the
integration note and the source record are the whole evidence, and the package
is listed as owing one in [Release status](RELEASE-STATUS.md).
