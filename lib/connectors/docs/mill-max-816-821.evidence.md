# Mill-Max spring-loaded through-hole strips

[Mill-Max metric catalog, copyright 2009](https://datasheet.lcsc.com/datasheet/pdf/bc1ba032d7d50771124bd65b2a18c606.pdf?productCode=C17284174) (245 pages, SHA-256 `42af972f73fb3f4eda094b3c7b2b695c71926cb77bd77dfd78d25bf658ccef39`).

[Mill-Max 821-22-008-10-002101, last modified 2018-08-28](https://datasheet.octopart.com/821-22-008-10-002101-Mill-Max-datasheet-155419272.pdf) (2 pages, SHA-256 `f4e7926cfc180b5c147bad19048c83f3456340a2ba8f766e06211cf8df06712a`).

Checked on 2026-12-17. The source manifest records the publisher and
the PDF copy read for these dimensions. The PDF stays out under
LIBRARY.md section 2 condition 3. The connectors package already exceeds
27,288,503 bytes without this copy. No third-party CAD is included.

The 245-page metric catalog also meets condition 2. It shows single
and double rows on the same sheet. Use only the single-row **10**
mounting and the **00X101** style in the order table. Positions are
independent. Neither strip is polarized. Pin 1 at the left is the
library convention. Provide the opposing target geometry and a
mechanical compression stop separately.

| Ordering code | Printed / PDF | Contact style | Pitch / count | Free height | Max stroke |
|---|---:|---:|---:|---:|---:|
| `816-22-012-10-004101` | 12 / 15 | 4 | 2.54 × 12 | 8.51 | 1.40 |
| `821-22-008-10-002101` | 10 / 13 | 2 | 2.54 × 8 | 5.00 | 1.39 |

All dimensions in the table are mm. The individual 821 sheet (page 1)
also lists .197″ free height and .055″ travel. A .017″ tail and a
.072″ base correspond to the 0.43 and 1.83 metric dimensions. The
1.98 copper diameter supports the flange. It is a library choice.
The pads are for manual insertion and plated holes. No target or
press-fit land is implied.

### Hole tolerances

* 816. The 2009 metric catalog prints Ø0.58 with an implausible
  ±0.7. Do not use that tolerance. The manufacturer's
  [inch catalog, series 816, page 16](https://www.mill-max.com/sites/default/files/external/catalog/2018-07/004-022.pdf)
  gives .023 ±.003″, a range of 0.508–0.6604. Use the printed 0.58
  nominal with a finished-hole process of ±0.05 or tighter.
* 821. The single-row metric table calls for Ø0.56 ±0.08. Use
  0.56 and account for plating. The contact shoulders are 0.41
  high and the housing adds 2.79 above the shoulders.
* Both series give 100 V RMS / 150 V DC, 2 A continuous, 3 A
  peak per contact. The scalar property uses the smaller rating.
  Verify force, working stroke and derating for the selected array.

## Manufacturer and source references

- `816-22-012-10-004101` [drawing p. 15](https://datasheet.lcsc.com/datasheet/pdf/bc1ba032d7d50771124bd65b2a18c606.pdf?productCode=C17284174) SHA-256 `42af972f73fb3f4eda094b3c7b2b695c71926cb77bd77dfd78d25bf658ccef39`
- `821-22-008-10-002101` [drawing p. 13](https://datasheet.lcsc.com/datasheet/pdf/bc1ba032d7d50771124bd65b2a18c606.pdf?productCode=C17284174) SHA-256 `42af972f73fb3f4eda094b3c7b2b695c71926cb77bd77dfd78d25bf658ccef39`
