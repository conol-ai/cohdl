# TPS76030DBVT

TI SLVS144D May 2001, 17 pages. <https://www.ti.com/lit/ds/symlink/tps760.pdf>
Private reading copy inputs/phase4/doc/ti-tps760.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 0307a6a83756359ffebd86eb1df3027ddc14ca959d27857180d13eab1a148dd8.

The 11-Nov-2025 addendum lists Active / Production, tape and reel,
p. 10 DBV5 small 250.
Carrier evidence — 12,13.
Drawing pages 14-16. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 1-3, 9. Fixed 3 V, 50 mA. Page 1 illustrates the large reel.
Use the precise small reel row on p. 10. 1 IN, 2 GND, 3 EN (high
>=2 V, low <=0.8 V), 4 NC open, 5 OUT. VIN 3.2..16 V. Stress
also ends at 16 V. Respect EN <= VIN + 0.3 V and limit diode
backflow to 100 mA. TJ -40..125 C. Low/high K boards give
259/180 C/W. Above 25 C derate 386/555 mW by 3.9/5.6 mW per C
to 154/222 mW at 85 C. Use at least 0.047 uF ceramic on IN.
At 2.2 uF OUT require ESR between 0.1 and 20 ohm. For MLCC
retain at least 2.5 uF across temperature with ESR below 20 ohm.
