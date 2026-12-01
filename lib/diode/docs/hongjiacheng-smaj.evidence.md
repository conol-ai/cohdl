# Hongjiacheng SMAJ series evidence record (400 W, SMA / DO-214AC)

- Library coverage: the parts in `lib/diode/src/tvs_smaj.cohdl`, the 33 V
  members of the SMAJ series. The land itself belongs to `do214` and is
  recorded there.
- Document identity: Zhuhai Hongjiacheng Technology Co., Ltd, "SMAJ SERIES
  400W Surface Mount Transient Voltage Suppressors", Rev 2.2, 5 pages (PDF
  created 2026-06-23, modified 2026-09-10). Header and footer name the maker
  and `www.ichjc.com`.
- Authorized-distributor product page: <https://www.lcsc.com/product-detail/C19077549.html>
  (`SMAJ33CA`, DO-214AC(SMA)).
- Datasheet link recorded in the 2026-10-30 catalogue snapshot:
  <https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2312280937_hongjiacheng-SMAJ33CA_C19077549.pdf>
  (serves a 143-byte HTML redirect, not the PDF).
- PDF as served by LCSC:
  <https://datasheet.lcsc.com/datasheet/pdf/f3d2c9df3269749880b305befd579c39.pdf>,
  500,192 bytes.
- Retrieved: 2026-12-01.
- SHA-256: `3ff5a7b8618e9ea109acec3fdfefba71442e321ac3cd4461702f08964d205947`.
- This is the same file `lib/do214/docs/hongjiacheng-smaj5v0a.evidence.md`
  recorded on 2026-11-07 from a different product page (C19077523). The hash
  matches byte for byte, which is the identity check for both records: one
  series sheet serves every member.
- Vendored here as `docs/hongjiacheng-smaj.pdf`. This differs from the
  `do214` record, which does not redistribute the file; that package's own
  evidence says the maintainer approved the LCSC-served manufacturer PDF as
  the source (LIBRARY.md section 2 fallback). No manufacturer-hosted copy was
  located in either sitting.

## Facts used

- Page 1: "400W peak pulse power capability at 10/1000us waveform"; package
  listed as DO-214AC(SMA); breakdown voltage range 3.3 to 440 V; plastic
  package UL 94V-0; matte tin lead-free.
- Page 2, "Package Outline Dimensions (SMA/DO-214AC)". A 1.25-1.65, B
  3.95-4.65, C 2.35-2.85, D 1.98-2.41, E 0.76-1.52, F 0.203 max, G 4.70-5.30,
  H 0.15-0.31 mm. Note (1): "Cathode Band: unidirectional only"; note (2):
  "Bidirectional devices without this marking". The same page lists land rows
  with no drawing: M 2.26 min, J 2.10 min, K 2.74 max. Those are the rows the
  `do214` land waives; see that package's README, open question 1.
- Page 3, the electrical table row for the 33 V members:
  - Part numbers `SMAJ33A` (uni) and `SMAJ33CA` (bi).
  - Marking `CM` (uni) and `YM` (bi).
  - VRWM 33 V; VBR 36.7 V min, 40.6 V max at IT 1 mA; VC 53.3 V at IPP 7.5 A;
    IR 1 uA at VRWM.
- Page 1, peak pulse power: 400 W minimum, so the series is the 400 W member
  of the family, one step below SMBJ's 600 W and in the larger body.

## Not verified

- Stock and supplier numbers: the only catalogue evidence is the 2026-10-30
  snapshot, which lists thirty-one Hongjiacheng SMAJ numbers. It carries
  `SMAJ33CA` as C19077549 (189,969 pieces) and does **not** carry `SMAJ33A`,
  so the unidirectional 33 V part has no confirmed supplier number and the
  file says so.
- Whether LCSC's brand string matches the document footer. The `do214`
  record notes LCSC shows `R+O` on the listing while the footer names
  Hongjiacheng; the footer is the identity used here as well.
- A frame-board reading. No preview of `DIOM5026X241N` exists for a TVS part,
  so neither part carries a `supplier lcsc` clause.
