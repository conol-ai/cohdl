# K01568 · INA226AIDGST

Texas Instruments SBOS547C, June 2011 revised August 2026, 41 pages.
INA226AIDGST <https://www.ti.com/lit/ds/symlink/ina226.pdf>
Read `lib/@contrib/power-monitor/docs/ti-ina226-sbos547c.pdf`, SHA-256
`d47ac326aebaaa45c5502c2a1000c8441e37808e8d3a0c961f8349827e705dcb`.
Existing copy, no independent authentication or new redistribution grant.

Page 34, 29 November 2026 addendum, exact order Active, Production,
VSSOP DGS-10, 250 small tape and reel, -40..125 C, 226.
Pages 36-37 confirm quantity, Q1. No current availability claim.

Pages 1, 3-5, 18, 21 and 27. A1 pin 1 and A0 pin 2 must each
connect to GND, VS, SDA or SCL before traffic (Table 6-2, 7-bit
0x40..0x4F, sampled on every communication). ALERT3 is optional,
open drain, normally active low. Pull up when used and configure
Mask/Enable, polarity and latch. Review shared drivers manually.
Pull up SDA4 (open-drain data) and SCL5 (clock input). Check against
actual VS, especially the VS + 0.3 V SCL stress ceiling. VS6 2.7..5.5 V,
GND7, local 0.1 uF bypass (pp. 29-31). VBUS8 measures against ground.
Sense with IN-9 at the load and IN+10 at the source.

Common mode and bus 0..36 V. Reverse differential is measurable.
Negative common mode is outside operation. The -0.3..40 V input
common-mode and bus limits and +/-40 V differential are stress limits.
Pages 5, 10-11 and 25-27. Shunt register signed, 2.5 uV/LSB.
Page 5 prints -81.9175..81.92 mV. The signed code endpoints imply
-81.92..81.9175 mV. Leave margin inside both. The 40.96 V register
scale does not extend the bus rating. Program calibration from the
actual shunt and chosen current LSB before using current or power.
Check OVF for arithmetic overflow and separately prevent input overrange.

Pages 38-40 give DGS0010A 4221984/A. See ti-dgs0010a.evidence.md in
soic for the rounded NSMD variant, foot dimensions and height.
