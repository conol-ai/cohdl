# TPS76301DBVT

TI SLVS181K December 2025, 43 pages. <https://www.ti.com/lit/ds/symlink/tps763.pdf>
Private reading copy inputs/phase4/doc/ti-tps763.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 127f071e72d70ec459d088a1d420c8c9ccbb96741ab76a3e2f6501efc9f2d01f.

The 7-Oct-2025 addendum lists Active / Production, tape and reel,
p. 33 DBV5 small 250.
Carrier evidence — 36,38.
Drawing pages 40-42. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 1, 3-5, 8, 22-23, 26, 31. Adjustable 01, 1 IN, 2 GND,
3 EN high enables, 4 FB divider tap, 5 OUT. Use the p. 1 adjustable
range 1.5..6.5 V, check accuracy for the actual die and setpoint.
VOUT = VFB (1 + R1/R2), R1 above FB, R2 to ground. The p. 26
example uses 1.192 V typical reference, 0.995 centering factor
and R2 169 kohm. VIN 2.7..10 V, 150 mA with adequate headroom.
Check CSO SFB legacy vs RFAB new. Absolute IN limits 10/18 V and
FB 7/3 V. Keep OUT below both 7 V and VIN + 0.3 V. Reverse current
needs external protection for expected backfeed and external limiting
for prolonged reversal. TJ -40..125/150 C, thetaJA 205.3/178.6 C/W.

Use local 1 uF or larger input. SFB requires >=4.7 uF output,
ESR 0.3 to below 10 ohm, check Figs. 5-35..38 for added ceramic
capacitance. RFAB 2.2..220 uF nominal combining pin and operating
tables, >1 uF effective, ESR below 1 ohm. Do not transfer the
parallel 100 nF high-ESR remedy to legacy silicon.
