# Analog switch source manifest

Retrieved and audited on 2026-08-04. The PDFs are stored byte-for-byte as
downloaded; none was regenerated or optimized.

| Local file | Exact library coverage | Manufacturer document | Official source | SHA-256 |
| --- | --- | --- | --- | --- |
| `rs2257.pdf` | `RS2257XH / RS2257XC6` | Run-IC RS2257 RevC.1 | <https://www.run-ic.com> | `2518049fa2c22b066be9c2f821a8df717c95c4c3d53970046e55c25f8254bc91` |

SHA-256 checksums:

```text
2518049fa2c22b066be9c2f821a8df717c95c4c3d53970046e55c25f8254bc91  rs2257.pdf
```


## TMUX1072 addition

TMUX1072DGSR and TMUX1072RUTR: [application contract](tmux1072-application.md), TI SCDS382C (August 2019), official source https://www.ti.com/lit/ds/symlink/tmux1072.pdf, retrieved 2026-10-16. Original PDF SHA-256 `a54e8a9336f4ac62fb9a3e1f045499077558bb6ebadaca3004574099c9318a4f`. Pin table p3; DGS0010A land p25; RUT0012A land p28 were rendered and visually inspected. Vendor PDF copyright and notices remain intact; the package MIT license describes the authored declarations and notes.

RS2257: [application limits](rs2257-application.md) summarize the existing RevC.1 PDF, pp2–4, rendered and visually checked on 2026-10-16. No RS2257 pin or footprint declaration was changed.

## Datasheet digests

A digest indexes one document by page (schema `pdf-digest/1`, `docs/pdf-digest.md` in the CoHDL repository). A draft has not been checked against its document by a person and is never served as a source of values. These drafts were converted from part notes on 2026-12-04.

| Digest | Document | Status |
|---|---|---|
| `rs2257.digest.md` | `rs2257.pdf` | draft |
| `ti-tmux1072-scds382c.digest.md` | `ti-tmux1072-scds382c.pdf` | draft |
