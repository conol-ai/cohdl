# TPS73125DBVR

TI SBVS034P April 2026, 34 pages. <https://www.ti.com/lit/ds/symlink/tps731.pdf>
Private reading copy inputs/phase4/doc/ti-tps731.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 b1e63111fa3c1bb1de65ce4872f484dc96f4a2d280ae225d8484313404db19fb.

The 4-Nov-2026 addendum lists Active / Production, tape and reel,
p. 24 DBV5 large 3000.
Carrier evidence — no exact carrier row, do not borrow M3 tape dimensions.
Drawing pages 31-33. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 3-5, 16-17, 19, 22. Fixed 2.5 V, 150 mA. Reel CSO DLN legacy
or RFB new. 1 IN, 2 GND, 3 EN, 4 NR, 5 OUT. EN high >=1.7 V,
low <=0.5 V. Drive low before input removal for reverse blocking.
A tie to IN may leave the gate charged. VIN 1.7..5.5 V plus headroom
(6 V stress, OUT 5.5 V stress). TJ -40..125 C, legacy/new thetaJA
207.2/185.2 C/W. Neither capacitor is needed for stability.
Use 0.1..1 uF low ESR input nearby. Optional 1 uF output helps
undershoot. Optional 10 nF NR to ground for noise reduction.
