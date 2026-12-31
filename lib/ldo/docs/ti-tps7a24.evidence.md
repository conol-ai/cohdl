# TPS7A2430DBVR

TI SBVS386E September 2022, 31 pages. <https://www.ti.com/lit/ds/symlink/tps7a24.pdf>
Private reading copy inputs/phase4/doc/ti-tps7a24.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 b641cd52f4f5f0337e2d606fbbcc1bf4e4c36c928eb7f9abbf6f0e6a3468eb3d.

The 18-Dec-2026 addendum lists Active / Production, tape and reel,
p. 22 DBV5 large 3000.
Carrier evidence — 24,26.
Drawing pages 28-30. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 3-6, 12, 14-16, 21. Fixed 3.0 V, 200 mA. 1 IN, 2 GND,
3 EN (drive above 0.9 V to enable or below 0.4 V to shut down,
never float), 4 NC (ground for thermal benefit or float), 5 OUT.
VIN 2.4..18 V plus headroom, 20 V absolute. TJ -40..125 C,
thetaJA 167.8 C/W. Fit low ESR ceramics nearby. CIN >=1 uF,
COUT 1..100 uF nominal (2.2 typical), allow for 50% loss and
keep effective COUT <=50 uF. The overshoot pulldown is disabled
below EN low. Keep OUT <= min(IN + 0.3, 20) V. Provide external
protection for reverse flow and external limiting for prolonged reversal.
