# Source evidence

Retrieved 2026-12-11. Page references are one-based PDF pages, cover included
(`pdftotext -f N -l N`); printed page numbers run two behind. Wuhan Xinyuan
retains copyright in its documents; this package's MIT license covers the
authored CoHDL model and notes, not the vendor PDF.

## CW32L010 datasheet EN V1.0

- Not retained in this package: `tools/datasheet_ship.py` reports condition 4
  of Rule B (`docs/pdf-digest.md` §6.3), the document growing the package past
  fifty times its own size. The digest Rule A asks for is owed, not written;
  see [Release status](RELEASE-STATUS.md).
- Official source: [CW32L010_DataSheet_EN_V1.0.pdf](https://www.whxy.com/uploads/files/20260304/CW32L010_DataSheet_EN_V1.0.pdf),
  served from Wuhan Xinyuan's own site.
- SHA-256: `012bc6d0f2f9ac87ed4fb48c04837e81430f6396036e11837b6ed76ea3d9dc4a`.
- 3,384,964 bytes, 69 PDF pages, revision 1.0, PDF creation date 2026-03-04,
  producer Adobe PDF Library 9.9.
- Pins: PDF pp. 21-24 (printed 19-22). Package drawings: PDF pp. 59-63
  (printed 57-61). Electrical characteristics: PDF pp. 30-47. Ordering: PDF
  pp. 66-67.
- Redistribution: condition 1 of Rule B (`docs/pdf-digest.md` §6.3) asks a
  person to read the vendor's terms; nothing on the served PDF or on the
  download page states a redistribution grant or prohibition, so no
  prohibition is recorded. The PDF stays out under condition 4, not
  condition 1: `tools/datasheet_ship.py` reports the package's files at 12,189 B
  and the candidate at 3,384,964 B, a factor of 278.7 against the limit of 50.
