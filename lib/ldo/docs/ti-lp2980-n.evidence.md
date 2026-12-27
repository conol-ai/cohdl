# LP2980AIM5-3.3/NOPB

TI SNOS733R February 2025, 38 pages. <https://www.ti.com/lit/ds/symlink/lp2980-n.pdf>
Private reading copy inputs/phase4/doc/ti-lp2980-n.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 90963cebfc469733dcd1e906c4aa8d3226ea183862f2c04f29cdf9d870977af0.

The 1-Nov-2025 addendum lists Active / Production, tape and reel,
p. 28 DBV5 large 3000.
Carrier evidence — 31,33.
Drawing pages 35-37. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 2-4, 6, 26. A-grade legacy or common new accuracy, fixed 3.3 V,
50 mA. Check reel CSO (DLN/GF8 legacy, RFB new). VIN 2.2..16 or
2.5..16 V respectively. Absolute maxima 16/18 V. Use the common
2.5 floor plus headroom. TJ -40..125 C, thetaJA 205.4/178.6 C/W.
1 IN, 2 GND, 3 ON/OFF high enables (tie to IN if unused), 4 N/C,
5 OUT. Pin 4 accesses calibration. Leave open, no continuity probing.

Pages 14-15, 19-21. Use at least 1 uF input within half an inch.
Legacy COUT 2.2 uF minimum per operating table, choose 4.7 uF for
this lower voltage. Check both ESR boundaries vs load and temperature
in Figs. 5-41..43 and verify the chosen value on board. Low ESR
ceramics can destabilize this die. For RFB use 2.2..200 uF nominal
per combined pin and operating limits, effective >1 uF, ESR below
1 ohm. See p. 3 for the 100 nF parallel MLCC remedy on RFB alone.
