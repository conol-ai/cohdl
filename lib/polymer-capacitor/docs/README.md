# Polymer tantalum capacitor sources

The three series share one KEMET publication, T2076_T52X-530 dated 2026-12-03
(50 pages). The following rows identify the private reading copy by the
URL in its source receipt and by its measured SHA-256. Redistribution rights
were not established, so this package supplies the evidence record only
(LIBRARY.md §2 maintainer choice). No upstream CAD was used.

| Record | Exact order codes | Recorded source | SHA-256 |
|---|---|---|---|
| kem-t520.evidence.md | T520A476M004ATE070 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520.evidence.md | T520B107M006ATE015 T520B337M006ATE040 T520B337M006ATE070 T520B337M2R5ATE015 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520.evidence.md | T520V226M020ATE045 T520V337M2R5ATE009 T520V337M2R5ATE025 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520.evidence.md | T527I107M006ATE070 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520d-t521.evidence.md | T520D108M2R5ATE030 T520D227M006ATE009 T520D227M010ATE018 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520d-t521.evidence.md | T520D337M006ATE015 T520D337M006ATE025 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t520d-t521.evidence.md | T521A106M025ATE150 T521V226M035ATE065 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |
| kem-t521-125c.evidence.md | T521D226M035ATE040 T521V106M050ATE090 | <https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf> | 3e09ebf0eae98b94ae866603ddacfbbf74e45ce105d23728017f5bd46efd52ac |

[Ordering, limits and land derivation](kem-t520.evidence.md) covers the initial nine
entries. [T520 D and T521 A/V](kem-t520d-t521.evidence.md) covers seven
additional entries, including the T521 A voltage curve and endurance caveat.
[T521 D/V at 125 °C](kem-t521-125c.evidence.md) covers two category 5 entries.
The private copies have identical hashes. [Model derivation](drawn-outline.evidence.md) uses these dimensions.
The generator's source wording refers to that receipt. Model review remains open.

**Selection warning.** KEMET discourages T520 for new 12–48 V applications
(p. 2). Keep this restriction on T520V226M020ATE045 even though the p. 28
row is black. No supplier binding or availability claim is made.
