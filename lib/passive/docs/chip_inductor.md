# ChipInductor source map

Each row identifies the evidence for one exact order code. Look up that
MPN and the linked filename together in [the source register](README.md)
for the upstream URL, revision and PDF SHA-256. Both Document 1153 URLs
identify the same recorded bytes. The four SIMID entries rely on a historical
DigiKey copy. Manufacturer origin and current revision still need confirmation.

All rows use two required passive terminals. In the library top view (+y down),
A goes to pad 1 on the left and B to pad 2 on the right. Numbering is local
to the library. For DO3316P the marked top view also identifies A as winding Start
and B as Finish. No polarity is implied. Only the nominal inductance L is
typed. Bourns specifies no winding start for these series. For SRR1260
the L test frequency depends on the order code. For SDR0302 check the
extra copper at the outer pad corners before assembly. SRR6038 uses a
recessed polygon on each side. Review the square outer corners and paste
volume before assembly.

Consult the individual source for measurement conditions and ratings.

| Manufacturer | MPN | L | Footprint | Source and locator |
|---|---|---:|---|---|
| Murata | DFE201612E-2R2M=P2 | 2.2uH | FP_L_0806_2016Metric | [J(E)TE243A-0006D-01](murata_dfe201612e_detailed_specification.pdf), ratings and body drawing, IPC nominal land |
| Murata | LQH2MCN3R3M52L | 3.3uH | FP_L_LQH2MCN_2016Metric | [JELF243A-0060P](murata_lqh2mcn_detailed_specification.pdf), ratings and §11.1 |
| Sunlord | WPN201610U4R7MT | 4.7uH | FP_L_WPN201610U_2016Metric | [WPN201610U](sunlord_wpn_series.pdf), selection table and p. 164 |
| Coilcraft | 0402DC-2N0XJRW | 2nH | FP_COILCRAFT_0402DC | [1153 pp. 1–2](coilcraft_0402dc.evidence.md) |
| Coilcraft | 0402DC-3N0XJRW | 3nH | FP_COILCRAFT_0402DC | [1153 pp. 1–2](coilcraft_0402dc.evidence.md) |
| Coilcraft | 0402DC-15NXGRW | 15nH | FP_COILCRAFT_0402DC_15NXGRW | [1153 pp. 1, 3](coilcraft_0402dc.evidence.md), separate courtyard |
| Coilcraft | 0805CS-151XGLC | 150nH | FP_COILCRAFT_0805CS | [100 pp. 1–2](coilcraft_0805cs.evidence.md) |
| Coilcraft | 0805CS-470XGLC | 47nH | FP_COILCRAFT_0805CS | [100 pp. 1–2](coilcraft_0805cs.evidence.md) |
| Coilcraft | DO3316P-102MLD | 1uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-103MLD | 10uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-104MLD | 100uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-223MLD | 22uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-332MLD | 3.3uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-472MLD | 4.7uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-473MLD | 47uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| Coilcraft | DO3316P-682MLD | 6.8uH | FP_COILCRAFT_DO3316P | [179 pp. 1–2](coilcraft_do3316p.evidence.md) |
| EPCOS | B82498F1222J000 | 2.2uH | FP_EPCOS_B82498F_SIMID_0805_F | [SIMID 0805-F pp. 2–3, 5](epcos_b82498f.evidence.md), ferrite |
| EPCOS | B82498F3151J000 | 150nH | FP_EPCOS_B82498F_SIMID_0805_F | [SIMID 0805-F pp. 2–4](epcos_b82498f.evidence.md), ceramic |
| EPCOS | B82498F3331J000 | 330nH | FP_EPCOS_B82498F_SIMID_0805_F | [SIMID 0805-F pp. 2–4](epcos_b82498f.evidence.md), ceramic |
| EPCOS | B82498F3470J000 | 47nH | FP_EPCOS_B82498F_SIMID_0805_F | [SIMID 0805-F pp. 2–4](epcos_b82498f.evidence.md), ceramic |
| Bourns | SRR1260-1R5Y | 1.5uH | FP_BOURNS_SRR1260 | [Rev. 03/26 pp. 1–2](bourns_srr1260.evidence.md), 100 kHz |
| Bourns | SRR1260-221K | 220uH | FP_BOURNS_SRR1260 | [Rev. 03/26 pp. 1–2](bourns_srr1260.evidence.md), 1 kHz |
| Bourns | SRR1260-2R2Y | 2.2uH | FP_BOURNS_SRR1260 | [Rev. 03/26 pp. 1–2](bourns_srr1260.evidence.md), 100 kHz |
| Bourns | SDR0302-271KL | 270uH | FP_BOURNS_SDR0302 | [Rev. 11/25 pp. 1–2](bourns_sdr0302.evidence.md), 100 kHz |
| Bourns | SDR0302-4R7ML | 4.7uH | FP_BOURNS_SDR0302 | [Rev. 11/25 pp. 1–2](bourns_sdr0302.evidence.md), 100 kHz |
| Bourns | SRR6038-100Y | 10uH | FP_BOURNS_SRR6038 | [Rev. 03/18 p. 1](bourns_srr6038.evidence.md), 100 kHz |
| Bourns | SRR6038-5R0Y | 5uH | FP_BOURNS_SRR6038 | [Rev. 03/18 p. 1](bourns_srr6038.evidence.md), 100 kHz |
| Bourns | SRR6038-8R2Y | 8.2uH | FP_BOURNS_SRR6038 | [Rev. 03/18 p. 1](bourns_srr6038.evidence.md), 100 kHz |
