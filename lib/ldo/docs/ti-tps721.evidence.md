# TPS72118DBVR

TI SLVS352C March 2006, 17 pages. <https://www.ti.com/lit/ds/symlink/tps721.pdf>
Private reading copy inputs/phase4/doc/ti-tps721.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 aa610b678cccff29432cc8359b0a0bf791d17069c965512db328b6238dbfad26.

The 11-Nov-2025 addendum lists Active / Production, tape and reel,
p. 10 DBV5 large 3000.
Carrier evidence — 12,13.
Drawing pages 14-16. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 1-4, 7-9. Fixed 1.8 V, 150 mA, PEJI. 1 IN, 2 GND, 3 EN,
4 NC must float per Fig. 2, 5 OUT. EN high >=1.4 V, low <=0.4 V.
VIN max(1.8 V, VOUT + dropout)..5.5 V (7 V stress). At 150 mA,
150 mV dropout is typical at 25 C. The 1.746..1.854 V row assumes
VIN >=2.8 V. Fit at least 0.1 uF ceramic at both terminals for
stability. No numeric ESR band assumed. Keep OUT <= IN + 0.3 V
and limit extended reverse current externally. TJ -40..125 C.
Low/high K reference boards give 259/180 C/W. Above 25 C derate
386/555 mW by 3.9/5.6 mW per C, down to 154/222 mW at 85 C.
