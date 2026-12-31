# TPS73001DBVT, TPS73018DBVT, TPS73033DBVT

TI SBVS054K June 2025, 43 pages. <https://www.ti.com/lit/ds/symlink/tps730.pdf>
Private reading copy inputs/phase4/doc/ti-tps730.pdf and adjacent
.pdf.source.json, recorded 2026-12-24 UTC. Redistribution rights
unverified. SHA-256 ba08deb68c80cc8708f9b93430fd088490cea7b5c8da5579e334552edd7adbd0.

The 11-Apr-2026 addendum lists Active / Production, tape and reel,
p. 29 DBV6 and DBV5 respectively and p. 30 DBV5, all small 250.
Carrier evidence — 32,34 for 01 and 18 and pp. 33,35 for 33.
Drawing pages 36-38 and DBV6 pp. 40-42. DBV5 uses sot::TI_DBV0005A_R005_NSMD
(4214839/K, August 2024). Reserve 1.45 mm. Check dropout, effective
capacitance and board dissipation as described in the source manifest.

Pages 3-6, 17-21, 26. 01 adjustable uses sot::TI_DBV0006A_R005_NSMD_REF110
(4214840/G August 2024). 18 and 33 are fixed 1.8 and 3.3 V.
All have 1 IN, 2 GND, 3 EN, 4 NC/NR. Follow Figs. 4-1/2 for OUT,
pin 5 fixed versus pin 6 adjustable with FB on 5. The shared table's
OUT 6 cannot apply to five leads. Use VOUT = VFB (1 + R1/R2),
VFB typ 1.225 V to VOUT max 5 V. R1 above FB, R2 to ground.
Legacy guidance R2 30.1 kohm and 15 pF across R1. New CFF optional,
10 nF nominal, 100 nF max. Recheck compensation for the actual die.

Read reel CSO, DLN legacy or RFB new. 200 mA, VIN 2.7..5.5 V
(stress 6/6.5 V), TJ -40..125 C. EN high >=1.7/0.85 V and low
<=0.7/0.425 V respectively. Legacy optional low leakage NR to GND,
10 nF nominal, 100 nF maximum. RFB pin 4 NC may retain this cap.
Do not ground directly on mixed stock. Use low ESR ceramics within
10 mm. CIN >=0.1/1 uF respectively. COUT 2.2 uF minimum at full
load increases to 4.7 uF without CFF or below 1.8 V. Choose 10 uF
nominal for margin. RFB effective minimum 0.47 uF.

Avoid OUT above IN + 0.3 V. Use external reverse protection. The
5% extended reverse current guidance is legacy only. Pages 5 and
19 name TPS793 in the thermal header and new-chip paragraph. Seek
TI confirmation before relying on those data. No legacy DBV5
thetaJA inferred. Verify board temperature under load.

Page 40 side view gives a 0.90..1.45 mm overall height. The dedicated
six-lead model uses (1.1) at its reference value and 0.10 stand-off
within 0..0.15 TYP. Reserve 1.45 plus assembly margin, 0.25 above
the 1.20 model before margin. No mould tolerance is specified.
The 0.375 wide, 0.15 thick leads have a 0.45 flat foot. The bends
are illustrative. Pages 41-42 preserve the rounded NSMD pad frame.
